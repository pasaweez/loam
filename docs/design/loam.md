# loam design

Version 0.5.0, 2026-12-29. loam is the public version of one person's private wiki setup. The private notes, persona, and paths are not here.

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
| Auto-save | Hooks start `scripts/autosave.py` in the background: `Stop` (60,000 new characters), `PreCompact` and `SessionEnd` (4,000). Off by default. | See [Auto-save](#auto-save) |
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

## Auto-save

The question: how much of what a session learns never gets into the wiki? Measured on one user's real sessions, 2026-12-29.

- 129 sessions in 8 days: 97 ran `/loam:wrap-up`, 23 saved in another way, 9 saved nothing.
- 10 sessions with a compaction, 9 of them with a wrap-up. A model listed the lasting knowledge in random parts of them and in 17 subagent transcripts, 90 items. The wiki had 57, had a part of 23, and missed 10. So this is the loss with wrap-up in use. Some of the 57 were in the wiki before the session.

Choices:

| Choice | Why |
|---|---|
| `PreCompact` never blocks | The docs say that a blocked compaction after a context error makes the request fail |
| No run on `SubagentStop` | 3 of the 4 subagent items that the wiki missed were in the subagent's report, and the main transcript has the report. A run for each subagent would cost much more |
| A time mark for each thread, not for each session id | T3 Code and `/branch` copy a session to a new id with the same message times |
| The mark moves only after a good save | A failed run is read again. The next session start tells the user about the failure |
| The background Claude has no shell | The text of a session can hold instructions from a web page. The script commits the files, not the model |

Tests:

| Test | Result |
|---|---|
| 6 of those sessions again, on copies of the wiki | 4 of 5 missed items saved, 7 of 17 partial items completed. 4 of 10 runs saved nothing |
| A review of the 46 added facts by another model | 35 good, 5 duplicates, 6 too narrow. One saved a permission for one task as if it were a rule. The prompt now forbids this, and it did not come back when 2 of the sessions ran again |
| A real session with a subagent and `/compact` | One commit. It had the subagent's findings and the user's preference |
| `scripts/test_autosave.py`, with a fake `claude` | Marks, copies, failures, secrets, and commits |

Long sessions: 4 sessions with 5 compactions in a row, and no loam, still knew 12 of 12 decisions from the chat. So loam does not claim that it makes a session survive compactions. Claude Code's own summary did that in this test. The jobs were small.

Similar: [claude-memory-compiler](https://github.com/coleam00/claude-memory-compiler) also starts a background process on `PreCompact` and `SessionEnd`. It writes daily logs first, and compiles them to articles later.

Limits: the background run loads only project settings, so a login that comes from `~/.claude/settings.json` may not work there. If another session has edits in the same wiki file, the commit takes them too. Not tested: T3 Code's own background compaction, Linux, and more than one day of use.

## No tidy skill

The question: does loam need a skill or a schedule that tidies the wiki? Tested on 2026-12-29. No, only a notice.

| Test | Result |
|---|---|
| 160 most similar page pairs out of 543 pages in one real wiki, 8 days old, that has a nightly check | 0 duplicates, 0 conflicts. The judge found 10 of 10 planted ones |
| 3 new wikis, filled only by auto-save from real sessions, 22 to 24 files each | 0 broken links, 0 missing fields, and a reviewer model found 0 problems |
| 394 pages in one folder, against 23 topic folders | 23 and 24 of 24 questions right. The one long index cost 1.9 times the tokens |
| "Tidy this wiki", with no skill, 3 times | The index was split into 14 or 15 topics in about 1 minute for 0.50 to 0.57 USD. No page changed or lost. Tokens for a question fell by about 40%. 46 of 48 answers were right, and 16 of 16 before the split |
| Auto-save on a wiki with a 397-line index, 2 times | It did not split it |

So the session start says when an index passes 200 lines, and the user can say yes. This works only with auto-save on. Add a tidy skill when a real wiki shows duplicates or conflicts. Look again after a month of auto-save: these wikis were young.

## Not in this version

- A check script for broken links and missing fields. The librarian checks the pages it touched.
- A session-start hook that shows a project's wiki page.
- A way to import old notes in bulk.
