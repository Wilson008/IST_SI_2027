#!/usr/bin/env python3
"""
Collect the information used to screen each repository in the repo-level review (is it an MDE project,
which project type). Input: data/review/repo_review_list.csv (from build_review_list.py).

    $env:GITHUB_TOKEN = "ghp_..."
    py scripts\\repo_info.py            # resumable: just run again after an interruption
    py scripts\\repo_info.py --dry-run  # count what is still to fetch

Per repository:
  GraphQL: description, homepage, topics, primary language, top languages, license, README (first
           README file found at the default branch root, cut to README_CHARS characters)
  REST:    the recursive file tree of the default branch, summarised:
           number of files; MDE files by type (same extension table as pilot.py); how many of them lie
           in test/example/sample/doc folders or in generated folders; the folders holding most MDE
           files; up to 15 example MDE paths; agent instruction files (AGENTS.md, CLAUDE.md, ...).
Note: tree and README are the CURRENT state of the default branch (collection date recorded).

Output:
  data/review/repo_info.jsonl   one JSON object per repository (input of the LLM screening)
  data/review/repo_info.csv     the same without README text, for reading in Excel
  data/review/info_cache/       raw API responses (not committed)
Log: logs/repo_info.log
"""
import csv, json, os, re, sys, time, urllib.error, urllib.request
from collections import Counter
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human_pr_files as H          # robust GraphQL client with rate-limit handling, logging, keep-awake
from pilot import MDE_EXT, GENERATED_DIRS

ROOT = H.ROOT
REV = os.path.join(ROOT, "data", "review")
CACHE = os.path.join(REV, "info_cache")
BATCH = 10
README_CHARS = 4000
README_NAMES = ["README.md", "README.adoc", "README.rst", "README.markdown", "README.txt", "README",
                "readme.md", "Readme.md", "README.MD", "README.asciidoc", "README.textile"]
SIDE_DIRS = re.compile(r"(^|/)(tests?|test-?data|testing|examples?|samples?|demos?|docs?|documentation|"
                       r"tutorials?|fixtures|[^/]*\.tests?|[^/]*\.examples?|[^/]*\.tests?\.[^/]*)(/|$)", re.I)
AGENT_FILES = re.compile(r"(^|/)(AGENTS\.md|CLAUDE\.md|GEMINI\.md|\.cursorrules|copilot-instructions\.md)$"
                         r"|(^|/)\.cursor/rules/|(^|/)\.claude/", re.I)


def rest(path, tok):
    """GET from the REST API with waiting on rate limits and retries on network errors; None for 404/409."""
    wait = 30
    while True:
        req = urllib.request.Request("https://api.github.com" + path, headers={
            "Authorization": f"bearer {tok}", "Accept": "application/vnd.github+json",
            "User-Agent": "mde-agents-repo-info"})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (404, 409, 422, 451):
                return None
            if e.code == 401:
                H.log("HTTP 401: GitHub rejected the token. Set GITHUB_TOKEN and run again.")
                sys.exit(1)
            if e.code in (403, 429):
                ra, reset = e.headers.get("Retry-After"), e.headers.get("X-RateLimit-Reset")
                pause = int(ra) + 5 if ra else (max(int(reset) - int(time.time()), 0) + 10 if reset else 120)
                H.log(f"REST rate limited; waiting {pause // 60} min {pause % 60} s")
                time.sleep(pause)
                continue
            H.log(f"REST HTTP {e.code}; retry in {wait} s")
        except Exception as e:
            H.log(f"REST network error ({type(e).__name__}); retry in {wait} s")
        time.sleep(wait)
        wait = min(wait * 2, 900)


def cached(name, fn):
    path = os.path.join(CACHE, name)
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    data = fn()
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(data, f)
    os.replace(path + ".tmp", path)
    return data


def meta_query(batch):
    parts = []
    for i, r in enumerate(batch):
        owner, name = r["repo"].split("/", 1)
        rd = " ".join(f'f{k}: object(expression: {H.s("HEAD:" + n)}) {{ ... on Blob {{ text byteSize }} }}'
                      for k, n in enumerate(README_NAMES))
        parts.append(
            f'r{i}: repository(owner: {H.s(owner)}, name: {H.s(name)}) {{ description homepageUrl isArchived '
            f'isFork isTemplate primaryLanguage {{ name }} licenseInfo {{ spdxId }} '
            f'languages(first: 5, orderBy: {{field: SIZE, direction: DESC}}) {{ nodes {{ name }} }} '
            f'repositoryTopics(first: 20) {{ nodes {{ topic {{ name }} }} }} '
            f'defaultBranchRef {{ name }} {rd} }}')
    return "query { rateLimit { remaining resetAt } " + " ".join(parts) + " }"


def summarise_tree(tree):
    paths = [t["path"] for t in (tree or {}).get("tree", []) if t.get("type") == "blob"]
    by_type, side, gen, dirs, examples = Counter(), 0, 0, Counter(), []
    agent_files = sorted({p for p in paths if AGENT_FILES.search(p)})[:10]
    for p in paths:
        t = MDE_EXT.get(os.path.splitext(p.lower())[1])
        if not t:
            continue
        by_type[t] += 1
        if GENERATED_DIRS.search(p.lower()):
            gen += 1
        elif SIDE_DIRS.search(p):
            side += 1
        dirs["/".join(p.split("/")[:-1][:2]) or "."] += 1
        if len(examples) < 15:
            examples.append(p)
    n_mde = sum(by_type.values())
    return dict(n_files=len(paths), tree_truncated=bool((tree or {}).get("truncated")),
                tree_available=tree is not None and "tree" in (tree or {}),
                mde_files=n_mde, mde_by_type=dict(by_type.most_common()),
                mde_in_test_example_doc=side, mde_in_generated=gen,
                mde_main=n_mde - side - gen, mde_top_dirs=dict(dirs.most_common(5)),
                mde_example_paths=examples, agent_instruction_files=agent_files)


def main():
    dry = "--dry-run" in sys.argv
    os.makedirs(CACHE, exist_ok=True)
    os.makedirs(os.path.join(ROOT, "logs"), exist_ok=True)
    H.LOG = os.path.join(ROOT, "logs", "repo_info.log")
    repos = H.read_csv(os.path.join(REV, "repo_review_list.csv"))
    todo_meta = [r for r in repos if not os.path.exists(os.path.join(CACHE, f"meta_{r['repo_id']}.json"))]
    todo_tree = [r for r in repos if not os.path.exists(os.path.join(CACHE, f"tree_{r['repo_id']}.json"))]
    H.log(f"=== repo_info: {len(repos)} repositories; metadata to fetch {len(todo_meta)}, trees to fetch {len(todo_tree)}")
    if dry:
        return
    tok = os.environ.get("GITHUB_TOKEN", "").strip()
    if not tok:
        H.log("GITHUB_TOKEN is not set")
        sys.exit(1)
    H.keep_awake(True)
    try:
        # metadata + README, batched; split on server timeouts
        def fetch(batch):
            try:
                res = H.gql(meta_query(batch), tok, fail_fast=True)
            except H.Transient:
                if len(batch) == 1:
                    H.log(f"  {batch[0]['repo']}: metadata query keeps timing out, skipped (rerun later)")
                    return
                h = len(batch) // 2
                fetch(batch[:h])
                fetch(batch[h:])
                return
            data = res.get("data") or {}
            for i, r in enumerate(batch):
                d = data.get(f"r{i}")
                with open(os.path.join(CACHE, f"meta_{r['repo_id']}.json"), "w", encoding="utf-8") as f:
                    json.dump(d, f)

        for b in range(0, len(todo_meta), BATCH):
            fetch(todo_meta[b:b + BATCH])
            if (b // BATCH) % 10 == 9 or b + BATCH >= len(todo_meta):
                H.log(f"metadata {min(b + BATCH, len(todo_meta))}/{len(todo_meta)}")
        # file trees, one REST call per repository
        for k, r in enumerate(todo_tree, 1):
            cached(f"tree_{r['repo_id']}.json",
                   lambda: rest(f"/repos/{r['repo']}/git/trees/HEAD?recursive=1", tok) or {"missing": True})
            if k % 50 == 0 or k == len(todo_tree):
                H.log(f"trees {k}/{len(todo_tree)}")
    finally:
        H.keep_awake(False)

    # assemble outputs from the cache
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    jl, rows = [], []
    for r in repos:
        mp, tp = os.path.join(CACHE, f"meta_{r['repo_id']}.json"), os.path.join(CACHE, f"tree_{r['repo_id']}.json")
        if not (os.path.exists(mp) and os.path.exists(tp)):
            continue
        meta = json.load(open(mp, encoding="utf-8")) or {}
        tree = json.load(open(tp, encoding="utf-8"))
        readme_name, readme = "", ""
        for k, n in enumerate(README_NAMES):
            o = meta.get(f"f{k}")
            if o and o.get("text"):
                readme_name, readme = n, o["text"][:README_CHARS]
                break
        info = dict(
            repo=r["repo"], repo_id=r["repo_id"], url=r["url"], source_sample=r["source_sample"],
            source=r["source"], group=r["group"], tech_tags=r["tech_tags"], matched_ext=r["matched_ext"],
            xtext_emse_type=r["xtext_emse_type"], stars=r["stars"], created_at=r["created_at"],
            pushed_at=r["pushed_at"], prs_window=r["prs_window"], agents_high=r["agents_high"],
            repo_available=bool(meta), description=meta.get("description") or "",
            homepage=meta.get("homepageUrl") or "",
            topics=[n["topic"]["name"] for n in ((meta.get("repositoryTopics") or {}).get("nodes") or [])],
            primary_language=((meta.get("primaryLanguage") or {}).get("name")) or "",
            languages=[n["name"] for n in ((meta.get("languages") or {}).get("nodes") or [])],
            license=((meta.get("licenseInfo") or {}).get("spdxId")) or "",
            is_template=meta.get("isTemplate", ""), readme_file=readme_name, readme_excerpt=readme,
            collected=now, **summarise_tree(tree if not tree.get("missing") else None))
        jl.append(info)
        rows.append({k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v)
                     for k, v in info.items() if k != "readme_excerpt"})
    with open(os.path.join(REV, "repo_info.jsonl"), "w", encoding="utf-8") as f:
        for x in jl:
            f.write(json.dumps(x, ensure_ascii=False) + "\n")
    if rows:
        H.write_csv(os.path.join(REV, "repo_info.csv"), rows, list(rows[0].keys()))
    missing = len(repos) - len(jl)
    H.log(f"wrote repo_info.jsonl / repo_info.csv ({len(jl)} repositories"
          + (f"; {missing} incomplete, run again" if missing else "") + ")")
    c = Counter()
    for x in jl:
        c["no README"] += not x["readme_file"]
        c["tree truncated"] += x["tree_truncated"]
        c["no tree"] += not x["tree_available"]
        c["repo unavailable"] += not x["repo_available"]
        c["no MDE file in current tree"] += x["tree_available"] and x["mde_files"] == 0
        c["has agent instruction files"] += bool(x["agent_instruction_files"])
    H.log("checks: " + ", ".join(f"{k} {v}" for k, v in c.items()))


if __name__ == "__main__":
    main()
