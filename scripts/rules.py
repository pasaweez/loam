"""SessionStart hook: print the index of wiki/me, so that a correction from the user works in the next session without a search."""
import os
import re
import sys
from pathlib import Path

MAX_CHARS = 9_000  # Claude Code shows only a short preview of hook output over 10,000 characters.


def fit(lines, room=MAX_CHARS):
    """When the list is too long, drop the file names, then cut the longest lines. Never drop the newest rule."""
    if sum(len(line) + 1 for line in lines) <= room:
        return "\n".join(lines)
    lines = [re.sub(r"\]\([^)]*\)", "]", line, count=1) for line in lines][-room // 60:]
    width = max(map(len, lines))
    while sum(min(len(line), width) + 1 for line in lines) > room:
        width -= 5
    return "\n".join(line if len(line) <= width else line[:width - 1] + "…" for line in lines)


def main():
    try:
        index = Path(os.environ.get("CLAUDE_PLUGIN_OPTION_WIKI_DIR") or "~/loam-wiki").expanduser() / "wiki/me/index.md"
        text = index.read_text(encoding="utf-8-sig", errors="replace")
    except (OSError, RuntimeError):
        return  # no wiki yet
    rules = [line for line in text.splitlines() if re.match(r"[*-] \[", line)]
    if rules:
        sys.stdout.reconfigure(encoding="utf-8")
        print(f"How the user wants you to work, from {index}. Follow it. Open a page there when a line is cut or you need more.\n{fit(rules)}")


if __name__ == "__main__":
    main()
