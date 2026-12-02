# SeasonSafe: can a purchase-scoring policy survive a change in shopping patterns?

Course project, *Advanced Machine Learning for Business Transformation*, Goa Institute of Management.
Team 46, Section C: Garima Rohilla, Harleen Kaur, Yashwanth M.

## 1. Summary
A purchase-score cutoff is set so that it selects 10% of October sessions for a limited-capacity action.
The project tests whether that frozen cutoff still selects about 10% in later months, whether re-ranking each
month's sessions to a top 10% helps, and why the workload drifts. Data: UCI Online Shoppers Purchasing Intention
(12,330 sessions, 1,908 purchases, CC BY 4.0), plus Retailrocket (real timestamps) as a second dataset.

**Deliverable:** [`report/seasonsafe.pdf`](report/seasonsafe.pdf) (IEEE format; [Word](report/SeasonSafe_IEEE_Report.docx),
[LaTeX source](report/seasonsafe.tex)). Everything else supports it.

## 2. Claims register
Every claim below can be checked against the named file. "Status" says when the analysis was specified relative
to seeing its results. Numbers are copied from the cited files.

| ID | Claim | Status | Evidence |
|---|---|---|---|
| C1 | Frozen October cutoff under-fills November (249 selected, budget 299) and over-fills December (182, budget 172) | Pre-specified, locked | `results/primary/policy_comparison.csv` (`period`, `policy=fixed_october_cutoff`, `fraction=0.1`); `docs/FINDINGS.md` |
| C2 | Monthly top-10% re-ranking meets capacity by construction but gives no clear precision gain (Nov 32.8% vs 34.1%; Dec 23.3% vs 23.6%) | Pre-specified, locked | same file, `policy=batch_top_budget`, column `precision`; `results/primary/policy_precision_difference_intervals.csv` |
| C3 | Selected model is `hist_boost` (October AP 0.2502 vs logistic regression 0.2488); duplicate-row removal does not change the selection | Pre-specified | `results/primary/locked_decisions.json`; `results/sensitivity_deduplicated/`; `docs/SENSITIVITY.md` |
| C4 | The size and direction of the C1 miss depend on an unseen-month encoding artefact and on cutoff estimation noise; the model is close to a "new visitors first" rule | **Post-hoc** | `results/extended/ablation_month_specialday.csv`, `cutoff_uncertainty.csv`, `rule_baselines.csv`; `docs/EXTENDED_FINDINGS.md` |
| C5 | On UCI (simulated arrival order), the frozen previous-month cutoff misses the monthly budget by more than 5% in 5 of 6 months (H1 supported); end-of-day top-k never overflows (H2 supported, near-true by construction); model vs visitor-type rule: no difference established (H3) | Frozen spec, months previously inspected (backtest, not blind) | `results/frozen_spec/hypotheses.json`; `specs/revised_spec.json`; `docs/ONLINE_FINDINGS.md` |
| C6 | Workload drift of a frozen cutoff is covariate shift: it depends only on the arrival mix, not on purchase outcomes; a shift-share decomposition splits it into components | Identity; UCI decomposition post-hoc | `results/decomposition/uci_shift_share.csv`; `results/replication/shift_share.csv`; `docs/REPLICATION_FINDINGS.md` §1 |
| C7 | Retailrocket, 10% budget: the monthly miss does **not** replicate (H1_rr not supported; fill 0.95, 1.02, 1.06); live capped rules leave capacity idle (H2b_rr not supported); the model beats the visitor-type rule (H3_rr, precision 3.0% vs 2.2%) | Frozen before any outcome was computed | `results/replication/hypotheses.json`; `specs/replication_spec.json` |
| C8 | Retailrocket, 1% budget: the monthly miss **does** appear (H1_rr supported, 2 of 3 months); first-week forecast not better (H4_rr not supported) | Specified after the 10% results, committed before its own | `results/replication_budget1/hypotheses.json`; `specs/sensitivity_budget_spec.json` |
| C9 | Daily overload under month-level control replicates with real timestamps | Frozen spec | `results/replication/policy_summary.csv` (`policy`, `overflow_sessions_*`, `overflow_days_*`); `docs/REPLICATION_FINDINGS.md` §2 |

Status vocabulary used throughout: *pre-specified* (written before the test months were scored),
*frozen spec* (committed to git before its results existed; commit hashes in section 4), *post-hoc* (designed
after results were seen; every CSV in `results/extended/` has an `analysis_status` column).

## 3. Verification
Setup (Python 3.13 or 3.14), run from the repository root:

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements_verified.txt pytest
```

| Check | Command | Expected | Time |
|---|---|---|---|
| Software and integrity tests | `python -m pytest -q` | `27 passed` (includes SHA-256 checks that both frozen specs are unchanged, and a recomputation of the published C1 counts from `results/primary/test_predictions.csv`) | ~20 s |
| Primary run | `python src/experiment.py --csv results/primary/source_dataset.csv --output reproduced_results` | CSVs match `results/primary/` to floating-point precision; selected model `hist_boost` | ~10 s |
| All six UCI analyses, auto-compared | `python src/verify_reproduction.py --name "Your Name"` | six lines reading `MATCH`, then `docs/reproduction_report.md` is written | ~6 min |
| Retailrocket replication | `python src/replication_retailrocket.py --output reproduced_replication` | downloads ~94 MB, checks SHA-256; matches `results/replication/` | ~36 min |

Last verified here: tests 27 passed; `verify_reproduction.py` reported MATCH for all six UCI analyses
(max abs difference 3.6e-12) after the folder reorganisation. The Retailrocket replication was not re-run
after the reorganisation.

Further commands (extended, queue, frozen-spec, decomposition, figures) and expected run times are in
[`docs/README.md`](docs/README.md) and in the header of each script. Without `--output`, scripts overwrite the
committed files in `results/`. Colab version of the primary run only: `notebooks/SeasonSafe_Colab.ipynb`.

## 4. Method integrity
- Model and cutoff were chosen on October only; no held-out outcome was used for model selection
  (`docs/PROJECT_BRIEF.md`, `results/primary/locked_decisions.json`).
- Frozen specifications are in `specs/`: `revised_spec.json` (commit `5b9c2b1`), `replication_spec.json`
  (commit `e5378d4`), `sensitivity_budget_spec.json` (commit `5d06ce6`). Check with `git log --follow -- specs/<file>` and the hash tests in `tests/test_online.py` and `tests/test_replication.py`.
- Independent recomputation record: `docs/VALIDATION.md`. A teammate re-run has **not** yet been done.
- Turnitin text-similarity check: 2% overall (6 pages, 5,228 words); details and what it does not cover in `docs/VALIDATION.md`.

## 5. Limitations
- UCI has no timestamps: arrival order within a month is simulated; the 10% budget is an assumption, not measured staffing.
- The six UCI test months were inspected before the frozen specification, so the C5 analysis is a backtest, not a blind or live test.
- On UCI the model is not clearly better than a simple visitor-type rule (C4, C5).
- Retailrocket results depend on the budget fraction (C7 vs C8); local time (UTC+3) is inferred; the licence is believed to
  be CC BY-NC-SA 4.0 but was not verified; the raw file is not committed.
- The paper's footnotes and the frozen JSON specs still use the pre-reorganisation file paths (the old-to-new map is in `docs/README.md`).
- AI assistance is substantial and declared in `docs/AI_USE_LOG.md`. The course caps AI-generated content below 20%;
  this repository is not certified as compliant. Other open items: `docs/RESPONSE_TO_REVIEW.md`.

## 6. Layout
```
README.md           this file
TEAM_TODO.md        open tasks for the three team members (not part of the analysis)
requirements*.txt   packages (requirements_verified.txt = exact versions of the published run)
report/             the paper, figure code, report/archive/ (earlier 11 Nov report)
docs/               findings, protocol, validation, AI-use log (index: docs/README.md)
specs/              frozen specifications (do not edit)
src/                Python code, one script per analysis
results/            outputs, one subfolder per analysis (index: results/README.md)
notebooks/          Colab version of the primary run
tests/              automated checks
```
Before quoting any number, read `results/primary/INTERPRET_RESULTS.md`.
