# Replication Package: AI Coding Agents in Model-Driven Engineering

This repository is the replication package for the paper

> **AI Coding Agents in Model-Driven Engineering: Adoption, Artifacts, and Tasks in Open-Source Projects**
>
> Weixing Zhang, Bowen Jiang, Yuhong Fu, Regina Hebig, Daniel Strüber, Anne Koziolek.
> Submitted to *Information and Software Technology*, Special Issue "Evaluation of Qualitative Aspects of Intelligent Software Assistants" (VSI:EQUISA).

The study mines GitHub pull requests (PRs) to find out which MDE projects use AI coding agents (RQ1), which MDE artifacts the agents change (RQ2), and which MDE tasks they perform (RQ3).

> **Status (2026-12-09):** Repository collection, PR collection, agent detection (rules v1.1) and MDE artifact tagging are done for both samples. The 25 large repositories skipped in the PR step were reviewed; the 7 MDE projects among them were collected as a separate sample (`data/large`). File lists of human PRs (RQ2 comparison) were collected on 2026-12-09. Manual validation and the RQ analyses are in progress.

## Layout

```
.
├── README.md
├── .gitignore
├── docs/                 research design and pilot notes
├── scripts/              data collection and processing
├── data/
│   ├── sources/          input datasets used to build the baseline
│   │   └── modelgraph/   exports of the ModelGraph raw database
│   ├── baseline/         stage 0: repositories from ModelGraph and the Xtext dataset
│   ├── supplement/       stage 1: repositories from GitHub code search
│   └── large/            large repositories (> 2,000 PRs) skipped in the PR step and judged to be MDE projects
├── figures/              figures of the paper and the scripts that draw them
└── logs/                 run logs (not committed)
```

## docs/

| File | Content |
|---|---|
| `research_design.md` | Research design: RQs, data sources, agent detection rules, MDE artifact identification, analysis plan, threats to validity, relation to the registered report, timeline. |
| `pilot_findings.md` | Results of the pilot runs per rule version (v0, v1, v1.1) for both samples. |

## scripts/

| File | Purpose |
|---|---|
| `modelgraph_fetch.py` | Downloads the ModelGraph raw database and exports its project list, schema and file extensions. Standard library only. |
| `build_repos.py` | Merges ModelGraph and the Xtext dataset into the baseline candidate list. Requires `pandas`. |
| `pilot.py` | The pipeline. Each step works on the files in the current folder (`data/baseline` or `data/supplement`): `repos` verifies repositories; `prs` collects PRs in the observation window and classifies authorship; `commits` adds commit-level agent evidence; `dslext` extracts DSL file extensions; `files` fetches changed files of agent PRs and tags MDE artifacts; `summary` writes `pilot_summary.md`; `search` runs the supplementary code search. Standard library only; API responses are cached in `pilot_cache/`. |
| `run_supplement.ps1` | Runs the supplementary search and then the full pipeline on the supplementary sample. |
| `run_pipeline.ps1` | Re-runs `prs`, `commits`, `dslext`, `files`, `summary` on both samples (e.g., after a rule change). |
| `setup_large.py` | Creates `data/large` from the baseline and supplement `repo_status.csv` for the 7 large repositories judged to be MDE projects, and writes `large_repo_decisions.csv` with the decision for all 25 skipped repositories. No API calls. |
| `run_large.ps1` | Runs `setup_large.py`, the pipeline on `data/large` with the 2,000-PR limit turned off (`PILOT_MAX_PRS`) and progress logging (`PILOT_VERBOSE`), then `human_pr_files.py` and its check for this sample. |
| `human_pr_files.py` | Fetches the changed-file lists of human PRs (`human_no_evidence`) in all repositories with high-confidence agent PRs, as the comparison for RQ2. The PR list is the frozen `prs_window.csv`; only file lists are fetched. Resumable; responses cached in `human_files_cache/`. Option `--samples` (default `baseline,supplement`). |
| `check_human_pr_files.py` | Offline check of the human PR file lists: coverage, status, completeness against GitHub's file count and against `changed_files` in `prs_window.csv`, duplicates, size distribution, random PRs for a manual spot check. |

## data/sources/

| File | Content |
|---|---|
| `Dataset_Xtext-based_DSLs_Repositories.xlsx` | 1,002 Xtext-related repositories with manual classification, from our earlier EMSE study. |
| `xtext_repos_included.csv` | The 721 included repositories (contain Xtext grammar files; one repository classified as unrelated removed). Columns: `login`, `repo`, `type`. |
| `modelgraph/schema.txt` | Tables, columns and row counts of the ModelGraph raw database (`organize.db`, downloaded 2026-12-05). |
| `modelgraph/modelgraph_projects.csv` | All 7,937 ModelGraph projects: `project_path` and current `full_name`. |
| `modelgraph/modelgraph_repo_ext.csv` | Distinct (project, file extension, file type) triples. |
| `modelgraph/organize.db` | Raw database (~290 MB). **Not committed**; download with `modelgraph_fetch.py`. |

## data/baseline/, data/supplement/ and data/large/

The three folders have the same structure; each one is the working folder of the pipeline for its sample. `data/large` holds the 7 large repositories that were skipped in the PR step of the other two samples and judged to be MDE projects; each keeps its original `source` label (6 from the baseline, 1 from the supplement).

| File | Content | Baseline | Supplement | Large |
|---|---|:-:|:-:|:-:|
| `repositories.csv` | Candidate repositories with source, stage and technology tags. | ✓ | ✓ | ✓ |
| `excluded_support_only.csv` | ModelGraph projects excluded because they contain only auxiliary files. | ✓ | | |
| `search_log.csv` | Every code-search query with date, result count, split and truncation flags. | | ✓ | |
| `repo_status.csv` | GitHub verification: repository ID, current name, accessibility, fork, archived, push date, PR count. | ✓ | ✓ | ✓ |
| `prs_window.csv` | All PRs created in the observation window with authorship category, agent, evidence and confidence. | ✓ | ✓ | ✓ |
| `agent_prs.csv` | Agent candidate PRs with changed-file statistics and MDE category (`mde_only`, `mixed`, `indirect`, `no_mde`). | ✓ | ✓ | ✓ |
| `copilot_suggestion_prs.csv` | PRs whose only agent trace is Copilot as commit co-author (applied code-review suggestions); not counted as agent PRs. | ✓ | ✓ | ✓ |
| `dsl_extensions.csv` | DSL file extensions declared in agent repositories (`.mwe2`, `plugin.xml`, `langium-config.json`). | ✓ | ✓ | ✓ |
| `dsl_extensions_manual.csv` | Manual additions and removals of DSL extensions, each with a reason and date. For `data/large`, copied from the other samples for these repositories (if any). | ✓ | | (✓) |
| `prs_skipped_large.csv` | Repositories with more than 2,000 PRs, skipped in the PR step (17 baseline, 8 supplement); reviewed individually, see `data/large/large_repo_decisions.csv`. In `data/large` the limit is off, so the file is empty. | ✓ | ✓ | ✓ |
| `prs_incomplete.txt` | Repositories whose PR list could not be fully retrieved. | ✓ | ✓ | ✓ |
| `large_repo_decisions.csv` | Decision for each of the 25 large repositories skipped in the PR step: include (7) or exclude (18), MDE role of included repositories (`core` or `component`), and reason. Initial assessment prepared with LLM assistance and confirmed by the first author against the repository contents. | | | ✓ |
| `human_pr_files.csv` | Changed files of human PRs in repositories with high-confidence agent PRs (RQ2 comparison): one row per (PR, file). | ✓ | ✓ | ✓ |
| `human_pr_files_status.csv` | One row per human PR: fetch status, number of files, GitHub's file count, fetch time. | ✓ | ✓ | ✓ |
| `human_pr_files_check.csv` | PRs flagged by `check_human_pr_files.py` (e.g., file count differs from the frozen `changed_files`, PRs without files). | ✓ | ✓ | ✓ |
| `pilot_summary.md` | Summary of the pipeline results. | ✓ | ✓ | ✓ |
| `pilot_cache/`, `human_files_cache/` | Raw API responses. **Not committed.** | | | |

Main columns of `prs_window.csv`:

| Column | Meaning |
|---|---|
| `category` | `agent_direct` (opened by an agent account), `agent_assisted` (opened by a human account with agent evidence), `bot_other`, `human_no_evidence`, `unknown` |
| `agent` | Agent name, e.g., Claude, Copilot, Codex, Cursor, Devin, Jules |
| `evidence` | Source of the evidence: `author:`, `body:`, `commit-author:`, `commit:`, `branch:` followed by the matched value |
| `confidence` | `high` (account, PR body, commit) or `low` (branch prefix only) |

## figures/

| File | Content |
|---|---|
| `repo_flow.py` | Draws the repository collection figure. Requires `matplotlib`. |
| `repository_collection.pdf` / `.png` | Repository collection figure (Figure 1 of the paper). |

## Reproducing

Requirements: Python 3.9+, a GitHub token in `GITHUB_TOKEN` (no scopes needed for public repositories), `pandas` for `build_repos.py`, `matplotlib` for the figure. The commands below are for Windows PowerShell; on other systems use `python3` and `/`.

```powershell
# 1. ModelGraph exports (run in data/sources)
cd data\sources
py ..\..\scripts\modelgraph_fetch.py --url "https://models-lab.inf.um.es/files/modelgraph-dataset/organize.db"

# 2. Baseline candidate list (run in data/baseline)
cd ..\baseline
py ..\..\scripts\build_repos.py ..\sources\modelgraph\modelgraph_projects.csv ..\sources\modelgraph\modelgraph_repo_ext.csv ..\sources\xtext_repos_included.csv

# 3. Baseline pipeline (still in data/baseline)
$env:GITHUB_TOKEN = "ghp_..."
py ..\..\scripts\pilot.py repos
py ..\..\scripts\pilot.py prs
py ..\..\scripts\pilot.py commits
py ..\..\scripts\pilot.py dslext
py ..\..\scripts\pilot.py files
py ..\..\scripts\pilot.py summary

# 4. Supplementary search and pipeline
cd ..\..
powershell -ExecutionPolicy Bypass -File .\scripts\run_supplement.ps1

# 5. Human PR file lists for RQ2 (baseline and supplement), then check
py scripts\human_pr_files.py
py scripts\check_human_pr_files.py

# 6. Large repositories skipped in step 3/4 and judged to be MDE projects
powershell -ExecutionPolicy Bypass -File .\scripts\run_large.ps1
```

GitHub lists at most 3,000 files per PR; PRs at this limit are truncated (see `human_pr_files_check.csv`).

GitHub content changes over time, so a new run will not reproduce the exact numbers. The committed CSV files are the data used in the paper; collection dates are given in `docs/research_design.md`, in `search_log.csv` and in the `fetched_at` column of `human_pr_files_status.csv`.
