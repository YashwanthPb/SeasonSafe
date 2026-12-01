# Frozen revised specification (frozen-v1, 1 December 2026)

Machine-readable version: `revised_spec.json`. This file and the JSON were committed to git **before** any
queue-simulation or rolling-origin outcome was computed; the commit timestamp is the evidence. Nothing in
them may change after results are seen. If a change is ever needed, it becomes `frozen-v2` with its own
commit, and both sets of results are reported.

## What this does and does not establish
- It responds to second-review actions 1 and 2: a feasible online capacity rule evaluated in simulated
  arrival windows, and a frozen revised specification evaluated on more periods with training and
  cutoff uncertainty propagated and the new-visitor rule kept as a matched baseline.
- It is **not a blind test**. All months Feb–Dec were inspected in the locked study and the post-hoc
  analyses, and the revisions (dropping Month and SpecialDay, online policies) were motivated by them.
  A genuinely new test needs sessions from after December. `frozen_spec_evaluation.py --new-period`
  applies this exact specification to such a file; no such data exists in this project.
- Arrival order inside a month is **simulated**. The CSV has no timestamps. Only the Weekend flag
  constrains which days a session can fall on.

## Specification (summary)
| Item | Frozen choice |
|---|---|
| Features | OperatingSystems, Browser, Region, TrafficType, VisitorType, Weekend (Month and SpecialDay dropped) |
| Model | Logistic regression, L2, C = 1, seed 161; one-hot on training rows only |
| Origins | Test Jul, Aug, Sep, Oct, Nov, Dec; cutoff month = previous available month (scores only); train = all earlier months |
| Capacity | B = floor(0.10 n); daily slots c_d spread B evenly over calendar days; no rollover |
| Primary policy | End-of-day top-k: each day, select that day's c_d highest scores |
| Live alternative | Adaptive cutoff + daily cap: previous-month cutoff on day 0, then the 10% quantile of this month's earlier scores; a session is accepted only if a slot is free today |
| References | Frozen previous-month cutoff (uncapped and daily-capped); offline whole-month top-k |
| Baseline | New visitors first, random within group, through the same policies, arrivals and samples |
| Uncertainty | A arrival order; B + cutoff-month bootstrap; C + training bootstrap and refit; D + test-month bootstrap. 200 replicates each |

## Hypotheses (decision rules fixed in advance)
- **H1** The frozen previous-month cutoff misses the monthly budget by more than 5% in at least 4 of 6 months (layer A median).
- **H2** The primary policy never exceeds daily capacity and fills at least 95% of B in all 6 months (layer C, 2.5th percentile).
- **H3** Two-sided: pooled precision, model minus rule, under the primary policy (layer D). A direction is claimed only if the 95% interval excludes 0.

## Post-hoc companion (declared here, also before computing)
`online_queue.py` runs the same online policies on the **locked** primary model (boosting, eight
arrival-context features, frozen October cutoff) for November and December, 500 simulated arrival
orders under the exchangeable scenario and the clustered-TrafficType stress scenario. It is post-hoc
with respect to the locked study and is labelled so in every output.
