# Pilot summary (rules v0-2026-12-05)

Observation window: 2025-01-01T00:00:00Z to 2026-11-30T23:59:59Z

## Repositories

| Item | Count |
|---|---:|
| Candidates in repositories.csv | 1710 |
| Not found (deleted/private/renamed away) | 0 |
| Duplicates by repository ID | 0 |
| Accessible, unique | 1710 |
| of which forks | 0 |
| of which archived | 0 |
| Pushed in window | 1291 |
| Skipped in PR step (> 2000 PRs all-time, see prs_skipped_large.csv) | 8 |
| With ≥1 PR created in window | 563 |
| With ≥1 agent candidate PR | 251 |

## PRs in window

| Category | PRs |
|---|---:|
| human_no_evidence | 12687 |
| agent_assisted | 8512 |
| bot_other | 4867 |
| agent_direct | 1642 |

## Agent candidate PRs

| Agent | Confidence | PRs | Repos |
|---|---|---:|---:|
| Claude | high | 7509 | 160 |
| Copilot | high | 1368 | 54 |
| Claude | low | 312 | 26 |
| Cursor | high | 274 | 6 |
| Devin | high | 271 | 12 |
| Codex | low | 192 | 35 |
| Codex | high | 154 | 8 |
| Cursor | low | 58 | 5 |
| Copilot | low | 8 | 3 |
| Jules | high | 7 | 2 |
| Devin | low | 1 | 1 |

## MDE involvement of high-confidence agent PRs

| MDE category | PRs | Repos |
|---|---:|---:|
| mde_only | 18 | 12 |
| mixed | 922 | 116 |
| indirect | 4 | 3 |
| no_mde | 8639 | 210 |

Excluding the largest contributor (privacyfence/privacyfence, 881 PRs): 8702 high-confidence agent PRs in 232 repos; 940 directly touch MDE artifacts in 119 repos.

Of the MDE-touching PRs, 23 change DSL instance files (extensions from dsl_extensions.csv).

**High-confidence agent PRs directly touching MDE artifacts: 940 in 119 repositories.**

Top repositories (concentration check): chouswei/MemNet (83), jherrodthomas/LionDriver (62), subsetpark/ecl (59), de4sdv/DE4SDV (50), Open-MBEE/Tethys (44)

## For rule refinement (check manually for missed agents)

Bot / non-agent authors in window: dependabot (4168), renovate (450), dpyc-agentic-desk (92), github-actions (74), genspark-ai-developer (51), coderabbitai (12), arena-ai-coding-agent (10), imgbot (2), mekanismbot (2), refaqt-file-sync (2), skaile-platform (2), pre-commit-ci (1), temper-pulseengine (1)

Most common head-branch prefixes of human_no_evidence PRs: fix/ (1293), feature/ (1258), docs/ (1007), feat/ (920), chore/ (427), merge/ (342), bugfix/ (283), pr/ (186), refactor/ (104), dev/ (100), model/ (91), ci/ (81), release/ (79), test/ (75), lagunak/ (54), hw/ (46), phase/ (44), web/ (37), ap/ (33), perf/ (32), karotz/ (32), misc/ (32), ln/ (29), alef/ (25), v1/ (25)
