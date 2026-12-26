"""Sorts the new items of the Mac's Photos library into theme albums and copies them to the external disk.

    fotos.py nuevas <empty folder>       list and draw the items that have no theme yet
    fotos.py agregar <theme-tab-uuid tsv>  add items to their albums
    fotos.py borrar <proposal album> <n> move that album's n photos to "Eliminado"
    fotos.py copiar [--simular]          copy to the disk what the record lacks, and report differences

The library's database is only read. On the disk, files are only added: never deleted, moved or overwritten.
Needs ffmpeg for the sheets. FOTOS_FOTOTECA, FOTOS_DISCO and FOTOS_REGISTRO change the paths.
"""
import argparse
import collections
import contextlib
import datetime
import fcntl
import hashlib
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROPOSALS = ("Basura propuesta", "Por revisar")
BATCH = 25  # AppleScript times out with 150
ESPERA = 30  # seconds for Photos to write a change to its database
COLUMNS, ROWS, SIDE = 6, 5, 240
EPOCH = datetime.datetime(1970, 1, 1)
# 3x5 digits, one row of bits per number
DIGITS = {"0": (7, 5, 5, 5, 7), "1": (2, 6, 2, 2, 7), "2": (7, 1, 7, 4, 7), "3": (7, 1, 7, 1, 7),
          "4": (5, 5, 7, 1, 1), "5": (7, 4, 7, 1, 7), "6": (7, 4, 7, 5, 7), "7": (7, 1, 1, 1, 1),
          "8": (7, 5, 7, 5, 7), "9": (7, 5, 7, 1, 7)}

Item = collections.namedtuple("Item", "uuid folder file name date size video hidden")
Row = collections.namedtuple("Row", "path uuid size sha state")


class Stop(Exception):
    """A condition that ends the command, with the message for the agent."""


def setting(variable, default):
    return Path(os.environ.get(variable) or os.path.expanduser(default))


def library():
    return setting("FOTOS_FOTOTECA", "~/Pictures/Photos Library.photoslibrary")


def records():
    return setting("FOTOS_REGISTRO", "~/Documents/registro-organizacion-drive")


def nfc(text):
    return unicodedata.normalize("NFC", text)


# --- Photos library, read only ---

@contextlib.contextmanager
def database():
    path = library() / "database/Photos.sqlite"
    db = sqlite3.connect(f"{path.as_uri()}?mode=ro", uri=True)
    try:
        yield db
    finally:
        db.close()


def living(db):
    """The items Photos shows, by uuid, oldest first."""
    rows = db.execute("""
        select ZUUID, ZDIRECTORY, ZFILENAME, coalesce(ZORIGINALFILENAME, ZFILENAME),
            coalesce(ZDATECREATED, 0) + 978307200, coalesce(ZTIMEZONEOFFSET, 0), ZORIGINALFILESIZE,
            ZKIND = 1, coalesce(ZHIDDEN, 0)
        from ZASSET a join ZADDITIONALASSETATTRIBUTES b on b.ZASSET = a.Z_PK
        where ZTRASHEDSTATE = 0 and ZSAVEDASSETTYPE <> 4 order by ZDATECREATED, ZUUID""")
    return {uuid: Item(uuid, folder, file, name, (seconds, offset), size, bool(video), bool(hidden))
            for uuid, folder, file, name, seconds, offset, size, video, hidden in rows}


def albums(db):
    """Album title -> uuids of its living items. The number in the join table's name varies by macOS."""
    for table, in db.execute("select name from sqlite_master where type = 'table'").fetchall():
        if not re.fullmatch(r"Z_\d+ASSETS", table):
            continue
        columns = [c[1] for c in db.execute(f"pragma table_info({table})")]
        album = [c for c in columns if re.fullmatch(r"Z_\d+ALBUMS", c)]
        asset = [c for c in columns if re.fullmatch(r"Z_\d+ASSETS", c)]
        if album and asset:
            found = collections.defaultdict(set)
            for title, uuid in db.execute(f"""
                    select g.ZTITLE, a.ZUUID from {table} j
                    join ZGENERICALBUM g on g.Z_PK = j.{album[0]} join ZASSET a on a.Z_PK = j.{asset[0]}
                    where g.ZKIND = 2 and g.ZTRASHEDSTATE = 0 and a.ZTRASHEDSTATE = 0"""):
                found[nfc(title or "")].add(uuid)
            return found
    raise Stop("No encuentro la tabla que une fotos y álbumes: la base de Fotos cambió de esquema.")


def themes():
    path = records() / "fotos-temas.txt"
    if not path.is_file():
        raise Stop(f"Falta la lista de temas: {path}")
    names = [nfc(line.strip()) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not names:
        raise Stop(f"La lista de temas está vacía: {path}")
    return names


def themes_of(found):
    """uuid -> the themes it has."""
    result = collections.defaultdict(list)
    for theme in themes():
        for uuid in found.get(theme, ()):
            result[uuid].append(theme)
    return result


def local_time(item):
    return EPOCH + datetime.timedelta(seconds=sum(item.date))


def original(item):
    return library() / "originals" / item.folder / item.file


def wait_until(done):
    """Photos writes its database a moment after a change."""
    limit = time.monotonic() + ESPERA
    while not done():
        if time.monotonic() >= limit:
            return False
        time.sleep(1)
    return True


def call(*command):
    """Runs a command that changes Photos. Returns its error, or None."""
    result = subprocess.run([str(part) for part in command], capture_output=True, text=True)
    return (result.stderr.strip() or f"salió con {result.returncode}") if result.returncode else None


# --- nuevas ---

def thumbnail(item):
    """SIDE x SIDE raw RGB pixels, or None if the item cannot be read."""
    source = library() / f"resources/derivatives/masters/{item.uuid[0]}/{item.uuid}_4_5005_c.jpeg"
    with tempfile.TemporaryDirectory() as folder:
        if not source.is_file():
            source = original(item)
            if source.suffix.lower() in (".heic", ".heif"):  # ffmpeg does not open them
                converted = Path(folder) / "foto.jpg"
                try:
                    subprocess.run(["sips", "-s", "format", "jpeg", "-Z", "960", str(source), "--out",
                                    str(converted)], capture_output=True)
                except FileNotFoundError:
                    return None
                source = converted
        if not source.is_file():
            return None
        pixels = subprocess.run([
            "ffmpeg", "-v", "error", "-nostdin", "-i", str(source), "-frames:v", "1", "-vf",
            f"scale={SIDE}:{SIDE}:force_original_aspect_ratio=decrease,"
            f"pad={SIDE}:{SIDE}:(ow-iw)/2:(oh-ih)/2:gray",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return pixels if len(pixels) == SIDE * SIDE * 3 else None


def paint(sheet, left, top, width, height, color):
    for y in range(top, top + height):
        start = (y * COLUMNS * SIDE + left) * 3
        sheet[start:start + width * 3] = bytes(color) * width


def draw_sheet(path, first, items):
    """A grid of thumbnails, each with its index in a corner: on red if it is a video. Returns the failed indexes."""
    height = -(-len(items) // COLUMNS) * SIDE
    sheet, failed, dot = bytearray(COLUMNS * SIDE * height * 3), [], 4
    with ThreadPoolExecutor(6) as pool:
        for position, pixels in enumerate(pool.map(thumbnail, items)):
            left, top = position % COLUMNS * SIDE, position // COLUMNS * SIDE
            number = str(first + position)
            if pixels is None:
                failed.append(number)
                pixels = b"\x60" * SIDE * SIDE * 3
            for y in range(SIDE):
                start = ((top + y) * COLUMNS * SIDE + left) * 3
                sheet[start:start + SIDE * 3] = pixels[y * SIDE * 3:(y + 1) * SIDE * 3]
            paint(sheet, left, top, (len(number) * 4 + 1) * dot, 7 * dot,
                  (200, 0, 0) if items[position].video else (0, 0, 0))
            for n, digit in enumerate(number):
                for y, bits in enumerate(DIGITS[digit]):
                    for x in range(3):
                        if bits & 4 >> x:
                            paint(sheet, left + (n * 4 + 1 + x) * dot, top + (y + 1) * dot, dot, dot, (255,) * 3)
    subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                    f"{COLUMNS * SIDE}x{height}", "-i", "-", "-frames:v", "1", "-q:v", "3", str(path)],
                   input=bytes(sheet), check=True)
    return failed


def new_items(folder):
    folder = Path(folder)
    if folder.exists() and any(folder.iterdir()):
        raise Stop(f"{folder} no está vacía: usa una carpeta nueva.")
    if not shutil.which("ffmpeg"):
        raise Stop("Falta ffmpeg para las miniaturas: brew install ffmpeg")
    with database() as db:
        items, assigned = living(db), themes_of(albums(db))
    without = [item for item in items.values() if not assigned.get(item.uuid)]
    new = [item for item in without if not item.hidden]
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / "nuevas.tsv", "w", encoding="utf-8") as out:
        out.write("indice\tuuid\ttipo\tfecha\tnombre\n")
        for index, item in enumerate(new, 1):
            name = re.sub(r"\s+", " ", item.name)
            out.write(f"{index}\t{item.uuid}\t{'video' if item.video else 'foto'}\t"
                      f"{local_time(item):%Y-%m-%d %H:%M}\t{name}\n")
    failed, per_sheet = [], COLUMNS * ROWS
    for start in range(0, len(new), per_sheet):
        group = new[start:start + per_sheet]
        name = f"hoja-{start + 1:04}-{start + len(group):04}.jpg"
        failed += draw_sheet(folder / name, start + 1, group)
    print(f"{len(new)} nuevas de {len(items)} en Fotos; {len(without) - len(new)} ocultas sin tema, no incluidas")
    print(f"lista y hojas: {folder}")
    if failed:
        print(f"sin miniatura: {', '.join(failed)}")


# --- agregar ---

def add(tsv):
    known = themes()
    wanted, problems = {}, []
    for number, line in enumerate(Path(tsv).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        parts = [nfc(part.strip()) for part in line.split("\t")]
        if len(parts) != 2:
            problems.append(f"línea {number}: se espera tema<tab>uuid")
        elif parts[0] not in known and parts[0] not in PROPOSALS:
            problems.append(f"línea {number}: «{parts[0]}» no está en fotos-temas.txt; un tema nuevo lo aprueba Pedro")
        elif wanted.setdefault(parts[1], parts[0]) != parts[0]:
            problems.append(f"línea {number}: {parts[1]} aparece con dos álbumes")
    with database() as db:
        items, found = living(db), albums(db)
    assigned = themes_of(found)
    for uuid, album in wanted.items():
        if uuid not in items:
            problems.append(f"{uuid} no existe en Fotos")
        elif set(assigned.get(uuid, ())) - {album}:
            problems.append(f"{uuid} ya tiene tema: {', '.join(assigned[uuid])}")
    if problems:
        raise Stop("No agregué nada:\n" + "\n".join(problems))

    def missing():
        with database() as db:
            current = albums(db)
        return {uuid: album for uuid, album in wanted.items() if uuid not in current.get(album, ())}

    pending, errors = missing(), []
    for album in sorted(set(pending.values())):
        uuids = sorted(uuid for uuid in pending if pending[uuid] == album)
        for start in range(0, len(uuids), BATCH):
            error = call("osascript", HERE / "agregar.applescript", album, *uuids[start:start + BATCH])
            if error:
                errors.append(f"{album}: {error}")
    wait_until(lambda: not missing())
    left = missing()
    print(f"agregadas: {len(pending) - len(left)}; ya estaban: {len(wanted) - len(pending)}")
    if left:
        raise Stop("\n".join([f"faltan {len(left)}: repite el comando", *errors]))


# --- borrar ---

def free_name(path):
    candidate, number = path, 2
    while candidate.exists():
        candidate = path.with_name(f"{path.stem}-{number:02}{path.suffix}")
        number += 1
    return candidate


def delete(album, approved):
    album = nfc(album)
    if album not in PROPOSALS or album in themes():
        raise Stop(f"Solo borro de un álbum de propuesta: {', '.join(PROPOSALS)}")
    with database() as db:
        items, found = living(db), albums(db)
    uuids, assigned = found.get(album, set()), themes_of(found)
    if len(uuids) != approved or not uuids:
        raise Stop(f"«{album}» tiene {len(uuids)} y Pedro aprobó {approved}: no borré nada.")
    kept = sorted(uuid for uuid in uuids if assigned.get(uuid) or uuid not in items)
    if kept:
        raise Stop(f"No borré nada: estas fotos de «{album}» tienen tema, Pedro las saca del álbum o del tema:\n"
                   + "\n".join(f"{uuid} {', '.join(assigned.get(uuid, ()))}" for uuid in kept))
    log = free_name(records() / f"{datetime.date.today()}-fotos-{slug(album)}-eliminadas.tsv")
    write_safely(log, "".join(
        f"{item.uuid}\t{local_time(item):%Y-%m-%d %H:%M}\t{item.size}\t" + re.sub(r"\s+", " ", item.name) + "\n"
        for item in items.values() if item.uuid in uuids))

    def left():
        with database() as db:
            return uuids & living(db).keys()

    error = call("swift", HERE / "borrar.swift", album, log)
    if not error:
        wait_until(lambda: not left())
    remaining = left()
    if remaining == uuids:
        log.unlink()
        raise Stop(f"No se borró nada. {error or 'Fotos no aplicó el cambio.'}")
    if remaining:
        raise Stop(f"Quedan {len(remaining)} de {len(uuids)} sin borrar. {error or ''} Registro: {log}")
    print(f"en «Eliminado»: {len(uuids)}. Registro: {log}")


# --- copiar ---

def slug(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def base_name(item):
    day = f"{local_time(item):%Y-%m-%d}"
    name = re.sub(f"^{day}-?", "", slug(Path(item.name).stem)) or item.uuid[:8].lower()
    return name if re.match(r"\d{4}-\d\d-\d\d-", name) else f"{day}-{name}"


def write_safely(path, text):
    """The file is always the old version or the new one, never half of it."""
    partial = path.with_name(path.name + ".parcial")
    with open(partial, "w", encoding="utf-8") as out:
        out.write(text)
        out.flush()
        os.fsync(out.fileno())
    os.replace(partial, path)


def sha256(path, sin_cache=False, copy_to=None):
    digest = hashlib.sha256()
    with open(path, "rb", buffering=0) as source:
        if sin_cache and sys.platform == "darwin":
            fcntl.fcntl(source, 48, 1)  # F_NOCACHE: read the disk, not the memory
        while True:
            block = source.read(8 << 20)
            if not block:
                return digest.hexdigest()
            digest.update(block)
            if copy_to:
                copy_to.write(block)


def read_record(path):
    if not path.exists():
        return []
    rows = [line.split("\t") for line in path.read_text(encoding="utf-8").splitlines() if line]
    if any(len(row) != len(Row._fields) for row in rows):
        raise Stop(f"El registro tiene líneas que no entiendo: {path}")
    return [Row(*row) for row in rows]


def files_on_disk(root):
    """Relative path -> size. macOS adds ._ files on ExFAT."""
    found = {}
    for folder, _, names in os.walk(root):
        for name in names:
            if not name.startswith("._") and name != ".DS_Store":
                path = Path(folder) / name
                found[path.relative_to(root).as_posix()] = path.stat().st_size
    return found


def plan(items, assigned, rows, disk, root):
    """What to copy, as (relative path, source, item), and the originals that are not on the Mac."""
    copied, taken = collections.defaultdict(list), {row.path for row in rows if row.state == "OK"}
    for row in rows:
        if row.state == "OK":
            copied[row.uuid].append(row.path)

    def free(path, source):
        """Free, or a file that an interrupted run left complete and out of the record."""
        if path in taken:
            return False
        return path not in disk or (disk[path] == source.stat().st_size
                                    and sha256(root / path) == sha256(source))

    jobs, absent = [], []
    for item in items.values():
        if len(assigned.get(item.uuid, ())) != 1:
            continue
        photo, video = original(item), library() / "originals" / item.folder / f"{item.uuid}_3.mov"
        paths = copied[item.uuid]
        live = [p for p in paths if p.endswith("-live.mov")] if not item.video else []
        main = [p for p in paths if p not in live]
        wanted = []
        if main:
            base = main[0][:-len(Path(main[0]).suffix)]
        else:
            base = f"{slug(assigned[item.uuid][0])}/{base_name(item)}"
            if photo.is_file() and photo.stat().st_size == item.size:
                wanted.append((photo.suffix.lower(), photo))
            else:
                absent.append(item)
                continue
        if not item.video and not live and video.is_file():
            wanted.append(("-live.mov", video))
        number, name = 2, base
        while not all(free(name + end, source) for end, source in wanted):
            name, number = f"{base}-{number:02}", number + 1
        for end, source in wanted:
            taken.add(name + end)
            jobs.append((name + end, source, item))
    return jobs, absent


def copy_one(path, source, item, root):
    target = root / path
    if target.exists():
        digest = sha256(source)
    else:
        target.parent.mkdir(parents=True, exist_ok=True)
        partial = target.with_name(target.name + ".parcial")
        with open(partial, "wb") as out:
            digest = sha256(source, copy_to=out)
            out.flush()
            os.fsync(out.fileno())
        if target.exists():
            raise OSError(f"apareció otro archivo con ese nombre: {target}")
        os.rename(partial, target)
        os.utime(target, (int(item.date[0]),) * 2)
    size = source.stat().st_size
    good = target.stat().st_size == size and sha256(target, sin_cache=True) == digest
    return Row(path, item.uuid, str(size), digest, "OK" if good else "DISTINTO")


def differences(items, assigned, rows, disk):
    """Heading -> lines. Only for Pedro to decide: the script changes none of it."""
    paths = {row.path for row in rows}
    good = [row for row in rows if row.state == "OK"]
    single = {uuid: slug(names[0]) for uuid, names in assigned.items() if len(names) == 1}
    label = lambda item: f"{item.uuid} {local_time(item):%Y-%m-%d} {item.name}"
    return {
        "en el disco, ya no en Fotos": [r.path for r in good if r.uuid not in items and r.path in disk],
        "cambiaron de tema": [f"{r.path} -> {single[r.uuid]}" for r in good
                              if r.uuid in items and single.get(r.uuid, r.path.split("/")[0]) != r.path.split("/")[0]],
        "en más de un tema": [f"{label(i)}: {', '.join(assigned[i.uuid])}" for i in items.values()
                              if len(assigned.get(i.uuid, ())) > 1],
        "sin tema": [label(i) for i in items.values() if not assigned.get(i.uuid) and not i.hidden],
        "en el registro, no en el disco": [r.path for r in good if r.path not in disk],
        "en el disco, no en el registro": sorted(disk.keys() - paths),
        "tamaño distinto en el disco": [r.path for r in good if r.path in disk and disk[r.path] != int(r.size)],
        "copias dañadas": [f"{r.path} {r.state}" for r in rows if r.state != "OK"],
    }


def copy(simulate):
    volume = setting("FOTOS_DISCO", "/Volumes/Peter SSD")
    if not os.path.ismount(volume):
        raise Stop(f"El disco no está conectado ({volume}): la copia queda pendiente.")
    root, record = volume / "4-archivo/fotos-icloud", records() / "fotos-icloud-copia.tsv"
    lock = os.open(records(), os.O_RDONLY)
    try:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Stop("Ya hay otra copia en marcha.")
        copy_new(root, record, simulate)
    finally:
        os.close(lock)


def copy_new(root, record, simulate):
    rows, disk = read_record(record), files_on_disk(root)
    if disk and not rows:
        raise Stop(f"El disco ya tiene copia, pero falta su registro ({record}): recupéralo antes de copiar.")
    with database() as db:
        items, assigned = living(db), themes_of(albums(db))
        existing = {uuid for uuid, in db.execute("select ZUUID from ZASSET")}
    recorded = {row.uuid for row in rows}
    if len(recorded - existing) * 2 > len(recorded):
        raise Stop(f"{len(recorded - existing)} de {len(recorded)} fotos del registro no existen en Fotos: parece "
                   "que la fototeca se reconstruyó y cambió los uuid. No copié nada, para no duplicar todo.")
    jobs, absent = plan(items, assigned, rows, disk, root)
    needed = sum(source.stat().st_size for path, source, _ in jobs if path not in disk)
    if needed > shutil.disk_usage(root.parents[1]).free:
        raise Stop(f"No cabe en el disco: faltan por copiar {needed / 1e9:.1f} GB.")

    failures = []
    if simulate:
        print(f"por copiar: {len(jobs)} archivos, {needed / 1e9:.2f} GB (simulación, no escribí nada)")
        print("\n".join(path for path, _, _ in jobs))
    else:
        for path, source, item in jobs:
            try:
                row = copy_one(path, source, item, root)
            except OSError as error:
                failures.append(f"{path}: {error}")
                continue
            if row.state != "OK":
                failures.append(f"{path}: {row.state}")
            rows = [r for r in rows if r.path != path] + [row]
            write_safely(record, "".join("\t".join(r) + "\n" for r in rows))
        print(f"copiados: {len(jobs) - len(failures)} de {len(jobs)}, {needed / 1e9:.2f} GB")
        disk = files_on_disk(root)
    if absent:
        print(f"\noriginales sin descargar: {len(absent)}")
        print("\n".join(f"  {item.uuid} {item.name}" for item in absent))
    for heading, lines in differences(items, assigned, rows, disk).items():
        if lines:
            print(f"\n{heading}: {len(lines)}")
            print("\n".join(f"  {line}" for line in lines))
    if failures:
        raise Stop("Fallaron, vuelve a correr copiar:\n" + "\n".join(failures))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("nuevas").add_argument("folder")
    commands.add_parser("agregar").add_argument("tsv")
    borrar = commands.add_parser("borrar")
    borrar.add_argument("album")
    borrar.add_argument("approved", type=int)
    commands.add_parser("copiar").add_argument("--simular", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.command == "nuevas":
            new_items(args.folder)
        elif args.command == "agregar":
            add(args.tsv)
        elif args.command == "borrar":
            delete(args.album, args.approved)
        else:
            copy(args.simular)
    except (Stop, OSError, sqlite3.Error, subprocess.CalledProcessError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
