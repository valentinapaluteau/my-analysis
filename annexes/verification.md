# Verification log (working annex)

> **Working copy, not a separate submission.** The content of this file is merged into
> `analysis.md` as **Appendix A**; the two hand-ins are `analysis.md` and `mistakes.md`.
> This file is kept so the checks can be read and updated in one place, and so the git
> history of the verification work stays visible.

The brief marks verification at **20 %** as part of the analysis: what was checked, how,
and against what; evidence that the agent's output was tested rather than accepted. This
file lists every check, including the ones that failed or that are still open.

Two rules govern this file:

- a check counts only if it names **what it was compared against**;
- a passing check shows that two things agree, **not** that the analysis is right.

Reproduce everything below with:

```bash
uv run python src/14_verify.py     # 15 checks -> results/14_verification.csv
```

---

## 1. Checks re-run automatically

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

---

## 2. Checks done by reading, not by code

| What | How | Against what | Result |
|---|---|---|---|
| 12 cases where the extracted code is written in the text but differs from the label | row-by-row reading of `results/03_text_label_disagreements.csv` | the `solution` text | 6 are multi-label (the model picked another code **present in the label**), 6 are genuine text/label disagreements (rows 57, 85, 125, 134, 135, 165) |
| Enzyme names judged wrong | read all 40, then all 28 after the matcher was fixed | plan.md name rule | most are genuinely different, more vague, or missing a subunit/species qualifier |
| Enzyme names judged right although the strings differ | read the 83 cases where normalised strings differ but the matcher says correct | plan.md name rule | all are parentheses/aliases legitimately allowed by the rule |
| Evidence type | read row 18 (ref `aucune`, model `alignement`) | the text: a 1160-character description of a chemical reaction with no alignment | the annotation is right; the model **fabricates** an alignment |
| "not found" answers | all 16 code `non trouvé` | `has_explicit_code` on the raw text | 16/17 of the texts that genuinely do not write the code; no "not found" among texts that do |
| Annotation audit | `07`, `10b`, `10c`, `10d` | exported Numbers sheets | 54 flags reduced to 5 (4 explicit rejections, row 194 fusion), 123 aliases on 79 rows validated one by one |

The row 18 check matters because it turned a number (52 % accuracy on evidence type) into
a mechanism: the model does not fail randomly, it **always finds a piece of evidence**.
Among the 90 texts the annotator labelled `aucune`, the model answers `aucune` only 18
times (`results/11_type_preuve_confusion.csv`).

---

## 3. Checks done outside the agent

The strongest check is the one the agent cannot influence.

**Headline recalculated by hand (done, 2026-12-01).**
`src/14_verify.py` exports `results/14_headline_check_export.csv` (212 rows: `row_id`,
`code_extrait`, `premier_code_label`, `code_identique`, class columns). The user opened it
in Numbers, where column D holds 1 when the extracted code equals the first label code,
and computed `COUNTIF(D2:D213;1)/212`. Result: **0.86792452830188**, i.e. **184/212**,
identical to `results/03_accuracy.csv`. This is the only check that does not run the
agent's code at all; it took one formula and confirmed the headline, but it does **not**
validate the parsing of the 212 extracted codes, only the arithmetic over the exported
column.

**Same question in a fresh session with the other recommended model (not yet done).**
The brief asks for the same question re-run in a fresh session or with the other free
model, with the differences explained. Planned with **GLM-5.3-Flash Free**, chosen for
reliability rather than speed. This is a session output and is **not graded**; it does not
block the report.

**Independent re-implementation (done).** Checks 7, 8 and 12 were computed by separate
code paths, not by the scoring script. This is weaker than a human recount, because the
same agent wrote both implementations and both read the same files.

---

## 4. What is *not* verified

- **The reference labels for names and evidence types.** They come from one non-expert
  annotator working alone. No second annotator, no kappa, no external gold standard. Those
  two columns are therefore **exploratory**, and the 52 % figure inherits the annotator's
  judgement of what counts as evidence.
- **The dataset `label` itself.** Where the text and the label disagree (6 cases), the
  label is treated as truth. If the label is wrong in those cases, the accuracy is
  understated by at most 6/212 = 2.8 points.
- **Perfect determinism.** Temperature 0 and a fixed seed do not guarantee bit-identical
  output; the claim is reproducibility of the *setup* (digest, version, parameters), not of
  every token.
- **The 100 % groups.** Classes 5 and 6 are at 15/15. They are flagged in
  `results/03_accuracy.csv`; 15 records is small and a single error would move the rate by
  6.7 points.
- **Causal language.** Nothing here estimates a causal effect. The regressions describe
  associations between text features and errors.

---

## 5. What verification changed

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
invented code, Wilson intervals) are the reason the numbers in the analysis can be quoted at
all.
