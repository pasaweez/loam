"""Auto-save with a fake `claude`: what is read, marked, committed, and what happens after a failure or a copied session."""
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
FAKE = '''#!/usr/bin/env python3
import json, os, sys
text = sys.stdin.read()
open(os.environ["SEEN"], "a").write(text + "\\n=====\\n")
if os.environ.get("FAIL"): sys.exit("no login")
os.makedirs("wiki", exist_ok=True)
open("wiki/new.md", "a").write("fact\\n")
print(json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Write", "input": {"file_path": os.getcwd() + "/wiki/new.md"}}]}}))
print(json.dumps({"type": "system", "message": "some notice"}))
print(json.dumps({"type": "result", "subtype": "success", "result": "saved", "total_cost_usd": 0.1, "usage": {}}))
'''

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    wiki, seen, chat = tmp / "wiki-repo", tmp / "seen", tmp / "s1.jsonl"
    (tmp / "bin").mkdir(), wiki.mkdir(), seen.touch()
    (tmp / "bin/claude").write_text(FAKE), (tmp / "bin/claude").chmod(0o755)
    env = {**os.environ, "PATH": f"{tmp}/bin:{os.environ['PATH']}", "SEEN": str(seen), "CLAUDE_PLUGIN_DATA": str(tmp / "data"),
           "CLAUDE_PLUGIN_OPTION_WIKI_DIR": str(wiki), "CLAUDE_PLUGIN_OPTION_AUTO_SAVE": "true"}
    env.pop("LOAM_AUTOSAVE", None)
    git = lambda *a: subprocess.run(["git", "-C", str(wiki), *a], capture_output=True, text=True, check=True).stdout
    git("init", "-q"), git("config", "user.email", "t@example.com"), git("config", "user.name", "t")
    (wiki / "CLAUDE.md").write_text("rules\n"), git("add", "-A"), git("commit", "-qm", "init")
    (wiki / "mine.md").write_text("not from auto-save\n")

    def say(kind, text, minute, file=chat):
        with open(file, "a") as f:
            f.write(json.dumps({"type": kind, "timestamp": f"2026-01-01T00:{minute:02}:00Z", "cwd": "/x/proj", "message": {"content": text}}, separators=(",", ":")) + "\n")

    def run(*args, stdin=None, **more):
        return subprocess.run([sys.executable, str(HERE / "autosave.py"), *map(str, args)], input=stdin, env={**env, **more}, capture_output=True, text=True)

    say("user", "first question", 1), say("assistant", "A" * 100 + " key ghp_" + "a1B2" * 9, 2)
    assert run("save", chat, 5000).returncode == 0 and not seen.read_text(), "too short: no run"

    assert run("save", chat, 50, FAIL="1").returncode, "a failure is an error"
    assert "no login" in (tmp / "data/problem").read_text() and not (tmp / "data/marks").exists()
    start = json.dumps({"hook_event_name": "SessionStart", "transcript_path": str(chat)})
    assert "no login" in run("hook", stdin=start).stdout, "the next session hears about it"

    seen.write_text("")
    assert run("save", chat, 50).returncode == 0
    text = seen.read_text()
    assert "first question" in text and "ghp_" not in text and "[secret]" in text and '"proj"' in text
    assert git("show", "--name-only", "--format=").split() == ["wiki/new.md"] and "?? mine.md" in git("status", "--short")
    assert not run("hook", stdin=start).stdout
    (wiki / "wiki/index.md").write_text("line\n" * 201)
    assert "201 lines" in run("hook", stdin=start).stdout, "a long index is reported"
    (wiki / "wiki/index.md").unlink()

    seen.write_text("")
    run("save", chat, 50)
    assert not seen.read_text(), "nothing new: no run"

    copy = tmp / "s2.jsonl"  # T3 Code copies the session, compacts the copy, and goes on there
    copy.write_text(chat.read_text()), say("assistant", "second fact " + "B" * 100, 5, copy)
    run("save", copy, 50)
    assert "second fact" in seen.read_text() and "first question" not in seen.read_text()

    seen.write_text("")
    say("assistant", "third fact " + "C" * 70_000, 7, copy)
    event = json.dumps({"hook_event_name": "Stop", "transcript_path": str(copy)})
    run("hook", stdin=event, LOAM_AUTOSAVE="1"), run("hook", stdin=event, CLAUDE_PLUGIN_OPTION_AUTO_SAVE="false")
    time.sleep(0.5)
    assert not seen.read_text(), "off, and never from its own background run"
    before = time.time()
    run("hook", stdin=event)
    assert time.time() - before < 1
    for _ in range(50):
        if len((tmp / "data/autosave.jsonl").read_text().splitlines()) == 3:
            break
        time.sleep(0.1)
    assert "third fact" in seen.read_text()
print("ok")
