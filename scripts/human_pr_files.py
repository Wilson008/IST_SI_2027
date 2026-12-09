#!/usr/bin/env python3
"""
RQ2 baseline: fetch the changed-file lists of HUMAN PRs (category human_no_evidence in the frozen
prs_window.csv) in repositories that have high-confidence agent PRs.

Run from anywhere (paths are resolved relative to this script, which lives in <repo>/scripts/):
    $env:GITHUB_TOKEN = "ghp_..."
    py scripts\\human_pr_files.py --dry-run     # count what would be fetched, no token needed
    py scripts\\human_pr_files.py               # fetch (resumable: just run again after any interruption)
    py scripts\\human_pr_files.py --samples large   # only data/large (the large repositories added later)

What it does
- Reads data/baseline and data/supplement: prs_window.csv (frozen v1.1) and agent_prs.csv.
- Repositories in scope: every repo with >=1 high-confidence agent PR. Repos whose agent PRs touch MDE
  artifacts (mde_only / mixed / indirect) are fetched FIRST, so the part RQ2 needs most is done early.
- Selected PRs: category == human_no_evidence (bots and agent PRs excluded). The PR list itself is NOT
  re-queried: it stays the frozen one; only the file lists are fetched now (record the fetch date).
- Each PR's file list is cached as one JSON file in <sample>/human_files_cache/, so a restart skips
  everything already fetched. PRs with >100 files are paged.
- Output per sample (rewritten every ~200 PRs and at the end, always from the cache):
    human_pr_files.csv         repo, repo_id, number, path, additions, deletions, change_type
    human_pr_files_status.csv  repo, repo_id, number, priority, status, n_files, total_count, fetched_at
  status: ok | pr_unavailable | repo_unavailable
- Waits on rate limits, retries network errors with back-off (Wi-Fi drops are fine), splits queries
  that time out, and keeps Windows from going to sleep while it runs.
- Log: logs/human_pr_files.log

Python standard library only.
"""
import csv, json, os, sys, time, urllib.error, urllib.request
from collections import defaultdict
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLES = ["baseline", "supplement"]
for _i, _a in enumerate(sys.argv):  # optional: --samples large   or   --samples baseline,supplement
    if _a == "--samples" and _i + 1 < len(sys.argv):
        SAMPLES = sys.argv[_i + 1].split(",")
API = "https://api.github.com/graphql"
BATCH = 10                 # PRs per GraphQL query
WRITE_EVERY = 200          # rewrite output CSVs every N fetched PRs
MDE_CATS = {"mde_only", "mixed", "indirect", "no_mde"}
MDE_TOUCH = {"mde_only", "mixed", "indirect"}
LOG = None


def log(msg):
    line = f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  {msg}"
    print(line, flush=True)
    if LOG:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")


def keep_awake(on=True):
    """Prevent Windows from sleeping while the script runs (no effect elsewhere)."""
    if os.name != "nt":
        return
    try:
        import ctypes
        ES_CONTINUOUS, ES_SYSTEM_REQUIRED = 0x80000000, 0x00000001
        ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | (ES_SYSTEM_REQUIRED if on else 0))
    except Exception as e:
        log(f"could not disable sleep: {e}")


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, fields):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, path)


def s(x):
    return json.dumps(str(x))


# ---------------------------------------------------------------- scope
def mde_column(rows):
    """Find the column of agent_prs.csv that holds the PR-level MDE category."""
    if not rows:
        return None
    for col in rows[0]:
        vals = {r[col] for r in rows[:500] if r.get(col)}
        if vals and vals <= MDE_CATS:
            return col
    return None


def scope(sample_dir):
    prs = read_csv(os.path.join(sample_dir, "prs_window.csv"))
    agent_repos = {p["repo_id"] for p in prs
                   if p["category"].startswith("agent") and p.get("confidence") == "high"}
    mde_repos = set()
    ap = os.path.join(sample_dir, "agent_prs.csv")
    if os.path.exists(ap):
        arows = read_csv(ap)
        col = mde_column(arows)
        if col:
            for r in arows:
                if r.get(col) in MDE_TOUCH and r.get("confidence", "high") == "high":
                    mde_repos.add(r["repo_id"])
        else:
            log(f"  {ap}: no MDE category column found; all agent repos get the same priority")
    else:
        log(f"  {ap} not found; all agent repos get the same priority")
    todo = []
    for p in prs:
        if p["category"] == "human_no_evidence" and p["repo_id"] in agent_repos:
            pr = 0 if p["repo_id"] in mde_repos else 1
            todo.append(dict(repo=p["repo"], repo_id=p["repo_id"], number=int(p["number"]), priority=pr))
    todo.sort(key=lambda t: (t["priority"], t["repo_id"], t["number"]))
    return todo, agent_repos, mde_repos


# ---------------------------------------------------------------- GitHub
class Transient(Exception):
    pass


def gql(query, tok, fail_fast=False):
    body = json.dumps({"query": query}).encode()
    wait, timeouts = 30, 0
    while True:
        req = urllib.request.Request(API, data=body, headers={
            "Authorization": f"bearer {tok}", "Content-Type": "application/json",
            "User-Agent": "mde-agents-human-files"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                res = json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 401:
                log("HTTP 401: GitHub rejected the token (expired or incomplete). Set GITHUB_TOKEN and run again.")
                sys.exit(1)
            if e.code in (502, 503, 504):
                timeouts += 1
                if fail_fast and timeouts >= 2:
                    raise Transient()
                time.sleep(10 * timeouts)
                continue
            if e.code in (403, 429):
                ra = e.headers.get("Retry-After")
                reset = e.headers.get("X-RateLimit-Reset")
                if ra:
                    pause = int(ra) + 5
                elif reset:
                    pause = max(int(reset) - int(time.time()), 0) + 10
                else:
                    pause = 120
                log(f"rate limited (HTTP {e.code}); waiting {pause // 60} min {pause % 60} s")
                time.sleep(pause)
                continue
            log(f"HTTP {e.code}; retry in {wait} s")
            time.sleep(wait)
            wait = min(wait * 2, 900)
            continue
        except Exception as e:  # network down, DNS, timeout ...
            log(f"network error ({type(e).__name__}: {e}); retry in {wait} s")
            time.sleep(wait)
            wait = min(wait * 2, 900)
            continue
        errs = res.get("errors") or []
        if any(x.get("type") == "RATE_LIMITED" for x in errs):
            log("GraphQL rate limit; waiting 10 min")
            time.sleep(600)
            continue
        rl = (res.get("data") or {}).get("rateLimit") or {}
        if rl and rl.get("remaining", 1000) < 50:
            reset = datetime.strptime(rl["resetAt"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
            pause = max((reset - datetime.now(timezone.utc)).total_seconds(), 0) + 10
            log(f"quota almost used ({rl['remaining']} left); waiting {int(pause // 60)} min until reset")
            time.sleep(pause)
        return res


FILES = "files(first: 100{after}) {{ totalCount pageInfo {{ hasNextPage endCursor }} " \
        "nodes {{ path additions deletions changeType }} }}"


def cache_path(cdir, t):
    return os.path.join(cdir, f"{t['repo_id']}_{t['number']}.json")


def save(cdir, t, status, files, total):
    rec = dict(repo=t["repo"], repo_id=t["repo_id"], number=t["number"], priority=t["priority"],
               status=status, total_count=total, files=files,
               fetched_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    tmp = cache_path(cdir, t) + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(rec, f)
    os.replace(tmp, cache_path(cdir, t))


def more_pages(t, cursor, tok):
    owner, name = t["repo"].split("/", 1)
    files = []
    while cursor:
        q = (f"query {{ rateLimit {{ remaining resetAt }} repository(owner: {s(owner)}, name: {s(name)}) {{ "
             f"pullRequest(number: {t['number']}) {{ " + FILES.format(after=f", after: {s(cursor)}") + " } } }")
        conn = ((((gql(q, tok).get("data") or {}).get("repository") or {}).get("pullRequest") or {})
                .get("files")) or {}
        files += conn.get("nodes") or []
        pi = conn.get("pageInfo") or {}
        cursor = pi.get("endCursor") if pi.get("hasNextPage") else None
    return files


def fetch(batch, tok, cdir):
    """batch: PRs of ONE repository."""
    owner, name = batch[0]["repo"].split("/", 1)
    parts = [f"p{t['number']}: pullRequest(number: {t['number']}) {{ " + FILES.format(after="") + " }"
             for t in batch]
    q = (f"query {{ rateLimit {{ remaining resetAt }} repository(owner: {s(owner)}, name: {s(name)}) {{ "
         + " ".join(parts) + " } }")
    try:
        res = gql(q, tok, fail_fast=True)
    except Transient:
        if len(batch) == 1:
            log(f"  {batch[0]['repo']}#{batch[0]['number']}: server keeps timing out, skipped (rerun later)")
            return
        h = len(batch) // 2
        fetch(batch[:h], tok, cdir)
        fetch(batch[h:], tok, cdir)
        return
    repo = (res.get("data") or {}).get("repository")
    if repo is None:
        for t in batch:
            save(cdir, t, "repo_unavailable", [], 0)
        return
    for t in batch:
        pr = repo.get(f"p{t['number']}")
        if not pr:
            save(cdir, t, "pr_unavailable", [], 0)
            continue
        conn = pr.get("files") or {}
        files = list(conn.get("nodes") or [])
        pi = conn.get("pageInfo") or {}
        if pi.get("hasNextPage"):
            files += more_pages(t, pi.get("endCursor"), tok)
        save(cdir, t, "ok", files, conn.get("totalCount", len(files)))


# ---------------------------------------------------------------- output
def write_outputs(sample_dir, cdir):
    files_rows, status_rows = [], []
    for fn in sorted(os.listdir(cdir)):
        if not fn.endswith(".json"):
            continue
        with open(os.path.join(cdir, fn), encoding="utf-8") as f:
            rec = json.load(f)
        status_rows.append(dict(rec, n_files=len(rec["files"])))
        for x in rec["files"]:
            files_rows.append(dict(repo=rec["repo"], repo_id=rec["repo_id"], number=rec["number"],
                                   path=x["path"], additions=x["additions"], deletions=x["deletions"],
                                   change_type=x["changeType"]))
    key = lambda r: (str(r["repo_id"]), int(r["number"]))
    status_rows.sort(key=key)
    files_rows.sort(key=lambda r: key(r) + (r["path"],))
    write_csv(os.path.join(sample_dir, "human_pr_files_status.csv"), status_rows,
              ["repo", "repo_id", "number", "priority", "status", "n_files", "total_count", "fetched_at"])
    write_csv(os.path.join(sample_dir, "human_pr_files.csv"), files_rows,
              ["repo", "repo_id", "number", "path", "additions", "deletions", "change_type"])
    return len(status_rows), len(files_rows)


# ---------------------------------------------------------------- main
def main():
    global LOG
    dry = "--dry-run" in sys.argv
    os.makedirs(os.path.join(ROOT, "logs"), exist_ok=True)
    LOG = os.path.join(ROOT, "logs", "human_pr_files.log")
    tok = os.environ.get("GITHUB_TOKEN", "").strip()
    if not dry and not tok:
        log("GITHUB_TOKEN is not set")
        sys.exit(1)
    log(f"=== start ({'dry run' if dry else 'fetch'}), root {ROOT}")
    plans = []
    for name in SAMPLES:
        sd = os.path.join(ROOT, "data", name)
        if not os.path.exists(os.path.join(sd, "prs_window.csv")):
            log(f"{sd}: prs_window.csv not found, skipped")
            continue
        todo, agent_repos, mde_repos = scope(sd)
        cdir = os.path.join(sd, "human_files_cache")
        os.makedirs(cdir, exist_ok=True)
        left = [t for t in todo if not os.path.exists(cache_path(cdir, t))]
        p0 = sum(1 for t in todo if t["priority"] == 0)
        log(f"{name}: {len(agent_repos)} repos with high-conf agent PRs ({len(mde_repos)} with MDE-touching "
            f"agent PRs); human PRs in scope {len(todo)} (MDE repos first: {p0}); still to fetch {len(left)}")
        plans.append((name, sd, cdir, left))
    if dry:
        return
    keep_awake(True)
    try:
        for name, sd, cdir, left in plans:
            by_repo = defaultdict(list)
            for t in left:
                by_repo[(t["priority"], t["repo_id"])].append(t)
            done, since_write, t0 = 0, 0, time.time()
            for key in sorted(by_repo):
                items = by_repo[key]
                for i in range(0, len(items), BATCH):
                    b = items[i:i + BATCH]
                    fetch(b, tok, cdir)
                    done += len(b)
                    since_write += len(b)
                    if since_write >= WRITE_EVERY:
                        since_write = 0
                        rate = done / max(time.time() - t0, 1)
                        eta = (len(left) - done) / rate / 60 if rate else 0
                        n, nf = write_outputs(sd, cdir)
                        log(f"{name}: {done}/{len(left)} fetched this run, ~{eta:.0f} min left; "
                            f"csv has {n} PRs / {nf} files")
            n, nf = write_outputs(sd, cdir)
            log(f"{name}: finished; {n} PRs, {nf} file rows in human_pr_files.csv")
        log("=== all done")
    finally:
        keep_awake(False)


if __name__ == "__main__":
    main()
