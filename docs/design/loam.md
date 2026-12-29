# loam design

Version 0.4.0, 2026-12-25. loam is the public version of one person's private wiki setup. The private notes, persona, and paths are not here.

## Decisions

| Topic | Decision | Why |
|---|---|---|
| Shape | A Claude Code plugin with its own repo and marketplace | One install gives the skills and the agent. |
| Where the wiki is | `userConfig` option `wiki_dir` in `plugin.json` | Claude Code asks for it and puts it into the skills and the agent. loam needs no config file of its own. |
| Where the rules are | `CLAUDE.md` in the wiki folder, copied once by `/loam:setup` | The user can change them, and a plugin update does not overwrite them. |
| Who writes | One agent, `loam:librarian`. The skills never write pages. | A session in any project can save, with one set of rules. |
| Another agent | The skills use the agent that the user's `CLAUDE.md` names, if there is one | People with a wiki agent keep it. |
| Watch-later notes | One queue page in the wiki. If the user's `CLAUDE.md` names a folder, one note for each link goes there. | Some people do not open the wiki to pick a video. A line in `CLAUDE.md` needs no new option. |
| What `/loam:wrap-up` reads | The transcript file of the session, through `skills/wrap-up/scripts/transcript.py`. Not Claude's memory of it. | A compaction removes old messages from the context, but the file keeps them. The script cuts tool output, so a 24 MB file became 194,000 characters. |
| `/loam:setup` | Only the user can start it | It creates files and a git repo. |
| Wiki inside another repo | Setup asks before it commits | A push of the outer repo could publish private notes. |

## Prior art

Looked at on 2026-12-24: the file list and the README of each repo, not all the code.

| Project | How it sets up the wiki |
|---|---|
| [SamurAIGPT/llm-wiki-agent](https://github.com/SamurAIGPT/llm-wiki-agent) | You clone the repo, and the wiki is inside it. The rules are in `CLAUDE.md`. |
| [iBlinkQ/project-cairn](https://github.com/iBlinkQ/project-cairn) | One skill. You ask the agent to set up each project. It writes `.cairn/config.yaml`. |
| [barakgut/llm-wiki](https://github.com/barakgut/llm-wiki) | A plugin. `/wiki-init` makes a wiki in the current folder, or in the path you give. |
| [zby/commonplace](https://github.com/zby/commonplace) | A Python tool. `commonplace-init --root .` adds it to a project. |

Shared: a setup step, and a rules file that the user can edit. Different in loam: one wiki for all projects, with its path set at install.

## Tests, 2026-12-24

Fresh `claude -p` sessions on Sonnet, on small test wikis.

| Test | Result |
|---|---|
| `/loam:setup`, folder inside a repo that ignores it | Made 7 files. Did not commit. A reviewer agent then found that a repo that does not ignore the folder would get the notes. Setup now asks first. |
| `/loam:setup` again, with a `~` path inside another repo | Used the right folder, made the files, did not commit, and asked where to commit |
| `/loam:setup`, folder with its own `CLAUDE.md` | Kept that file, made a repo, committed only the new files, and offered to add the rules |
| `/loam:watch-later` with one YouTube link | One entry, one commit, index and log updated |
| `/loam:watch-later` with a notes folder in a test vault, one new link and one link that already had a note | One new note with the vault's layout, one link skipped, one commit, nothing in the wiki. The new video had only captions from the uploader, so the skill now tries those too. |
| "We are done, save what was learned." with the details in the prompt | Saved one page. Claude called the librarian without loading the `wrap-up` skill, and did not open the page to check it. |
| `/loam:wrap-up` with one lesson and one typo fix | Saved the lesson, skipped the typo, opened the page to check it, one commit |
| `/loam:wrap-up` in a session after `/compact`, with orders to drop every decision (2026-12-25) | Saved the decision and the code name from before the compaction, one commit, temporary folder deleted |

Limits: the transcript format is not a public interface, so a Claude Code update can break the script. The skill then says so and uses the conversation it still has. A session with more than 4 parts, which uses one agent for each part, was not tested from start to end. The test user's own `CLAUDE.md` was loaded, and the prompts named `loam:librarian`. Nobody has tested it on a computer with no other setup. Substack, Instagram, and article links were not tested in this version.

## Search script, 2026-12-29

`scripts/find.py` builds a SQLite full-text index in memory, so there is no index file to keep. It took 0.1 seconds on about 1,100 files. The test: a copy of one real wiki's `knowledge/` folder, new Sonnet sessions, the same loam rules with and without the script, one run each.

| | Index, then search | `find.py` |
|---|---|---|
| 24 questions in Thai on English pages: right answers | 22, and 2 partly right | 23, and 1 partly right |
| Median tokens for a question | 70,115 | 33,155 |
| 10 saves: went to the page that the fact was written for | 6 | 5 |
| Median tokens for a save | 86,782 | 65,845 |

So it makes finding cheaper, not more right. It does not make saves land better. A model wrote the questions and the facts. In an earlier run of the first column, 24 of 24 were right with 70,150 tokens.

## Not built: rules learned from old sessions

The idea, from `headroom learn`: read old sessions and write rules into `CLAUDE.md`. Checked on one user's sessions of 8 days:

- In 160 owner messages, a model found 2 cases where known things were missed.
- In 78 messages where the owner points back or corrects, a stronger model marked 7, and found 6 of 6 planted ones. The same kind of miss that came twice was "did not search first". One fixed rule covers that, so it is now in the line that `setup` offers.
- The turns right after an error were 3% of the wiki agent's tokens. That is about the most that learning from errors could save.

Build it when the same miss comes back in 2 or more sessions and a fixed rule cannot cover it.

## Not in this version

- A check script for broken links and missing fields. The librarian checks the pages it touched.
- A session-start hook that shows a project's wiki page.
- A way to import old notes in bulk.
