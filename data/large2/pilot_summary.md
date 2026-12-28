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
| With ≥1 agent candidate PR | 5 |

## PRs in window

| Category | PRs |
|---|---:|
| human_no_evidence | 5157 |
| bot_other | 842 |
| agent_assisted | 249 |
| unknown | 47 |
| agent_direct | 20 |

## Agent candidate PRs

| Agent | Confidence | PRs | Repos |
|---|---|---:|---:|
| Claude | high | 192 | 5 |
| Cursor | high | 32 | 3 |
| Copilot | high | 29 | 3 |
| Codex | low | 10 | 3 |
| Claude | low | 3 | 2 |
| Copilot | low | 1 | 1 |
| Jules | high | 1 | 1 |
| Devin | low | 1 | 1 |

## Evidence of agent candidate PRs

| Evidence | Confidence | PRs | Repos |
|---|---|---:|---:|
| commit-author | high | 125 | 5 |
| body | high | 108 | 4 |
| author | high | 20 | 3 |
| branch | low | 15 | 4 |
| commit | high | 1 | 1 |

## MDE involvement of high-confidence agent PRs

| MDE category | PRs | Repos |
|---|---:|---:|
| mde_only | 31 | 1 |
| mixed | 10 | 2 |
| indirect | 0 | 0 |
| no_mde | 213 | 5 |

Excluding the largest contributor (eclipse-platform/eclipse.platform.ui, 95 PRs): 159 high-confidence agent PRs in 4 repos; 39 directly touch MDE artifacts in 1 repos.

Of the MDE-touching PRs, 40 change DSL instance files (extensions from dsl_extensions.csv).

**High-confidence agent PRs directly touching MDE artifacts: 41 in 2 repositories.**

Top repositories (concentration check): NationalSecurityAgency/ghidra (39), eclipse-platform/eclipse.platform.ui (2)

## For rule refinement (check manually for missed agents)

Bot / non-agent authors in window: renovate (453), dependabot (370), github-actions (19)

Most common head-branch prefixes of human_no_evidence PRs: fix/ (396), clean-code/ (90), lv/ (76), migration/ (40), pr/ (38), feature/ (37), feat/ (37), igtd/ (25), candidate/ (24), vogella/ (21), AFOliveira/ (21), test/ (16), ajit/ (15), platform/ (14), data-fix/ (11), maintenance/ (10), docs/ (10), arunjose696/ (9), leon/ (9), cleanup/ (8), dev/ (7), amartya4256/ (6), dependency-check/ (6), project/ (6), d031119/ (5)
