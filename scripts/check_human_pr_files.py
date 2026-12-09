#!/usr/bin/env python3
"""
Check the output of human_pr_files.py. Offline: reads only local files, no token needed.
    py scripts\\check_human_pr_files.py
    py scripts\\check_human_pr_files.py --samples large
Writes data/<sample>/human_pr_files_check.csv (one row per PR that needs a look) and prints a summary.
"""
import csv, os, random, sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human_pr_files as h  # same scope definition as the fetch script

csv.field_size_limit(10**8)
ROOT = h.ROOT


def main():
    random.seed(42)
    for name in h.SAMPLES:
        sd = os.path.join(ROOT, "data", name)
        if not os.path.exists(os.path.join(sd, "human_pr_files_status.csv")):
            print(f"\n## {name}: human_pr_files_status.csv not found")
            continue
        todo, _, _ = h.scope(sd)
        frozen = {(p["repo_id"], p["number"]): p for p in h.read_csv(os.path.join(sd, "prs_window.csv"))}
        status = h.read_csv(os.path.join(sd, "human_pr_files_status.csv"))
        st = {(r["repo_id"], r["number"]): r for r in status}

        # file rows: count per PR and duplicates, streamed (the file is large)
        per_pr, dup, n_rows = Counter(), 0, 0
        seen = set()
        with open(os.path.join(sd, "human_pr_files.csv"), encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                n_rows += 1
                k = (r["repo_id"], r["number"])
                per_pr[k] += 1
                kk = k + (r["path"],)
                if kk in seen:
                    dup += 1
                seen.add(kk)

        print(f"\n## {name}")
        # 1. coverage
        scope_keys = {(t["repo_id"], str(t["number"])) for t in todo}
        missing = scope_keys - set(st)
        extra = set(st) - scope_keys
        print(f"1. Coverage: in scope {len(scope_keys)}, in status file {len(st)}, "
              f"missing {len(missing)}, outside scope {len(extra)}")
        # 2. status
        sc = Counter(r["status"] for r in status)
        print(f"2. Status: {dict(sc)}")
        unavailable_repos = Counter(r["repo"] for r in status if r["status"] == "repo_unavailable")
        if unavailable_repos:
            print(f"   unavailable repos: {dict(unavailable_repos)}")

        issues = []
        # 3. completeness against GitHub's totalCount, and CSV rows against status
        incomplete = rows_mismatch = zero = 0
        for k, r in st.items():
            if r["status"] != "ok":
                continue
            n, tot = int(r["n_files"]), int(r["total_count"] or 0)
            if n != tot:
                incomplete += 1
                issues.append(dict(r, issue="n_files != total_count", frozen_changed_files=""))
            if per_pr.get(k, 0) != n:
                rows_mismatch += 1
                issues.append(dict(r, issue="csv rows != n_files", frozen_changed_files=""))
            if n == 0:
                zero += 1
                issues.append(dict(r, issue="ok but 0 files", frozen_changed_files=""))
        print(f"3. Completeness: fetched != GitHub total: {incomplete}; csv rows != status: {rows_mismatch}; "
              f"ok with 0 files: {zero}; duplicate (PR, path) rows: {dup}; file rows: {n_rows}")

        # 4. cross-check with changed_files recorded at freeze
        if any("changed_files" in p for p in list(frozen.values())[:1]):
            diff = Counter()
            for k, r in st.items():
                if r["status"] != "ok" or k not in frozen:
                    continue
                cf = frozen[k].get("changed_files")
                if cf in (None, ""):
                    continue
                d = int(r["total_count"] or 0) - int(cf)
                state = frozen[k].get("state", "?")
                diff[("same" if d == 0 else "differs", state)] += 1
                if d != 0:
                    issues.append(dict(r, issue=f"total_count {r['total_count']} vs frozen {cf} ({state})",
                                       frozen_changed_files=cf))
            print("4. Against frozen changed_files (by PR state): "
                  + ", ".join(f"{a}/{b}: {c}" for (a, b), c in sorted(diff.items())))
        else:
            print("4. prs_window.csv has no changed_files column; cross-check skipped")

        # 5. size distribution
        sizes = sorted((int(r["n_files"]), r["repo"], r["number"]) for r in status if r["status"] == "ok")
        if sizes:
            vals = [x[0] for x in sizes]
            q = lambda p: vals[min(int(p * len(vals)), len(vals) - 1)]
            share_top = sum(v for v, *_ in sizes[-20:]) / max(sum(vals), 1)
            print(f"5. Files per PR: median {q(.5)}, p90 {q(.9)}, p99 {q(.99)}, max {vals[-1]}; "
                  f"top 20 PRs hold {share_top:.0%} of all file rows")
            for v, repo, num in sizes[-5:][::-1]:
                print(f"   {v:>6}  https://github.com/{repo}/pull/{num}")
        fa = sorted(r["fetched_at"] for r in status)
        print(f"   fetched_at: {fa[0]} .. {fa[-1]}")

        # 6. random spot-check sample
        ok = [r for r in status if r["status"] == "ok" and int(r["n_files"]) <= 30]
        print("6. Spot check on GitHub (compare the 'Files changed' count):")
        for r in random.sample(ok, min(5, len(ok))):
            print(f"   {r['n_files']:>4} files  https://github.com/{r['repo']}/pull/{r['number']}/files")

        out = os.path.join(sd, "human_pr_files_check.csv")
        h.write_csv(out, issues, ["repo", "repo_id", "number", "status", "n_files", "total_count",
                                  "frozen_changed_files", "issue"])
        print(f"   {len(issues)} PRs listed in {out}")


if __name__ == "__main__":
    main()
