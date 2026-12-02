# SeasonSafe: can a purchase-scoring policy survive a change in shopping patterns?

Course project, *Advanced Machine Learning for Business Transformation*, Goa Institute of Management.
Team 46, Section C: Garima Rohilla, Harleen Kaur, Yashwanth M.

## What to read
| Item | File |
|---|---|
| **The paper** (IEEE format) | [`report/seasonsafe.pdf`](report/seasonsafe.pdf) (also [Word](report/SeasonSafe_IEEE_Report.docx), [LaTeX](report/seasonsafe.tex)) |
| Earlier 11 Nov report | [`report/archive/`](report/archive/) |
| All supporting documents, in reading order | [`docs/README.md`](docs/README.md) |
| Self-assessment against the review rubric | [`docs/plans/README.md`](docs/plans/README.md) |
| How the authors used AI | [`docs/AI_USE_LOG.md`](docs/AI_USE_LOG.md) |

## The question and the answer
A score cutoff is set so that it selects 10% of October sessions for a limited-capacity action (for example
a sales call). Does it still select about 10% in November and December? Data: UCI Online Shoppers Purchasing
Intention, 12,330 sessions, CC BY 4.0.

- **Primary result (locked before the test months were scored):** no. The frozen cutoff selected 249 sessions
  against a budget of 299 in November (83% filled) and 182 against 172 in December (106%). Re-ranking each
  month to a top 10% fixes capacity by construction but gave no clear precision gain
  (November 32.8% vs 34.1%; December 23.3% vs 23.6%). Details: [`docs/FINDINGS.md`](docs/FINDINGS.md).
- **Post-hoc analyses qualify this.** The size and direction of the miss depend on an unseen-month encoding
  artefact and on cutoff estimation noise, and the model performs close to a "new visitors first" rule
  ([`docs/EXTENDED_FINDINGS.md`](docs/EXTENDED_FINDINGS.md)).
- **Second-review additions:** online capacity policies in simulated daily windows, a frozen-specification
  rolling-origin test, a covariate-shift explanation of workload drift, and a replication on a second
  retailer with real timestamps (Retailrocket). The monthly capacity miss did **not** replicate there
  (fill 0.95, 1.02, 1.06); daily overload with real timestamps did
  ([`docs/ONLINE_FINDINGS.md`](docs/ONLINE_FINDINGS.md), [`docs/REPLICATION_FINDINGS.md`](docs/REPLICATION_FINDINGS.md)).

## How to check the work
| Level | Time | Command (from this folder) |
|---|---|---|
| Automated tests (27, incl. hash checks that the frozen specs are unchanged) | ~20 s | `python -m pytest -q` |
| Primary run, compared with committed results | ~10 s | `python src/experiment.py --csv results/primary/source_dataset.csv --output reproduced_results` |
| All six UCI analyses, compared automatically | ~6 min | `python src/verify_reproduction.py --name "Your Name"` |
| Primary run in a browser, no install | — | open [`notebooks/SeasonSafe_Colab.ipynb`](notebooks/SeasonSafe_Colab.ipynb) in Google Colab |

Setup (Python 3.13 or 3.14):

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements_verified.txt pytest
```

Before quoting any number, read [`results/primary/INTERPRET_RESULTS.md`](results/primary/INTERPRET_RESULTS.md).
The remaining scripts and their exact commands are listed under [Full reproduction](#full-reproduction).

## Method integrity
- **Locked protocol:** model and cutoff were chosen on October only; no held-out outcome was used for model selection
  ([`docs/PROJECT_BRIEF.md`](docs/PROJECT_BRIEF.md), `results/primary/locked_decisions.json`).
- **Frozen specifications** in [`specs/`](specs/) were committed before their results existed
  (`5b9c2b1` for `revised_spec.json`, `e5378d4` for `replication_spec.json`); tests fail if either file changes.
- **Labelled status:** every analysis is marked pre-specified, post-hoc or frozen-spec backtest
  ([`results/README.md`](results/README.md)).
- **Independent recomputation:** [`docs/VALIDATION.md`](docs/VALIDATION.md).

## Limitations (stated in the paper)
- Arrival order inside each month is **simulated** for UCI (the CSV has no timestamps); the 10% budget is an
  assumption, not a measured staffing level.
- The six UCI test months were inspected before the frozen specification, so that analysis is a backtest, not
  a blind or live test. Retailrocket is the only data never inspected before its spec was frozen.
- The model is not clearly better than a simple visitor-type rule on UCI.
- Retailrocket licence is believed to be CC BY-NC-SA 4.0 but was not verified; the raw file (~94 MB) is not committed.
- AI assistance is substantial and declared in `docs/AI_USE_LOG.md`. The course caps AI-generated content below
  20%; this repository is not certified as compliant. Open items are listed in `docs/RESPONSE_TO_REVIEW.md`.

## Repository layout
```
README.md           this file
requirements*.txt   Python packages (requirements_verified.txt = exact versions of the published run)
report/             the paper, figure code, report/archive/ (earlier report)
docs/               findings, protocol, validation, AI-use log (index: docs/README.md)
specs/              frozen specifications (do not edit)
src/                all Python code, one script per analysis
results/            all outputs, one subfolder per analysis (index: results/README.md)
notebooks/          Colab version of the primary run
tests/              automated checks
```

## Full reproduction
Run from this folder. Outputs go to git-ignored `reproduced_*` folders; omitting `--output` overwrites the
committed files in `results/`.

```bash
python src/experiment.py --csv results/primary/source_dataset.csv --output reproduced_results
python src/experiment.py --csv results/primary/source_dataset.csv --dedup --output reproduced_dedup
python src/extended_analysis.py --csv results/primary/source_dataset.csv --output reproduced_extended
python src/online_queue.py --csv results/primary/source_dataset.csv --output reproduced_queue
python src/frozen_spec_evaluation.py --csv results/primary/source_dataset.csv --output reproduced_frozen
python src/decomposition.py --csv results/primary/source_dataset.csv --output reproduced_decomposition
python report/make_figures.py
```

Retailrocket replication (downloads ~94 MB, checks SHA-256, about 36 minutes):

```bash
python src/replication_retailrocket.py --output reproduced_replication
```

Paper: `cd report && pdflatex seasonsafe.tex` (twice). Word version: `python report/make_docx.py` (needs pandoc).
Approximate run times on 4 cores: primary 10 s, extended 1 min, queue 10 s, frozen-spec 3 min.
`results/primary/source_dataset.csv` is the official UCI data as loaded and re-saved by pandas; the manifest's
`data_sha256` hashes the original download, so the two hashes differ. If `--csv` is omitted, `experiment.py`
downloads the data from
[UCI](https://archive.ics.uci.edu/dataset/468/online+shoppers+purchasing+intention+dataset).
