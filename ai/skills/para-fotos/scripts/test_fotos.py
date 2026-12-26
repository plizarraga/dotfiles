"""Runs fotos.py on a fake library and a fake disk, with fake osascript, swift and ffmpeg.

Run: python3 -m unittest discover -s ai/skills/para-fotos/scripts
"""
import contextlib
import hashlib
import io
import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import fotos

NOON = 1782043200 - 978307200  # 2026-06-21 12:00 UTC, in Apple seconds

OSASCRIPT = """
import os, sqlite3, sys
album, uuids = sys.argv[2], sys.argv[3:]
with open(os.environ["FAKE_LOG"], "a") as log:
    log.write(f"{album} {len(uuids)}\\n")
if os.environ.get("FAKE_FAIL"):
    sys.exit("tiempo agotado")
db = sqlite3.connect(os.environ["FAKE_DB"])
row = db.execute("select Z_PK from ZGENERICALBUM where ZTITLE=? and ZTRASHEDSTATE=0", [album]).fetchone()
pk = row[0] if row else db.execute("insert into ZGENERICALBUM values (null,?,2,0)", [album]).lastrowid
for uuid in uuids:
    db.execute("insert into Z_35ASSETS select ?,Z_PK,0 from ZASSET where ZUUID=?", [pk, uuid])
db.commit()
"""

SWIFT = """
import os, sqlite3, sys
if os.environ.get("FAKE_FAIL"):
    sys.exit("cancelado")
uuids = [line.split("\\t")[0] for line in open(sys.argv[3])]
db = sqlite3.connect(os.environ["FAKE_DB"])
db.executemany("update ZASSET set ZTRASHEDSTATE=1 where ZUUID=?", [[u] for u in uuids])
db.commit()
"""

# Either one thumbnail as raw pixels on stdout, or one sheet from raw pixels on stdin
FFMPEG = """
import sys
if sys.argv[-1] == "-":
    source = sys.argv[sys.argv.index("-i") + 1]
    if "rota" in open(source).read():
        sys.exit("ilegible")
    sys.stdout.buffer.write(b"\\x80" * 240 * 240 * 3)
else:
    open(sys.argv[-1], "wb").write(sys.stdin.buffer.read())
"""


class FotosTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.library = self.tmp / "Fotos.photoslibrary"
        self.disk = self.tmp / "disco"
        self.records = self.tmp / "registro"
        self.copy = self.disk / "4-archivo/fotos-icloud"
        self.record = self.records / "fotos-icloud-copia.tsv"
        for folder in (self.library / "database", self.disk, self.records, self.tmp / "bin"):
            folder.mkdir(parents=True)
        (self.records / "fotos-temas.txt").write_text("Perros\nAmigos y familia\n", encoding="utf-8")
        for name, body in (("osascript", OSASCRIPT), ("swift", SWIFT), ("ffmpeg", FFMPEG)):
            fake = self.tmp / "bin" / name
            fake.write_text(f"#!{sys.executable}\n{body}")
            fake.chmod(0o755)
        database = self.library / "database/Photos.sqlite"
        self.db = sqlite3.connect(database)
        self.addCleanup(self.db.close)
        self.db.executescript("""
            create table ZASSET (Z_PK integer primary key, ZUUID, ZDIRECTORY, ZFILENAME, ZDATECREATED,
                ZKIND, ZTRASHEDSTATE, ZHIDDEN, ZSAVEDASSETTYPE);
            create table ZADDITIONALASSETATTRIBUTES (ZASSET, ZORIGINALFILENAME, ZORIGINALFILESIZE, ZTIMEZONEOFFSET);
            create table ZGENERICALBUM (Z_PK integer primary key, ZTITLE, ZKIND, ZTRASHEDSTATE);
            create table Z_35ASSETS (Z_35ALBUMS, Z_3ASSETS, Z_FOK_3ASSETS);
            create table Z_34KEYASSETS (Z_34ALBUMSBEINGKEYASSETS, Z_3KEYASSETS);
        """)
        for patch in (
            mock.patch.dict(os.environ, {
                "FOTOS_FOTOTECA": str(self.library), "FOTOS_DISCO": str(self.disk),
                "FOTOS_REGISTRO": str(self.records), "FAKE_DB": str(database),
                "FAKE_LOG": str(self.tmp / "log"), "PATH": f"{self.tmp}/bin:{os.environ['PATH']}"}),
            mock.patch("os.path.ismount", lambda path: str(path) == str(self.disk) and self.disk.exists()),
            mock.patch.object(fotos, "ESPERA", 0),
        ):
            patch.start()
            self.addCleanup(patch.stop)

    def photo(self, uuid, *albums, name="IMG_1.HEIC", content=None, live=None, size=None, saved=3,
              trashed=0, hidden=0, kind=0, date=NOON, offset=0, downloaded=True):
        content = (content or uuid).encode()
        extension = Path(name).suffix.lower()
        folder = self.library / "originals" / uuid[0]
        folder.mkdir(parents=True, exist_ok=True)
        if downloaded:
            (folder / (uuid + extension)).write_bytes(content)
        if live:
            (folder / f"{uuid}_3.mov").write_bytes(live.encode())
        pk = self.db.execute("insert into ZASSET values (null,?,?,?,?,?,?,?,?)", [
            uuid, uuid[0], uuid + extension, date, kind, trashed, hidden, saved]).lastrowid
        self.db.execute("insert into ZADDITIONALASSETATTRIBUTES values (?,?,?,?)",
                        [pk, name, len(content) if size is None else size, offset])
        for album in albums:
            row = self.db.execute("select Z_PK from ZGENERICALBUM where ZTITLE=?", [album]).fetchone()
            album = row[0] if row else self.db.execute(
                "insert into ZGENERICALBUM values (null,?,2,0)", [album]).lastrowid
            self.db.execute("insert into Z_35ASSETS values (?,?,0)", [album, pk])
        self.db.commit()

    def run_cli(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            code = fotos.main([str(a) for a in args])
        return code, output.getvalue()

    def ok(self, *args):
        code, output = self.run_cli(*args)
        self.assertEqual(code, 0, output)
        return output

    def stops(self, *args):
        code, output = self.run_cli(*args)
        self.assertEqual(code, 1, output)
        return output

    def album(self, title):
        return {u for u, in self.db.execute(
            "select ZUUID from ZASSET a join Z_35ASSETS j on j.Z_3ASSETS=a.Z_PK "
            "join ZGENERICALBUM g on g.Z_PK=j.Z_35ALBUMS where ZTITLE=?", [title])}

    def alive(self):
        return {u for u, in self.db.execute("select ZUUID from ZASSET where ZTRASHEDSTATE=0")}

    def on_disk(self):
        return {str(p.relative_to(self.copy)): p.read_text() for p in self.copy.rglob("*") if p.is_file()}

    def rows(self):
        return [line.split("\t") for line in self.record.read_text(encoding="utf-8").splitlines()]

    def tsv(self, *rows):
        path = self.tmp / "temas.tsv"
        path.write_text("".join("\t".join(r) + "\n" for r in rows), encoding="utf-8")
        return path


class Nuevas(FotosTest):
    def test_lists_only_living_items_without_a_theme(self):
        self.photo("AAA", "Perros")
        self.photo("BBB", "WhatsApp", name="b.mov", kind=1, date=NOON + 60)
        self.photo("CCC", name="c\tc.jpg", offset=-13 * 3600)
        self.photo("DDD", trashed=1)
        self.photo("EEE", saved=4)
        self.photo("FFF", hidden=1)
        output = self.ok("nuevas", self.tmp / "salida")
        self.assertEqual((self.tmp / "salida/nuevas.tsv").read_text(encoding="utf-8").splitlines(), [
            "indice\tuuid\ttipo\tfecha\tnombre",
            "1\tCCC\tfoto\t2026-06-20 23:00\tc c.jpg",
            "2\tBBB\tvideo\t2026-06-21 12:01\tb.mov"])
        self.assertIn("2 nuevas", output)
        self.assertIn("1 ocultas", output)

    def test_sheets_hold_thirty_thumbnails_and_say_their_range(self):
        for i in range(31):
            self.photo(f"A{i:02}", date=NOON + i, name="rota.jpg" if i == 3 else "a.jpg",
                       content="rota" if i == 3 else None)
        output = self.ok("nuevas", self.tmp / "salida")
        sheets = {p.name: p.stat().st_size for p in (self.tmp / "salida").glob("*.jpg")}
        self.assertEqual(sheets, {"hoja-0001-0030.jpg": 1440 * 1200 * 3, "hoja-0031-0031.jpg": 1440 * 240 * 3})
        self.assertIn("sin miniatura: 4", output)

    def test_keeps_an_earlier_output(self):
        (self.tmp / "salida").mkdir()
        (self.tmp / "salida/nuevas.tsv").write_text("x")
        self.assertIn("vacía", self.stops("nuevas", self.tmp / "salida"))

    def test_stops_when_the_album_table_is_unknown(self):
        self.db.execute("alter table Z_35ASSETS rename to OTRA")
        self.assertIn("álbumes", self.stops("nuevas", self.tmp / "salida"))


class Agregar(FotosTest):
    def test_creates_the_album_and_adds_in_batches_only_what_is_missing(self):
        self.photo("X00", "Perros")
        for i in range(30):
            self.photo(f"A{i:02}")
        rows = self.tsv(("Perros", "X00"), *(("Amigos y familia", f"A{i:02}") for i in range(30)))
        self.ok("agregar", rows)
        self.assertEqual(self.album("Amigos y familia"), {f"A{i:02}" for i in range(30)})
        self.ok("agregar", rows)
        self.assertEqual((self.tmp / "log").read_text(), "Amigos y familia 25\nAmigos y familia 5\n")

    def test_accepts_the_proposal_albums(self):
        self.photo("AAA")
        self.ok("agregar", self.tsv(("Basura propuesta", "AAA")))
        self.assertEqual(self.album("Basura propuesta"), {"AAA"})

    def test_adds_nothing_when_a_row_is_wrong(self):
        self.photo("AAA")
        self.photo("BBB", "Perros")
        self.photo("CCC", trashed=1)
        for row, reason in ((("Gatitos", "AAA"), "Gatitos"), (("Perros", "ZZZ"), "ZZZ"),
                            (("Perros", "CCC"), "CCC"), (("Amigos y familia", "BBB"), "BBB"),
                            (("Basura propuesta", "BBB"), "BBB"), (("Amigos y familia", "AAA"), "AAA")):
            self.assertIn(reason, self.stops("agregar", self.tsv(("Perros", "AAA"), row)))
        self.assertFalse((self.tmp / "log").exists())

    def test_reports_what_photos_did_not_add(self):
        self.photo("AAA")
        with mock.patch.dict(os.environ, {"FAKE_FAIL": "1"}):
            output = self.stops("agregar", self.tsv(("Perros", "AAA")))
        self.assertIn("faltan 1", output)
        self.assertIn("tiempo agotado", output)


class Borrar(FotosTest):
    def test_trashes_exactly_the_album_and_records_it(self):
        self.photo("AAA", "Basura propuesta", name="a.jpg")
        self.photo("BBB", "Basura propuesta", name="b.jpg", date=NOON + 1)
        self.photo("CCC")
        self.ok("borrar", "Basura propuesta", 2)
        self.assertEqual(self.alive(), {"CCC"})
        log, = self.records.glob("*basura-propuesta-eliminadas*.tsv")
        self.assertEqual([line.split("\t")[0] for line in log.read_text().splitlines()], ["AAA", "BBB"])

    def test_refuses_another_count_a_theme_or_any_other_album(self):
        self.photo("AAA", "Basura propuesta")
        self.photo("BBB", "Perros")
        self.photo("CCC", "Vacaciones")
        self.assertIn("tiene 1", self.stops("borrar", "Basura propuesta", 2))
        self.stops("borrar", "Perros", 1)
        self.stops("borrar", "Vacaciones", 1)
        self.stops("borrar", "Por revisar", 0)
        self.assertEqual(self.alive(), {"AAA", "BBB", "CCC"})

    def test_refuses_a_photo_that_also_has_a_theme(self):
        self.photo("AAA", "Basura propuesta", "Perros")
        self.assertIn("AAA", self.stops("borrar", "Basura propuesta", 1))
        self.assertEqual(self.alive(), {"AAA"})

    def test_a_cancelled_deletion_leaves_no_record(self):
        self.photo("AAA", "Basura propuesta")
        with mock.patch.dict(os.environ, {"FAKE_FAIL": "1"}):
            self.assertIn("cancelado", self.stops("borrar", "Basura propuesta", 1))
        self.assertEqual(list(self.records.glob("*eliminadas*")), [])


class Copiar(FotosTest):
    def test_copies_with_the_theme_the_date_and_the_live_video(self):
        self.photo("AAA", "Amigos y familia", name="IMG_1.HEIC", live="mueve")
        self.photo("BBB", "Perros", name="2026-06-21 Paseo ñandú.JPG")
        self.photo("CCC", "Perros", name="2019-01-02 Viejo.jpg")
        self.ok("copiar")
        self.assertEqual(self.on_disk(), {
            "amigos-y-familia/2026-06-21-img-1.heic": "AAA",
            "amigos-y-familia/2026-06-21-img-1-live.mov": "mueve",
            "perros/2026-06-21-paseo-nandu.jpg": "BBB",
            "perros/2019-01-02-viejo.jpg": "CCC"})
        self.assertIn(["amigos-y-familia/2026-06-21-img-1-live.mov", "AAA", "5",
                       hashlib.sha256(b"mueve").hexdigest(), "OK"], self.rows())
        self.assertEqual(len(self.rows()), 4)
        self.assertEqual((self.copy / "perros/2026-06-21-paseo-nandu.jpg").stat().st_mtime, 1782043200)

    def test_a_second_run_copies_only_the_new_photo(self):
        self.photo("AAA", "Perros")
        self.ok("copiar")
        first = self.rows()
        self.photo("BBB", "Perros")  # same name and day
        self.ok("copiar")
        self.assertEqual(self.rows()[:1], first)
        self.assertEqual(self.on_disk(), {"perros/2026-06-21-img-1.heic": "AAA",
                                          "perros/2026-06-21-img-1-02.heic": "BBB"})
        self.assertIn("copiados: 0", self.ok("copiar"))

    def test_a_live_video_that_arrives_later_goes_next_to_its_photo(self):
        self.photo("AAA", "Perros")
        self.photo("BBB", "Perros")
        self.ok("copiar")
        (self.library / "originals/B/BBB_3.mov").write_text("mueve")
        self.ok("copiar")
        self.assertEqual(self.on_disk()["perros/2026-06-21-img-1-02-live.mov"], "mueve")

    def test_never_overwrites_a_file_that_is_not_in_the_record(self):
        self.photo("AAA", "Perros", name="a.jpg")
        self.photo("BBB", "Perros", name="b.jpg")
        (self.copy / "perros").mkdir(parents=True)
        (self.copy / "perros/2026-06-21-a.jpg").write_text("otra")
        (self.copy / "perros/2026-06-21-b.jpg").write_text("BBB")  # an interrupted run
        (self.copy / "perros/2025-01-01-pedro.jpg").write_text("suya")
        self.photo("CCC", "Perros", name="c.jpg")
        self.record.write_text(f"perros/2026-06-21-c.jpg\tCCC\t3\t{hashlib.sha256(b'CCC').hexdigest()}\tOK\n")
        (self.copy / "perros/2026-06-21-c.jpg").write_text("CCC")
        output = self.ok("copiar")
        self.assertEqual(self.on_disk(), {
            "perros/2026-06-21-a.jpg": "otra", "perros/2026-06-21-a-02.jpg": "AAA",
            "perros/2026-06-21-b.jpg": "BBB", "perros/2026-06-21-c.jpg": "CCC",
            "perros/2025-01-01-pedro.jpg": "suya"})
        self.assertEqual(len(self.rows()), 3)
        self.assertIn("perros/2025-01-01-pedro.jpg", output)

    def test_reports_the_differences_and_changes_nothing(self):
        self.photo("AAA", "Perros", name="a.jpg")
        self.photo("BBB", "Perros", name="b.jpg")
        self.photo("CCC", "Perros", name="c.jpg")
        self.photo("FFF", "Perros", name="f.jpg")
        self.photo("GGG", "Perros", name="g.jpg")
        self.ok("copiar")
        (self.copy / "perros/2026-06-21-c.jpg").unlink()
        (self.copy / "perros/._2026-06-21-a.jpg").write_text("AppleDouble")
        (self.copy / "perros/2026-06-21-g.jpg").write_text("dañada")
        self.db.execute("update ZASSET set ZTRASHEDSTATE=1 where ZUUID='AAA'")
        self.db.execute("update Z_35ASSETS set Z_35ALBUMS=9 where Z_3ASSETS=2")
        self.db.execute("insert into ZGENERICALBUM values (9,'Amigos y familia',2,0)")
        self.photo("DDD", "Perros", "Amigos y familia", name="d.jpg")
        self.photo("EEE", name="e.jpg")
        before, record = self.on_disk(), self.rows()
        output = self.ok("copiar")
        self.assertEqual((self.on_disk(), self.rows()), (before, record))
        section = dict(block.split(": ", 1) for block in output.strip().split("\n\n"))
        self.assertIn("2026-06-21-a.jpg", section["en el disco, ya no en Fotos"])
        self.assertIn("2026-06-21-b.jpg", section["cambiaron de tema"])
        self.assertIn("DDD", section["en más de un tema"])
        self.assertIn("EEE", section["sin tema"])
        self.assertIn("2026-06-21-c.jpg", section["en el registro, no en el disco"])
        self.assertIn("2026-06-21-g.jpg", section["tamaño distinto en el disco"])
        self.assertNotIn("._", output)

    def test_an_original_that_is_not_downloaded_is_reported(self):
        self.photo("AAA", "Perros", downloaded=False)
        self.photo("BBB", "Perros", size=999)
        output = self.ok("copiar")
        self.assertIn("originales sin descargar: 2", output)
        self.assertEqual(self.on_disk(), {})

    def test_a_bad_copy_is_recorded_and_copied_again_with_another_name(self):
        self.photo("AAA", "Perros", name="a.jpg")
        real = fotos.sha256

        def bad(path, **options):
            if options.get("sin_cache"):
                Path(path).write_text("mal")
            return real(path, **options)

        with mock.patch.object(fotos, "sha256", bad):
            self.assertIn("DISTINTO", self.stops("copiar"))
        self.assertEqual(self.rows()[0][4], "DISTINTO")
        self.assertIn("copias dañadas: 1", self.ok("copiar"))
        self.assertEqual([(r[0], r[4]) for r in self.rows()], [
            ("perros/2026-06-21-a.jpg", "DISTINTO"), ("perros/2026-06-21-a-02.jpg", "OK")])

    def test_stops_when_the_library_was_rebuilt(self):
        self.photo("AAA", "Perros")
        self.record.write_text("".join(f"perros/{u}.jpg\t{u}\t1\tx\tOK\n" for u in ("AAA", "V1", "V2")))
        self.assertIn("reconstru", self.stops("copiar"))
        self.assertEqual(len(self.rows()), 3)

    def test_stops_when_the_record_is_lost_but_the_copy_exists(self):
        self.photo("AAA", "Perros")
        self.ok("copiar")
        self.record.unlink()
        self.assertIn("registro", self.stops("copiar"))

    def test_the_disk_must_be_mounted(self):
        self.photo("AAA", "Perros")
        self.disk.rename(self.tmp / "otro")
        self.assertIn("pendiente", self.stops("copiar"))
        self.assertFalse(self.disk.exists())

    def test_simular_writes_nothing(self):
        self.photo("AAA", "Perros")
        self.assertIn("perros/2026-06-21-img-1.heic", self.ok("copiar", "--simular"))
        self.assertFalse(self.copy.exists() or self.record.exists())


if __name__ == "__main__":
    unittest.main()
