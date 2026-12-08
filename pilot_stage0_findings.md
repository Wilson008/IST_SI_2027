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

**Main analysis set (excluding kalafatic/evolution and ambiguous-only supplementary repos): ≈1,257 MDE-touching high-confidence agent PRs in ≈171 repos** — before repo-level manual review.

### Baseline v1.1 details
- PRs in window: human_no_evidence 15,181; bot_other 6,900; agent_assisted 3,166; agent_direct 165; unknown 1
- Agents (PRs / repos): Jules 1,813 / 2; Claude 1,199 / 85; Copilot 196 / 34; Codex low 76 / 17; Cursor 24 / 9; Codex high 18 / 5; Claude low 3 / 2; Devin 1 / 1; Copilot low 1 / 1
- Evidence: body 2,181 / 60 repos; commit-author 903 / 71; author 165 / 31; branch (low) 80 / 17; commit 2 / 2
- MDE: mde_only 12 (7); mixed 396 (38); indirect 83 (10); no_mde 2,760 (108); 194 MDE-touching PRs change DSL instance files
- Concentration: kalafatic/evolution 87 (1,777 agent PRs overall), tinyscript 79, osate2 50, model.atlas 19, 4dt903 19
- Skipped large repos: 17; incomplete: MontiCore/EmbeddedMontiArc

### Supplement v1.1 details
- 1,026 search queries; 3 leaf queries truncated (two .ecore, one .mtl)
- Sources: supp_emf 1,177; supp_sysml 523; both 10
- PRs in window: human_no_evidence ~12.7k; agent_assisted and agent_direct see summary
- Agents (high): Claude dominant (~7.5k PRs / 160 repos); Copilot 1,535 / 61; Cursor 357 / 18; Devin 301 / 12; Codex 154 / 8; dpyc-agentic-desk 92 / 1; Genspark 51 / 1; Jules 23 / 3; Arena 10 / 2; OpenCode 1 / 1
- Evidence: body 8,024 / 196; author 1,795 / 71; commit-author 1,302 / 158; branch (low) 265 / 43; commit 12 / 7
- MDE: mde_only 27 (14); mixed 1,102 (145); indirect 5 (3); no_mde 9,999 (249)
- MDE-touching dominated by .sysml, then .ecore; top: chouswei/MemNet 86, LionDriver 62, subsetpark/ecl 61 (ambiguous, false positive), DE4SDV 50, emf.services 44
- Ambiguous-only false positives confirmed: .mtl Wavefront material files (ClaraVnk/nabaztag, Krilliac/SparkEngine, MelquisedequeVital/BackCountry_Bullet), subsetpark/ecl

## Method notes
- DSL instance extensions per repo from .mwe2, plugin.xml, langium-config.json (dsl_extensions.csv) plus manual corrections (dsl_extensions_manual.csv). Baseline v0: adding DSL extensions 214 → 313 MDE-touching PRs; adding plugin.xml 313 → 322 (stable).
- Generated directories (src-gen, xtend-gen, gen, names containing "generated") counted separately.
- Strong supplementary evidence = at least one of .ecore .genmodel .xcore .odesign .aird .henshin .qvto .sysml.

## Open issues
- Repo-level MDE relevance review for all repos with MDE-touching agent PRs (vendored copies, forks/translations, course repos, non-MDE repos).
- Touching MDE files ≠ MDE task (mechanical sweeps) → RQ3 task coding.
- Human PR file lists in MDE-touching repos (RQ2 baseline) not yet collected.
- kalafatic/evolution grew from 1,225 to 1,777 agent PRs with commit evidence → keep as outlier, sample in RQ3.
- Direct pushes without PR not captured; undisclosed AI use not detectable.
- SysML v2 supplement includes projects built around agents (e.g., agentic-mbse) → selection effect.
