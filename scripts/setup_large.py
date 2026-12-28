#!/usr/bin/env python3
"""
Sample folders for the large repositories (> 2,000 PRs all-time) that the PR step skipped.

    py scripts\\setup_large.py --batch 2     # create data/large2 (default)
    py scripts\\setup_large.py --batch 1     # recreate data/large (batch 1, collected 2026-12-09)

Batch 1 (data/large, collected 2026-12-09): the 7 repositories judged to be MDE projects under codebook v0.1.
Batch 2 (data/large2): 7 further repositories that were excluded under v0.1 as "marginal component" or similar;
codebook v0.3 no longer excludes such cases, so they are collected and decided in the regular repository-level
review together with all other repositories. Batch 2 uses its own folder (and cache) so that the frozen data of
batch 1 is not touched.

No API calls: rows come from data/baseline|supplement/repo_status.csv and prs_skipped_large.csv. The script also
writes data/large/large_repo_decisions.csv with the pre-collection decision for all 25 skipped repositories.
"""
import csv, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")

BATCHES = {
    "1": ("large", {
        "1553758": "eclipse-xtext/xtext", "117671057": "eclipse-sirius/sirius-web",
        "781972550": "eclipse-4diac/4diac-ide", "664594959": "eclipse-set/set",
        "48337670": "openhab/openhab-core", "32648170": "jplag/JPlag", "1318945311": "Open-MBEE/OpenSysML"}),
    "2": ("large2", {
        "480702235": "eclipse-platform/eclipse.platform.ui", "2752522": "geotools/geotools",
        "30720952": "OpenDDS/OpenDDS", "33078138": "embox/embox", "930571": "kiegroup/jbpm",
        "173228436": "NationalSecurityAgency/ghidra", "827956328": "riscv/riscv-unified-db"}),
}
COLLECT_NOTE = {"1": "collected 2026-12-09 (batch 1); MDE decision in the repository-level review",
                "2": "collected under codebook v0.3 (batch 2); MDE decision in the repository-level review"}
# skipped repositories that are not collected, with the reason (none of them can be an MDE project)
NOT_COLLECTED = {
    "dotnet/roslyn": ".cs extension collision (EMFText vs. C#); .cs is not in the MDE extension table",
    "dotnet/dotnet": ".cs extension collision (EMFText vs. C#); .cs is not in the MDE extension table",
    "eclipse-archived/smarthome": "no push and no pull request in the observation window (last push 2020)",
    "bndtools/bnd": "Ecore files only as test resources",
    "hpcc-systems/HPCC-Platform": "ambiguous-only supplementary repository (outside the corpus); .ecl is HPCC's ECL language",
    "github-linguist/linguist": ".sysml files only as syntax-highlighting samples",
    "antlr/grammars-v4": "grammar collection; SysML is one grammar among many",
    "Aisyah629/machine": "ambiguous-only supplementary repository (outside the corpus); machine-generated",
    "rachelsaputri/machine": "ambiguous-only supplementary repository (outside the corpus); machine-generated",
    "taucad/tau": "not an MDE project (checked manually by the first author)",
    "arkhe-genesis/Arkhe-OS": "machine-generated repository, unrelated to MDE",
}
ASSESSMENT = "LLM-assisted initial assessment, confirmed by the first author"


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, fields):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {path} ({len(rows)} rows)")


def build_batch(batch):
    folder, ids = BATCHES[batch]
    out = os.path.join(DATA, folder)
    os.makedirs(out, exist_ok=True)
    rows, fields = {}, None
    for sample in ("baseline", "supplement"):
        st = read_csv(os.path.join(DATA, sample, "repo_status.csv"))
        fields = fields or list(st[0].keys())
        for r in st:
            if r["repo_id"] in ids and r["status"] == "ok" and not r.get("duplicate_of"):
                rows.setdefault(r["repo_id"], r)
    missing = set(ids) - set(rows)
    if missing:
        sys.exit(f"repo_id not found in repo_status.csv: {sorted(missing)}")
    status = sorted(rows.values(), key=lambda r: r["current_name"].lower())
    write_csv(os.path.join(out, "repo_status.csv"), status, fields)
    repos = [dict(full_name=r["full_name"], owner=r["full_name"].split("/")[0], name=r["full_name"].split("/", 1)[1],
                  source=r["source"], stage=r["stage"], tech_tags=r["tech_tags"],
                  xtext_emse_type=r.get("xtext_emse_type", "")) for r in status]
    write_csv(os.path.join(out, "repositories.csv"), repos,
              ["full_name", "owner", "name", "source", "stage", "tech_tags", "xtext_emse_type"])
    names = {r["current_name"].lower() for r in status} | {r["full_name"].lower() for r in status}
    manual, mfields = [], None
    for sample in ("baseline", "supplement"):
        p = os.path.join(DATA, sample, "dsl_extensions_manual.csv")
        if os.path.exists(p):
            m = read_csv(p)
            if m:
                mfields = list(m[0].keys())
                manual += [x for x in m if x.get("repo", "").strip().lower() in names]
    if manual:
        write_csv(os.path.join(out, "dsl_extensions_manual.csv"), manual, mfields)
    print(f"ready: data/{folder} contains " + ", ".join(f"{r['current_name']} ({r['total_prs']} PRs)" for r in status))


def write_decisions():
    skipped = []
    for sample in ("baseline", "supplement"):
        for r in read_csv(os.path.join(DATA, sample, "prs_skipped_large.csv")):
            skipped.append(dict(r, sample=sample))
    where = {rid: (b, folder) for b, (folder, ids) in BATCHES.items() for rid in ids}
    rows = []
    for r in sorted(skipped, key=lambda r: (r["sample"], -int(r["total_prs"] or 0))):
        b, folder = where.get(r["repo_id"], ("", ""))
        if b:
            decision, reason = "collected", COLLECT_NOTE[b]
        else:
            decision = "not_collected"
            reason = NOT_COLLECTED.get(r["current_name"], "NO REASON RECORDED - check")
        rows.append(dict(repo=r["current_name"], repo_id=r["repo_id"], sample=r["sample"], source=r["source"],
                         tech_tags=r["tech_tags"], total_prs=r["total_prs"], stars=r["stars"],
                         pushed_at=r["pushed_at"], decision=decision, batch=b, folder=folder and f"data/{folder}",
                         reason=reason, assessment=ASSESSMENT))
    os.makedirs(os.path.join(DATA, "large"), exist_ok=True)
    write_csv(os.path.join(DATA, "large", "large_repo_decisions.csv"), rows,
              ["repo", "repo_id", "sample", "source", "tech_tags", "total_prs", "stars", "pushed_at", "decision",
               "batch", "folder", "reason", "assessment"])
    unknown = [r["repo"] for r in rows if r["reason"].startswith("NO REASON")]
    if unknown:
        print("WARNING: skipped repositories without a decision:", unknown)


def main():
    batch = sys.argv[sys.argv.index("--batch") + 1] if "--batch" in sys.argv else "2"
    if batch not in BATCHES:
        sys.exit("--batch must be 1 or 2")
    build_batch(batch)
    write_decisions()


if __name__ == "__main__":
    main()
