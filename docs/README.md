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
`../specs/`, outputs in `../results/<analysis>/`. The old-to-new translation table is at the bottom of this file.

## Full reproduction commands
Run from the repository root after `pip install -r requirements_verified.txt pytest`. Outputs go to git-ignored
`reproduced_*` folders; omitting `--output` overwrites the committed files in `results/`.

```bash
python src/experiment.py --csv results/primary/source_dataset.csv --output reproduced_results
python src/experiment.py --csv results/primary/source_dataset.csv --dedup --output reproduced_dedup
python src/extended_analysis.py --csv results/primary/source_dataset.csv --output reproduced_extended
python src/online_queue.py --csv results/primary/source_dataset.csv --output reproduced_queue
python src/frozen_spec_evaluation.py --csv results/primary/source_dataset.csv --output reproduced_frozen
python src/decomposition.py --csv results/primary/source_dataset.csv --output reproduced_decomposition
python report/make_figures.py
```

Retailrocket (downloads ~94 MB, SHA-256 checked, about 36 minutes; `--fraction 0.01` gives the 1% sensitivity):

```bash
python src/replication_retailrocket.py --output reproduced_replication
```

Approximate run times on 4 cores: primary 10 s, extended 1 min, queue 10 s, frozen-spec 3 min.
Paper: `cd report && pdflatex seasonsafe.tex` (twice). Word: `python report/make_docx.py` (needs pandoc).
`results/primary/source_dataset.csv` is the official UCI data as loaded and re-saved by pandas; the manifest's
`data_sha256` hashes the original download, so the two hashes differ. If `--csv` is omitted, `experiment.py`
downloads the data from UCI (https://archive.ics.uci.edu/dataset/468/online+shoppers+purchasing+intention+dataset).

## For the team
**Open tasks before submission:** see [`../TEAM_TODO.md`](../TEAM_TODO.md).

**Independent re-run.** After installing `requirements_verified.txt` and `pytest`, from the repository root:

```bash
python src/verify_reproduction.py --name "Your Name"
```

It re-runs every UCI analysis into a temporary folder, compares the outputs with the committed ones, runs the
tests and writes `docs/reproduction_report.md`. Add `--retailrocket` to include the second dataset (~36 min).
Commit the report and add one line to `VALIDATION.md`.

**Old file locations.** The paper's footnotes and the frozen JSON specs still use the original flat layout.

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
| `SeasonSafe_Complete.zip` (11 Nov bundle) | removed; still in git history (commit `0bd6d6c` and earlier) |
