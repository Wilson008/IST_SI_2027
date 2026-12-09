# Pilot summary (rules v1.1-2026-12-08)

Observation window: 2025-01-01T00:00:00Z to 2026-11-30T23:59:59Z

## Repositories

| Item | Count |
|---|---:|
| Candidates in repositories.csv | 7 |
| Not found (deleted/private/renamed away) | 0 |
| Duplicates by repository ID | 0 |
| Accessible, unique | 7 |
| of which forks | 0 |
| of which archived | 0 |
| Pushed in window | 7 |
| Skipped in PR step (> 1000000 PRs all-time, see prs_skipped_large.csv) | 0 |
| With ≥1 PR created in window | 7 |
| With ≥1 agent candidate PR | 6 |

## PRs in window

| Category | PRs |
|---|---:|
| human_no_evidence | 5622 |
| agent_direct | 2037 |
| bot_other | 1955 |
| agent_assisted | 409 |

## Agent candidate PRs

| Agent | Confidence | PRs | Repos |
|---|---|---:|---:|
| Devin | high | 2346 | 1 |
| Claude | high | 88 | 4 |
| Copilot | high | 5 | 2 |
| Codex | low | 4 | 4 |
| Cursor | high | 3 | 1 |

## Evidence of agent candidate PRs

| Evidence | Confidence | PRs | Repos |
|---|---|---:|---:|
| author | high | 2037 | 3 |
| commit-author | high | 347 | 4 |
| body | high | 56 | 3 |
| branch | low | 4 | 4 |
| commit | high | 2 | 1 |

## MDE involvement of high-confidence agent PRs

| MDE category | PRs | Repos |
|---|---:|---:|
| mde_only | 17 | 1 |
| mixed | 822 | 3 |
| indirect | 1 | 1 |
| no_mde | 1602 | 5 |

Excluding the largest contributor (Open-MBEE/OpenSysML, 2382 PRs): 60 high-confidence agent PRs in 4 repos; 29 directly touch MDE artifacts in 2 repos.

Of the MDE-touching PRs, 29 change DSL instance files (extensions from dsl_extensions.csv).

**High-confidence agent PRs directly touching MDE artifacts: 839 in 3 repositories.**

Top repositories (concentration check): Open-MBEE/OpenSysML (810), eclipse-4diac/4diac-ide (28), eclipse-xtext/xtext (1)

## For rule refinement (check manually for missed agents)

Bot / non-agent authors in window: dependabot (1942), github-actions (13)

Most common head-branch prefixes of human_no_evidence PRs: mch/ (271), fro/ (270), pcd/ (201), sbe/ (192), feature/ (176), gco/ (122), fix/ (113), gda/ (105), tgi/ (83), ari/ (48), report-viewer/ (32), feat/ (28), dev/ (26), jgo/ (18), lfa/ (17), den/ (17), ada/ (11), nti/ (8), orc/ (7), nco/ (7), cum/ (7), pr-clean/ (7), cleanup/ (6), tbe/ (6), nva/ (6)
