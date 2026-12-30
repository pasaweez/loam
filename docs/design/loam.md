# loam design

Version 0.6.0, 2026-12-30. loam is the public version of one person's private wiki setup. The private notes, persona, and paths are not here.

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
| `/loam:wrap-up` and the wiki, against Claude Code's own auto memory | Not tested | Next |
| Rules shown at session start | 2026-12-30, Sonnet 5.6 | Keep: 25 of 27 corrections kept, against 18 |
| `/loam:gather` | 2026-12-30, Opus 5.6 | Keep: 80 of 182 useful notes were not, or not fully, in the wiki |
| `/loam:improve` | 2026-12-29 | Works in 3 cases. Not tested against plain Claude Code |
| `/loam:watch-later` | Not tested against plain Claude Code | |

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
