"""Give /loam:gather the notes that Claude Code's auto memory wrote in all projects.

memories.py list         write the notes that are new or changed since the last `done` to a private folder, in parts
memories.py done FOLDER  remember the notes of that folder as read, and delete the folder
"""
import hashlib
import json
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills/wrap-up/scripts"))
from transcript import PART_CHARS, SECRET  # noqa: E402

DATA = Path(os.environ.get("CLAUDE_PLUGIN_DATA") or "~/.claude/plugins/data/loam-loam").expanduser()
SEEN = DATA / "gathered.json"  # path of a note: hash of its text


def seen():
    return json.loads(SEEN.read_text(encoding="utf-8")) if SEEN.exists() else {}


def new_notes():
    home = Path(os.environ.get("CLAUDE_CONFIG_DIR") or "~/.claude").expanduser()
    old = seen()
    for path in sorted(home.glob("projects/*/memory/**/*.md")):
        if path.name == "MEMORY.md":  # only an index of the others
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        digest = hashlib.sha256(text.encode()).hexdigest()
        if old.get(str(path)) != digest:
            yield path, digest, text


def write_list():
    parts, found = [""], {}
    for path, digest, text in new_notes():
        found[str(path)] = digest
        day = time.strftime("%Y-%m-%d", time.localtime(path.stat().st_mtime))
        note = f"\n=== {path.name} | project folder {path.parts[path.parts.index('projects') + 1]} | file changed {day}\n{SECRET.sub('[secret]', text)}\n"
        if parts[-1] and len(parts[-1]) + len(note) > PART_CHARS:
            parts.append("")
        parts[-1] += note
    if not found:
        return print("No new notes.")
    folder = Path(tempfile.mkdtemp(prefix="loam-gather-"))  # only this user can read it
    (folder / "notes.json").write_text(json.dumps(found), encoding="utf-8")
    print(f"{len(found)} notes in {folder}")
    for number, part in enumerate(parts, 1):
        (folder / f"part-{number:02}.md").write_text(part, encoding="utf-8")
        print(folder / f"part-{number:02}.md", len(part), "characters")


def done(folder):
    folder = Path(folder)
    if not folder.name.startswith("loam-gather-"):
        sys.exit("This is not a folder from `list`.")
    # The hashes from `list`, not of the files now: a note that changed since then is read next time.
    found = json.loads((folder / "notes.json").read_text(encoding="utf-8"))
    DATA.mkdir(parents=True, exist_ok=True)
    SEEN.write_text(json.dumps({**seen(), **found}, indent=1), encoding="utf-8")
    shutil.rmtree(folder)
    print(f"{len(found)} notes are marked as read.")


if __name__ == "__main__":
    done(sys.argv[2]) if sys.argv[1:2] == ["done"] else write_list()
