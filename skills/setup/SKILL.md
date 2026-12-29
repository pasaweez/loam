---
name: setup
description: Creates the loam wiki folder, its rules file, and its first index and log. Safe to run again.
disable-model-invocation: true
---

# setup

Wiki root: `${user_config.wiki_dir}`. If the path starts with `~`, use the full home folder path in its place. If the user wants another folder, tell them to change "Wiki folder" for loam in `/config`, start a new session, and run this again.

1. Look at the wiki root. Never overwrite a file that is already there. List what exists and what you will add.
2. Create what is missing:
   - `CLAUDE.md`: copy [assets/CLAUDE.md](assets/CLAUDE.md) as it is. If the folder already has its own `CLAUDE.md` without these rules, tell the user that the librarian needs them, and offer to add them at the end. Add them only after a yes.
   - `wiki/index.md`: a title, and one line for each folder below.
   - `wiki/me/index.md`, `wiki/projects/index.md`, `wiki/knowledge/index.md`, `wiki/inbox/index.md`: a title only.
   - `wiki/log.md`: today's heading and one line that says the wiki was created.
3. Check git with `git -C <root> rev-parse --show-toplevel`.
   - The root is its own repo: commit only the files you added.
   - No repo: run `git init` there, then commit only the files you added.
   - The root is inside another repo: do not commit. A push of that repo would publish the notes. Show its path and remotes, and ask the user: a separate repo here, or commit in the outer one.
4. Offer to add this line to `~/.claude/CLAUDE.md`, and add it only after the user says yes: "Save sources, terms, decisions, and lessons that other work needs with the `loam:librarian` agent. Before you answer about earlier work, or make something new (page, prompt, plan), ask it what I already know. When I correct you or you make a mistake, keep it so that you do not repeat it: if it is about this project only, save it in auto-memory; if it holds for all my work, save it with `loam:librarian` as a page in `wiki/me/`, with the rule itself in the description."

Reply with the files you added, the files you kept, and the commit hash or the open question. Then say: `/loam:wrap-up` saves a session, and `/loam:watch-later <url>` queues a link.
