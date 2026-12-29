"""Turn a Claude Code session transcript into short text files that hold the whole session.

Usage: python3 transcript.py SESSION_ID

The transcript file keeps every message, also the ones that a compaction removed from the
context. This keeps what people and Claude said, agent reports, answers to questions, and
errors. It cuts other tool output to one line for each call.
"""
import json
import os
import re
import sys
import tempfile
from pathlib import Path

PART_CHARS = 40_000  # One Read call holds at most 25,000 tokens.
FULL_RESULT_TOOLS = ("Agent", "Task", "AskUserQuestion", "SubagentHandback")
SECRET = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----"
    r"|\b(?:sk-|gh[pousr]_|github_pat_|xox[abprs]-|AKIA|AIza)[\w-]{12,}"
    r"|\beyJ[\w-]{10,}\.[\w-]{10,}\.[\w-]+"
    r"|(?<=Bearer )[\w.~+/-]{16,}=*",
    re.S,
)
# Claude Code adds these itself. Other hidden messages hold agent reports and the words after a slash command.
NOISE = ("Base directory for this skill:", "<local-command-", "[Image:")
NO_REPORT = ("Async agent launched", "This agent's report was delivered")
REMINDER = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)


def text_of(content):
    if isinstance(content, str):
        return content
    return "\n".join(b.get("text", "") for b in content or [] if b.get("type") == "text")


def shorten(text, limit):
    text = " ".join(text.split())
    return text if len(text) <= limit else text[:limit] + " [cut]"


def call_line(block):
    given = block.get("input") or {}
    detail = given.get("description") or given.get("file_path") or given.get("url") or json.dumps(given, ensure_ascii=False)
    command = given.get("command", "")
    if "git commit" in command or "gh pr" in command:
        detail += " | " + command
    return f"- {block['name']}: {shorten(str(detail), 400)}"


def entries(lines, since=""):
    """Yield (time, text) for each entry after the time `since`."""
    tool_names = {}
    for line in lines:
        try:
            row = json.loads(line)
        except ValueError:
            continue  # The last line can be half written: the session is still running.
        kind, time = row.get("type"), row.get("timestamp") or ""
        if row.get("isSidechain"):
            continue
        if time <= since:
            # Already read. Keep the tool names: the result can come after `since`.
            content = (row.get("message") or {}).get("content")
            for block in content if isinstance(content, list) else []:
                if block.get("type") == "tool_use":
                    tool_names[block["id"]] = block["name"]
            continue
        if kind == "attachment" and row["attachment"].get("type") == "queued_command":
            # Sent while Claude was working: a message from the user, or an agent report.
            row["message"] = {"content": row["attachment"].get("prompt")}
            kind = "user"
        if kind not in ("user", "assistant"):
            continue
        if row.get("isCompactSummary"):
            yield time, "\n## [compaction here; the full messages are above]"
            continue
        content = row.get("message", {}).get("content")
        text = REMINDER.sub("", text_of(content)).strip()
        if text and not text.startswith(NOISE):
            yield time, f"\n## {kind} {time[:16]}\n{text}"
        for block in content if isinstance(content, list) else []:
            if block.get("type") == "tool_use":
                tool_names[block["id"]] = block["name"]
                yield time, call_line(block)
            elif block.get("type") == "tool_result":
                name = tool_names.get(block.get("tool_use_id"), "")
                result = text_of(block.get("content"))
                if result.strip().startswith(NO_REPORT):
                    continue
                if name.split("__")[-1].endswith(FULL_RESULT_TOOLS):
                    yield time, f"  result: {result[:8000]}"
                elif block.get("is_error"):
                    yield time, f"  error: {shorten(result, 400)}"


def find_transcript(session_id):
    if not re.fullmatch(r"[\w-]+", session_id):
        sys.exit("The session id is not valid.")
    home = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    found = sorted(home.glob(f"projects/*/{session_id}.jsonl"), key=lambda p: p.stat().st_mtime)
    if not found:
        sys.exit(f"No transcript for session {session_id} in {home / 'projects'}.")
    return found[-1]


def split(text):
    parts = [""]
    for line in text.splitlines(keepends=True):
        if parts[-1] and len(parts[-1]) + len(line) > PART_CHARS:
            parts.append("")
        parts[-1] += line
    return parts


def main():
    with find_transcript(sys.argv[1]).open(encoding="utf-8") as lines:
        text = SECRET.sub("[secret]", "\n".join(text for _, text in entries(lines)))
    folder = Path(tempfile.mkdtemp(prefix="wrap-up-"))  # Only this user can read it.
    for number, part in enumerate(split(text), 1):
        path = folder / f"part-{number:02}.md"
        path.write_text(part, encoding="utf-8")
        print(path, len(part), "characters")


if __name__ == "__main__":
    main()
