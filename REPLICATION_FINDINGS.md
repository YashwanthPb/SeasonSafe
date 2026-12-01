# Why workload drifts, and a second dataset (1 December 2026)

Specification: `replication_spec.json` (frozen-rr-v1), committed in `e5378d4` before any Retailrocket
outcome was computed (only the date range and monthly event counts had been looked at).
Code: `decomposition.py`, `replication_retailrocket.py`. Outputs: `results_decomposition/`, `results_replication/`.

## 1. Workload drift is covariate shift
For a fixed scorer s(x) and frozen cutoff τ, month m's selected share is r_m = Σ_x P_m(x)·1[s(x) ≥ τ].
Purchase outcomes do not enter, so a frozen cutoff's workload changes only when the arrival mix changes.
The predicted-minus-actual buyer count in the selected set depends on P_m(y | x) instead. Different
causes, so separate monitors.

Shift-share split (symmetric, no interaction term), `results_decomposition/uci_shift_share.csv`
(UCI part is post-hoc) and `results_replication/shift_share.csv`:
- With full feature cells the within-group term is exactly 0 in every month of both datasets (checked).
- UCI, VisitorType × TrafficType: mix explains 80% (Sep), 53% (Nov) and 103% (Dec) of the change in the
  frozen-spec months where the share moved > 3 points, and 98% of the locked model's November shortfall.
  When the share barely moved (Aug, Oct) the coarse mix forecast was worse than assuming no change.
- Retailrocket, new/returning mix: explains July's −0.7-point change fully; not September's +0.2.
- H4_rr (first-week selected share as a label-free forecast): better than assuming the 10% target in Aug
  and Sep, worse in Jul. Supported (2 of 3).

## 2. Retailrocket replication
Data: Retailrocket `events.csv` (2,756,101 events, May 3 – Sep 18 2015), from a Hugging Face mirror,
SHA-256 `3745aa83…e9f7`. Licence believed CC BY-NC-SA 4.0; **not verified from this environment**
(Kaggle requires login). Raw data not committed. Local time UTC+3 inferred from file boundaries.
Sessions: 30-min gap; label = session contains a transaction; arrival features from the visitor's previous
14 days only; burn-in May 3–16. 1,593,773 sessions after burn-in.

| Test month | Sessions | Budget | Purchase rate |
|---|---:|---:|---:|
| Jul | 446,706 | 44,670 | 0.78% |
| Aug | 368,075 | 36,807 | 0.81% |
| Sep (1–17) | 204,079 | 20,407 | 0.76% |

Pre-registered hypotheses (`results_replication/hypotheses.json`):

| Hypothesis | Result |
|---|---|
| H1_rr previous-month cutoff misses > 5% in ≥ 2 of 3 months | **Not supported**: fill 0.95, 1.02, 1.06 |
| H2a_rr end-of-day top-k fills, no overflow | Supported (near-guaranteed by construction) |
| H2b_rr live adaptive cutoff + cap fills ≥ 90% (real arrivals) | **Not supported**: 0.92, 0.87, 0.79 (layer C 2.5th pct 0.87, 0.79, 0.77) |
| H3_rr model vs visitor-type rule | **Model better**: precision 3.0% vs 2.2%, +0.86 pp [0.77, 0.96] |
| H4_rr first-week forecast beats target | Supported, 2 of 3 |

Daily overload with real timestamps (point estimate, model):

| Month | Frozen cutoff: overflow / budget, days | Whole-month top 10%: overflow / budget, days | End-of-day top-k |
|---|---|---|---|
| Jul | 4.2%, 13 days | 7.1%, 18 days | 0 |
| Aug | 15.5%, 21 days | 13.8%, 21 days | 0 |
| Sep | 25.7%, 11 days | 20.0%, 11 days | 0 |

Ranking: model ROC-AUC 0.686–0.687, AP 0.053; rule ROC-AUC 0.641–0.648, AP 0.016.

## What changed in the conclusion
- The monthly capacity miss of a frozen cutoff is **dataset-dependent**: large on UCI, small on
  Retailrocket. The identity above explains why: it tracks the arrival mix.
- Daily overload from month-level control **replicates with real timestamps**.
- End-of-day top-k held daily capacity on both datasets. Live capped rules leave 8–21% idle with real arrivals.
- Whether a model beats a visitor-type rule depends on the arrival features: no on UCI, yes on Retailrocket.

## Limits
4.5 months of one more retailer; licence and mirror not checked against Kaggle; local time inferred;
day-block bootstrap keeps days intact but not dependence between days; the Retailrocket run was not
re-run end to end for byte identity (36 minutes); tests cover sessionisation, the weighted fit and the
decomposition identity on synthetic data.

## 3. Budget sensitivity: 1% (`sensitivity_budget_spec.json`, `results_replication_budget1/`)
Specified AFTER the 10% results (review point: 10% is large against a 0.8% purchase rate), committed in
`5d06ce6` before any 1% result was computed. Everything else identical. Both budgets are reported.

| Hypothesis | 10% | 1% |
|---|---|---|
| H1_rr frozen cutoff misses > 5% in ≥ 2 of 3 | Not supported (0.95, 1.02, 1.06) | **Supported** (0.89, 1.07, 1.00) |
| H2a_rr end-of-day top-k fills, no overflow | Supported | Supported |
| H2b_rr adaptive + cap fills ≥ 90% | Not supported | Not supported (0.88, 0.90, 0.85) |
| H3_rr model vs visitor-type rule | Model better, +0.86 pp [0.77, 0.96] | Model better, +12.5 pp [11.7, 13.2]; 14.6% vs 2.1% |
| H4_rr first-week forecast | Supported (2 of 3) | Not supported (1 of 3) |

Daily overflow / budget at 1%: frozen cutoff 4%, 18%, 12%; whole-month top-k 10%, 13%, 12%; end-of-day top-k 0.
Reading: whether a frozen cutoff misses its monthly budget on Retailrocket depends on the budget level;
the daily-overload finding and the end-of-day top-k result hold at both.
