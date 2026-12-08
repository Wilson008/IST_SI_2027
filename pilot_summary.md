# Pilot summary (rules v0-2026-12-05)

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
| With ≥1 agent candidate PR | 91 |

## PRs in window

| Category | PRs |
|---|---:|
| human_no_evidence | 16062 |
| bot_other | 6902 |
| agent_assisted | 2283 |
| agent_direct | 165 |
| unknown | 1 |

## Agent candidate PRs

| Agent | Confidence | PRs | Repos |
|---|---|---:|---:|
| Jules | high | 1261 | 2 |
| Claude | high | 896 | 52 |
| Copilot | high | 154 | 30 |
| Codex | low | 77 | 17 |
| Claude | low | 27 | 6 |
| Codex | high | 18 | 5 |
| Cursor | high | 14 | 2 |
| Copilot | low | 1 | 1 |

## MDE involvement of high-confidence agent PRs

| MDE category | PRs | Repos |
|---|---:|---:|
| mde_only | 12 | 7 |
| mixed | 310 | 23 |
| indirect | 73 | 9 |
| no_mde | 1948 | 80 |

Excluding the largest contributor (kalafatic/evolution, 1225 PRs): 1118 high-confidence agent PRs in 81 repos; 257 directly touch MDE artifacts in 23 repos.

Of the MDE-touching PRs, 157 change DSL instance files (extensions from dsl_extensions.csv).

**High-confidence agent PRs directly touching MDE artifacts: 322 in 24 repositories.**

Top repositories (concentration check): mabauer/tinyscript (79), kalafatic/evolution (65), osate/osate2 (45), sb224sc-HT22-VT27/4dt903 (19), finos/rune-dsl (16)

## For rule refinement (check manually for missed agents)

Bot / non-agent authors in window: dependabot (5388), renovate (1428), github-actions (78), github-classroom (4), imgbot (2), mend-for-github-com (1), virtlink-renovate (1)

Most common head-branch prefixes of human_no_evidence PRs: feature/ (889), fix/ (835), ari/ (453), merge/ (357), feat/ (298), clean-code/ (291), bugfix/ (234), pcd/ (183), chore/ (133), mpo/ (129), update/ (123), ada/ (104), dev/ (84), hotfix/ (80), refactor/ (73), docs/ (69), gco/ (65), perf/ (54), build/ (53), anneke/ (45), jgo/ (43), migration/ (41), gda/ (41), ci/ (37), tgi/ (37)
