# SeasonSafe

**Can an e-commerce purchase-scoring policy survive a change in shopping patterns?**
This project audits whether a purchase-score cutoff that selects 10% of October sessions still holds a
10% workload in November and December. It uses the UCI Online Shoppers Purchasing Intention dataset
(12,330 sessions, CC BY 4.0). Course project for Advanced Machine Learning for Business Transformation,
Goa Institute of Management. Team 46 (Section C): Garima Rohilla, Harleen Kaur, Yashwanth M.

## Where do I start?

| I want to… | Go to |
|---|---|
| **Read the result** (no coding) | [`report/seasonsafe.pdf`](report/seasonsafe.pdf), then [`docs/FINDINGS.md`](docs/FINDINGS.md) |
| **Follow the whole story in order** | [`docs/README.md`](docs/README.md) (reading order of all documents) |
| **Re-run the numbers** | [Reproduce](#reproduce) below, or open [`notebooks/SeasonSafe_Colab.ipynb`](notebooks/SeasonSafe_Colab.ipynb) in Google Colab (primary run only) |
| **Check a number before quoting it** | [`results/primary/INTERPRET_RESULTS.md`](results/primary/INTERPRET_RESULTS.md) |

## Folder map

```
README.md              this file
requirements*.txt      Python packages (requirements_verified.txt = exact versions of the published run)
docs/                  all written material: findings, protocol, validation, AI-use log (index: docs/README.md)
specs/                 FROZEN specifications, committed before their results existed. Do not edit.
src/                   all Python code (one script per analysis)
notebooks/             Colab version of the primary run
results/               every output, one subfolder per analysis (index: results/README.md)
report/                the paper (LaTeX, PDF, Word), figure code, and report/archive/ (earlier 11 Nov report)
tests/                 automated checks
```

| Script in `src/` | What it does | Writes to |
|---|---|---|
| `experiment.py` | Locked primary pipeline; `--dedup` runs the duplicate-removal sensitivity | `results/primary/`, `results/sensitivity_deduplicated/` |
| `extended_analysis.py` | Post-hoc analyses (ablation, rule baselines, cutoff uncertainty, drift …) | `results/extended/` |
| `online_queue.py` | Online policies in simulated daily arrival windows | `results/queue/` |
| `frozen_spec_evaluation.py` | Frozen revised spec, rolling origin Jul–Dec; `--new-period` for later data | `results/frozen_spec/` |
| `decomposition.py` | Shift-share split of the frozen cutoff's workload change | `results/decomposition/` |
| `replication_retailrocket.py` | Frozen policy test on Retailrocket (real timestamps) | `results/replication/` |
| `verify_reproduction.py` | Teammate's independent re-run and comparison | `docs/reproduction_report.md` |

## Reproduce
Python 3.13 or 3.14. Run every command from the repository root (the folder containing this file).
Exact versions used for the published run: `requirements_verified.txt`.

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements_verified.txt pytest
```

Outputs below go to new `reproduced_*` folders (git-ignored), so the committed results are never overwritten.

```bash
python src/experiment.py --csv results/primary/source_dataset.csv --output reproduced_results
python src/experiment.py --csv results/primary/source_dataset.csv --dedup --output reproduced_dedup
python src/extended_analysis.py --csv results/primary/source_dataset.csv --output reproduced_extended
python src/online_queue.py --csv results/primary/source_dataset.csv --output reproduced_queue
python src/frozen_spec_evaluation.py --csv results/primary/source_dataset.csv --output reproduced_frozen
python src/decomposition.py --csv results/primary/source_dataset.csv --output reproduced_decomposition
```

Slow, downloads data (~94 MB, SHA-256 checked, about 36 minutes):

```bash
python src/replication_retailrocket.py --output reproduced_replication
```

Rebuild the figures and run the tests:

```bash
python report/make_figures.py
python -m pytest -q
```

Without `--output`, the scripts write straight into `results/…` and overwrite the committed files.

Expected: the selected model is `hist_boost` in both runs; the reproduced CSVs match `results/primary/` and
`results/sensitivity_deduplicated/` to floating-point precision (verified 19 Nov 2026, Python 3.13). The primary
run takes about 10 s, the extended run about 1 min, the queue simulation about 10 s and the frozen-spec
evaluation about 3 min (4 cores). The queue and frozen-spec outputs reproduce byte-identically (checked 1 Dec 2026).
Report: `cd report && pdflatex seasonsafe.tex` (twice); Word: `python report/make_docx.py` (needs pandoc).

Data: if `--csv` is omitted, `experiment.py` downloads the official ZIP from UCI. If that fails, download it from
https://archive.ics.uci.edu/dataset/468/online+shoppers+purchasing+intention+dataset and pass the
extracted `online_shoppers_intention.csv`. `results/primary/source_dataset.csv` is the official data as loaded
and re-saved by pandas, so its file hash differs from the manifest's `data_sha256`, which hashes the
original downloaded bytes.

Colab: open `notebooks/SeasonSafe_Colab.ipynb` and run the cells in order. It installs the pinned versions and
repeats the primary run only. When rechecking saved probabilities against a cutoff, load
`test_predictions.csv` with `pandas.read_csv(path, float_precision='round_trip')`.

## Independent re-run (for a teammate)
On your own machine, after installing `requirements_verified.txt` and `pytest`:

```bash
python src/verify_reproduction.py --name "Your Name"
```

It re-runs every UCI analysis into a temporary folder, compares the outputs with the committed ones, runs
the tests and writes `docs/reproduction_report.md`. Add `--retailrocket` to include the second dataset
(~36 min). Commit the report and add one line to `docs/VALIDATION.md`.

## Status and honesty notes
- Primary and sensitivity runs: complete, independently recomputed (`docs/VALIDATION.md`, `tests/`).
- Extended analyses: complete, explicitly post-hoc. They show that the size and direction of the capacity
  error depend on an unseen-Month encoding artefact and on cutoff estimation noise, and that the model
  is close to a "new visitors first" rule. Present both layers.
- Online/frozen-spec analyses: arrival order is simulated (no timestamps exist) and the six test months were
  already inspected, so this is a frozen-specification backtest, not a blind or live test.
- Retailrocket: downloaded from a Hugging Face mirror (hash in `specs/replication_spec.json`); licence believed
  CC BY-NC-SA 4.0 but not verified here; the raw file is not committed. Local time (UTC+3) is inferred.
- AI assistance is substantial and declared in `docs/AI_USE_LOG.md`. The course caps AI-generated content
  below 20%; this repository is not certified as compliant.
- Do not upload private company data into this public-data workflow.

## File locations changed (restructure)
Older documents, the paper's footnotes and the frozen JSON specs still use the original flat layout. Translate as follows:

| Old | New |
|---|---|
| `results/*` (primary outputs) | `results/primary/*` |
| `results_extended/`, `results_queue/`, `results_frozen_spec/`, `results_decomposition/`, `results_replication/`, `results_replication_budget1/` | `results/extended/`, `results/queue/`, `results/frozen_spec/`, `results/decomposition/`, `results/replication/`, `results/replication_budget1/` |
| `sensitivity_deduplicated/` | `results/sensitivity_deduplicated/` |
| `*.py` in the root | `src/*.py` |
| `revised_spec.json`, `replication_spec.json`, `sensitivity_budget_spec.json` | `specs/…` |
| `*_FINDINGS.md`, `PROJECT_BRIEF.md`, `PREREGISTRATION.md`, `VALIDATION.md`, `SOURCES.md`, `AI_USE_LOG.md`, `TEAM_WORKSHEET.md`, `RESPONSE_TO_REVIEW.md`, `SENSITIVITY.md`, `FEATURES.csv`, `plans/` | `docs/…` |
| `SeasonSafe_Colab.ipynb` | `notebooks/SeasonSafe_Colab.ipynb` |
| `SeasonSafe_Project_Report.pdf/.docx` | `report/archive/…` |
| `SeasonSafe_Complete.zip` (11 Nov bundle) | removed; it is still in git history (commit `0bd6d6c` and earlier) |
