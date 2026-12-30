# Wiki rules

This folder is the user's knowledge base. Agents write `wiki/`. The user reads it. Change these rules to fit you.

| Path | What |
|---|---|
| `wiki/index.md` | Root index. It lists the folders. |
| `wiki/log.md` | What changed, by day. |
| `wiki/me/` | The user's profile, preferences, and working rules. |
| `wiki/projects/` | One page for each project: path, status, decisions. |
| `wiki/knowledge/` | Topics, terms, sources, and lessons. |
| `wiki/inbox/` | Saves with no clear folder, and queues. |

## Page format

```yaml
---
type: Topic          # Topic, Term, Project, Person, Decision, Source, Lesson, Preference
title: Short title
description: One sentence. It is copied into index.md.
tags: [tag]
sources:
  - { id: short-id, resource: "https://example.com/page", title: Page title }
generated: { by: "claude-code/<model-id>", at: "2026-01-31T09:00:00Z" }
status: draft        # draft, stable, or deprecated
---
```

- One page, one topic. Keep it short.
- Write only what a source supports. Cite each claim with a footnote whose label is a `sources` id.
- Mark what is your own reading, not the source's.
- Add `verified: [{ by: "human:<id>", at: "<time>" }]` only when the user says they checked the page. When you rewrite a page, update `generated.at`. A `verified` time older than that no longer counts.
- Link with `[text](path.md)`.
- To move a page, leave a short page at the old path with `status: deprecated` and `superseded_by: <new path>`.

## Index and log

- Each folder has an `index.md`, one line for each page: `* [Title](file.md) - description`. When it passes 200 lines, move its lines into one `index-<topic>.md` for each topic, and let `index.md` list those. The pages stay where they are, so links keep working.
- `wiki/log.md` has the newest day first: a `## YYYY-MM-DD` heading, then `- save | [Title](path.md) | from <source>`.

## Find

1. Search `wiki/` first. Read `wiki/index.md` and the folder index only when the search misses.
2. When two pages conflict, prefer one that is not deprecated, then one whose `verified` still counts, then the newer one.
3. Say which pages the answer came from. If the wiki has no answer, say so.

## Save

1. Put the item in the right folder, or update the page that already covers it.
2. Update the folder index and the log.
3. Check that every page you touched has `type`, `sources`, and `generated`, and that its links open.
4. Commit.

Never save secrets, tokens, or personal data of private people.
