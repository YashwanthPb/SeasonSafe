# Mock evaluation against the AMLBT second-review rubric (1 Dec 2026)

Written against commit d873837 by Claude Code acting as the evaluator, using the same method as the
second review (criterion marks, evidence, priority actions). This is a self-assessment, NOT the course's
mark. Code was audited read-only; the report fixes listed as "applied" were made in the humanizer pass
that followed.

## Findings

| # | Finding | Criterion | Evidence | Status |
|---|---|---|---|---|
| 1 | H2 (end-of-day top-k fills the budget) is close to true by construction: each simulated day has ~14+ sessions and at most 2 slots | Technical quality, Significance | `report/seasonsafe.tex` (H2 sentence); `results/frozen_spec/origins.csv` | Applied: paper now says so and points to the burst scenario as the harder test |
| 2 | H1 quoted with layer-A medians (0.46–1.66) beside Table III layer-C values (Nov 0.55) without saying which layer | Writing | H1 sentence vs Table III | Applied |
| 3 | Discussion said the cutoff "missed by up to a sixth of the budget"; the six-month test shows 0.46–1.66× | Significance | Discussion, first paragraph | Applied |
| 4 | Table I "Ours" row and contribution paragraph described only the Nov/Dec monthly design | Originality | Related Work | Applied |
| 5 | Frozen-spec method came before the post-hoc checks that motivated it | Writing | Methodology order | Applied: moved after post-hoc, split into two subsections |
| 6 | Abstract 290 words, list-like | Writing | Abstract | Applied: 230 words |
| 7 | "…; and (v) …; and (vi)"; conclusion repeated the new-visitor point | Writing | Scope, Conclusion | Applied |
| 8 | Institutional e-mails absent | Writing | Author block | OPEN: team |
| 9 | 20% AI-limit compliance unresolved; AI share increased again | Writing | AI declaration, `AI_USE_LOG.md` | OPEN: team and instructor |
| 10 | No independent re-run by a teammate | Reproducibility | `VALIDATION.md` | OPEN: team |
| 11 | No genuinely new period; burst scenario not run under the frozen spec | Achievement, Technical quality | `PREREGISTRATION.md` | OPEN: needs post-December data; burst run under frozen spec would be post-hoc |

No code defects found: new outputs reproduce byte-identically and `python -m pytest -q` passes 23 tests.
Considered and rejected: "PSI floor inflates values" (already disclosed in text); "Colab notebook lacks
the new analyses" (README states it repeats the primary run only; low value).

## Estimated marks (self-assessment, not a prediction of the course mark)

| Criterion | Max | V2 mark | Estimate now | What still holds it back |
|---|---:|---:|---:|---|
| Relevance | 4 | 3.8 | 3.9 | Budget is an assumption, not a stakeholder figure |
| Significance | 4 | 3.3 | 3.6 | Simulated arrivals; model no better than a rule |
| Originality | 6 | 4.6 | 4.9–5.1 | Applied audit, no new method |
| Achievement | 4 | 3.6 | 3.8 | No real timestamps or new data |
| Writing | 4 | 3.2 | 3.3–3.5 | E-mails and AI compliance (findings 8, 9) |
| Reproducibility | 4 | 3.6 | 3.8 | Teammate re-run; signed-out link test |
| Technical quality | 4 | 3.5 | 3.7 | Same as Achievement; H2 near-tautological |
| **Total** | 30 | 25.6 | **≈27–27.6** | |

30/30 is not reachable from the current data honestly: findings 8–11 need the team, the instructor or
new data.

## Update after the second round (1 Dec 2026, later)
- Finding 8 (e-mails): added; third address completed by pattern, team to confirm.
- Finding 11 (no new period): partly closed. Retailrocket gives three months never inspected before a frozen
  spec was committed, with real timestamps. H1 did not replicate there; the paper reports it.
- New originality element: covariate-shift identity and shift-share decomposition of workload drift.
- Still open: AI-limit compliance (team, handled manually), teammate re-run, Kaggle licence check by eye,
  confirmation of the third e-mail.
