"""python3 scripts/test_rules.py"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

with tempfile.TemporaryDirectory() as folder:
    def run():
        return subprocess.run([sys.executable, Path(__file__).with_name("rules.py")], env={**os.environ, "CLAUDE_PLUGIN_OPTION_WIKI_DIR": folder},
                              capture_output=True, text=True, check=True).stdout
    assert run() == ""  # no wiki yet
    me = Path(folder, "wiki/me")
    me.mkdir(parents=True)
    (me / "index.md").write_text("# me\n")
    assert run() == ""  # no rules yet
    (me / "index.md").write_text("# me\n" + "".join(f"* [Rule {n}](rule-{n}.md) - {'word ' * 60}\n" for n in range(60)) + "* [Newest](newest.md) - Short.\n", encoding="utf-8")
    out = run()
    assert len(out) < 10_000 and "[Rule 0]" in out and "[Rule 59]" in out and "* [Newest](newest.md) - Short." in out
print("ok")
