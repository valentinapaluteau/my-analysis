# Journal de bord — my-analysis

## 2026-11-19 — Mise en place du projet et premier rapport de données

- OpenCode et uv installés.
- Dossier structuré avec le jeu de données dedans (`data/raw/FunctionEC_212.json`).
- Premier rapport de données produit par l'agent en mode Plan.

### Vérification manuelle du rapport (3 affirmations)

Trois chiffres du rapport ont été vérifiés à la main dans le terminal :

1. **212 enregistrements.**
   Commande : `cd ~/my-analysis` puis
   `uv run python -c "import json; d = json.load(open('data/raw/FunctionEC_212.json')); print('records:', len(d))"`
   Résultat : `records: 212` ✓

2. **145 labels distincts**, et le label le plus fréquent `EC2.7.11.1` apparaît **10 fois**.
   Commande :
   `uv run python -c "import json, collections; d = json.load(open('data/raw/FunctionEC_212.json')); c = collections.Counter(r['label'] for r in d); print('distinct labels:', len(c)); print(c.most_common(6))"`
   Résultat : `distinct labels: 145` et `[('EC2.7.11.1', 10), ('EC2.3.2.27', 7), ('EC5.2.1.8', 5), ('EC3.1.3.48', 5), ('EC3.2.1.4', 5), ('EC3.6.4.13', 4)]` ✓

3. **2 enregistrements ont une liste `rubrics` vide.**
   Commande :
   `uv run python -c "import json; d = json.load(open('data/raw/FunctionEC_212.json')); print('empty rubrics:', sum(1 for r in d if r['rubrics'] == []))"`
   Résultat : `empty rubrics: 2` ✓

Conclusion : les trois affirmations vérifiées sont exactes.

## 2026-11-19 — Règle du journal de bord

- Ajout d'une règle dans `AGENTS.md` (section *Project rules*) : tenir `journal.md` à jour après chaque étape terminée.
- Le journal est mis à jour par l'agent, à la demande ou automatiquement selon cette règle.

## 2026-11-19 — Rédaction de `plan.md`

- Version adaptée au dataset écrite dans `plan.md` : question, théorie, critères de contradiction, schéma d'extraction, variables du texte, analyses prévues (`01_load.py` à `08_figures.py`), limites de puissance.
- Idée d'origine (« prices, dates, firm features ») inadaptée au dataset ; remplacée par : code EC, classe EC, nom de l'enzyme, type de preuve.
- Points bloquants identifiés et laissés en attente de décision : choix du modèle d'extraction, vérité terrain pour `nom_enzyme` et `type_preuve`, définition de `ambiguite`.
- Chiffres exploratoires (195/212 codes explicites, 147/212 motifs « EC », 155/212 classes en mots, 13 multi-label) : à recalculer par un script dans `results/` avant tout compte-rendu.

## 2026-11-19 — Décisions sur `plan.md`

- **Modèle d'extraction** : décision reportée (l'utilisatrice revient vers l'agent plus tard).
- **Vérité terrain de `nom_enzyme` et `type_preuve`** : notation manuelle d'un échantillon (taille et tirage à préciser ; proposition : 30–50 textes, tirage stratifié).
- **`ambiguite`** : définition acceptée (≥ 2 codes EC distincts ou ≥ 2 classes citées), notée dans `plan.md` comme une **approximation**, pas une mesure exacte.

## 2026-11-20 — Échantillon stratifié et règle de comparaison des noms

- Décision finale : **67 textes** annotés à la main = **les 17 sans code explicite + 50 tirés parmi les 195 avec code** (tirage stratifié, graine fixée). L'échantillon est volontairement non représentatif : tout taux global devra être repondéré (195/17).
- `plan.md` mis à jour : `05_sample.py` (tirage + feuille `data/derived/manual_annotation.csv`), scripts suivants renumérotés (`06_interpreting.py`, `07_ceiling.py`, `08_figures.py`).
- Règle de comparaison des noms d'enzymes (décidée et écrite dans `plan.md`) : insensible à la casse ; tirets en plus/en moins tolérés ; mot `protein`/`protéine` facultatif ; **un mot manquant = incorrect** ; toute autre différence (synonymes, abréviations, orthographe) = cas signalé pour décision humaine.
- Modèle d'extraction : toujours en attente.
- Question posée : passer à 17 + 80 = 97 textes annotés ? Décision : **non, on garde 67** (le gain de précision est faible et le goulot reste le groupe des 17). **Repondération prévue** au moment des taux globaux.

## 2026-11-20 — Modèle d'extraction choisi

- **`gpt-oss:20b` via Ollama**, **1 seul passage**, température **0**, graine fixée = 42 (confirmée et actée dans `plan.md`).
- Le modèle est autorisé à répondre **« non trouvé »** ; ces réponses sont conservées telles quelles. Règle de scoring ajoutée dans `plan.md` (code EC : « non trouvé » = erreur ; nom/preuve : correct seulement si le fait est réellement absent).
- `ollama show gpt-oss:20b` n'a pas pu être exécuté : **`ollama` n'est pas trouvé sur la machine** (ni PATH ni `/Applications`). Version non vérifiée.
- Décision de l'utilisatrice : **ne pas installer Ollama maintenant** ; elle s'en occupe elle-même plus tard, avant l'extraction. On continue sans.
- **Aucune extraction lancée** (instruction explicite de l'utilisatrice).

## 2026-11-20 — Rédaction de `codebook.md`

- Création de `codebook.md` : objectif, échantillon (67), annotation à l'aveugle, identifiant `row_id` (position 1-based), colonnes de la feuille, règle des noms (casse/tirets/`protein`), politique sur les synonymes (aucun synonyme accepté automatiquement, cas signalés), catégories de `type_preuve`, cas particuliers.
- Point à clarifier : l'utilisatrice parle de « 50 textes » alors que l'échantillon décidé est de 67 (17 + 50). En attente de confirmation avant de générer la feuille d'annotation.
- `codebook.md` ne contredit pas `plan.md` ; en cas de conflit, `plan.md` fait foi.
- Clarification : l'utilisatrice confirme **67 textes** (et non 50) et annote elle-même.

## 2026-11-20 — Tirage de l'échantillon et feuille d'annotation

- `src/05_sample.py` écrit et exécuté avec **`uv run`**, graine **42**.
- Résultat (source : `results/05_sample.csv`, produit par `05_sample.py`) : **67 textes** = **17 sans code** (tous) + **50 avec code** ; **5 multi-label** dans l'échantillon.
- `data/derived/manual_annotation.csv` créé : 67 lignes, colonnes `row_id`, `solution`, `nom_enzyme_ref`, `nom_present`, `type_preuve_ref`, `preuve_presente`, `notes`. **Aucune information dérivée du `label`** n'y figure (annotation à l'aveugle).
- Aucune écriture dans `data/raw/`. Aucune extraction lancée.
- Graine 42 désormais actée dans `plan.md` (extraction et échantillon).

## 2026-11-22 — Formule de repondération ajoutée au plan

- `plan.md` : ajout d'une section « Repondération de l'échantillon stratifié (calcul explicite) » — formule `(N_avec/N) × p_avec + (N_sans/N) × p_sans`, avec les valeurs attendues 195/17/212 (à revérifier par `01_load.py`), interdiction de la moyenne simple sur les 67, et IC par bootstrap stratifié (1000 tirages, graine 42).
- Ajouté aux choix d'analyse (n° 12 et 13).
- Rappel : la repondération ne s'applique qu'à `nom_enzyme` et `type_preuve` ; le code EC se mesure sur les 212 et n'est pas repondéré.

## 2026-11-22 — Lecteur d'annotation

- `src/06_reader.py` créé et exécuté : génère `annotation_reader.html`, une carte par texte de l'échantillon (`row_id` + `solution` intégral), **sans `label` ni sortie de modèle**.
- Vérification : 67 cartes, 0 solution vide.
- Numérotation mise à jour : `06_reader.py` inséré ; `07_interpreting.py`, `08_ceiling.py`, `09_figures.py` (fichiers de résultats renommés en conséquence).
- Aucune extraction lancée ; `data/raw/` non modifié.

## 2026-11-22 — `type_preuve` : définition stricte adoptée

- Problème signalé par l'utilisatrice sur les row_id 10 (plusieurs preuves) et 14 (aucune section « Evidence »). Consigné dans `mistakes.md`.
- **Décision : on garde `type_preuve`** avec la **définition stricte** : une preuve relie explicitement un fait sur la séquence à la conclusion enzyme/EC (3 questions de contrôle).
- **Plusieurs preuves** : retenir la **première citée** dans l'ordre de lecture ; les autres dans `notes`.
- Le mot « Evidence » n'est pas requis ; les termes sont des indices, pas des mots-clés obligatoires.
- Traductions ajoutées : BLAST identity, domain, motif, active site, database annotation, sequence feature.
- `codebook.md` §8 réécrit (3 questions, indices, ce qui n'est pas une preuve, exemples row 10 et 14) ; `plan.md` mis à jour (tableau d'extraction, scoring, choix n° 15 et 16) ; `mistakes.md` mis à jour.
- Règle proposée pour `AGENTS.md` (non appliquée) : définir les cas ambigus avant une annotation manuelle et les tester sur 2–3 exemples.

## 2026-11-22 — Réduction de l'échantillon : 67 → 40 textes

- **Contexte.** L'annotation manuelle des 67 textes représente ≈ 64 000 mots (≈ 5 h de lecture). L'utilisatrice ne veut pas dépendre de Claude pour annoter (cela affaiblirait l'indépendance de la vérité terrain), mais tient à garder son design et sa règle (théorie 3 avec `nom_enzyme` + `type_preuve`).
- **Décision.** On garde le design et les règles ; on réduit seulement l'échantillon à **40 textes = 17 sans code + 23 avec code**. Théorie, colonnes et définitions inchangées.
- **6 row_id forcés** dans l'échantillon : **2, 5, 8, 9, 10, 12** (déjà réservés à l'annotation) — 4 dans la strate avec code, 2 dans celle sans code.
- `src/05_sample.py` mis à jour (graine 42, 23 avec code, row_id forcés, conservation des valeurs existantes) puis exécuté : **40 textes**, **3 multi-label**.
- `annotation_reader.html` régénéré : **40 cartes**.
- **Constat important** : au moment de la régénération, les 6 lignes étaient **vides** dans `manual_annotation.csv` ; aucune valeur remplie n'a donc pu être conservée. Si elles ont été remplies ailleurs, il faut les recopier.
- `plan.md` mis à jour (67→40, 50→23, row_id forcés, formule de repondération, IC plus larges pour le groupe de 23).
- Aucune extraction lancée ; `data/raw/` intact.

## 2026-11-22 — Import des annotations remplies et nouvelles règles de nom

- L'utilisatrice a rempli les **40 lignes** dans Numbers
  (`/Users/valentina/Documents/manual_annotation.numbers`) et fourni l'export CSV.
- **Import** : `src/07_import_annotations.py` écrit et exécuté avec
  `~/.local/bin/uv run python src/07_import_annotations.py`.
  - copie de l'export : `data/derived/manual_annotation_export.csv` ;
  - `solution` reprise du **JSON brut** (Numbers réécrit les retours à la ligne) ;
  - 40 `row_id` vérifiés, identiques à `results/05_sample.csv` ;
  - valeurs normalisées : `Yes/yes` → `oui`, `No/no` → `non`, `None/none` → `aucune`
    (preuve) ou `non trouvé` (nom), `Alignment/Alignement` → `alignement`,
    `Domain` → `domaine`, `Site actif` → `site_actif`, `Autre` → `autre`.
- **Résultats** (`results/07_annotation_counts.csv`, produit par
  `07_import_annotations.py`) :
  - `nom_present` : oui = **39** (23 avec code, 16 sans), non = **1** (sans code) ;
  - `type_preuve_ref` : alignement = **11**, aucune = **11**, autre = **7**,
    domaine = **4**, motif = **6**, site_actif = **1** ;
  - `preuve_presente` : oui = **29**, non = **11** ;
  - **18 lignes** portent au moins un drapeau, dont 14 « alias dans notes ».
- **Nouvelles règles ajoutées** (demande de l'utilisatrice), dans `codebook.md` §6 et
  `plan.md` :
  1. **Nom complet + acronyme** : `tau-tubulin kinase 1 (TTBK1)` accepte les trois
     formes ; l'annotation retient le **premier terme** (nom complet), l'acronyme va
     dans `notes`.
  2. **Article initial `The`** : `The Kinase` ≡ `Kinase` (interprétation retenue :
     « The » ne change rien ; à confirmer).
  3. **Fusion** : toute la fusion, séparateurs `,` / `and` / `And` / `AND` / `-` / `/`
     équivalents, tous les composants requis, ordre non pénalisé (à confirmer).
  4. **Nom hypothétique** (`may be`, `appears to be`, `suggests`…) → **pas de nom**.
- **Motif / site actif** : l'utilisatrice a hésité entre les deux catégories dans les
  deux sens. Ajout d'une règle de départage dans `codebook.md` §8.2 et d'une **analyse
  de sensibilité** dans `plan.md` (fusion `motif` + `site_actif`).
- **Biais d'annotatrice** : ajouté aux limites de `plan.md` et `codebook.md` §11.
  Une seule annotatrice (pas de kappa) ; vérification externe parfois utilisée
  (Claude), donc indépendance partielle ; ces colonnes sont **exploratoires**. Ce biais
  est **accepté** pour tester les règles du projet.
- **Numérotation** : `07_import_annotations.py` inséré ; `07_interpreting.py` →
  `08_interpreting.py`, `08_ceiling.py` → `09_ceiling.py`, `09_figures.py` →
  `10_figures.py` (fichiers de résultats renommés en conséquence dans `plan.md`).
- **Points à trancher par l'annotatrice** (signalés, non corrigés) :
  - **row 5** : nom annoté `mRNA` ; le texte parle de « mRNA capping enzyme large
    subunit (E1) » → nom probablement trop vague / non enzymatique ;
  - **row 43** : `Geranyl Diphosphate Synthase Small Subuni` → « Subunit » tronqué ;
  - **row 67** : nom descriptif `residues 1-109 of **WWP2**` (le nom seul serait
    `WWP2`) ;
  - **row 40** : pas de nom + preuve `motif` → cohérent avec la règle « nom
    hypothétique » (`appears to be a cysteine protease`), mais à confirmer.
- Aucune extraction lancée ; `data/raw/` non modifié.

## 2026-11-23 — Confirmations, corrections et alias explicites

- **Trois confirmations de l'utilisatrice** :
  1. article initial **`The` ignoré** (`The Kinase` ≡ `Kinase`) ;
  2. **fusion** : l'**ordre des composants** ne compte pas ;
  3. **alias explicites acceptés**, mais la référence garde toujours le **premier
     terme**.
- **Quatre cas tranchés** (comme proposé) :
  - row 5 : `mRNA` → `mRNA capping enzyme large subunit (E1)` ;
  - row 43 : `... Small Subuni` → `... Small Subunit` ;
  - row 67 : `residues 1-109 of **WWP2**` → `WWP2` ;
  - row 40 : **rien à changer** (nom hypothétique → pas de nom ; preuve `motif`).
- **Traçabilité** : les corrections ne sont pas faites à la main dans la feuille. Elles
  sont dans `data/derived/manual_annotation_corrections.csv` et appliquées par
  `07_import_annotations.py`, qui vérifie l'ancienne valeur avant remplacement.
- **Alias** : `data/derived/name_aliases.csv` recense **46 alias explicites** sur
  **30 lignes** (parenthèses, « also known as », « X is acceptable », notes). Chaque
  alias a été vérifié : il apparaît bien dans `solution`. La comparaison utilisera
  **référence + alias**, la référence restant le premier terme.
- `src/07_import_annotations.py` mis à jour puis exécuté
  (`~/.local/bin/uv run python src/07_import_annotations.py`) :
  - **3 corrections** appliquées sur 3 lignes (toutes « sans code ») ;
  - **46 alias** chargés sur 30 lignes (18 avec code, 12 sans code) ;
  - **1 seule ligne avec un drapeau** : row 194 (`fusion`), ce qui est attendu.
- Comptages finaux inchangés (`results/07_annotation_counts.csv`, produit par
  `07_import_annotations.py`) : `nom_present` oui = 39 / non = 1 ; `type_preuve_ref`
  alignement = 11, aucune = 11, autre = 7, domaine = 4, motif = 6, site_actif = 1 ;
  `preuve_presente` oui = 29 / non = 11.
- `codebook.md` §6–§7 et §9–§11 et `plan.md` (règle des noms, choix n° 17, 21, 23,
  limites) mis à jour.
- `data/README.md` créé : description des champs du JSON brut et de chaque colonne des
  fichiers dérivés (annotation, export, corrections, alias).
- Aucune extraction lancée ; `data/raw/` non modifié.

## 2026-11-23 — Changement de modèle : Google AI Studio Flash-Lite

- **Décision de l'utilisatrice** : abandon de `gpt-oss:20b` via Ollama, remplacé par
  **Google AI Studio, offre gratuite, modèle Flash-Lite**.
- **Raisons** : `gpt-oss:20b` occupe ≈ 14 Go de disque et tourne lentement sur une
  machine à 16 Go de RAM ; Google AI Studio n'occupe aucun espace disque, est plus
  rapide, et le brief l'autorise (page 5).
- **Nom exact du modèle et date** : **pas encore fournis**. Ils doivent être écrits dans
  `plan.md` (section « Modèle d'extraction ») **avant toute extraction**. Aucune
  extraction n'a été lancée.
- **Règles ajoutées** (`plan.md`, `AGENTS.md`) :
  - chaque appel journalise prompt, sortie brute, nom du modèle, date/heure UTC,
    paramètres (température, seed), tentative et latence ;
  - température 0 ; seed 42 si l'API l'accepte, sinon consigner « non disponible » ;
  - clé API lue **uniquement** via `GEMINI_API_KEY` ; `.env` jamais ouvert, lu, affiché
    ni copié ;
  - gestion des limites de débit (pauses, backoff, reprise après interruption) ;
  - le modèle peut répondre « non trouvé » ;
  - aucune donnée personnelle envoyée ; seul `solution` est transmis.
- **Limites ajoutées** : le fournisseur peut **rediriger** le nom du modèle vers une
  version plus récente (nom demandé, date et `modelVersion` journalisés) ; quotas de
  l'offre gratuite ; dépendance externe et transfert des textes à Google ; annotation
  par **une seule personne non experte**, cas douteux dans `notes`.
- `AGENTS.md` mis à jour : modèle, `.env`, `GEMINI_API_KEY`, journalisation, reprise,
  annotation non experte, interdiction de lancer une extraction sans accord.
- **Point bloquant découvert** : l'utilisatrice indique avoir annoté **67 textes**, mais
  `data/derived/manual_annotation.csv` contient **40 lignes** (vérifié : 40 `row_id`,
  23 avec code + 17 sans code). Aucun autre fichier d'annotation à 67 lignes trouvé dans
  `Documents`, `Downloads` ou `Desktop`. Le plan conserve **40** en attendant
  clarification ; si 67 est voulu, il faut régénérer l'échantillon et annoter les 27
  textes manquants. Aucune ligne inventée.
- **Aucun script d'extraction écrit ni lancé.** La proposition de script est soumise à
  l'utilisatrice pour accord.

## 2026-11-23 — Clarification : l'échantillon reste à 40 textes

- L'utilisatrice confirme : **on reste à 40 textes**. La mention de « 67 textes » dans
  la demande précédente était une erreur.
- Vérification maintenue : `data/derived/manual_annotation.csv` contient **40 lignes**
  (23 avec code + 17 sans code). Aucune ligne ajoutée, supprimée ou dupliquée.
- `plan.md` : la section bloquante « 67 vs 40 » est remplacée par une section
  « Taille de l'échantillon annoté (confirmée) » ; la décision n° 2 mentionne la
  confirmation du 2026-11-23.
- Aucune extraction lancée ; `data/raw/` non modifié.

## 2026-11-23 — Passage à 200 annotations (exigence du brief)

- **Lecture du brief** (`Individual-AI-Project-Brief`, 5 pages). Points décisifs :
  - page 5, règle 1 : OpenCode, GPT-OSS en local, **Google AI Studio** et GitHub
    Copilot sont les seuls modèles autorisés à toucher le dataset ;
  - page 5 : pour un script qui étiquette beaucoup d'items, le brief autorise
    explicitement **Google AI Studio avec un modèle Flash-Lite** (« if your laptop is
    too slow ») ou GPT-OSS via Ollama ;
  - page 5 : « Write the exact model name into `plan.md` before you see a single
    label » ;
  - page 3 : **« 200 items you labelled yourself before seeing any model labels »** —
    c'est cette ligne qui rend l'échantillon de 40 insuffisant.
- **Décision de l'utilisatrice** : passer à **200**. Le complément est de **160**.
- **Composition retenue** : 200 = **17 sans code** (strate entièrement incluse) +
  **183 avec code** (23 déjà annotés + 160 nouveaux). Il reste **12** enregistrements
  avec code hors échantillon.
- `src/08_sample_160.py` écrit et exécuté (`~/.local/bin/uv run python
  src/08_sample_160.py`) :
  - 212 enregistrements lus, 195 avec code, 17 sans code ;
  - 40 déjà annotés (17 sans code + 23 avec code), aucun chevauchement ;
  - tirage de **160 parmi 172** candidats avec code (graine 42) ;
  - total après fusion : **200** (contrôle bloquant dans le script) ;
  - sorties : `data/derived/manual_annotation_160.csv` (160 lignes, colonnes de
    remplissage vides) et `results/08_sample_160.csv`.
- `src/09_reader_160.py` écrit et exécuté : `annotation_reader_160.html`, **160 cartes**
  (`row_id` + `solution` intégral), avec rappel des règles d'annotation en tête.
  0 solution vide, 0 `row_id` dupliqué. Aucun `label`, aucune sortie de modèle.
- **Renumérotation** des scripts prévus : `08_interpreting.py` → `11_interpreting.py`,
  `09_ceiling.py` → `12_ceiling.py`, `10_figures.py` → `13_figures.py` ; un
  `10_merge_annotations.py` est ajouté pour la fusion 40 + 160.
- `plan.md` mis à jour : taille de l'échantillon (200), composition, repondération
  (183/195 et 17/17), limites, choix n° 2, 8, 11, 12, 14.
- `data/README.md` mis à jour : nouvelles feuilles `manual_annotation_160.csv` et
  `manual_annotation_200.csv`.
- **Aucune extraction lancée ; `data/raw/` non modifié.**
