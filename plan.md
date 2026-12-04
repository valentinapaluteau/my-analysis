# Question, theory, and test

## Question

When a model extracts facts from scientific texts (EC code, enzyme class, enzyme name,
evidence type) to build a table, how reliable is the extraction, and which characteristics
of the text explain the errors?

## Theory

The model extracts well what is written explicitly and gets it wrong when the information
is implicit or ambiguous. Its errors are therefore not random; they depend on how the text
expresses the information. More precisely:

1. The EC code is extracted well when it is written as such in the text, and much less
   well when the text only names the class in words.
2. Multi-label cases and long or ambiguous texts produce more errors.
3. The "copy" columns (EC code) are more reliable than the "interpret" columns (evidence
   type, enzyme name).

## What would prove me wrong

1. **No difference by explicitness.** Accuracy is roughly the same (difference below 5
   percentage points, or not significant) with or without an explicit EC code in the text.
   The error would then not depend on the form of the text.
2. **Errors without structure.** A regression of the error (yes/no) on length, multi-label,
   presence of the code and class explains almost nothing. The errors would then be noise.
3. **Interpreting as well as copying.** The "interpret" columns are as reliable as the
   "copy" columns.
4. **The model goes beyond the ceiling.** It recovers the right code in cases where it is
   not written in the text. That would no longer be extraction but the model using outside
   knowledge, or a leak of information, and it would have to be flagged.

## Final project: what is graded (brief of 2026-11-05)

The *Individual AI Project Brief* (20595 Business Analytics, Abhinav Pandey, 5 November
2026) was read on **2026-12-01** (full text provided by the user; access to the Downloads
file logged in `journal.md`). Only the **final project** is graded: nothing produced during
the sessions is.

| Graded axis | What is expected | Weight |
|---|---|---|
| **Analysis** | The analysis fits the data and the question, and the results are interpreted correctly | **50 %** |
| **Reflection** | What went wrong, **why it went wrong**, and what that implies for **relying on the agent next time** | **30 %** |
| **Verification** | What you checked, **how**, and **against what**; evidence that the agent's output was tested **rather than accepted** | **20 %** |

The brief asks for **two things**: "your analysis, and a record of where the agent went
wrong and how you found out". The three graded axes therefore split as follows:

| Hand-in | File | Graded axes |
|---|---|---|
| **1. The analysis** | `analysis.md` / `analysis.pdf` (English) | Analysis 50 % |
| **2. Reflection and verification** | the user's reflection PDF + `annexes/verification_part.md`, merged into one PDF (English) | Reflection 30 % + Verification 20 % |

Consequences for this project:

- **Hand-in 1 — the analysis**: `analysis.md` / `analysis.pdf`, in **English**, **Analysis
  50 % only**. It has no verification section: a one-line pointer at the end of §2 says
  where the checks are. `analysis.pdf` is the submitted document.
- **Hand-in 2 — reflection and verification**: **Part 1 — Reflection** is the user's own
  reflection PDF (the 18 entries and the patterns); **Part 2 — Verification** is
  `annexes/verification_part.md`, rendered and merged after Part 1 into one PDF. The
  submitted document is the merged PDF. `mistakes.md` and `annexes/verification.md` are the
  working sources, **not submitted separately**.
- **Deadline: 6 December 2026.** Submission as early as possible, as soon as both hand-ins
  are complete. No page limit is given in the brief.
- **Every number in the analysis** comes from a file in `results/`, and the script that
  produced it is named (a rule already present in `AGENTS.md`).
- **Session outputs, not graded** (done unless stated, without delaying the three axes):
  the headline was recomputed without the agent (Numbers, 184/212); the same question was
  re-run in a **fresh session** with the same model on all 212 texts (2026-12-03, Part 2,
  §3.1 of the second document); the list of choices made without the user is in
  `annexes/choices_without_asking.md`. The **autonomous second analysis** was not done.
- **Allowed models** (brief p. 5): GLM-5.3-Flash Free, DeepSeek V4.1 Flash Free, GPT-OSS
  locally (Ollama), Google AI Studio, GitHub Copilot after disabling training. The project
  uses **GPT-OSS 20B locally** for extraction: no text leaves the laptop, no personal data
  is sent.
- **Fidelity to the brief on ideas**: the project belongs to idea 3, "Text into a table".
  The brief explicitly asks to know *how to verify the agent's work* and *what could go
  wrong*: those are the two axes graded at 20 % and 30 %.

## Data

- Source: `data/raw/FunctionEC_212.json` (read-only, never modified).
- 212 records; one record = one protein sequence + one explanation text (`solution`) + one
  `label` (EC code(s)) + `rubrics`.
- **Extraction is made only from `solution`.** `label` is used only at the comparison step.
  Variables derived from `label` (true class, multi-label) are created only after
  extraction.

## Extraction task (the table to produce)

For each record, produce a row with the following columns:

| Column | Type | Definition |
|---|---|---|
| `code_ec` | string or empty | 4-level EC code (e.g. `2.7.11.1`) if present in the text; otherwise `non trouvé`. If several codes, take the first and raise the `multi_label_detecte` flag. |
| `classe_ec` | integer 1–7 or empty | First digit of the extracted EC code; empty if `non trouvé`. |
| `nom_enzyme` | string or empty | Main name of the enzyme as written in the text; `non trouvé` if absent. |
| `type_preuve` | category or empty | **Strict definition** (see `codebook.md` §8): a passage that explicitly links a fact about the sequence to the enzyme/EC conclusion. Categories: `alignement`, `domaine`, `motif`, `site_actif`, `autre`, `aucune`. If several pieces of evidence: apply **first** the three questions of `codebook.md` §8.1, **then** keep the **first valid evidence** in reading order (§8.2 and §8.10). |

Constraints:

- Model: **`gpt-oss:20b` via Ollama, locally**. The **exact digest** of the model
  (`ollama show gpt-oss:20b`) and the **date** of the run are written in the "Extraction
  model" section below **before any extraction**.
- **A single pass**, temperature **0**, **seed 42** (`options.seed`, supported by Ollama).
- Identical prompt for all records, logged in full.
- The prompt explicitly forbids the use of outside knowledge: the model must copy what is
  written in `solution`.
- The model may answer **"non trouvé"** when the information is not present in the text.
  That answer is kept as it is, without turning it into an invented value.
- **Every call is logged**: prompt, raw output, model name, digest, date/time UTC,
  parameters (temperature, seed), attempt, latency and duration.
- **No API key is used** and nothing leaves the laptop. If a key became necessary, it would
  live in `.env` (git-ignored) and would never be opened, read, displayed or copied by the
  agent.
- The script handles **interruptions** (resume after a stop) and sends only `solution` to
  the local model: neither `label` nor personal data.
- Raw output + parsed output kept in `data/derived/`.

### Extraction model and logging

| Item | Value |
|---|---|
| Provider | **Ollama, locally** (no external service) |
| Model | **`gpt-oss:20b`** |
| Digest | **`f38aa0c53da5f8c49d08c43a99df24ff53167fe68e24664a7777288e7656fdfe`** (read on 2026-11-30 via `http://localhost:11434/api/tags`) |
| Short identifier (`ollama list`) | `f38aa0c53da5` |
| Ollama version | **0.40.19** |
| Architecture / parameters | `gpt-oss`, **20.9 B** |
| Quantisation | **MXFP4** |
| Size on disk | 13 793 441 566 bytes (≈ 13 GB) |
| Context | 131 072 tokens; embedding length 2880 |
| Template | `harmony` |
| Capabilities | completion, tools, thinking (`low` / `medium` / `high`) |
| Endpoint | `http://localhost:11434/api/generate` |
| Date of the run | **2026-11-30 (UTC)**, launch around **21:10 UTC** (22:10 local time) |
| Temperature | **0** (enforced by the script: the model default is **1**) |
| Seed | 42 (`options.seed`) |
| Passes | 1 |
| API key | **none** |
| Hardware | Apple M2, 16 GB RAM (the model takes ≈ 13 GB) |

- The digest and the date are **filled in above before any extraction** (project
  requirement); any extraction run with another digest must be reported as not
  reproducible.
- **Temperature**: `ollama show` reports `temperature 1` as the model's default parameter.
  The script therefore sends **explicitly** `options.temperature = 0` in every request: a
  request option takes precedence over the model parameter. Creating a derived model
  (`ollama create` with a Modelfile) would have changed the **digest**, which is ruled out.
- **Thinking: disabled** (`"think": false`), decision of 2026-11-30. The task is to copy
  what is written, not to reason; reasoning mode lengthens the answers, adds variance and
  complicates reproducibility. Leaving `medium` should have been logged as a parameter; it
  was not.
- **Other run parameters**: `num_ctx = 8192` (the `solution` texts are 328 to 4469
  characters; the native 131 072 context would waste the available RAM),
  `num_predict = 400`, no imposed `top_p`/`top_k`.
- **Reproducibility limit, to state in the write-up**: temperature 0 makes sampling greedy
  but **does not guarantee** bit-identical outputs (order of computations, prompt cache,
  Metal backend). Reproducibility rests on the digest, the Ollama version and the logged
  parameters, not on a promise of perfect determinism.
- The weights are **fixed**: unlike an API, the model cannot be redirected to a newer
  version. Reproducibility depends on the logged digest and the Ollama version.
- Files: `data/derived/extractions_raw.jsonl` (one line per call, append-only) and
  `data/derived/extractions.csv` (parsed table).
- **Resume**: on restart, `row_id`s already present in the JSONL are skipped.
- **Duration**: no rate limit, but the run is long (a 20 B model on 16 GB of RAM). Run it
  overnight, lid open, on mains power, with `caffeinate -i` and `nohup` to survive the
  session closing. Clean stop and resume possible.

### Launch and control procedure

- **Guard rail**: `src/02_extract.py` runs in **simulation** by default and calls the model
  only with `--execute`. Options: `--limit N`, `--rows 10,14,40`, `--timeout`.
- **Before any call**, the script reads `GET /api/tags` and `GET /api/version` and compares
  them with the digest and version recorded above. A **digest** mismatch = immediate stop,
  no call, no option to bypass it. A **version** mismatch = stop, unless
  `--allow-version-mismatch` (the mismatch is then logged line by line).
- **Frozen prompt**, template hash:
  `7e97e2721f159f80a9ac4ffab4c1f8aba24a9440a841b4861c69b27ae9ec9138`. Every JSONL line
  carries that hash; the script refuses to mix two prompts or two digests in the same file
  (the old JSONL must be moved, never overwritten).
- **Log**: one line **per attempt**, with the full prompt, raw output, model, digest, Ollama
  version, UTC date, parameters, attempt, latency, response metadata, status and error.
  `flush` + `fsync` after each line.
- **Resume**: a successful `row_id` (same template, same digest) is skipped; a `row_id`
  that only failed is retried.
- **Robustness**: 3 attempts per text, pauses of 5 s then 15 s; output constrained to JSON
  (`format = "json"`); `keep_alive = "30m"`; timeout 900 s per call.
- **Documented exception**: if a text exceeds the 400-token cap (`done_reason = length`,
  truncated JSON) after 3 attempts, it is re-run **alone** with a higher `--num-predict`.
  The difference is logged in the JSONL (`parameters` field) and in `journal.md`; the text
  stays counted in the analysis. **No text is dropped.**
- **Thinking, confirmed reservation**: `"think": false` is indeed sent, but it does not
  suppress reasoning. On the retry of row 160, Ollama returned **1022 characters** in the
  `thinking` field (`done_reason = stop`, `eval_count = 405`) although `think = false`. On
  the first 215 attempts, **1** generated 400 tokens with an empty answer. The
  `thinking_chars` field was added only at the end of the first run, so that session cannot
  say how often the model reasoned. The second (fresh) session, with the same digest, prompt
  and parameters, logged reasoning on **218 of 218** model responses (138–1 626 characters,
  median 436). Consequence to state in the write-up: reasoning is **not** disabled, and it
  was **not suppressed at all** in the second session; the extracted codes were identical
  anyway (**212/212**), so the copy column is robust to it, while a causal link to the 23
  evidence-type differences is **not** established.
- **Validation sequence** (decided on 2026-11-30):
  1. **3 texts** (rows 1–3) — done on 2026-11-30: 3/3 exact on the four columns, no
     parasitic reasoning, clean JSON. Details in `journal.md`.
  2. **2 texts** (rows 4 and 5), including **row 5, without an explicit EC code**: the case
     where the model could invent a code. **Stop criterion**: if the extracted code is not
     written in the text, stop and revise the prompt before any full launch.
  3. **207 remaining texts**, overnight, with `caffeinate -i` and `nohup`.
- **Observed throughput**: ≈ 3 tokens/s, **31 to 64 s per text** once the model is loaded
  (49 s initial load). **Achieved**: 207 texts in **132.8 min** (≈ 38 s per text), from
  2026-11-30 21:09:58 UTC to 23:22:45 UTC. The run log may stay empty for a while: Python
  buffers its output when redirected. The **JSONL is authoritative** (written and `fsync`ed
  after each call); the script has been set to line-by-line output since 2026-11-30, but the
  run in progress started before that setting.
- **Full launch command**:
  `nohup caffeinate -i uv run python src/02_extract.py --execute > data/derived/extraction_run.log 2>&1 &`
- **Date**: the full launch takes place on **2026-11-30 around 21:10 UTC** (22:10 local
  time). The run may continue **after 00:00 local time** (23:00 UTC) and even after 00:00
  UTC if it is slower than expected: the reference date is that of the **launch**, and each
  JSONL line carries its own UTC timestamp. No update is needed along the way; only a
  resume on another day would require updating the "Date of the run" row.

### Handling of "non trouvé" answers

- "non trouvé" answers are **kept as they are** (no invented value, no imputation).
- **EC code**: the `label` exists for all 212 records; a "non trouvé" answer is therefore
  counted as an **extraction error**.
- **`nom_enzyme` and `type_preuve`**: judged on the **200** annotated texts. "non trouvé"
  is **correct** if the fact is genuinely absent from the text (to be noted in the
  annotation sheet), **incorrect** otherwise.
- **Equivalence for `type_preuve`**: the model answer "non trouvé" is considered **correct**
  if the annotation is `aucune` (no evidence under the strict definition).
- The **"non trouvé" rate** is reported separately — it is information in itself.

## Explanatory variables (characteristics of the text)

Computed **in a separate script, after** extraction (unless stated otherwise):

| Variable | Proposed definition |
|---|---|
| `code_explicite` | The exact EC code of the `label` appears as a substring in `solution`. |
| `classe_en_mots` | `solution` contains a class word (oxidoreductase/transferase/hydrolase/lyase/isomerase/ligase/translocase). |
| `longueur_texte` | Number of characters in `solution` (use the log in the regression). |
| `multi_label` | `label` contains several codes (project rule: first code + flag). |
| `ambiguite` | **Approximation**: the text mentions ≥ 2 distinct EC codes, or ≥ 2 different classes. It is only an indirect indicator of the real ambiguity of the text. |
| `classe_reelle` | First digit of `label`. |

## Planned analyses

1. **`01_load.py`** — load, validate (212 rows, 6 fields, types), check that no unexpected
   missing value exists; produce `results/01_overview.csv` (counts, missing values). Print
   the number of rows and the reason at each filter.
2. **`02_extract.py`** — **written on 2026-11-30** (detailed procedure in "Launch and
   control procedure"). Run **`gpt-oss:20b` via Ollama, locally** (digest and date recorded
   in `plan.md` before launch; 1 pass, temperature 0, seed 42) on the 212 `solution` texts.
   Log **prompt, raw output, model, digest, date, parameters, attempt and latency** in
   `data/derived/extractions_raw.jsonl`; write `data/derived/extractions.csv`. Handle
   interruption and resume; no API key. **Do not run without explicit approval.**
3. **`03_score.py`** — compare with `label`, **without any model call**. Rules:
   - **Headline number**: accuracy of the **4-level EC code** (decision of 2026-12-01),
     compared with the **first code** of the `label` (project rule), over the **212**
     records. This is the headline figure of the analysis.
   - **Secondary**: accuracy of the **EC class** (first digit), same rule.
   - **Text/label disagreements**: if the extracted code is written in `solution` but
     differs from the first code of the `label`, it is **counted as an error** (the
     reference remains the `label`) **and listed separately** in
     `results/03_text_label_disagreements.csv`.
   - **Multi-label sensitivity**: "the extracted code matches **any** code of the `label`",
     reported only as a robustness check.
   - **Groups**: overall, by true EC class (1–7), by `code_explicite` (yes/no). Any group of
     **fewer than 10** is flagged in the `note` column (classes 4 and 7).
   - **Reweighting**: `(195/212) × p_with + (17/212) × p_without`, **never** a simple mean
     over the 200, with a **stratified bootstrap** (10 000 draws, seed 42).
   - **95 % CI**: **Wilson** for each proportion; stratified bootstrap for the reweighted
     rate.
   - **"non trouvé"**: rate reported separately (code and name); it is not a missing value
     but an answer, counted as an error for the code.
   - **Outputs**: `results/03_accuracy.csv`, `results/03_comparisons.csv` (differences
     between groups with CI), `results/03_text_label_disagreements.csv`.
   - **No row deletion**, no causal test, no regression (that is `04`).
4. **`04_errors.py`** — logistic regression of the error (yes/no) on `code_explicite`,
   `log(length)`, `multi_label`, `classe_reelle`; report coefficients, CI, AUC, pseudo-R²,
   and the number of errors (events). Write `results/04_model.csv`.
5. **`05_sample.py`** — draw the **stratified sample of 40 texts** for manual annotation
   (fixed seed): **the 17 without an explicit code** + **23 drawn from the 195** with an
   explicit code. **Six row_ids are forced** into the sample because they were already
   reserved for the annotation: **2, 5, 8, 9, 10, 12** (4 in the stratum with a code, 2 in
   the stratum without). Write the annotation sheet `data/derived/manual_annotation.csv`
   (reference values to be filled in by hand for `nom_enzyme` and `type_preuve`). Write
   `results/05_sample.csv` (composition of the sample). **First drawing stage**: the
   complement of 160 is drawn by `08_sample_160.py`.
6. **`06_reader.py`** — generate `annotation_reader.html`: one card per text of the sample
   (`row_id` + full `solution`). **No `label`, no model output**; reads only
   `data/derived/manual_annotation.csv`.
7. **`07_import_annotations.py`** — import the CSV export of the manual annotations
   (Numbers), normalise the values (`yes`/`oui`, `None`/`aucune`, `alignment`/`alignement`,
   `site actif`/`site_actif`…), take `solution` from the raw JSON and check consistency
   (40 `row_id` identical to `05_sample.csv`, `preuve_presente` consistent with
   `type_preuve`, etc.). Apply the **approved corrections**
   (`data/derived/manual_annotation_corrections.csv`, after checking the old value) and
   load the **explicit aliases** (`data/derived/name_aliases.csv`). Write
   `data/derived/manual_annotation.csv` (normalised sheet),
   `results/07_annotation_audit.csv` (raw and normalised values, aliases, corrections and
   flags) and `results/07_annotation_counts.csv` (counts by value and by stratum).
   Uncorrected inconsistencies are **flagged, never silently corrected**.
8. **`08_sample_160.py`** — draw the **160 additional texts** to reach **200 annotations**,
   as the brief requires (page 3: "200 items you labelled yourself before seeing any model
   labels"). Composition: the **17 without a code** are already all annotated (stratum
   exhausted); **160 of the 172** records with a code not yet annotated are drawn (seed 42);
   **12 stay outside the sample**. Write `data/derived/manual_annotation_160.csv` (sheet to
   fill in, with no information derived from the `label`) and `results/08_sample_160.csv`
   (composition).
9. **`09_reader_160.py`** — generate `annotation_reader_160.html`: one card per text of the
   complement (`row_id` + full `solution`), plus a reminder of the rules. **No `label`, no
   model output**.
10. **`10_merge_annotations.py`** — merge the **40** and the **160** into **200** rows,
    check the absence of duplicates, the uniqueness of `row_id` and the completeness of the
    columns, then apply the same checks as `07_import_annotations.py` (normalisation,
    approved corrections, explicit aliases). Write `data/derived/manual_annotation_200.csv`,
    `results/10_annotation_audit.csv` and `results/10_annotation_counts.csv`.
    **Real source (2026-11-24)**: the entry of both batches was made in Numbers, outside
    the folder; the script therefore reads the **exports** (`manual_annotation_export.csv`
    and `manual_annotation_160_export.csv`) and **regenerates** the sheet
    `manual_annotation_160.csv` (previously empty on disk), with an equality check against
    the 160 corresponding rows of the 200 sheet.
10b. **`10b_alias_candidates.py`** *(added on 2026-11-24)* — extract from `notes` the name
    aliases **explicitly introduced** ("also known as", "also name ok"…), propose a verdict
    (accept / to settle / reject / identical) with a reason, and write
    `results/10b_alias_candidates.csv` and `results/10b_alias_counts.csv`. It **never**
    modifies `name_aliases.csv`: the annotator validates.
10c. **`10c_batch_consistency.py`** *(added on 2026-11-24)* — check that the two batches
    were annotated in the same way: exact Fisher test on `preuve_presente` × batch,
    difference and 95 % CI (Newcombe), distribution of `type_preuve` (chi-square, with a
    warning about sparse cells), descriptive lengths. Write
    `results/10c_batch_consistency.csv`. **No test on `label`.**
10d. **`10d_apply_aliases.py`** *(added on 2026-11-24)* — apply the aliases approved by the
    annotator to `data/derived/name_aliases.csv` (idempotent, keeps existing aliases) and
    trace the decisions in `results/10d_alias_decisions.csv`.
11. **`11_interpreting.py`** — compare the accuracy of the "copy" vs "interpret" columns
    **on the 200 annotated texts**, with CIs. The sample being stratified, the overall rate
    is **reweighted** according to the formula below (never a simple mean over the 200).
    Analyse `type_preuve` with the **6 categories** then, as a **sensitivity check**, with
    `motif` + `site_actif` merged (5 categories). Write `results/11_columns.csv`.
12. **`12_ceiling.py`** — among the records without an explicit code, count how many
    correct codes were extracted (test of point 4 of "what would prove me wrong"). Write
    `results/12_ceiling.csv`.
13. **`13_figures.py`** — figures: accuracy by group with CI, distribution of errors by
    class, length ↔ error relation. Write into `results/`.

### Reweighting of the stratified sample (explicit calculation)

This reweighting concerns **only** the columns measured on the 200 texts (`nom_enzyme`,
`type_preuve`). The EC code is measured on the 212 records: it is **not** reweighted.

Notation:

- `p_with` = observed accuracy on the 183 texts **with** an explicit code;
- `p_without` = observed accuracy on the 17 texts **without** an explicit code;
- `N_with` = real number of records with a code in the dataset;
- `N_without` = real number of records without a code;
- `N = N_with + N_without`.

Expected values: `N_with = 195`, `N_without = 17`, `N = 212`. **To be rechecked by
`01_load.py`** and logged; if the counts differ, use the real counts.

**Coverage**: the sample of 200 covers **17/17** of the cases without a code and **183/195**
of the cases with a code (93.8 %). Reweighting therefore remains necessary, but its effect
is small; it is kept on principle and to stay valid if texts are set aside.

**Formula of the reweighted overall rate:**

```
rate_reweighted = (N_with / N) × p_with + (N_without / N) × p_without
```

that is, with the expected values:

```
rate_reweighted = (195/212) × p_with + (17/212) × p_without
                ≈ 0.9198 × p_with + 0.0802 × p_without
```

**Explicit prohibition**: do not compute a simple mean over the 200
(`(183×p_with + 17×p_without)/200`), which overweights the cases without a code and
distorts the rate.

**Confidence interval**: **stratified** bootstrap — 10 000 resamples with replacement
**within each stratum**, weights `N_with/N` and `N_without/N` held fixed, seed 42.

**Reporting**: the non-reweighted rate may be displayed, but always labelled "stratified
sample, not representative of the dataset".

### Sensitivity check: `motif` + `site_actif`

The annotator reported **hesitating between `motif` and `site_actif`** every time she used
one of the two categories. To avoid making the result depend on that boundary,
`11_interpreting.py` produces **two analyses**:

1. **Main analysis**: the 6 categories (`alignement`, `domaine`, `motif`, `site_actif`,
   `autre`, `aucune`), as annotated.
2. **Sensitivity analysis**: `motif` and `site_actif` merged into one category
   `motif_ou_site_actif` (5 categories). If the conclusion changes between the two, it is
   declared **fragile** and both versions are reported.

## Contradiction criteria (operationalised)

- **Point 1**: difference in accuracy between `code_explicite=oui` and `no`, with a 95 %
  CI. Contradiction if the difference < 5 points **or** if the CI of the difference
  contains 0.
- **Point 2**: AUC of the regression ≤ 0.60 and no significant predictor.
- **Point 3**: difference < 5 points between "copy" and "interpret" columns (with CI).
- **Point 4**: at least one correct code extracted while it is absent from the text.

## Power and limits (to read before interpreting)

- The group "without an explicit code" is **small** (about 17 records out of 212, to be
  rechecked by `01_load.py`). An absence of significant difference in that group may
  therefore come from lack of power, not from a real absence of effect. This point must be
  stated explicitly in the write-up.
- If accuracy is very high, the number of errors will be small: the logistic regression may
  be unstable (few events per variable). In that case, supplement it with descriptive rates
  with CIs and exact tests (Fisher).
- **`nom_enzyme` and `type_preuve`**: no direct ground truth in the file → **manual
  annotation of 200 texts** (17 without a code + 183 with a code). Results will concern only
  that sample and will not be generalised without reservation.
- The sample of 200 is **stratified and therefore not representative** of the dataset (the
  cases without a code are over-represented). Any overall rate computed on that sample must
  be reweighted to the real proportions (195 with a code / 17 without) or presented as
  specific to the sample.
- The "with code" group has **183 texts**: the CIs are acceptable, but the **subgroups by
  EC class** remain small; any group of fewer than 10 records must be flagged as such.
- **Annotator bias (declared and accepted).** `nom_enzyme` and `type_preuve` are judged by
  **one person, not an enzymology expert**, with no second annotator: the ground truth is
  therefore **subjective**. Doubtful cases are flagged in the `notes` column of
  `manual_annotation_200.csv` (and of the two sheets that compose it). This bias is accepted
  for testing the project's rules, but it forbids presenting those two columns as objective
  truth. No inter-annotator agreement coefficient (kappa) can be computed.
- **Local model (Ollama).** The weights are **fixed**: no silent redirection to a newer
  version, unlike an API. Reproducibility depends on the logged **digest** and the Ollama
  version.
- **Machine resources.** `gpt-oss:20b` takes ≈ 13 GB out of 16 GB of RAM: the machine will
  be slow during the run, and other applications may cause swapping. Launch overnight,
  without other heavy applications, on mains power, lid open.
- **No external transfer.** The `solution` texts do not leave the laptop: a privacy
  advantage compared with an API, to be mentioned in the write-up.
- **Possible external checking.** The annotator reported having sometimes checked cases with
  an external model (Claude). This is logged as a limit: the independence of the ground
  truth is **not total** for those cases, and it is not possible to know which ones. The
  results on `nom_enzyme` and `type_preuve` are therefore **exploratory**.
- **`motif` / `site_actif` ambiguity**: unstable boundary (the annotator hesitated in both
  directions). A sensitivity analysis merges the two categories; if the conclusions diverge,
  they are declared fragile.
- **Corrections and aliases (2026-11-23, completed on 2026-11-24)**: 3 approved corrections
  (rows 5, 43, 67) applied through `data/derived/manual_annotation_corrections.csv`; row 40
  confirmed (hypothetical name → no name). **123 explicit aliases** on **79 rows** listed in
  `data/derived/name_aliases.csv`: 46 from the 40 batch, then 77 extracted from the `notes`
  of the 160 batch by `10b_alias_candidates.py` and validated one by one
  (`results/10d_alias_decisions.csv`). Any new inconsistency flagged by the audit must be
  settled before the analysis.
- `ambiguite` is an **approximation** (≥ 2 EC codes or ≥ 2 classes cited): it may miss
  ambiguities without multiple codes and wrongly flag clear texts that cite several codes.
  Results concerning it will be presented as indicative.
- 13 records are multi-label (to be rechecked): small groups, results to be interpreted with
  caution.
- No causal claim: associations between text form and errors are described.

## Settled decisions (blocking)

1. **Which model does the extraction?** — **DECIDED (2026-11-24): `gpt-oss:20b` via Ollama,
   locally**, a single pass, temperature 0, seed 42. The **exact digest** of the model and
   the date will be written in the "Extraction model" section before any extraction.
   **Change from 2026-11-23**: the user no longer has an API key and prefers a local model.
   Google AI Studio was allowed (brief page 5) but requires a key and a transfer of the
   texts; Ollama uses neither key nor quota and keeps the texts on the machine.
   **Trade-off**: ≈ 14 GB of disk and a 16 GB RAM machine, hence a slow run, to be done
   overnight. **No extraction had been launched.**
2. **Ground truth for the "interpret" columns** (`nom_enzyme`, `type_preuve`) — **DECIDED:
   manual annotation of 200 texts** (brief page 3; decision of 2026-11-23), **stratified**
   sample drawn with a fixed seed: **the 17 without an explicit code + 183 of the 195 with
   an explicit code**, including **6 forced row_ids** (2, 5, 8, 9, 10, 12). Drawing in two
   stages: 40 by `05_sample.py` (17 without a code + 23 with a code), then 160 by
   `08_sample_160.py` (from the 172 remaining with a code; 12 stay outside the sample).
   Sample still not representative; reweighting necessary for any overall rate.
   **Enzyme-name comparison rule**: see the dedicated section below.
3. **Definition of `ambiguite`** — **DECIDED and accepted**: ≥ 2 distinct EC codes or
   ≥ 2 classes cited. **It is an approximation**: the real ambiguity of a text can exist
   without several codes (vague formulations, negations, uncertainties), and several codes
   can be cited without the text being ambiguous. To be treated as an imperfect indicator,
   not as an exact measurement.

## Size of the annotated sample — 200 (decision of 2026-11-23)

The brief (page 3) asks for **200 items annotated by hand** before seeing any model output:
"If a model labels text: `codebook.md` with your categories and examples, and 200 items you
labelled yourself before seeing any model labels."

**Composition retained: 200 = 17 + 183.**

| Stage | Stratum without a code | Stratum with a code | Total |
|---|---|---|---|
| `05_sample.py` (already annotated) | 17 | 23 | 40 |
| `08_sample_160.py` (to be annotated) | 0 (stratum exhausted) | 160 | 160 |
| **Total** | **17 / 17** | **183 / 195** | **200** |

- The "without code" stratum has only **17** records: it is therefore **entirely** included,
  and no text can be added to it.
- **12** records with a code remain outside the sample (195 − 183).
- The sample remains **stratified** (cases without a code over-represented: 8.5 % of the
  sample against 8.0 % of the dataset): reweighting is still applied.
- Earlier mentions of "67 texts" then "40 texts" were intermediate stages; **the plan
  retains 200**.

## Enzyme-name comparison rule

An extracted name is judged **correct** if, after normalisation, it designates the same
enzyme. Only these differences are tolerated:

1. **Case**: irrelevant, on a letter as on the whole name (`Histidine Kinase` ≡
   `histidine kinase`).
2. **Punctuation**: irrelevant. Dashes, commas, slashes, dots and spaces are
   **equivalent** (`1,4-beta-xylanase` ≡ `1-4-beta xylanase` ≡ `1/4 beta xylanase`). One
   punctuation mark more or less never makes a name incorrect.
3. **The word `protein` / `protéine`**: its presence or absence changes nothing (e.g.
   `histidine kinase` ≡ `histidine protein kinase`).
4. **Initial article `The`**: `The Kinase` ≡ `Kinase`. The articles `the` / `a` / `an` at
   the start of a name are ignored (confirmed: "The" changes nothing).
5. **Full name + acronym / explicit alias**: if the text writes
   `tau-tubulin kinase 1 (TTBK1)`, then `tau-tubulin kinase 1`, `TTBK1` and
   `tau-tubulin kinase 1 (TTBK1)` are **all correct**. Same rule for several aliases:
   `catalase (KatA, DR1998)` accepts `catalase`, `KatA` or `DR1998`. Aliases **explicitly
   introduced** by the text are also accepted (`also known as`, `also called`, `a.k.a.`,
   `other name`, `X is acceptable`, `formerly`). The equivalence must be **established by
   the text** (or by the `notes` copying it), not by outside knowledge. The annotation keeps
   the **first term**; aliases are listed in `data/derived/name_aliases.csv`. If the
   reference contains `(…)`, the form **without the parenthesis** is also accepted
   (`mRNA capping enzyme large subunit (E1)` ≡ `mRNA capping enzyme large subunit` ≡ `E1`).
   **Several aliases = several accepted answers**, all equally correct: the aim is to leave
   the model every form the text allows. An alias is never the name retained for the
   annotation, so accepting it **does not change** `nom_enzyme_ref` and cannot "improve" the
   reference: it only widens the set of answers counted as correct.
6. **Protein fusion**: the annotation must contain **the whole fusion**. The separators
   `,` / `and` / `And` / `AND` / `-` / `/` are equivalent; **all components are required**.
   E.g. `TNNI3K and FPGT` ≡ `TNNI3K, FPGT` ≡ `TNNI3K-FPGT`; `TNNI3K` alone is **incorrect**.
   The order of components is not penalised (confirmed).
7. **Hypothetical name**: if the name is not asserted but **proposed as a hypothesis** (`may
   be`, `might be`, `could be`, `appears to be`, `suggests`, `possibly`, `likely`, `we
   hypothesize`), then there is **no name**: `nom_present = non`,
   `nom_enzyme_ref = non trouvé`. Exception: `putative X` is treated as the name `X`
   (standard usage), with a mention in `notes`.

Is **incorrect**:

- a **missing word** (name too vague: `kinase` alone is not `histidine kinase`) — except for
  the word `protein`/`protéine`, leading articles and the equivalent forms listed above;
- a different enzyme, an invented name, or a mere enzyme class;
- a single component of a fusion.

Any other difference (synonyms not explicitly given by the text, abbreviations not
introduced, spelling) is **not** accepted automatically: the case is flagged for a human
decision. Aliases explicitly given by the text are accepted through
`data/derived/name_aliases.csv`; the reference remains the **first term**.

Planned implementation: lowercase (case ignored everywhere) → removal of leading articles →
**all punctuation replaced by a space** (dashes, commas, slashes, dots, parentheses) →
removal of the `protein`/`protéine` tokens → comparison of the remaining word sequences; for
a name, comparison with the reference **and** with **all** explicit aliases of the row, each
being an equally correct answer; for fusions, comparison of the **set** of components.

## Settled analysis choices

1. Extraction from `solution` only; `label` hidden until the comparison.
2. One row per record; multi-label = first code + flag.
3. Overall and per-class accuracy with 95 % CIs; groups < 10 flagged.
4. Logistic regression with `code_explicite`, `log(length)`, `multi_label`, `classe_reelle`.
5. `ambiguite` defined as ≥ 2 distinct EC codes or ≥ 2 classes cited — an **accepted
   approximation**, not an exact measure of textual ambiguity.
6. Non-extracted codes treated as errors (not as missing values).
7. The 17 cases without an explicit code are kept (no deletion).
8. Ground truth for `nom_enzyme` and `type_preuve`: manual annotation of **200 texts** (17
   without an explicit code + 183 with a code), drawn in two stages by `05_sample.py` then
   `08_sample_160.py` (seed 42), with **6 forced row_ids** (2, 5, 8, 9, 10, 12).
9. Enzyme-name comparison: normalisation of case + dashes + removal of `protein`/`protéine`,
   article `The` ignored, explicit aliases accepted, complete fusions (any order); any other
   difference = incorrect (see dedicated section).
10. Extraction model: **`gpt-oss:20b` via Ollama (local)**, digest and date recorded in
    `plan.md` before launch; 1 pass, temperature 0, seed 42; "non trouvé" answers kept and
    handled under the dedicated rule. Every call is logged (prompt, output, model, digest,
    date, parameters). No API key.
11. Annotation sample: seed 42, **17 without a code + 183 with a code = 200**
    (`05_sample.py` then `08_sample_160.py`), including 6 forced row_ids; sheets
    `data/derived/manual_annotation.csv` (40) and `manual_annotation_160.csv` (160), merged
    into `manual_annotation_200.csv`, with no information derived from the `label`.
12. Reweighting of the columns measured on the 200 texts: formula
    `(N_with/N) × p_with + (N_without/N) × p_without`; CI by stratified bootstrap (10 000
    draws, seed 42). No simple mean over the 200.
13. The EC code is not reweighted (measured on the 212).
14. The annotation readers (`annotation_reader.html` for the 40, `annotation_reader_160.html`
    for the 160) are generated from the corresponding sheets and contain only `row_id` +
    `solution`: neither `label` nor model output.
15. `type_preuve` follows the **strict definition** of `codebook.md` §8 (a fact about the
    sequence explicitly linked to the enzyme/EC conclusion; 3 control questions). If several
    pieces of evidence: apply **first** the three questions of `codebook.md` §8.1, **then**
    keep the **first valid evidence** in reading order; the others go into `notes`.
16. For `type_preuve`, the annotation does not use `non trouvé`: `aucune` means "no evidence
    under the strict definition". The model answer "non trouvé" is correct if the annotation
    is `aucune`.
17. **Names — equivalent forms**: full name + acronym / **explicit** alias (all forms
    accepted, annotation = first term), initial article `The` ignored, fusion = all
    components with equivalent separators (order not penalised), hypothetical name = no
    name. Detail in the section "Enzyme-name comparison rule".
18. **Manual annotation by a single person**: annotator bias declared and accepted for
    testing the rules; no inter-annotator kappa; results on `nom_enzyme` and `type_preuve`
    presented as **exploratory**.
19. **`motif` / `site_actif` sensitivity**: main analysis with 6 categories + merged analysis
    with 5 categories; any divergence is flagged.
20. **Import of annotations**: values are normalised; **approved corrections** are applied
    through `manual_annotation_corrections.csv` (with a check of the old value); other
    inconsistencies are **flagged** in `results/07_annotation_audit.csv`, never silently
    corrected. `solution` is taken from the raw JSON, not from the Numbers export.
21. **Explicit aliases**: aliases introduced by the text (parentheses, "also known as", "X
    is acceptable"…) are **accepted** as model answers; they are listed in
    `data/derived/name_aliases.csv`. The reference always keeps the **first term**.
22. **Numbering**: `07_import_annotations.py` inserted; the following analyses are
    `11_interpreting.py`, `12_ceiling.py`, `13_figures.py`, with the corresponding result
    files (`11_columns.csv`, `12_ceiling.csv`, figures in `results/`). The annotation steps
    added on 2026-11-24 slot in as `10b_` (candidate aliases), `10c_` (consistency between
    batches) and `10d_` (application of approved aliases), so as not to take a reserved
    number.
23. **Annotation corrections**: the approved corrections (rows 5, 43, 67) are in
    `data/derived/manual_annotation_corrections.csv` and applied by
    `07_import_annotations.py` after checking the old value. Row 40 is confirmed:
    hypothetical name → no name, evidence `motif` kept.
24. **Headline number (2026-12-01)**: accuracy of the **4-level EC code**, compared with the
    **first code** of the `label`, over the **212** records. The reweighted rate of the
    200-text sample is a **consistency check**, not the headline number.
25. **Implementation of the name comparison (2026-12-01)**: the extracted name is correct if
    it **contains all the words** of the reference name (any order), after removing
    parentheses, the glosses `also known as` / `also called` / `a.k.a.` / `formerly` and the
    `from …` qualifiers. A **vaguer** name is incorrect (`kinase` ≠ `histidine kinase`); a
    more precise name, with an identifier or a species in parentheses, remains correct (rule
    5 above). The script prints the list of rejected names, read one by one.
26. **Regression (2026-12-01)**: the planned specification is in **perfect separation**
    (`code_explicite = non` → 17 errors out of 17): the maximum-likelihood estimate
    diverges, and the software still returns **artificial** coefficients (OR 2.7e-21,
    p = 0.9994, AUC 0.975). With 10 parameters for 28 errors (2.8 events per parameter) the
    model is **not identifiable**, not merely imprecise. The script declares it **not
    estimable** (`status = separation`) instead of publishing those coefficients, estimates
    a **reduced model** (length + multi-label) and adds the **exact tests** planned for few
    events. The "class 3" indicator is a **sensitivity check**, not the main model.
27. **Additional result files (2026-12-01)**, all descriptive and with no model call:
    `02b_extraction_summary.csv` (counts and latencies), `04_tests_exacts.csv` (Fisher),
    `11_comparisons.csv` (paired comparisons), `11_type_preuve_confusion.csv` (confusion
    matrix), `13_figure_data.csv` (plotted numbers), `14_verification.csv` (15 checks),
    `14_headline_check_export.csv` (212 rows for a human recount). None replaces a planned
    file. **Kept**: decision of the user on 2026-12-01, after it was reported that they had
    been produced without prior approval.
28. **What is not done**: no causal analysis, no imputation, no row deletion, no new model
    call without explicit approval.
