# Pilot findings

Observation window: 2025-01-01 to 2026-11-30 (UTC). Current rules: **v1.1-2026-12-08**.

## Detection rules history
- v0 (2026-12-05): agent accounts; PR-body signatures (Claude Code, Codex, Devin, Cursor, Jules); branch prefixes (low confidence).
- v1 (2026-12-08): + agent accounts found in stage-1 bot list (genspark-ai-developer, arena-ai-coding-agent, dpyc-agentic-desk) and Amazon Q; extended signature catalogue (Copilot co-author email, Aider, Amp, OpenCode, Gemini CLI, Windsurf, Junie, Kiro); Claude co-author trailer requires anthropic.com address; new commit-level evidence (commit messages and commit authors, first 100 commits per PR) for PRs without agent evidence or with low-confidence evidence.
- v1.1 (2026-12-08): Copilot counts only as git author of a commit. Copilot as mere co-author = applied Copilot code-review suggestion → not an agent PR; recorded in copilot_suggestion_prs.csv (1,284 PRs in the supplement). v1 had inflated Copilot (supplement 2,821 PRs) for this reason.
- Spot check (10 random commit-evidence PRs, supplement): 4 directly confirmed on GitHub pages (Claude commits, Devin session), 6 not visible in saved PDFs (avatars only), no counter-example. commit-author:claude is attributed by GitHub only for the Claude app or noreply@anthropic.com.

## Results v1.1

| | Baseline (stage 0) | Supplement (stage 1) |
|---|---:|---:|
| Candidate repos | 7,654 | 1,710 (1,200 strong / 510 ambiguous-only) |
| Accessible, unique | 7,552 | 1,710 |
| Pushed in window | 1,227 | 1,291 |
| ≥1 PR in window | 581 | 563 |
| ≥1 agent candidate PR | 122 (v0: 91) | see supplement summary |
| High-conf. agent PRs touching MDE | 408 / 39 repos (v0: 322 / 24) | 1,129 / 149 repos (strong: 936 / 133; ambiguous-only: 193 / 16) |
| Same, excluding largest contributor | 321 / 38 repos (without kalafatic/evolution) | 1,129 / 149 (largest, privacyfence, has no MDE PRs) |

**Main analysis set (excluding kalafatic/evolution and ambiguous-only supplementary repos): ≈1,257 MDE-touching high-confidence agent PRs in ≈171 repos** — before repo-level manual review and without the large repositories (see below).

### Baseline v1.1 details
- PRs in window: human_no_evidence 15,181; bot_other 6,900; agent_assisted 3,166; agent_direct 165; unknown 1
- Agents (PRs / repos): Jules 1,813 / 2; Claude 1,199 / 85; Copilot 196 / 34; Codex low 76 / 17; Cursor 24 / 9; Codex high 18 / 5; Claude low 3 / 2; Devin 1 / 1; Copilot low 1 / 1
- Evidence: body 2,181 / 60 repos; commit-author 903 / 71; author 165 / 31; branch (low) 80 / 17; commit 2 / 2
- MDE: mde_only 12 (7); mixed 396 (38); indirect 83 (10); no_mde 2,760 (108); 194 MDE-touching PRs change DSL instance files
- Concentration: kalafatic/evolution 87 (1,777 agent PRs overall), tinyscript 79, osate2 50, model.atlas 19, 4dt903 19
- Skipped large repos: 17 (handled in data/large); incomplete: MontiCore/EmbeddedMontiArc

### Supplement v1.1 details
- 1,026 search queries; 3 leaf queries truncated (two .ecore, one .mtl)
- Sources: supp_emf 1,177; supp_sysml 523; both 10
- PRs in window: human_no_evidence ~12.7k; agent_assisted and agent_direct see summary
- Agents (high): Claude dominant (~7.5k PRs / 160 repos); Copilot 1,535 / 61; Cursor 357 / 18; Devin 301 / 12; Codex 154 / 8; dpyc-agentic-desk 92 / 1; Genspark 51 / 1; Jules 23 / 3; Arena 10 / 2; OpenCode 1 / 1
- Evidence: body 8,024 / 196; author 1,795 / 71; commit-author 1,302 / 158; branch (low) 265 / 43; commit 12 / 7
- MDE: mde_only 27 (14); mixed 1,102 (145); indirect 5 (3); no_mde 9,999 (249)
- MDE-touching dominated by .sysml, then .ecore; top: chouswei/MemNet 86, LionDriver 62, subsetpark/ecl 61 (ambiguous, false positive), DE4SDV 50, emf.services 44
- Ambiguous-only false positives confirmed: .mtl Wavefront material files (ClaraVnk/nabaztag, Krilliac/SparkEngine, MelquisedequeVital/BackCountry_Bullet), subsetpark/ecl
- Skipped large repos: 8 (handled in data/large)

## Large repositories (data/large), collected 2026-12-09

The PR step skipped 25 repositories with > 2,000 PRs all-time (baseline 17, supplement 8). Each was reviewed individually (LLM-assisted initial assessment, confirmed by the first author against repository contents): 7 included, 18 excluded; decisions and reasons in data/large/large_repo_decisions.csv.

**Review criteria (fixed 2026-12-09, also used for the repo-level review):** include if the project develops MDE artifacts or is an MDE tool; tag MDE role core or component. Exclude platforms that only support MDE (e.g., eclipse.platform.ui), MDE files only as marginal components, test resources or samples, extension collisions, machine-generated repositories, and repositories inactive in the window.

- Included: eclipse-xtext/xtext, eclipse-sirius/sirius-web, eclipse-4diac/4diac-ide, eclipse-set/set (core); openhab/openhab-core, jplag/JPlag (component) — all baseline; Open-MBEE/OpenSysML (core) — supplement. Original source labels kept.
- Collected with the same pipeline and rules v1.1, 2,000-PR limit off (scripts/setup_large.py, scripts/run_large.ps1).
- PRs in window 10,023: human_no_evidence 5,622; agent_direct 2,037; bot_other 1,955; agent_assisted 409. 6 repos with agent candidate PRs, 5 with high-confidence agent PRs (one has only Codex low).
- Agents (high): Devin 2,346 / 1 (OpenSysML; 2,037 as PR author, the rest via commit author); Claude 88 / 4; Copilot 5 / 2; Cursor 3 / 1. Codex low 4 / 4.
- MDE (high-conf.): mde_only 17 (1); mixed 822 (3); indirect 1 (1); no_mde 1,602 (5). MDE-touching 839 in 3 repos: OpenSysML 810, 4diac-ide 28, xtext 1. Excluding OpenSysML: 60 high-conf. agent PRs in 4 repos, 29 MDE-touching in 2 repos (all change DSL instance files).
- **OpenSysML is a new extreme outlier**: created 2025, ~2,380 high-conf. agent PRs (almost all Devin), 810 MDE-touching (.sysml), i.e. roughly 40% of all MDE-touching agent PRs once added. Treat like kalafatic/evolution: repo-level weighting, sensitivity analysis without it, sampled in RQ3; verify Devin detection on a few PRs.
- Human PR file lists: 3,563 PRs in 5 repos, all ok, 83,430 file rows, fetched 2026-12-09 19:10–19:23 UTC; 5 with 0 files; 3 closed/merged PRs differ from frozen changed_files (likely the three 4diac PRs truncated at 3,000 files: #1937, #1437, #1200); top 20 PRs hold 39% of file rows (4diac bulk changes); spot check 5/5.
- Manuscript: handled in 4.2 (first paragraph, PR collection), referring to the criteria of 4.4; per-repo decisions in the replication package.

## RQ1 numerator (before repo-level review)

Corpus repositories with ≥1 high-confidence agent PR: baseline 116; supplement 274, of which 225 strong-evidence (49 ambiguous-only, outside the corpus); large +5 (4 baseline, 1 supplement). Total ≈346, all to be reviewed (incl. kalafatic/evolution and OpenSysML). The 171 repos with MDE-touching agent PRs (RQ2/RQ3) are a subset.

Denominator (main): corpus repos with ≥1 PR in the window — baseline 581; supplement strong not yet computed. Alternative: repos pushed in the window. Open decision: review the non-agent repos of the denominator fully or by stratified sample (to avoid deflating the adoption rate by cleaning only the numerator).

indirect-only agent PRs: not in the main RQ2/RQ3 analysis; supplementary review and one-sentence report at the end if time allows.

## Human PR file lists (RQ2 baseline), fetched 2026-12-09

Script `scripts/human_pr_files.py` (check: `scripts/check_human_pr_files.py`). Scope: human_no_evidence PRs from the frozen prs_window.csv in all repos with ≥1 high-confidence agent PR; repos with MDE-touching agent PRs (mde_only/mixed/indirect) fetched first. PR list not re-queried; only file lists fetched. Output per sample: human_pr_files.csv, human_pr_files_status.csv, human_pr_files_check.csv; cache human_files_cache/.

| | Baseline | Supplement |
|---|---:|---:|
| Repos with high-conf. agent PRs | 116 (43 MDE-touching) | 274 (150 MDE-touching) |
| Human PRs in scope / fetched ok | 7,967 / 7,967 (MDE repos: 3,696) | 8,496 / 8,496 (MDE repos: 3,942) |
| File rows | 265,254 | 256,506 |
| Fetched at (UTC) | 2026-12-09 15:29–16:07 | 2026-12-09 16:07–16:46 |
| ok with 0 files | 72 | 48 |
| File count ≠ frozen changed_files (CLOSED / MERGED / OPEN) | 3 / 5 / 6 | 3 / 12 / 7 |
| Files per PR: median / p90 / p99 | 4 / 50 / 591 | 6 / 52 / 380 |
| Duplicate (PR, path) rows | 0 | 1 |

- All PRs fetched; no unavailable PRs or repos; fetched count = GitHub totalCount for every PR.
- GitHub lists at most 3,000 files per PR: PRs at 3,000 are truncated (e.g., mbeddr.core#2901, gama#690/#804, ucas-linux/OneWo-zepLinux #2–#5, #12). Treat as mechanical/bulk changes; exclude or flag in RQ2 composition, sensitivity analysis.
- Heavy tail → RQ2 should use per-PR presence/proportions of artifact types, not pooled file counts.
- Manual spot check (5 random supplement PRs, GitHub "Files changed"): 5/5 match.
- Repos to flag in repo-level review: ucas-linux/OneWo-zepLinux (Linux copy), JetBrains/MPS-extensions (MPS, out of scope), wakatime-cli, pygments.

## Method notes
- DSL instance extensions per repo from .mwe2, plugin.xml, langium-config.json (dsl_extensions.csv) plus manual corrections (dsl_extensions_manual.csv). Baseline v0: adding DSL extensions 214 → 313 MDE-touching PRs; adding plugin.xml 313 → 322 (stable).
- Generated directories (src-gen, xtend-gen, gen, names containing "generated") counted separately.
- Strong supplementary evidence = at least one of .ecore .genmodel .xcore .odesign .aird .henshin .qvto .sysml.

## Open issues
- Repo-level MDE relevance review: scope = all corpus repos with ≥1 high-confidence agent PR (≈346); criteria see "Large repositories"; flag vendored copies, forks/translations, course repos. Decide on LLM-assisted initial assessment and a second rater for a subset (κ).
- Touching MDE files ≠ MDE task (mechanical sweeps) → RQ3 task coding.
- Human PR file lists collected (2026-12-09); still to classify with the same MDE rules as agent PRs (pilot.py mde_tags).
- large_repo_decisions.csv: add repo_id/total_prs/tech_tags for excluded repos and an assessment column (edit setup_large.py, rerun it); reason for taucad/tau to be refined.
- kalafatic/evolution (1,777 agent PRs) and Open-MBEE/OpenSysML (~2,380, Devin) → outliers, sample in RQ3, sensitivity analyses.
- Direct pushes without PR not captured; undisclosed AI use not detectable.
- SysML v2 supplement includes projects built around agents (e.g., agentic-mbse, likely OpenSysML) → selection effect.
