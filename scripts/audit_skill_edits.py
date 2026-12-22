"""Lists the skills installed by `npx skills` that were edited locally. Used by audit-skills.sh; writes nothing.

For GitHub sources, `skillFolderHash` in the lock is the git tree hash of the skill's folder upstream. The
installer does not always deliver that exact tree (it drops metadata.json, resolves symlinks and has served
stale copies), so a different hash alone is not an edit: something must also have changed after the install.

Usage: audit_skill_edits.py <lock file> <skills folder>
"""
import hashlib
import json
import os
import re
import stat
import sys
from datetime import datetime

# Left behind by the OS, Python or git, never part of an edit
JUNK = {b".DS_Store", b"Thumbs.db", b"desktop.ini", b".git", b"__pycache__", b"__pypackages__"}


def is_junk(name):
    return name in JUNK or name.startswith(b"._")


def git_hash(kind, data):
    return hashlib.sha1(b"%s %d\0" % (kind, len(data)) + data).digest()


def tree_hash(folder, skip_junk):
    """Git tree hash of a folder, or None without files. Computed here so no git config or repo affects it."""
    entries = []
    for name in os.listdir(folder):
        if skip_junk and is_junk(name):
            continue
        path = os.path.join(folder, name)
        mode = os.lstat(path).st_mode
        if stat.S_ISDIR(mode):
            digest = tree_hash(path, skip_junk)
            if digest:
                # Git sorts a folder as if its name ended in "/"
                entries.append((name + b"/", b"40000", name, digest))
        elif stat.S_ISLNK(mode):
            entries.append((name, b"120000", name, git_hash(b"blob", os.readlink(path))))
        elif stat.S_ISREG(mode):
            with open(path, "rb") as file:
                digest = git_hash(b"blob", file.read())
            entries.append((name, b"100755" if mode & 0o100 else b"100644", name, digest))
    if not entries:
        return None
    return git_hash(b"tree", b"".join(b"%s %s\0%s" % entry[1:] for entry in sorted(entries)))


def last_change(folder):
    """Latest mtime in a folder. A folder holding junk is not counted: the junk may be what changed it."""
    names = os.listdir(folder)
    times = [0 if any(map(is_junk, names)) else os.lstat(folder).st_mtime]
    for name in names:
        if is_junk(name):
            continue
        path = os.path.join(folder, name)
        info = os.lstat(path)
        times.append(last_change(path) if stat.S_ISDIR(info.st_mode) else info.st_mtime)
    return max(times)


def audit(entry, folder):
    """Return ("clean" | "edited" | "unknown", reason)."""
    if not isinstance(entry, dict):
        return "unknown", "malformed lock entry"
    expected = entry.get("skillFolderHash")
    if not isinstance(expected, str) or not re.fullmatch("[0-9a-f]{40}", expected):
        return "unknown", "the lock has no git tree hash"
    if os.path.islink(folder):
        return "unknown", "a link, not an installed copy"
    if not os.path.isdir(folder):
        return "unknown", "not installed in ~/.agents/skills"
    # With junk first: a skill may ship a file with one of those names
    for skip_junk in (False, True):
        digest = tree_hash(folder, skip_junk)
        if digest and digest.hex() == expected:
            return "clean", ""
    if str(entry.get("skillPath")).lower() == "skill.md":
        return "unknown", "installed from a repo root, where the lock can hold a commit hash"
    try:
        installed = datetime.fromisoformat(entry["updatedAt"].replace("Z", "+00:00")).timestamp()
    except (KeyError, AttributeError, ValueError):
        return "unknown", "differs from the lock, which has no valid install date"
    if last_change(folder) > installed + 1:
        return "edited", ""
    return "unknown", "differs from the lock, but no change since the install was found"


def main(lock, skills_dir):
    try:
        with open(lock, encoding="utf-8") as file:
            skills = json.load(file)["skills"]
        names = sorted(skills.keys())
    except FileNotFoundError:
        print("Skipped: ~/.agents/.skill-lock.json not found.")
        return
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        print("Skipped: cannot read ~/.agents/.skill-lock.json.")
        return

    counts = {"clean": 0, "edited": 0, "unknown": 0}
    for name in names:
        try:
            result, reason = audit(skills[name], os.fsencode(os.path.join(skills_dir, name)))
        except (OSError, ValueError) as error:
            result, reason = "unknown", f"cannot read it: {error}"
        counts[result] += 1
        if result == "edited":
            print(f"EDITED     {name}")
        elif result == "unknown":
            print(f"UNKNOWN    {name} ({reason})")
    if not counts["edited"]:
        print(f"No local edits in the {counts['clean']} skills that match the lock.")


if __name__ == "__main__":
    main(*sys.argv[1:])
