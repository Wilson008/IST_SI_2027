# Replication Package: AI Coding Agents in Model-Driven Engineering

This repository is the replication package for the paper

> **AI Coding Agents in Model-Driven Engineering: A Large-Scale Empirical Study** *(working title)*
>
> Target venue: *Information and Software Technology* (IST), Special Issue "Evaluation of Qualitative Aspects of Intelligent Software Assistants" (VSI:EQUISA).

The study is a repository-mining (MSR) investigation of how AI coding agents (e.g., GitHub Copilot coding agent, Devin, Codex, Claude) contribute to open-source MDE projects. It looks at adoption, contribution types, pull-request outcomes compared with human developers, and MDE-specific challenges.

> **Status (2026-12-05):** Stage 0 candidate repository list is built. GitHub API collection and the pilot have not started yet, so this repository contains **no agent PR data or results** so far.

## Files

### Research design

| File | Description |
|---|---|
| `IST_MDE_AI_Agents_Research_Proposal_v4.md` | Research proposal covering the RQs, data sources, inclusion rules, staged supplementary sampling (Langium → EMF/Xtext file search → SysML v2), pilot plan, decision rules, threats to validity and timeline. |

### Input data

| File / folder | Description |
|---|---|
| `Dataset_Xtext-based_DSLs_Repositories.xlsx` | Original dataset from our earlier EMSE study: 1,002 GitHub repositories found by searching for Xtext, with manual classification (type, domain, etc.) and file-level indicators (Xtext, Ecore, MWE2 files, textual instances). |
| `modelgraph/` | Output folder of `modelgraph_fetch.py` (see below). |
| `modelgraph/organize.db` | ModelGraph raw dataset (SQLite, ~290 MB), downloaded on 2026-12-05 from <https://models-lab.inf.um.es/files/modelgraph-dataset/>. Source: J. Sánchez Cuadrado, *Connecting the Models: A Global Mega-model of MDE Projects on GitHub* ([arXiv:2606.29606](https://arxiv.org/abs/2606.29606)). **Not committed** because of its size; run `modelgraph_fetch.py` to re-download it. |
| `modelgraph/schema.txt` | Tables, columns and row counts of `organize.db`. |
| `modelgraph/modelgraph_projects.csv` | All 7,937 projects in ModelGraph: `project_path` (path at crawl time) and `full_name` (name reported by GitHub; differs from the path for renamed or transferred repositories). |
| `modelgraph/modelgraph_repo_ext.csv` | Distinct (`project_path`, `extension`, `type`) triples from the `files` table (27,552 rows). Used to assign technology tags. |

### Scripts

| File | Description |
|---|---|
| `modelgraph_fetch.py` | Downloads the ModelGraph raw dataset and exports `schema.txt`, `modelgraph_projects.csv` and `modelgraph_repo_ext.csv`. Uses the Python standard library only. |
| `build_repos.py` | Merges the ModelGraph and Xtext lists into the Stage 0 candidate list. Requires `pandas`. |

### Derived data

| File | Description |
|---|---|
| `xtext_repos_included.csv` | 721 repositories from the Xtext dataset that contain Xtext files (`Xtext files: Exist? = YES`, 722), with the single repository classified as *Unrelated* removed. Columns: `login`, `repo`, `type` (original manual classification). Ecore files are **not** required, because Xtext can infer the metamodel from the grammar and many projects do not commit the generated `.ecore`. |
| `repositories.csv` | **Stage 0 candidate list: 7,654 repositories** (ModelGraph only: 6,933; both sources: 428; Xtext dataset only: 293). Columns are described below. |
| `excluded_support_only.csv` | 54 ModelGraph projects excluded because they contain only auxiliary file types and no core MDE artifacts. Kept for manual review. |

`repositories.csv` columns:

| Column | Meaning |
|---|---|
| `full_name`, `owner`, `name` | Normalized GitHub identifier (`owner/name`). |
| `source` | `modelgraph`, `xtext_emse`, or `both`. |
| `stage` | Sampling stage (0 = baseline). |
| `tech_tags` | Core MDE technologies found, `;`-separated (e.g., `ecore;xtext;atl`). |
| `support_tags` | Auxiliary file types found (`maven`, `ant`, `eclipse-launcher`, `xtend`, `mwe2`). |
| `xtext_emse_type` | Manual classification from the Xtext dataset (Language, Experimental/Personal, Training/Examples, Infrastructure), if available. |
| `mg_paths` | Original ModelGraph `project_path` value(s), `;`-separated if several paths map to the same repository. |
| `xtext_emse_path` | `login/repo` as recorded in the Xtext dataset. |

## Construction of the Stage 0 list

**ModelGraph:** 7,937 projects → 7,538 with at least one file record → 7,415 after merging paths that resolve to the same `full_name` (case-insensitive) → 7,361 after excluding the 54 support-only projects. The paper reports 7,436 projects; that number cannot be reproduced exactly from the exported tables, so this study documents and uses its own rules.

**Xtext dataset:** 721 repositories (see `xtext_repos_included.csv`).

**Merging:** Xtext entries are matched to ModelGraph by `owner/name`, against both `full_name` and the historical `project_path`, case-insensitive. The final deduplication by stable GitHub repository ID happens in the pilot.

## Reproducing

Windows users: replace `python3` with `py`.

```bash
# 1. Download ModelGraph and export the CSVs into ./modelgraph
python3 modelgraph_fetch.py --url "https://models-lab.inf.um.es/files/modelgraph-dataset/organize.db"

# 2. Build the Stage 0 candidate list
pip install pandas
python3 build_repos.py modelgraph/modelgraph_projects.csv modelgraph/modelgraph_repo_ext.csv xtext_repos_included.csv
```

Step 2 writes `repositories.csv` and `excluded_support_only.csv` to the current directory.

## Next steps

1. Verify all candidates through the GitHub API: stable repository ID, accessibility, fork and archive status, and activity in the observation window (2025-01-01 to 2026-11-30, UTC).
2. Define versioned agent identification rules and the table of MDE artifact extensions.
3. Run the Stage 0 pilot, then trigger the supplementary stages if needed, as described in the proposal.
