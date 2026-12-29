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
    assert len(out) < 10_000 and "[Rule 0]" in out and "[Rule 59]" in out and "* [Newest] - Short." in out
    (me / "index.md").write_bytes(b"\xef\xbb\xbf* [First](first.md) - One.\n- [Dash](dash.md) - bad byte \xe9\n")
    assert "[First]" in run() and "[Dash]" in run()
    for count in (200, 300, 2000):
        (me / "index.md").write_text("".join(f"* [Rule {n}](a-long-file-name-for-this-rule-{n}.md) - {'word ' * 40}\n" for n in range(count)), encoding="utf-8")
        assert len(run()) < 10_000 and f"[Rule {count - 1}] - word" in run(), count
print("ok")
