# Data description

Every file in `data/raw/` is **read-only**: never modify it. Files in `data/derived/`
are produced by the scripts in `src/` (except the files holding manual decisions, which
are listed below).

## `data/raw/FunctionEC_212.json`

212 records, one per protein sequence. Fields:

| Field | Type | Description |
|---|---|---|
| `input` | text | protein sequence wrapped in `<protein>…</protein>` + question |
| `task` | text | task name (`FunctionEC-FunctionEC`) |
| `rubrics` | list | grading criteria: each item has `dimension` (text) and `evidence` (list of texts) |
| `kind` | text | input type (`protein`) |
| `solution` | text | explanation from which the extraction is made |
| `label` | text | reference EC code(s), e.g. `EC2.7.11.1` or `EC3.1.3.33,EC2.1.1.56` |

The `label` is **never** used for extraction: it serves only for the final comparison.
The first code is the reference; records with several codes are flagged `multi_label`.

## `data/derived/manual_annotation.csv`

**Normalised** manual annotation sheet, 40 rows (sample from `src/05_sample.py`),
produced by `src/07_import_annotations.py`.

| Column | Values | Description |
|---|---|---|
| `row_id` | 1–212 | position of the record in the JSON (1-based) |
| `solution` | text | explanation text, taken from the raw JSON |
| `nom_enzyme_ref` | text or `non trouvé` | reference name: **first term** of the text; aliases are in `name_aliases.csv` |
| `nom_present` | `oui` / `non` | does the text name an enzyme? |
| `type_preuve_ref` | `alignement`, `domaine`, `motif`, `site_actif`, `autre`, `aucune` | **first** evidence cited, strict definition (`codebook.md` §8) |
| `preuve_presente` | `oui` / `non` | at least one piece of evidence under the strict definition? |
| `notes` | free text | aliases, hesitations, doubtful cases |

> Column names and categorical values are kept in French: they are data keys, quoted
> verbatim by the analysis (`alignement` = alignment, `domaine` = domain, `motif` = motif,
> `site_actif` = active site, `autre` = other, `aucune` = none, `oui`/`non` = yes/no).

## `data/derived/manual_annotation_export.csv`

**Raw** copy of the Numbers export (`;` delimiter, original values: `Yes`, `Alignment`,
`None`…). Do not modify: this is the trace of the data entry. The script
`07_import_annotations.py` copies it automatically from the user's export.

## `data/derived/manual_annotation_corrections.csv`

Correction decisions approved by the annotator, applied by
`07_import_annotations.py` **after checking the old value**.

| Column | Description |
|---|---|
| `row_id` | row concerned |
| `column` | corrected column (e.g. `nom_enzyme_ref`) |
| `old_value` | value expected before the correction (guard) |
| `new_value` | corrected value |
| `reason` | justification |

## `data/derived/name_aliases.csv`

Aliases **explicitly given by the text** (parentheses, `also known as`, `X is
acceptable`, notes), accepted as model answers. The reference remains the first term of
`manual_annotation.csv`. If the reference contains `(…)`, its form without parentheses is
also accepted.

| Column | Description |
|---|---|
| `row_id` | row concerned |
| `alias` | alternative form of the name |
| `source` | origin: `texte (parenthèses)`, `notes`, or both |

> **State (2026-11-24, completed 2026-11-30)**: this file lists **123 aliases on 79
> rows** — 46 from the 40-text batch, then **77 validated one by one** from the `notes`
> of the 160-text batch (`src/10b_alias_candidates.py` → `results/10b_alias_candidates.csv`,
> then `src/10d_apply_aliases.py` → `results/10d_alias_decisions.csv`). **Verified**: the
> original 46 rows are intact (no rewriting), and re-running `10d` adds nothing
> (idempotent).
>
> Rule applied (approved by the annotator): an alias is never the retained name, it
> **only widens** the set of answers counted as correct. Several aliases = several equally
> correct answers; case and punctuation (dashes, commas, slashes) do not count.
>
> The 4 rows still flagged `alias_non_recensé` in `results/10_annotation_audit.csv`
> (rows 74, 158, 168, 180) are **explicit rejections**: their candidates were examined and
> set aside (speculation, species name, family, or a name identical to the reference). See
> `results/10d_alias_decisions.csv`.

## `data/derived/manual_annotation_160.csv`

**Normalised 160-text batch**, written by `src/10_merge_annotations.py` from the Numbers
export. Same columns as `manual_annotation.csv`.

> **This file was empty on disk for a long time** (0/160): the entry was made in Numbers,
> outside the project folder. It is now **filled by the script**, which checks that these
> 160 rows are identical to the corresponding 160 rows of `manual_annotation_200.csv`
> (0 divergence on 2026-11-24). It is therefore a **derived output**, not the source: the
> source is `data/derived/manual_annotation_160_export.csv`.

## `data/derived/manual_annotation_160_export.csv`

**Raw** copy of the Numbers export of the 160 sheet (`;` delimiter, trailing space in
values, e.g. `Yes `, `None `). Do not modify: this is the trace of the data entry. Source:
`~/Documents/manual_annotation_160.numbers`, exported to CSV via Numbers on 2026-11-24
from a **temporary copy** (the original is not modified).

## `data/derived/manual_annotation_200.csv`

Merge of the 40 and the 160 into **200 rows**, produced by `src/10_merge_annotations.py`.
Same columns as `manual_annotation.csv` (a single reference sheet). This sheet is the
reference for the analysis:

- `solution` is taken from the raw JSON, never from the export (Numbers rewrites line
  breaks);
- the 40 rows are **identical** to `manual_annotation.csv` (non-regression check: 0
  difference, 2026-11-24);
- values are normalised by the **same functions** as `07_import_annotations.py`, imported
  rather than copied;
- corrections and aliases are applied in the same way.

Per-row detail (raw and normalised values, aliases, corrections, flags) is in
`results/10_annotation_audit.csv`; counts are in `results/10_annotation_counts.csv`.

## Model outputs (extraction)

- `data/derived/extractions_raw.jsonl`: **append-only** log of the calls to the local
  model `gpt-oss:20b` via Ollama. One line **per attempt**, with: UTC timestamp, `row_id`,
  attempt, status (`ok` / `parse_error` / `http_error`), model, digest, Ollama version,
  parameters, `prompt_template_sha256`, `prompt_sha256`, full prompt, raw output, parsed
  object, flags, latency and response metadata. Never rewrite this file: resuming relies
  on it.
- `data/derived/extractions.csv`: **parsed** outputs, one row per successful `row_id`
  (`code_ec`, `classe_ec`, `nom_enzyme`, `type_preuve`, `multi_label_detecte`,
  `parse_ok`, `parse_flags`, attempt, latency, date, model, digest, version, template
  hash). Rewritten atomically by `src/02_extract.py`.
- **State on 2026-12-01**: **212 texts out of 212** extracted (212 rows in
  `extractions.csv`, 216 lines in the JSONL: 212 `ok` + 4 failed attempts kept). One
  single digest, one single Ollama version and one single prompt hash across all lines.
  Row 160 was re-run **alone** with `--num-predict 1000` (the 400-token cap was too low for
  that text): an exception documented in `plan.md` and `journal.md`, visible in the
  `parameters` field of its JSONL line.
- Columns derived at comparison time, **never** during extraction: `label` provides the
  **first** code and its class; these values are created only in `src/03_score.py`.
