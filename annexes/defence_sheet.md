# Defence sheet — working note, not submitted

Purpose: the analysis was drafted by the agent. Before submitting, you should be able to
explain each claim below without the files open. If you cannot, rewrite that passage in
your own words until you can.

Two hand-ins only:

- `analysis.md` — Analysis (50 %) + Verification (20 %): §1–2 are the analysis, §3 and
  Appendix A are the verification.
- `mistakes.md` — Reflection (30 %): what went wrong, how it was found, why, what it
  implies.

`annexes/verification.md` and this file are working notes.

---

## 1. The twelve claims you must be able to defend

| # | Claim | Where the number comes from | What would prove it wrong | Your one-sentence answer |
|---|---|---|---|---|
| 1 | Exact 4-level EC code: **184/212 = 86.8 %** [81.6 ; 90.7] | `results/03_accuracy.csv`, `src/03_score.py` | a recount that does not give 184; a parsing error in `extractions.csv` | the headline was recounted by hand in Numbers (0.8679245), and the 28 errors were read one by one |
| 2 | EC class: **195/212 = 92.0 %** | same file | a recount mismatch | neighbouring digits: a wrong sub-subclass usually keeps the class |
| 3 | **170/172 = 98.8 %** when the text writes exactly one EC code | same file, group `codes_ec_dans_texte=1` | a scoring bug (checked twice: independent implementation + reading all 28 errors) | copying one explicit string is easy; this is not understanding |
| 4 | **0/18** when the first label code is not written | same file, `premier_code_ecrit=non` | a case where the model guesses the right code from context | the model does not bring outside knowledge, by design of the prompt |
| 5 | Multi-label: **5/13 = 38.5 %** against 179/199 = 89.9 % | same file; Fisher OR 14.3, p = 2.9e-05 in `results/04_tests_exacts.csv` | a coding error in the multi-label flag; too-small group (13) | the group is small and the CI is wide [17.7 ; 64.5]; the direction is clear, the size is not |
| 6 | Enzyme name: **172/200 = 86.0 %**, not worse than the code (+0.5 pt, p = 1) | `results/11_columns.csv`, `results/11_comparisons.csv` | a wrong alias acceptance (biases upward); a wrong matcher rule | naming is copy-like: the name is usually in the text; the figure is an upper bound because 123 aliases were accepted |
| 7 | Evidence type: **104/200 = 52.0 %**, and 18/90 on texts with no evidence | `results/11_columns.csv`, `results/11_type_preuve_confusion.csv` | the annotator's judgement being different from another reader's | this is a judgement against one annotator; the mechanism (over-attribution) is what matters, not the exact 52 % |
| 8 | **0 invented codes** out of 212 | `results/03_accuracy.csv` (`code_invente`), `results/12_ceiling.csv` | a code that is neither in the text nor in the label | checked against the raw text and the label with a strict 4-level pattern |
| 9 | The planned regression is **not estimable** (separation); reduced model AUC 0.809 | `results/04_model.csv` (`status = separation`) | a model that converges with that predictor | `code_explicite = non` gives 17 errors out of 17; the coefficients would be artefacts |
| 10 | Error rate rises with length: 4.8 % → 26.2 % by quintile | `results/13_figure_data.csv` | a non-monotone pattern being described as monotone (it is flat between Q1 and Q2) | association, not causation; length is confounded with the number of codes cited |
| 11 | No causal claim anywhere | the design (one observational run, no manipulation) | an experiment or a manipulation | the text features were not manipulated; nothing here identifies a causal effect |
| 12 | 15 automated checks pass, plus one human recount | `results/14_verification.csv`, Appendix A | a check that cannot fail, or a recount mismatch | the checks that failed first (separation, matcher, truncation) are what make the passing ones meaningful |

## 2. Questions you are likely to be asked

- **Why Wilson and not the normal approximation?** With proportions near 0 or 1 and small
  groups (17, 13, 7, 3), the normal interval can go below 0 or above 1. Wilson stays inside
  [0 ; 1] and behaves better in small samples.
- **Why a stratified bootstrap for the reweighted figure?** The 200-text sample
  over-represents texts without a code (17/200 against 17/212). The weights are fixed and
  the resampling happens inside each stratum, so the interval reflects sampling variability,
  not the artificial stratum sizes.
- **Why compare to the first code only?** The project rule (decided before the analysis):
  one reference per record, multi-label flagged. Accepting any code gives 190/212 instead
  of 184/212 — the rule costs 2.8 points and this is reported.
- **Why are classes 5 and 6 at 100 %?** 15 records each, no error. It is flagged as unusual
  in `results/03_accuracy.csv`; one error would move the rate by 6.7 points. It is not a
  claim that those classes are easier.
- **Is this protein function prediction?** No. The explanation text usually names the
  answer; the task is extraction, and the prompt forbids outside knowledge. The 0/17
  ceiling check is the evidence.
- **Did the model see the label?** No. The prompt contains only `solution` (check 14), and
  the extraction script never reads `label` (check 15).
- **Why is 52 % not simply "the model is bad"?** Because the errors have a direction: it
  finds evidence where the annotator found none (72 of 90). That is a mechanism, not noise.
- **What is the weakest result?** The evidence-type accuracy: one annotator, no kappa, a
  category boundary (`motif` / `site_actif`) that shifts the figure by 0.5 point. The
  direction of the error is more robust than the level.

## 3. Passages that are interpretation, not fact

These are the sentences where your own judgement is on the line. Read them and make them
yours, or change them:

- "This is the single most useful result of the project." (§2.3)
- "It should not be read as 'the model understands enzymes'." (§2.3)
- "Theory 1 is **supported**…" / "Theory 3 is only half right." (§2.4, §2.6)
- "the model **over-attributes evidence**" and the row 18 example (§2.6)
- "Part of it is composition: 9 of the 13 multi-label records… belong to class 3" (§2.7)
- "This is the reassuring result of the project" (§2.8)
- The whole of §4 (Reflection): the four patterns are an interpretation of 15 incidents,
  not a measurement.
- The limitations: which one you consider most serious is your call.

## 4. AI-use declaration — decide before submitting

The course is about working with an agent, and the brief asks for a record of its errors,
so using one is expected. What is not automatic is **ownership**. Check the course or
faculty rule, then either add a short statement to `analysis.md` or submit it separately.
A defensible wording, to adapt:

> The extraction code, the scoring scripts and the first draft of this analysis were
> produced with an AI coding agent (OpenCode). I specified the design, ran and verified
> every number against the files in `results/`, rewrote sections X, Y and Z, and take
> responsibility for the analysis and its interpretation. The record in `mistakes.md`
> documents where the agent failed and how each failure was found.

If the rule requires the submitted prose to be entirely your own, then the tables and
numbers can stay (they are verified), but the prose has to be rewritten. In that case, use
this sheet as the outline, not the existing text.

## 5. Last checks before sending

1. Open `analysis.md` and `mistakes.md` and read them once on paper or in a reader, not in
   the editor.
2. Check that the two files do not refer to `report.md` or to a third deliverable.
3. Confirm the deadline (6 December 2026) and the submission format on the course page.
4. Decide on the AI-use declaration (§4 above).
