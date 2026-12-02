# Documents: reading order

Read top to bottom. Each file says what it covers and what status its numbers have.

| # | File | What it is | Status |
|---|---|---|---|
| 1 | [`PROJECT_BRIEF.md`](PROJECT_BRIEF.md) | Problem, locked protocol, metrics, viva questions | Written before the held-out run |
| 2 | [`FINDINGS.md`](FINDINGS.md) | Primary results | Pre-specified, locked |
| 3 | [`SENSITIVITY.md`](SENSITIVITY.md) | Duplicate-removal sensitivity | Pre-specified |
| 4 | [`EXTENDED_FINDINGS.md`](EXTENDED_FINDINGS.md) | Ablation, rule baselines, cutoff uncertainty, recalibration, drift, importance | **Post-hoc**; qualifies the primary result |
| 5 | [`PREREGISTRATION.md`](PREREGISTRATION.md) | Revised specification (`../specs/revised_spec.json`) frozen before its results (commit `5b9c2b1`) | Frozen |
| 6 | [`ONLINE_FINDINGS.md`](ONLINE_FINDINGS.md) | Online capacity policies in simulated arrival windows; frozen-spec rolling-origin test | Frozen-spec backtest |
| 7 | [`REPLICATION_FINDINGS.md`](REPLICATION_FINDINGS.md) | Why workload drifts (decomposition) and the replication on Retailrocket | Frozen spec; UCI part post-hoc |
| 8 | [`RESPONSE_TO_REVIEW.md`](RESPONSE_TO_REVIEW.md) | Point-by-point response to the second review, including what is still open | Record |

Before quoting any number, read [`../results/primary/INTERPRET_RESULTS.md`](../results/primary/INTERPRET_RESULTS.md).

## Supporting records
| File | Purpose |
|---|---|
| [`VALIDATION.md`](VALIDATION.md) | What was independently checked, and how |
| [`AI_USE_LOG.md`](AI_USE_LOG.md) | Declaration of AI assistance |
| [`SOURCES.md`](SOURCES.md) | Verified data and literature sources, with reading tasks |
| [`FEATURES.csv`](FEATURES.csv) | Each feature, its role, and when it is assumed available |
| [`TEAM_WORKSHEET.md`](TEAM_WORKSHEET.md) | Team decisions and evidence (partly a fill-in template) |
| [`plans/`](plans/) | Mock evaluation against the review rubric (self-assessment, not the course mark) |

Paths inside these documents have been updated to the current layout: code is in `../src/`, frozen specs in
`../specs/`, outputs in `../results/<analysis>/`. The old-to-new translation table is at the bottom of
[`../README.md`](../README.md).
