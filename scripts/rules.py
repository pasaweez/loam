"""SessionStart hook: print the index of wiki/me, so that a correction from the user works in the next session without a search."""
import os
from pathlib import Path

MAX_CHARS = 9_000  # Claude Code cuts hook output at 10,000 characters.


def fit(lines, room):
    """Cut the longest lines, never whole lines: the newest rule is often the last one."""
    width = max(map(len, lines))
    while sum(min(len(line), width) + 1 for line in lines) > room and width > 40:
        width -= 5
    return "\n".join(line if len(line) <= width else line[:width - 1] + "…" for line in lines)


def main():
    index = Path(os.environ.get("CLAUDE_PLUGIN_OPTION_WIKI_DIR") or "~/loam-wiki").expanduser() / "wiki/me/index.md"
    rules = [line for line in index.read_text(encoding="utf-8").splitlines() if line.startswith("* [")] if index.exists() else []
    if rules:
        print(f"How the user wants you to work, from {index}. Follow it. Open a page there when a line is cut or you need more.\n{fit(rules, MAX_CHARS)}")


if __name__ == "__main__":
    main()
