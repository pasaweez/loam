# loam design

Version 0.7.0 (not released), 2026-12-30. loam is the public version of one person's private wiki setup. The private notes, persona, and paths are not here.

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
| `/loam:improve` | The user starts it after a mistake. It changes the wiki's `CLAUDE.md` without a question, tests, and suggests an issue when that does not help | loam should stop the user as little as possible, and `git revert` undoes a rule. Some causes are in loam, not in the user's rules. The issue page is public, so the user sees the draft first. |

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

What a run keeps, 2026-12-30. An early test said that a run kept 12 of 84 facts. That number was wrong: the judge did not see the wiki, so it counted facts that were already there, and facts that the prompt says to leave out. The new test used 21 parts of real sessions, from before any save, and the wiki as it was at that time. Of 603 facts, 169 passed the prompt's own rules, and 90 of those were already in the wiki.

There was also a real fault. The line "Most parts give 0 to 3 items" made the model stop early. The new text says to go through the whole record, to add nothing of its own, and to check the list once more. 11 parts, 2 runs each:

| | Old text | New text |
|---|---|---|
| Facts that the wiki did not have, or had only in part: saved | 13 of 86 | 60 of 86 |
| Wrong statements | 0 | 1 |
| Task status or details of one repo | 6 | 1 |
| Price for a run | 0.32 USD | 0.39 USD |

About 1 in 14 added facts was already on some page. 5 of the 11 parts were also used to improve the text. On the 6 others alone, it was 0 and 6 of 10. Models made the fact lists and the grades.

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

## Corrections from the user, 2026-12-30

When the user corrects Claude, does a later session make the same mistake? Six made-up cases (comments in code, language of the text, length of a reply, place of a file, type of money, commit message). One session makes the mistake and gets the correction. A new session gets a similar task, in the same project, and for 3 cases also in another one. The files of the first session were removed. Sonnet 5.6 did the work, Opus judged, 3 runs, so 27 checks for each way.

| Where the correction goes | Later work kept it |
|---|---|
| Nowhere | 0 of 9 (1 run) |
| The wiki, as in 0.5.0 | 18 of 27 |
| The wiki, and the indexes of `wiki/me/` and `wiki/projects/` shown at session start | 24 of 27 |
| Auto memory for one project, a rule in a shared `CLAUDE.md` for all work | 27 of 27 |
| Auto memory for one project, `wiki/me/` with its index shown for all work | 27 of 27 |
| The last way, as built here | 25 of 27 |

- An agent that is about to make a mistake does not know that it should search. So the rule must be there from the start.
- loam uses the last way. A `CLAUDE.md` for all projects is the user's own file, and it would grow without an end.
- `scripts/rules.py` shows only `wiki/me/index.md`, at most about 9,000 characters, or 2,500 tokens. When the list is longer, it drops the file names and cuts the long lines, so keep the rule at the start of the description. The indexes of one real wiki with 1,100 pages are about 37,000 tokens, too much for each session. For knowledge, the search is cheaper.
- The 2 misses were one session that did not follow the rule on short replies. The rule was in its index.
- Limits: the test script is not in this repo, made-up cases, short sessions, and the second task came right after the first.

## Gather notes from auto memory, 2026-12-30

Auto memory keeps corrections well, but each note stays in one project. Is there enough in it for other projects? In 292 notes of one user, a model found 182 that hold for other projects. The wiki had 102 of them, had a part of 46, and missed 34. That was 9 days after 123 notes were copied by hand, so one copy is not enough.

`/loam:gather` ran on copies of that wiki. New Opus sessions then compared every added line with its note.

| | First version, 532 notes | With a check step, 45 notes |
|---|---|---|
| Added facts and rules | 291 | 99 |
| Wrong text or wrong source | 17 | 0 |
| A rule of one project, written for all | 7 | 2 |
| Already in the wiki | 10 | 1 |
| Against a newer page, or old | 4 | 1 |
| Price and time | 12.47 USD, 21 minutes | 2.94 USD, 8 minutes |

- So the skill now starts a new agent that compares each added line with its note, and keeps the condition of a fact (the app, the version).
- `scripts/memories.py` remembers the hash of each note, so the next run reads only new and changed ones. The first run on many projects is expensive.
- It never changes a memory file. The note's own project still needs it.
- Limits: one user, one run of each version, different notes in the two columns. It finds only the default memory folders, not a folder set with `autoMemoryDirectory`.

## Keep or cut

A part stays only when a test shows that it does something Claude Code does not do as well alone, at a token cost that a small plan can carry.

- Good results with few tokens is a goal, not a side effect. Report tokens next to right answers in each test.
- Pick the cheapest way that passes the test, in this order: Claude Code already does it, a script, Haiku, Sonnet.
- Test again when a new model family comes out, or when Claude Code changes memory, compaction, or subagents.
- Compare with plain Claude Code, not only with the old loam. Fix the pass rule before the run.
- When plain Claude Code is as good, remove the part, and write the numbers here.

| Part or idea | Last test | Result |
|---|---|---|
| `find.py` | 2026-12-29, Sonnet 5.6 | Keep: half the tokens for a question |
| Help in long sessions | 2026-12-29, Claude Code 2.1.358 | Not built: 4 of 4 sessions without loam kept 12 of 12 decisions after 5 compactions |
| Rules learned from old sessions | 2026-12-29 | Not built: see above |
| Agent model | 2026-12-29 | Haiku for a find, Sonnet for a save: see below |
| The wiki, against Claude Code's own auto memory | 2026-12-30, Sonnet 5.6 | Keep, for facts that other projects need: see [Against auto memory](#against-auto-memory-2026-12-30) |
| `/loam:wrap-up` | 2026-12-30 | Found nothing new in 4 of 4 short sessions that had saved while they worked. Test it on long ones before you cut it |
| Rules shown at session start | 2026-12-30, Sonnet 5.6 | Keep: 25 of 27 corrections kept, against 18 |
| `/loam:gather` | 2026-12-30, Opus 5.6 | Keep: 80 of 182 useful notes were not, or not fully, in the wiki |
| `/loam:improve` | 2026-12-29 | Works in 3 cases. Not tested against plain Claude Code |
| `/loam:watch-later` | Not tested against plain Claude Code | |

## Against auto memory, 2026-12-30

Claude Code writes its own memory files for each project. Does loam add something? Four small made-up projects, one teaching session each with 3 messages, then 4 questions for each project in new sessions. Sonnet 5.6, one run. The loam sessions had auto memory off, and the line from `/loam:setup` in the project's `CLAUDE.md`.

| | No memory | Auto memory | loam |
|---|---|---|---|
| Same project: right answers | 11 of 16 | 14 of 16 | 16 of 16 |
| Another project: right answers | 3 of 16 | 3 of 16 | 16 of 16 |
| Median tokens for a question, same project | 31,000 | 32,000 | 100,000 |
| Price for the work of one project | 0.69 USD | 0.55 USD | 0.83 USD, and 0.46 for `/loam:wrap-up` |

- Inside one project, Claude Code is almost enough alone. With auto memory off, it wrote the facts into the project's `CLAUDE.md`.
- loam wins for facts that another project needs. Auto memory belongs to one project, so it gave no more there than no memory. The 3 right answers were general knowledge.
- loam costs about 3 times the tokens for a question.
- Both on at the same time works: 15 of 16 in the same project, 15 of 16 in another one, 103,000 tokens for a question. With the line from `/loam:setup`, Claude wrote every fact to the wiki and nothing to auto memory. So they did not hold the same fact twice, but auto memory also added nothing. The 2 misses were one lesson that no one saved.
- Limits: small projects, wikis with a few pages, the same model for all, and one run for each arm.

Run it again: `python3 evals/memory.py`.

## Which model, 2026-12-29

Sonnet 5.6 and Haiku 5.5 ran as the real agent on copies of one real wiki of about 400 pages, in two rounds with new questions. Opus wrote and graded the test. The price is the list price that Claude Code reports.

| | Sonnet | Haiku |
|---|---|---|
| 48 questions: right | 46 | 44 |
| 12 questions with no answer in the wiki: did not make one up | 11 | 11 (the same question; the answer key may be wrong) |
| Price for a question, round 1 and 2 | 0.059 and 0.033 USD | 0.004 and 0.002 USD |
| 24 saves: facts kept | 104 of 104 | 104 of 104 |
| 24 saves: statements that the request did not support | 1 | 24 |
| Planted key, name, and salary: saved | 0 | 0 |
| Price for a save, both rounds | 0.12 USD | 0.01 USD |

- The pass rule for Haiku was at most 1 right answer fewer. It failed in round 1 (20 against 22) and passed in round 2 (24 and 24). For a find, a miss costs one more question, so Haiku is good enough. That is a judgment, not a proof.
- For a save, a wrong statement stays in the wiki and later sessions trust it. So saves stay on Sonnet. With the line "write only what the caller sent", Haiku still added 6 in 12 saves.
- Telling the agent to search 3 times before it says "not in the wiki" did not help: 21 of 24 for both models. It is not used.
- The agent's `description` tells the caller to set `model: "haiku"` for a find. In 4 real sessions, the 2 finds ran on Haiku, and the save and the mixed call ran on Sonnet.

Run it again: `python3 evals/agent.py ~/loam-wiki --models sonnet,haiku`.

## Test of `/loam:improve`, 2026-12-29

Three real sessions with Sonnet on small new wikis, one run each. GitHub access was blocked, so no issue could be posted.

| Case | Result |
|---|---|
| Coffee notes went to the inbox (the user's words started the skill, with no command) | One rule changed. A new run picked the right folder. A second run, after the skill stopped asking before a rule change, finished in one turn. No issue suggested. |
| The librarian should push after a save | Two wordings failed and were reverted. An issue draft was shown. |
| The librarian should reply with the full page | It found the limit in the agent file, changed no rule, and showed an issue draft. |

The two drafts did not hold the client name or the project name from the request. Not tested: posting a real issue.

A review found that `git revert` could also delete the user's own uncommitted rules. The skill now commits those alone first. Tested with changed rules and with rules that were not in git: after the undo, the user's rule was still there.

## Not in this version

- A check script for broken links and missing fields. The librarian checks the pages it touched.
- A session-start hook that shows a project's wiki page.
- A way to import old notes in bulk.
