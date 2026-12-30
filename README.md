# loam

An LLM wiki for Claude Code. Your sessions compile notes into a linked markdown knowledge base.

<p align="center">
  <img src="docs/showcase/wiki.gif" width="800" alt="In the project shop-app, the user decides to keep the login token in a cookie, asks for small pull requests, and runs /loam:wrap-up. Three pages appear in the wiki. A week later, in another project, the user asks where the login token is kept, and Claude answers from the wiki page.">
</p>

This is an animated diagram, not a recording.

You work. At the end of a session, you run `/loam:wrap-up`, and Claude files what you decided and learned into a wiki of short, linked pages, each with its sources. Later, any session in any project can ask the wiki what you already know. The wiki is plain markdown in a git repo that you own.

| Part | What it does |
|---|---|
| `/loam:setup` | Creates the wiki folder, its rules file, and the first index and log. It never overwrites a file. |
| `/loam:wrap-up` | Reads the whole transcript of this session, also what a compaction removed, and saves its decisions, lessons, terms, sources, and project facts. |
| Your working rules | Each new session starts with the list of pages in `wiki/me/`. It needs `python3`. With the line that `/loam:setup` offers for your `CLAUDE.md`, Claude also saves your corrections there, or in its own memory when they are about one project. If you set up loam before, run `/loam:setup` again to get the new line. |
| `/loam:gather` | Reads the notes that Claude Code's own memory wrote in every project, and saves to the wiki what holds for the others. It reads only new notes, and never changes them. It needs `python3`. |
| `/loam:watch-later <url>` | Adds a link to a queue in the wiki, or as a note in a folder you pick, with a short preview of what you may get from it. |
| `/loam:improve` | When the wiki missed a page or saved to the wrong place: changes your rules and tests the change. If that does not help, it drafts an issue for the loam developers. |
| `loam:librarian` | The agent that finds and files pages. Ask it from any project. It needs `python3` for its fast search, and works without it. |

## Install

```text
/plugin marketplace add pasaweez/loam
/plugin install loam@loam
```

Claude Code asks for your wiki folder. The default is `~/loam-wiki`. You can change it later in `/config` (Claude Code 2.1.269 or later). Then start a new session and run `/loam:setup`.

You need `git`. `/loam:wrap-up` needs `python3`. For YouTube and Instagram links, `/loam:watch-later` also needs [`uv`](https://docs.astral.sh/uv/), which runs `yt-dlp`.

## Make it yours

- The rules are in `CLAUDE.md` in your wiki folder: folders, page format, and how to find and save. Edit them, or run `/loam:improve` after a mistake. The agent follows your copy.
- To use your own wiki agent, name it in `~/.claude/CLAUDE.md`. The skills call it in place of `loam:librarian`.
- To get one note for each watch-later link in another folder, such as an Obsidian vault, name the folder in `~/.claude/CLAUDE.md`. Example: "Watch-later notes go in `~/Notes/Watch Later/`."

## Small on purpose

loam should hold only what Claude Code does not do well by itself. When a new model or a large Claude Code change comes out, each part is tested again, and a part that no longer helps is removed. The tests and the parts that were not built are in [docs/design/loam.md](docs/design/loam.md).

It should also work on a small plan, so few tokens is a goal. When a script is enough, a script does the work, such as the page search. Claude is told to use Haiku for a find. A save runs on Sonnet.

## Privacy

loam never pushes your wiki. The skills and the agent are told to refuse secrets and the personal data of private people. That is an instruction to a model, not a filter, so read what it saves.

`/loam:wrap-up` writes the conversation to a temporary folder that only you can read, and Claude deletes it at the end. A script replaces common kinds of keys and tokens in that text with `[secret]`. It does not find every secret.

`/loam:improve` can post an issue on this public repo. It shows you the full text first and posts only after you say yes. Check the text for private facts.

The titles and descriptions of your pages in `wiki/me/` are shown to Claude in every session, in every project, and Claude Code keeps them in its transcripts. Keep private facts out of them.

`/loam:gather` reads the memory notes of all your projects. It leaves out secrets, personal data, and what is about one project or client, but a model makes that choice. Look at the changed pages before you share the wiki.

## Status

Version 0.6.0, early. What it does not do yet, and how it was tested, is in [docs/design/loam.md](docs/design/loam.md).

## Credits

- The idea of raw sources, a wiki that the model writes, and a rules file comes from [Andrej Karpathy's LLM Wiki](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f).
- The page fields are a small subset of the [Open Knowledge Format](https://github.com/open-knowledge-format/open-knowledge-format) v0.3.

## License

MIT
