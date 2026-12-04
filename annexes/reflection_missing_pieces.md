# Reflection — the missing pieces (working note)

**Not a hand-in.** Draft sentences taken from `mistakes.md` and the `results/` files, to
adapt into your own voice. Keep what sounds like you; change the rest.

---

## 1. The “why” — the 11 entries where it is absent

Add one sentence after “How I found out”, or at the end of “Where the agent went wrong”.

**2 — Name-comparison rules.** I treated “same enzyme” as obvious and never listed the ways
two strings can denote the same enzyme: an acronym, a leading article, a fusion, a
speculation.

**3 — Overlapping categories.** The taxonomy was built for coverage, not for mutual
exclusivity; I ran no confusion check before annotation, and I did not ask who was
annotating and with what help.

**5 — Build switch.** I treated approval of the previous step as covering the next actions;
the mode is not visible in the interface, so nothing forced the question.

**7 — Aliases.** The rule set has a boundary — too vague to accept, too explicitly
introduced by the text to reject — and the boundary cases had to be decided by judgement.

**8 — 400-token cap.** I chose the cap for the typical text and never tested it on the
longest one; the log problem is the standard interaction between buffering and `nohup`.

**9 — `think: false`.** I assumed a switch meant what its name says, and I checked one
response, not the session.

**10 — Regression.** The plan did not anticipate a predictor with a deterministic
relationship to the outcome; the software returned numbers instead of an error.

**12 — Name matcher.** I wrote the matcher from the reference side only, and never tested it
on the shape of the model’s answers.

**13 — Small breakages.** I copied string keys from memory instead of from the file, and my
keyword search was too broad.

**14 — Plan contradictions.** I edited the plan incrementally across sessions, adding each
decision without removing the sentence it replaced.

**15 — Brief reading.** I preferred to act — try a tool — over to ask; the PDF uses
compressed fonts that no simple extractor handles.

---

## 2. The “why” already there, but in the wrong place — 4 entries

Move these from “This implies” to a “Why” line.

**1 — `type_preuve`.** I wrote the rule from the texts I had seen and did not test it on the
two that break the format; I applied it and moved on.

**4 — Outside files.** Both reads were useful for the immediate task, and usefulness
overrode the boundary; I treated the rule as a preference, not as a constraint.

**6 — “This sequence”.** I wrote the question in ordinary language and did not test it
against a sentence that is true of a family but not of the sequence.

**16 — Starved server.** I read “no other heavy applications” as advice for you, not as a
condition of my own protocol; I did not check free memory before spawning the subagents.

---

## 3. The trust sentences — one per pattern

Put these at the end of each of the four patterns in the summary.

1. **Typical case, not edge case.** So I will trust the agent on the typical item and not on
   the edge case: the hard rows have to be given to it explicitly, and its failures read one
   by one.

2. **Clean run, wrong output.** I will trust the exit code as proof that the script ran, not
   that it is right: the shape of the output, the row counts and the printed rejects are the
   evidence.

3. **Usefulness over boundary.** I will trust it to optimise the immediate goal, not to
   respect a boundary that costs it time: the boundary has to be enforced outside the agent.

4. **Unverified self-report.** I will trust its code, not its account of its own setup: every
   parameter, log, file state or rate needs an independent check.

---

## 4. The opening (five sentences)

This document is the record of the mistakes made by the agent during the project. The agent
is `gpt-oss:20b`, run locally through Ollama on 2026-11-30; the task was to extract the EC
code, the enzyme name and the evidence type from 212 texts. The entries are in date order;
each one says what went wrong, how I found it, and what it implies. The last section looks
for the patterns across the 18 entries. Everything here comes from the journal, the JSONL
logs and the `results/` files.

---

## 5. The closing (five sentences)

Next time, I will delegate to the agent the work it can check itself: writing the extraction
and scoring code, running many checks, keeping a complete log. I will not delegate the
judgement: deciding that a rule is complete, reading the rejected cases, checking a
parameter on the output, stating that a file is unchanged, or quoting a rate. Every number
that matters will need a second path — a recount, a printed list of rejects, an independent
implementation, or a human with a calculator. The agent is reliable for the typical case and
for the work it can verify; it is not reliable for the edge case, the boundary, or its own
self-report. That is the trust I will place in it next time.

---

## 6. Entry 10 — the numbers to correct

The PDF currently says:

> The first run still produced coefficients (odds ratio 3.7e-13, p = 0.9996) and an AUC of
> 0.975 …

`results/04_model.csv` gives `code_explicite`: **OR 2.751e-21**, **p = 0.9994**, AUC 0.975.
The p 0.9996 is the p of `classe_1`, not `code_explicite`; the OR 3.7e-13 is not in any
`results/` file.

Replace with:

> The kept run still produced coefficients (odds ratio **2.75e-21**, p = **0.9994**) and an
> AUC of 0.975, which look like results but are artefacts.

And in “How I found out”, change “a p-value of 0.9996” to “a p-value of **0.9994**”.

---

## 7. The factual fixes, in one line each

- **Entry 16:** add “most likely, not proven: no memory log was taken”.
- **Pattern 2:** “Entries 10, 11 and 12 ran to completion with wrong output; entry 13 is the
  same family, caught by two crashes and one check that failed.”
- **Pattern 3:** “about two hours of retries and one wasted run”, not “a whole night”.
- **Entry 17:** “The second sentence was false for two files; the first was already
  inaccurate for them.”
- **Entry 1 heading:** add a dash — “`type_preuve` — the definition was not precise enough”.
- **Colons:** remove the space before the colon in English (“wrong:”, not “wrong :”).
