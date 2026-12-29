#!/usr/bin/env python3
"""Search the wiki. find.py WIKI_ROOT WORD [WORD ...] prints the best pages, best first.

Give 4 to 8 topic words, not a sentence. Standard library only; the index is built in memory each time.
"""
import re
import sqlite3
import sys
from pathlib import Path


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    wiki, words = Path(sys.argv[1]).expanduser() / "wiki", sys.argv[2:]
    c = sqlite3.connect(":memory:")
    c.execute("create virtual table page using fts5(head, body, path unindexed)")
    for p in wiki.rglob("*.md"):
        text = p.read_text(encoding="utf-8", errors="ignore")
        if p.name in ("index.md", "log.md"):
            continue
        match = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
        front, body = match.groups() if match else ("", text)
        if re.search(r"^status: *deprecated", front, re.M):
            continue
        get = lambda key: (re.search(rf"^{key}: *(.*)$", front, re.M) or ["", ""])[1].strip("\"'")
        c.execute("insert into page values(?,?,?)", (f"{get('title')}: {get('description')} [{p.stem}] {get('tags')}", body, str(p)))
    score = {}
    terms = " OR ".join('"' + w.replace('"', " ") + '"' for w in words if re.search(r"\w", w))
    if terms:
        score = {i: -s for i, s in c.execute("select rowid, bm25(page,4,1) from page where page match ?", (terms,))}
    for w in words:  # SQLite cannot split Thai, Chinese, or Japanese words, so match those as plain text too
        if not w.isascii():
            for (i,) in c.execute("select rowid from page where instr(head || body, ?)", (w,)):
                score[i] = score.get(i, 0) + 2
    for i in sorted(score, key=score.get, reverse=True)[:5]:
        head, path = c.execute("select head, path from page where rowid=?", (i,)).fetchone()
        print(f"{path} | {head.split(' [')[0][:200]}")
    if not score:
        print("No page matches. Try other words once.")


if __name__ == "__main__":
    main()
