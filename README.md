# Can a local language model extract enzyme facts from explanation texts?

Individual AI Project — 20595 Business Analytics. Submitted 6 December 2026.

Code, results and data: **https://github.com/valentinapaluteau/my-analysis**

A local model (`gpt-oss:20b` via Ollama, digest `f38aa0c5…`, Ollama 0.40.19) reads the
`solution` explanation text of 212 enzyme records and fills a four-column table: the 4-level
EC code, the EC class, the enzyme name, and the type of evidence the text gives. The project
measures how accurate that extraction is, and which features of the text explain the errors.

The reference for the code and the class is the dataset `label`, used only for the
comparison and never shown to the model. The name and the evidence type were annotated by
hand on 200 texts, by one non-expert annotator, before any model output existed.

**Headline: 184/212 exact 4-level EC codes (86.8 %, 95 % CI 81.6–90.7).** The EC class alone
is correct in 195/212 (92.0 %). When the text writes exactly one EC code, the model copies it
170/172 times; when it writes none, 0/16.

## The two hand-ins

| File | Graded axis | Contents |
|---|---|---|
| `analysis.pdf` (8 pages) | Analysis 50 % | question and design, results by hypothesis, limitations, reproduction |
| `reflection_verification.pdf` (11 pages) | Reflection 30 % + Verification 20 % | Part 1: 18 entries — what went wrong, how it was found, what it implies. Part 2: what was checked, how, and against what |

Their sources are `analysis.md`, `mistakes.md` (working base for Part 1) and
`annexes/verification_part.md` (Part 2). `annexes/verification.md` is the full working log;
it is not a separate submission.

## Where things are

- `src/` — 20 numbered scripts, run in order from `01_load.py` to `16_mistakes_check.py`.
- `results/` — every table and figure quoted in the two documents, each produced by one
  script named in the text.
- `data/raw/FunctionEC_212.json` — the dataset, read-only, never modified.
- `data/derived/` — extractions, the append-only JSONL call log, the manual annotation.
- `fresh_run/` — the independent second extraction reported in Part 2, §3.1.
- `annexes/` — verification log, working notes, the two parts of the second hand-in.
- `plan.md`, `journal.md`, `codebook.md` — the plan, the dated log, the annotation codebook.
- `data/README.md` — every column of every data file.

## Reproduce the analysis without any model call

The commands use `uv` (the lockfile is `uv.lock`); with an existing virtual environment,
`.venv/bin/python` replaces `uv run python`.

```bash
uv run python src/03_score.py        # headline accuracy       -> results/03_*.csv
uv run python src/04_errors.py       # error regressions       -> results/04_*.csv
uv run python src/11_interpreting.py # copy vs interpret       -> results/11_*.csv
uv run python src/12_ceiling.py      # ceiling check           -> results/12_ceiling.csv
uv run python src/13_figures.py      # four figures            -> results/13_fig*.png
uv run python src/14_verify.py       # 15 checks               -> results/14_verification.csv
```

`src/16_mistakes_check.py` re-checks the numbers quoted in the reflection (13 checks).
Re-running the extraction itself (`src/02_extract.py`) needs Ollama and the model digest
above; it is not needed to reproduce any number in the documents.

Environment: Python 3.14, `uv`, pandas 3.1.1, statsmodels 0.15.0, matplotlib 3.11.2.

## What the numbers do not say

The task is extraction, not prediction: the explanation text usually names the answer. The
model does not retrieve EC codes that are not written (0/17), and nothing here supports a
causal claim about length, multi-label records or ambiguity — those are associations.

## Data and privacy

No personal data is used or produced. `data/raw/` is byte-identical to the dataset as
received (checked by `src/14_verify.py`, check 1). No API key is used: the model runs
locally, so no text leaves the machine. `.env` is git-ignored and is not part of this
repository.
