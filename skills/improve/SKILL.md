---
name: improve
description: Changes the user's wiki rules when loam finds or files something wrong, tests the change, and offers to report it to the developers when the rules cannot fix it. Use when the user types /improve, or says that the wiki missed a page, gave a wrong answer, or saved to the wrong place.
argument-hint: "[what went wrong]"
---

# improve

The rules are in `${user_config.wiki_dir}/CLAUDE.md`. If the path starts with `~`, use the full home folder path in its place. The wiki agent is the one the user's `CLAUDE.md` names for the wiki. If it names none, use `loam:librarian`.

1. Take the case from `$ARGUMENTS` or this session: what was asked, what happened, what the user wanted. If one of these is missing, ask.
2. Find the cause. Read the rules, and look at the pages and `git log` in the wiki folder. If the page is only missing or wrong, fix that through the wiki agent and stop: no rule is needed.
3. Make the smallest rule change that would prevent it. Change an old rule before you add a new one.
   - The wiki folder is its own git repo: first run `git status --porcelain -- CLAUDE.md` there. If the file has changes or is not in git yet, commit it as it is, alone, with the message `docs(wiki): keep the user's own rules`. Without this, an undo would delete the user's own text. Then write the change now and commit only `CLAUDE.md`. Do not ask first, because `git revert` undoes it. Never push.
   - It is not: show the change, and write it after a yes. Do not commit.
4. Test it. Call the wiki agent in a new run with the same kind of request, and do not tell it the answer. For a save, tell it to say which page and folder it would use, and to write nothing.
5. Fixed: reply with the old and new rule, why, the test result, and `git revert <hash>` to undo it. Not fixed: try one other wording, and test again.
6. Still not fixed, or the cause is in loam itself (its agent, a skill, or a script): undo the rule changes that did not help: with `git revert`, or by hand when you did not commit. Then tell the user that their `CLAUDE.md` cannot fix this, and suggest an issue for the loam developers. See below.

## Issue for the developers

The issue page is public. Take the facts from this session, but write them new: no page text, page names, project or person names, paths, or secrets. Use a made-up example of the same kind.

1. Look for the same problem: `gh issue list -R pasaweez/loam --state all --search "<words>"`. This search goes to GitHub before the user sees a draft, so use only words about loam itself, such as "librarian push", and nothing from the case. If there is one, give its link and offer to add a comment.
2. Show the full draft, title and body:
   - What I asked, what happened, what I expected
   - What I changed in `CLAUDE.md`, and the test result
   - loam version (`${CLAUDE_PLUGIN_ROOT}/.claude-plugin/plugin.json`), `claude --version`, and the system
3. Post it only after the user says yes to that draft: `gh issue create -R pasaweez/loam --title "<title>" --body-file <temp file>`. If `gh` is missing or not signed in, give the draft and https://github.com/pasaweez/loam/issues/new to paste it in.
