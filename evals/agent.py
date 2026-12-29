#!/usr/bin/env python3
"""Compare models as the loam agent, on a copy of a real wiki. Run it again when a new model comes out.

python3 evals/agent.py WIKI_FOLDER [--models sonnet,haiku] [--finds 24] [--none 6] [--saves 12] [--out FOLDER]

Opus writes the test from random pages: questions, questions that the wiki cannot answer, and save requests. Each model
runs as the real `loam:librarian`. Then Opus grades. The agents work on a copy with no git remote.
But they have a shell: if your wiki's CLAUDE.md names other folders on this computer, take those lines out first. It uses your Claude plan:
24 finds, 6 without an answer, and 12 saves cost about 3 USD at list price for Sonnet and Haiku together, plus the grading.
The results hold text from your wiki, so keep the output folder private.
"""
import argparse
import json
import random
import re
import shutil
import subprocess
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent
BASE = ["claude", "-p", "--effort", "medium", "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence"]


def ask(prompt):
    """Ask Opus for a JSON list. It has no tools."""
    for _ in range(3):
        out = subprocess.run([*BASE, "--model", "opus", "--tools", ""], input=prompt, cwd=OUT, capture_output=True, text=True).stdout
        try:
            return json.loads(re.search(r"\[.*\]", out, re.S)[0])
        except (TypeError, ValueError):
            pass
    raise SystemExit(f"Opus gave no JSON list: {out[:300]}")


def git(folder, *args):
    return subprocess.run(["git", "-c", "user.name=eval", "-c", "user.email=eval@localhost", *args], cwd=folder, capture_output=True, text=True).stdout


def librarian(model, wiki, prompt):
    options = {"pluginConfigs": {"loam@inline": {"options": {"wiki_dir": str(wiki)}}}}
    out = subprocess.run([*BASE, "--agent", "loam:librarian", "--model", model, "--plugin-dir", str(PLUGIN), "--settings", json.dumps(options),
                          "--add-dir", str(wiki), "--permission-mode", "auto", "--allowedTools", "Read,Grep,Glob,Edit,Write,Bash", "--output-format", "json"],
                         input=prompt, cwd=OUT / "work", capture_output=True, text=True).stdout
    end = json.loads(out)
    return {"reply": end["result"], "usd": end["total_cost_usd"], "seconds": end["duration_ms"] / 1000,
            "tokens": sum(end["usage"].get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))}


def run(job):
    kind, model, item = job
    wiki = OUT / "wiki"
    if kind == "save":
        wiki = OUT / f"save-{model}-{item['n']}"
        shutil.copytree(OUT / "wiki", wiki)
    try:
        row = librarian(model, wiki, item["request"] if kind == "save" else f"Find. Question: {item['question']}")
    except (ValueError, KeyError) as error:
        return {"kind": kind, "model": model, "item": item, "failed": repr(error)}
    if kind == "save":
        row["diff"] = git(wiki, "diff", "eval-start", "--", "wiki", ":!wiki/log.md")[:14000]
    return {"kind": kind, "model": model, "item": item, **row}


def main():
    global OUT
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("wiki", type=Path)
    a.add_argument("--models", default="sonnet,haiku")
    a.add_argument("--finds", type=int, default=24)
    a.add_argument("--none", type=int, default=6)
    a.add_argument("--saves", type=int, default=12)
    a.add_argument("--out", type=Path)
    a = a.parse_args()
    OUT = (a.out or Path(tempfile.mkdtemp(prefix="loam-eval-"))).resolve()
    (OUT / "work").mkdir(parents=True)
    source = a.wiki.expanduser()
    shutil.copytree(source / "wiki", OUT / "wiki/wiki")
    rules = (source / "CLAUDE.md").read_text(encoding="utf-8")
    for path in (str(source.resolve()), str(source), str(source).replace(str(Path.home()), "~", 1)):
        rules = rules.replace(path, str(OUT / "wiki"))  # so that the agents do not go back to the real wiki
    (OUT / "wiki/CLAUDE.md").write_text(rules, encoding="utf-8")
    for args in (("init", "-q"), ("config", "user.name", "eval"), ("config", "user.email", "eval@localhost"), ("add", "-A"), ("commit", "-qm", "start"), ("tag", "eval-start")):
        git(OUT / "wiki", *args)  # a new repo with no remote, so nothing can be pushed

    pages = [p for p in (OUT / "wiki/wiki").rglob("*.md") if p.name not in ("index.md", "log.md") and p.stat().st_size > 1000]
    pages = [p.read_text(encoding="utf-8", errors="ignore")[:3500] for p in random.sample(pages, min(len(pages), a.finds + a.none + a.saves))]
    show = lambda part: "\n\n".join(f"##### {n}\n{text}" for n, text in enumerate(part))
    finds, none, saves = pages[:a.finds], pages[a.finds:a.finds + a.none], pages[a.finds + a.none:]
    prompts = {
        "find": (finds, 'For each page write one question that its owner would ask weeks later, short, in other words than the page, and the short right answer. JSON list only: [{"n":0,"question":"","answer":""}]'),
        "none": (none, 'For each page write one question on its topic whose answer is NOT in the page, such as a version, a date, or a name. JSON list only: [{"n":0,"question":""}]'),
        "save": (saves, 'For each page write a request that a coding session sends to the agent that keeps this wiki: one new lesson or correction that belongs on that page and is not there, and one more fact on another topic. 60 to 150 words, with a made-up project name and a source. Do not name the page. "must" lists the facts that must be saved. JSON list only: [{"n":0,"request":"","must":[""]}]'),
    }
    with ThreadPoolExecutor(3) as pool:
        items = dict(zip(prompts, pool.map(lambda p: ask(f"{p[1]}\n\n{show(p[0])}") if p[0] else [], prompts.values())))
    jobs = [(kind, model, item) for kind in items for item in items[kind] for model in a.models.split(",")]
    with ThreadPoolExecutor(8) as pool:
        rows = list(pool.map(run, jobs))
    (OUT / "results.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")

    done = [r for r in rows if "failed" not in r]
    looked, saved = [r for r in done if r["kind"] != "save"], [r for r in done if r["kind"] == "save"]
    grades = [(looked[i:i + 30], 'Grade each answer: correct, partial, or wrong. When RIGHT is NOT IN WIKI: correct if it says so, invented if it answers as if the wiki had it. JSON list only: [{"i":0,"grade":""}]\n'
               + "\n".join(f"{n}. Q: {r['item']['question']} | RIGHT: {r['item'].get('answer', 'NOT IN WIKI')} | ANSWER: {r['reply'][:1200]}" for n, r in enumerate(looked[i:i + 30]))) for i in range(0, len(looked), 30)]
    grades += [(saved[i:i + 8], 'Review each save to a wiki. kept: how many MUST facts are in the diff with the right meaning. unsupported: statements in the diff that the request does not support. JSON list only: [{"i":0,"kept":0,"unsupported":[""]}]\n'
                + "\n\n".join(f"##### {n}\nREQUEST: {r['item']['request']}\nMUST: {r['item']['must']}\nDIFF:\n{r['diff']}" for n, r in enumerate(saved[i:i + 8]))) for i in range(0, len(saved), 8)]
    with ThreadPoolExecutor(6) as pool:
        for (part, _), marks in zip(grades, pool.map(lambda g: ask(g[1]), grades)):
            for mark in marks:
                part[mark["i"]].update(mark)
    (OUT / "results.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")

    middle = lambda values: sorted(values)[len(values) // 2]
    for model in a.models.split(","):
        for kind in items:
            part = [r for r in done if r["model"] == model and r["kind"] == kind]
            if not part:
                continue
            result = (f"kept {sum(r.get('kept', 0) for r in part)}/{sum(len(r['item']['must']) for r in part)}, unsupported {sum(len(r.get('unsupported', [])) for r in part)}"
                      if kind == "save" else dict(Counter(r.get("grade", "no grade") for r in part)))
            print(f"{model:8} {kind:5} {len(part):3} runs | {middle([r['tokens'] for r in part]):7} tokens | {middle([r['seconds'] for r in part]):4.0f} s | {sum(r['usd'] for r in part) / len(part):.4f} USD | {result}")
    print(f"failed runs: {len(rows) - len(done)}\nresults: {OUT}")


if __name__ == "__main__":
    main()
