# Team to-do list (before submission)

The code, results and paper are finished. These are the things only **you three** can do. Each step is written so
you can follow it without knowing the code. Tick the box when done and write your name next to it.

| # | Task | Time | Done by |
|---|---|---|---|
| 1 | [Check your e-mail address in the paper](#1-check-your-e-mail-address-in-the-paper) | 2 min | ☐ ______ |
| 2 | [Check the AI-use declaration is true](#2-check-the-ai-use-declaration-is-true) | 10 min | ☐ ______ |
| 3 | [Do the AI-limit (20%) process and record what happened](#3-ai-limit-20-process) | depends on the course | ☐ ______ |
| 4 | [Re-run the project on your own computer](#4-re-run-the-project-on-your-own-computer) | ~20 min | ☐ ______ |
| 5 | [Check the Retailrocket licence](#5-check-the-retailrocket-licence) | 5 min | ☐ ______ |
| 6 | [Open the GitHub link signed out](#6-open-the-github-link-signed-out) | 3 min | ☐ ______ |
| 7 | [Fill in the team worksheet](#7-fill-in-the-team-worksheet) | 20 min | ☐ ______ |

**Rule for every step:** write only what really happened. Do not invent interviews, results, percentages or
contributions. If something did not happen, write "not done".

**Whoever edits the paper:** after any change to `report/seasonsafe.tex`, the PDF and the Word file must be rebuilt
(see [Rebuilding the paper](#rebuilding-the-paper)). If you are not comfortable doing that, send the new wording to
Yashwanth, who can ask Claude Code to do it.

---

## 1. Check your e-mail address in the paper
The third e-mail address was given without its domain, so it was completed as `@gim.ac.in` by pattern. It may be wrong.

1. Open `report/seasonsafe.pdf` and look at the author block on page 1.
2. It lists `garima.rohilla2026b`, `harleen.kaur2026b`, `yashwanth.m2026b`, all `@gim.ac.in`.
3. Each of you: is **your** address spelled exactly right?
4. If not, send the correct address to Yashwanth. It is changed in `report/seasonsafe.tex` (line starting
   `\{garima.rohilla2026b`) and in `report/make_docx.py` (same pattern), then the paper is rebuilt.

## 2. Check the AI-use declaration is true
The course allows less than 20% AI-generated content. The project was built with a lot of AI help, and the
declaration must say exactly what happened.

1. Each of you open `docs/AI_USE_LOG.md` and read all of it (about 5 minutes).
2. The log currently says **"Team-authored work: none"** for every entry. If any of you wrote, rewrote, checked or ran
   anything yourselves, that must be added.
3. For each thing you did, send Yashwanth one line: *who, what, when* (for example "Harleen read Sections I to V
   and checked every number against the CSV files, 3 Dec").
4. Anything in the log that is wrong or missing, say so now.

## 3. AI-limit (20%) process
The paper says the team has **not** established that it is below the 20% limit.

1. Follow whatever process your course or instructor requires (ask the instructor if unsure).
2. Write down what you did, who did it, on what date, and what the instructor or process said.
3. Open `report/seasonsafe.tex`, find section "AI Use Declaration" (search for `TODO(team)`). Replace the last two
   sentences of that paragraph with what actually happened. Example shape only, use your real facts:
   *"The team rewrote Sections I to VII themselves on <date>; <who> confirmed <outcome>."*
4. Do **not** quote a detector percentage.
5. Rebuild the paper (see [Rebuilding the paper](#rebuilding-the-paper)) and update the matching sentence in
   `docs/AI_USE_LOG.md`.

## 4. Re-run the project on your own computer
This is the one thing that proves the results do not depend on Yashwanth's setup. **One teammate other than
Yashwanth** does it.

What you need: a computer with **Python 3.13 or 3.14** and **git** (check with `python --version` and `git --version`).
Allow about 20 minutes, mostly waiting.

1. Open a terminal (Windows: PowerShell; Mac: Terminal).
2. Download the project:

   ```bash
   git clone https://github.com/YashwanthPb/SeasonSafe.git
   cd SeasonSafe
   ```

3. Create a clean Python environment and install the exact package versions:

   ```bash
   python -m venv .venv
   ```

   Then activate it. Mac or Linux:

   ```bash
   . .venv/bin/activate
   ```

   Windows PowerShell:

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

   ```bash
   pip install -r requirements_verified.txt pytest
   ```

4. Run the checker (about 6 minutes). Put **your own name** in the quotes. It only reads the committed results and
   writes into a temporary folder, so it cannot damage anything:

   ```bash
   python src/verify_reproduction.py --name "Your Name"
   ```

5. **What you should see:** six lines, each ending in `MATCH`, then `Wrote docs/reproduction_report.md`. The report
   should also say `27 passed` for the tests.
6. If any line says `DIFFERS`, or fewer than six result lines appear, or the report contains `FAILED TO RUN`, do **not**
   fix it yourself. Copy the full terminal text and the report and send them to Yashwanth.
7. Record it: open `docs/VALIDATION.md`, add one line at the bottom:
   `Independent re-run by <your name>, <date>, <your OS and Python version>: all analyses matched, 27 tests passed.`
   Only write this if it is true.
8. Send `docs/reproduction_report.md` and your edited `docs/VALIDATION.md` to Yashwanth (or, if you have write access
   to the repository, commit and push them).
9. Optional, only if you have 40 minutes and a good connection: add `--retailrocket` to the command in step 4.
   It downloads about 94 MB.

## 5. Check the Retailrocket licence
The paper says the second dataset is "CC BY-NC-SA 4.0 as far as we could check". It could not be confirmed from the
build environment, so a person must look.

1. Open https://www.kaggle.com/datasets/retailrocket/ecommerce-dataset in a browser.
2. Find the **License** field on the dataset page.
3. If it says CC BY-NC-SA 4.0, nothing changes. Tick the box.
4. If it says something else, tell Yashwanth the exact wording. The sentence in the paper's Reproducibility section, the
   "Limitations" list in `README.md`, and `docs/REPLICATION_FINDINGS.md` need updating.

## 6. Open the GitHub link signed out
The professor must be able to open the repository without logging in.

1. Open a **private / incognito window** (so you are not logged in to GitHub).
2. Go to https://github.com/YashwanthPb/SeasonSafe
3. Check: the page loads, the `README.md` shows, and you can click `report/seasonsafe.pdf` and read it.
4. If it asks you to sign in or says "404", tell Yashwanth immediately: the repository may be private.

## 7. Fill in the team worksheet
`docs/TEAM_WORKSHEET.md` has lines in `[square brackets]` that only the team can answer (for example the business
stakeholder, why the question matters, who checked the feature timing).

1. Open the file and read each bracketed line.
2. Many answers already exist in the paper (Sections I and II) or in `docs/PROJECT_BRIEF.md`; copy them in your own words.
3. Where something did not happen, write "none" or "not done". For example, if nobody interviewed a stakeholder, write
   "No interview was done." Do not make one up.
4. Fill the "Independent reproduction by another teammate" line from step 4 and the "AI assistance" line from steps 2 and 3.

---

## Rebuilding the paper
Needed after any change to `report/seasonsafe.tex`. Run from the project folder, with the environment from step 4:

```bash
cd report
pdflatex seasonsafe.tex
pdflatex seasonsafe.tex
cd ..
python report/make_docx.py
```

Run `pdflatex` **twice** (the second pass fixes the numbering). `make_docx.py` needs `pandoc`. If either tool is not
installed, send the new wording to Yashwanth instead. Check the PDF is still **6 pages**.

## Not needed now
- A genuinely new test period (sessions after December): the data does not exist. The code to run it is in
  `src/frozen_spec_evaluation.py --new-period`, for later.
- Changing any number, table or figure. They are produced by code and checked by tests. If you think a number is wrong,
  tell Yashwanth instead of editing it.
