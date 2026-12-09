#!/usr/bin/env python3
"""
Create the sample folder data/large with the large repositories that were skipped in the PR step
(> 2,000 PRs all-time) and judged to be MDE projects in the manual check of 2026-12-09.

    py scripts\\setup_large.py

Takes the rows of these repositories from data/baseline/repo_status.csv and data/supplement/repo_status.csv
(no API call), keeps their original source labels, and writes data/large/repo_status.csv,
data/large/repositories.csv, data/large/large_repo_decisions.csv and, if present, the manual DSL extension
corrections of these repositories (dsl_extensions_manual.csv).
"""
import csv, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(DATA, "large")

# repo_id -> (decision note, MDE role)
INCLUDE = {
    "1553758": ("Xtext language workbench", "core"),
    "117671057": ("Sirius Web modelling tool", "core"),
    "781972550": ("4diac IDE, IEC 61499 modelling (Ecore, OCL, Sirius, Xtext)", "core"),
    "664594959": ("Eclipse SET, railway signalling toolbox on the PlanPro EMF model", "core"),
    "48337670": ("openHAB core, Xtext DSLs for rules/items/things", "component"),
    "32648170": ("JPlag, contains an Xtext-based subproject with .ecore/.genmodel", "component"),
    "1318945311": ("OpenSysML, SysML v2 / KerML implementation", "core"),
}
# skipped large repos judged NOT to be MDE projects (recorded for the paper)
EXCLUDE = {
    "dotnet/roslyn": ".cs extension collision (EMFText vs C#)",
    "dotnet/dotnet": ".cs extension collision (EMFText vs C#)",
    "NationalSecurityAgency/ghidra": "reverse-engineering tool; Xtext only in an auxiliary editor plugin",
    "eclipse-archived/smarthome": "no activity in the observation window (last push 2020)",
    "hpcc-systems/HPCC-Platform": ".ecl is HPCC's ECL language (extension collision)",
    "github-linguist/linguist": ".sysml only as syntax-highlighting samples",
    "antlr/grammars-v4": "grammar collection; SysML is one grammar among many",
    "Aisyah629/machine": "ambiguous extension; machine-generated repository",
    "rachelsaputri/machine": "ambiguous extension; machine-generated repository",
    "eclipse-platform/eclipse.platform.ui": "platform supporting MDE (E4 model), not an MDE project itself",
    "riscv/riscv-unified-db": "own IDL without MDE technology; not an MDE project",
    "geotools/geotools": "EMF only in GML/XSD bindings (marginal component)",
    "bndtools/bnd": "Ecore files only as test resources",
    "OpenDDS/OpenDDS": "modeling SDK is a marginal add-on",
    "embox/embox": "embedded OS; MDE files marginal",
    "kiegroup/jbpm": "EMF only for BPMN2 serialisation (marginal component)",
    "taucad/tau": "not an MDE project (manual check)",
    "arkhe-genesis/Arkhe-OS": "machine-generated repository, unrelated to MDE",
}


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, fields):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {path} ({len(rows)} rows)")


def main():
    os.makedirs(OUT, exist_ok=True)
    rows, fields = {}, None
    for sample in ("baseline", "supplement"):
        st = read_csv(os.path.join(DATA, sample, "repo_status.csv"))
        fields = fields or list(st[0].keys())
        for r in st:
            if r["repo_id"] in INCLUDE and r["status"] == "ok" and not r.get("duplicate_of"):
                rows.setdefault(r["repo_id"], dict(r, sample=sample))
    missing = set(INCLUDE) - set(rows)
    if missing:
        raise SystemExit(f"repo_id not found in repo_status.csv: {sorted(missing)}")
    status = sorted(rows.values(), key=lambda r: r["current_name"].lower())
    write_csv(os.path.join(OUT, "repo_status.csv"), status, fields)
    repos = [dict(full_name=r["full_name"], owner=r["full_name"].split("/")[0], name=r["full_name"].split("/", 1)[1],
                  source=r["source"], stage=r["stage"], tech_tags=r["tech_tags"],
                  xtext_emse_type=r.get("xtext_emse_type", "")) for r in status]
    write_csv(os.path.join(OUT, "repositories.csv"), repos,
              ["full_name", "owner", "name", "source", "stage", "tech_tags", "xtext_emse_type"])
    dec = [dict(repo=r["current_name"], repo_id=r["repo_id"], sample=r["sample"], total_prs=r["total_prs"],
                decision="include", mde_role=INCLUDE[r["repo_id"]][1], reason=INCLUDE[r["repo_id"]][0])
           for r in status]
    dec += [dict(repo=k, repo_id="", sample="", total_prs="", decision="exclude", mde_role="", reason=v)
            for k, v in EXCLUDE.items()]
    write_csv(os.path.join(OUT, "large_repo_decisions.csv"), dec,
              ["repo", "repo_id", "sample", "total_prs", "decision", "mde_role", "reason"])
    names = {r["current_name"].lower() for r in status} | {r["full_name"].lower() for r in status}
    manual = []
    for sample in ("baseline", "supplement"):
        p = os.path.join(DATA, sample, "dsl_extensions_manual.csv")
        if os.path.exists(p):
            mrows = read_csv(p)
            manual += [m for m in mrows if m.get("repo", "").strip().lower() in names]
            mfields = list(mrows[0].keys()) if mrows else None
    if manual:
        write_csv(os.path.join(OUT, "dsl_extensions_manual.csv"), manual, mfields)
    print("ready: data/large contains", ", ".join(f"{r['current_name']} ({r['total_prs']} PRs)" for r in status))


if __name__ == "__main__":
    main()
