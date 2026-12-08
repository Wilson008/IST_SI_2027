# Pilot summary (rules v1.1-2026-12-08)

Observation window: 2025-01-01T00:00:00Z to 2026-11-30T23:59:59Z

## Repositories

| Item | Count |
|---|---:|
| Candidates in repositories.csv | 7654 |
| Not found (deleted/private/renamed away) | 98 |
| Duplicates by repository ID | 4 |
| Accessible, unique | 7552 |
| of which forks | 22 |
| of which archived | 365 |
| Pushed in window | 1227 |
| Skipped in PR step (> 2000 PRs all-time, see prs_skipped_large.csv) | 17 |
| With ≥1 PR created in window | 581 |
| With ≥1 agent candidate PR | 122 |

## PRs in window

| Category | PRs |
|---|---:|
| human_no_evidence | 15181 |
| bot_other | 6900 |
| agent_assisted | 3166 |
| agent_direct | 165 |
| unknown | 1 |

## Agent candidate PRs

| Agent | Confidence | PRs | Repos |
|---|---|---:|---:|
| Jules | high | 1813 | 2 |
| Claude | high | 1199 | 85 |
| Copilot | high | 196 | 34 |
| Codex | low | 76 | 17 |
| Cursor | high | 24 | 9 |
| Codex | high | 18 | 5 |
| Claude | low | 3 | 2 |
| Devin | high | 1 | 1 |
| Copilot | low | 1 | 1 |

## Evidence of agent candidate PRs

| Evidence | Confidence | PRs | Repos |
|---|---|---:|---:|
| body | high | 2181 | 60 |
| commit-author | high | 903 | 71 |
| author | high | 165 | 31 |
| branch | low | 80 | 17 |
| commit | high | 2 | 2 |

## MDE involvement of high-confidence agent PRs

| MDE category | PRs | Repos |
|---|---:|---:|
| mde_only | 12 | 7 |
| mixed | 396 | 38 |
| indirect | 83 | 10 |
| no_mde | 2760 | 108 |

Excluding the largest contributor (kalafatic/evolution, 1777 PRs): 1474 high-confidence agent PRs in 115 repos; 321 directly touch MDE artifacts in 38 repos.

Of the MDE-touching PRs, 194 change DSL instance files (extensions from dsl_extensions.csv).

**High-confidence agent PRs directly touching MDE artifacts: 408 in 39 repositories.**

Top repositories (concentration check): kalafatic/evolution (87), mabauer/tinyscript (79), osate/osate2 (50), eclipse-fennec/model.atlas (19), sb224sc-HT22-VT27/4dt903 (19)

## For rule refinement (check manually for missed agents)

Bot / non-agent authors in window: dependabot (5386), renovate (1428), github-actions (78), github-classroom (4), imgbot (2), mend-for-github-com (1), virtlink-renovate (1)

Most common head-branch prefixes of human_no_evidence PRs: feature/ (775), fix/ (766), ari/ (453), merge/ (342), clean-code/ (291), feat/ (271), bugfix/ (234), pcd/ (183), mpo/ (129), chore/ (128), update/ (123), ada/ (104), dev/ (84), hotfix/ (79), refactor/ (68), docs/ (67), gco/ (65), build/ (51), perf/ (50), anneke/ (45), jgo/ (43), migration/ (41), gda/ (41), tgi/ (37), ci/ (36)
