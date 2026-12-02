# AI assistance record

Date: 11 November 2026. Tool: ChatGPT.
Assistance: topic refinement; source discovery; proposed experimental protocol; Python implementation;
Colab notebook; documentation; synthetic software checks.
Empirical UCI results: primary run and duplicate-removal sensitivity executed. Metrics and plots
were produced by code and independently checked against saved predictions. AI also drafted the
interpretation in FINDINGS.md. This does not make the package team-authored or meet the 20% limit.
Team-authored work at delivery: none recorded. Do not misrepresent this package as team-written.

The assignment specifies below 20% AI-generated text/code and an explicit declaration. This scaffold
is substantially AI-generated. It is not certified to meet that requirement. Rewording or cosmetic
code edits do not reliably establish a compliant percentage. Confirm what assistance is permitted,
and record genuine team implementation, decisions, validation, interpretation and writing.

Maintain columns Date / Person / Assistance / Independently completed work / Evidence / Final use.
Do not use paraphrasing or detector tricks to disguise AI assistance.

## 19 November 2026: Claude Code (Anthropic)
Assistance: repository audit against the AMLBT template; unpacked the delivery bundle into the repository;
added the `--dedup` command-line option to experiment.py; wrote extended_analysis.py (post-hoc ablation,
rule baselines, cutoff bootstrap, seed and tuning checks, recalibration, drift, permutation importance,
rolling cutoff, capacity curve, cost scenarios); wrote tests/; pinned the notebook install; drafted
EXTENDED_FINDINGS.md, README.md updates, VALIDATION.md addendum and the IEEE LaTeX draft in report/.
Verification performed by the tool: reran the primary and sensitivity pipelines and compared every
published CSV (max difference 1e-12); 12 automated tests pass.
Team-authored work in this session: none. The AI share of code and text increased in this session.
Later the same day: Claude Code wrote report/make_figures.py and replaced the report's seven single plots
with six multi-panel figures (16 panels), and added team names from the course team sheet to the author block.
Later the same day: at the user's request, Claude Code ran a humanizer editing pass over report/seasonsafe.tex
(plainer wording, no en/em dashes in prose; all numbers, citations and claims unchanged). This changes
phrasing only; it does not change who wrote the text or the AI share.

## 1 December 2026: Claude Code (Anthropic)
Requested by Yashwanth M: act on the second-review feedback without inventing results.
Assistance: wrote `revised_spec.json` and `PREREGISTRATION.md` (committed in 5b9c2b1 before any new result);
wrote `online_queue.py`, `frozen_spec_evaluation.py` and `tests/test_online.py`; added Fig. 4 to
`report/make_figures.py`; wrote `ONLINE_FINDINGS.md`, `RESPONSE_TO_REVIEW.md`; edited the README and the
paper (new Sections IV-E and V-G, Table III, abstract, discussion, conclusion, AI declaration; removed three
figures and one table to stay within six pages).
Verification by the tool: 11 new synthetic tests (including a no-look-ahead test for the online policies and a
hash check on the frozen spec); a Weekend string-to-boolean bug was found and fixed before results were
interpreted; both new analyses re-run and compared with the committed outputs; every number added to the
paper was checked against the CSVs.
Not done, because it cannot be done truthfully by the tool: institutional e-mails, the 20% AI-limit
compliance decision, a teammate's independent re-run, a test on genuinely new (post-December) data.
Team-authored work in this session: none. The AI share of code and text increased again.
Later on 1 December 2026: at the user's request Claude Code ran a mock evaluation against the second-review rubric
(`plans/README.md`) and a humanizer editing pass on `report/seasonsafe.tex`: rewrote the abstract (290 to 230 words),
the online-policy methods and results, discussion and conclusion; corrected a stale "up to a sixth" claim; stated
that H2 is near-guaranteed by construction; reordered Methodology. Numbers unchanged. Team-authored work: none.
Later on 1 December 2026: Claude Code froze `replication_spec.json` (commit e5378d4) before computing any Retailrocket
outcome; wrote `decomposition.py`, `replication_retailrocket.py`, `tests/test_replication.py`, Fig. 3 (`fH_replication.png`),
`REPLICATION_FINDINGS.md`; added the team's e-mail addresses (third completed by pattern, to be confirmed); rewrote the
abstract, methods, results, discussion and conclusion to include the new work and removed two figures to stay at six
pages; ran a final humanizer pass. Data came from a Hugging Face mirror of Retailrocket (hash recorded); the licence
could not be verified here. Team-authored work: none.
Later on 1 December 2026: Claude Code froze `sensitivity_budget_spec.json` (commit 5d06ce6) and ran the 1% Retailrocket
budget sensitivity; added Table IV and budget-dependent wording to the paper; wrote `verify_reproduction.py` for a
teammate's independent re-run (dry run found and documented a random-forest tie non-determinism in one post-hoc table);
added a commented template in Section VIII-A for the team's AI-limit outcome. The Kaggle licence check was blocked
in this environment. Team-authored work: none.
2 December 2026: Claude Code reorganised the repository (code to `src/`, documents to `docs/`, frozen specs to `specs/`,
all outputs under `results/<analysis>/`, Colab notebook to `notebooks/`, earlier report to `report/archive/`), updated
paths in code, tests and documents, wrote the new `README.md`, `docs/README.md` and `results/README.md`, and removed
the superseded `SeasonSafe_Complete.zip`. No result, specification or paper text was changed; the frozen-spec hash
tests still pass, `src/verify_reproduction.py` reproduced all six UCI analyses, and the figures rebuild identically.
Team-authored work: none.
