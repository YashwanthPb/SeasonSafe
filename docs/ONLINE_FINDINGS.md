# SeasonSafe: online capacity control and frozen re-specification

Added 1 December 2026 in response to the second review (actions 1 and 2). Specification:
`revised_spec.json` / `PREREGISTRATION.md`, committed in `5b9c2b1` **before** any result below existed.
Code: `online_queue.py`, `frozen_spec_evaluation.py`. Outputs: `results/queue/`, `results/frozen_spec/`.

## Read this first
- **Arrival order is simulated.** The UCI CSV has no timestamps. Sessions are placed on simulated days
  (weekend sessions on weekend days, others on weekdays, uniform times). A clustered stress scenario
  puts each TrafficType in a random 10-day burst. Real intraday peaks could be sharper.
- **Not a blind test.** All months were inspected before; the revisions were motivated by the post-hoc
  analyses. The frozen spec is evaluated by rolling origin on six months. A genuinely new test needs
  sessions from after December: `python frozen_spec_evaluation.py --new-period FILE --days N`.
- The 10% budget and daily capacity spread evenly over calendar days are assumptions, not measured staffing.
- One implementation bug (Weekend stored as the strings '0'/'1' was read as all-True) was found and
  fixed before any result was interpreted; regression tests were added. The specification was not changed.

## Part 1. Locked model, November and December (post-hoc; 500 simulated orders each)
Exchangeable arrivals, median over replicates (`results/queue/queue_summary.csv`):

| Month | Policy | Online? | Fill (sel./B) | Daily overflow sessions (days) | Idle slots | Precision |
|---|---|---|---:|---|---:|---:|
| Nov | Frozen Oct cutoff, uncapped | yes | 0.83 | 14 (6 days) | 64 | 34.1% |
| Nov | Whole-month top 10% | **no** | 1.00 | 38 (12 days) | 38 | 32.8% |
| Nov | End-of-day top-k | yes | 1.00 | 0 | 0 | 32.4% |
| Nov | Adaptive cutoff + daily cap | yes | 0.87 [0.80, 0.92] | 0 | 38.5 | 32.7% |
| Nov | Frozen cutoff + daily cap | yes | 0.79 | 0 | 64 | 34.2% |
| Dec | Frozen Oct cutoff, uncapped | yes | 1.06 | 37 (14 days; peak 2.2× capacity) | 27 | 23.6% |
| Dec | Whole-month top 10% | **no** | 1.00 | 30 (12 days) | 30 | 23.3% |
| Dec | End-of-day top-k | yes | 1.00 | 0 | 0 | 23.8% |
| Dec | Adaptive cutoff + daily cap | yes | 0.83 [0.77, 0.89] | 0 | 29 | 23.4% |
| Dec | Frozen cutoff + daily cap | yes | 0.84 | 0 | 27 | 23.5% |

- A monthly total hides daily overload: even the offline whole-month top 10% overloads single days.
- Clustered stress: end-of-day top-k fills 0.90 (Nov) and 0.87 (Dec) because burst-free days waste slots
  (no rollover); live capped rules fill only 0.48–0.58.
- Model minus new-visitor rule, end-of-day top-k: +2.0 pp Nov [−1.9, +5.7], +2.3 pp Dec [−3.5, +7.0]
  (arrival-order variation only).

## Part 2. Frozen specification frozen-v1, rolling origin Jul–Dec
Logistic regression on six arrival features (no Month, no SpecialDay); cutoff from the previous month's
scores; four uncertainty layers × 200 replicates (`results/frozen_spec/`).

Pre-registered hypotheses (`hypotheses.json`):
- **H1 supported.** Previous-month cutoff missed the budget by >5% in 5 of 6 months (median fill
  Jul 1.16, Aug 1.02, Sep 1.66, Oct 1.11, Nov 0.46, Dec 1.62, layer A).
- **H2 supported.** End-of-day top-k: fill 1.00 and zero overflow in every month and every layer.
- **H3 no difference established.** Pooled precision model 28.4% vs rule 26.3%; difference +2.0 pp,
  95% interval [−1.4, +5.5]; model ahead in 87% of replicates.

| Test month | B | Prev.-month cutoff fill (layer C) | Adaptive + cap fill (layer C) | End-of-day top-k precision model / rule (layer D) |
|---|---:|---|---|---|
| Jul | 43 | 1.12 [0.70, 1.54] | 0.63 [0.49, 0.77] | 20.9 / 18.6% |
| Aug | 43 | 1.16 [0.77, 1.54] | 0.63 [0.49, 0.79] | 32.6 / 27.9% |
| Sep | 44 | 1.52 [1.00, 2.05] | 0.64 [0.50, 0.80] | 25.0 / 27.3% |
| Oct | 54 | 1.08 [0.57, 1.74] | 0.65 [0.52, 0.78] | 24.1 / 23.1% |
| Nov | 299 | 0.55 [0.31, 0.88] | 0.84 [0.76, 0.91] | 33.1 / 30.8% |
| Dec | 172 | 1.55 [1.19, 1.76] | 0.84 [0.77, 0.91] | 22.7 / 21.5% |

Other points:
- Arrival-model skill stays weak in all six months: ROC-AUC 0.586–0.668, AP 0.213–0.319
  (rule ROC-AUC 0.487–0.609) (`ranking_metrics.csv`).
- Adding cutoff and training resampling widens the frozen cutoff's range (e.g. Oct from a point 1.11
  to [0.57, 1.74]) but leaves end-of-day top-k unchanged, because it uses no cutoff.
- Whole-month top-k still overflowed single days by a median 15–46 sessions on 9–12 days (layer C).
- Live capped rules never overflow but leave slots idle: the adaptive rule 16% (Nov, Dec) to 35–37% (Jul–Oct);
  the capped frozen cutoff 4% (Dec) to 47% (Nov) (layer C medians).

## What this changes in the conclusion
The workload claim is now tested with feasible online rules, on six months, with training, cutoff,
arrival and sampling uncertainty: frozen or rolled cutoffs do not hold a workload; a per-window top-k
does, in this simulation. The arrival-context model still does not beat "new visitors first" at a
level this data can establish.
