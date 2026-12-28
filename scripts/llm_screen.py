#!/usr/bin/env python3
"""
LLM pre-screening for the repository-level review. Input: data/review/repo_info.jsonl (repo_info.py) and the
codebook docs/review_codebook.md, which is sent unchanged as the system prompt.

    $env:ANTHROPIC_API_KEY = "sk-ant-..."
    py scripts\\llm_screen.py --sample 30      # calibration run: 30 repositories, stratified by group and source
    py scripts\\llm_screen.py                  # all repositories (resumable)
    py scripts\\llm_screen.py --only 1553758,48337670   # selected repo_ids
    py scripts\\llm_screen.py --dry-run        # show what would be sent for one repository, no API call

Model: claude-sonnet-5-5, temperature 0. Responses are cached per (codebook version, repo_id), so a changed
codebook leads to new calls while unchanged results are reused.

Code-side rule: if the input meets a condition for which the codebook requires `uncertain` (truncated or missing
tree, unavailable repository, no MDE files in the current tree, no README and no description), confidence is
set to `uncertain` even if the model answered `certain`; the reason is recorded in `forced_uncertain`.

Outputs (data/review/):
  llm_screening.csv      one row per screened repository: model answer, model id, codebook version and hash
  repo_review_sheet.csv  the review sheet: review list + key repository information + LLM answer + empty
                         final_* columns. Existing final_* entries are kept when the sheet is rebuilt.
  llm_cache/             raw API responses (not committed)
"""
import csv, hashlib, json, os, random, re, sys, time, urllib.error, urllib.request
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REV = os.path.join(ROOT, "data", "review")
CODEBOOK = os.path.join(ROOT, "docs", "review_codebook.md")
CACHE = os.path.join(REV, "llm_cache")
MODEL = os.environ.get("SCREEN_MODEL", "claude-sonnet-5-5")
API = "https://api.anthropic.com/v1/messages"
INPUT_FIELDS = ["repo", "url", "source", "tech_tags", "matched_ext", "xtext_emse_type", "stars", "created_at",
                "pushed_at", "repo_available", "description", "homepage", "topics", "primary_language",
                "languages", "license", "is_template", "readme_file", "readme_excerpt", "n_files",
                "tree_available", "tree_truncated", "mde_files", "mde_by_type", "mde_main",
                "mde_in_test_example_doc", "mde_in_generated", "mde_top_dirs", "mde_example_paths"]
ALLOWED = {"is_mde": {"yes", "no", "unclear"}, "mde_kind": {"builds", "uses", ""},
           "mde_role": {"core", "component", ""},
           "project_context": {"research", "thesis", "teaching", "student_work", "development", "unclear", ""},
           "confidence": {"certain", "uncertain"}}


def log(msg):
    line = time.strftime("%Y-%m-%d %H:%M:%S") + "  " + msg
    print(line, flush=True)
    os.makedirs(os.path.join(ROOT, "logs"), exist_ok=True)
    with open(os.path.join(ROOT, "logs", "llm_screen.log"), "a", encoding="utf-8") as f:
        f.write(line + "\n")


def codebook():
    text = open(CODEBOOK, encoding="utf-8").read()
    m = re.search(r"draft v([\d.]+)|version v?([\d.]+)", text)
    version = (m.group(1) or m.group(2)) if m else "unknown"
    return text, version, hashlib.sha256(text.encode()).hexdigest()[:12]


def forced_reasons(x):
    r = []
    if not x.get("repo_available"):
        r.append("repo unavailable")
    if not x.get("tree_available"):
        r.append("no tree")
    elif x.get("tree_truncated"):
        r.append("tree truncated")
    elif not x.get("mde_files"):
        r.append("no MDE files in current tree")
    if not x.get("readme_file") and not x.get("description"):
        r.append("no README and no description")
    return r


def user_message(x):
    info = {k: x.get(k) for k in INPUT_FIELDS}
    return ("Classify this repository according to the codebook. Repository information collected from GitHub "
            "(README cut to the first characters; MDE file statistics from the current default-branch tree):\n\n"
            + json.dumps(info, ensure_ascii=False, indent=1))


def call(system, msg, key):
    body = json.dumps({"model": MODEL, "max_tokens": 600, "temperature": 0, "system": system,
                       "messages": [{"role": "user", "content": msg}]}).encode()
    wait = 20
    while True:
        req = urllib.request.Request(API, data=body, headers={
            "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            detail = e.read().decode(errors="replace")[:300]
            if e.code in (401, 403):
                log(f"HTTP {e.code}: API key rejected ({detail}). Set ANTHROPIC_API_KEY and run again.")
                sys.exit(1)
            if e.code in (400, 404):
                log(f"HTTP {e.code}: {detail}")
                sys.exit(1)
            ra = e.headers.get("retry-after")
            pause = int(float(ra)) + 1 if ra else wait
            log(f"HTTP {e.code} (rate limit or overload); waiting {pause} s")
            time.sleep(pause)
            wait = min(wait * 2, 600)
        except Exception as e:
            log(f"network error ({type(e).__name__}); retry in {wait} s")
            time.sleep(wait)
            wait = min(wait * 2, 600)


# fields of the codebook's output format (v0.3)
CODED_FIELDS = ("is_mde", "is_mde_rationale", "mde_kind", "mde_kind_rationale", "mde_role", "mde_role_rationale",
                "project_context", "project_context_rationale", "flags", "confidence")


def parse(resp):
    text = "".join(b.get("text", "") for b in resp.get("content", []) if b.get("type") == "text")
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return None, text
    try:
        d = json.loads(m.group(0))
    except json.JSONDecodeError:
        return None, text
    d = {k: (str(d.get(k, "") or "").strip() if k.endswith("rationale") else str(d.get(k, "") or "").strip().lower())
         for k in CODED_FIELDS}
    if d["is_mde"] != "yes":
        for k in ("mde_kind", "mde_role", "project_context"):
            d[k] = d[k + "_rationale"] = ""
    if any(d[k] not in v for k, v in ALLOWED.items()):
        return None, text
    if d["is_mde"] == "unclear":
        d["confidence"] = "uncertain"
    return d, text


def select(items, args):
    if "--only" in args:
        ids = set(args[args.index("--only") + 1].split(","))
        return [x for x in items if x["repo_id"] in ids]
    if "--sample" in args:
        n = int(args[args.index("--sample") + 1])
        strata = defaultdict(list)
        for x in items:
            strata[(x["group"], x["source_sample"])].append(x)
        rnd = random.Random(42)
        out = []
        for k in sorted(strata):
            share = max(1, round(n * len(strata[k]) / len(items)))
            out += rnd.sample(strata[k], min(share, len(strata[k])))
        return out
    return items


def build_sheet(results):
    lst = list(csv.DictReader(open(os.path.join(REV, "repo_review_list.csv"), encoding="utf-8")))
    info = {}
    for line in open(os.path.join(REV, "repo_info.jsonl"), encoding="utf-8"):
        x = json.loads(line)
        info[x["repo_id"]] = x
    path = os.path.join(REV, "repo_review_sheet.csv")
    old = {}
    if os.path.exists(path):
        for r in csv.DictReader(open(path, encoding="utf-8-sig")):
            old[r["repo_id"]] = r
    final_cols = ["final_is_mde", "final_mde_kind", "final_mde_role", "final_project_context", "final_flags",
                  "reviewer", "review_note"]
    fields = (["repo", "url", "repo_id", "source_sample", "group", "in_rq2_rq3_set", "prs_window",
               "prs_agent_high", "agents_high", "agent_prs_mde_touching", "tech_tags", "matched_ext",
               "xtext_emse_type", "stars", "description", "primary_language", "topics", "mde_files", "mde_main",
               "mde_in_test_example_doc", "mde_in_generated", "mde_by_type", "mde_top_dirs", "tree_truncated",
               "repo_available"]
              + ["llm_" + k for k in CODED_FIELDS] + ["llm_forced_uncertain"] + final_cols)
    rows = []
    for r in lst:
        x = info.get(r["repo_id"], {})
        s = results.get(r["repo_id"], {})
        row = dict(r)
        for k in ("description", "primary_language", "mde_files", "mde_main", "mde_in_test_example_doc",
                  "mde_in_generated", "tree_truncated", "repo_available"):
            row[k] = x.get(k, "")
        for k in ("topics", "mde_by_type", "mde_top_dirs"):
            row[k] = json.dumps(x.get(k, ""), ensure_ascii=False) if x else ""
        for k in CODED_FIELDS + ("forced_uncertain",):
            row["llm_" + k] = s.get(k, "")
        for k in final_cols:
            row[k] = (old.get(r["repo_id"]) or {}).get(k, "")
        rows.append(row)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:   # BOM so that Excel opens UTF-8 correctly
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    log(f"wrote {path} ({len(rows)} rows; final_* entries kept for {sum(1 for r in rows if r['final_is_mde'])})")


def main():
    args = sys.argv[1:]
    system, version, chash = codebook()
    items = [json.loads(l) for l in open(os.path.join(REV, "repo_info.jsonl"), encoding="utf-8")]
    todo = select(items, args)
    if "--dry-run" in args:
        print("SYSTEM (codebook v%s, %s), %d characters\n" % (version, chash, len(system)))
        print(user_message(todo[0])[:3000])
        print(f"\n{len(todo)} repositories selected; forced-uncertain reasons for this one: {forced_reasons(todo[0])}")
        return
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not key:
        log("ANTHROPIC_API_KEY is not set")
        sys.exit(1)
    os.makedirs(CACHE, exist_ok=True)
    log(f"=== llm_screen: model {MODEL}, codebook v{version} ({chash}), {len(todo)} repositories")
    tokens = Counter()
    for k, x in enumerate(todo, 1):
        cp = os.path.join(CACHE, f"{chash}_{x['repo_id']}.json")
        if not os.path.exists(cp):
            msg = user_message(x)
            for attempt in range(3):
                resp = call(system, msg, key)
                d, raw = parse(resp)
                if d:
                    break
                msg = user_message(x) + "\n\nYour previous answer was not valid. Answer with the JSON object only."
            u = resp.get("usage", {})
            tokens["in"] += u.get("input_tokens", 0)
            tokens["out"] += u.get("output_tokens", 0)
            with open(cp + ".tmp", "w", encoding="utf-8") as f:
                json.dump({"response": resp, "parsed": d}, f)
            os.replace(cp + ".tmp", cp)
        if k % 25 == 0 or k == len(todo):
            log(f"screened {k}/{len(todo)} (tokens this run: in {tokens['in']}, out {tokens['out']})")

    # collect all cached results of this codebook version (also from earlier runs)
    results, out = {}, []
    for x in items:
        cp = os.path.join(CACHE, f"{chash}_{x['repo_id']}.json")
        if not os.path.exists(cp):
            continue
        c = json.load(open(cp, encoding="utf-8"))
        d = c.get("parsed")
        if not d:
            d = {k: "" for k in CODED_FIELDS}
            d.update(is_mde="unclear", confidence="uncertain", is_mde_rationale="no valid model answer")
        forced = forced_reasons(x)
        if forced and d["confidence"] == "certain":
            d["confidence"] = "uncertain"
        d["forced_uncertain"] = "; ".join(forced)
        results[x["repo_id"]] = d
        out.append(dict(repo=x["repo"], repo_id=x["repo_id"], group=x["group"], source_sample=x["source_sample"],
                        **d, model=c["response"].get("model", MODEL), codebook_version=version,
                        codebook_hash=chash))
    with open(os.path.join(REV, "llm_screening.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    c = Counter((r["is_mde"], r["confidence"]) for r in out)
    log(f"wrote llm_screening.csv ({len(out)} repositories): "
        + ", ".join(f"{a}/{b} {n}" for (a, b), n in sorted(c.items())))
    build_sheet(results)


if __name__ == "__main__":
    main()
