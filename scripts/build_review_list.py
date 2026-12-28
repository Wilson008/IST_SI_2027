#!/usr/bin/env python3
"""
Build the list of repositories for the repo-level manual review (RQ1 numerator and denominator).
Offline: reads only the frozen CSV files, no API call.

    py scripts\\build_review_list.py

Scope: corpus repositories with >= 1 PR created in the observation window, from
  data/baseline   (all accessible, distinct repositories),
  data/supplement (strong-evidence repositories only; ambiguous-only ones are outside the corpus),
  data/large, data/large2 (large repositories skipped in the PR step, batches 1 and 2; counted under their
                  original source).
Group:
  agent     = >= 1 high-confidence agent PR (RQ1 numerator; detailed review)
  no_agent  = no high-confidence agent PR (rest of the denominator; light review)

Output: data/review/repo_review_list.csv, one row per repository, with empty columns for the LLM
pre-screening and the final manual decision. Prints the counts per source and group.
"""
import csv, os
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
STRONG_EXT = {".ecore", ".genmodel", ".xcore", ".odesign", ".aird", ".henshin", ".qvto", ".sysml"}
MDE_TOUCH = {"mde_only", "mixed"}

FIELDS = [
    # identification
    "repo", "repo_id", "source_sample", "source", "folder", "group",
    # metadata (from repo_status.csv)
    "url", "created_at", "pushed_at", "stars", "total_prs", "is_fork", "is_archived",
    "tech_tags", "matched_ext", "xtext_emse_type",
    # activity in the window (from prs_window.csv / agent_prs.csv)
    "prs_window", "prs_human", "prs_bot", "prs_agent_high", "prs_agent_low", "agents_high",
    "agent_prs_mde_touching", "in_rq2_rq3_set",
    # LLM pre-screening (filled by the screening script)
    "llm_is_mde", "llm_mde_kind", "llm_mde_role", "llm_project_context", "llm_confidence",
    # manual decision (filled by the reviewer)
    "final_is_mde", "final_mde_kind", "final_mde_role", "final_project_context", "final_flags", "reviewer",
    "review_note",
]


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load(folder, sample):
    d = os.path.join(DATA, folder)
    status = {}
    for r in read_csv(os.path.join(d, "repo_status.csv")):
        if r.get("status") == "ok" and not r.get("duplicate_of") and r.get("repo_id"):
            status.setdefault(r["repo_id"], r)
    strong = None
    if folder == "supplement":
        rp = read_csv(os.path.join(d, "repositories.csv"))
        ext = {r["full_name"].lower(): r.get("matched_ext", "") for r in rp}
        strong = {k for k, v in ext.items() if set(v.split(";")) & STRONG_EXT}
    else:
        ext = {}
    prs = read_csv(os.path.join(d, "prs_window.csv"))
    agent = read_csv(os.path.join(d, "agent_prs.csv")) if os.path.exists(os.path.join(d, "agent_prs.csv")) else []
    cnt = defaultdict(Counter)
    agents = defaultdict(Counter)
    for p in prs:
        c = cnt[p["repo_id"]]
        c["prs_window"] += 1
        cat = p["category"]
        if cat == "human_no_evidence":
            c["prs_human"] += 1
        elif cat == "bot_other":
            c["prs_bot"] += 1
        elif cat.startswith("agent"):
            if p.get("confidence") == "high":
                c["prs_agent_high"] += 1
                agents[p["repo_id"]][p["agent"]] += 1
            else:
                c["prs_agent_low"] += 1
    for a in agent:
        if a.get("confidence") == "high" and a.get("mde_category") in MDE_TOUCH:
            cnt[a["repo_id"]]["agent_prs_mde_touching"] += 1
    rows = []
    for rid, c in cnt.items():
        st = status.get(rid)
        if st is None:
            print(f"  {folder}: repo_id {rid} not in repo_status.csv, skipped")
            continue
        names = {st["full_name"].lower(), (st.get("current_name") or "").lower()}
        src_sample = sample or ("supplement" if st["source"].startswith("supp") else "baseline")
        if folder == "supplement" and not (names & strong):
            continue  # ambiguous-only: outside the corpus
        mext = ext.get(st["full_name"].lower(), "")
        rows.append(dict(
            repo=st.get("current_name") or st["full_name"], repo_id=rid, source_sample=src_sample,
            source=st["source"], folder=folder,
            group="agent" if c["prs_agent_high"] else "no_agent",
            url="https://github.com/" + (st.get("current_name") or st["full_name"]),
            created_at=st.get("created_at", ""), pushed_at=st.get("pushed_at", ""), stars=st.get("stars", ""),
            total_prs=st.get("total_prs", ""), is_fork=st.get("is_fork", ""), is_archived=st.get("is_archived", ""),
            tech_tags=st.get("tech_tags", ""), matched_ext=mext, xtext_emse_type=st.get("xtext_emse_type", ""),
            prs_window=c["prs_window"], prs_human=c["prs_human"], prs_bot=c["prs_bot"],
            prs_agent_high=c["prs_agent_high"], prs_agent_low=c["prs_agent_low"],
            agents_high=";".join(f"{k}:{v}" for k, v in agents[rid].most_common()),
            agent_prs_mde_touching=c["agent_prs_mde_touching"],
            in_rq2_rq3_set="yes" if c["agent_prs_mde_touching"] else "no"))
    return rows


def main():
    rows = load("baseline", "baseline") + load("supplement", "supplement")
    for extra in ("large", "large2"):  # large repositories skipped in the PR step, by batch
        if os.path.exists(os.path.join(DATA, extra, "prs_window.csv")):
            rows += load(extra, None)
    seen = set()
    out = []
    for r in rows:
        if r["repo_id"] in seen:
            print(f"  duplicate repo_id {r['repo_id']} ({r['repo']}), kept first")
            continue
        seen.add(r["repo_id"])
        out.append(r)
    out.sort(key=lambda r: (r["source_sample"], r["group"], r["repo"].lower()))
    os.makedirs(os.path.join(DATA, "review"), exist_ok=True)
    path = os.path.join(DATA, "review", "repo_review_list.csv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(out)
    print(f"wrote {path} ({len(out)} repositories)")
    c = Counter((r["source_sample"], r["group"]) for r in out)
    print("\n| Source | with PRs in window | agent (numerator) | no_agent | in RQ2/RQ3 set |")
    print("|---|---:|---:|---:|---:|")
    for s in ("baseline", "supplement"):
        n_rq = sum(1 for r in out if r["source_sample"] == s and r["in_rq2_rq3_set"] == "yes")
        print(f"| {s} | {c[(s, 'agent')] + c[(s, 'no_agent')]} | {c[(s, 'agent')]} | {c[(s, 'no_agent')]} | {n_rq} |")
    tot_a = sum(v for (s, g), v in c.items() if g == "agent")
    tot_n = sum(v for (s, g), v in c.items() if g == "no_agent")
    n_rq = sum(1 for r in out if r["in_rq2_rq3_set"] == "yes")
    print(f"| total | {tot_a + tot_n} | {tot_a} | {tot_n} | {n_rq} |")


if __name__ == "__main__":
    main()
