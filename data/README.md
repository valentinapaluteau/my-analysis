# Description des données

Tous les fichiers de `data/raw/` sont en **lecture seule** : ne jamais les modifier.
Les fichiers de `data/derived/` sont produits par les scripts de `src/` (sauf les
fichiers de décisions manuelles, indiqués ci-dessous).

## `data/raw/FunctionEC_212.json`

212 enregistrements, un par séquence protéique. Champs :

| Champ | Type | Description |
|---|---|---|
| `input` | texte | séquence protéique encadrée par `<protein>…</protein>` + question |
| `task` | texte | nom de la tâche (`FunctionEC-FunctionEC`) |
| `rubrics` | liste | critères d'évaluation : chaque élément a `dimension` (texte) et `evidence` (liste de textes) |
| `kind` | texte | type d'entrée (`protein`) |
| `solution` | texte | explication à partir de laquelle l'extraction est faite |
| `label` | texte | code(s) EC de référence, ex. `EC2.7.11.1` ou `EC3.1.3.33,EC2.1.1.56` |

Le `label` n'est **jamais** utilisé pour l'extraction : il sert uniquement à la
comparaison finale. Le premier code sert de référence ; les enregistrements à
plusieurs codes sont marqués `multi_label`.

## `data/derived/manual_annotation.csv`

Feuille d'annotation manuelle **normalisée**, 40 lignes (échantillon de
`src/05_sample.py`), produite par `src/07_import_annotations.py`.
| Colonne | Valeurs | Description |
|---|---|---|
| `row_id` | 1–212 | position de l'enregistrement dans le JSON (1-based) |
| `solution` | texte | texte d'explication, repris du JSON brut |
| `nom_enzyme_ref` | texte ou `non trouvé` | nom de référence : **premier terme** du texte ; les alias sont dans `name_aliases.csv` |
| `nom_present` | `oui` / `non` | le texte nomme-t-il un enzyme ? |
| `type_preuve_ref` | `alignement`, `domaine`, `motif`, `site_actif`, `autre`, `aucune` | **première** preuve citée, définition stricte (`codebook.md` §8) |
| `preuve_presente` | `oui` / `non` | au moins une preuve au sens strict ? |
| `notes` | texte libre | alias, hésitations, cas litigieux |

## `data/derived/manual_annotation_export.csv`

Copie **brute** de l'export Numbers (délimiteur `;`, valeurs d'origine : `Yes`,
`Alignment`, `None`…). Ne pas modifier : c'est la trace de la saisie. Le script
`07_import_annotations.py` la copie automatiquement depuis l'export de l'utilisatrice.

## `data/derived/manual_annotation_corrections.csv`

Décisions de correction validées par l'annotatrice, appliquées par
`07_import_annotations.py` **après vérification de l'ancienne valeur**.

| Colonne | Description |
|---|---|
| `row_id` | ligne concernée |
| `column` | colonne corrigée (ex. `nom_enzyme_ref`) |
| `old_value` | valeur attendue avant correction (contrôle) |
| `new_value` | valeur corrigée |
| `reason` | justification |

## `data/derived/name_aliases.csv`

Alias **explicitement donnés par le texte** (parenthèses, `also known as`,
`X is acceptable`, notes), acceptés comme réponses du modèle. La référence reste le
premier terme de `manual_annotation.csv`. Si la référence contient `(…)`, sa forme
sans parenthèses est aussi acceptée.

| Colonne | Description |
|---|---|
| `row_id` | ligne concernée |
| `alias` | forme alternative du nom |
| `source` | origine : `texte (parenthèses)`, `notes`, ou les deux |

> **État (2026-11-24, complété le 2026-11-30)** : ce fichier recense **123 alias sur
> 79 lignes** — 46 du lot 40, puis **77 validés un par un** à partir des `notes` du
> lot 160 (`src/10b_alias_candidates.py` → `results/10b_alias_candidates.csv`, puis
> `src/10d_apply_aliases.py` → `results/10d_alias_decisions.csv`). **Vérifié** : les 46
> lignes d'origine sont intactes (aucune réécriture), et relancer `10d` n'ajoute rien
> (idempotent).
>
> Règle appliquée (validée par l'annotatrice) : un alias n'est jamais le nom retenu, il
> **élargit seulement** l'ensemble des réponses comptées correctes. Plusieurs alias =
> plusieurs réponses également correctes ; la casse et la ponctuation (tirets, virgules,
> barres obliques) ne comptent pas.
>
> Les 4 lignes encore marquées `alias_non_recensé` dans
> `results/10_annotation_audit.csv` (rows 74, 158, 168, 180) sont des **rejets
> explicites** : leurs candidats ont été examinés et écartés (spéculation, nom d'espèce,
> famille, ou nom identique à la référence). Voir `results/10d_alias_decisions.csv`.

## `data/derived/manual_annotation_160.csv`

Lot **160 normalisé**, écrit par `src/10_merge_annotations.py` à partir de l'export
Numbers. Mêmes colonnes que `manual_annotation.csv`.

> **Ce fichier a longtemps été vide sur le disque** (0/160) : la saisie était faite dans
> Numbers, hors du dossier projet. Il est désormais **rempli par le script**, qui
> vérifie que ces 160 lignes sont identiques aux 160 lignes correspondantes de
> `manual_annotation_200.csv` (0 divergence le 2026-11-24). C'est donc une **sortie
> dérivée**, pas la source : la source est
> `data/derived/manual_annotation_160_export.csv`.

## `data/derived/manual_annotation_160_export.csv`

Copie **brute** de l'export Numbers de la feuille des 160 (délimiteur `;`, marge
d'espace dans les valeurs, ex. `Yes `, `None `). Ne pas modifier : c'est la trace de la
saisie. Source : `~/Documents/manual_annotation_160.numbers`, exportée en CSV via
Numbers le 2026-11-24 sur une **copie temporaire** (l'original n'est pas modifié).

## `data/derived/manual_annotation_200.csv`

Fusion des 40 et des 160 en **200 lignes**, produite par `src/10_merge_annotations.py`.
Mêmes colonnes que `manual_annotation.csv` (une seule feuille de référence). C'est
cette feuille qui sert de référence pour l'analyse :

- `solution` est reprise du JSON brut, jamais de l'export (Numbers réécrit les sauts de
  ligne) ;
- les 40 lignes sont **identiques** à `manual_annotation.csv` (contrôle de
  non-régression : 0 différence, 2026-11-24) ;
- les valeurs sont normalisées par les **mêmes fonctions** que
  `07_import_annotations.py`, importées et non recopiées ;
- corrections et alias sont appliqués de la même façon.

Détail par ligne (valeurs brutes et normalisées, alias, corrections, drapeaux) dans
`results/10_annotation_audit.csv` ; comptages dans `results/10_annotation_counts.csv`.

## Sorties du modèle (extraction)

- `data/derived/extractions_raw.jsonl` : journal **append-only** des appels au modèle
  local `gpt-oss:20b` via Ollama. Une ligne **par tentative**, avec : horodatage UTC,
  `row_id`, tentative, statut (`ok` / `parse_error` / `http_error`), modèle, digest,
  version d'Ollama, paramètres, `prompt_template_sha256`, `prompt_sha256`, prompt
  complet, sortie brute, objet parsé, drapeaux, latence et métadonnées de réponse.
  Ne jamais réécrire ce fichier : la reprise s'appuie dessus.
- `data/derived/extractions.csv` : sorties **parsées**, une ligne par `row_id` réussi
  (`code_ec`, `classe_ec`, `nom_enzyme`, `type_preuve`, `multi_label_detecte`,
  `parse_ok`, `parse_flags`, tentative, latence, date, modèle, digest, version, hash du
  template). Réécrit de façon atomique par `src/02_extract.py`.
- **État au 2026-12-01** : **212 textes sur 212** extraits (212 lignes dans
  `extractions.csv`, 216 lignes dans le JSONL : 212 `ok` + 4 tentatives échouées
  conservées). Un seul digest, une seule version d'Ollama et un seul hash de prompt sur
  l'ensemble des lignes. Le row 160 a été relancé **seul** avec `--num-predict 1000`
  (plafond de 400 jetons trop bas pour ce texte) : exception documentée dans `plan.md`
  et `journal.md`, visible dans le champ `parameters` de sa ligne JSONL.
- Colonnes dérivées à la comparaison, **jamais** pendant l'extraction : `label` fournit
  le **premier** code et sa classe ; ces valeurs ne sont créées que dans
  `src/03_score.py`.
