"""Run: python3 scripts/test_find.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

FIND = Path(__file__).with_name("find.py")
with tempfile.TemporaryDirectory() as root:
    wiki = Path(root) / "wiki"
    wiki.mkdir()
    page = "---\ntype: Lesson\ntitle: {}\ndescription: {}\n{}---\n\n{}\n"
    (wiki / "cache.md").write_text(page.format("Cache in a worktree", "Where the cache goes", "", "text"), encoding="utf-8")
    (wiki / "other.md").write_text(page.format("Other", "Another topic", "", "one cache word, สวัสดีครับบอส"), encoding="utf-8")
    (wiki / "old.md").write_text(page.format("Cache in a worktree", "Old", "status: deprecated\n", "text"), encoding="utf-8")
    (wiki / "plain.md").write_text("no frontmatter, only a zebra\nstatus: deprecated is only text here", encoding="utf-8")
    (wiki / "index.md").write_text("* [Cache](cache.md)", encoding="utf-8")

    def find(*words):
        out = subprocess.run([sys.executable, FIND, root, *words], capture_output=True, text=True, check=True).stdout
        return [Path(line.split(" | ")[0]).name for line in out.splitlines()]

    assert find("worktree", "cache") == ["cache.md", "other.md"], "title first, no index, no deprecated page"
    assert find("บอส") == ["other.md"], "a Thai word inside a longer run of text"
    assert find("zebra") == ["plain.md"], "a page without frontmatter"
    assert find('"', "(", "zebra") == ["plain.md"], "search syntax in a word does no harm"
    assert find("nothinghere") == ["No page matches. Try other words once."]
print("ok")
