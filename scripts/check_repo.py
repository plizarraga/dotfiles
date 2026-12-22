"""File checks used by check.sh. Prints one line per problem and exits 1 if there is any.

Usage: check_repo.py config | imports | skills <file with the NUL-separated tracked paths>
"""
import glob
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = "ai/opencode/opencode.jsonc"
RULES = "ai/claude/CLAUDE.md"
READMES = ("README.md", "README.es.md")
# Example names in the "Creating a new skill" section
PLACEHOLDERS = {"my-skill", "mi-skill"}
STRING = r'"(?:\\.|[^"\\\n])*"'


def load_jsonc(path):
    """Parse JSONC. Comments become blanks, so error positions match the file."""
    def blank(match):
        text = match.group()
        return text if text[0] == '"' else re.sub(r"[^\n]", " ", text)

    text = (ROOT / path).read_text(encoding="utf-8")
    text = re.sub(STRING + r"|//[^\n]*|/\*.*?\*/", blank, text, flags=re.S)
    text = re.sub(STRING + r"|(?<=[\]}\"\w])(\s*),(?=\s*[\]}])",
                  lambda m: m.group() if m.group(1) is None else m.group(1) + " ", text)
    return json.loads(text)


def check_config():
    try:
        load_jsonc(CONFIG)
    except (OSError, ValueError) as error:
        yield f"{CONFIG}: {error}"


def missing(source, path):
    """Why a path that `source` loads cannot be found in this repo, or None."""
    if path.startswith("~/dotfiles/"):
        base, relative = ROOT, path[len("~/dotfiles/"):]
    elif path.startswith(("~", "/")):
        return f"{source}: {path} is outside this repo, so a clean machine does not have it"
    else:
        base, relative = (ROOT / source).parent, path
    if any(Path(p).is_file() for p in glob.glob(f"{glob.escape(str(base))}/{relative}", recursive=True)):
        return None
    return f"{source}: {path} does not exist"


def check_imports():
    try:
        rules = (ROOT / RULES).read_text(encoding="utf-8")
    except OSError as error:
        yield f"{RULES}: {error}"
    else:
        # Claude Code ignores an @path inside code
        prose = re.sub(r"^```.*?^```|`[^`\n]*`", "", rules, flags=re.S | re.M)
        for path in re.findall(r"(?:^|(?<=\s))@(\S+)", prose):
            yield missing(RULES, path.rstrip(".,;:)"))
    try:
        instructions = load_jsonc(CONFIG).get("instructions", [])
    except (OSError, ValueError):
        return  # the config check reports it
    for path in instructions:
        if not path.startswith(("http://", "https://")):
            yield missing(CONFIG, path)


def tree_skills(text):
    """Names nested under the first `skills/` entry of the structure tree, which is ai/skills/."""
    names, parent = set(), None
    for line in text.splitlines():
        entry = re.match(r"([│ ]*)[├└]── ([^\s/]+)", line)
        if parent is None:
            if entry and entry[2] == "skills":
                parent = len(entry[1])
        elif entry and len(entry[1]) > parent:
            names.add(entry[2])
        else:
            break
    return names


def table_skills(text):
    """First cell of each row in the table that links to ai/skills/."""
    for table in re.findall(r"(?:^\|.*\n?)+", text, flags=re.M):
        if "](ai/skills/" in table:
            cells = [row.split("|")[1].strip() for row in table.splitlines()[2:]]
            return {re.sub(r"^\[?`?([^`\]]*).*", r"\1", cell) for cell in cells}
    return set()


def check_skills(tracked_file):
    tracked = Path(tracked_file).read_text(encoding="utf-8").split("\0")
    skills = {m[1] for m in (re.fullmatch(r"ai/skills/([^/]+)/SKILL\.md", p) for p in tracked) if m}
    for readme in READMES:
        try:
            text = (ROOT / readme).read_text(encoding="utf-8")
        except OSError as error:
            yield f"{readme}: {error}"
            continue
        listed = {"tree": tree_skills(text), "skills table": table_skills(text)}
        for place, names in listed.items():
            for name in sorted(skills - names):
                yield f"{readme}: the {place} does not list the skill {name}"
            for name in sorted(names - skills):
                yield f"{readme}: the {place} lists {name}, which is not a tracked skill"
        # Only ai/skills/<name> paths: other skill names in the text can be third-party ones
        paths = set(re.findall(r"ai/skills/(\w[\w.-]*)", text)) - PLACEHOLDERS
        for name in sorted(paths - skills):
            yield f"{readme}: ai/skills/{name} is not a tracked skill"


CHECKS = {"config": check_config, "imports": check_imports, "skills": check_skills}
problems = [p for p in CHECKS[sys.argv[1]](*sys.argv[2:]) if p]
print("\n".join(problems))
sys.exit(bool(problems))
