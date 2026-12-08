# Pilot summary (rules v1.1-2026-12-08)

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
| With ≥1 agent candidate PR | 288 |

## PRs in window

| Category | PRs |
|---|---:|
| human_no_evidence | 11593 |
| agent_assisted | 9603 |
| bot_other | 4714 |
| agent_direct | 1795 |

## Agent candidate PRs

| Agent | Confidence | PRs | Repos |
|---|---|---:|---:|
| Claude | high | 8609 | 198 |
| Copilot | high | 1535 | 61 |
| Cursor | high | 357 | 18 |
| Devin | high | 301 | 12 |
| Codex | low | 185 | 35 |
| Codex | high | 154 | 8 |
| dpyc-agentic-desk | high | 92 | 1 |
| Cursor | low | 54 | 3 |
| Genspark | high | 51 | 1 |
| Jules | high | 23 | 3 |
| Claude | low | 23 | 6 |
| Arena | high | 10 | 2 |
| Copilot | low | 3 | 2 |
| OpenCode | high | 1 | 1 |

## Evidence of agent candidate PRs

| Evidence | Confidence | PRs | Repos |
|---|---|---:|---:|
| body | high | 8024 | 196 |
| author | high | 1795 | 71 |
| commit-author | high | 1302 | 158 |
| branch | low | 265 | 43 |
| commit | high | 12 | 7 |

## MDE involvement of high-confidence agent PRs

| MDE category | PRs | Repos |
|---|---:|---:|
| mde_only | 27 | 14 |
| mixed | 1102 | 145 |
| indirect | 5 | 3 |
| no_mde | 9999 | 249 |

Excluding the largest contributor (privacyfence/privacyfence, 899 PRs): 10234 high-confidence agent PRs in 273 repos; 1129 directly touch MDE artifacts in 149 repos.

Supplementary sample by search evidence (strong = at least one unambiguous extension):

| Evidence | Candidate repos | High-conf. agent PRs touching MDE | Repos |
|---|---:|---:|---:|
| strong | 1200 | 936 | 133 |
| ambiguous-only | 510 | 193 | 16 |

Of the MDE-touching PRs, 24 change DSL instance files (extensions from dsl_extensions.csv).

**High-confidence agent PRs directly touching MDE artifacts: 1129 in 149 repositories.**

Top repositories (concentration check): chouswei/MemNet (86), jherrodthomas/LionDriver (62), subsetpark/ecl (61), de4sdv/DE4SDV (50), eclipse-fennec/emf.services (44)

## For rule refinement (check manually for missed agents)

Bot / non-agent authors in window: dependabot (4168), renovate (450), github-actions (74), coderabbitai (12), imgbot (2), mekanismbot (2), refaqt-file-sync (2), skaile-platform (2), pre-commit-ci (1), temper-pulseengine (1)

Most common head-branch prefixes of human_no_evidence PRs: feature/ (1132), fix/ (1131), docs/ (953), feat/ (791), chore/ (376), merge/ (330), bugfix/ (282), pr/ (183), refactor/ (98), model/ (91), release/ (72), ci/ (70), test/ (66), dev/ (60), hw/ (46), phase/ (44), web/ (37), ap/ (33), karotz/ (32), misc/ (32), perf/ (31), ln/ (29), v1/ (25), agent/ (25), lagunak/ (25)
