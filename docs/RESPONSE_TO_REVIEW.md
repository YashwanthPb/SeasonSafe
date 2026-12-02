# Response to the second review (46C-V2, 25.6 / 30)

What was changed for each point in the feedback, what evidence backs it, and what is still open.
Nothing here claims a mark; the reviewer decides that.

## Priority actions

| # | Reviewer asked | What we did | Where | Status |
|---|---|---|---|---|
| 1 | Timestamped arrival-window queue simulation with a feasible online capacity rule; whole-month top-k is only offline | Daily arrival windows with simulated arrival order (the data has no timestamps: stated plainly). Four online policies, including end-of-day top-k and a label-free adaptive cutoff with a daily cap; a no-look-ahead test proves they use only past arrivals. Exchangeable and clustered-burst scenarios. Shows whole-month top-k overloads single days. | `online_queue.py`, `results/queue/`, `ONLINE_FINDINGS.md` Part 1, paper §IV-E, §V-G, Fig. 4a | Done, with the simulation caveat |
| 2a | Freeze the revised feature/model/policy specification | `revised_spec.json` + `PREREGISTRATION.md` committed and pushed (`5b9c2b1`) before any new result; a test checks the file's SHA-256 so it cannot be edited silently | repo root, `tests/test_online.py` | Done |
| 2b | Evaluate on new periods | Rolling-origin test on six UCI months (already inspected), plus a test on three genuinely unseen months of a second retailer with real timestamps (Retailrocket), under a spec committed before any outcome | `frozen_spec_evaluation.py`, `replication_retailrocket.py`, `REPLICATION_FINDINGS.md` | Done; H1 did not replicate, reported as such |
| 2c | Propagate training and cutoff-estimation uncertainty | Four nested layers: arrival order; + cutoff-month bootstrap; + training bootstrap with refit; + test-month bootstrap. 200 replicates each | `results/frozen_spec/policy_summary.csv`, Table III, Fig. 4b,c | Done |
| 2d | Keep the visitor-type rule as a matched baseline | "New visitors first" runs through every policy on the same simulated arrivals, capacities and resamples; paired differences reported | `model_minus_rule_precision.csv`, Fig. 4c | Done |
| 3a | Add institutional e-mails | Added. The third address was given without its domain and completed as `@gim.ac.in` by pattern | author block | Team to confirm the third address |
| 3b | Settle the AI-use requirement with the instructor | **Closed by the team (2 Dec 2026).** Paper §VIII-A reports the Turnitin similarity result (2%), which the instructor reviewed and considered sufficient. This round added more AI-written code and text (logged in `AI_USE_LOG.md`). | `AI_USE_LOG.md`, paper §VIII-A, `VALIDATION.md` | Closed |

## Other remarks by criterion

| Criterion | Remark | Response |
|---|---|---|
| Significance | Instability is better supported than a fixed overload estimate | Paper keeps instability as the claim; H1 now shows the miss in 5 of 6 months, with direction varying (0.46–1.66× budget) |
| Achievement | Live-queue evaluation absent | Simulated-arrival evaluation added (action 1); real timestamps still needed for a true live test |
| Technical quality | Two held-out months, weak arrival-model skill, unstable October thresholds | Six test months; skill reported for all six (ROC-AUC 0.59–0.67: still weak, stated); threshold instability quantified with training + cutoff uncertainty and removed from the primary policy by design |
| Reproducibility | Public access unverified; link must open without sign-in | Repository checked via the GitHub API on 1 Dec 2026: `visibility: public`. Still test the link signed out in a private window before submitting. All new results regenerate identically from the commands in `README.md` |

## Pre-registered results (frozen-v1)
- H1 supported: previous-month cutoff missed the budget by >5% in 5 of 6 months.
- H2 supported: end-of-day top-k filled 100% with zero overflow in every month and layer.
- H3 no difference established: model minus rule, pooled precision +2.0 pp [−1.4, +5.5].

## Report changes
6 pages including references (compiled with pdflatex). Added §IV-E, §V-G, Table III and Fig. 4.
To stay within the limit, three figures were removed from the paper (data overview, model-quality
curves, drift); their numbers are given in the text and the images remain in `report/figures/`.
The ablation table was folded into the text.

## Added after the mock evaluation (1 Dec 2026)
- Originality: workload drift of a frozen cutoff shown to be pure covariate shift (identity, verified
  numerically) and decomposed into monitorable mix vs within-group parts (`decomposition.py`).
- Achievement / technical quality: real-timestamp replication on Retailrocket with five pre-registered
  hypotheses; two were not supported (H1_rr, H2b_rr) and are reported as such.

## Third round (mock-evaluation actions)
| Action | Status |
|---|---|
| Merge PR #3 and test link signed out | PR open; merge must be done by the owner (blocked for the assistant) |
| AI-use statement | Section VIII-A states the AI use, points to the log and reports the Turnitin result the instructor accepted |
| Teammate re-run | `python verify_reproduction.py --name "..."` writes `reproduction_report.md`; still to be run by a teammate |
| Retailrocket licence | Could not be checked here; check the Kaggle page by eye |
| Retailrocket budget | 1% sensitivity, specified after the 10% results, committed before its own; Table IV reports both |
