# Software validation
Synthetic smoke test passed on 11 November 2026: all 9 model/feature pipelines trained;
27 diagnostic model-period rows produced; chronological partitions stayed separate;
unseen test category and missing training value handled; top-budget counts and score ties
checked; metric arithmetic checked; CSV/JSON exports and 3 plots generated.
Notebook format and Python syntax checked. This does not test the UCI download or establish
actual UCI performance. Real-data end-to-end run remains pending because DNS/download failed.
Synthetic fixtures/results are excluded from this deliverable. No real-data metrics are claimed.

## Official-data validation completed subsequently
Official-data primary experiment and pre-specified duplicate sensitivity both completed.
Verified 12,330 rows, 1,908 purchases, 4,725 unique held-out row IDs, and month boundaries.
Recomputed frozen-cutoff selection counts, buyer counts, precision, budget, and predicted
buyer totals independently from exported probabilities for November and December.
Inspected charts and checked notebook syntax/format. Synthetic results remain excluded.

## Reproduction and automated checks (19 November 2026)
Environment: Python 3.13.18, numpy 2.5.1, pandas 3.0.5, scikit-learn 1.9.0, matplotlib 3.11.1.
`experiment.py` re-run on results/primary/source_dataset.csv reproduced every primary CSV (max absolute
difference 3.6e-12); `--dedup` reproduced results/sensitivity_deduplicated/ (max 3.4e-12).
`python -m pytest -q`: 12 passed. The tests cover top-k selection with ties, capacity arithmetic,
chronological partitions, schema/boolean/month validation, the unseen-Month encoding property, a quick
synthetic end-to-end run, the --dedup CLI, a quick extended run, notebook-script code identity, pinned
notebook versions, and recomputation of the Nov/Dec headline counts from results/primary/test_predictions.csv.

## Online policies and frozen specification (1 December 2026)
Same environment as above (Python 3.13.18, pinned packages). `tests/test_online.py` adds 11 checks: frozen-spec
hash, excluded features, daily-capacity arithmetic, weekend-day and burst placement, Weekend string parsing
(regression for a bug found before interpretation), daily caps never exceeded, end-of-day top-k fills the budget,
no-look-ahead (changing later days' scores leaves earlier decisions unchanged), and quick runs of both scripts and
the `--new-period` entry point. `online_queue.py` checks that its refitted cutoff equals the locked one.

## Decomposition and Retailrocket replication (1 December 2026)
`tests/test_replication.py` (4 checks): replication spec hash; shift-share sums exactly and has a zero within-group
term on full cells (synthetic); sessionisation with 30-minute gaps, 14-day history and burn-in on hand-built events;
weighted cell-level logistic fit equals the row-level fit. On real data the full-cell within term was 0 in all 11
month comparisons. The Retailrocket run (36 min) was executed once; it was not repeated for byte identity.

## Re-run checker and a known difference (1 December 2026)
`verify_reproduction.py` re-runs all UCI analyses and compares them with the committed outputs. Dry run by Claude Code
(not a teammate; does not count as the independent re-run): primary, duplicate sensitivity, online queue, frozen spec
and decomposition matched (max difference 3.6e-12); 27 tests passed. One known, explained difference: in
`results/extended/ablation_month_specialday.csv`, five random-forest rows changed `fixed_selected` (e.g. 0 vs 419 for
"VisitorType only"). The random forest predicts in parallel (n_jobs=-1), so scores can differ in the last bit between
runs; with only a few tied score values, that bit decides whether a whole tied group clears the cutoff. AP is identical,
and no number in the paper or the findings files uses these rows. The checker excludes them and says so.

## Similarity check (Turnitin)
Transcribed from a screenshot of the Turnitin Integrity report viewer supplied by Yashwanth M. The screenshot itself is
not committed (it shows unrelated browser tabs and bookmarks). Report date and the commit of the paper that was
uploaded are not recorded in the screenshot.

| Item | Value |
|---|---|
| Submitted by / file | Yashwanth M / `seasonsafe (3)` |
| Submission ID | `trn:oid:::29674:160551210` |
| Document size | 6 pages, 5,228 words |
| **Overall similarity** | **2%** (grade shown as "--", not yet set) |
| Matches | 8 against Turnitin's database: 4 "Not Cited or Quoted" (1%), 4 "Missing Quotations" (1%), 0 "Missing Citation", 0 "Cited and Quoted" |
| Sources visible | github.com (1 block, 17 words, <1%: the repository link in the author block); Goa Institute of Management student papers, 2025-12-01 (1 block, 10 words, <1%); a second student-paper source |
| Highlighted text visible on page 1 | author block: "Goa Institute of Management", "Student IDs:", "Big Data Analytics" |

This is a **text-similarity** check. It says nothing about how much of the text is AI-written, so it does not settle the
course's 20% AI limit (see `docs/AI_USE_LOG.md` and `TEAM_TODO.md`, task 3). Only the first match groups were visible; the
remaining sources were not read.
