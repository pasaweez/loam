"""python3 scripts/test_memories.py"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as home, tempfile.TemporaryDirectory() as data:
    def run(*args):
        return subprocess.run([sys.executable, Path(__file__).with_name("memories.py"), *args], capture_output=True, text=True,
                              env={**os.environ, "CLAUDE_CONFIG_DIR": home, "CLAUDE_PLUGIN_DATA": data}).stdout
    assert run("list") == "No new notes.\n"
    memory = Path(home, "projects/-work-shop/memory")
    memory.mkdir(parents=True)
    (memory / "MEMORY.md").write_text("- index only\n")
    (memory / "a.md").write_text("rule A, key ghp_abcdefghijklmnop1234\n")
    (memory / "b.md").write_text("rule B " + "x" * 50_000)
    lines = run("list").splitlines()
    folder = Path(lines[0].split(" notes in ")[1])
    text = "".join(p.read_text() for p in folder.glob("part-*.md"))
    assert lines[0].startswith("2 notes") and len(lines) == 3 and "rule A" in text and "-work-shop" in text
    assert "ghp_" not in text and "index only" not in text
    (memory / "a.md").write_text("rule A2\n")  # changed while the skill was at work
    assert "2 notes" in run("done", str(folder)) and not folder.exists()
    again = run("list")
    assert again.startswith("1 notes"), again
    run("done", again.split("\n")[0].split(" notes in ")[1])
    assert run("list") == "No new notes.\n"
    assert run("done", str(memory)) == "" and memory.exists()
print("ok")
