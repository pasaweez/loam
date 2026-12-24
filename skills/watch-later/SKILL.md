---
name: watch-later
description: Adds one or more links (YouTube, Instagram, Substack, articles) to the user's watch-later queue in the wiki, each with a short preview of what the user may get from it. Use when the user types /watch-later, or sends a link to watch or read later.
argument-hint: "<url> [url ...]"
---

# watch-later

Queue each link in `$ARGUMENTS` (or in the user's message). The queue is `${user_config.wiki_dir}/wiki/inbox/watch-later.md`. If the path starts with `~`, use the full home folder path in its place.

This session fetches and writes the preview. The wiki agent files it. The wiki agent is the one the user's `CLAUDE.md` names for the wiki. If it names none, use `loam:librarian`.

1. Search the queue file for the link. Skip a link that is already there. The file may not exist yet.
2. Fetch metadata only. Never download the media.
   - YouTube, Instagram: `uvx yt-dlp --skip-download --dump-json <url>`. Use `title`, `channel` or `uploader`, `duration`, `upload_date`, `description`, `chapters`.
   - Substack note: `curl -sL -A "Mozilla/5.0" https://substack.com/api/v1/reader/comment/<id>` (the number in `c-<id>`). Use `body`, `date`, `attachments[].imageUrl`. If the note is images, look at them before you write.
   - Other pages: WebFetch.
   - If a fetch fails (for example HTTP 429), write the preview from what you have.
3. Write one entry for each link:

   ```markdown
   ### <title>

   - Link: <url> [^<id>]
   - <Channel or Author>: <name>. Length <length>. Uploaded <date>.
   - Saved <today>. Not watched. (or: Not read.)
   - Preview built from <what you read>. Confidence: <high, medium, or low>.

   What you may get from it:

   - <3 to 6 bullets>
   ```

   The preview says what the user may gain. It is not a summary. Write only what the metadata, description, or images show. Without a transcript, never state the video's content as fact. Ids: `yt-<id>`, `ig-<id>`, `sn-c-<id>`, or a short slug.
4. Call the wiki agent once, in the foreground. Send the finished entries and this request:
   - Add each entry word for word at the top of `## Queue` in `wiki/inbox/watch-later.md`. If the file is missing, create it as a Topic page titled "Watch later" with a `## Queue` and a `## Watched` section, and add it to the index.
   - For each link, add its `sources` line and its footnote: `[^<id>]: <site>, "<title>", <author>, fetched <today>.`
   - Update `generated.at` and the log. Run the wiki's checks.
   - One commit for each link: `docs(wiki): add <author> <short title> to watch-later queue`.
5. Open the queue file and check that each entry is there.

Reply with only the title, the commit hash, and the preview bullets of each link, plus any skipped link or failed fetch.
