---
name: wrap-up
description: Saves this session's decisions, lessons, terms, sources, and project facts to the user's wiki, in one call to the wiki agent. Use when the user types /wrap-up, says the session or task is done, or asks to save what was learned.
---

# wrap-up

Save what this session learned to the wiki in `${user_config.wiki_dir}`. If the path starts with `~`, use the full home folder path in its place.

The wiki agent is the one the user's `CLAUDE.md` names for the wiki. If it names none, use `loam:librarian`.

1. Read this session's conversation and commits (`git log --since=midnight --oneline` in each repo you touched). List only what will still matter next month:
   - **Decision**: what the user decided, date, reason.
   - **Lesson**: what broke or worked, and the fix. Skip one-off typos.
   - **Term**: a new word or tool, with a one-line meaning.
   - **Source**: URL or repo path, fetch date, exact quotes with section, what it was used for.
   - **Project fact**: path, client, status, or a constraint not in that project's repo.
2. Drop what is already in the project's `CLAUDE.md`, its git history, or the wiki. If not sure, ask the wiki agent to find the topic.
3. Never include secrets, tokens, personal data of private people, or the user's feelings.
4. If the list is empty, say "nothing to save" and stop.
5. Call the wiki agent once, in the foreground, with the project name, the date, and every item with its type and source.
6. Check its reply: open one created page. Its frontmatter must have `sources` and `generated`, and no new `verified`.

Reply in at most 8 lines: each saved item with its wiki path, each skipped item with its reason, the commit hash.
