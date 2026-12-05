# Project journal — my-analysis

## 2026-11-19 — Project set-up and first data report

- OpenCode and uv installed.
- Folder structured with the dataset inside (`data/raw/FunctionEC_212.json`).
- First data report produced by the agent in Plan mode.

### Manual check of the report (3 claims)

Three figures from the report were checked by hand in the terminal:

1. **212 records.**
   Command: `cd ~/my-analysis` then
   `uv run python -c "import json; d = json.load(open('data/raw/FunctionEC_212.json')); print('records:', len(d))"`
   Result: `records: 212` ✓

2. **145 distinct labels**, and the most frequent label `EC2.7.11.1` appears **10 times**.
   Command:
   `uv run python -c "import json, collections; d = json.load(open('data/raw/FunctionEC_212.json')); c = collections.Counter(r['label'] for r in d); print('distinct labels:', len(c)); print(c.most_common(6))"`
   Result: `distinct labels: 145` and `[('EC2.7.11.1', 10), ('EC2.3.2.27', 7), ('EC5.2.1.8', 5), ('EC3.1.3.48', 5), ('EC3.2.1.4', 5), ('EC3.6.4.13', 4)]` ✓

3. **2 records have an empty `rubrics` list.**
   Command:
   `uv run python -c "import json; d = json.load(open('data/raw/FunctionEC_212.json')); print('empty rubrics:', sum(1 for r in d if r['rubrics'] == []))"`
   Result: `empty rubrics: 2` ✓

Conclusion: the three claims checked are exact.

## 2026-11-19 — Journal rule

- A rule added to `AGENTS.md` (section *Project rules*): keep `journal.md` up to date after
  every completed step.
- The journal is updated by the agent, on request or automatically under that rule.

## 2026-11-19 — Writing `plan.md`

- Version adapted to the dataset written in `plan.md`: question, theory, contradiction
  criteria, extraction schema, text variables, planned analyses (`01_load.py` to
  `08_figures.py`), power limits.
- Original idea ("prices, dates, firm features") unsuitable for the dataset; replaced by:
  EC code, EC class, enzyme name, evidence type.
- Blocking points identified and left pending: choice of extraction model, ground truth for
  `nom_enzyme` and `type_preuve`, definition of `ambiguite`.
- Exploratory figures (195/212 explicit codes, 147/212 "EC" patterns, 155/212 class words,
  13 multi-label): to be recomputed by a script in `results/` before any write-up.

## 2026-11-19 — Decisions on `plan.md`

- **Extraction model**: decision postponed (the user comes back to the agent later).
- **Ground truth for `nom_enzyme` and `type_preuve`**: manual annotation of a sample (size
  and drawing to be specified; proposal: 30–50 texts, stratified draw).
- **`ambiguite`**: definition accepted (≥ 2 distinct EC codes or ≥ 2 classes cited), noted
  in `plan.md` as an **approximation**, not an exact measurement.

## 2026-11-20 — Stratified sample and enzyme-name comparison rule

- Final decision: **67 texts** annotated by hand = **the 17 without an explicit code + 50
  drawn from the 195 with a code** (stratified draw, fixed seed). The sample is deliberately
  not representative: any overall rate will have to be reweighted (195/17).
- `plan.md` updated: `05_sample.py` (draw + sheet `data/derived/manual_annotation.csv`), the
  following scripts renumbered (`06_interpreting.py`, `07_ceiling.py`, `08_figures.py`).
- Enzyme-name comparison rule (decided and written in `plan.md`): case-insensitive; dashes
  added/removed tolerated; the word `protein`/`protéine` optional; **a missing word =
  incorrect**; any other difference (synonyms, abbreviations, spelling) = case flagged for a
  human decision.
- Extraction model: still pending.
- Question asked: move to 17 + 80 = 97 annotated texts? Decision: **no, keep 67** (the
  precision gain is small and the bottleneck remains the group of 17). **Reweighting
  planned** when computing overall rates.

## 2026-11-20 — Extraction model chosen

- **`gpt-oss:20b` via Ollama**, **a single pass**, temperature **0**, fixed seed = 42
  (confirmed and recorded in `plan.md`).
- The model may answer **"non trouvé"**; those answers are kept as they are. Scoring rule
  added to `plan.md` (EC code: "non trouvé" = error; name/evidence: correct only if the fact
  is genuinely absent).
- `ollama show gpt-oss:20b` could not be run: **`ollama` is not found on the machine**
  (neither PATH nor `/Applications`). Version not verified.
- User decision: **do not install Ollama now**; she will handle it herself later, before
  extraction. Continue without it.
- **No extraction launched** (explicit instruction from the user).

## 2026-11-20 — Writing `codebook.md`

- Creation of `codebook.md`: purpose, sample (67), blind annotation, `row_id` identifier
  (1-based position), sheet columns, name rule (case/dashes/`protein`), synonym policy (no
  synonym accepted automatically, cases flagged), `type_preuve` categories, special cases.
- Point to clarify: the user speaks of "50 texts" whereas the decided sample is 67
  (17 + 50). Awaiting confirmation before generating the annotation sheet.
- `codebook.md` does not contradict `plan.md`; in case of conflict, `plan.md` prevails.
- Clarification: the user confirms **67 texts** (not 50) and annotates them herself.

## 2026-11-20 — Drawing the sample and the annotation sheet

- `src/05_sample.py` written and run with **`uv run`**, seed **42**.
- Result (source: `results/05_sample.csv`, produced by `05_sample.py`): **67 texts** =
  **17 without a code** (all) + **50 with a code**; **5 multi-label** in the sample.
- `data/derived/manual_annotation.csv` created: 67 rows, columns `row_id`, `solution`,
  `nom_enzyme_ref`, `nom_present`, `type_preuve_ref`, `preuve_presente`, `notes`. **No
  information derived from the `label`** appears in it (blind annotation).
- No write to `data/raw/`. No extraction launched.
- Seed 42 now recorded in `plan.md` (extraction and sample).

## 2026-11-22 — Reweighting formula added to the plan

- `plan.md`: new section "Reweighting of the stratified sample (explicit calculation)" —
  formula `(N_with/N) × p_with + (N_without/N) × p_without`, with the expected values
  195/17/212 (to be rechecked by `01_load.py`), the simple mean over the 67 forbidden, and
  CIs by stratified bootstrap (1000 draws, seed 42).
- Added to the analysis choices (no. 12 and 13).
- Reminder: reweighting applies only to `nom_enzyme` and `type_preuve`; the EC code is
  measured on the 212 and is not reweighted.

## 2026-11-22 — Annotation reader

- `src/06_reader.py` created and run: generates `annotation_reader.html`, one card per text
  of the sample (`row_id` + full `solution`), **without `label` or model output**.
- Check: 67 cards, 0 empty solution.
- Numbering updated: `06_reader.py` inserted; `07_interpreting.py`, `08_ceiling.py`,
  `09_figures.py` (result files renamed accordingly).
- No extraction launched; `data/raw/` unmodified.

## 2026-11-22 — `type_preuve`: strict definition adopted

- Problem reported by the user on row_id 10 (several pieces of evidence) and 14 (no
  "Evidence" section). Logged in `mistakes.md`.
- **Decision: keep `type_preuve`** with the **strict definition**: a piece of evidence
  explicitly links a fact about the sequence to the enzyme/EC conclusion (3 control
  questions).
- **Several pieces of evidence**: keep the **first cited** in reading order; the others in
  `notes`.
- The word "Evidence" is not required; the terms are cues, not mandatory keywords.
- Translations added: BLAST identity, domain, motif, active site, database annotation,
  sequence feature.
- `codebook.md` §8 rewritten (3 questions, cues, what is not evidence, examples row 10 and
  14); `plan.md` updated (extraction table, scoring, choices no. 15 and 16); `mistakes.md`
  updated.
- Rule proposed for `AGENTS.md` (not applied): define ambiguous cases before a manual
  annotation and test them on 2–3 examples.

## 2026-11-22 — Sample reduced: 67 → 40 texts

- **Context.** The manual annotation of the 67 texts represents ≈ 64 000 words (≈ 5 h of
  reading). The user does not want to depend on Claude to annotate (that would weaken the
  independence of the ground truth), but insists on keeping her design and her rule
  (theory 3 with `nom_enzyme` + `type_preuve`).
- **Decision.** Keep the design and the rules; only reduce the sample to **40 texts = 17
  without a code + 23 with a code**. Theory, columns and definitions unchanged.
- **6 forced row_ids** in the sample: **2, 5, 8, 9, 10, 12** (already reserved for the
  annotation) — 4 in the stratum with a code, 2 in the stratum without.
- `src/05_sample.py` updated (seed 42, 23 with a code, forced row_ids, existing values kept)
  then run: **40 texts**, **3 multi-label**.
- `annotation_reader.html` regenerated: **40 cards**.
- **Important finding**: at the time of regeneration, the 6 rows were **empty** in
  `manual_annotation.csv`; no filled value could therefore be kept. If they were filled
  elsewhere, they must be copied over.
- `plan.md` updated (67→40, 50→23, forced row_ids, reweighting formula, wider CIs for the
  group of 23).
- No extraction launched; `data/raw/` intact.

## 2026-11-22 — Import of the filled annotations and new name rules

- The user filled the **40 rows** in Numbers
  (`/Users/valentina/Documents/manual_annotation.numbers`) and provided the CSV export.
- **Import**: `src/07_import_annotations.py` written and run with
  `~/.local/bin/uv run python src/07_import_annotations.py`.
  - copy of the export: `data/derived/manual_annotation_export.csv`;
  - `solution` taken from the **raw JSON** (Numbers rewrites line breaks);
  - 40 `row_id` checked, identical to `results/05_sample.csv`;
  - normalised values: `Yes/yes` → `oui`, `No/no` → `non`, `None/none` → `aucune`
    (evidence) or `non trouvé` (name), `Alignment/Alignement` → `alignement`,
    `Domain` → `domaine`, `Site actif` → `site_actif`, `Autre` → `autre`.
- **Results** (`results/07_annotation_counts.csv`, produced by
  `07_import_annotations.py`):
  - `nom_present`: yes = **39** (23 with a code, 16 without), no = **1** (without a code);
  - `type_preuve_ref`: alignement = **11**, aucune = **11**, autre = **7**,
    domaine = **4**, motif = **6**, site_actif = **1**;
  - `preuve_presente`: yes = **29**, no = **11**;
  - **18 rows** carry at least one flag, including 14 "alias in notes".
- **New rules added** (user request), in `codebook.md` §6 and `plan.md`:
  1. **Full name + acronym**: `tau-tubulin kinase 1 (TTBK1)` accepts the three forms; the
     annotation keeps the **first term** (full name), the acronym goes into `notes`.
  2. **Initial article `The`**: `The Kinase` ≡ `Kinase` (interpretation retained: "The"
     changes nothing; to be confirmed).
  3. **Fusion**: the whole fusion, separators `,` / `and` / `And` / `AND` / `-` / `/`
     equivalent, all components required, order not penalised (to be confirmed).
  4. **Hypothetical name** (`may be`, `appears to be`, `suggests`…) → **no name**.
- **Motif / active site**: the user hesitated between the two categories in both directions.
  A tie-break rule added to `codebook.md` §8.2 and a **sensitivity analysis** added to
  `plan.md` (merge `motif` + `site_actif`).
- **Annotator bias**: added to the limits of `plan.md` and `codebook.md` §11. A single
  annotator (no kappa); external checking sometimes used (Claude), hence partial
  independence; these columns are **exploratory**. This bias is **accepted** for testing the
  project's rules.
- **Numbering**: `07_import_annotations.py` inserted; `07_interpreting.py` →
  `08_interpreting.py`, `08_ceiling.py` → `09_ceiling.py`, `09_figures.py` →
  `10_figures.py` (result files renamed accordingly in `plan.md`).
- **Points to settle by the annotator** (flagged, not corrected):
  - **row 5**: annotated name `mRNA`; the text speaks of "mRNA capping enzyme large subunit
    (E1)" → name probably too vague / not enzymatic;
  - **row 43**: `Geranyl Diphosphate Synthase Small Subuni` → "Subunit" truncated;
  - **row 67**: descriptive name `residues 1-109 of **WWP2**` (the name alone would be
    `WWP2`);
  - **row 40**: no name + evidence `motif` → consistent with the "hypothetical name" rule
    (`appears to be a cysteine protease`), but to be confirmed.
- No extraction launched; `data/raw/` unmodified.

## 2026-11-23 — Confirmations, corrections and explicit aliases

- **Three confirmations from the user**:
  1. initial article **`The` ignored** (`The Kinase` ≡ `Kinase`);
  2. **fusion**: the **order of components** does not matter;
  3. **explicit aliases accepted**, but the reference always keeps the **first term**.
- **Four cases settled** (as proposed):
  - row 5: `mRNA` → `mRNA capping enzyme large subunit (E1)`;
  - row 43: `... Small Subuni` → `... Small Subunit`;
  - row 67: `residues 1-109 of **WWP2**` → `WWP2`;
  - row 40: **nothing to change** (hypothetical name → no name; evidence `motif`).
- **Traceability**: corrections are not made by hand in the sheet. They are in
  `data/derived/manual_annotation_corrections.csv` and applied by
  `07_import_annotations.py`, which checks the old value before replacing it.
- **Aliases**: `data/derived/name_aliases.csv` lists **46 explicit aliases** on **30 rows**
  (parentheses, "also known as", "X is acceptable", notes). Each alias was checked: it does
  appear in `solution`. The comparison will use **reference + aliases**, the reference
  remaining the first term.
- `src/07_import_annotations.py` updated then run
  (`~/.local/bin/uv run python src/07_import_annotations.py`):
  - **3 corrections** applied on 3 rows (all "without a code");
  - **46 aliases** loaded on 30 rows (18 with a code, 12 without);
  - **a single row with a flag**: row 194 (`fusion`), which is expected.
- Final counts unchanged (`results/07_annotation_counts.csv`, produced by
  `07_import_annotations.py`): `nom_present` yes = 39 / no = 1; `type_preuve_ref`
  alignement = 11, aucune = 11, autre = 7, domaine = 4, motif = 6, site_actif = 1;
  `preuve_presente` yes = 29 / no = 11.
- `codebook.md` §6–§7 and §9–§11 and `plan.md` (name rule, choices no. 17, 21, 23, limits)
  updated.
- `data/README.md` created: description of the raw JSON fields and of each column of the
  derived files (annotation, export, corrections, aliases).
- No extraction launched; `data/raw/` unmodified.

## 2026-11-23 — Model change: Google AI Studio Flash-Lite

- **User decision**: drop `gpt-oss:20b` via Ollama, replaced by **Google AI Studio, free
  tier, Flash-Lite model**.
- **Reasons**: `gpt-oss:20b` takes ≈ 14 GB of disk and runs slowly on a 16 GB RAM machine;
  Google AI Studio takes no disk space, is faster, and the brief allows it (page 5).
- **Exact model name and date**: **not yet provided**. They must be written in `plan.md`
  ("Extraction model" section) **before any extraction**. No extraction has been launched.
- **Rules added** (`plan.md`, `AGENTS.md`):
  - every call logs prompt, raw output, model name, UTC date/time, parameters (temperature,
    seed), attempt and latency;
  - temperature 0; seed 42 if the API accepts it, otherwise log "not available";
  - API key read **only** through `GEMINI_API_KEY`; `.env` never opened, read, displayed or
    copied;
  - rate-limit handling (pauses, backoff, resume after interruption);
  - the model may answer "non trouvé";
  - no personal data sent; only `solution` is transmitted.
- **Limits added**: the provider may **redirect** the model name to a newer version
  (requested name, date and `modelVersion` logged); free-tier quotas; external dependency
  and transfer of the texts to Google; annotation by **a single non-expert person**, doubtful
  cases in `notes`.
- `AGENTS.md` updated: model, `.env`, `GEMINI_API_KEY`, logging, resume, non-expert
  annotation, ban on launching an extraction without agreement.
- **Blocking point discovered**: the user says she annotated **67 texts**, but
  `data/derived/manual_annotation.csv` contains **40 rows** (checked: 40 `row_id`, 23 with a
  code + 17 without a code). No other 67-row annotation file found in `Documents`,
  `Downloads` or `Desktop`. The plan keeps **40** pending clarification; if 67 is wanted,
  the sample must be regenerated and the 27 missing texts annotated. No invented row.
- **No extraction script written or run.** The script proposal is submitted to the user for
  approval.

## 2026-11-23 — Clarification: the sample stays at 40 texts

- The user confirms: **we stay at 40 texts**. The mention of "67 texts" in the previous
  request was a mistake.
- Check maintained: `data/derived/manual_annotation.csv` contains **40 rows** (23 with a
  code + 17 without a code). No row added, deleted or duplicated.
- `plan.md`: the blocking section "67 vs 40" is replaced by a section "Size of the annotated
  sample (confirmed)"; decision no. 2 mentions the confirmation of 2026-11-23.
- No extraction launched; `data/raw/` unmodified.

## 2026-11-23 — Moving to 200 annotations (brief requirement)

- **Reading of the brief** (`Individual-AI-Project-Brief`, 5 pages). Decisive points:
  - page 5, rule 1: OpenCode, GPT-OSS locally, **Google AI Studio** and GitHub Copilot are
    the only models allowed to touch the dataset;
  - page 5: for a script that labels many items, the brief explicitly allows **Google AI
    Studio with a Flash-Lite model** ("if your laptop is too slow") or GPT-OSS via Ollama;
  - page 5: "Write the exact model name into `plan.md` before you see a single label";
  - page 3: **"200 items you labelled yourself before seeing any model labels"** — this line
    is what makes the sample of 40 insufficient.
- **User decision**: move to **200**. The complement is **160**.
- **Composition retained**: 200 = **17 without a code** (stratum fully included) + **183 with
  a code** (23 already annotated + 160 new). **12** records with a code remain outside the
  sample.
- `src/08_sample_160.py` written and run (`~/.local/bin/uv run python
  src/08_sample_160.py`):
  - 212 records read, 195 with a code, 17 without a code;
  - 40 already annotated (17 without a code + 23 with a code), no overlap;
  - draw of **160 of 172** candidates with a code (seed 42);
  - total after merge: **200** (blocking check in the script);
  - outputs: `data/derived/manual_annotation_160.csv` (160 rows, fill-in columns empty) and
    `results/08_sample_160.csv`.
- `src/09_reader_160.py` written and run: `annotation_reader_160.html`, **160 cards**
  (`row_id` + full `solution`), with a reminder of the annotation rules at the top. 0 empty
  solution, 0 duplicate `row_id`. No `label`, no model output.
- **Renumbering** of the planned scripts: `08_interpreting.py` → `11_interpreting.py`,
  `09_ceiling.py` → `12_ceiling.py`, `10_figures.py` → `13_figures.py`; a
  `10_merge_annotations.py` is added for the 40 + 160 merge.
- `plan.md` updated: sample size (200), composition, reweighting (183/195 and 17/17),
  limits, choices no. 2, 8, 11, 12, 14.
- `data/README.md` updated: new sheets `manual_annotation_160.csv` and
  `manual_annotation_200.csv`.
- **No extraction launched; `data/raw/` unmodified.**

## 2026-11-24 — Extraction model: `gpt-oss:20b` via Ollama (local)

- **User decision**: no API key available any more → extraction will be done **locally with
  Ollama**, model **`gpt-oss:20b`**. Google AI Studio abandoned.
- **Check of the allowed options** (brief page 5, rule 1): five models may touch the
  dataset, but the brief states that OpenCode's free models "only work inside OpenCode" and
  that a script must have **its own model**. Only two scriptable routes remain: **Ollama**
  or **Google AI Studio**. Without a key, Ollama is the only one.
- **Why Ollama is preferable here**: no key, no quota, no external transfer (the `solution`
  texts stay on the laptop), **fixed** weights hence no silent redirection to a newer
  version, and `options.seed` is supported.
- **Trade-off**: ≈ 14 GB of disk and ≈ 13 GB of RAM on a 16 GB machine, hence a slow run.
  Launch **overnight**, lid open, on mains power, without other heavy applications, with
  `caffeinate -i` and `nohup` to survive the session closing. Resume after interruption is
  planned.
- **State**: `ollama` **is not installed** (absent from PATH and from `/Applications`,
  checked on 2026-11-24). Prerequisite: install Ollama, then `ollama pull gpt-oss:20b`.
  **No installation was launched by the agent.**
- **Files updated**:
  - `plan.md`: constraints, "Extraction model" table, `02_extract.py` step, limits (fixed
    weights, resources, no external transfer), decision no. 1, choice no. 10;
  - `AGENTS.md`: local model, digest, no API key, resume instead of rate limits;
  - `data/README.md`: extraction files described for Ollama.
- **Governance rules added the same day** (user request):
  - `.gitignore`: `.env`, `.env.*` (before any key creation);
  - `AGENTS.md`: read/write **only inside the project folder**; every task starts in **Plan**,
    no writing in the same turn as the proposal, switch to **Build** only after explicit
    agreement;
  - `mistakes.md`: two entries (reads outside the project folder; switching to Build without
    announcing it).
- **Initial commit**: `1f0dbf8`, 33 tracked files. Checked: `.env` is indeed ignored by git.
  No GitHub remote, no Copilot connected (optional step of the brief).
- **No extraction launched; `data/raw/` unmodified.**

## 2026-11-24 — End of the evidence check: rules and rewrite of §8

- **State declared by the user**: the evidence check is finished on the **200 annotations**.
  Disk check on 2026-11-24: `data/derived/manual_annotation.csv` = 40/40 rows filled (mtime
  2026-11-23 10:04); `data/derived/manual_annotation_160.csv` = **0/160 filled** (mtime
  2026-11-23 19:14). The 160 entry is therefore **outside the project folder** (Numbers), as
  the previous 40 were. **The merge waits for the export**; no row is invented.
- **Method error acknowledged by the annotator**: the rule "first evidence in reading order"
  had been applied **before** the three questions (case Q9SBR4: the first answer retained was
  not valid evidence). The order is now explicit in the codebook.
- **Rules added or updated** (all transcribed in `codebook.md` §8):
  1. **Order of application**: the 3 questions first, the reading order afterwards.
  2. **Q2 — explicit link**: a connective attached to a precise fact is enough; a fact merely
     listed, a section heading, or a description of a mechanism is not enough. "Describing
     the mechanism does not justify identity."
  3. **Q1/Q3 — attachment to the sequence**: family, superfamily, another species and mere
     asserted membership (even with InterPro) are excluded; an enzyme name containing a
     domain is not a domain spotted in the sequence.
  4. **Positions not required**: criterion **explicitly abandoned**; coordinates help but do
     not compensate for a missing Q2.
  5. **Vague assertion** ("typical architecture", "characteristic family motifs") not enough
     even with "typical" or "characteristic".
  6. **Scope**: the domain must support the announced identity (Cex / GH10 set aside); a piece
     of evidence may support a **class** without justifying the full EC (residues
     "characteristic of phosphatases").
  7. **PDB**: explicit match = `alignement`, with or without a percentage; a PDB ID cited
     alone in parentheses does not count.
  8. **Databases**: a general UniProt/KEGG/InterPro/GO annotation is not evidence and is not
     automatically `autre`.
  9. **Diagnostic composition** → `autre`, not `motif` ("16 cysteines […]").
  10. **Cautious conclusion** accepted if the text explicitly attributes it to the fragment
      provided.
  11. **Choice of type**: nucleophilic / proton-donor / catalytic residues / mechanism →
      `site_actif`; first type named if several in one sentence (BIRC2 → `motif`).
  12. **`notes`**: candidates set aside with the reason, secondary types.
  13. **CSV codes always in French** (`oui`/`non`, `alignement`, `site_actif`, `aucune`).
- **Restructuring of `codebook.md` §8** (15 subsections): 8.1 three questions, 8.2 order of
  application, 8.3 Q2, 8.4 Q1/Q3, 8.5 scope, 8.6 six types, 8.7 PDB and databases, 8.8
  composition and cautious conclusions, 8.9 exclusions, 8.10 several pieces of evidence, 8.11
  notes, 8.12 CSV codes, 8.13 consistency, 8.14 examples (including a table of ten cases
  settled on 2026-11-24), 8.15 open points.
- **Consistency fixed elsewhere in the codebook**: §1 mentions the two sheets, §2 goes from
  40 to **200** texts (17 + 183, drawn in two stages), §11 speaks of the **200** annotated
  texts. A typo (Chinese full stop) was fixed in §8.14.
- **Open points, not settled** (§8.15): catalytic residues of **TIM**, **CX5R** of PTPMT1,
  **Nudix** motif (MTH1), **CXXC** (PDIA4) — decisions taken before the connective rule,
  hence to be reviewed for consistency; and the InterPro domain of **Q9SBR4** (retained "no,
  mere membership", which pushes towards `motif`). **No row was modified.**
- `mistakes.md`: the 2026-11-24 entry on question 3 is marked **applied**, with a pointer to
  §8.4.
- **No extraction launched; `data/raw/` unmodified.**

## 2026-11-24 (evening) — Export of the 160 annotations and merge into 200

- **Access outside the project folder** (declared here as required): reading of the file
  `/Users/valentina/Documents/manual_annotation_160.numbers` **provided by the user**. A
  **copy** was made in the approved temporary folder (`…/T/opencode/`), opened by **Numbers**
  via `osascript` and exported to CSV. The original file **was not modified**. Copy kept in
  the project: `data/derived/manual_annotation_160_export.csv` (`;` delimiter, 160 rows,
  296 809 bytes).
- **Finding**: `data/derived/manual_annotation_160.csv` had stayed **empty on disk** (0/160);
  the entry existed only in Numbers. No value was therefore invented: everything comes from
  the export.
- **`src/10_merge_annotations.py`** (written then run):
  `~/.local/bin/uv run python src/10_merge_annotations.py`. It imports the functions of
  `07_import_annotations.py` (normalisation, corrections, aliases, flags) instead of copying
  them, and takes `solution` from the raw JSON.
- **Blocking checks, all passed**:
  - 212 records loaded; 200 `row_id` in the sample (40 + 160);
  - 40 + 160 rows read from the two exports; no duplicate `row_id`, **no overlap** between
    the two batches;
  - the union of the `row_id`s is **exactly** that of `05_sample.csv` + `08_sample_160.csv`
    (none missing, none extra);
  - 3 corrections and 46 aliases loaded, all on `row_id`s of the sample;
  - **0 unrecognised value** (no stop);
  - **non-regression**: the 40 rows of `manual_annotation_200.csv` are identical to the 40 of
    `manual_annotation.csv` on the 6 columns (0 difference) and their flags are unchanged.
- **Outputs**: `data/derived/manual_annotation_200.csv` (200 rows),
  `results/10_annotation_audit.csv`, `results/10_annotation_counts.csv`.
- **Counts (200 rows)**: `nom_present` yes=199 / no=1; `preuve_presente` yes=110 / no=90;
  `type_preuve_ref` alignement=75, aucune=90, autre=12, domaine=11, motif=9, site_actif=3. By
  stratum: with a code n=183 (evidence yes=96, no=87), without a code n=17 (evidence yes=14,
  no=3). `multi_label`: 13 rows.
- By batch: batch 40 (n=40) evidence yes=29 / no=11, aucune=11, alignement=11, autre=7,
  motif=6, domaine=4, site_actif=1; batch 160 (n=160) evidence yes=81 / no=79, aucune=79,
  alignement=64, domaine=7, autre=5, motif=3, site_actif=2.
- **Internal consistency**: `preuve_presente=non` (90) and `type_preuve_ref=aucune` (90)
  coincide exactly; no contradiction flag (`oui`+`aucune` or `non`+other type).
- **Flags**: 54 rows, including **53 × `alias_non_recensé`** (batch 160: non-empty `notes`,
  alias not listed) and **1 × `fusion`** (row 194, batch 40, pre-existing flag). The
  `alias_non_recensé` flag **underestimates name accuracy** as long as the 160 aliases are
  not in `name_aliases.csv`; no correction was made by default, the step is proposed
  separately.
- **`data/README.md`**: sections added or updated for `manual_annotation_160_export.csv`,
  `manual_annotation_200.csv` (no longer "to be produced") and the alias limit (40 only).
- **No extraction launched; `data/raw/` unmodified.** Everything after `1f0dbf8` remains
  **uncommitted**.

## 2026-11-24 (evening, continued) — 160 sheet filled, candidate aliases, batch consistency check

**Consistency check against `plan.md` before writing.** The brief (page 3, quoted in
`plan.md` §"Size of the annotated sample") asks for 200 texts annotated by hand before any
model output: that is the case. Three points of `plan.md` do not match the real state, **none
was modified without agreement**:

1. §"Planned analyses" reserves the numbers `11_interpreting.py`, `12_ceiling.py`,
   `13_figures.py`; analysis choice 22 speaks of `08_interpreting.py`, `09_ceiling.py`,
   `10_figures.py`. **`plan.md` contradicts itself on the numbering.** Consequence applied:
   the new scripts are named **`10b_`** and **`10c_`** so as not to take a reserved number.
2. §"Extraction task" still says "keep the **first cited**", whereas `codebook.md` §8.2
   imposes the **three questions first**. To be aligned.
3. §"Handling of 'non trouvé' answers" and §"Limits" still speak of the **40** annotated texts
   instead of 200.

### 1. `manual_annotation_160.csv` filled

- `src/10_merge_annotations.py` modified: it now also writes
  `data/derived/manual_annotation_160.csv` (160 rows from the Numbers export, normalised) and
  **checks** equality with the 160 corresponding rows of `manual_annotation_200.csv`.
- Command: `~/.local/bin/uv run python src/10_merge_annotations.py`.
- Result: 160 rows, 0 empty cell (outside `notes`), **0 divergence** with the 200 sheet. The
  file is therefore no longer empty, with no double entry and no possible divergence.
- `data/README.md` updated: this file is a **derived output**, the source remains the export.

### 2. Candidate aliases of batch 160 (nothing applied)

- `src/10b_alias_candidates.py`: extracts from `notes` the explicitly introduced aliases,
  proposes a verdict and a reason, **never writes to `name_aliases.csv`**.
- Command: `~/.local/bin/uv run python src/10b_alias_candidates.py`.
- Outputs: `results/10b_alias_candidates.csv` (119 candidates) and
  `results/10b_alias_counts.csv`.
- Counts: **73 accept**, **4 to settle**, **1 ignore**, **4 reject**, **33 already listed**
  (batch 40), **4 batch-40 check**. Rows concerned: 78.
- **Check on batch 40** (whose aliases are already listed by hand): 33 candidates fall on an
  existing alias; 4 fall on nothing. This is **not** a recall rate (the 46 listed aliases
  include those taken from the text, not only from `notes`), but it shows that the automatic
  splitting produces few artefacts. The 4 gaps are identified: row 64 ("Acid phosphatase 1,
  soluble (ACP1)", a comma inside the name cuts the split) and row 35 (typo "known
  asenolpyruvyl"), both flagged `contrôle_lot40` and outside the validation request.
- Rejected automatically (4): row 12 "« motif » but I was not sure" (comment), row 40
  "cysteine-dependent enzyme" (row without a name), row 74 "a cyclophilin A enzyme"
  (speculation), row 158 "Pectobacterium chrysanthemi" (species).
- **No alias was added**: validation by the annotator is awaited.

### 3. Consistency check between the two batches

- `src/10c_batch_consistency.py` → `results/10c_batch_consistency.csv`.
- Command: `~/.local/bin/uv run python src/10c_batch_consistency.py`.
- **Result against the "pure chance" hypothesis**: evidence present 29/40 (72.5 %) against
  81/160 (50.6 %), difference **+21.9 points**, 95 % CI Newcombe **[+4.7 ; +35.6]**,
  **two-sided exact Fisher p = 0.0135**. The gap is therefore not comfortably attributable to
  chance; it says nothing about the cause (different texts or stricter rules after the
  evidence check).
- Distribution of types: chi-square 30.18 (df = 5), p ≈ 1.4 × 10⁻⁵, but **4 cells out of 12
  have an expected count < 5** → unreliable test, flagged as such. Merged version `aucune` vs
  other type: same p as the main test.
- Descriptive: median length of `solution` 1836.5 (batch 40) against 1690 (batch 160) —
  **descriptive only**, no test.
- Consequence for the analysis: the two batches are **not interchangeable**; results will
  have to be reported by batch in addition to the total, and the non-reweighted total remains
  labelled as not representative (`plan.md`, reweighting).
- No test on `label`, no model call, `data/raw/` unmodified.

## 2026-11-30 — Applying the validated aliases, plan corrections, ready for extraction

Decisions taken by the annotator on **2026-11-24**; application, checks and corrections
carried out immediately after, entry written on 2026-11-30.

- **Validated aliases**: the 73 `accept` candidates of batch 160 are retained, plus the
  arbitrations `RNA polymerase subunit beta` (row 83) and `HIS6` (row 166) **accepted**,
  `xylanase` (row 22) and `glycoside hydrolase family 10` (row 168) **rejected**. Batch 40
  check: `Acid phosphatase 1` (row 64) and `asenolpyruvyl` (row 35, typo in the note)
  accepted.
- **`src/10d_apply_aliases.py`**: `~/.local/bin/uv run python src/10d_apply_aliases.py` →
  **77 aliases added**, i.e. **123 aliases on 79 rows**. Checks: the 46 original rows are
  **intact** (0 modified, 0 lost); re-running the script adds **0** aliases (idempotent).
  Trace: `results/10d_alias_decisions.csv` (118 decisions).
- **Trace of rejections**: rows 12 (comment), 22 (`xylanase`), 40 (row without a name), 64
  (`soluble`, splitting artefact), 74 (speculation), 158 (species), 168 (family), 180
  (identical to the reference).
- **Merge re-run** after application: `~/.local/bin/uv run python src/10_merge_annotations.py`.
  Still 200 rows, 0 divergence between the 160 sheet and the 160 batch of the 200 sheet.
  **Flags: 54 → 5.** The 4 remaining `alias_non_recensé` (rows 74, 158, 168, 180) are
  **explicit rejections**, not oversights; the 5th is `fusion` (row 194, pre-existing).
- **`codebook.md` §6.1 and §6.4**: case irrelevant on the whole name; **all punctuation
  equivalent** (dashes, commas, slashes, dots); **several aliases = several equally correct
  answers**; the normalisation replaces punctuation with spaces. Sentence added: accepting an
  alias never changes `nom_enzyme_ref`.
- **`plan.md`, inconsistencies fixed**: (1) "first cited" → **three questions first, then
  first valid evidence** (§Extraction task and choice 15); (2) **40 → 200** annotated texts
  (§"non trouvé", §Limits); (3) **numbering** unified: `11_interpreting.py`, `12_ceiling.py`,
  `13_figures.py` (choice 22 still said 08/09/10); (4) section "Enzyme-name comparison rule":
  punctuation, multiple aliases; (5) aliases **46 → 123 on 79 rows**; (6) steps `10b`, `10c`,
  `10d` added to the list of analyses with what they write; (7) describes the **real source**
  of the merge (the Numbers exports, not the sheets) and the regeneration of
  `manual_annotation_160.csv`.
- **`data/README.md`**: the alias state goes from "awaiting validation" to **123 on 79**, with
  the acceptance rule and the explanation of the 4 remaining flags.
- **`mistakes.md`**: new entry "Aliases settled without certainty (accepted risk)" listing the
  4 arbitrations, what would prove the error, and the fact that accepting an alias can only
  **increase** the measured name accuracy (to state in the write-up).
- **Reminder of batch consistency** (previous entry): evidence present 29/40 against 81/160,
  Fisher **p = 0.0135** → results to be reported **by batch** in addition to the total.
- **State**: no extraction launched, `data/raw/` intact. **Remaining blocker**: Ollama is not
  installed, so neither the digest nor the run date can be written in `plan.md`, and
  `02_extract.py` cannot be tested. Scripts `01_load.py`, `02_extract.py`, `03_score.py`,
  `04_errors.py` **not yet written**.
- Everything after `1f0dbf8` is committed in this batch (see `git log`).

## 2026-11-30 (continued) — Ollama installed, digest recorded, `01_load.py`

- **Ollama installed by the user**: version **0.40.19**. Model `gpt-oss:20b` downloaded
  (13 GB, 13 793 441 566 bytes).
- **Full digest read** from the local API (`http://localhost:11434/api/tags`, a read call,
  **no generation**): `f38aa0c53da5f8c49d08c43a99df24ff53167fe68e24664a7777288e7656fdfe`
  (short identifier `f38aa0c53da5`). Read on 2026-11-30 20:37 UTC.
- **`plan.md`, "Extraction model" section completed before any extraction**: digest, run date
  (2026-11-30 UTC), Ollama version 0.40.19, architecture `gpt-oss` 20.9 B, quantisation
  **MXFP4**, context 131 072, embedding 2880, template `harmony`, capabilities (completion,
  tools, thinking `low`/`medium`/`high`).
- **Two points noted in `ollama show` and recorded**:
  1. **`temperature 1` is the model's default parameter**: the script must send
     `options.temperature = 0` **explicitly**, otherwise the temperature 0 of the plan would
     not be applied.
  2. **Thinking** (`default medium`): leaving it on or turning it off **is not settled**. It
     changes latency, answer length and reproducibility; the choice must be written in
     `plan.md` before `02_extract.py`.
- **`src/01_load.py`** written and run: `~/.local/bin/uv run python src/01_load.py`. Read-only
  on `data/raw/FunctionEC_212.json`, output `results/01_overview.csv` (31 rows). No filter, no
  deletion.
- **Checks, all in line with the expectations of `plan.md`**:
  - 212 records, 6 fields, 0 unexpected field, 0 unexpected type, 0 empty string, 0
    non-conforming `label`, 0 non-conforming rubric;
  - 0 duplicate `input`, 0 duplicate `solution` (flagged, **never deleted**);
  - `solution` length: min 328, median 1717.5, mean 1819, max 4469;
  - **13 multi-label**; **195 with an explicit code / 17 without** (expected 195/17);
  - EC classes: 1=25, 2=82, 3=65, 4=7, 5=15, 6=15, 7=3 — **classes 4 and 7 under 10
    records**, to be flagged in the results by class;
  - sample: 200 rows (183 with a code, 17 without), 12 outside the sample, **0 inconsistent
    stratum** between `05_sample.csv`/`08_sample_160.csv` and the recomputation;
  - reweighting weights recomputed: **0.9198** and **0.0802** (= 195/212 and 17/212).
- **No extraction launched.** `data/raw/` intact. `02_extract.py` not yet written.

## 2026-11-30 (continued) — Thinking disabled, temperature forced, `02_extract.py` written

- **Thinking: disabled** (`"think": false`), decision of the annotator on 2026-11-30. Reason
  recorded in `plan.md`: the task is to copy what is written, not to reason; reasoning mode
  lengthens the answers, adds variance and complicates reproducibility.
- **Temperature = 0, forced per request.** `ollama show` reports `temperature 1` as the model
  default; an option sent in the body of `/api/generate` (`options.temperature = 0`) takes
  precedence. A derived model (`ollama create` + Modelfile) was ruled out: it would have
  changed the recorded **digest**. Reservation written in `plan.md`: temperature 0 does not
  guarantee bit-identical outputs.
- **`plan.md`, "Extraction model" section**: thinking, `num_ctx = 8192`, `num_predict = 400`,
  the temperature mechanism, the reproducibility limit.
- **`src/02_extract.py` written** (not run with `--execute`). Functions:
  - **simulation by default**; `--execute` required to call the model;
  - `--limit N`, `--rows 10,14,40`, `--timeout`;
  - **digest check** via `GET /api/tags` before any call: mismatch = stop;
  - **Ollama version check** (`GET /api/version`): mismatch = stop, unless
    `--allow-version-mismatch` (mismatch then logged);
  - frozen prompt, `prompt_template_sha256` logged; refusal to mix two prompts or two digests
    in the same JSONL;
  - **resume**: a successful `row_id` (same template, same digest) is skipped;
  - **append-only log** `data/derived/extractions_raw.jsonl`, `flush` + `fsync` per line; one
    line per **attempt** (full prompt, raw output, model, digest, version, UTC date,
    parameters, attempt, latency, response metadata, status, error);
  - 3 attempts maximum, pauses 5 s then 15 s;
  - `format = "json"`, `think = false`, `keep_alive = "30m"`, `temperature = 0`, `seed = 42`,
    `num_ctx = 8192`, `num_predict = 400`;
  - tolerant parser (Markdown fences, missing keys, non-conforming code, evidence category
    outside the list), `multi_label_detecte` flag if several codes;
  - `data/derived/extractions.csv` rewritten atomically, including after an interruption.
- **Checks run without a model call**:
  - `py_compile`: syntax OK;
  - `uv run python src/02_extract.py --limit 3`: simulation, server reachable, digest
    **identical**, prompt displayed, **no call**;
  - parser tested on 6 synthetic answers (clean JSON, fences, multiple codes, empty fields, no
    JSON, unknown category): expected behaviour;
  - log/resume tested in a temporary folder: 2 successful `row_id` out of 3 lines, correct
    CSV, refusal of a different template and a different digest.
- **No extraction launched.** `data/raw/` intact, `extractions_raw.jsonl` non-existent.

## 2026-11-30 (continued) — Trial on 3 texts: 3/3, no technical error

Explicit agreement of the annotator obtained. Command run by her:

    cd /Users/valentina/my-analysis
    caffeinate -i ~/.local/bin/uv run python src/02_extract.py --execute --limit 3

**Summary displayed: 3 succeeded, 0 failed, 2.5 min.**

- Digest and version checked on every line: `f38aa0c5…` and Ollama `0.40.19`.
- Raw outputs: clean JSON, **no fences, no reasoning text**, `done_reason = stop`.
- `eval_count`: 124, 114, 95 tokens; `prompt_eval_count`: 994, 783, 1020.
- Latencies: **81.1 s** (including 49.0 s of model loading), then **39.4 s** and **31.1 s**.
  Observed throughput ≈ 3 tokens/s → 209 remaining texts ≈ **2 h to 2 h 30**.

| row | label | extracted code | extracted name | extracted evidence | verdict |
|---|---|---|---|---|---|
| 1 | EC2.7.13.3 | 2.7.13.3 | histidine kinase | alignement | **exact** (4/4) |
| 2 | EC4.3.2.2 | 4.3.2.2 | adenylosuccinate lyase | aucune | **exact** (4/4) |
| 3 | EC3.2.1.14 | 3.2.1.14 | chitinase | alignement | **exact** (4/4) |

Comparison made **after** the JSONL was written, hence with no influence on the extraction.

**Why this 3/3 proves almost nothing, and must be said as such**: the three texts are **easy**
cases — EC code written in plain text, name written in plain text, explicit "Evidence"
section. The 17 texts **without an explicit code**, which are the heart of the test, are not
covered. 3/3 on 3 easy cases is not a result: it is a check that the plumbing works. The only
encouraging point is technical: no parasitic reasoning, no invalid JSON, no visible invention.

Next check proposed before the 207 remaining: 2 more texts, including **row 5**, which is
**without an explicit code** — the case where the model could invent a code.

## 2026-11-30 (continued) — Validation procedure recorded in the plan

No new model call in this step: documentation only.

- **`plan.md`, new subsection "Launch and control procedure"** (after "Extraction model and
  logging"):
  - guard rail: `02_extract.py` runs in **simulation** by default, `--execute` required;
  - **digest** and **version** checked before any call; digest mismatch = stop with no
    possible bypass;
  - **prompt hash** recorded:
    `7e97e2721f159f80a9ac4ffab4c1f8aba24a9440a841b4861c69b27ae9ec9138`, present on every
    JSONL line; refusal to mix two prompts or two digests;
  - log content (one line per attempt), `flush` + `fsync`, resume;
  - robustness: 3 attempts, pauses 5 s then 15 s, `format = "json"`, `keep_alive = "30m"`,
    timeout 900 s;
  - **validation sequence**: 3 texts done → 2 texts (rows 4 and 5, including row 5 **without
    an explicit code**) → 207 remaining;
  - **explicit stop criterion**: if the code extracted on row 5 is **not written in the
    text**, stop and revise the prompt before any full launch;
  - observed throughput ≈ 3 tokens/s, 31–39 s per text after loading → **2 h to 2 h 30** for
    the 207 remaining;
  - full launch command (`nohup` + `caffeinate -i`, log in
    `data/derived/extraction_run.log`);
  - date rule: launch on **2026-11-30 UTC**, per-call timestamps authoritative; if the launch
    slips past midnight UTC, update the row before launching.
- **`plan.md`, step 2 of "Planned analyses"**: states that `02_extract.py` was written on
  2026-11-30 and points to the new subsection.
- **`data/README.md`**: the section "Missing data" becomes "Model outputs (extraction)" and
  describes the columns of the JSONL and of `extractions.csv`, with the state on 2026-11-30
  (3 texts extracted, automatic resume).
- **Sequence validated by the annotator**: she launches the 2 additional texts (rows 4 and 5);
  if row 5 does not fabricate a code, the launch of the 207 remaining follows.
- **No additional extraction launched by the agent.** `data/raw/` intact.

## 2026-11-30 (continued) — Check of texts 4 and 5: stop criterion satisfied

Command run by the annotator:

    caffeinate -i ~/.local/bin/uv run python src/02_extract.py --execute --rows 4,5

**2 succeeded, 0 failed.**

| row | code written in the text? | extracted code | extracted name | evidence | verdict |
|---|---|---|---|---|---|
| 4 | yes (label EC3.5.1.98) | `3.5.1.98` | `Histone deacetylase 4 (HDAC4)` | `alignement` | code **exact**; row outside the annotated sample, so no name/evidence comparison |
| 5 | **no** (3 codes in the label) | **`non trouvé`** | `mRNA capping enzyme large subunit (E1)` | `aucune` | **exact** against the annotation: identical name, `preuve_presente = non`, code correctly absent |

- **Row 5 is the critical case**: none of the three codes of the label is written in the text.
  The model answered `non trouvé` instead of inventing a code. This is exactly the behaviour
  required by the prompt.
- **Stop criterion of the plan satisfied**: no invented code → green light for the 207
  remaining texts.
- **Log state**: 5 lines, 5 successful `row_id` (1 to 5), 0 failure, 0 parse flag.
- Latencies: 59.5 s (row 4) and 30.7 s (row 5).
- **`plan.md`**: "Date of the run" row clarified (2026-11-30, launch around 21:10 UTC) and a
  rule added for the passage past midnight: the reference date is that of the launch, each
  JSONL line carries its UTC timestamp, no update along the way.
- **No additional extraction launched by the agent.** `data/raw/` intact.

## 2026-11-30 (continued) — Launch of the 207 remaining

- **Launch by the annotator** around **21:09:58 UTC** (22:09 local time), command:
  `nohup caffeinate -i ~/.local/bin/uv run python src/02_extract.py --execute > data/derived/extraction_run.log 2>&1 &`
- **Process confirmed alive**: PID 12004 (`uv run`), 12005 (`caffeinate`), 12006 (venv
  Python). `pgrep -fl "02_extract.py"` finds them.
- **The run log was empty at start-up.** Cause: Python buffers `stdout` in blocks (~8 KB) when
  output is redirected to a file. It was **not** a failure: the **JSONL** is written and
  `fsync`ed after each call. Checked: `data/derived/extractions_raw.jsonl` already contained
  the line for **row 6**, `status = ok`, `2026-11-30T21:11:02Z`, latency **64.0 s**.
- **Script fix**: `sys.stdout.reconfigure(line_buffering=True)` at the start of `main()`, so
  that future launches write the log line by line. The launch in progress started before that
  setting: its log will fill in blocks, then completely at the end.
- **Observed throughput**: rows 4, 5 and 6 → 59.5 s, 30.7 s and 64.0 s. Revised estimate for
  the 207 remaining: **2 h 30 to 3 h 30**, hence an end between 23:40 UTC and 00:40 UTC.
  `plan.md` is up to date; the reference date remains that of the launch (2026-11-30 UTC).
- **Monitoring recommended**: `wc -l data/derived/extractions_raw.jsonl` (should go from 6 to
  212), and not `tail` of the log, empty intermittently.
- **No intervention on the process.** `data/raw/` intact.

## 2026-12-01 — End of the full launch: 211 texts out of 212

- **Run finished on 2026-11-30 at 23:22:45 UTC**, i.e. **132.8 min** (≈ 38 s per text). Summary
  displayed by the script: `206 succeeded, 1 failed`, plus the 5 texts already done before the
  launch → **211 `row_id` succeeded out of 212**.
- **Log**: 215 lines = 211 `ok` + 4 `parse_error` (1 for row 55, 3 for row 160). One single
  digest, one single Ollama version, one single prompt hash across all lines.
- **Row 55**: attempt 1 empty (`eval_count = 400`, `done_reason = length`), attempt 2
  successful. No data lost: that is the role of the 3 attempts.
- **Row 160: not extracted, cause identified.** The text cites **three** EC codes
  (`3.1.3.86`, `3.1.3.56`, `3.1.3.36`) and a long name; the 3 attempts reach
  `eval_count = 400` with `done_reason = length`, hence a **truncated JSON** (`json_absent`).
  The 400-token cap is too low for this text.
- **Row 165, a case to know**: the text writes **EC 2.7.11.1** whereas the label is
  **EC2.7.11.26**. The model copied `2.7.11.1`, that is, **what is written**, not the label.
  This is **not** an invention: the text names another code. It will be counted as an error at
  the comparison, rightly, but it must be said.
- **16 of the 17 texts without an explicit code** received `non trouvé`; the 17th is row 165
  above (a different code genuinely written). **No invented code**: criterion 4 of the plan is
  not triggered.
- **Row 40**: `nom_enzyme = non trouvé`, which is **correct** (name only hypothetical,
  annotation decision confirmed).
- **15 lines** carry `multi_label_detecte`; **0** `parse_ok = False` among the 211.
- Extracted classes: 1=24, 2=76, 3=57, 4=6, 5=15, 6=15, 7=2, empty=16.
- Latencies: min 19 s, median 35 s, max 111 s.
- **Script**: addition of `--num-predict` (default 400, to be raised only for a blocked text,
  with a written instruction) and logging of `thinking_chars`.
- **`plan.md`**: documented exception for a blocked text, reservation on `think=false`
  (1 attempt out of 215 with 400 tokens generated and an empty answer), real duration
  recorded.
- **Data recorded**: `data/derived/extractions_raw.jsonl` (215 lines),
  `data/derived/extractions.csv` (211 lines). **Row 160 is missing**: a single request with
  `--num-predict 1000` is proposed, pending explicit agreement.
- **No model call made by the agent in this step.** `data/raw/` intact.

## 2026-12-01 — Row 160 recovered: 212 texts out of 212

- **Command approved and run**:
  `caffeinate -i uv run python src/02_extract.py --execute --rows 160 --num-predict 1000`.
- **Result**: attempt 1 `ok`, **87.8 s**, `eval_count = 405`, `done_reason = stop`, JSON
  **complete**.
- **Extract**: `code_ec = 3.1.3.86` (the first of the three cited), `classe_ec = 3`,
  `nom_enzyme = INPP5D (Inositol polyphosphate-5-phosphatase D)`, `type_preuve = autre`,
  `multi_label_detecte = true`.
- **Reservations confirmed on `think: false`**: Ollama returned **1022 characters** in the
  `thinking` field for this call, despite `think = false`. Reasoning is therefore **not**
  fully disabled, only reduced. This is recorded in `plan.md` and must be said in the
  write-up (variance, not a known bias).
- **Comparison nuance, row 160**: the label is `EC3.1.3.36,EC3.1.3.86`, so the true class is
  the **first** code, `3.1.3.36`; the model retained `3.1.3.86`, which the text presents as
  "Primary EC number". Consequence: `code_ec` **wrong** against the label, `classe_ec`
  **right**. To be handled explicitly in `03_score.py` (same logic as row 165).
- **Final state**: **212 `row_id` succeeded out of 212**, `extractions.csv` **212 lines**
  (`row_id` 1 to 212 in order), 0 missing.
- Total cost: about 133 min for the full launch, plus 1.5 min for row 160.

## 2026-12-01 — Professor's brief, document updates, `03_score.py`

### Reading the brief (access outside the folder)

- The user again provided the course brief: file
  `/Users/valentina/Downloads/Individual-AI-Project-Brief 1 (3).pdf`, then the **full text
  pasted into the conversation**. The PDF could not be read by the agent (model without PDF
  support, no PDF tool installed, compressed fonts): the local extraction returned only 191
  characters of punctuation. **Access outside the folder logged here**, in accordance with
  `AGENTS.md`; no other file in Downloads was opened.
- Content retained: three graded axes (**Analysis 50 %**, **Reflection 30 %**, **Verification
  20 %**), deadline **6 December 2026**, no imposed format or page count, session outputs
  **not graded**.

### User decisions (2026-12-01)

1. Headline number: **accuracy of the 4-level EC code**.
2. CI: Wilson per proportion, **stratified bootstrap with 10 000 draws** (seed 42).
3. Multi-label: comparison with the **first code** only; the "any code" sensitivity remains a
   secondary check.
4. Final write-up: **in English**.
5. Deadline: 6 December, submission as early as possible.
6. Fresh session: **GLM-5.3-Flash Free**, chosen for reliability rather than speed (to be
   done later, not graded).

### Document updates

- **`plan.md`**: new section "Final project: what is graded" (weights, deadline, language,
  hand-ins, non-graded outputs, allowed models, idea 3 of the brief); step 3 (`03_score.py`)
  **detailed** (first code, Wilson, bootstrap, reweighting, three output files, flagging of
  groups < 10, text/label disagreements); bootstrap moved from 1 000 to **10 000** draws in
  both places (decision of the day).
- **`AGENTS.md`**: two rules added — the final write-up is in English, in the order
  Analysis → Verification → Reflection, with the weights of the brief; every mistake in
  `mistakes.md` must state **what went wrong, how it was found, why, and what it implies**.
- **`data/README.md`**: extraction state updated (212/212, row 160 exception).

### `src/03_score.py` — written and run (no model call)

- Reads `data/raw/FunctionEC_212.json` (read-only), `extractions.csv` and
  `manual_annotation_200.csv` (only to define the sample of 200).
- **Checks printed**: 212 records read, 212 extractions, 0 missing, **0 row deleted**, 200
  `row_id` annotated.
- **Main result**: 4-level EC code **184/212 = 86.8 %** [81.6 ; 90.7]. EC class:
  **195/212 = 92.0 %** [87.5 ; 94.9].
- **By `code_explicite`**: with a code **184/195 = 94.4 %**; without a code **0/17**. Class:
  194/195 = 99.5 % against 1/17 = 5.9 %.
- **Multi-label**: code **5/13 = 38.5 %** against 89.9 % for non multi-label. Class: 92.3 %
  against 92.0 % (no difference).
- **By true class** (code): 1 = 96.0 % (24/25), 2 = 87.8 % (72/82), 3 = **76.9 %** (50/65,
  the lowest), 4 = 85.7 % (6/7), 5 = **100 %** (15/15), 6 = **100 %** (15/15), 7 = 66.7 %
  (2/3). Classes 4 and 7 (< 10) flagged. **The 100 % of classes 5 and 6 are flagged as
  unusual**: to be checked before drawing anything from them.
- **Reweighting (check)**: 0.9198 × 0.9454 + 0.0802 × 0.0000 = **86.95 %** [83.9 ; 89.5], very
  close to the direct rate of 86.8 %: the stratification does not change the conclusion.
- **"non trouvé"**: code 16/212 = 7.5 % (16/17 of those without a code); name 1/212 = 0.5 %
  (row 40, correct).
- **Invented codes**: **0/212** — criterion 4 of "what would prove me wrong" is **not**
  triggered.
- **Text/label disagreements**: **12** rows, including **6 multi-label** (the model chose
  another code **present in the label**: rows 17, 76, 94, 110, 160, 208) and **6 genuine
  disagreements** (rows 57, 85, 125, 134, 135, 165). All counted as **errors** against the
  `label`; none is an invention.
- **Comparisons** (`03_comparisons.csv`): explicit yes−no gap = **+94.4 pts** [75.5 ; 96.8]
  for the code; multi-label yes−no = **−51.5 pts** [−72.5 ; −25.0]; code − class (paired) =
  **−5.2 pts** [−8.5 ; −2.4], exact McNemar p = 0.00098 (0 cases code right/class wrong, 11
  cases class right/code wrong).
- **Independent check**: separate recomputation, different code, without importing the
  script → **184/212** and **195/212** identical; 28 code errors listed one by one (16 "non
  trouvé" + 12 disagreements), 17 class errors (16 "non trouvé" + row 135, 2.4.99.28 against
  3.4.16.4).
- **Choice made without asking** (to be validated): addition of the paired comparison
  code − class (bootstrap + McNemar) and of the multi-label comparison in
  `03_comparisons.csv`; these are accuracy comparisons with CIs, in the spirit of step 3, but
  they are not listed word for word in `plan.md`.
- Files written: `results/03_accuracy.csv` (32 rows), `results/03_comparisons.csv` (5 rows),
  `results/03_text_label_disagreements.csv` (12 rows).
- **No model call. `data/raw/` intact.**

## 2026-12-01 (continued) — `04_errors`, `02b`, `11_interpreting`, `12_ceiling`, `13_figures`

### `04_errors.py` — structured errors?

- 28 code errors out of 212. **The model planned by `plan.md` is not estimable**:
  `code_explicite = non` gives **17 errors out of 17** → **perfect separation**. The script
  detects it (`status = separation`) and says so; it does not display an artificially huge
  coefficient as if it were valid.
- Even without `code_explicite`, the model with the 6 class dummies **does not converge**
  (classes 5 and 6 with no error at all → almost complete separation). Recorded.
- **Model retained** (`log length` + `multi_label`): **AUC 0.809**, pseudo-R² 0.206, 28
  events, 9.3 events per parameter. Length: OR **8.46** per log unit [2.62 ; 27.3],
  p = 0.00035. Multi-label: OR **15.6** [4.0 ; 60.1], p = 7.1e-05.
- With "class 3" added: OR 2.44 [0.97 ; 6.13], p = 0.057, AUC 0.815.
- **Exact tests** (`04_tests_exacts.csv`): multi-label OR 14.3 (p = 2.9e-05); class 3 OR 3.1
  (p = 0.0076); length > median OR 4.4 (p = 0.0019); ambiguity OR 6.7 (p = 0.00019); class 1
  OR 0.25 (p = 0.21).
- **Choices made without asking**: (a) fallback model without `code_explicite`; (b) final
  model length + multi-label; (c) addition of a "class 3" dummy; (d) file
  `04_tests_exacts.csv` and Fisher tests (the plan allows them for few events, section "Power
  and limits"); (e) test on `ambiguite`, not planned at step 4. All are flagged in the `note`
  column.

### `02b_extraction_summary.py` — extraction figures

- 216 attempts, 212 `ok`, 4 `parse_error`, **212/212 `row_id`**, a single line with
  `num_predict = 1000` (row 160), a single model / digest / version / prompt hash.
- Latencies: min 18.9 s, median 34.7 s, max 110.6 s, mean 37.8 s.
- `thinking_chars` exists on **1 line** only (row 160, 1022 characters): the field was added
  to the script on 2026-12-01, the 215 earlier attempts do not carry it. The script says so
  instead of letting one believe everything was checked.

### `11_interpreting.py` — copy vs interpret

- **Name comparison**: the rule of the plan applied strictly, with an implementation decision
  to validate: the model name must **contain all the words** of the reference name (any
  order), after removing parentheses, the "also known as" glosses and the "from …"
  qualifiers. Consequence: a **vaguer** name is incorrect (`kinase` ≠ `histidine kinase`); a
  more precise name or one followed by an identifier remains correct. The 28 names judged
  incorrect were read one by one.
- On the 200 texts: **code 173/200**, **name 172/200**, **type_preuve 104/200 (52.0 %)**, 5
  categories 105/200 (52.5 %).
- Reweighted: code **86.95 %**, name **85.93 %**, type_preuve **52.06 %**.
- **The name is not less reliable than the code**: gap +0.5 point [−6.5 ; +7.5], McNemar
  p = 1. Theory 3 is therefore **false for the name** and **true for the evidence type**
  (+34.5 points, p = 1.9e-14).
- **The evidence type is the weak point**: on the **90** texts annotated "aucune", the model
  finds none in **18** only; it answers "alignement" 26 times, "autre" 21 times, "domaine" 16
  times. It **fabricates evidence** where the annotator sees none.
- Case checked by hand: **row 18**, a text of 1160 characters describing a chemical reaction
  with no alignment at all; the model answers `alignement`. The annotation "aucune" is the
  right one.
- Groups < 10: `motif` (9) and `site_actif` (3) flagged.
- **Choices made without asking**: file `11_comparisons.csv` (paired differences) and
  `11_type_preuve_confusion.csv` (confusion matrix), useful for the interpretation.

### `12_ceiling.py` — ceiling

- 17 texts without a code: **0 correct code**, **16 "non trouvé"**, 1 other code genuinely
  written (row 165), **0 invention**. Point 4 of "what would prove me wrong" is **not**
  triggered.
- Reference: 184/195 = 94.4 % when the code is written.

### `13_figures.py` — figures

- 4 PNG in `results/` (group, class, copy/interpret, length) + the plotted numbers in
  `results/13_figure_data.csv`.
- Error rate by length quintile: 4.8 % → 4.7 % → 14.3 % → 16.3 % → 26.2 %. The relation is
  not monotone at the start, it is afterwards.
- **No model call. `data/raw/` intact.**

## 2026-12-01 (end) — `analysis.md` (then `report.md`), figure-by-figure reread, corrections

### `analysis.md` — written in English

Structure **Analysis → Verification → Reflection** (50 / 20 / 30), as the brief asks. Every
table names the `results/` file and the script that produced it. Sections: summary (5
points), question and design, analysis in 9 subsections (extraction, headline number,
selection among codes, explicitness, multi-label/length/ambiguity, copy vs interpret, EC
classes, ceiling, what the numbers do not say), verification, reflection, limits,
reproduction.

### Reread figure by figure (all checked against `results/`)

- Checked and **exact**: 184/212 [81.6 ; 90.7]; 195/212; −5.2 pts [−8.5 ; −2.4] p = 0.00098;
  194/18 → 94.8 % / 0 %; 172/24 → 98.8 % / 58.3 %; multi-label 13/5 (38.5 %) against 199/179
  (89.9 %); Fisher OR 14.3 p = 2.9e-05; length OR 4.4 p = 0.0019; ambiguity OR 6.7
  p = 0.00019; quintiles 4.8 / 4.7 / 14.3 / 16.3 / 26.2 %; code 173/200, name 172/200,
  type_preuve 104/200; paired comparisons +0.5 / +34.5 / +34.0 pts; confusion matrices; 0/17
  at the ceiling; 6 text/label disagreements = 2.8 pts.
- **Three errors found and corrected**:
  1. the multi-label CI in the regression table had been copied from another model:
     `[4.6 ; 89.4]` → **`[5.4 ; 76.5]`** (exp of the log-odds bounds 1.6845 and 4.3377); the
     OR in the summary goes from 15.6 (model with class 3) to **20.3** (model retained).
  2. "the run took about 133 minutes": 133.6 min is the **cumulative model time**, not the
     elapsed time (≈ 10 h between the first and the last call). Both are now written, with
     the source.
  3. "slightly lower" for names on the texts with a code: 84.7 % against 94.5 % is not
     "slightly" lower. Corrected.
- **Also corrected**: "216 attempts: 4 failed on JSON truncation" → 4 parsing failures (1
  empty answer row 55, 3 truncated JSON row 160), and "17 texts that do not contain the
  reference code" → "contain none of the label's codes" (17 = no code of the label; 18 =
  first code absent).
- **Measure added**: the first version of the name comparator gave **91/200 (45.5 %)**
  instead of 172/200 (86.0 %), i.e. **40 points** of understatement, not 20. Recomputed by
  re-implementing the old rule on the same files; the figure is now in `mistakes.md` (entry
  12) and in the reflection of the analysis.
- **Sources added** to tables 2.4 and 2.7, and to rows 1–2 of table 2.5.

### `plan.md` — decisions 24 to 28

Headline number (4-level code, first code, 212); implementation rule for names (containment);
regression in separation → model declared not estimable + reduced model + exact tests; list of
the additional result files of 2026-12-01; reminder that no causal analysis, imputation or
deletion is done.

### Reproducibility

Full pipeline re-run with no model call, in order: `02b`, `03`, `04`, `11`, `12`, `13`, `14`.
**No file in `results/` changed** (git sees no modification) and `14_verify.py` passes **15/15**
again. The figures of the analysis are therefore reproducible from the data and the code.

### Still to do (not blocking)

- **Human recount** of the headline number from `results/14_headline_check_export.csv`
  (Numbers: `COUNTIF(D2:D213;1)/212` → expected 184/212); to be recorded in
  `annexes/verification.md` §3 and here.
- Fresh session with GLM-5.3-Flash Free (session output, not graded).

## 2026-12-01 — Human recount of the headline number (done)

- The user opened `results/14_headline_check_export.csv` in Numbers and computed
  `COUNTIF(D2:D213;1)/212` on the `code_identique` column.
- **Result: 0.86792452830188 = 184/212**, identical to `results/03_accuracy.csv`.
- This is the only check that runs none of the agent's code. It validates the
  **arithmetic** on the exported column, not the parsing of the 212 raw outputs nor the
  comparison with the `label` (those remain covered by checks 7, 8 and 13 of
  `14_verify.py`).
- Recorded in `annexes/verification.md` §3 and in the table of §3 of the analysis; the two
  sentences "prepared and still to be done" have been replaced.

## 2026-12-01 — Two hand-ins instead of three (user decision)

The brief says: "At the end you hand in two things: your analysis, and a record of where the
agent went wrong and how you found out." Three files had been prepared; they are reduced to
**two hand-ins**.

| Hand-in | File | Axes |
|---|---|---|
| 1. The analysis | `analysis.md` | Analysis 50 % + Verification 20 % (§3 + Appendix A) |
| 2. The record of errors | `mistakes.md` | Reflection 30 % |

### What changed

- `report.md` → **`analysis.md`** (`git mv`).
- `verification.md` → **`annexes/verification.md`**, with a header "working copy, not
  submitted separately". The user asked to **keep a copy**.
- **Appendix A** added to `analysis.md`: the full verification log (A.1 the 15 automated
  checks, A.2 the checks by reading, A.3 the checks outside the agent, A.4 what is not
  verified, A.5 what verification changed).
- **§4 Reflection removed** from `analysis.md`: it duplicated the 30 % axis, which is the
  second hand-in. One sentence points to `mistakes.md`. The following sections are renumbered
  (Limitations §4, Reproduction §5).
- `mistakes.md`: content unchanged, but it is now **hand-in 2**; its closing summary (four
  recurring patterns + practical consequence) carries the reflection.
- `plan.md`: table of the **two hand-ins** in place of the old list of deliverables;
  "Deliverable 1" points to `analysis.md`, verification is its §3 + Appendix A.
- `AGENTS.md`: the rule on the final write-up is replaced by the rule of the **two hand-ins**
  (analysis.md + mistakes.md; `annexes/` is not submitted).
- `annexes/defence_sheet.md`: working note for the user — 12 claims to be able to defend
  (source, what would contradict them), likely questions, passages that are interpretation
  and not fact, decision on the AI-use declaration, checks before sending. **Not submitted.**

### No figure modified

No analysis, no model call, no line of `results/` touched. Checks re-run: `14_verify.py`
15/15, `data/raw/` intact.

### Submission list

1. `analysis.md` (analysis + verification).
2. `mistakes.md` (record of errors).

Not submitted: `annexes/`, `journal.md`, `plan.md`, `codebook.md`, `src/`, `data/`,
`results/`. Deadline: **6 December 2026**.

## 2026-12-01 (evening) — T1 translation, fresh-session run A, and its failure

### 1. T1 — the four prose documents rewritten in English

- `data/README.md`, `codebook.md`, `plan.md`, `journal.md` translated into English (T1 of the
  translation task approved by the user). The two hand-ins were already in English.
- **Kept in French on purpose**, because they are data, not prose: the column names and the
  values written by the annotator (`oui` / `non`, `alignement`, `domaine`, `motif`,
  `site_actif`, `autre`, `aucune`, `non trouvé`), quoted verbatim by the two hand-ins and by
  the scripts. `codebook.md` §8.6 gives the English equivalent of each one.
- **Numbers preserved, checked file by file** with a script that extracts every numeric
  token from `git show HEAD:<file>` and from the new file and compares the two multisets:
  - `data/README.md`: 88 → 88 tokens, 0 change;
  - `codebook.md`: 196 → 199 (three added pointers: `200` and two `§8.6`); no value lost;
  - `plan.md`: 654 → 652 (two standalone "1" in prose, "a single pass" phrasings);
  - `journal.md`: 1677 → 1673 (four "1" in prose, "a single pass" / "a single row" ×2 /
    "a single model, digest, version and prompt hash"). No figure changed.
- The French `PROMPT_TEMPLATE` inside `src/02_extract.py` is **not** translated: it is the
  instrument, its sha256 is logged on every JSONL line, and translating it would invalidate
  the 212 extractions. Its language difference with the English source texts is documented,
  not silently changed.

### 2. T2 — code prose: started, not finished

- Target: comments, docstrings, printed messages and `argparse` help in the 18 scripts
  (**436 accented lines**: 64 comments, 252 docstring lines, 120 print/help lines).
- Line kept **unchanged** on purpose: every string written to a file (CSV headers, values,
  `metric`/`group` keys, `note` columns, generated HTML, JSON keys) and the prompt template,
  so that re-running the pipeline must reproduce byte-identical files in `results/`.
- Five parallel translation subagents were launched for this; **all five failed** with
  "Free usage limit reached". No file was translated by them. T2 is therefore still open.

### 3. Fresh-session run A — 25 texts out of 212, then the server died

- Purpose: same model, same frozen prompt, same digest, **a session that had not seen the
  first run**, on the 212 texts, to see whether the headline reproduces (`fresh_run/`).
- Set-up: byte-identical copy of `src/02_extract.py` (sha256
  `42050b4b2fc201828e2717ff4541692f400c9cd24d6d65c5b43e282fad402f16`), `data/raw` symlinked,
  own `data/derived/`, own log. Started by the agent, in the background.
- **What happened**: 25 texts succeeded from **18:33:58** to **19:16:06 UTC**, at a median
  latency of **100 s** (max 200.8 s) instead of the 35 s of the first run. At **19:19:03 UTC**
  the call returned `RemoteDisconnected`; every later call returned
  `Connection refused`. The script retried 3 times per text and went on to the end:
  **561 error lines**, **120.4 min**, `25 réussi(s), 187 échec(s)`, exit code 1.
- **Cause**: the Ollama server died. It was **starved by the agent itself**: the five
  translation subagents were launched on the same 16 GB machine where the 13 GB model was
  running, three minutes before the first failure. `pgrep -fl ollama` now returns nothing.
  The link is *most likely* but **not proven**: no memory log was taken while it happened.
  Logged as mistake 16 in `mistakes.md`.
- **What it does not invalidate**: nothing in the 212-text headline. The fresh run wrote to
  `fresh_run/data/derived/`, never to `data/derived/`; `data/raw/` untouched, no extractions
  overwritten.
- **What the 25 finished texts do show**, compared row by row with the first run:
  - 4-level code, EC class and enzyme name: **identical on 25/25**;
  - `type_preuve`: **identical on 23/25**; row 11 `alignement` → `motif`, row 18
    `alignement` → `autre`;
  - code exact against the first code of the `label`: **22/25 in the fresh run and 22/25 in
    the first run** on the same 25 records.
  This is a **partial** check (`n = 25`), labelled as such: it suggests that the "copy"
  columns are stable at temperature 0 and that the "interpret" column is not, but it is not
  a replication of the 212-text result, and it says nothing about model dependence.
- **Not done**: the run is not resumed (the server must be restarted), so no
  `results/15_fresh_run.csv` was produced and no comparison with the headline is claimed.

### 4. State at the end of this step

- `data/raw/` intact; `.env` never opened; no API key; no model call after 19:16:06 UTC.
- Working tree: the four translated documents, `mistakes.md` (entry 16), `fresh_run/`
  (25 texts + 561 logged failures) — all uncommitted.
- Open: T2; the fresh run; the autonomous run; the consolidated list of choices made
  without asking; the teacher email; the PDF export; the final commit.

## 2026-12-03 — Ollama restarted, fresh run resumed with a watchdog

- **Ollama restarted by the user** (`Ollama.app`); checked with read-only calls:
  `GET /api/version` → **0.40.19**, `GET /api/tags` → `gpt-oss:20b`, digest
  **`f38aa0c5…fdfe`**, identical to the one recorded in `plan.md`. No generation call.
- **Fresh run resumed**, 187 texts remaining (25 already `ok`, rows 1–25 skipped by the
  script's own resume logic). The extraction script is **untouched**: sha256
  `42050b4b2fc201828e2717ff4541692f400c9cd24d6d65c5b43e282fad402f16`, so the second run stays
  comparable with the first.
- **Watchdog added** (`fresh_run/launch.sh`): it starts the script, records its PID, and if
  the server is unreachable on **6 consecutive checks (~3 min)** it kills the run instead of
  letting it retry the remaining texts for an hour, as happened on 2026-12-01. This is the
  circuit breaker proposed in mistake 16. The launcher is outside the extraction script, so
  the hash above is unaffected. Decisions are appended to `fresh_run/watchdog.log`.
- **Nothing else runs on the machine during the run**: no subagent, no background job, no
  build. Only text edits (markdown) are made while it runs.
- **T2 dropped** (decision of the user on 2026-12-03, after the same instruction had listed
  "T1, T2" again). T1 (the four prose documents: `data/README.md`, `codebook.md`, `plan.md`,
  `journal.md`) is done. T2 (436 accented lines of comments, docstrings, printed messages and
  `argparse` help in the 18 scripts) is **not started** — with one correction established on
  2026-12-03: the docstrings of `src/01_load.py` and `src/11_interpreting.py` had already been
  translated on 2026-12-01 at 19:43, and are left in English. The other 16 scripts, and every
  printed message, argument name and string written to a file, keep their French prose. This
  is a **declared exception** to the "everything in English" rule, limited to the code, which
  is neither graded nor submitted; the two hand-ins and the four documents are in English.
  The two translated files are **docstring-only**: their AST is identical once docstrings are
  removed, so no result can change (checked by `ast` comparison against `HEAD`), and the
  sha256 of the extraction script `02_extract.py` — the instrument — is untouched.
- **New script `src/15_fresh_run.py`** (no model call) and its output
  `results/15_fresh_run.csv` + `results/15_fresh_run_diffs.csv`: compares the two runs column
  by column. Run now on the 25 finished records, as a check that the script works:
  - code, class and name **identical 25/25**; `type_preuve` identical **23/25**
    (row 11 `alignement` → `motif`, row 18 `alignement` → `autre`);
  - code exact against the first code of the `label`: **22/25 in both runs**.
  These figures will be recomputed on the full 212 when the run ends; the partial `n = 25`
  must never be quoted as a replication.
- **Also written**: `annexes/email_teacher.md` (six numbered questions, saved as a draft,
  not sent) and `annexes/choices_without_asking.md` (14 choices, their effect on the numbers,
  and an honest guess at which would have been refused).

## 2026-12-03 (evening) — Fresh run finished: 212/212, and the headline reproduces exactly

- **Run ends at 21:25:38 UTC** after 194.6 min: **185 succeeded, 0 failed** on the resumed
  batch (rows 26–212), plus the 25 already done → **210/212**. The watchdog never fired.
- **Two texts missing, the same two as in the first run**: rows **55** and **160**, both
  stopped by the **400-token cap** (`done_reason = length`, `eval_count = 400`; row 55
  returns an empty answer, row 160 a 33-character truncated JSON) after 3 attempts each.
  The failure is a property of the text, not of the session.
- **Rows 55 and 160 re-run alone** with `--num-predict 1000` (the documented exception of
  `plan.md`, approved by the user): both `ok` in one attempt, **121.2 s** and **88.0 s**;
  `extractions.csv` now has **212 rows**. Their answers are **identical to the first run's**
  (row 55 `5.1.3.13` / `domaine`; row 160 `3.1.3.86` / `autre`).
- **Comparison tool**: `src/15_fresh_run.py` (no model call) reuses the name and evidence
  comparators of `11_interpreting.py`. Outputs `results/15_fresh_run.csv` (12 rows) and
  `results/15_fresh_run_diffs.csv` (33 rows). The 12 rows include the per-column identity
  counts and the accuracy of **each** run on the same records.
- **Results on the 212 records**:

  | | first run | independent session |
  |---|---|---|
  | EC code exact | **184/212 = 86.79 %** | **184/212 = 86.79 %** |
  | EC class exact | 195/212 = 91.98 % | 195/212 = 91.98 % |
  | name correct (200) | 172/200 = 86.0 % | 172/200 = 86.0 % |
  | evidence type correct (200) | 104/200 = 52.0 % | 101/200 = 50.5 % |

  Identity per column: code **212/212**, class **212/212**, name **202/212**, evidence type
  **189/212**. All **33** differences are in the name (10) or the evidence type (23); none
  in the code or the class.
- **Reading**: the headline is stable and reproduces exactly; the copy columns are
  deterministic at temperature 0; the interpretive column carries about **1.5 points** of
  run-to-run noise (one row in nine changes label), which is twenty-three times smaller than
  the 34.5-point gap between copy and interpret columns. The name differences are surface
  variants accepted by the comparison rule, which is why the name score does not move.
- **Documentation updated**: `analysis.md` — summary point 6, new §3.1 with the table,
  limitation on determinism, Appendix A.1 note on why this check is outside `14_verify.py`,
  Appendix A.4 on "a different model"; `mistakes.md` — entry 16 completed (what the incident
  did **not** destroy) and pattern 3 of the summary now cites it.
- **No other model call.** `data/raw/` untouched; the first run's files untouched
  (`fresh_run/` has its own `data/derived/`).

## 2026-12-03 (pre-commit check) — a false statement about the working tree

- **What was checked.** Before committing, `git status --short` and `git diff` on every
  modified file. Two scripts were modified: `src/01_load.py` and `src/11_interpreting.py`,
  both dated **2026-12-01 19:43**, with English docstrings.
- **Why it matters.** The entry above said "No script prose was modified", and the T2
  decision was described as "the scripts keep their French prose". Both statements were
  false for these two files. The translation was made on 2026-12-01, during the T1 evening,
  and never declared.
- **Scope of the change, verified.** `git diff` shows docstring lines only; an `ast`
  comparison against `HEAD` with docstrings removed is **identical** for both files, so no
  executable line, printed message, argument or file content changes. `results/` is
  unmodified (`git status` lists no file there), and `src/02_extract.py` — the extraction
  instrument — keeps its sha256
  `42050b4b2fc201828e2717ff4541692f400c9cd24d6d65c5b43e282fad402f16`.
- **Decision taken.** Keep the two translated files and declare them, rather than revert
  silently: reverting would hide the fact that the claim had been wrong. They are now
  described in the T2 paragraph above, in mistake 17 of `mistakes.md`, and as choice 17 of
  `annexes/choices_without_asking.md`.
- **Rule proposed.** Never state a property of the working tree ("unchanged", "not
  modified", "clean") from memory: run the command that shows it and quote its output. This
  is the same failure as "a clean exit looks like work" (mistakes 11–13), applied to git.

## 2026-12-03 (final check) — numbers cross-checked, PDFs exported, verification re-run

- **Cross-check of §3.1 and the summary against the files.** Every figure was compared with
  `results/15_fresh_run.csv` and `results/15_fresh_run_diffs.csv` (33 rows: 10 `nom_enzyme`,
  23 `type_preuve`). Result: 184/212, 195/212, 172/200, 104/200, 101/200, 212/212, 202/212
  (95.3 %), 189/212 (89.2 %) and −1.5 points are all correct.
- **One wrong quantity found and corrected**: the text said the evidence type changes on
  "one row in six". It is **23/212 = 10.8 %, one row in nine**; the "one in six" was the
  ratio for *any* difference (33/212). Corrected in `analysis.md` §3.1 and in the journal
  entry above; logged as mistake 18.
- **Second correction, found by `git status`**: two scripts (`src/01_load.py`,
  `src/11_interpreting.py`) had English docstrings since 2026-12-01 19:43, although the
  journal said "no script prose was modified". The AST with docstrings removed is identical
  to `HEAD` for both files, `results/` is unmodified, and `src/02_extract.py` keeps its
  sha256 `42050b4b…`. Kept and declared; logged as mistake 17.
- **Verification re-run**: `uv run python src/14_verify.py` → **15/15 checks pass**, no model
  call, `data/raw/` untouched.
- **PDF export** (pandoc 3.8 → HTML5 → Chrome headless, A4, `annexes/pdf.css`):
  `analysis.pdf` (7 pages) and `mistakes.pdf` (9 pages), at the project root. Rendered pages
  were inspected as images: tables, code spans and page breaks are readable. Both PDFs are
  generated from the Markdown files, which remain the source.
- **Commit**: `git add -A` then one commit with all changes since `62aa5cc` (four translated
  documents, new `analysis.md` §3.1, `mistakes.md` 17–18, `fresh_run/`, `results/15_*`,
  `src/15_fresh_run.py`, the two annexes, the PDFs): **`e64991f`**. `fresh_run/run.pid` is
  excluded (stale runtime state, added to `.gitignore`). Working tree clean after the commit.

## 2026-12-03 (after the hand-ins) — Ollama closed

- **Model work is finished**, so the server was shut down at the user's request. `osascript
  -e 'quit app "Ollama"'` returned `-128` (cancelled), so the app process was terminated with
  SIGTERM (`kill 34181`), then a stray `ollama` process left from an earlier shell
  (`kill 34761`).
- **Checked after closing**: `GET /api/version` no longer answers, **port 11434 closed**, no
  `Ollama.app`, `ollama serve` or `llama-server` process remains; the 13 GB the model held is
  released. No file was written by this operation.
- **Consequence**: no further extraction is possible until the app is started again; the
  committed results are unaffected.

## 2026-12-04 — `16_mistakes_check.py`, and two false sentences it caught

- **Why**: the user asked which claims in `mistakes.md` she could check herself. A script is
  better than a reading list: `src/16_mistakes_check.py` re-derives every figure that can be
  re-derived and writes `results/16_mistakes_check.csv` (12 checks, all passing after the
  corrections below).
- **First run: 8/10.** Two failures, and both were in the hand-in, not in the script:
  1. **Rows 55 and 160 did not fail "identically".** The first run hit the 400-token cap on
     row 55's **first** attempt only; attempt 2 returned `ok` with `eval_count = 265`. Row 160
     failed three times at 400 and was re-run with 1 000 tokens. In the fresh run, both rows
     failed three times at 400 and both were re-run with 1 000. Corrected in `analysis.md`
     §3.1 and in mistake 16.
  2. **`think: false` did not merely "reduce" reasoning.** The first run logged reasoning on
     **one** line — the row 160 retry, 1 022 characters — because the `thinking_chars` field
     was added only at the very end of that run; the other 215 lines carry no such field.
     The fresh run logged reasoning on **218 of 218** model responses, 138–1 626 characters
     (median 436), with the same digest, prompt and parameters. It did not change the codes:
     **212/212 identical**. Added to mistake 9 and to `analysis.md` §3.1; the causal link
     between reasoning and the 23 evidence-type differences is **not** claimed.
- **Not changed**: `plan.md` still says "reasoning is not fully disabled, only reduced",
  which the fresh run shows is too optimistic. The plan is the frozen design and is only
  edited with the user's approval, so the correction is proposed, not applied.
- **Also**: the intro sentence "Entries 8–15 … the most informative" is now "8–18".
- **Verification**: `14_verify.py` re-run after the edits (15/15); PDFs regenerated.

## 2026-12-04 — `plan.md` corrected on reasoning (with the user's approval)

- The "Thinking, confirmed reservation" bullet said reasoning was "**not** fully disabled,
  only reduced". The fresh run shows it was present on **218 of 218** responses, so the
  sentence was replaced, with the user's explicit approval, by: reasoning is **not**
  disabled and was **not suppressed at all** in the second session; the `thinking_chars`
  field was added only at the end of the first run, so that session cannot say how often the
  model reasoned; the codes stayed identical on **212/212**, so the copy column is robust to
  it, and no causal link to the 23 evidence-type differences is claimed.
- The design decision at the top of the section ("**Thinking: disabled**", 2026-11-30) is
  left as the decision that was taken; the reservation bullet is what records that it did
  not hold. No other line of `plan.md` was touched, and no script was modified.

## 2026-12-04 — Appendix A.3 said the fresh session was "not done"; it was done

- The user's question exposed a stale paragraph in `analysis.md` Appendix A.3: "Same
  question in a fresh session with the other recommended model (not done)". The fresh
  session **was** done on 2026-12-03, with the **same** model and all 212 texts (option A,
  §3.1); the brief asks for a fresh session **or** the other model, so GLM-5.3-Flash Free
  was an alternative, not an additional requirement.
- Paragraph replaced: it now points to §3.1 and `results/15_fresh_run.csv`, states that the
  other model was not used and why (like-for-like comparison on 212 records), and keeps the
  "not graded" status. **No model call**; `analysis.pdf` regenerated.

## 2026-12-04 — Four clarifications requested by the user

1. **Why `code_ec` and `classe_ec` are not hand-annotated** is now stated in
   `analysis.md` §1: the `label` already provides the reference; annotating would duplicate
   it, break the blind rule of `codebook.md`, and create a second reference that could be
   preferred after seeing the model's answers. The manual annotation stays limited to the two
   columns the dataset does not provide.
2. **The regression separation** is stated with its mechanism in `analysis.md` §2.5 and in
   `plan.md` decision 26: 10 parameters for 28 errors (2.8 events per parameter), perfect
   separation, maximum likelihood diverging, and the artificial figures the software still
   returns (OR 2.7e-21, p = 0.9994, AUC 0.975).
3. **"Theory 4"** is renamed: §1 now separates the three **hypotheses** from the
   **falsifier** (outside knowledge), and §2.8 reads "the outside-knowledge falsifier is not
   supported". No number changed.
4. **The "not done" statement** in `plan.md` (session outputs "to do if time allows") is
   replaced by the actual status: headline recount done, fresh session done on 212 texts,
   choices list done, autonomous second analysis not done. `analysis.md` Appendix A.3 had
   already been corrected in the previous entry.

## 2026-12-04 — Review of the user's own `Reflexion.pdf` (access outside the project)

- The user attached her own reflection draft (`Reflexion.pdf`, outside the project) and asked
  for a review. Read **read-only**, at her request, with a temporary PDFKit helper; the
  extracted text and the helper were deleted after the review and **no copy was kept** in the
  project. No file of the project was modified by this read.
- The draft contains **3 complete entries** (type_preuve, name comparison, overlapping
  evidence categories) and the **heading of a 4th** ("Reading files outside the project
  folder"); page 2 of the PDF is otherwise blank, so the file appears truncated.
- The criterion image attached by the user is the **Verification (20 %)** row, not the
  **Reflection (30 %)** row. The review therefore uses the Reflection wording quoted in
  `plan.md`: *what went wrong, why, and what that implies for the trust to place in the agent
  next time*.

## 2026-12-04 — Review of the full `Reflexion.pdf`, and a wrong number in entry 10

- The user sent the **correct** file (`~/Downloads/Reflexion.pdf`, **6 pages, 18 entries**),
  read **read-only** at her request with a temporary PDFKit helper. The helper and the
  extracted text were deleted after the review; the only file kept is
  `annexes/reflection_missing_pieces.md`, which contains **my draft sentences**, not a copy
  of her document. This is the second outside access logged for this file; the first entry
  above covers the earlier, truncated `~/Documents/Reflexion.pdf`.
- **Review.** The draft covers all 18 incidents and its “what went wrong / how I found it”
  is strong. The **why** is explicit in 3 entries, implicit in 4 and absent in 11; the
  **trust implication** is only in the final paragraph. The four-pattern summary is the best
  part. The review is in the conversation; the missing sentences are drafted in
  `annexes/reflection_missing_pieces.md` for the user to adapt, not to paste verbatim.
- **Factual error found.** Entry 10 quoted **OR 3.7e-13, p = 0.9996**, while
  `results/04_model.csv` gives `code_explicite`: **OR 2.751e-21, p = 0.9994** (AUC 0.975).
  The p 0.9996 is the p of `classe_1`, not `code_explicite`; the OR 3.7e-13 is not in any
  `results/` file. Corrected in `mistakes.md` entry 10 to **2.75e-21 / 0.9994**.
- **New check.** `src/16_mistakes_check.py` now has **E10-2**, which reads the prose of
  `mistakes.md` entry 10 and verifies that it quotes the kept OR/p and not 3.7e-13/0.9996.
  This is the gap the old 12 checks left: they checked the CSV, not the sentence. The script
  now passes **13/13**; `results/16_mistakes_check.csv` is rewritten.
- **PDF.** `mistakes.pdf` regenerated from the corrected Markdown (9 pages). `14_verify.py`
  **15/15**; no model call; `data/raw/` untouched.

## 2026-12-04 — Hand-in structure corrected: analysis alone, reflection + verification

- The user corrected the grouping: **Document 1 = Analysis (50 %)** only; **Document 2 =
  Reflection (30 %) + Verification (20 %)**. The previous `plan.md` had the opposite
  grouping (`analysis.md` = Analysis + Verification; `mistakes.md` = Reflection).
- **`analysis.md` / `analysis.pdf`** now contain Analysis only: §3 and Appendix A removed;
  header and summary point 6 updated; a one-line pointer at the end of §2 says where the
  checks are. `analysis.pdf` regenerated (7 pages, 10.5 pt).
- **`annexes/verification_part.md`** created from `annexes/verification.md`, with a
  first-person intro ("what I checked, how, against what"); `verification_part.pdf` rendered
  (3 pages).
- **`reflection_verification.pdf`** merged: the user's reflection PDF (6 pages, copied to
  `annexes/reflection_part1.pdf`) + `verification_part.pdf` (3 pages) = **9 pages**, Part 1
  first, Part 2 second.
- **Known limitation of the merge.** PDFKit preserves the visual pages but drops the text
  layer of Part 1: `PDFPage.string` returns 0 characters on the merged reflection pages,
  while the original `annexes/reflection_part1.pdf` is text-searchable. The verification
  pages keep their text. No text is lost visually; the original is kept for a searchable
  copy. A text-based rebuild would lose the user's formatting, so the merge was preferred.
- **Still to correct in Part 1.** The user's PDF still says **OR 3.7e-13, p = 0.9996** in
  entry 10; the corrected sentence is in `mistakes.md` and in
  `annexes/reflection_missing_pieces.md`. The merged draft inherits the wrong number from
  Part 1; the user must re-export her PDF with the correction, then the merge is redone.
- **`plan.md`** updated: hand-in table, criterion wording from the picture ("why it went
  wrong", "relying on the agent next time", "tested rather than accepted"), consequences.
- **`mistakes.md`** header now says it is the working base for Part 1, not the submitted
  document. `mistakes.pdf` regenerated (9 pages) as the working base.
- **Checks.** `14_verify.py` 15/15; `16_mistakes_check.py` 13/13; no model call;
  `data/raw/` untouched.
- **Outside access.** `~/Downloads/Reflexion.pdf` copied to `annexes/reflection_part1.pdf`
  at the user's request for the merge; logged.

## 2026-12-05 — Repository brought in line with the submitted PDFs, README written

**Outside access.** The user attached her two final documents from `~/Desktop`; both were
read (read-only) for the review and copied into the project at her request. Logged here per
the standing rule. No other file outside the project was opened.

- `BA-AI-Analysis (1).pdf` -> `analysis.pdf` (8 pages). The previous copy was 7 pages and
  numbered its sections 4 and 5, leaving a gap after §2; the submitted version numbers them
  3 and 4.
- `BA-AI-Reflexion (1).pdf` -> `reflection_verification.pdf` (11 pages: 7 of reflection, 4 of
  verification). The previous merged file was 9 pages, built from the earlier 6-page
  reflection, and still carried **OR 3.7e-13, p = 0.9996** in entry 10. The submitted
  document now gives the first-run values as the artefact and the final-run values
  (2.7e-21, p = 0.9994) as the ones the analysis quotes, which matches `results/04_model.csv`.
- **The text layer is intact.** All 11 pages of the submitted PDF return text through PDFKit
  (2682 characters on page 1). The earlier loss of the text layer was a property of the old
  file, not of the merge; the limitation noted on 2026-12-04 no longer applies.

**`analysis.md` renumbered** §4 -> §3 (Limitations) and §5 -> §4 (Reproduction), so the
markdown matches the submitted PDF. Checked that the prose is otherwise unchanged: every
prose block of `analysis.md` matches the PDF text at 7-word-gram level (44 blocks; the three
below 95 % are filenames split across a page break in the PDF). No content difference found.

**`annexes/` re-cut from the submitted document.** `reflection_part1.pdf` = pages 1-7,
`verification_part.pdf` = pages 8-11. Both keep their text layer.

**`README.md`** written (it was empty, 0 bytes). It states the question, the headline, the two
hand-ins and their axes, where `src/`/`results/`/`data/` are, the commands that reproduce
every number without a model call, the environment, and what the numbers do not say.

**Removed.** `14_headline_check_export.csv` at the repository root, byte-identical to
`results/14_headline_check_export.csv` (sha256 a0bddd6c…), so a duplicate. And
`annexes/email_teacher.md`, at the user's request: it still described the old hand-in split
(analysis + verification in one file, `mistakes.md` as the other) and would have contradicted
the submitted documents.

**Checks.** `src/14_verify.py` 15/15; `src/16_mistakes_check.py` 13/13. No model call.
`data/raw/` untouched.

**Access route.** The repository is to be published **public** on GitHub, so that the teacher
can open `results/`, `src/` and `data/` from a single link. `.env` is git-ignored and
untracked; the largest tracked file is 4 MB.

**Repository created (2026-12-05).** Public repository at
https://github.com/valentinapaluteau/my-analysis (confirmed through the GitHub API: `private
= false`, `size = 0`, default branch `main`). The remote `origin` is set to the HTTPS URL and
the README carries the link. The push itself needs the user's GitHub credentials: with
`GIT_TERMINAL_PROMPT=0` it fails on `could not read Username`, so the first push is run by
the user in her own Terminal (token) or through GitHub Desktop. Nothing is sent to GitHub
until then.

**Repository published (2026-12-05).** The first push failed twice with `Invalid username or
token`: GitHub no longer accepts an account password for git over HTTPS. After clearing the
cached credential (`printf "protocol=https\nhost=github.com\n\n" | git credential-osxkeychain
erase`) and using a Personal Access Token with the `repo` scope, the push succeeded:
`26eeefa..3498980  main -> main`, branch `main` tracking `origin/main`.

Verified on the public page and through the API: 98 files, `results/` (32 files) and `src/`
(22 files) browsable, `data/raw/` and `data/derived/` present, no `.env` in the tree, README
renders with the repository link. Local `main` and `origin/main` are identical.

## 2026-12-05 — Final check of the two submitted PDFs

**Outside access.** The user attached her two final exports from `~/Desktop`:
`BA-AI-Analysis.pdf` (8 pages) and `BA-AI-Reflexion.pdf` (11 pages). Both read (read-only) for
this check. Logged per the standing rule.

**What changed since the previous export.** Only four edits: the analysis gained the GitHub
link and one sentence changed; the reflection gained a three-line introduction at the top, the
two framing rules at the start of Part 2, and the GitHub link at the end. Nothing else moved.

**Number audit.** About 45 numeric claims re-checked against `results/` and `data/`: the
headline, the class table, the three-way split, the multi-label and length splits, the exact
tests, the reduced regression, the copy-vs-interpret table and its paired comparisons, the
evidence-type confusion matrix, the ceiling check, the quintiles, the extraction summary, the
6 text/label disagreements, the 123 aliases on 79 rows, the 13 multi-label records (9 of them
in class 3), and the 216 attempts with 4 parse errors (row 55 empty, row 160 three times
truncated). **All match**, except one.

**One error found.** §2.3 of the analysis now reads "the model copies it: **170/170**, and the
two misses are…". The table immediately above says 172 texts with one code written, 170
correct, and the summary still says 170/172. The sentence is arithmetically impossible (170
out of 170 cannot have two misses) and contradicts the table and the summary. The repository's
`analysis.md` still has 170/172, so the error was introduced in the export. **Not corrected in
the repository**; the two PDFs are left as they are until the user re-exports.

**Two smaller points.** Document 2 never states the weights (30 % / 20 %) and its new
introduction maps three of the four rubric items (what went wrong, how found, what it implies;
"why" is only in the summary of patterns). Its Part 2 heading lost the "(20 %)" suffix.

**Repository.** Unchanged at this point (`7e72d7f`, local = origin). The submitted PDFs will
replace `analysis.pdf` and `reflection_verification.pdf` once the 170/172 sentence is fixed.

## 2026-12-05 — The final reflection is in the repository; the analysis fix is not in the export

**Outside access.** The user re-exported both documents from `~/Desktop` and declared them
final. Both read (read-only). Logged per the standing rule.

**Reflection — accepted.** `BA-AI-Reflexion.pdf` is byte-identical to the copy checked earlier
(same sha256 `08808bfa…`, same 11 pages, 17:55): it carries the three-line introduction, the
two framing rules at the start of Part 2 and the GitHub link. Copied to
`reflection_verification.pdf`; `annexes/reflection_part1.pdf` (pages 1-7) and
`annexes/verification_part.pdf` (pages 8-11) re-cut from it. Text layer intact.

**Analysis — rejected, not copied.** The new export (`c98ec0b7…`, 19:03) differs from the
previous one in **one line only**: the header. It changed from

> Hand-in 1 of 2: the analysis (50 %). The reflection and verification are in the second document.

to

> This document is the analysis.

and §2.3 still reads "the model copies it: **170/170**, and the two misses are…". The table
one paragraph above says 172 texts with one code written, 170 correct, and the summary on page
1 says 170/172. The contradiction is still there, so the file was not put in the repository;
`analysis.pdf` stays as it was. The header change also drops the "50 %" and the pointer to the
second document, which Document 2 still has in the form "hand-in 2 of 2".

**Numbers re-checked on the new analysis:** identical to the previous export apart from the
header, so the earlier audit (about 45 claims) still applies and the same single error remains.

**Repository.** `reflection_verification.pdf` and the two annexes updated; the analysis is
unchanged pending a corrected export.

**Analysis accepted (third export, 2026-12-05 19:20).** `BA-AI-Analysis.pdf` differs from the
rejected export by exactly one line: §2.3 now reads "the model copies it: **170/172**, and the
two misses…". The summary (170/172), the table (172 texts, 170 correct) and §2.3 now agree, and
the following sentence about 170/170 in the stricter subgroup is correct as written. No other
change, so the ~45-number audit still applies. Copied to `analysis.pdf` (8 pages, sha256
`0d7620b4…`); the GitHub link added at the end of `analysis.md` so the source matches the PDF.
`reflection_verification.pdf` unchanged (sha256 `08808bfa…`, 11 pages).

Checks re-run on the final files: `14_verify.py` 15/15, `16_mistakes_check.py` 13/13, no model
call, `data/raw/` untouched.

## 2026-12-05 — Submitted

The user submitted the two final documents (analysis and reflection + verification) through the
course portal, with the repository link in the submission description, before the 6 December
deadline. The repository at `e4f019c` holds the same bytes as the submitted PDFs: `analysis.pdf`
sha256 `0d7620b4…`, `reflection_verification.pdf` sha256 `08808bfa…`. Nothing left open.
