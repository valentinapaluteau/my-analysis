# Codebook — manual annotation

This document defines how to fill in the annotation sheets
`data/derived/manual_annotation.csv` (40 texts) and
`data/derived/manual_annotation_160.csv` (160 texts), merged into
`data/derived/manual_annotation_200.csv`. The rules are **identical** for both sheets;
only the sheet changes. It does not replace `plan.md`: in case of contradiction, `plan.md`
prevails.

> **Why the CSV codes are still in French.** The annotation sheets store the values
> `oui` / `non`, `alignement`, `domaine`, `motif`, `site_actif`, `autre`, `aucune` and
> `non trouvé`. These are data values, written by the annotator into 200 rows and quoted
> verbatim by the analysis and by `src/`; they are kept as they are so that the data, the
> code and the two hand-ins stay in agreement. Everything else in this document is in
> English, and §8.6 gives the English term for each code.

## 1. Purpose

Build a **manual ground truth** for the two columns the dataset does not provide:

- `nom_enzyme` — the name of the enzyme as written in the text;
- `type_preuve` — the type of evidence cited in the text.

The annotation is then used to measure the accuracy of the automatic extraction.

## 2. Sample

- **200 texts** (brief, page 3): the **17** records without an explicit EC code, all
  included, + **183** of the 195 that have one. Drawn in two stages: 40 texts by
  `05_sample.py` (17 + 23), then 160 by `08_sample_160.py` (from the 172 remaining).
  12 records with a code stay outside the sample.
- **6 forced `row_id`**: 2, 5, 8, 9, 10, 12 (already reserved for the annotation).
- The sample is deliberately **not representative** (records without a code are
  over-represented): any overall rate must be reweighted (see `plan.md`).

## 3. Principle: blind annotation

- Annotate **only from `solution`**.
- Look at **neither the `label` nor the model output** before filling in the row.
  Otherwise the annotation is influenced by the answer being evaluated.
- **Never** fill a gap with outside knowledge: if the text does not say, write
  `non trouvé` (for the name) or `aucune` (for the evidence).

## 4. Identifier

- `row_id` = position of the record in the JSON array, **starting at 1** (1 to 212).
  Since `data/raw/` is read-only, this identifier is stable.

## 5. Sheet columns

| Column | Possible values | Rule |
|---|---|---|
| `row_id` | 1–212 | provided by the script, do not modify |
| `nom_enzyme_ref` | text or `non trouvé` | name of the enzyme as written in the text |
| `nom_present` | `oui` / `non` | does the text name an enzyme? |
| `type_preuve_ref` | `alignement`, `domaine`, `motif`, `site_actif`, `autre`, `aucune` | **first** evidence cited, under the strict definition of §8 |
| `preuve_presente` | `oui` / `non` | `oui` if at least one piece of evidence in the sense of §8, otherwise `non` |
| `notes` | free text | doubtful cases, ambiguities, synonyms |

## 6. Enzyme-name rule

An extracted name is **correct** if, after normalisation, it designates the same enzyme.
Only the differences listed below are tolerated.

### 6.1 Tolerated differences

1. **Case** — case does not matter, on a letter or on the whole name
   (`Histidine Kinase` ≡ `histidine kinase` ≡ `HISTIDINE KINASE`).
2. **Punctuation** — does not matter: dashes, commas, slashes, dots and spaces are
   **equivalent** (`1,4-beta-xylanase` ≡ `1-4-beta xylanase` ≡ `1/4 beta xylanase`).
   One dash, comma or slash more or less never makes a name incorrect.
3. **The word `protein` / `protéine`** — present or absent, it is the same
   (`histidine kinase` ≡ `histidine protein kinase`).
4. **Initial article `The`** — `The Kinase` ≡ `Kinase`; a leading `the` / `a` / `an` is
   ignored.
5. **Full name + acronym / explicit alias** — if the text writes
   `tau-tubulin kinase 1 (TTBK1)`, then `tau-tubulin kinase 1`, `TTBK1` and
   `tau-tubulin kinase 1 (TTBK1)` are **all correct**. Same with several aliases:
   `catalase (KatA, DR1998)` accepts `catalase`, `KatA` or `DR1998`.
   Aliases **explicitly introduced** by the text are also accepted: `also known as`,
   `also called`, `a.k.a.`, `other name`, `X is acceptable`, `formerly`. The equivalence
   must be **written in the text** (or in your `notes` copying the text), never assumed
   from outside knowledge.
   In all cases the annotation keeps the **first term**; aliases go into `notes` and are
   listed in `data/derived/name_aliases.csv` for the comparison.
   If the reference contains `(…)`, the form **without the parenthesis** is also accepted
   (it is the first term): `mRNA capping enzyme large subunit (E1)` ≡
   `mRNA capping enzyme large subunit` ≡ `E1`.
   **Several aliases = several accepted answers**, all equally correct: the aim is to
   leave the model every form the text allows, not to lock it into one. An alias is
   **not** the name retained for the annotation: accepting it never changes
   `nom_enzyme_ref`.
6. **Protein fusion** — the annotation contains **the whole fusion**; the separators
   `,` / `and` / `And` / `AND` / `-` / `/` are equivalent and **all components are
   required**. E.g. `TNNI3K and FPGT` ≡ `TNNI3K, FPGT` ≡ `TNNI3K-FPGT`;
   `TNNI3K` alone is **incorrect**. The order of components is not penalised.
7. **Hypothetical name** — if the name is only **proposed** (`may be`, `might be`,
   `could be`, `appears to be`, `suggests`, `possibly`, `likely`, `we hypothesize`),
   there is **no name**: `nom_present = non`, `nom_enzyme_ref = non trouvé`.
   Exception: `putative X` is treated as the name `X` (standard usage), to be mentioned
   in `notes`.

### 6.2 What you write in the sheet

- If **several equivalent forms** exist in the text, write the **first one encountered**
  (usually the full name) and put the others in `notes`.
  E.g. `tau-tubulin kinase 1 (TTBK1)` → `nom_enzyme_ref = tau-tubulin kinase 1`,
  `notes = "Also TTBK1"`.
- Aliases noted this way are listed in `data/derived/name_aliases.csv` (one row per
  alias): that table is what the comparison uses, not the free text of `notes`. The
  reference remains the **first term**.
- For a **fusion**, write all components, separated as in the text.

### 6.3 Differences not tolerated

- **A missing word**: `kinase` alone is not `histidine kinase` → **incorrect** (too
  vague). Exceptions: `protein`/`protéine`, leading articles and the equivalent forms of
  §6.1.
- A single component of a **fusion** → **incorrect**.
- A different enzyme, an invented name, a mere enzyme class → **incorrect**.
- Synonyms and abbreviations **not explicitly given in the text**, spelling variants →
  **not accepted automatically**: note the case in `notes` for a human decision. Aliases
  explicitly introduced (`also known as`, parentheses…) are accepted (see §6.1.5).

### 6.4 Normalisation applied

lowercase (case ignored everywhere) → removal of leading articles → **all punctuation
turned into a space** (dashes, commas, slashes, dots, parentheses) → removal of the
`protein`/`protéine` tokens → comparison of the remaining words. For a fusion: comparison
of the **set** of components, in any order. For an alias: the extracted name is compared
with the **reference + all aliases in `name_aliases.csv`** for that row; each alias is an
**equally correct** answer, and a name matching one of them is correct even if it does not
match the reference. Any other form stays incorrect.

## 7. Synonyms

**No synonym list is applied automatically.** This is an explicit decision: two different
names designating the same enzyme (e.g. `endoglucanase` / `cellulase`) are **flagged** in
`notes`, not accepted by default. The only exception is the **aliases explicitly given by
the text** (parentheses, `also known as`, `also called`, `a.k.a.`, `other name`, `X is
acceptable`, `formerly`), listed in `data/derived/name_aliases.csv` (§6.1.5): they are
accepted because the text itself establishes the equivalence. The reference keeps the
**first term**.

If a synonym whitelist is wanted later, it must be added here, versioned, and applied
identically to every case.

## 8. `type_preuve` — strict definition

A **piece of evidence** is a passage that **explicitly links a fact about the sequence to
the enzyme/EC conclusion**. It is not a section heading, not a bare assertion, not a
description of a mechanism.

### 8.1 How to recognise it: 3 questions

| Question | If "no" |
|---|---|
| 1. Is it a **fact about this sequence**? (identity, domain, motif, residue, annotation, feature) | it is not evidence |
| 2. Is that fact **used to support** the identity of the enzyme or the EC? | it is not evidence |
| 3. Is that fact observed **on the sequence provided** (and not a general property of the enzyme or its family)? | it is not evidence |

**Evidence = yes to all 3 questions.**

> **Positions are not required.** This criterion was **explicitly abandoned**
> (2026-11-24). Coordinates specify the observed fact and help with Q3, but they **do not
> compensate** for a missing justification of identity (Q2).

The cues for question 2 are **verbs or connectives**:

- *shows*, *reveals*, *indicates*, *confirms*, *demonstrates*;
- *is consistent with*, *characteristic of*, *which classifies it as*;
- *identified as*, *annotated as*, *matches*, *therefore*, *based on*.

### 8.2 Order of application

1. Check **first** that a passage passes the **three** questions of §8.1.
2. **Only then** apply the first-valid-evidence rule (§8.10).

> **Mistake already made** (2026-11-24, Q9SBR4): applying the reading order **before** the
> three questions. The "first answer" retained then was not valid evidence.

### 8.3 Q2 — what counts as an "explicit link"

The text must link the sequence fact to the enzyme/EC identity through a **connective**
from the list in §8.1. The link may bear on the **identity of the enzyme** or on the
**EC**: it does not need to justify the full EC.

**Not enough:**

- a fact merely **listed** (a list of features, "Structural Features", "Key evidence");
- a **section heading** ("Key evidence", "Structural Domains Supporting Function",
  "Supporting Function", "Structural Basis"): examine the **content** of the passage;
- a sentence that **describes what the domain or residue does** ("contains the catalytic
  core", "the mechanism involves Cys115"). **Describing the mechanism does not justify
  identity**: "Cys115 forms a covalent intermediate" or "Glu11/Asp20, proton
  donor/acceptor" are not enough — the text must **use** those facts to identify the
  enzyme.

**Enough:** a connective **attached to a precise fact**, even inside an enumeration.

| Passage | Verdict |
|---|---|
| "Asp11 and Asp13, characteristic of phosphatases" | `site_actif`, yes |
| "class II domain (132-363) characteristic…" | `domaine`, yes |
| "The cysteine-rich motif in the sequence … forms part of a RING domain essential for E3 activity" | yes |

"Characteristic" can establish the link **even without** the phrase "characteristic of",
when the characteristic is **concrete**: a domain precisely named and attributed to the
sequence, or precise residues presented as characteristic of an enzyme class.

**Still not enough:** a vague assertion, even with "typical" or "characteristic" ("typical
cellulase architecture" with no architecture described; "characteristic family motifs"
with no identifiable motif).

### 8.4 Q1/Q3 — attachment to this sequence

The fact must concern **this** sequence, not the family nor another species.

**Excluded:**

- "typical of the family", "conserved motif of the superfamily" (CX5R, Nudix, CXXC)
  without positions **and** without the phrase "in the sequence";
- residues from **another species** (His45 *E. coli*, Cys-87 "human enzymes", His20
  "*E. coli* studies");
- **membership merely asserted**: "belongs to the … family/superfamily", even with an
  InterPro identifier, does not by itself show how the sequence was classified;
- an **enzyme name that contains a domain** ("SH2 domain-containing…", "RING-type" in the
  EC title): that is not a domain spotted in the sequence.

Precise coordinates help (Q3) but **are not enough on their own**: CDPK SK5 and OTU1 were
set aside for lack of a Q2 link, despite positions.

### 8.5 Scope of the evidence: announced identity, or class only

The domain must support **the announced identity**, not merely an intermediate family.
Example set aside: for Cex, "fold typical of GH10 family enzymes" — the text did not link
it to the Cex identity nor to its announced activities.

Conversely, a piece of evidence may support an **enzyme class** without justifying the
full EC. Example retained: residues "characteristic of phosphatases".

### 8.6 The six types (French → English)

| CSV code | English term | What it covers |
|---|---|---|
| `alignement` | **alignment** / BLAST identity / sequence identity | sequence comparison, identity, BLAST |
| `domaine` | **domain** | domains, protein architecture, InterPro/Pfam |
| `motif` | **motif** | short motif, signature, conserved sequence |
| `site_actif` | **active site** | catalytic residues, catalytic triad |
| `autre` | **other** (database annotation) | database annotation, phylogeny, experiment |
| `aucune` | **none** | no evidence under the strict definition |

> **These are cues, not mandatory keywords.** "100 % identity with PDB 4ODP" is
> `alignement` evidence even if the word *BLAST* does not appear; "catalytic triad" is
> `site_actif` even without the words *active site*.

#### Motif or active site?

The two categories **overlap**: a catalytic motif (catalytic triad, C-X2-C, enzyme
signature) can be described as a `motif` or as a `site_actif`. The annotator reported
**hesitating between the two in both directions**.

Tie-break rule:

- `site_actif` if the text talks about **nucleophilic residues**, **proton donors**,
  **catalytic residues**, the **catalytic triad**, the **mechanism**, or residues directly
  involved in catalysis;
- `motif` if the text talks about a **motif**, a **signature** or a **conserved sequence**
  with no catalytic role explicitly attributed;
- when in doubt, keep the **dominant term of the passage** and note the other in `notes`
  (e.g. "motif; active site possible").

Because this boundary is unstable, `plan.md` provides a **sensitivity analysis** that
merges `motif` and `site_actif`; if the conclusions change, the result is declared
fragile.

### 8.7 PDB matches and database annotations

**Matches with a PDB structure**

- **Yes (`alignement`)**: "100 % identity match to PDB…", "The protein matches PDB
  entry…" **with the activity of the reference specified**. An explicit match may count
  **without a percentage**.
- **No**: a PDB identifier merely **cited in parentheses** as a reference (5X0Z, 6Q99_A).
- A PDB match is **always `alignement`**, never `autre`.

**Database annotations**

- A **general** UniProt / KEGG / InterPro / GO annotation is not evidence: an entry that
  "references" the EC, GO terms or a UniProt accession does not say that the fact was
  found in **this** sequence.
- A database citation is **not automatically** `autre` evidence. An annotation that
  repeats the function, describes the substrates, or concerns the proteins of a species
  in general must still be **explicitly attached** to this sequence and to its
  identification.
- Formulations with "may / likely" are **speculation** (§8.9).

### 8.8 Composition, mechanism and cautious conclusions

- **Explicitly diagnostic composition → `autre`, not `motif`.** Example retained:
  "16 cysteines […] characteristic of many fungal cellulases". A **count** is not a
  sequence signature.
- **A cautious conclusion can still be supported.** "This fragment likely contains […]
  catalytic domains responsible for […] activity" was **accepted** when the text
  explicitly attributed it to the analysis of the fragment provided.
- **Describing the mechanism is not enough** to justify identity (§8.3).

### 8.9 What is **not** evidence

- a **general definition** ("Hydrolases are enzymes that…");
- a **repetition of the answer**: the announced EC, the **EC hierarchy** (class,
  subclass);
- a **functional description not linked** to the classification ("cleaves the amide
  bond…");
- **membership of a family or superfamily merely listed** (TIM, GH10, T1A, OTU, PL1, HAD,
  classes I/II/Ic…);
- **cofactors and ions** (zinc, copper, heme, Mg²⁺) **without a precise residue** tied to
  the identity;
- **experimental data** (Km, kcat, optimal temperature/pH), **bibliographic references**
  (PubMed, authors), **substrates, products or mechanism**;
- **composition statistics** (length, glycosylation, % Ser/Thr, mass), the **signal
  peptide**, **disulfide bridges**, **topology**, **localisation**;
- **vague formulas** ("based on comprehensive analysis / database searches", "typical
  architecture");
- the **input sequence copied** into the text;
- **speculation** ("suggests it may be…", "may", "likely") not attached to an enzyme/EC
  conclusion.

### 8.10 Several pieces of evidence: which one to keep, and of which type?

- Apply the three questions **first** (§8.2), **then** the reading order.
- Keep the **first valid evidence** in reading order (paragraphs, then sentences).
- Note all the others in `notes`, with their category.
- If a single sentence contains several types, keep the **first type named** and note the
  others. Example: BIRC2 — "cysteine-rich motif" before "RING domain" → `motif`.
- **Motif or active site**: tie-break rule detailed in §8.6 ("Motif or active site?").

### 8.11 Notes

`notes` must contain:

- the **candidates set aside** with the reason ("set aside because Q2 fails", "not
  attached to this sequence");
- the **secondary types**;
- name aliases, hesitations and doubtful cases.

### 8.12 CSV codes

Always in French, as data values: `oui` / `non`, `alignement` (not `alignment`),
`site_actif` (not `active site`), `aucune` (not `none`). The English equivalents are in
§8.6.

### 8.13 Consistency `preuve_presente` / `type_preuve_ref`

- `preuve_presente = oui` ⟺ `type_preuve_ref` ≠ `aucune`.
- `preuve_presente = non` ⟺ `type_preuve_ref = aucune`.
- `aucune` = the text is complete and contains no evidence under the strict definition.
  (`non trouvé` is **not** used on the annotation side: the text is always readable.)

### 8.14 Real examples

**row_id 10** — four pieces of evidence, in order:

| Order | Passage | Type |
|---|---|---|
| 1 | BLAST, 100 % identity PDB 4ODP | `alignement` ← retained |
| 2 | UniProt, several entries | `autre` |
| 3 | Enzyme Commission Classification | `autre` |
| 4 | Functional Description | `autre` |

→ `preuve_presente = oui`, `type_preuve_ref = alignement`,
`notes = "UniProt ; EC classification ; functional description"`.

**row_id 14** — no evidence under the strict definition: the observations ("95 amino
acids", "aromatic residues", "no glycosylation motifs") are not linked to EC 3.5.1.28,
and the functional description is not presented as a justification.

→ `preuve_presente = non`, `type_preuve_ref = aucune`,
`notes = "composition observations not linked to the EC ; functional description not presented as evidence"`.

**Cases settled on 2026-11-24** (check of the 200 annotations):

| Situation | Verdict | Type |
|---|---|---|
| "The protein matches PDB entry…", activity of the reference specified | **evidence** | `alignement` |
| PDB identifier cited alone in parentheses (5X0Z, 6Q99_A) | not evidence | — |
| "Asp11 and Asp13, characteristic of phosphatases" | **evidence** (class, not full EC) | `site_actif` |
| "16 cysteines […] characteristic of many fungal cellulases" | **evidence** | `autre` (not `motif`) |
| "belongs to the … family" + InterPro identifier | not evidence | — |
| "fold typical of GH10 family enzymes" (Cex), with no link to the identity | not evidence | — |
| "typical cellulase architecture" with no architecture described | not evidence | — |
| "The cysteine-rich motif in the sequence … RING domain essential for E3 activity" | **evidence** | `motif` |
| "This fragment likely contains […] catalytic domains responsible for […] activity", attributed to the fragment provided | **evidence** | `domaine` |
| "Cys115 forms a covalent intermediate", "Glu11/Asp20, proton donor/acceptor" | not evidence (mechanism alone) | — |

### 8.15 Open points (to be settled)

Decisions taken **before** the rule "a connective attached to a precise fact is enough".
They remain `non` / `aucune` for lack of positions or connective, but may be reviewed for
consistency:

- catalytic residues of **TIM**;
- **CX5R** of PTPMT1;
- **Nudix** motif (MTH1);
- **CXXC** (PDIA4).

Another point: the InterPro domain of **Q9SBR4**. Final decision retained: "no, mere
membership" → that text pushes towards `motif`.

None of these rows is modified until the decision is explicit.

## 9. Special cases

- **Multi-label**: the text may describe several enzymes. Annotate the main name (the one
  matching the first function described) and flag it in `notes`.
- **"non trouvé"**: use it when the fact is not written. Do not infer.
- **A text that names only the class** (`hydrolase`, `transferase`…): that is **not** an
  enzyme name → `nom_present = non`.
- **Two equivalent names in the text**: keep the **first term** (often the full name) and
  note the other in `notes` (see §6.1 and §6.2).
- **Explicit alias**: `full name (ACRONYM)`, `also known as X`, `X is acceptable` → the
  first term is the reference, but the alias alone is **accepted** as a model answer (see
  §6.1.5).
- **Fusion**: write **all** components (equivalent separators, any order); a single
  component is not enough (see §6.1).
- **Hypothetical name**: `may be`, `appears to be`, `suggests`… → **no name**
  (`nom_present = non`, `nom_enzyme_ref = non trouvé`), even if the text proposes a class
  (see §6.1).
- **Descriptive name** (`cellulose-binding domain of Endoglucanase C`): accepted if it is
  the form written in the text, but flag it in `notes` — the automatic comparison may be
  stricter than necessary.
- **Truncated name or typo**: do not correct silently; flag it in `notes` and check the
  text. Corrections approved by the annotator are applied through
  `data/derived/manual_annotation_corrections.csv` (never by hand in the sheet).

## 10. What we do not do

- No outside knowledge.
- No spelling correction of the text.
- No row deletion: a difficult case is documented in `notes`.

## 11. Declared limits of the annotation

- **A single annotator.** The ground truth is subjective: no second annotator, hence no
  agreement coefficient (kappa). This bias is **accepted** for testing the project's
  rules, but it forbids presenting `nom_enzyme` and `type_preuve` as objective truth.
- **Possible external checking.** The annotator sometimes checked cases with an external
  model (Claude). The independence of the ground truth is therefore not total for those
  cases, and it is not possible to know which ones. The results on these two columns are
  **exploratory**.
- **Unstable `motif` / `site_actif` boundary** → merged sensitivity analysis.
- **Descriptive, truncated or ambiguous names** → flagged by
  `07_import_annotations.py` in `results/07_annotation_audit.csv`. Corrections approved by
  the annotator are applied through `data/derived/manual_annotation_corrections.csv`;
  explicit aliases are in `data/derived/name_aliases.csv`. Any new inconsistency must be
  settled before the analysis.
- **No generalisation** beyond the 200 annotated texts without an explicit reservation.
