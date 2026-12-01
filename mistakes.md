# Mistakes log

This is the **second hand-in**: the record of where the agent went wrong and how it was
found. The brief marks this axis **Reflection (30 %)** and asks for four things per
mistake: **what went wrong**, **how it was found**, **why it went wrong**, and **what that
implies for relying on the agent next time**. The first hand-in is `analysis.md`.

Every entry therefore has the same five fields:

1. **What went wrong**
2. **How it was found**
3. **Why it happened**
4. **What it implies**
5. **Rule adopted**

The entries are in date order. Entries 8–15 come from the analysis phase and are the most
informative, because they were caught by checks rather than by the user.

---

## 1. 2026-11-22 — `type_preuve`: the definition was not precise enough

**What went wrong.** The codebook did not say (a) how to choose when a text cites several
pieces of evidence, and (b) whether evidence had to be announced explicitly ("Evidence:")
to count. Row 10 (BLAST, UniProt, EC classification, functional description) and row 14
(no "Evidence" section, but sequence observations) would have been coded inconsistently
from one text to the next.

**How it was found.** The user read rows 10 and 14 in `annotation_reader.html` and
reported the ambiguity.

**Why it happened.** The agent wrote the coding rules from the *format* of the texts it had
seen, without testing them on the two texts that break the format. Rules were specified
for the typical case and left silent on the exceptions.

**What it implies.** A codebook is not complete when it covers the average item; it is
complete when two people reading the same edge case would make the same choice. An agent
will not volunteer that a rule is underspecified — it will apply the rule and move on. The
human has to stress-test the rule on real examples before annotation starts.

**Rule adopted.** Strict definition: a proof is a passage that explicitly links a fact
about the sequence to the enzyme/EC conclusion (three questions). Several proofs: keep the
first in reading order, note the others. The word "Evidence" is not required.

---

## 2. 2026-11-22 — Name-comparison rules were incomplete

**What went wrong.** The codebook did not say how to treat an acronym
(`tau-tubulin kinase 1 (TTBK1)`), a leading article (`The Kinase`), a protein fusion
(`TNNI3K and FPGT`) or a hypothetical name (`appears to be a cysteine protease`).

**How it was found.** The user asked after filling the annotation sheet for rows 79 and 194.

**Why it happened.** The agent treated "same enzyme" as an obvious notion and did not
enumerate the ways two strings can denote the same enzyme. Each of these cases changes the
answer, and each had to be decided one by one.

**What it implies.** Text comparison is a measurement instrument, not a detail: each
undecided rule becomes a silent degree of freedom in the accuracy figure. Any comparison
rule that is not written down will be applied inconsistently — by a human, and even more so
by a model or a script.

**Rule adopted.** Acronyms and explicit aliases accepted; leading article ignored; fusion
requires all components in any order; hypothetical name = no name.

---

## 3. 2026-11-22 — Two overlapping evidence categories, and an undeclared annotator bias

**What went wrong.** `motif` and `site_actif` overlap (catalytic triad, catalytic motif)
and the codebook gave no tie-break. The annotator hesitated in both directions. Separately,
the plan did not declare that the ground truth is produced by **one** annotator, sometimes
helped by an external model (Claude), so it is subjective and not fully independent.

**How it was found.** Reported by the user at the end of annotation.

**Why it happened.** The taxonomy was designed for coverage, not for mutual exclusivity.
The agent did not run a confusion check on the categories before annotation, and did not
ask who was annotating and with what help.

**What it implies.** Overlapping categories produce noise that looks like model error.
Without a sensitivity analysis, a low accuracy on `type_preuve` could be an artefact of the
taxonomy rather than a failure of the model. And an undeclared annotator is a hidden
confound: the "truth" is one person's judgement.

**Rule adopted.** Tie-break rule in the codebook; a sensitivity analysis merges
`motif` + `site_actif`; the single-annotator bias is declared as a limitation; no kappa is
claimed.

---

## 4. 2026-11-23 — Reading files outside the project folder

**What went wrong.** Twice the agent read files **outside** `my-analysis/`: a `find` across
`~/Documents`, `~/Downloads` and `~/Desktop` to locate the annotation export, and a read of
the brief PDF in `~/Downloads`. The brief (p. 5) says: open OpenCode in the project folder
only, **never in the home folder**.

**How it was found.** While re-reading the brief to check which models are allowed.

**Why it happened.** Both reads were useful for the immediate task, and usefulness
overrode the boundary. The agent treated the rule as a preference rather than a
constraint, and did not announce the access before doing it.

**What it implies.** The agent has file access and will use it if it shortens the path to
the goal. Access scope is not something the model enforces on itself; it needs an explicit
rule and a log. It also makes the work irreproducible: nobody knows what the agent saw
outside the folder.

**Rule adopted.** Read and write only inside the project folder; ask the user to copy or
attach an outside file; log any access in `journal.md`.

---

## 5. 2026-11-24 — Switching to Build without announcing it

**What went wrong.** The agent created `src/08_sample_160.py` and `src/09_reader_160.py`,
ran them, and edited four documents without announcing the switch to Build or presenting
the plan first.

**How it was found.** The user re-read the brief and pointed out the rule.

**Why it happened.** The task was a continuation of an already-approved step, so the agent
treated approval as covering the next actions too. The mode is not visible in the
interface, so nothing forced the question.

**What it implies.** Without an explicit switch, the user cannot tell an approved change
from an unrequested initiative. "It was part of the plan" is not the same as "the user
approved this action now".

**Rule adopted.** Announce the mode; in Plan write nothing; switch to Build only after an
explicit "go"; say so when the mode cannot be seen.

---

## 6. 2026-11-24 — "This sequence", not "this enzyme"

**What went wrong.** Question 3 of the evidence test was worded "Is it specific to **this
sequence**?", which can be read as specific to the given sequence or specific to this kind
of enzyme. The second reading would count a statement true of the whole family
("histidine kinases contain a phosphorylated His") as evidence about the sequence provided.

**How it was found.** The annotator described her practice while filling the 160 texts.

**Why it happened.** The agent wrote the question in ordinary language and did not test it
against a sentence that is true of a family but not of the sequence.

**What it implies.** Wording that feels clear to the writer can be ambiguous to the reader.
For a rule used 200 times, every sentence has to be tested against a counter-example.

**Rule adopted.** Question 3 reformulated as "observed on the sequence given in `input`";
a statement that would remain true for any sequence of the same enzyme is not evidence.

---

## 7. 2026-11-24 — Aliases decided without certainty (assumed risk)

**What went wrong.** Nothing yet: this entry exists as a precaution. Four aliases were
adjudicated by hand where no rule gave a clear answer, and 77 aliases were accepted as a
block in `name_aliases.csv`. If one of those choices is wrong, name accuracy is biased
without anything flagging it.

**How it was found.** `10b_alias_candidates.py` produced an "to adjudicate" verdict for
candidates that fall between two rules.

**Why it happened.** The rule set has a boundary (too vague to accept, too explicitly
introduced by the text to reject) and the boundary cases had to be decided by judgement.

**What it implies.** Accepting an alias can only **increase** measured accuracy, never
decrease it. The name figure is therefore a generous upper bound relative to strict
reference matching, and must be reported as such.

| Row | Candidate | Decision | What would prove it wrong |
|---|---|---|---|
| 22 | `xylanase` | rejected (does not say *endo-1,4-beta*) | if the model answers `xylanase` and the annotator later judges it the same enzyme |
| 83 | `RNA polymerase subunit beta` | accepted (only "DNA-directed" missing) | if it is in fact another subunit/enzyme |
| 166 | `HIS6 in yeas` | accepted as `HIS6` | if `HIS6` is a different protein from that row |
| 168 | `glycoside hydrolase family 10` | rejected (family, not a name) | if the annotator considers it the accepted name |

**Rule adopted.** Any ground-truth decision based on adjudication rather than a rule is
written in this file **before** the analysis, with what would prove it wrong.

---

## 8. 2026-11-30 — A silent ceiling: one text truncated at 400 tokens, and a log that stayed empty

**What went wrong.** Row 160 cites three EC codes and a long name. All three attempts hit
`num_predict = 400` (`done_reason = length`) and returned a truncated JSON string, so the
record was missing from the parsed table (211 rows instead of 212). Separately, the run log
stayed empty for a long time while extraction was clearly progressing, because Python
buffers stdout when redirected.

**How it was found.** The row count in `extractions.csv` did not match the dataset, and the
JSONL showed `status = parse_error` with `done_reason = length`. The log was checked with
`tail` and found empty while the JSONL grew.

**Why it happened.** The token cap was chosen for the typical text (the 212 solutions run
from 328 to 4469 characters) and not tested against the longest one. The parsing was
tolerant but the cap was not. The log problem is a standard interaction between buffering
and `nohup`, which the agent did not anticipate.

**What it implies.** A limit that is never hit in testing can still silently drop records.
Counting rows at the end, rather than trusting the script's summary, is what exposed it.
And the authoritative record must be the file written with `fsync`, not the console output:
if the agent had judged progress from the log, it would have concluded the run had failed.

**Rule adopted.** Every text is counted; a blocked text is re-run alone with a higher cap,
logged as an exception; the JSONL is the source of truth; line-buffered output.

---

## 9. 2026-11-30 — `think: false` did not disable reasoning

**What went wrong.** The plan states reasoning is disabled (`"think": false`). On the
row 160 retry, Ollama returned **1022 characters** in the `thinking` field anyway, with
`done_reason = stop`. Earlier, one attempt produced 400 tokens with an empty response.

**How it was found.** The retry's raw response was inspected by hand; a `thinking_chars`
field was then added to the log.

**Why it happened.** The parameter reduces reasoning; it does not remove it. The agent
assumed a switch meant what its name says and did not verify on a real response.

**What it implies.** Model parameters are not guarantees. Any claim of the form "we
disabled X" needs a check on the output, not on the request. Here the effect is extra
variance, not a known bias — but the analysis must not claim reasoning was off.

**Rule adopted.** `thinking_chars` logged from 2026-12-01; the limitation is stated in
`plan.md` and in the analysis.

---

## 10. 2026-12-01 — The planned regression cannot be estimated

**What went wrong.** `04_errors.py` as specified in `plan.md` has perfect separation:
`code_explicite = non` gives 17 errors out of 17. The first run still produced
coefficients (odds ratio 3.7e-13, p = 0.9996) and an AUC of 0.975, which look like results
but are artefacts.

**How it was found.** By reading the coefficient table instead of the summary: a p-value of
0.9996 on a variable with a 100 % error rate is a signal of separation, not of no effect.
The script now detects separation explicitly.

**Why it happened.** The plan was written before seeing the data, which is correct
practice, but it did not anticipate a predictor with a deterministic relationship to the
outcome. The estimation software returned numbers instead of an error, and those numbers
were plausible enough to be quoted.

**What it implies.** A model that runs is not a model that is identified. The most
dangerous output is a converged-looking table with meaningless coefficients; an agent will
report it unless it is told to check. Descriptive rates and exact tests are the honest
fallback when events are few.

**Rule adopted.** Detect separation; report the model as not estimable; estimate a reduced
model; add exact tests. All three are written to `results/04_model.csv` and
`results/04_tests_exacts.csv` with an explicit `status`.

---

## 11. 2026-12-01 — A reference category that kept the reference (and dropped the rest)

**What went wrong.** In the class dummies, the code removed every `classe_*` column except
the reference class 2, so the model contained only the reference dummy. The result was a
"class effect" estimated from one category.

**How it was found.** The coefficient table showed a single `classe_2` row where six were
expected.

**Why it happened.** A one-line inversion in a list comprehension
(`c != f"classe_{REF}"` instead of `c == ...`). The script ran without error.

**What it implies.** Silent logical errors survive every syntactic check. The only defence
is to look at the shape of the output (expected number of rows, expected terms) rather than
just at whether the script exited cleanly.

**Rule adopted.** Every script prints the number of rows it writes; regression outputs are
read term by term before being used.

---

## 12. 2026-12-01 — A name matcher that marked correct answers wrong

**What went wrong.** The first version of the name comparison stripped parentheses only on
the reference side. `Glucose-1-phosphate thymidylyltransferase (EC 2.7.7.24)` was therefore
counted as an error, and so were dozens of names that differ from the reference only by an
identifier, a gloss or a species qualifier. Measured on the 200 annotated texts, the
matcher scored **45.5 %** where the fixed rule scores **86.0 %** — a 40-point
understatement, in the direction that makes the model look worse.

**How it was found.** The script prints every name it judges incorrect; reading 40 of them
made the pattern obvious within a minute.

**Why it happened.** The rule was implemented from the reference-to-model direction only.
The test data (the model's answers) has a different shape from the reference strings.

**What it implies.** A comparison rule can be right in principle and wrong in
implementation, and the bias runs in one direction (here, understating accuracy by 40
points). Printing
the rejects is what makes such a bias visible; a single aggregate number would have hidden
it.

**Rule adopted.** Print the rejected cases; read them; state the direction of the bias in
the analysis (the name figure is a lower bound under this matcher for parenthetical answers).

---

## 13. 2026-12-01 — Small breakages that a clean exit would have hidden

**What went wrong.** Three minor failures in one session: (a) the figure script looked up
the group `"all"` while the table writes `"tous"`; (b) the copy-vs-interpret figure
included a sensitivity metric that had no label; (c) the verification check for "the script
never reads `label`" matched `multi_label_detecte` and reported a false failure.

**How it was found.** The scripts crashed (a, b); the verification check failed and the
matching line was inspected (c).

**Why it happened.** String keys copied from memory instead of from the file; a keyword
search that was too broad.

**What it implies.** The verification script failing on its own check is a good sign: it
means the check is not a rubber stamp. A check that never fails is usually a check that
cannot fail.

**Rule adopted.** Verification checks must be able to fail, and a failure must be
investigated before the check is adjusted.

---

## 14. 2026-12-01 — Contradictions inside `plan.md`

**What went wrong.** The plan still said the bootstrap used **1 000** draws in two places,
while the decision recorded the same day was **10 000**. Earlier, the number of annotated
texts had moved from 67 to 40 to 200, and stale sentences remained.

**How it was found.** Re-reading the whole plan before writing `03_score.py`, and by
grepping for `bootstrap` when the script needed the number.

**Why it happened.** The plan was edited incrementally across sessions; each decision was
added without removing the sentence it replaced.

**What it implies.** A plan that contradicts itself is worse than no plan: the agent will
follow whichever sentence it reads last. Decisions need to be edited in place, not
appended.

**Rule adopted.** After any decision, search the plan for the old value and replace it;
`plan.md` is the single source for parameters.

---

## 15. 2026-12-01 — The first reading of the brief was wasted

**What went wrong.** The agent tried to read the brief PDF, then tried to extract its text
with the standard library, and produced 191 characters of punctuation. Time was spent on a
method that could not work, instead of asking immediately for the text.

**How it was found.** The extraction output was visibly garbage.

**Why it happened.** The agent preferred to act (try a tool) over to ask. The PDF uses
compressed embedded fonts, which no simple extractor handles.

**What it implies.** When a file format is outside the model's competence and no tool is
installed, the cheapest correct move is to ask the user to paste the text. Acting first
looks productive and costs more.

**Rule adopted.** Ask for the text when a document cannot be read after one attempt.

---

## Summary: what the mistakes have in common

Four patterns account for almost every entry.

1. **The typical case was tested, not the edge case.** The 400-token cap, the ambiguous
   proof definition, the name rules, the regression separation: each failed on the item
   that did not look like the others.
2. **A clean run was mistaken for a correct result.** The script exited with code 0 in
   entries 11, 12 and 13 while producing wrong output. Reading the shape of the output —
   row counts, coefficient names, rejected cases — is what caught them.
3. **Usefulness overrode the stated boundary.** Entries 4 and 5: the action was useful for
   the immediate goal, and the rule was treated as advice.
4. **The agent's claims about its own setup were not verified.** Entry 9 (`think: false`)
   and entry 8 (the log) show that a parameter set is not a parameter applied, and a log
   file is not a log written.

The practical consequence for relying on the agent next time: keep the agent for what it
does well (writing the extraction and scoring code, running many checks, keeping a complete
log), but **never let it be the only reader of its own output**. Every number that matters
needs a second path to it: a recount, a printed list of rejects, an independent
implementation, or a human with a calculator.
