#!/usr/bin/env python3
r"""
Pilot pipeline: AI coding agent traces in MDE repositories.

Every step works on the files in the CURRENT directory, so run it inside a sample folder
(data/baseline or data/supplement), for example from data/baseline:
    py ..\..\scripts\pilot.py repos     # 1. verify repositories (ID, name, fork, archived, accessibility)
    py ..\..\scripts\pilot.py prs       # 2. collect PRs created in the observation window, classify authorship
    py ..\..\scripts\pilot.py commits   # 2a. commit-level agent evidence (rules v1.1)
    py ..\..\scripts\pilot.py dslext    # 2b. DSL file extensions declared in agent repos (.mwe2, plugin.xml, langium-config.json)
    py ..\..\scripts\pilot.py files     # 3. changed files of agent candidate PRs, MDE artifact tagging
    py ..\..\scripts\pilot.py summary   # 4. write pilot_summary.md
    py ..\..\scripts\pilot.py search    # supplementary code search; run in data/baseline, writes to
                                         # ../supplement (override with PILOT_SUPPLEMENT_DIR)
For the supplementary sample set PILOT_ACTIVE_ONLY=1 (PRs only from repositories pushed in the window).
The scripts/run_*.ps1 files run these steps in the right folders.

API responses are cached in ./pilot_cache, so every step can be resumed. Requires GITHUB_TOKEN.
Offline mode (PILOT_OFFLINE=1): only cached responses are used and nothing is sent to GitHub, so a rerun
reproduces the frozen data exactly and results change only when the rules change. A step stops with an
error (exit code 3) if anything it needs is not in the cache.
Python standard library only. Detection rules: see DETECTION_RULES_VERSION.
"""
import csv, http.client, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from collections import Counter, defaultdict

DETECTION_RULES_VERSION = "v1.1-2026-12-08"
WINDOW_START = "2025-01-01T00:00:00Z"
WINDOW_END = "2026-11-30T23:59:59Z"
REPO_BATCH = 40
PR_BATCH = 10
PR_PAGE = 50
CACHE = "pilot_cache"
API = "https://api.github.com/graphql"

# ---------------------------------------------------------------- detection rules (v1)
# Changes v0 -> v1: three agent accounts found in the stage-1 bot list; extended signature catalogue; the Claude
# co-author trailer now requires an anthropic.com address (avoids people named Claude); commit-level evidence
# (step "commits"). All rules are candidates checked in the manual audit.
# PR author logins (lower case, without "[bot]") that are agents opening PRs themselves.
AGENT_AUTHORS = {
    "copilot": "Copilot", "copilot-swe-agent": "Copilot",
    "devin-ai-integration": "Devin",
    "google-labs-jules": "Jules",
    "cursor": "Cursor", "cursoragent": "Cursor",
    "claude": "Claude",
    "openhands-agent": "OpenHands", "openhands": "OpenHands",
    "sweep-ai": "Sweep",
    "codegen-sh": "Codegen",
    "amazon-q-developer": "Amazon Q",
    # v1: found in stage-1 bot list (to verify in audit)
    "genspark-ai-developer": "Genspark",
    "arena-ai-coding-agent": "Arena",
    "dpyc-agentic-desk": "dpyc-agentic-desk",
}
# Tool-generated signatures. Applied to PR bodies (step prs) and to commit messages and commit authors
# (step commits). A mere mention of a tool does not count; patterns target generated strings.
SIGNATURES = [
    ("Claude", re.compile(r"Generated with \[?Claude Code|claude\.ai/code|claude\.com/claude-code"
                          r"|Co-Authored-By:[^\n]*noreply@anthropic\.com", re.I)),
    ("Codex", re.compile(r"chatgpt\.com/codex", re.I)),
    ("Copilot", re.compile(r"Copilot@users\.noreply\.github\.com|copilot-swe-agent", re.I)),
    ("Devin", re.compile(r"app\.devin\.ai|devin-ai-integration", re.I)),
    ("Cursor", re.compile(r"cursor\.com/(agents|background-agent)|cursoragent@cursor\.com", re.I)),
    ("Jules", re.compile(r"jules\.google|google-labs-jules", re.I)),
    ("Aider", re.compile(r"^aider: |\(aider\)|aider\.chat", re.I | re.M)),
    ("Amp", re.compile(r"ampcode\.com/threads|^Amp-Thread", re.I | re.M)),
    ("OpenCode", re.compile(r"opencode\.ai", re.I)),
    ("Gemini CLI", re.compile(r"Generated (with|by) \[?Gemini CLI", re.I)),
    ("Windsurf", re.compile(r"Generated (with|by) \[?(Windsurf|Cascade)", re.I)),
    ("Junie", re.compile(r"Generated (with|by) \[?Junie", re.I)),
    ("Kiro", re.compile(r"Generated (with|by) \[?Kiro", re.I)),
]
BODY_SIGNATURES = SIGNATURES  # kept for backwards compatibility
# Head branch prefixes typical for agents (weak evidence on their own).
BRANCH_PREFIXES = {"codex/": "Codex", "cursor/": "Cursor", "copilot/": "Copilot",
                   "claude/": "Claude", "devin/": "Devin", "jules/": "Jules"}
# Non-agent automation, recorded as bot_other.
KNOWN_NON_AGENT_BOTS = {"dependabot", "renovate", "github-actions", "pre-commit-ci", "snyk-bot",
                        "imgbot", "allcontributors", "greenkeeper", "mergify", "coderabbitai"}

# MDE artifact extensions (core). '.cs' (EMFText) is excluded: it collides with C#.
MDE_EXT = {
    ".ecore": "ecore", ".genmodel": "ecore", ".xcore": "xcore", ".emf": "emfatic",
    ".xtext": "xtext", ".mwe2": "mwe2",
    ".ocl": "ocl", ".atl": "atl", ".qvto": "qvto",
    ".eol": "epsilon", ".etl": "epsilon", ".evl": "epsilon", ".egl": "epsilon", ".egx": "epsilon",
    ".ecl": "epsilon", ".eml": "epsilon", ".epl": "epsilon", ".ewl": "epsilon", ".flock": "epsilon",
    ".henshin": "henshin", ".henshin_diagram": "henshin",
    ".mtl": "acceleo", ".jet": "jet", ".javajet": "jet",
    ".odesign": "sirius", ".aird": "sirius",
    ".gmfgraph": "gmf", ".gmfmap": "gmf", ".gmftool": "gmf", ".gmfgen": "gmf",
    ".xmi": "model-instance",
    ".langium": "langium", ".sysml": "sysml",
}
SUPPORT_EXT = {".xtend": "xtend"}
GENERATED_DIRS = re.compile(r"(^|/)(src-gen|xtend-gen|gen|[^/]*generated[^/]*)/")


# ---------------------------------------------------------------- GitHub API helpers
def token():
    t = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not t and os.environ.get("PILOT_OFFLINE") == "1":
        return "offline"  # never sent: offline mode only reads the cache
    if not t:
        sys.exit("Set GITHUB_TOKEN first, e.g. in PowerShell:  $env:GITHUB_TOKEN = \"ghp_...\"")
    return t


class Transient(Exception):
    pass


def gql(query, tok, tries=6, fail_fast=False):
    """POST a GraphQL query. With fail_fast, server timeouts (502/504) raise Transient after 2 short retries,
    so the caller can split the query into smaller ones instead of waiting."""
    body = json.dumps({"query": query}).encode()
    timeouts = 0
    for i in range(tries):
        req = urllib.request.Request(API, data=body, headers={
            "Authorization": f"bearer {tok}", "Content-Type": "application/json",
            "User-Agent": "mde-agents-pilot"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                res = json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 401:
                sys.exit("HTTP 401 Bad credentials: GitHub rejected the token. Check that GITHUB_TOKEN is complete, "
                         "not expired or revoked, and has no extra spaces or quotes.")
            if e.code in (502, 503, 504):
                # GitHub could not finish the query in time: the query is too heavy, not a rate limit.
                timeouts += 1
                if fail_fast and timeouts >= 2:
                    raise Transient()
                time.sleep(5 * timeouts)
                continue
            wait = int(e.headers.get("Retry-After") or 0) or min(60 * (i + 1), 300)
            print(f"  HTTP {e.code}, retry in {wait}s")
            time.sleep(wait)
            continue
        except (urllib.error.URLError, TimeoutError, ConnectionError, http.client.HTTPException,
                json.JSONDecodeError) as e:
            # dropped connection or truncated response (often a very large result): retry, then let the
            # caller split the query when fail_fast is set
            print(f"  network error {type(e).__name__}, retry")
            timeouts += 1
            if fail_fast and timeouts >= 2:
                raise Transient()
            time.sleep(10 * timeouts)
            continue
        errs = [x for x in res.get("errors", []) if x.get("type") != "NOT_FOUND"]
        if errs and not res.get("data"):
            if any(x.get("type") == "RATE_LIMITED" for x in errs):
                print("  rate limited, sleeping 10 min")
                time.sleep(600)
                continue
            print("  GraphQL error:", errs[:2])
            time.sleep(10 * (i + 1))
            continue
        rl = (res.get("data") or {}).get("rateLimit")
        if rl and rl["remaining"] < 100:
            print(f"  rate limit low ({rl['remaining']}), sleeping until reset {rl['resetAt']}")
            time.sleep(900)
        return res
    if fail_fast:
        raise Transient()
    raise RuntimeError("GraphQL request failed repeatedly")


def rest(path, tok, tries=5):
    """GET from the GitHub REST API; returns parsed JSON or None for 404/409 (missing or empty repo)."""
    for i in range(tries):
        req = urllib.request.Request("https://api.github.com" + path, headers={
            "Authorization": f"bearer {tok}", "Accept": "application/vnd.github+json",
            "User-Agent": "mde-agents-pilot"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (404, 409, 422):
                return None
            if e.code == 401:
                sys.exit("HTTP 401 Bad credentials")
            wait = int(e.headers.get("Retry-After") or 0) or 30 * (i + 1)
            print(f"  HTTP {e.code}, retry in {wait}s")
            time.sleep(wait)
        except (urllib.error.URLError, TimeoutError, ConnectionError, http.client.HTTPException,
                json.JSONDecodeError) as e:
            print(f"  network error {type(e).__name__}, retry")
            time.sleep(10 * (i + 1))
    return None


def s(x):
    return json.dumps(x)


OFFLINE = os.environ.get("PILOT_OFFLINE") == "1"
OFFLINE_MISSES = []


class OfflineMiss(Transient):
    """Raised in offline mode when a response is not in the cache. It is a Transient, so the existing
    fallbacks (smaller queries) are tried, still only from the cache."""


def cached(name, fn):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, name)
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    if OFFLINE:
        OFFLINE_MISSES.append(name)
        raise OfflineMiss(name)
    data = fn()
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(data, f)
    os.replace(path + ".tmp", path)
    return data


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {path} ({len(rows)} rows)")


# ---------------------------------------------------------------- step 1: repositories
REPO_FIELDS = ("id databaseId nameWithOwner isFork isArchived isPrivate isMirror createdAt pushedAt "
               "stargazerCount parent { nameWithOwner } pullRequests { totalCount }")


def step_repos():
    tok = token()
    repos = read_csv("repositories.csv")
    out = []
    for b in range(0, len(repos), REPO_BATCH):
        batch = repos[b:b + REPO_BATCH]
        parts = [f'r{i}: repository(owner: {s(r["owner"])}, name: {s(r["name"])}) {{ {REPO_FIELDS} }}'
                 for i, r in enumerate(batch)]
        q = "query { rateLimit { remaining resetAt } " + " ".join(parts) + " }"
        res = cached(f"repos_{b:05d}.json", lambda: gql(q, tok))
        data = res.get("data") or {}
        for i, r in enumerate(batch):
            d = data.get(f"r{i}")
            row = {k: r[k] for k in ("full_name", "source", "stage", "tech_tags", "xtext_emse_type")}
            if d is None:
                row["status"] = "not_found"
            else:
                row.update(status="ok", node_id=d["id"], repo_id=d["databaseId"],
                           current_name=d["nameWithOwner"], is_fork=d["isFork"], is_archived=d["isArchived"],
                           is_mirror=d["isMirror"], parent=(d["parent"] or {}).get("nameWithOwner", ""),
                           created_at=d["createdAt"], pushed_at=d["pushedAt"], stars=d["stargazerCount"],
                           total_prs=d["pullRequests"]["totalCount"])
            out.append(row)
        print(f"repos {min(b + REPO_BATCH, len(repos))}/{len(repos)}")
    seen = {}
    for row in out:
        if row["status"] == "ok":
            if row["repo_id"] in seen:
                row["duplicate_of"] = seen[row["repo_id"]]
            else:
                seen[row["repo_id"]] = row["full_name"]
    write_csv("repo_status.csv", out, ["full_name", "current_name", "repo_id", "node_id", "status", "duplicate_of",
                                       "source", "stage", "tech_tags", "xtext_emse_type", "is_fork", "is_archived",
                                       "is_mirror", "parent", "created_at", "pushed_at", "stars", "total_prs"])


# ---------------------------------------------------------------- step 2: PRs
PR_FIELDS = ("number createdAt closedAt mergedAt state title headRefName isCrossRepository "
             "changedFiles additions deletions author { login __typename }")  # no body: bodies are fetched later


def classify(pr):
    """Return (category, agent, evidence, confidence)."""
    a = pr.get("author") or {}
    login = (a.get("login") or "").lower().removesuffix("[bot]")
    is_bot = a.get("__typename") == "Bot" or (a.get("login") or "").endswith("[bot]")
    if login in AGENT_AUTHORS:
        return "agent_direct", AGENT_AUTHORS[login], f"author:{login}", "high"
    body = pr.get("body") or ""
    for agent, rx in BODY_SIGNATURES:
        if rx.search(body):
            return "agent_assisted", agent, f"body:{rx.search(body).group(0)[:40]}", "high"
    branch = (pr.get("headRefName") or "").lower()
    for pref, agent in BRANCH_PREFIXES.items():
        if branch.startswith(pref):
            return "agent_assisted", agent, f"branch:{pref}", "low"
    if is_bot or login in KNOWN_NON_AGENT_BOTS:
        return "bot_other", "", f"author:{login}", ""
    if not login:
        return "unknown", "", "author:ghost", ""
    return "human_no_evidence", "", "", ""


def in_window(ts):
    return WINDOW_START <= ts <= WINDOW_END


PAGE_SIZES = (100, 40, 15, 5)
MAX_PRS = int(os.environ.get("PILOT_MAX_PRS", "2000"))  # all-time PR count above which a repo is skipped
VERBOSE = os.environ.get("PILOT_VERBOSE") == "1"  # progress log every ~100 items (used for the large-repo sample)
BODY_BATCH = 25


def needs_body(p):
    """Bodies are only needed when the author alone does not decide the category."""
    a = p.get("author") or {}
    login = (a.get("login") or "").lower().removesuffix("[bot]")
    is_bot = a.get("__typename") == "Bot" or (a.get("login") or "").endswith("[bot]")
    return not (login in AGENT_AUTHORS or is_bot or login in KNOWN_NON_AGENT_BOTS or not login)


def step_prs():
    tok = token()
    repos = [r for r in read_csv("repo_status.csv")
             if r["status"] == "ok" and not r.get("duplicate_of") and int(r["total_prs"] or 0) > 0]
    if os.environ.get("PILOT_ACTIVE_ONLY") == "1":
        # supplementary samples: only repositories pushed in the observation window (sampling rule, see proposal 5.1)
        repos = [r for r in repos if (r.get("pushed_at") or "") >= WINDOW_START]
        print("PILOT_ACTIVE_ONLY=1: keeping only repositories pushed in the window")
    large = [r for r in repos if int(r["total_prs"]) > MAX_PRS]
    large_ids = {r["repo_id"] for r in large}
    write_csv("prs_skipped_large.csv", sorted(large, key=lambda r: -int(r["total_prs"])),
              ["current_name", "repo_id", "source", "tech_tags", "total_prs", "stars", "pushed_at"])
    print(f"{len(repos) - len(large)} repositories with 1..{MAX_PRS} PRs; {len(large)} larger repositories skipped "
          f"(see prs_skipped_large.csv)")

    def page(size, cursor):
        after = f', after: {s(cursor)}' if cursor else ""
        return (f'... on Repository {{ pullRequests(first: {size}{after}, orderBy: {{field: CREATED_AT, '
                f'direction: DESC}}) {{ pageInfo {{ hasNextPage endCursor }} nodes {{ {PR_FIELDS} }} }} }}')

    def one_page(node_id, cursor, key, start=0):
        """Fetch one page; shrink the page size on timeouts. Returns (connection, size index used)."""
        for k in range(start, len(PAGE_SIZES)):
            q = ("query { rateLimit { remaining resetAt } r: node(id: " + s(node_id) + ") { "
                 + page(PAGE_SIZES[k], cursor) + " } }")
            try:
                res = cached(key, lambda: gql(q, tok, fail_fast=True))
                return ((res.get("data") or {}).get("r") or {}).get("pullRequests"), k
            except Transient:
                print(f"    timeout with page size {PAGE_SIZES[k]}, trying smaller")
        return None, start

    # ---- phase A: list PRs (light fields only) and keep those created in the window
    window, incomplete = [], []
    if VERBOSE:
        for r in repos:
            print(f"  {r['current_name']}: {r['total_prs']} PRs all-time (only PRs created since {WINDOW_START[:10]} "
                  f"are read; listing stops at the window start)")
    for b in range(0, len(repos), PR_BATCH):
        batch = repos[b:b + PR_BATCH]
        old = os.path.join(CACHE, f"prs_{b:05d}.json")  # cache from the earlier version (with bodies) is reused
        key = f"prs_{b:05d}.json" if os.path.exists(old) else f"prsL_{b:05d}.json"
        # batches keep their positions in the full list so that cached files stay aligned; large repos are skipped
        parts = [f'r{i}: node(id: {s(r["node_id"])}) {{ {page(PAGE_SIZES[0], None)} }}' for i, r in enumerate(batch)
                 if r["repo_id"] not in large_ids]
        q = "query { rateLimit { remaining resetAt } " + " ".join(parts) + " }"
        try:
            res = cached(key, lambda: gql(q, tok, fail_fast=True)) if parts else None
        except Transient:
            res = None
        for i, r in enumerate(batch):
            if r["repo_id"] in large_ids:
                continue
            conn = (((res or {}).get("data") or {}).get(f"r{i}") or {}).get("pullRequests") if res else None
            k = 0
            if conn is None:
                conn, k = one_page(r["node_id"], None, f"prsL_single_{r['repo_id']}.json")
            if conn is None:
                incomplete.append(r["current_name"])
                continue
            nodes, pi, n = list(conn["nodes"]), conn["pageInfo"], 0
            if VERBOSE:
                print(f"  reading {r['current_name']} ({r['total_prs']} PRs all-time): {len(nodes)} listed, "
                      f"reached {nodes[-1]['createdAt'][:10] if nodes else '-'}")
            while pi.get("hasNextPage") and nodes and nodes[-1]["createdAt"] >= WINDOW_START:
                n += 1
                before = len(nodes)
                if not VERBOSE and n % 10 == 0:
                    print(f"    {r['current_name']}: {len(nodes)} PRs listed so far")
                c2, k = one_page(r["node_id"], pi["endCursor"], f"prsL_more_{r['repo_id']}_{n:03d}.json", k)
                if c2 is None:
                    incomplete.append(r["current_name"])
                    break
                nodes += c2["nodes"]
                pi = c2["pageInfo"]
                if VERBOSE and (len(nodes) // 100 > before // 100) and nodes:
                    print(f"    {r['current_name']}: {len(nodes)} PRs listed, reached {nodes[-1]['createdAt'][:10]}")
            if VERBOSE:
                print(f"  done {r['current_name']}: {sum(in_window(p['createdAt']) for p in nodes)} PRs in window")
            for p in nodes:
                if in_window(p["createdAt"]):
                    window.append((r, p))
        print(f"list {min(b + PR_BATCH, len(repos))}/{len(repos)} repos, {len(window)} window PRs so far")

    # ---- phase B: fetch bodies only for PRs whose category depends on the body
    todo = defaultdict(list)
    for r, p in window:
        if "body" not in p and needs_body(p):
            todo[(r["current_name"], r["repo_id"])].append(p)
    total = sum(len(v) for v in todo.values())
    print(f"fetching bodies for {total} PRs in {len(todo)} repositories")
    bodies, done = {}, 0

    def fetch_bodies(name, rid, nums):
        owner, rname = name.split("/", 1)
        parts = [f"p{n}: pullRequest(number: {n}) {{ body }}" for n in nums]
        q = (f"query {{ rateLimit {{ remaining resetAt }} repository(owner: {s(owner)}, name: {s(rname)}) {{ "
             + " ".join(parts) + " } }")
        try:
            res = cached(f"body_{rid}_{nums[0]}_{len(nums)}.json", lambda: gql(q, tok, fail_fast=True))
        except Transient:
            if len(nums) == 1:
                print(f"    body of {name}#{nums[0]} unavailable")
                return
            h = len(nums) // 2
            fetch_bodies(name, rid, nums[:h])
            fetch_bodies(name, rid, nums[h:])
            return
        repo = (res.get("data") or {}).get("repository") or {}
        for n in nums:
            bodies[(rid, n)] = ((repo.get(f"p{n}") or {}).get("body")) or ""

    for (name, rid), ps in todo.items():
        nums = sorted(p["number"] for p in ps)
        for j in range(0, len(nums), BODY_BATCH):
            fetch_bodies(name, rid, nums[j:j + BODY_BATCH])
            if VERBOSE and (j + BODY_BATCH) % 100 == 0:
                print(f"    {name}: bodies {min(j + BODY_BATCH, len(nums))}/{len(nums)}")
        done += len(nums)
        if VERBOSE or done % 500 < len(nums):
            print(f"bodies {done}/{total}")

    # ---- classify and write
    prs = []
    for r, p in window:
        if "body" not in p:
            p["body"] = bodies.get((r["repo_id"], p["number"]), "")
        cat, agent, ev, conf = classify(p)
        a = p.get("author") or {}
        prs.append(dict(repo=r["current_name"], repo_id=r["repo_id"], source=r["source"],
                        number=p["number"], author=a.get("login", ""), author_type=a.get("__typename", ""),
                        category=cat, agent=agent, evidence=ev, confidence=conf,
                        created_at=p["createdAt"], closed_at=p["closedAt"] or "", merged_at=p["mergedAt"] or "",
                        state=p["state"], head_branch=p["headRefName"], cross_repo=p["isCrossRepository"],
                        changed_files=p["changedFiles"], additions=p["additions"], deletions=p["deletions"],
                        title=p["title"][:200]))
    write_csv("prs_window.csv", prs, ["repo", "repo_id", "source", "number", "author", "author_type", "category",
                                      "agent", "evidence", "confidence", "created_at", "closed_at", "merged_at",
                                      "state", "head_branch", "cross_repo", "changed_files", "additions",
                                      "deletions", "title"])
    with open("prs_incomplete.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(sorted(set(incomplete))))
    print(f"{len(set(incomplete))} repositories incomplete (see prs_incomplete.txt; rerun to retry)")


# ---------------------------------------------------------------- step 3: files of agent PRs
def mde_tags(path, dsl_exts=frozenset()):
    p = path.lower()
    ext = os.path.splitext(p)[1]
    t = MDE_EXT.get(ext) or ("dsl-instance" if ext in dsl_exts else None)
    return t, SUPPORT_EXT.get(ext), bool(GENERATED_DIRS.search(p))


# Extensions that a DSL may declare but that are too generic to count as DSL instances.
GENERIC_EXT = {".txt", ".xml", ".json", ".yaml", ".yml", ".java", ".js", ".ts", ".py", ".c", ".h", ".cpp",
               ".cs", ".md", ".html", ".css", ".sql", ".csv", ".properties", ".ini", ".cfg", ".conf", ".sh",
               ".kt", ".scala", ".go", ".rs", ".rb", ".php", ".xmi", ".ecore", ".xtext"}
MWE2_EXT = re.compile(r'(?:fileExtensions|file\.extensions)\s*=\s*"([^"]+)"')
PLUGIN_EXT = re.compile(r'\b(?:fileExtensions|extensions)\s*=\s*"([^"]+)"')


def load_dsl_exts():
    """Automatically found extensions, then manual corrections from dsl_extensions_manual.csv
    (columns: repo, extension, action [add|remove], reason)."""
    out = defaultdict(set)
    ids = {}
    if os.path.exists("dsl_extensions.csv"):
        for r in read_csv("dsl_extensions.csv"):
            ids[r["repo"].lower()] = r["repo_id"]
            if r["usable"] == "True":
                out[r["repo_id"]].add(r["extension"])
    if os.path.exists("dsl_extensions_manual.csv"):
        if os.path.exists("prs_window.csv"):
            for p in read_csv("prs_window.csv"):
                ids.setdefault(p["repo"].lower(), p["repo_id"])
        for r in read_csv("dsl_extensions_manual.csv"):
            rid = ids.get(r["repo"].strip().lower())
            if not rid:
                print(f"  manual extension: unknown repo {r['repo']}, ignored")
                continue
            e = "." + r["extension"].strip().lstrip(".").lower()
            (out[rid].add if r["action"].strip().lower() == "add" else out[rid].discard)(e)
    return out


def step_dslext():
    """Find DSL file extensions declared in each agent repo (Xtext .mwe2, Eclipse plugin.xml, langium-config.json)."""
    tok = token()
    repos = {}
    for p in read_csv("prs_window.csv"):
        if p["category"].startswith("agent"):
            repos[p["repo_id"]] = p["repo"]
    print(f"{len(repos)} repositories with agent candidate PRs")
    rows = []
    for k, (rid, name) in enumerate(sorted(repos.items(), key=lambda x: x[1].lower()), 1):
        tree = cached(f"tree_{rid}.json", lambda: rest(f"/repos/{name}/git/trees/HEAD?recursive=1", tok) or {})
        paths = [t["path"] for t in tree.get("tree", []) if t.get("type") == "blob"]
        def is_cfg(x):
            low = x.lower()
            return (low.endswith(".mwe2") or low.endswith("langium-config.json")
                    or low.endswith("/plugin.xml") or low == "plugin.xml")
        cfg = [x for x in paths if is_cfg(x) and not GENERATED_DIRS.search(x.lower())
               and "/bin/" not in "/" + x.lower()][:200]
        found = []
        for j in range(0, len(cfg), 10):
            chunk = cfg[j:j + 10]
            owner, rname = name.split("/", 1)
            parts = [f'f{i}: object(expression: {s("HEAD:" + x)}) {{ ... on Blob {{ text }} }}' for i, x in enumerate(chunk)]
            q = (f"query {{ rateLimit {{ remaining resetAt }} repository(owner: {s(owner)}, name: {s(rname)}) {{ "
                 + " ".join(parts) + " } }")
            res = cached(f"cfg2_{rid}_{j:03d}.json", lambda: gql(q, tok))
            repo = (res.get("data") or {}).get("repository") or {}
            for i, x in enumerate(chunk):
                text = ((repo.get(f"f{i}") or {}).get("text")) or ""
                exts = []
                if x.lower().endswith(".mwe2"):
                    for m in MWE2_EXT.findall(text):
                        exts += [e.strip() for e in m.split(",")]
                elif x.lower().endswith("plugin.xml"):
                    for m in PLUGIN_EXT.findall(text):
                        exts += [e.strip() for e in m.split(",")]
                else:
                    try:
                        for lang in json.loads(text).get("languages", []):
                            exts += lang.get("fileExtensions", [])
                    except (json.JSONDecodeError, AttributeError):
                        pass
                for e in exts:
                    e = "." + e.strip().lstrip(".").lower()
                    if len(e) > 1:
                        found.append((e, x))
        for e, x in sorted(set(found)):
            rows.append(dict(repo=name, repo_id=rid, extension=e, declared_in=x,
                             usable=str(e not in GENERIC_EXT and e not in MDE_EXT),
                             tree_truncated=tree.get("truncated", "")))
        if k % 10 == 0 or k == len(repos):
            print(f"dslext {k}/{len(repos)} repos, {len(rows)} declared extensions")
    write_csv("dsl_extensions.csv", rows, ["repo", "repo_id", "extension", "usable", "declared_in", "tree_truncated"])
    print("now rerun:  py pilot.py files   (uses the cache, only reclassifies)  and  py pilot.py summary")


FILES_BATCH = 10


def step_files():
    tok = token()
    prs = [p for p in read_csv("prs_window.csv") if p["category"].startswith("agent")]
    print(f"{len(prs)} agent candidate PRs")
    files_of = {}

    def single(p):
        """All files of one PR, paginated (also reuses cache files of the earlier version)."""
        owner, name = p["repo"].split("/", 1)
        files, cursor, n = [], None, 0
        while True:
            after = f', after: {s(cursor)}' if cursor else ""
            q = (f'query {{ rateLimit {{ remaining resetAt }} repository(owner: {s(owner)}, name: {s(name)}) {{ '
                 f'pullRequest(number: {p["number"]}) {{ files(first: 100{after}) {{ pageInfo {{ hasNextPage endCursor }} '
                 f'nodes {{ path additions deletions changeType }} }} }} }} }}')
            try:
                res = cached(f"files_{p['repo_id']}_{p['number']}_{n:03d}.json", lambda: gql(q, tok, fail_fast=True))
            except Transient:
                print(f"    files of {p['repo']}#{p['number']} unavailable")
                return None
            conn = ((((res.get("data") or {}).get("repository") or {}).get("pullRequest") or {}).get("files")) or {}
            files += conn.get("nodes") or []
            if not (conn.get("pageInfo") or {}).get("hasNextPage"):
                return files
            cursor, n = conn["pageInfo"]["endCursor"], n + 1

    by_repo = defaultdict(list)
    for p in prs:
        by_repo[(p["repo"], p["repo_id"])].append(p)
    done = 0
    for (repo, rid), ps in by_repo.items():
        ps = sorted(ps, key=lambda p: int(p["number"]))
        for j in range(0, len(ps), FILES_BATCH):
            chunk = ps[j:j + FILES_BATCH]
            todo = [p for p in chunk
                    if not os.path.exists(os.path.join(CACHE, f"files_{rid}_{p['number']}_000.json"))]
            res = None
            if len(todo) > 1:
                owner, name = repo.split("/", 1)
                parts = [f'p{p["number"]}: pullRequest(number: {p["number"]}) {{ files(first: 100) {{ '
                         f'pageInfo {{ hasNextPage endCursor }} nodes {{ path additions deletions changeType }} }} }}'
                         for p in todo]
                q = (f"query {{ rateLimit {{ remaining resetAt }} repository(owner: {s(owner)}, name: {s(name)}) {{ "
                     + " ".join(parts) + " } }")
                try:
                    res = cached(f"filesB_{rid}_{todo[0]['number']}_{len(todo)}.json",
                                 lambda: gql(q, tok, fail_fast=True))
                except Transient:
                    res = None
            repo_data = ((res or {}).get("data") or {}).get("repository") or {}
            for p in chunk:
                conn = (repo_data.get(f"p{p['number']}") or {}).get("files") if p in todo else None
                if conn is not None and not (conn.get("pageInfo") or {}).get("hasNextPage"):
                    files_of[(rid, p["number"])] = conn.get("nodes") or []
                else:
                    files_of[(rid, p["number"])] = single(p)  # cached single result, >100 files, or batch failed
            done += len(chunk)
            if done % 100 < len(chunk) or done == len(prs):
                print(f"files {done}/{len(prs)}")

    dsl = load_dsl_exts()
    out = []
    for p in prs:
        files = files_of.get((p["repo_id"], p["number"]))
        if files is None:
            out.append({**p, "files_fetched": "", "mde_category": "unavailable", "rules_version": DETECTION_RULES_VERSION})
            continue
        mde, support, gen, other = Counter(), 0, 0, 0
        for f in files:
            t, sup, g = mde_tags(f["path"], dsl.get(p["repo_id"], frozenset()))
            if t and not g:
                mde[t] += 1
            elif t and g:
                gen += 1
            elif sup:
                support += 1
            else:
                other += 1
        if mde and other == 0 and support == 0:
            mde_cat = "mde_only"
        elif mde:
            mde_cat = "mixed"
        elif support or gen:
            mde_cat = "indirect"
        else:
            mde_cat = "no_mde"
        out.append({**p, "files_fetched": len(files), "mde_category": mde_cat,
                    "mde_types": ";".join(sorted(mde)), "mde_files": sum(mde.values()),
                    "generated_mde_files": gen, "support_files": support, "other_files": other,
                    "rules_version": DETECTION_RULES_VERSION})
    write_csv("agent_prs.csv", out, ["repo", "repo_id", "source", "number", "author", "category", "agent", "evidence",
                                     "confidence", "created_at", "merged_at", "closed_at", "state", "head_branch",
                                     "changed_files", "files_fetched", "mde_category", "mde_types", "mde_files",
                                     "generated_mde_files", "support_files", "other_files", "title", "rules_version"])


# ---------------------------------------------------------------- step 2c: commit-level evidence
COMMITS_BATCH = 20


COPILOT_LOGINS = {"copilot", "copilot-swe-agent"}
COPILOT_EMAIL = re.compile(r"Copilot@users\.noreply\.github\.com", re.I)


def commit_signature(nodes):
    """Return (agent, evidence) from commit messages and commit authors, or None.
    GitHub lists the git author first, then Co-authored-by authors.
    v1.1: Copilot counts only as the git author of a commit. Copilot as a mere co-author usually means that a
    human applied a Copilot code-review suggestion; such PRs are returned as ("_copilot_suggestion", ...) and are
    not counted as agent PRs."""
    suggestion = None
    for n in nodes:
        c = n.get("commit") or {}
        people = (c.get("authors") or {}).get("nodes") or []
        for k, p in enumerate(people):
            login = (((p.get("user") or {}).get("login")) or "").lower().removesuffix("[bot]")
            is_copilot = login in COPILOT_LOGINS or COPILOT_EMAIL.search(p.get("email") or "")
            if is_copilot:
                if k == 0:
                    return "Copilot", "commit-author:copilot"
                suggestion = ("_copilot_suggestion", "commit-coauthor:copilot")
                continue
            if login in AGENT_AUTHORS:
                return AGENT_AUTHORS[login], f"commit-author:{login}"
        text = (c.get("message") or "") + "\n" + "\n".join(
            f"{p.get('name') or ''} <{p.get('email') or ''}>" for p in people)
        for agent, rx in SIGNATURES:
            if agent == "Copilot":
                continue  # handled above via the git author only
            m = rx.search(text)
            if m:
                return agent, f"commit:{m.group(0)[:40]}"
    return suggestion


def step_commits():
    """Check commits of PRs without agent evidence (and low-confidence ones) for agent traces."""
    tok = token()
    rows = read_csv("prs_window.csv")
    if any(p["evidence"].startswith("commit") for p in rows):
        sys.exit("prs_window.csv already contains commit-level evidence. Run 'prs' first (it rebuilds the file "
                 "from the cache), then 'commits'.")
    write_csv("prs_window_before_commits.csv", rows, list(rows[0].keys()))
    todo = defaultdict(list)
    for i, p in enumerate(rows):
        if p["category"] == "human_no_evidence" or p.get("confidence") == "low":
            todo[(p["repo"], p["repo_id"])].append(i)
    total = sum(len(v) for v in todo.values())
    print(f"checking commits of {total} PRs in {len(todo)} repositories")
    found = {}

    def fetch(name, rid, nums):
        owner, rname = name.split("/", 1)
        parts = [f"p{n}: pullRequest(number: {n}) {{ commits(first: 100) {{ nodes {{ commit {{ message "
                 f"authors(first: 5) {{ nodes {{ name email user {{ login }} }} }} }} }} }} }}" for n in nums]
        q = (f"query {{ rateLimit {{ remaining resetAt }} repository(owner: {s(owner)}, name: {s(rname)}) {{ "
             + " ".join(parts) + " } }")
        try:
            res = cached(f"commits_{rid}_{nums[0]}_{len(nums)}.json", lambda: gql(q, tok, fail_fast=True))
        except Transient:
            if len(nums) == 1:
                print(f"    commits of {name}#{nums[0]} unavailable")
                return
            h = len(nums) // 2
            fetch(name, rid, nums[:h])
            fetch(name, rid, nums[h:])
            return
        repo = (res.get("data") or {}).get("repository") or {}
        for n in nums:
            nodes = (((repo.get(f"p{n}") or {}).get("commits")) or {}).get("nodes") or []
            hit = commit_signature(nodes)
            if hit:
                found[(rid, str(n))] = hit

    done = 0
    for (name, rid), idx in todo.items():
        nums = sorted(int(rows[i]["number"]) for i in idx)
        if VERBOSE:
            print(f"  {name}: checking commits of {len(nums)} PRs")
        for j in range(0, len(nums), COMMITS_BATCH):
            fetch(name, rid, nums[j:j + COMMITS_BATCH])
            if VERBOSE and (j + COMMITS_BATCH) % 100 == 0:
                print(f"    {name}: commits {min(j + COMMITS_BATCH, len(nums))}/{len(nums)}, "
                      f"{len(found)} PRs with commit-level evidence so far")
        done += len(nums)
        if VERBOSE or done % 1000 < len(nums):
            print(f"commits {done}/{total}, {len(found)} PRs with commit-level agent evidence")
    sugg = []
    for p in rows:
        hit = found.get((p["repo_id"], p["number"]))
        if not hit:
            continue
        if hit[0] == "_copilot_suggestion":
            sugg.append(p)  # not an agent PR; recorded separately
            continue
        p["category"], p["agent"], p["evidence"], p["confidence"] = "agent_assisted", hit[0], hit[1], "high"
    write_csv("prs_window.csv", rows, list(rows[0].keys()))
    write_csv("copilot_suggestion_prs.csv", sugg, list(rows[0].keys()))
    agents = Counter(h[0] for h in found.values() if h[0] != "_copilot_suggestion")
    print(f"{sum(agents.values())} PRs upgraded by commit-level evidence; by agent: {dict(agents)}; "
          f"{len(sugg)} PRs only with Copilot as co-author (review suggestions, not counted)")


# ---------------------------------------------------------------- supplementary search (stage 1)
# (stage label, extension, search terms). GitHub code search needs at least one plain search term besides the
# qualifiers, so each extension is searched with terms that almost every file of that type contains; results of
# all terms are merged. Terms are logged in search_log.csv and must be reported as a limitation.
SEARCH_SPECS = [
    ("emf", "ecore", ["EPackage"]), ("emf", "genmodel", ["GenModel"]), ("emf", "xcore", ["package"]),
    ("emf", "atl", ["module"]), ("emf", "eol", ["operation", "var"]), ("emf", "etl", ["rule"]),
    ("emf", "evl", ["context"]), ("emf", "egl", ["var"]), ("emf", "egx", ["rule"]), ("emf", "ecl", ["rule"]),
    ("emf", "odesign", ["viewpoint"]), ("emf", "aird", ["DAnalysis"]), ("emf", "ocl", ["context"]),
    ("emf", "qvto", ["transformation"]), ("emf", "henshin", ["henshin"]), ("emf", "mtl", ["module"]),
    ("sysml", "sysml", ["package"]),
]
SEARCH_MAX_SIZE = 400000     # GitHub only indexes files smaller than 384 KB
SEARCH_INTERVAL = 6.5        # code search allows about 10 requests per minute
_last_search = [0.0]


def search_get(q, page, tok):
    """One code-search request, throttled; waits out rate limits instead of failing."""
    url = ("https://api.github.com/search/code?per_page=100&page=" + str(page)
           + "&q=" + urllib.parse.quote(q))
    for i in range(20):
        wait = SEARCH_INTERVAL - (time.time() - _last_search[0])
        if wait > 0:
            time.sleep(wait)
        _last_search[0] = time.time()
        req = urllib.request.Request(url, headers={"Authorization": f"bearer {tok}",
                                                   "Accept": "application/vnd.github+json",
                                                   "User-Agent": "mde-agents-pilot"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 401:
                sys.exit("HTTP 401 Bad credentials")
            if e.code == 422:
                return {"total_count": 0, "items": [], "incomplete_results": False, "error": "422"}
            reset = e.headers.get("X-RateLimit-Reset")
            retry = e.headers.get("Retry-After")
            if retry:
                sleep = int(retry) + 2
            elif reset and e.headers.get("X-RateLimit-Remaining") == "0":
                sleep = max(int(reset) - int(time.time()), 0) + 5
            else:
                sleep = 30 * (i + 1)
            print(f"    HTTP {e.code}, waiting {sleep}s")
            time.sleep(min(sleep, 3600))
        except (urllib.error.URLError, TimeoutError, ConnectionError, http.client.HTTPException,
                json.JSONDecodeError) as e:
            print(f"    network error {type(e).__name__}, retry")
            time.sleep(20 * (i + 1))
    raise RuntimeError("code search failed repeatedly: " + q)


def step_search():
    tok = token()
    baseline = {r["full_name"].lower() for r in read_csv("repositories.csv")}
    if os.path.exists("repo_status.csv"):
        for r in read_csv("repo_status.csv"):
            if r.get("current_name"):
                baseline.add(r["current_name"].lower())
    found = {}   # full_name lower -> dict
    log = []
    today = time.strftime("%Y-%m-%d")

    def run(stage, ext, term, lo, hi):
        q = f"{term} extension:{ext} size:{lo}..{hi}"
        first = cached(f"search_{ext}_{term}_{lo}_{hi}_01.json", lambda: search_get(q, 1, tok))
        total = first.get("total_count", 0)
        if total > 1000 and hi > lo:
            mid = (lo + hi) // 2
            log.append(dict(query=q, date=today, total_count=total, split="yes", pages=1, truncated="no"))
            run(stage, ext, term, lo, mid)
            run(stage, ext, term, mid + 1, hi)
            return
        pages = min((total + 99) // 100, 10)
        items = list(first.get("items", []))
        for pg in range(2, pages + 1):
            res = cached(f"search_{ext}_{term}_{lo}_{hi}_{pg:02d}.json", lambda: search_get(q, pg, tok))
            items += res.get("items", [])
        for it in items:
            repo = it.get("repository") or {}
            name = repo.get("full_name")
            if not name or repo.get("fork"):
                continue
            d = found.setdefault(name.lower(), {"full_name": name, "stages": set(), "exts": set()})
            d["stages"].add(stage)
            d["exts"].add("." + ext)
        log.append(dict(query=q, date=today, total_count=total, split="no", pages=pages,
                        truncated="yes" if total > 1000 or first.get("incomplete_results") else "no"))

    for stage, ext, terms in SEARCH_SPECS:
        for term in terms:
            print(f"search .{ext} with term '{term}'")
            run(stage, ext, term, 0, SEARCH_MAX_SIZE)
            print(f"  {len(found)} distinct repositories found so far")

    out_dir = os.environ.get("PILOT_SUPPLEMENT_DIR", os.path.join("..", "supplement"))
    os.makedirs(out_dir, exist_ok=True)
    write_csv(os.path.join(out_dir, "search_log.csv"), log,
              ["query", "date", "total_count", "split", "pages", "truncated"])
    rows, in_base = [], 0
    for key, d in sorted(found.items()):
        if key in baseline:
            in_base += 1
            continue
        owner, name = d["full_name"].split("/", 1)
        tags = sorted({MDE_EXT.get(e, e.lstrip(".")) for e in d["exts"]})
        rows.append(dict(full_name=d["full_name"], owner=owner, name=name,
                         source="supp_" + "+".join(sorted(d["stages"])), stage=1,
                         tech_tags=";".join(tags), support_tags="", xtext_emse_type="", mg_paths="",
                         xtext_emse_path="", matched_ext=";".join(sorted(d["exts"]))))
    write_csv(os.path.join(out_dir, "repositories.csv"), rows,
              ["full_name", "owner", "name", "source", "stage", "tech_tags", "support_tags", "xtext_emse_type",
               "mg_paths", "xtext_emse_path", "matched_ext"])
    print(f"{len(found)} distinct non-fork repositories found; {in_base} already in the baseline; "
          f"{len(rows)} new repositories written to {os.path.join(out_dir, 'repositories.csv')}")


# ---------------------------------------------------------------- step 4: summary
def step_summary():
    repos = read_csv("repositories.csv")
    st = read_csv("repo_status.csv")
    prs = read_csv("prs_window.csv")
    ag = read_csv("agent_prs.csv") if os.path.exists("agent_prs.csv") else []
    ok = [r for r in st if r["status"] == "ok" and not r.get("duplicate_of")]
    active = {r["repo_id"] for r in ok if r["pushed_at"] >= WINDOW_START}
    pr_repos = {p["repo_id"] for p in prs}
    cats = Counter(p["category"] for p in prs)
    agent_repos = {p["repo_id"] for p in prs if p["category"].startswith("agent")}
    hi = [a for a in ag if a["confidence"] == "high"]
    hi_mde = [a for a in hi if a["mde_category"] in ("mde_only", "mixed")]
    conc = Counter(a["repo"] for a in hi_mde).most_common(5)
    L = [f"# Pilot summary (rules {DETECTION_RULES_VERSION})", "",
         f"Observation window: {WINDOW_START} to {WINDOW_END}", "", "## Repositories", "",
         "| Item | Count |", "|---|---:|",
         f"| Candidates in repositories.csv | {len(repos)} |",
         f"| Not found (deleted/private/renamed away) | {sum(r['status'] != 'ok' for r in st)} |",
         f"| Duplicates by repository ID | {sum(bool(r.get('duplicate_of')) for r in st)} |",
         f"| Accessible, unique | {len(ok)} |",
         f"| of which forks | {sum(r['is_fork'] == 'True' for r in ok)} |",
         f"| of which archived | {sum(r['is_archived'] == 'True' for r in ok)} |",
         f"| Pushed in window | {len(active)} |",
         f"| Skipped in PR step (> {MAX_PRS} PRs all-time, see prs_skipped_large.csv) | "
         f"{len(read_csv('prs_skipped_large.csv')) if os.path.exists('prs_skipped_large.csv') else 0} |",
         f"| With ≥1 PR created in window | {len(pr_repos)} |",
         f"| With ≥1 agent candidate PR | {len(agent_repos)} |", "",
         "## PRs in window", "", "| Category | PRs |", "|---|---:|"]
    L += [f"| {k} | {v} |" for k, v in cats.most_common()]
    L += ["", "## Agent candidate PRs", "", "| Agent | Confidence | PRs | Repos |", "|---|---|---:|---:|"]
    g = defaultdict(lambda: [0, set()])
    for p in prs:
        if p["category"].startswith("agent"):
            g[(p["agent"], p["confidence"])][0] += 1
            g[(p["agent"], p["confidence"])][1].add(p["repo_id"])
    L += [f"| {a} | {c} | {n} | {len(rs)} |" for (a, c), (n, rs) in sorted(g.items(), key=lambda x: -x[1][0])]
    L += ["", "## Evidence of agent candidate PRs", "", "| Evidence | Confidence | PRs | Repos |", "|---|---|---:|---:|"]
    ev = defaultdict(lambda: [0, set()])
    for p in prs:
        if p["category"].startswith("agent"):
            k = (p["evidence"].split(":")[0], p["confidence"])
            ev[k][0] += 1
            ev[k][1].add(p["repo_id"])
    L += [f"| {e} | {c} | {n} | {len(rs)} |" for (e, c), (n, rs) in sorted(ev.items(), key=lambda x: -x[1][0])]
    L += ["", "## MDE involvement of high-confidence agent PRs", "", "| MDE category | PRs | Repos |", "|---|---:|---:|"]
    for c in ("mde_only", "mixed", "indirect", "no_mde"):
        sel = [a for a in hi if a["mde_category"] == c]
        L.append(f"| {c} | {len(sel)} | {len({a['repo_id'] for a in sel})} |")
    top = Counter(a["repo"] for a in hi).most_common(1)
    if top:
        rest_hi = [a for a in hi if a["repo"] != top[0][0]]
        rest_mde = [a for a in rest_hi if a["mde_category"] in ("mde_only", "mixed")]
        L += ["", f"Excluding the largest contributor ({top[0][0]}, {top[0][1]} PRs): {len(rest_hi)} high-confidence "
                  f"agent PRs in {len({a['repo_id'] for a in rest_hi})} repos; {len(rest_mde)} directly touch MDE "
                  f"artifacts in {len({a['repo_id'] for a in rest_mde})} repos."]
    if repos and "matched_ext" in repos[0]:
        strong_ext = {".ecore", ".genmodel", ".xcore", ".odesign", ".aird", ".henshin", ".qvto", ".sysml"}
        strong = {r["full_name"].lower() for r in repos if set(r["matched_ext"].split(";")) & strong_ext}
        name_of = {r["repo_id"]: (r.get("current_name") or r["full_name"]).lower() for r in st if r.get("repo_id")}
        orig = {r["repo_id"]: r["full_name"].lower() for r in st if r.get("repo_id")}
        is_strong = lambda rid: orig.get(rid) in strong or name_of.get(rid) in strong
        L += ["", "Supplementary sample by search evidence (strong = at least one unambiguous extension):", "",
              "| Evidence | Candidate repos | High-conf. agent PRs touching MDE | Repos |", "|---|---:|---:|---:|"]
        for label, flag in (("strong", True), ("ambiguous-only", False)):
            sel = [a for a in hi_mde if is_strong(a["repo_id"]) == flag]
            n_cand = sum((r["full_name"].lower() in strong) == flag for r in repos)
            L.append(f"| {label} | {n_cand} | {len(sel)} | {len({a['repo_id'] for a in sel})} |")
    dsl_hits = [a for a in hi_mde if "dsl-instance" in a.get("mde_types", "")]
    L += ["", f"Of the MDE-touching PRs, {len(dsl_hits)} change DSL instance files (extensions from dsl_extensions.csv)."]
    L += ["", f"**High-confidence agent PRs directly touching MDE artifacts: {len(hi_mde)} "
              f"in {len({a['repo_id'] for a in hi_mde})} repositories.**", "",
          "Top repositories (concentration check): " + (", ".join(f"{r} ({n})" for r, n in conc) or "none"), "",
          "## For rule refinement (check manually for missed agents)", "",
          "Bot / non-agent authors in window: " + ", ".join(
              f"{k} ({v})" for k, v in Counter(p["author"] for p in prs if p["category"] == "bot_other").most_common(25)),
          "", "Most common head-branch prefixes of human_no_evidence PRs: " + ", ".join(
              f"{k} ({v})" for k, v in Counter(
                  p["head_branch"].split("/")[0] + "/" for p in prs
                  if p["category"] == "human_no_evidence" and "/" in p["head_branch"]).most_common(25))]
    with open("pilot_summary.md", "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("wrote pilot_summary.md")
    print("\n".join(L))


if __name__ == "__main__":
    steps = {"repos": step_repos, "prs": step_prs, "commits": step_commits, "dslext": step_dslext,
             "files": step_files, "summary": step_summary, "search": step_search}
    if len(sys.argv) != 2 or sys.argv[1] not in steps:
        sys.exit(__doc__)
    if OFFLINE:
        print("PILOT_OFFLINE=1: using cached API responses only; no request is sent to GitHub")
    try:
        steps[sys.argv[1]]()
    except OfflineMiss as e:
        sys.exit(f"OFFLINE: response not in cache ({e}); this step needs data that was never downloaded. "
                 f"Outputs of this step were not (completely) written.")
    if OFFLINE and OFFLINE_MISSES:
        print(f"WARNING (offline): {len(OFFLINE_MISSES)} cache misses were bridged by fallbacks or skipped; "
              f"the affected items are reported above as incomplete or unavailable. First misses: "
              f"{OFFLINE_MISSES[:5]}")
        sys.exit(3)
