# Draft — email to the course teacher

Status: **draft, not sent**. Working note, not a hand-in.
Purpose: close the six points where the brief is ambiguous, before submitting on 6 December.

---

**Subject:** 20595 Individual AI Project — two questions on the hand-in format

Dear Professor Pandey,

I am finalising the individual AI project (idea 3, "text into a table": extracting EC code,
enzyme class, enzyme name and evidence type from explanation texts with a local model).
The analysis and the record of the agent's errors are written. Before submitting, I would
like to confirm six practical points, so that I do not hand in the wrong thing.

1. **Two hand-ins.** The brief says "your analysis, and a record of where the agent went
   wrong and how you found out". I have prepared exactly two documents: `analysis.md`
   (analysis, plus a verification section and an appendix on what was checked, how, and
   against what) and `mistakes.md` (each error: what went wrong, how it was found, why it
   happened, what it implies). Is that the expected split, or would you prefer the
   verification material as a separate third document?

2. **Session outputs.** The brief lists session outputs (re-running the question in a fresh
   session, doing the analysis twice, listing the choices made without the user) as **not
   graded**. Should they be attached as annexes, or is it enough that the analysis says what
   was done and what it showed?

3. **AI-use declaration.** How would you like the use of the coding agent to be declared?
   I can add a short statement at the end of the analysis (which model, what it did, what was
   checked by hand), or follow a form if one exists.

4. **Multi-label records.** Thirteen records carry several EC codes. Following the brief's
   "one label per item" logic, I compare the extracted code with the **first** code and flag
   the record. Is that acceptable, or should a match with any of the codes count as correct?

5. **Format and length.** I plan to submit Markdown plus a PDF rendering, with no page limit
   (the brief gives none). Is that fine?

6. **Deadline.** The brief states 6 December 2026. Could you confirm the time of day and
   whether the submission portal accepts PDF only?

Thank you very much,

Valentina

---

## Notes for me (not part of the email)

- Questions 1, 4 and 6 are the ones that could actually change what I submit. 2, 3 and 5 are
  housekeeping.
- If the answer to 1 is "three documents", the verification material already exists as
  `analysis.md` §3 + Appendix A and can be exported on its own without rewriting anything.
- If the answer to 4 is "any code counts", the headline changes, and the number is already
  computed: the row `code_ec_sensibilite_nimporte_quel_code` of `results/03_accuracy.csv`
  (produced by `src/03_score.py`) gives **190/212 = 89.6 %** [84.8 ; 93.0] instead of
  184/212 = 86.8 %. Nothing needs re-running; only the headline sentence changes.
- Nothing in this email mentions the extracts' content or any personal data.
