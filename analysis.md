# Can a local language model extract enzyme facts from explanation texts?

**Individual AI Project — 20595 Business Analytics**
Dataset: `FunctionEC_212.json` (212 protein sequences, each with an explanation text).
Model: `gpt-oss:20b` via Ollama, local, digest `f38aa0c5…`, Ollama 0.40.19,
run on 30 November 2026.

*Hand-in 1 of 2: the analysis. Verification is §3 and Appendix A; the record of where the
agent went wrong is the second file, `mistakes.md`.*

---

## Summary

1. The model reproduces the **exact 4-level EC code** in **184 of 212 texts (86.8 %,
   95 % CI 81.6–90.7)**; the EC class alone is correct in **195/212 (92.0 %)**.
2. Accuracy depends almost entirely on **what is written in the text**, not on the enzyme:
   when the text writes exactly one EC code, the model copies it **170/172 times
   (98.8 %)**; when it writes two or more, accuracy falls to **14/24 (58.3 %)**; when it
   writes none, to **0/16**.
3. The two "interpret" columns behave completely differently. The **enzyme name** is as
   reliable as the code (**86.0 %**, difference +0.5 pt, p = 1); the **evidence type** is
   not (**52.0 %**, difference +34.5 pts, p = 1.9e-14). The model almost always finds a
   piece of evidence: on the 90 texts the annotator labelled *no evidence*, it says
   *no evidence* only 18 times.
4. There is **no sign of external knowledge**: on the 17 texts that contain none of the
   label's codes, the model returned the correct code **0 times** and invented a code
   **0 times**.
5. Most errors are **not random**: longer texts (OR 8.3 per log-unit), multi-label records
   (OR 20.3) and texts mentioning several EC codes carry most of the error.
6. The extraction was **re-run in an independent session**: it returns the same EC code on
   **212/212 records**, hence the same 184/212. The interpretive columns are less stable —
   33 rows change on the name or the evidence type — but the measured name score does not
   move (172/200) and the evidence type moves by 1.5 points, far below the 34.5-point gap
   between the two kinds of column (§3.1).

All numbers below come from a file in `results/`; the script that produced each file is
named next to it.

---

## 1. Question and design

**Question.** When a model pulls facts out of scientific explanation texts into a table,
how reliable is the extraction, and which features of the text explain the errors?

**The table.** For each of the 212 records, the model extracts from `solution` only:

| Column | Task | Reference |
|---|---|---|
| `code_ec` | **copy** the 4-level EC code | first code of `label` |
| `classe_ec` | **copy** the first digit | first digit of the first code |
| `nom_enzyme` | **interpret / identify** the enzyme name | 200 hand annotations + explicit aliases |
| `type_preuve` | **judge** what kind of evidence the text gives | 200 hand annotations (codebook §8) |

The `label` is never shown to the model; it is used only for the comparison
(`src/14_verify.py`, checks 14–15).

**Why the code is not hand-annotated.** The dataset already provides a reference for
`code_ec` and `classe_ec`: the `label`. Annotating them by hand would duplicate that
reference, would require the annotator to look at the label (breaking the blind rule of
`codebook.md`), and would create a second reference that could be preferred after seeing
the model's answers. The manual annotation is therefore limited to the two columns the
dataset does **not** provide (`nom_enzyme`, `type_preuve`); the code and the class are
judged on all **212** texts against the first code of the label.

**Hypotheses and falsifier (written before extraction, `plan.md`).**
1. Accuracy is high when the code is written, much lower when the text only names the class.
2. Multi-label, long or ambiguous texts produce more errors.
3. "Copy" columns are more reliable than "interpret" columns.
4. **Falsifier (outside knowledge):** if the model retrieves the code when it is *not*
   written, it is using outside knowledge — which would contradict the extraction reading.

**Reference for names and evidence types.** 200 texts were annotated by hand by one
non-expert annotator **before any model output existed**; 123 explicit aliases on 79 rows
are recorded in `data/derived/name_aliases.csv`. There is no second annotator and no kappa:
those two columns are **exploratory**.

---

## 2. Analysis

### 2.1 What the extraction produced

212 of 212 records were extracted in 216 attempts: 4 attempts failed to parse (one empty
response, three truncated JSON), all retried; one record needed a higher token cap,
logged as an exception. Model time totals 133.6 minutes, median 34.7 s per text, spread
over about 10 hours of wall clock (30 Nov 20:55 to 1 Dec 06:53 UTC), on one model with one
digest and one prompt hash (`results/02b_extraction_summary.csv`,
`src/02b_extraction_summary.py`).

| Quantity | Value | Source |
|---|---|---|
| Records extracted | 212/212 | `results/02b_extraction_summary.csv` (`src/02b_extraction_summary.py`) |
| "not found" for the code | 16 (7.5 %) | `results/03_accuracy.csv` (`src/03_score.py`) |
| "not found" for the name | 1 (0.5 %) | `results/03_accuracy.csv` |
| Texts the model itself flagged as multi-label | 16 | `results/02b_extraction_summary.csv` |
| Invented code (absent from text **and** label) | **0** (upper CI 1.8 %) | `results/03_accuracy.csv` |

### 2.2 The headline number

> **Exact 4-level EC code: 184/212 = 86.8 %, 95 % CI [81.6 ; 90.7].**

The EC class is correct in 195/212 = 92.0 % [87.5 ; 94.9]. The difference of −5.2 points
is significant on the same records (paired bootstrap CI [−8.5 ; −2.4]; McNemar exact
p = 0.00098, `results/03_comparisons.csv`, `src/03_score.py`), which is expected: one wrong
digit usually leaves the class intact.

Two consistency checks:

- **Reweighting the 200-text sample** to the true 195/17 split gives 86.95 %
  [83.9 ; 89.5] — the stratified sample does not change the conclusion
  (`results/03_accuracy.csv`, `src/03_score.py`).
- **Allowing any label code** instead of the first one gives 190/212 = 89.6 %
  [84.8 ; 93.1]; the first-code rule costs 2.8 points
  (`results/03_accuracy.csv`).

### 2.3 The error is about selection among competing codes

The aggregate number hides three very different situations. Splitting the 212 records by
how many distinct EC codes appear in the text (`results/03_accuracy.csv`,
`src/03_score.py`):

| Codes written in the text | n | Correct | Rate | 95 % CI |
|---|---|---|---|---|
| **0** | 16 | 0 | **0.0 %** | [0 ; 19.4] |
| **1** | 172 | 170 | **98.8 %** | [95.9 ; 99.7] |
| **2 or more** | 24 | 14 | **58.3 %** | [38.8 ; 75.5] |

This is the single most useful result of the project. With one candidate, the model copies
it: **170/172**, and the two misses are cases where the only written code is *not* the
first label code (row 165, a text/label disagreement; row 208, a six-code label whose text
writes only the fifth code). With several candidates, the model chooses, and chooses
differently from the label more than four times in ten.

Because 170/170 in the subgroup "first code written and single code" is a suspiciously
round figure, it was checked twice: by independent re-implementation (check 7,
`results/14_verification.csv`) and by reading the 28 error rows one by one. It is a genuine
property of this task — copying one explicit string — not a scoring bug. It should not be
read as "the model understands enzymes".

### 2.4 Feature 1 — is the answer written? (hypothesis 1)

| First label code written in the text | n | Correct | Rate | 95 % CI |
|---|---|---|---|---|
| yes | 194 | 184 | **94.8 %** | [90.8 ; 97.2] |
| no | 18 | 0 | **0.0 %** | [0 ; 17.6] |

(`results/03_accuracy.csv`, `src/03_score.py`; difference in `results/03_comparisons.csv`.)

Difference **+94.8 points** [76.8 ; 97.2]. Hypothesis 1 is **supported**, and the
operationalised contradiction ("difference below 5 points or CI containing 0") is clearly
not met.

Note the definition: this split uses the *first* label code, the one used as reference.
Using the looser `plan.md` definition ("any label code appears in the text") gives
94.4 % against 0.0 % (`results/03_accuracy.csv`).

### 2.5 Feature 2 — multi-label, length, ambiguity (hypothesis 2)

| Group | n | Correct | Rate | 95 % CI |
|---|---|---|---|---|
| Multi-label label | 13 | 5 | **38.5 %** | [17.7 ; 64.5] |
| Single-label label | 199 | 179 | **89.9 %** | [85.0 ; 93.4] |
| Text longer than median | 106 | 84 | 79.2 % | — |
| Text shorter than median | 106 | 100 | 94.3 % | — |

(Rows 1–2: `results/03_accuracy.csv`; rows 3–4: `results/04_tests_exacts.csv`,
`src/04_errors.py`.)

Difference multi-label − single-label: **−51.5 points** [−72.5 ; −25.0]. Fisher exact test
on the same split: OR 14.3, p = 2.9e-05 (`results/04_tests_exacts.csv`,
`src/04_errors.py`). Texts above the median length have OR 4.4 of an error (p = 0.0019).
Texts containing two or more distinct EC codes or classes have OR 6.7 (p = 0.00019).

Mistake rates rise with length, but not from the first quintile
(`results/13_figure_data.csv`, `src/13_figures.py`):

| Length quintile | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Error rate | 4.8 % | 4.7 % | 14.3 % | 16.3 % | 26.2 % |

**A logistic regression was planned and could not be estimated as specified.** With
`code_explicite = non`, all 17 texts are errors: the variable separates the outcome
perfectly. The planned model had **10 parameters for 28 errors** (2.8 events per
parameter), which was already thin; the separation makes it **unidentifiable**, not merely
imprecise. The software still returns coefficients (odds ratio 2.7e-21, p = 0.9994) and an
AUC of 0.975 — numbers that look like results and are artefacts. `src/04_errors.py`
detects the separation, reports the model as `separation`, and estimates a reduced model
instead (`results/04_model.csv`):

| Predictor | Odds ratio | 95 % CI | p |
|---|---|---|---|
| log(text length) | 8.32 | [2.6 ; 26.7] | 0.00038 |
| multi-label | 20.3 | [5.4 ; 76.5] | 8.6e-06 |

AUC 0.809, McFadden pseudo-R² 0.206, 28 events for 2 predictors. This is an association
between text features and errors, **not a causal effect**: nothing here says that making a
text shorter would improve extraction.

**Hypothesis 2 is supported** for multi-label and length, with the caveat that multi-label and
"several codes in the text" overlap heavily: the two variables are two views of the same
selection problem.

### 2.6 Feature 3 — copy vs interpret (hypothesis 3)

Measured on the 200 hand-annotated texts, reweighted to the dataset
(`results/11_columns.csv`, `src/11_interpreting.py`; figure
`results/13_fig3_copy_vs_interpret.png`):

| Column | Type | Correct | Rate | 95 % CI |
|---|---|---|---|---|
| `code_ec` | copy | 173/200 | 86.5 % | [81.1 ; 90.6] |
| `nom_enzyme` | interpret | 172/200 | **86.0 %** | [80.5 ; 90.1] |
| `type_preuve` (6 categories) | judge | 104/200 | **52.0 %** | [45.1 ; 58.8] |
| `type_preuve` (5 categories) | judge | 105/200 | 52.5 % | [45.6 ; 59.3] |

Reweighted: 86.95 %, 85.93 %, 52.06 %, 52.56 % (`results/11_columns.csv`).

Paired comparisons on the same 200 records (`results/11_comparisons.csv`):

| Comparison | Difference | 95 % CI | McNemar p |
|---|---|---|---|
| code − name | **+0.5 pt** | [−6.5 ; +7.5] | 1.0 |
| code − evidence type | **+34.5 pts** | [26.5 ; 42.5] | 1.9e-14 |
| name − evidence type | **+34.0 pts** | [25.5 ; 42.0] | 1.7e-13 |

**Hypothesis 3 is only half right.** "Interpret" is not one kind of task:

- **Naming is copy-like.** The model reaches 86.0 %, statistically indistinguishable from
  the code. On texts that do not write the code it is **higher** than the code (17/17,
  because names are usually still present); on texts that do write it, it is **lower**
  (84.7 % against 94.5 %, `results/11_columns.csv`).
- **Judging evidence is much harder.** Half the texts get the wrong category. The failure
  has a clear direction: the model **over-attributes evidence**. Of the 90 texts the
  annotator labelled `aucune`, the model answers `aucune` 18 times; it says `alignement`
  26 times, `autre` 21, `domaine` 16, `site_actif` 5, `motif` 4
  (`results/11_type_preuve_confusion.csv`). Accuracy is high where the text really does
  contain a sequence alignment (67/75 = 89.3 %) and collapses where the annotator found
  nothing (18/90 = 20.0 %).

A manual check makes the mechanism concrete. Row 18 is a 1160-character description of a
chemical reaction; it contains no alignment, no domain and no motif, yet the model answers
`alignement`. The annotator's `aucune` is correct.

The sensitivity analysis (merging `motif` and `site_actif`, the two categories the
annotator hesitated between) moves the figure by 0.5 point: conclusions do not depend on
that boundary.

### 2.7 By EC class

| True class | n | Code correct | Rate | 95 % CI |
|---|---|---|---|---|
| 1 Oxidoreductases | 25 | 24 | 96.0 % | [80.5 ; 99.3] |
| 2 Transferases | 82 | 72 | 87.8 % | [79.0 ; 93.2] |
| 3 Hydrolases | 65 | 50 | **76.9 %** | [65.4 ; 85.5] |
| 4 Lyases | 7 | 6 | 85.7 % | [48.7 ; 97.4] |
| 5 Isomerases | 15 | 15 | **100 %** | [79.6 ; 100] |
| 6 Ligases | 15 | 15 | **100 %** | [79.6 ; 100] |
| 7 Translocases | 3 | 2 | 66.7 % | [20.8 ; 93.9] |

(`results/03_accuracy.csv`, `src/03_score.py`.)

Classes 4 (n = 7) and 7 (n = 3) are **below 10 records**: their rates are reported but
must not be interpreted on their own. Classes 5 and 6 are at 100 %, which is flagged in
`results/03_accuracy.csv` as unusual: with 15 records, one error would move the rate by
6.7 points, and the confidence intervals are wide.

Class 3 (hydrolases) is the weakest large group at 76.9 %, 15 errors out of 65. Fisher
exact test against the rest: OR 3.1, p = 0.0076 (`results/04_tests_exacts.csv`). This is a
descriptive difference; the design cannot say why. Part of it is composition: 9 of the 13
multi-label records in the dataset belong to class 3, and multi-label is the strongest
predictor of error.

### 2.8 The ceiling check (the outside-knowledge falsifier)

On the 17 texts that do not contain the reference code (`results/12_ceiling.csv`,
`src/12_ceiling.py`):

- correct code: **0/17** [0 ; 18.4 %];
- `non trouvé`: 16/17;
- another code actually written in the text: 1/17 (row 165);
- absent from the text *and* from the label: **0/17**.

**The outside-knowledge falsifier is not supported.** The model does not retrieve codes that are not written. This
is the reassuring result of the project: the model does what the prompt asks — it copies —
and it fails by choosing badly among candidates, not by knowing enzymology.

### 2.9 What these numbers do not say

- They do **not** say that the model predicts protein function. The explanation text usually
  names the answer; the task is extraction, and the prompt forbids outside knowledge.
- They do **not** support any causal claim. Length, multi-label and ambiguity are
  correlated with errors; they were not manipulated.
- The 52 % on evidence type is a **judgement** measured against one annotator, not an
  objective truth. A different annotator with the same codebook would move this number.
- Accuracy is measured on one model, one prompt, one run. A different prompt could move
  every number in this analysis.

---

## 3. Verification (20 %)

The full record is in **Appendix A** (a working copy is kept in
`annexes/verification.md`, not submitted separately); the machine-readable version is
`results/14_verification.csv` (**15 automated checks, all passing**, produced by
`src/14_verify.py`). The last row of the table below is the one check done outside the
agent.

| Check | Against what | Result |
|---|---|---|
| Raw data untouched | `git status` + sha256 | unchanged |
| Headline re-counted | independent re-implementation | 184/212, identical |
| Confidence intervals | `statsmodels` Wilson | max difference 1.1e-16 |
| Bootstrap | same seed, twice | identical |
| Figures vs tables | `03_accuracy.csv` | identical |
| Invented codes | raw JSON + label | 0 |
| Prompt contains only the solution | raw JSON | 0 exceptions |
| Extraction script never reads `label` | source code | 0 occurrences |
| 212/212 rows, one digest, one prompt | JSONL log | confirmed |
| Headline recounted by hand (Numbers) | `results/14_headline_check_export.csv` | 0.8679245 = 184/212, identical |

### 3.1 The whole extraction re-run in an independent session

A second extraction of the same 212 texts was made on 2–3 December 2026 by a session that
had not seen the first results, with a **byte-identical copy** of `02_extract.py`, the same
model digest, the same frozen prompt (sha256 `7e97e272…`) and the same parameters. It is
compared column by column with the first run by `src/15_fresh_run.py`, which reuses the name
and evidence-type comparators of `11_interpreting.py` instead of re-implementing them
(`results/15_fresh_run.csv`).

| On the same 212 records | First run | Independent session |
|---|---|---|
| EC code exact (headline) | **184/212 = 86.8 %** | **184/212 = 86.8 %** |
| EC class exact | 195/212 = 92.0 % | 195/212 = 92.0 % |
| Enzyme name correct (200 annotated) | 172/200 = 86.0 % | 172/200 = 86.0 % |
| Evidence type correct (200 annotated) | 104/200 = 52.0 % | 101/200 = 50.5 % |
| Rows with the **same** code | — | **212/212** |
| Rows with the **same** class | — | **212/212** |
| Rows with the **same** name | — | 202/212 (95.3 %) |
| Rows with the **same** evidence type | — | 189/212 (89.2 %) |

Source: `results/15_fresh_run.csv`, produced by `src/15_fresh_run.py`; the 33 differing rows
are listed in `results/15_fresh_run_diffs.csv`.

Three things follow, and they matter more than the agreement itself.

1. **The headline is stable.** At temperature 0 the two runs return the **same EC code on
   212 of 212 records**, hence the same 184/212. The number in §2.2 is not an accident of one
   session. This tests stability, **not** model dependence: it is one model, on one machine,
   with one prompt.
2. **The "copy" columns are deterministic; the "interpret" ones are not.** The 33 rows that
   differ are *all* in the name (10) or the evidence type (23). The name differences are
   surface variants (`… isomerase` vs `… isomerase (EC 5.2.1.8)`), which the comparison rule
   treats as equivalent — which is why the name score does not move at all (172/200 in both).
   The evidence type moves from 104 to 101 out of 200, i.e. **−1.5 points of run-to-run
   noise** on that column.
3. **That noise does not threaten the main conclusion.** The gap between the copy and the
   interpret columns is 34.5 points (§2.6); the run-to-run noise on the same column is
   1.5 points, twenty-three times smaller. The instability is real — one row in nine changes
   label on the evidence type — but it is not what produces the gap.

A limit, stated plainly: this is a **replication of one model on one machine**, not a second
estimate of accuracy, and it says nothing about how a different model would behave. The two
texts that hit the 400-token cap behaved differently across the sessions, and the difference
is worth stating. Row **160** failed **identically** in both runs (three attempts at 400
tokens). Row **55** hit the cap once in the first run and **recovered on its second attempt**
at 400 tokens; in the second run it failed all three attempts, so it was re-run with a
higher cap like row 160. A text that needs more than 400 tokens is reproducibly at risk; how
quickly it recovers within three attempts is not.

The sessions also differ in a way that does **not** affect the codes. Reasoning was logged
(`thinking_chars`) on **one** line of the first run — the field was added at the very end of
it, at the row 160 retry — and on **218 of 218** model responses of the second run, between
138 and 1 626 characters. The parameter `think: false` was sent in both runs; in the second
session it did not suppress reasoning at all. The extracted code is nevertheless identical on
212/212 records: the copy column does not depend on whether the model reasons. The evidence
type, which does vary, is the interpretive column — but with one replication these data
cannot say that reasoning is the cause (I am not sure either way).

Four failures were found **by checking**, and they changed the results:

1. **A truncated record.** Row 160 hit the 400-token cap three times and returned broken
   JSON; it was invisible in the aggregate. Re-run alone with a higher cap, logged as an
   exception.
2. **A fake hallucination.** Row 165 looked like an invented code; reading the text showed
   it writes `2.7.11.1` while the label says `2.7.11.26`. It is a text/label disagreement,
   not an invention.
3. **An unestimable regression.** Reported as `separation` instead of quoting an odds ratio
   of 2.7e-21.
4. **A name matcher that was too strict.** It marked `…transferase (EC 2.7.7.24)` wrong
   because of the suffix; reading the rejected list exposed the bug, and the 28 remaining
   rejects were read one by one.

The checks that **cannot** be automated are listed in Appendix A.4. The strongest
one — the headline recomputed by hand in Numbers from
`results/14_headline_check_export.csv` — has been done: the user obtained
**0.86792452830188 (184/212)**, identical to the figure produced by the agent's code.
That check validates the arithmetic, not the parsing of the extracted codes.

The reflection — why these failures happened and what they imply for relying on the agent —
is the **second hand-in**, `mistakes.md` (Reflection, 30 %). The brief asks for the analysis
and the record of failures as two separate things, so the record is not repeated here.

---

## 4. Limitations

- **One annotator, not an expert, no second coder.** Names and evidence types are
  exploratory; no kappa can be computed.
- **The label is treated as truth.** In 6 of 212 cases the text and the label disagree
  (rows 57, 85, 125, 134, 135, 165). If the label is wrong there, the headline is
  understated by at most 2.8 points.
- **Alias acceptance biases the name figure upward.** 123 aliases on 79 rows were accepted;
  each one can only increase measured accuracy.
- **One run, one prompt, temperature 0.** Temperature 0 does not guarantee bit-identical
  output. Reproducibility rests on the digest, the Ollama version and the logged parameters.
  The independent re-run (§3.1) returns the same code on 212/212 records but changes the
  evidence type on 23 of 212, so a single run of that column carries about **1.5 points** of
  run-to-run noise; nothing here measures a *different* model.
- **Small groups.** Classes 4 (n = 7) and 7 (n = 3), `motif` (n = 9) and `site_actif`
  (n = 3) are below 10 and flagged wherever they appear.
- **No causal claim.** All statements about length, multi-label or ambiguity are
  associations.

---

## 5. Reproduction

```
data/raw/FunctionEC_212.json          dataset, read-only
src/01_load.py                        validation and counts      -> results/01_overview.csv
src/02_extract.py                     model calls (local Ollama) -> data/derived/extractions*.{csv,jsonl}
src/02b_extraction_summary.py         extraction counts          -> results/02b_extraction_summary.csv
src/03_score.py                       headline accuracy          -> results/03_*.csv
src/04_errors.py                      error regressions          -> results/04_*.csv
src/05..10d_*.py                      sampling and annotation    -> results/0[5-9]*.csv, results/10*.csv
src/11_interpreting.py                copy vs interpret          -> results/11_*.csv
src/12_ceiling.py                     ceiling check              -> results/12_ceiling.csv
src/13_figures.py                     four figures               -> results/13_fig*.png
src/14_verify.py                      15 verification checks     -> results/14_verification.csv
```

Environment: Python 3.14, `uv run`, pandas 3.1.1, statsmodels 0.15.0, matplotlib 3.11.2.
Model calls are logged with prompt, raw output, model, digest, Ollama version, UTC
timestamp, parameters, attempt and latency in `data/derived/extractions_raw.jsonl`
(216 lines, append-only, `fsync` after each line).

Reproduce the analysis without any model call:

```bash
uv run python src/03_score.py
uv run python src/04_errors.py
uv run python src/11_interpreting.py
uv run python src/12_ceiling.py
uv run python src/13_figures.py
uv run python src/14_verify.py
```

---

## Appendix A — Verification log

This appendix is the full record behind §3. It lists every check, including the ones that
failed at first and the ones that are still open. Two rules govern it:

- a check counts only if it names **what it was compared against**;
- a passing check shows that two things agree, **not** that the analysis is right.

Reproduce the automated part with:

```bash
uv run python src/14_verify.py     # 15 checks -> results/14_verification.csv
```

### A.1 Checks re-run automatically

`src/14_verify.py` re-runs 15 checks and writes `results/14_verification.csv`
(columns: `check`, `what`, `against`, `observed`, `expected`, `pass`, `evidence`).
All 15 pass.

| # | What | Against what | Observed | Evidence |
|---|---|---|---|---|
| 1 | Raw data untouched | `git status -- data/raw` and sha256 | no modification, sha256 `1512456cab4115b6…` | git |
| 2 | Dataset structure | `plan.md` (212 records, 6 fields) | 212 records, 6 fields | `results/01_overview.csv` |
| 3 | Label format | regex `ECx.x.x.x(,EC…)` | 212/212 valid | `results/01_overview.csv` |
| 4 | One row per record | `row_id` 1…212 | 212 rows, ordered, no duplicate | `data/derived/extractions.csv` |
| 5 | One model only | digest, version and prompt hash in `plan.md` | 1 digest, 1 Ollama version, 1 prompt hash | `results/02b_extraction_summary.csv` |
| 6 | All records extracted | 212 expected | 212/212 | `results/02b_extraction_summary.csv` |
| 7 | Headline re-counted | independent re-implementation | 184/212 | `results/03_accuracy.csv` |
| 8 | Class accuracy re-counted | independent re-implementation | 195/212 | `results/03_accuracy.csv` |
| 9 | Wilson intervals | `statsmodels.stats.proportion.proportion_confint(method="wilson")` | max difference 1.1e-16 | `src/03_score.py` |
| 10 | Bootstrap determinism | same seed (42) twice | identical draws | `src/03_score.py` |
| 11 | Figures match tables | `results/03_accuracy.csv` | 3 plotted points identical | `results/13_figure_data.csv` |
| 12 | Evidence-type accuracy re-counted | independent re-implementation | 104/200 | `results/11_columns.csv` |
| 13 | No invented EC code | raw JSON text + label | 0 invented | `results/12_ceiling.csv` |
| 14 | Prompt contains the solution | raw JSON | 0 prompts missing the solution | `data/derived/extractions_raw.jsonl` |
| 15 | Extraction script never reads `label` | source code | 0 code lines read `"label"` | `src/02_extract.py` |

Checks 9 and 10 exist because both are easy to get subtly wrong and both silently produce
plausible numbers. Check 7 was first done by a **separate script written without importing**
`03_score.py`; it returned the same 184/212 and 195/212 and listed all 28 code errors and
17 class errors one by one, which is how the row 135 class error
(`2.4.99.28` against `3.4.16.4`) was seen to be a real error rather than a parsing bug.

**One check is outside `14_verify.py`** because it needs a second run of the model, not a
second computation: `src/15_fresh_run.py` compares the independent session with the first
one and writes `results/15_fresh_run.csv` and `results/15_fresh_run_diffs.csv`. It is
reported in §3.1; its result is 212/212 identical codes and 184/212 in both runs. It is not
in the "15 checks" count because it cannot be replayed without re-calling the model, and the
point of the 15 is that they can be replayed at any time from the data on disk.

### A.2 Checks done by reading, not by code

| What | How | Against what | Result |
|---|---|---|---|
| 12 cases where the extracted code is written in the text but differs from the label | row-by-row reading of `results/03_text_label_disagreements.csv` | the `solution` text | 6 are multi-label (the model picked another code **present in the label**), 6 are genuine text/label disagreements (rows 57, 85, 125, 134, 135, 165) |
| Enzyme names judged wrong | read all 40, then all 28 after the matcher was fixed | `plan.md` name rule | most are genuinely different, more vague, or missing a subunit/species qualifier |
| Enzyme names judged right although the strings differ | read the 83 cases where normalised strings differ but the matcher says correct | `plan.md` name rule | all are parentheses/aliases legitimately allowed by the rule |
| Evidence type | read row 18 (ref `aucune`, model `alignement`) | the text: a 1160-character description of a chemical reaction with no alignment | the annotation is right; the model **fabricates** an alignment |
| "not found" answers | all 16 code `non trouvé` | `has_explicit_code` on the raw text | 16/17 of the texts that genuinely do not write the code; no "not found" among texts that do |
| Annotation audit | `07`, `10b`, `10c`, `10d` | exported Numbers sheets | 54 flags reduced to 5 (4 explicit rejections, row 194 fusion), 123 aliases on 79 rows validated one by one |

The row 18 check matters because it turned a number (52 % accuracy on evidence type) into
a mechanism: the model does not fail randomly, it **always finds a piece of evidence**.
Among the 90 texts the annotator labelled `aucune`, the model answers `aucune` only 18
times (`results/11_type_preuve_confusion.csv`).

### A.3 Checks done outside the agent

The strongest check is the one the agent cannot influence.

**Headline recalculated by hand (done, 2026-12-01).**
`src/14_verify.py` exports `results/14_headline_check_export.csv` (212 rows: `row_id`,
`code_extrait`, `premier_code_label`, `code_identique`, class columns). The author opened
it in Numbers, where column D holds 1 when the extracted code equals the first label code,
and computed `COUNTIF(D2:D213;1)/212`. Result: **0.86792452830188**, i.e. **184/212**,
identical to `results/03_accuracy.csv`. This is the only check that does not run the
agent's code at all; it took one formula and confirmed the headline, but it does **not**
validate the parsing of the 212 extracted codes, only the arithmetic over the exported
column.

**Same question in a fresh session (done, 2026-12-03).**
The brief asks for the same question re-run in a fresh session **or** with the other free
model, with the differences explained. The first option was chosen: a session that had not
seen the first results re-extracted **all 212 texts** with the same model, digest, prompt
and parameters, and its output is compared column by column in §3.1
(`results/15_fresh_run.csv`, `src/15_fresh_run.py`). The other model (GLM-5.3-Flash Free)
was not used: option A was chosen because it gives a like-for-like comparison on the same
212 records, and the brief makes the two options alternatives. This is a session output and
is **not graded**; it does not change the headline.

**Independent re-implementation (done).** Checks 7, 8 and 12 were computed by separate
code paths, not by the scoring script. This is weaker than a human recount, because the
same agent wrote both implementations and both read the same files.

### A.4 What is *not* verified

- **The reference labels for names and evidence types.** They come from one non-expert
  annotator working alone. No second annotator, no kappa, no external gold standard. Those
  two columns are therefore **exploratory**, and the 52 % figure inherits the annotator's
  judgement of what counts as evidence.
- **The dataset `label` itself.** Where the text and the label disagree (6 cases), the
  label is treated as truth. If the label is wrong in those cases, the accuracy is
  understated by at most 6/212 = 2.8 points.
- **Perfect determinism.** Temperature 0 and a fixed seed do not guarantee bit-identical
  output; the claim is reproducibility of the *setup* (digest, version, parameters), not of
  every token. §3.1 measures what actually varies: nothing on the code, 23 rows out of 212
  on the evidence type.
- **A different model.** Only `gpt-oss:20b` was run. The independent session reuses the same
  weights, so §3.1 says nothing about whether another model would extract the same codes,
  and the accuracy must not be read as a property of "the model" in general.
- **The 100 % groups.** Classes 5 and 6 are at 15/15. They are flagged in
  `results/03_accuracy.csv`; 15 records is small and a single error would move the rate by
  6.7 points.
- **Causal language.** Nothing here estimates a causal effect. The regressions describe
  associations between text features and errors.

### A.5 What verification changed

Verification was not a formality: four results changed because of it.

1. **A silent truncation.** The journal revealed that row 160 hit the 400-token ceiling
   three times (`done_reason = length`) and returned broken JSON. The 400-token cap was a
   design choice that cost one record; it was raised for that record only, and the
   exception is logged in the JSONL and in `plan.md`.
2. **A fake "hallucination".** The plan's criterion 4 was "the model retrieves the code
   when it is not written". The check returned 0/17 — but it also revealed row 165, where
   the text writes `2.7.11.1` and the label says `2.7.11.26`. Without that check the case
   would have been reported as an invention; it is a text/label disagreement.
3. **A model that cannot be estimated.** The regression specified in `plan.md` has perfect
   separation (`code_explicite = non` gives 17 errors out of 17). Reporting its coefficients
   would have produced an odds ratio of 2.7e-21 with p = 0.9994 — meaningless. The script
   detects the separation and reports a reduced model instead.
4. **A matcher that was too strict.** The first name comparison marked
   `Glucose-1-phosphate thymidylyltransferase (EC 2.7.7.24)` wrong because of the EC suffix.
   Reading the rejected list exposed the bug; the rule now compares the name proper and
   the 28 remaining rejects were read one by one.

The mirror image also holds: the checks that passed (digest, prompt hash, 212/212, no
invented code, Wilson intervals) are the reason the numbers in this analysis can be quoted
at all.
