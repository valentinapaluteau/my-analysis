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

## `data/derived/manual_annotation_160.csv`

Feuille à remplir pour le **complément de 160 textes** (produite par
`src/08_sample_160.py`). Mêmes colonnes que `manual_annotation.csv`, valeurs vides au
départ. Avec les 40 déjà annotés, elle porte le total à **200**, comme demandé par le
brief. Aucune information dérivée du `label` n'y figure.

## `data/derived/manual_annotation_200.csv` *(à produire)*

Fusion des 40 et des 160 en **200 lignes**, produite par `src/10_merge_annotations.py`
après la saisie. C'est cette feuille qui sert de référence pour l'analyse.

## Données absentes (pas encore produites)

- `data/derived/extractions_raw.jsonl` : journal append-only des appels au modèle
  Google AI Studio Flash-Lite (prompt, sortie brute, modèle, date, paramètres).
- `data/derived/extractions.csv` : sorties parsées du modèle (à produire par
  `src/02_extract.py`, après accord explicite et renseignement du nom exact du modèle).
