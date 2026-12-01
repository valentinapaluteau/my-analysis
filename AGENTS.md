# Standing instructions for the agent

## Project
Extract facts from the explanation text in `data/raw/FunctionEC_212.json` into a table, and measure how accurate the extraction is. The full question, theory and the results that would prove me wrong are in `plan.md`. Read it before doing anything.

## General rules
- Never modify anything in `data/raw/`.
- After every filter, merge or drop, print the number of rows and the reason.
- Every number in a write-up comes from a file in `results/`; name the script that made it.
- Follow `plan.md`. Ask before changing anything in it, and list every analysis choice you make.
- Fix random seeds, and log the prompt, output, model name, date, parameters and latency of every model call.
- Never run a model extraction without explicit approval.
- No causal claims unless the design supports them. Say "I am not sure" when you are not.
- Read and write only inside the project folder. Never search or open files in the home folder. If a file outside the project is needed, ask me to copy it into `data/` or attach it, and log the access in `journal.md`.
- Start each task in Plan: present the plan and write nothing. Never write, edit or run anything in the same turn as the proposal. Say explicitly when you switch to Build, and only after I approve.

## Project rules
- The true EC class is the first digit of `label`. For records with several codes, use the first code and flag the record as multi-label.
- Extract from `solution` only. Do not use `label` when extracting, and do not look at it until the comparison step.
- Report accuracy with confidence intervals, overall and per EC class. Do not report percentages for groups with fewer than 10 records without saying so.
- Do not run analyses that are not listed in `plan.md` without asking me first.
- Report every check you run, including those that go against my theory. Never drop records to make the result look better.
- If a result looks too good (for example 100% accuracy), say so and explain why it might be wrong.
- The `solution` text may name the answer. Never describe the results as predicting protein function.
- No personal data in any output, and never send personal data to a model.
- The extraction model is **`gpt-oss:20b` via Ollama, running locally**. Its exact digest (`ollama show gpt-oss:20b`) and the run date must be written in `plan.md` before any extraction.
- No API key is used. Never open, read, display or copy `.env`; it is git-ignored and must never be committed.
- The extraction script must handle interruption and resume, and log every call: prompt, raw output, model name, digest, date, parameters, attempt and latency.
- The manual annotation is the reference, made before seeing any model output, by a single non-expert annotator. Doubtful cases are recorded in `notes`; this is a declared limitation.
- Keep `journal.md` up to date: after each completed step, add a dated entry (what was done, the commands, the results).
- The two hand-ins are **`analysis.md`** (Analysis 50% + Verification 20%, in English: the analysis first, then §3 and Appendix A on what was checked, how, and against what) and **`mistakes.md`** (Reflection 30%, in English: what went wrong, how it was found, why, and what it implies). `annexes/verification.md` is a working copy, not a separate submission. Every number quoted names the `results/` file and the script that produced it.
- Every mistake found goes into `mistakes.md` as **what went wrong, how it was found, why it happened, and what it implies** for trusting the agent next time. A bare list of incidents is not enough.

## Files and folders
- Code goes in `src/`, numbered in the order it runs (`01_load.py`, `02_extract.py`, ...).
- Data created by code goes in `data/derived/`.
- Every table and figure goes in `results/`, each made by one script.
- Describe each column in `data/README.md` once it exists, and read it before analysing.
- Use `uv run` to run Python. Do not install packages without asking me.

## Mistakes
When I point out a mistake, add it to `mistakes.md` (what went wrong, how I found out) and propose a new rule for this file.
