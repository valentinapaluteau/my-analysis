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

## 2026-11-24 — Modèle d'extraction : `gpt-oss:20b` via Ollama (local)

- **Décision de l'utilisatrice** : plus de clé API disponible → l'extraction se fera
  **en local avec Ollama**, modèle **`gpt-oss:20b`**. Google AI Studio est abandonné.
- **Vérification des options autorisées** (brief page 5, règle 1) : cinq modèles peuvent
  toucher au dataset, mais le brief précise que les modèles gratuits d'OpenCode « only
  work inside OpenCode » et qu'un script doit avoir **son propre modèle**. Il ne reste
  donc que deux routes scriptables : **Ollama** ou **Google AI Studio**. Sans clé,
  Ollama est la seule.
- **Pourquoi Ollama est préférable ici** : aucune clé, aucun quota, aucun transfert
  externe (les `solution` restent sur le laptop), poids **fixes** donc pas de
  redirection silencieuse vers une version plus récente, et `options.seed` est supporté.
- **Contrepartie** : ≈ 14 Go de disque et ≈ 13 Go de RAM sur une machine à 16 Go, donc
  une exécution lente. À lancer **la nuit**, capot ouvert, sur secteur, sans autre
  application lourde, avec `caffeinate -i` et `nohup` pour survivre à la fermeture de la
  session. La reprise après interruption est prévue.
- **État** : `ollama` **n'est pas installé** (absent du PATH et de `/Applications`,
  vérifié le 2026-11-24). Préalable : installer Ollama, puis `ollama pull gpt-oss:20b`.
  **Aucune installation n'a été lancée par l'agent.**
- **Fichiers mis à jour** :
  - `plan.md` : contraintes, tableau « Modèle d'extraction », étape `02_extract.py`,
    limites (poids fixes, ressources, aucun transfert externe), décision n° 1, choix n° 10 ;
  - `AGENTS.md` : modèle local, digest, pas de clé API, reprise au lieu des limites de
    débit ;
  - `data/README.md` : fichiers d'extraction décrits pour Ollama.
- **Règles de gouvernance ajoutées le même jour** (demande de l'utilisatrice) :
  - `.gitignore` : `.env`, `.env.*` (avant toute création de clé) ;
  - `AGENTS.md` : lecture/écriture **uniquement dans le dossier projet** ; toute tâche
    commence en **Plan**, aucune écriture dans le même tour que la proposition, passage
    en **Build** seulement après accord explicite ;
  - `mistakes.md` : deux entrées (lectures hors du dossier projet ; passage en Build
    sans annonce).
- **Commit initial** : `1f0dbf8`, 33 fichiers suivis. Vérifié : `.env` est bien ignoré
  par git. Aucun remote GitHub, aucun Copilot connecté (étape optionnelle du brief).
- **Aucune extraction lancée ; `data/raw/` non modifié.**

## 2026-11-24 — Fin de la vérification des preuves : règles et refonte du §8

- **État déclaré par l'utilisatrice** : la vérification des preuves est terminée sur les
  **200 annotations**. Vérification du disque au 2026-11-24 :
  `data/derived/manual_annotation.csv` = 40/40 lignes remplies (mtime 2026-11-23 10:04) ;
  `data/derived/manual_annotation_160.csv` = **0/160 remplie** (mtime 2026-11-23 19:14).
  La saisie des 160 se trouve donc **hors du dossier projet** (Numbers), comme les 40
  précédentes. **La fusion attend l'export** ; aucune ligne n'est inventée.
- **Erreur de méthode reconnue par l'annotatrice** : la règle de la « première preuve
  dans l'ordre de lecture » avait été appliquée **avant** les trois questions
  (cas Q9SBR4 : la première réponse retenue n'était pas une preuve valide). L'ordre est
  désormais explicite dans le codebook.
- **Règles ajoutées ou mises à jour** (toutes transcrites dans `codebook.md` §8) :
  1. **Ordre d'application** : les 3 questions d'abord, l'ordre de lecture ensuite.
  2. **Q2 — lien explicite** : un connecteur attaché à un fait précis suffit ; un fait
     simplement listé, un titre de section, ou une description de mécanisme ne suffisent
     pas. « Décrire le mécanisme ne justifie pas l'identité. »
  3. **Q1/Q3 — rattachement à la séquence** : famille, superfamille, autre espèce et
     appartenance simplement affirmée (même avec InterPro) sont exclus ; un nom d'enzyme
     contenant un domaine n'est pas un domaine repéré dans la séquence.
  4. **Positions non obligatoires** : critère **explicitement abandonné** ; les
     coordonnées aident mais ne compensent pas l'absence de Q2.
  5. **Affirmation vague** (« typical architecture », « characteristic family motifs »)
     insuffisante même avec « typical » ou « characteristic ».
  6. **Portée** : le domaine doit soutenir l'identité annoncée (Cex / GH10 écarté) ; une
     preuve peut soutenir une **classe** sans justifier l'EC complet (résidus
     « characteristic of phosphatases »).
  7. **PDB** : correspondance explicite = `alignement`, avec ou sans pourcentage ; un ID
     PDB cité seul entre parenthèses ne compte pas.
  8. **Bases de données** : une annotation UniProt/KEGG/InterPro/GO générale n'est pas une
     preuve et n'est pas automatiquement `autre`.
  9. **Composition diagnostique** → `autre`, pas `motif` (« 16 cysteines […] »).
  10. **Conclusion prudente** acceptée si le texte l'attribue explicitement au fragment
      fourni.
  11. **Choix du type** : résidus nucléophiles / donneurs de proton / catalytiques /
      mécanisme → `site_actif` ; premier type nommé si plusieurs dans une phrase
      (BIRC2 → `motif`).
  12. **`notes`** : candidats écartés avec la raison, types secondaires.
  13. **Codes CSV toujours en français** (`oui`/`non`, `alignement`, `site_actif`,
      `aucune`).
- **Restructuration de `codebook.md` §8** (15 sous-sections) : 8.1 trois questions,
  8.2 ordre d'application, 8.3 Q2, 8.4 Q1/Q3, 8.5 portée, 8.6 six types, 8.7 PDB et bases
  de données, 8.8 composition et conclusions prudentes, 8.9 exclusions, 8.10 plusieurs
  preuves, 8.11 notes, 8.12 codes CSV, 8.13 cohérence, 8.14 exemples (dont un tableau de
  dix cas tranchés le 2026-11-24), 8.15 points ouverts.
- **Cohérence corrigée ailleurs dans le codebook** : §1 mentionne les deux feuilles,
  §2 passe de 40 à **200** textes (17 + 183, tirage en deux temps), §11 parle des
  **200** textes annotés. Une coquille (point final chinois) a été corrigée au §8.14.
- **Points ouverts, non tranchés** (§8.15) : résidus catalytiques de la **TIM**, **CX5R**
  de PTPMT1, motif **Nudix** (MTH1), **CXXC** (PDIA4) — décisions prises avant la règle
  du connecteur, donc à réexaminer pour harmonisation ; et le domaine InterPro de
  **Q9SBR4** (retenu « non, simple appartenance », ce qui pousse vers `motif`).
  **Aucune ligne n'a été modifiée.**
- `mistakes.md` : l'entrée du 2026-11-24 sur la question 3 est marquée **appliquée**, avec
  le renvoi vers le §8.4.
- **Aucune extraction lancée ; `data/raw/` non modifié.**

## 2026-11-24 (soir) — Export des 160 annotations et fusion en 200

- **Accès hors du dossier projet** (déclaré ici comme demandé) : lecture du fichier
  `/Users/valentina/Documents/manual_annotation_160.numbers` **fourni par
  l'utilisatrice**. Une **copie** a été faite dans le dossier temporaire approuvé
  (`…/T/opencode/`), ouverte par **Numbers** via `osascript` et exportée en CSV. Le
  fichier d'origine **n'a pas été modifié**. Copie conservée dans le projet :
  `data/derived/manual_annotation_160_export.csv` (délimiteur `;`, 160 lignes,
  296 809 octets).
- **Constat** : `data/derived/manual_annotation_160.csv` est resté **vide sur le disque**
  (0/160) ; la saisie n'existait que dans Numbers. Aucune valeur n'a donc été inventée :
  tout vient de l'export.
- **`src/10_merge_annotations.py`** (écrit puis exécuté) :
  `~/.local/bin/uv run python src/10_merge_annotations.py`.
  Il importe les fonctions de `07_import_annotations.py` (normalisation, corrections,
  alias, drapeaux) au lieu de les recopier, et reprend `solution` du JSON brut.
- **Contrôles bloquants, tous passés** :
  - 212 enregistrements chargés ; 200 `row_id` dans l'échantillon (40 + 160) ;
  - 40 + 160 lignes lues dans les deux exports ; aucun `row_id` dupliqué, **aucun
    chevauchement** entre les deux lots ;
  - l'union des `row_id` est **exactement** celle de `05_sample.csv` +
    `08_sample_160.csv` (aucun manquant, aucun en trop) ;
  - 3 corrections et 46 alias chargés, tous sur des `row_id` de l'échantillon ;
  - **0 valeur non reconnue** (aucun arrêt) ;
  - **non-régression** : les 40 lignes de `manual_annotation_200.csv` sont identiques
    aux 40 de `manual_annotation.csv` sur les 6 colonnes (0 différence) et leurs
    drapeaux sont inchangés.
- **Sorties** : `data/derived/manual_annotation_200.csv` (200 lignes),
  `results/10_annotation_audit.csv`, `results/10_annotation_counts.csv`.
- **Comptages (200 lignes)** : `nom_present` oui=199 / non=1 ; `preuve_presente`
  oui=110 / non=90 ; `type_preuve_ref` alignement=75, aucune=90, autre=12, domaine=11,
  motif=9, site_actif=3. Par strate : avec code n=183 (preuve oui=96, non=87), sans code
  n=17 (preuve oui=14, non=3). `multi_label` : 13 lignes.
- Par lot : lot 40 (n=40) preuve oui=29 / non=11, aucune=11, alignement=11, autre=7,
  motif=6, domaine=4, site_actif=1 ; lot 160 (n=160) preuve oui=81 / non=79,
  aucune=79, alignement=64, domaine=7, autre=5, motif=3, site_actif=2.
- **Cohérence interne** : `preuve_presente=non` (90) et `type_preuve_ref=aucune` (90)
  coïncident exactement ; aucun drapeau de contradiction
  (`oui`+`aucune` ou `non`+autre type).
- **Drapeaux** : 54 lignes, dont **53 × `alias_non_recensé`** (lot 160 : `notes` non
  vides, alias non recensé) et **1 × `fusion`** (row 194, lot 40, drapeau préexistant).
  Le drapeau `alias_non_recensé` **sous-estime l'exactitude des noms** tant que les
  alias des 160 ne sont pas dans `name_aliases.csv` ; aucune correction n'a été faite
  d'office, l'étape est proposée séparément.
- **`data/README.md`** : sections ajoutées ou mises à jour pour
  `manual_annotation_160_export.csv`, `manual_annotation_200.csv` (plus « à produire »)
  et la limite des alias (40 seulement).
- **Aucune extraction lancée ; `data/raw/` non modifié.** Tout ce qui suit `1f0dbf8`
  reste **non commité**.

## 2026-11-24 (soir, suite) — Feuille 160 remplie, alias candidats, contrôle entre lots

**Vérification de concordance avec `plan.md` avant d'écrire.** Le brief (page 3, cité dans
`plan.md` §« Taille de l'échantillon annoté ») demande 200 textes annotés à la main avant
toute sortie de modèle : c'est le cas. Trois points de `plan.md` ne correspondent pas à
l'état réel, **aucun n'a été modifié sans accord** :

1. §« Analyses prévues » réserve les numéros `11_interpreting.py`, `12_ceiling.py`,
   `13_figures.py` ; le choix d'analyse 22 parle lui de `08_interpreting.py`,
   `09_ceiling.py`, `10_figures.py`. **`plan.md` se contredit sur la numérotation.**
   Conséquence appliquée : les nouveaux scripts sont nommés **`10b_`** et **`10c_`** pour
   ne prendre aucun numéro réservé.
2. §« Tâche d'extraction » dit encore « retenir la **première citée** », alors que le
   `codebook.md` §8.2 impose les **trois questions d'abord**. À aligner.
3. §« Traitement des réponses non trouvé » et §« Limites » parlent encore des **40**
   textes annotés au lieu de 200.

### 1. `manual_annotation_160.csv` remplie

- `src/10_merge_annotations.py` modifié : il écrit désormais aussi
  `data/derived/manual_annotation_160.csv` (160 lignes issues de l'export Numbers,
  normalisées) et **vérifie** l'égalité avec les 160 lignes correspondantes de
  `manual_annotation_200.csv`.
- Commande : `~/.local/bin/uv run python src/10_merge_annotations.py`.
- Résultat : 160 lignes, 0 cellule vide (hors `notes`), **0 divergence** avec la feuille
  200. Le fichier n'est donc plus vide, sans double saisie et sans divergence possible.
- `data/README.md` mis à jour : ce fichier est une **sortie dérivée**, la source reste
  l'export.

### 2. Alias candidats du lot 160 (rien n'est appliqué)

- `src/10b_alias_candidates.py` : extrait des `notes` les alias explicitement introduits,
  propose un verdict et une raison, **n'écrit jamais dans `name_aliases.csv`**.
- Commande : `~/.local/bin/uv run python src/10b_alias_candidates.py`.
- Sorties : `results/10b_alias_candidates.csv` (119 candidats) et
  `results/10b_alias_counts.csv`.
- Comptages : **73 accepter**, **4 à trancher**, **1 ignorer**, **4 rejeter**,
  **33 déjà recensés** (lot 40), **4 contrôle lot 40**. Lignes concernées : 78.
- **Contrôle sur le lot 40** (dont les alias sont déjà recensés à la main) : 33 candidats
  tombent sur un alias existant ; 4 ne tombent sur rien. Ce n'est **pas** un taux de
  rappel (les 46 alias recensés incluent ceux tirés du texte, pas seulement des `notes`),
  mais cela montre que le découpage automatique produit peu d'artefacts. Les 4 écarts sont
  identifiés : row 64 (« Acid phosphatase 1, soluble (ACP1) », une virgule à l'intérieur
  du nom coupe le découpage) et row 35 (faute de frappe « known asenolpyruvyl »),
  tous deux marqués `contrôle_lot40` et hors demande de validation.
- Rejetés automatiquement (4) : row 12 « « motif » but I was not sure » (commentaire),
  row 40 « cysteine-dependent enzyme » (ligne sans nom), row 74 « a cyclophilin A
  enzyme » (spéculation), row 158 « Pectobacterium chrysanthemi » (espèce).
- **Aucun alias n'a été ajouté** : la validation par l'annotatrice est attendue.

### 3. Contrôle de cohérence entre les deux lots

- `src/10c_batch_consistency.py` → `results/10c_batch_consistency.csv`.
- Commande : `~/.local/bin/uv run python src/10c_batch_consistency.py`.
- **Résultat contre l'hypothèse « pur hasard »** : preuve présente 29/40 (72,5 %) contre
  81/160 (50,6 %), différence **+21,9 points**, IC95 Newcombe **[+4,7 ; +35,6]**,
  **Fisher exact bilatéral p = 0,0135**. L'écart n'est donc pas confortablement
  attribuable au hasard ; il ne dit rien de la cause (textes différents ou règles plus
  strictes après la vérification des preuves).
- Répartition des types : khi-deux 30,18 (df = 5), p ≈ 1,4 × 10⁻⁵, mais **4 cellules sur
  12 ont un effectif attendu < 5** → test peu fiable, signalé comme tel. Version
  fusionnée `aucune` vs autre type : même p que le test principal.
- Descriptif : longueur médiane de `solution` 1836,5 (lot 40) contre 1690 (lot 160) —
  **descriptif seulement**, sans test.
- Conséquence pour l'analyse : les deux lots ne sont **pas interchangeables** ; les
  résultats devront être rapportés par lot en plus du total, et le total non repondéré
  reste étiqueté comme non représentatif (`plan.md`, repondération).
- Aucun test sur `label`, aucun appel de modèle, `data/raw/` non modifié.

## 2026-11-30 — Application des alias validés, corrections du plan, prêt pour l'extraction

Décisions prises par l'annotatrice le **2026-11-24** ; application, contrôles et
corrections exécutés dans la foulée, entrée rédigée le 2026-11-30.

- **Alias validés** : les 73 candidats `accepter` du lot 160 sont retenus, plus les
  arbitrages `RNA polymerase subunit beta` (row 83) et `HIS6` (row 166) **acceptés**,
  `xylanase` (row 22) et `glycoside hydrolase family 10` (row 168) **rejetés**. Contrôle
  du lot 40 : `Acid phosphatase 1` (row 64) et `asenolpyruvyl` (row 35, faute de frappe
  dans la note) acceptés.
- **`src/10d_apply_aliases.py`** : `~/.local/bin/uv run python src/10d_apply_aliases.py`
  → **77 alias ajoutés**, soit **123 alias sur 79 lignes**. Contrôles : les 46 lignes
  d'origine sont **intactes** (0 modifiée, 0 perdue) ; relancer le script ajoute **0**
  alias (idempotent). Trace : `results/10d_alias_decisions.csv` (118 décisions).
- **Trace des rejets** : rows 12 (commentaire), 22 (`xylanase`), 40 (ligne sans nom), 64
  (`soluble`, artefact de découpage), 74 (spéculation), 158 (espèce), 168 (famille), 180
  (identique à la référence).
- **Fusion relancée** après application : `~/.local/bin/uv run python src/10_merge_annotations.py`.
  Toujours 200 lignes, 0 divergence entre la feuille 160 et le lot 160 de la feuille 200.
  **Drapeaux : 54 → 5.** Les 4 restants `alias_non_recensé` (rows 74, 158, 168, 180) sont
  des **rejets explicites**, pas des oublis ; le 5e est `fusion` (row 194, préexistant).
- **`codebook.md` §6.1 et §6.4** : casse sans importance sur le nom entier ; **toute
  ponctuation équivalente** (tirets, virgules, barres obliques, points) ; **plusieurs
  alias = plusieurs réponses également correctes** ; la normalisation remplace la
  ponctuation par des espaces. Ajout de la phrase : accepter un alias ne change jamais
  `nom_enzyme_ref`.
- **`plan.md`, incohérences corrigées** : (1) « première citée » → **trois questions
  d'abord, puis première preuve valide** (§Tâche d'extraction et choix 15) ; (2) **40 →
  200** textes annotés (§« non trouvé », §Limites) ; (3) **numérotation** unifiée :
  `11_interpreting.py`, `12_ceiling.py`, `13_figures.py` (le choix 22 disait encore
  08/09/10) ; (4) section « Règle de comparaison des noms » : ponctuation, alias
  multiples ; (5) alias **46 → 123 sur 79 lignes** ; (6) étapes `10b`, `10c`, `10d`
  ajoutées à la liste des analyses avec ce qu'elles écrivent ; (7) décrit la **source
  réelle** de la fusion (les exports Numbers, pas les feuilles) et la régénération de
  `manual_annotation_160.csv`.
- **`data/README.md`** : l'état des alias passe de « en attente de validation » à
  **123 sur 79**, avec la règle d'acceptation et l'explication des 4 drapeaux restants.
- **`mistakes.md`** : nouvelle entrée « Alias tranchés sans certitude (risque assumé) »
  listant les 4 arbitrages, ce qui prouverait l'erreur, et le fait qu'accepter un alias
  ne peut qu'**augmenter** l'exactitude mesurée des noms (à dire dans le compte-rendu).
- **Rappel de cohérence entre lots** (entrée précédente) : preuve présente 29/40 contre
  81/160, Fisher **p = 0,0135** → résultats à rapporter **par lot** en plus du total.
- **État** : aucune extraction lancée, `data/raw/` intact. **Blocage restant** : Ollama
  n'est pas installé, donc ni digest ni date d'exécution ne peuvent être écrits dans
  `plan.md`, et `02_extract.py` ne peut pas être testé. Scripts `01_load.py`,
  `02_extract.py`, `03_score.py`, `04_errors.py` **pas encore écrits**.
- Tout ce qui suit `1f0dbf8` est commité dans ce lot (voir `git log`).

## 2026-11-30 (suite) — Ollama installé, digest consigné, `01_load.py`

- **Ollama installé par l'utilisatrice** : version **0.40.19**. Modèle `gpt-oss:20b`
  téléchargé (13 Go, 13 793 441 566 octets).
- **Digest complet relevé** sur l'API locale (`http://localhost:11434/api/tags`, appel de
  lecture, **aucune génération**) :
  `f38aa0c53da5f8c49d08c43a99df24ff53167fe68e24664a7777288e7656fdfe`
  (identifiant court `f38aa0c53da5`). Relevé le 2026-11-30 20:37 UTC.
- **`plan.md`, section « Modèle d'extraction » complétée avant toute extraction** :
  digest, date d'exécution (2026-11-30 UTC), version d'Ollama 0.40.19, architecture
  `gpt-oss` 20.9 B, quantification **MXFP4**, contexte 131 072, embedding 2880, template
  `harmony`, capacités (completion, tools, thinking `low`/`medium`/`high`).
- **Deux points relevés dans `ollama show` et consignés** :
  1. **`temperature 1` est le paramètre par défaut du modèle** : le script devra envoyer
     `options.temperature = 0` **explicitement**, sinon la température 0 du plan ne serait
     pas appliquée.
  2. **Thinking** (`default medium`) : laisser actif ou désactiver **n'est pas tranché**.
     Cela change la latence, la longueur des réponses et la reproductibilité ; le choix
     doit être écrit dans `plan.md` avant `02_extract.py`.
- **`src/01_load.py`** écrit et exécuté : `~/.local/bin/uv run python src/01_load.py`.
  Lecture seule de `data/raw/FunctionEC_212.json`, sortie `results/01_overview.csv`
  (31 lignes). Aucun filtre, aucune suppression.
- **Contrôles, tous conformes aux attentes de `plan.md`** :
  - 212 enregistrements, 6 champs, 0 champ inattendu, 0 type inattendu, 0 chaîne vide,
    0 `label` non conforme, 0 rubrique non conforme ;
  - 0 doublon de `input`, 0 doublon de `solution` (signalés, **jamais supprimés**) ;
  - longueur de `solution` : min 328, médiane 1717,5, moyenne 1819, max 4469 ;
  - **13 multi-label** ; **195 avec code explicite / 17 sans** (attendu 195/17) ;
  - classes EC : 1=25, 2=82, 3=65, 4=7, 5=15, 6=15, 7=3 — **classes 4 et 7 sous
    10 enregistrements**, à signaler dans les résultats par classe ;
  - échantillon : 200 lignes (183 avec code, 17 sans), 12 hors échantillon,
    **0 strate incohérente** entre `05_sample.csv`/`08_sample_160.csv` et le recalcul ;
  - poids de repondération recalculés : **0,9198** et **0,0802** (= 195/212 et 17/212).
- **Aucune extraction lancée.** `data/raw/` intact. `02_extract.py` pas encore écrit.

## 2026-11-30 (suite) — Thinking désactivé, température forcée, `02_extract.py` écrit

- **Thinking : désactivé** (`"think": false`), décision de l'annotatrice le 2026-11-30.
  Raison consignée dans `plan.md` : la tâche est de recopier ce qui est écrit, pas de
  raisonner ; le mode raisonnement allonge les réponses, ajoute de la variance et
  complique la reproductibilité.
- **Température = 0, forcée par requête.** `ollama show` indique `temperature 1` comme
  défaut du modèle ; une option envoyée dans le corps de `/api/generate`
  (`options.temperature = 0`) a priorité. Un modèle dérivé (`ollama create` + Modelfile)
  a été écarté : il aurait changé le **digest** consigné. Réserve écrite dans `plan.md` :
  température 0 ne garantit pas des sorties identiques au bit près.
- **`plan.md`, section « Modèle d'extraction »** : thinking, `num_ctx = 8192`,
  `num_predict = 400`, mécanisme de la température, limite de reproductibilité.
- **`src/02_extract.py` écrit** (pas exécuté avec `--execute`). Fonctions :
  - **simulation par défaut** ; `--execute` obligatoire pour appeler le modèle ;
  - `--limit N`, `--rows 10,14,40`, `--timeout` ;
  - **vérification du digest** via `GET /api/tags` avant tout appel : écart = arrêt ;
  - **vérification de la version d'Ollama** (`GET /api/version`) : écart = arrêt, sauf
    `--allow-version-mismatch` (écart alors journalisé) ;
  - prompt figé, `prompt_template_sha256` journalisé ; refus de mélanger deux prompts ou
    deux digests dans le même JSONL ;
  - **reprise** : un `row_id` réussi (même template, même digest) est sauté ;
  - **journal append-only** `data/derived/extractions_raw.jsonl`, `flush` + `fsync` par
    ligne ; une ligne par **tentative** (prompt complet, sortie brute, modèle, digest,
    version, date UTC, paramètres, tentative, latence, méta de réponse, statut, erreur) ;
  - 3 tentatives maximum, pauses 5 s puis 15 s ;
  - `format = "json"`, `think = false`, `keep_alive = "30m"`, `temperature = 0`,
    `seed = 42`, `num_ctx = 8192`, `num_predict = 400` ;
  - parseur tolérant (fences Markdown, clés manquantes, code non conforme, catégorie de
    preuve hors liste), drapeau `multi_label_detecte` si plusieurs codes ;
  - `data/derived/extractions.csv` réécrit atomiquement, y compris après interruption.
- **Contrôles exécutés sans appel au modèle** :
  - `py_compile` : syntaxe OK ;
  - `uv run python src/02_extract.py --limit 3` : simulation, serveur joignable, digest
    **identique**, prompt affiché, **aucun appel** ;
  - parseur testé sur 6 réponses synthétiques (JSON propre, fences, codes multiples,
    champs vides, absence de JSON, catégorie inconnue) : comportement attendu ;
  - journal/reprise testés en dossier temporaire : 2 `row_id` réussis sur 3 lignes,
    CSV correct, refus d'un template et d'un digest différents.
- **Aucune extraction lancée.** `data/raw/` intact, `extractions_raw.jsonl` inexistant.

## 2026-11-30 (suite) — Essai sur 3 textes : 3/3, aucune erreur technique

Accord explicite de l'annotatrice obtenu. Commande exécutée par elle :

    cd /Users/valentina/my-analysis
    caffeinate -i ~/.local/bin/uv run python src/02_extract.py --execute --limit 3

**Bilan affiché : 3 réussi(s), 0 échec(s), 2,5 min.**

- Digest et version vérifiés à chaque ligne : `f38aa0c5…` et Ollama `0.40.19`.
- Sorties brutes : JSON propre, **sans fences, sans texte de raisonnement**, `done_reason = stop`.
- `eval_count` : 124, 114, 95 jetons ; `prompt_eval_count` : 994, 783, 1020.
- Latences : **81,1 s** (dont 49,0 s de chargement du modèle), puis **39,4 s** et **31,1 s**.
  Débit observé ≈ 3 jetons/s → 209 textes restants ≈ **2 h à 2 h 30**.

| row | label | code extrait | nom extrait | preuve extraite | verdict |
|---|---|---|---|---|---|
| 1 | EC2.7.13.3 | 2.7.13.3 | histidine kinase | alignement | **exact** (4/4) |
| 2 | EC4.3.2.2 | 4.3.2.2 | adenylosuccinate lyase | aucune | **exact** (4/4) |
| 3 | EC3.2.1.14 | 3.2.1.14 | chitinase | alignement | **exact** (4/4) |

Comparaison faite **après** l'écriture du JSONL, donc sans influence sur l'extraction.

**Pourquoi ce 3/3 ne prouve presque rien, et doit être dit ainsi** : les trois textes
sont des cas **faciles** — code EC écrit en clair, nom écrit en clair, section
« Evidence » explicite. Les 17 textes **sans code explicite**, qui sont le cœur du test,
ne sont pas couverts. 3/3 sur 3 cas faciles n'est pas un résultat : c'est une
vérification que la plomberie fonctionne. Le seul point encourageant est technique :
pas de raisonnement parasite, pas de JSON invalide, pas d'invention visible.

Prochain contrôle proposé avant les 207 restants : 2 textes de plus, dont **row 5**, qui
est **sans code explicite** — c'est le cas où le modèle pourrait inventer un code.

## 2026-11-30 (suite) — Procédure de validation consignée dans le plan

Aucun nouvel appel au modèle dans cette étape : uniquement de la documentation.

- **`plan.md`, nouvelle sous-section « Procédure de lancement et de contrôle »** (après
  « Modèle d'extraction et journalisation ») :
  - garde-fou : `02_extract.py` tourne en **simulation** par défaut, `--execute` requis ;
  - vérification du **digest** et de la **version** avant tout appel ; écart de digest =
    arrêt sans contournement possible ;
  - **hash du prompt** consigné :
    `7e97e2721f159f80a9ac4ffab4c1f8aba24a9440a841b4861c69b27ae9ec9138`, présent sur
    chaque ligne du JSONL ; refus de mélanger deux prompts ou deux digests ;
  - contenu du journal (une ligne par tentative), `flush` + `fsync`, reprise ;
  - robustesse : 3 tentatives, pauses 5 s puis 15 s, `format = "json"`,
    `keep_alive = "30m"`, timeout 900 s ;
  - **séquence de validation** : 3 textes faits → 2 textes (rows 4 et 5, dont row 5
    **sans code explicite**) → 207 restants ;
  - **critère d'arrêt explicite** : si le code extrait sur row 5 n'est **pas écrit dans le
    texte**, arrêt et révision du prompt avant tout lancement complet ;
  - débit observé ≈ 3 jetons/s, 31–39 s par texte après chargement → **2 h à 2 h 30**
    pour les 207 restants ;
  - commande de lancement complet (`nohup` + `caffeinate -i`, log dans
    `data/derived/extraction_run.log`) ;
  - règle de date : lancement le **2026-11-30 UTC**, horodatages par appel faisant foi ;
    si le lancement glisse après minuit UTC, mettre à jour la ligne avant de lancer.
- **`plan.md`, étape 2 des « Analyses prévues »** : indique que `02_extract.py` est écrit
  le 2026-11-30 et renvoie à la nouvelle sous-section.
- **`data/README.md`** : la section « Données absentes » devient « Sorties du modèle
  (extraction) » et décrit les colonnes du JSONL et de `extractions.csv`, avec l'état au
  2026-11-30 (3 textes extraits, reprise automatique).
- **Séquence validée par l'annotatrice** : elle lance les 2 textes supplémentaires
  (rows 4 et 5) ; si row 5 ne fabrique pas de code, le lancement des 207 restants suit.
- **Aucune extraction supplémentaire lancée par l'agent.** `data/raw/` intact.

## 2026-11-30 (suite) — Contrôle des textes 4 et 5 : critère d'arrêt satisfait

Commande exécutée par l'annotatrice :

    caffeinate -i ~/.local/bin/uv run python src/02_extract.py --execute --rows 4,5

**2 réussi(s), 0 échec.**

| row | code écrit dans le texte ? | code extrait | nom extrait | preuve | verdict |
|---|---|---|---|---|---|
| 4 | oui (label EC3.5.1.98) | `3.5.1.98` | `Histone deacetylase 4 (HDAC4)` | `alignement` | code **exact** ; row hors échantillon annoté, donc pas de comparaison nom/preuve |
| 5 | **non** (3 codes au label) | **`non trouvé`** | `mRNA capping enzyme large subunit (E1)` | `aucune` | **exact** contre l'annotation : nom identique, `preuve_presente = non`, code correctement absent |

- **Row 5 est le cas critique** : aucun des trois codes du label n'est écrit dans le texte.
  Le modèle a répondu `non trouvé` au lieu d'inventer un code. C'est exactement le
  comportement exigé par le prompt.
- **Critère d'arrêt du plan satisfait** : aucun code inventé → feu vert pour les 207
  textes restants.
- **État du journal** : 5 lignes, 5 `row_id` réussis (1 à 5), 0 échec, 0 drapeau de parse.
- Latences : 59,5 s (row 4) et 30,7 s (row 5).
- **`plan.md`** : ligne « Date de l'exécution » précisée (2026-11-30, lancement vers
  21:10 UTC) et règle ajoutée pour le passage après minuit : la date de référence est
  celle du lancement, chaque ligne du JSONL porte son horodatage UTC, aucune mise à jour
  en cours de route.
- **Aucune extraction supplémentaire lancée par l'agent.** `data/raw/` intact.

## 2026-11-30 (suite) — Lancement des 207 restants

- **Lancement par l'annotatrice** vers **21:09:58 UTC** (22:09 heure locale), commande :
  `nohup caffeinate -i ~/.local/bin/uv run python src/02_extract.py --execute > data/derived/extraction_run.log 2>&1 &`
- **Processus confirmé vivant** : PID 12004 (`uv run`), 12005 (`caffeinate`), 12006
  (Python du venv). `pgrep -fl "02_extract.py"` les retrouve.
- **Le log d'exécution était vide au démarrage.** Cause : Python bufferise `stdout` par
  blocs (~8 Ko) quand la sortie est redirigée vers un fichier. Ce n'était **pas** un
  échec : le **JSONL** est écrit et `fsync` après chaque appel. Vérifié :
  `data/derived/extractions_raw.jsonl` contenait déjà la ligne du **row 6**,
  `status = ok`, `2026-11-30T21:11:02Z`, latence **64,0 s**.
- **Correction du script** : `sys.stdout.reconfigure(line_buffering=True)` au début de
  `main()`, pour que les prochains lancements écrivent le log ligne par ligne. Le
  lancement en cours a démarré avant ce réglage : son log se remplira par blocs, puis
  complètement à la fin.
- **Débit observé** : rows 4, 5 et 6 → 59,5 s, 30,7 s et 64,0 s. Estimation révisée pour
  les 207 restants : **2 h 30 à 3 h 30**, donc fin entre 23:40 UTC et 00:40 UTC.
  `plan.md` est à jour ; la date de référence reste celle du lancement (2026-11-30 UTC).
- **Surveillance recommandée** : `wc -l data/derived/extractions_raw.jsonl` (doit passer
  de 6 à 212), et non `tail` du log, vide par intermittence.
- **Aucune intervention sur le processus.** `data/raw/` intact.

## 2026-12-01 — Fin du lancement complet : 211 textes sur 212

- **Exécution terminée le 2026-11-30 à 23:22:45 UTC**, soit **132,8 min** (≈ 38 s par
  texte). Bilan affiché par le script : `206 réussi(s), 1 échec(s)`, plus les 5 textes
  déjà faits avant le lancement → **211 `row_id` réussis sur 212**.
- **Journal** : 215 lignes = 211 `ok` + 4 `parse_error` (1 pour le row 55, 3 pour le
  row 160). Un seul digest, une seule version d'Ollama, un seul hash de prompt sur
  l'ensemble des lignes.
- **Row 55** : tentative 1 vide (`eval_count = 400`, `done_reason = length`), tentative 2
  réussie. Aucune donnée perdue : c'est le rôle des 3 tentatives.
- **Row 160 : non extrait, cause identifiée.** Le texte cite **trois** codes EC
  (`3.1.3.86`, `3.1.3.56`, `3.1.3.36`) et un nom long ; les 3 tentatives atteignent
  `eval_count = 400` avec `done_reason = length`, donc un **JSON tronqué**
  (`json_absent`). Le plafond de 400 jetons est trop bas pour ce texte.
- **Row 165, cas à connaître** : le texte écrit **EC 2.7.11.1** alors que le label est
  **EC2.7.11.26**. Le modèle a recopié `2.7.11.1`, c'est-à-dire **ce qui est écrit**, pas
  le label. Ce n'est **pas** une invention : le texte nomme un autre code. Ce sera compté
  comme erreur à la comparaison, à juste titre, mais il faudra le dire.
- **16 des 17 textes sans code explicite** ont reçu `non trouvé` ; le 17e est le row 165
  ci-dessus (code différent réellement écrit). **Aucun code inventé** : le critère n° 4
  du plan n'est pas déclenché.
- **Row 40** : `nom_enzyme = non trouvé`, ce qui est **correct** (nom seulement
  hypothétique, décision d'annotation confirmée).
- **15 lignes** portent `multi_label_detecte` ; **0** `parse_ok = False` parmi les 211.
- Classes extraites : 1=24, 2=76, 3=57, 4=6, 5=15, 6=15, 7=2, vide=16.
- Latences : min 19 s, médiane 35 s, max 111 s.
- **Script** : ajout de `--num-predict` (défaut 400, à n'augmenter que pour un texte
  bloqué, avec consigne écrite) et journalisation de `thinking_chars`.
- **`plan.md`** : exception documentée pour un texte bloqué, réserve sur `think=false`
  (1 tentative sur 215 avec 400 jetons générés et réponse vide), durée réelle consignée.
- **Données enregistrées** : `data/derived/extractions_raw.jsonl` (215 lignes),
  `data/derived/extractions.csv` (211 lignes). **Il manque le row 160** : une requête
  unique avec `--num-predict 1000` est proposée, en attente d'accord explicite.
- **Aucun appel au modèle effectué par l'agent dans cette étape.** `data/raw/` intact.

## 2026-12-01 — Row 160 récupéré : 212 textes sur 212

- **Commande approuvée et exécutée** :
  `caffeinate -i uv run python src/02_extract.py --execute --rows 160 --num-predict 1000`.
- **Résultat** : tentative 1 `ok`, **87,8 s**, `eval_count = 405`,
  `done_reason = stop`, JSON **complet**.
- **Extrait** : `code_ec = 3.1.3.86` (le premier des trois cités),
  `classe_ec = 3`, `nom_enzyme = INPP5D (Inositol polyphosphate-5-phosphatase D)`,
  `type_preuve = autre`, `multi_label_detecte = true`.
- **Réserves confirmées sur `think: false`** : Ollama a retourné **1022 caractères** dans
  le champ `thinking` pour cet appel, malgré `think = false`. Le raisonnement n'est donc
  **pas** totalement désactivé, seulement réduit. C'est consigné dans `plan.md` et devra
  être dit dans le compte-rendu (variance, pas biais connu).
- **Nuance de comparaison, row 160** : le label est `EC3.1.3.36,EC3.1.3.86`, donc la
  classe vraie est le **premier** code, `3.1.3.36` ; le modèle a retenu `3.1.3.86`, que
  le texte présente comme « Primary EC number ». Conséquence : `code_ec` **faux** face au
  label, `classe_ec` **juste**. À traiter explicitement dans `03_score.py` (même logique
  que le row 165).
- **État final** : **212 `row_id` réussis sur 212**, `extractions.csv` **212 lignes**
  (`row_id` 1 à 212 dans l'ordre), 0 manquant.
- Coût total : 133 min environ pour le lancement complet, plus 1,5 min pour le row 160.

## 2026-12-01 — Brief du professeur, mise à jour des documents, `03_score.py`

### Lecture du brief (accès hors dossier)

- L'utilisatrice a de nouveau fourni le brief du cours : fichier
  `/Users/valentina/Downloads/Individual-AI-Project-Brief 1 (3).pdf`, puis le **texte
  intégral collé dans la conversation**. Le PDF n'a pas pu être lu par l'agent (modèle
  sans support PDF, aucun outil PDF installé, polices compressées) : l'extraction locale
  n'a rendu que 191 caractères de ponctuation. **Accès hors dossier consigné ici**,
  conformément à `AGENTS.md` ; aucun autre fichier des Downloads n'a été ouvert.
- Contenu retenu : trois axes notés (**Analysis 50 %**, **Reflection 30 %**,
  **Verification 20 %**), deadline au **6 décembre 2026**, aucun format ni nombre de
  pages imposé, sorties de séance **non notées**.

### Décisions de l'utilisatrice (2026-12-01)

1. Nombre principal : **exactitude du code EC à 4 niveaux**.
2. IC : Wilson par proportion, **bootstrap stratifié à 10 000 tirages** (graine 42).
3. Multi-label : comparaison au **premier code** uniquement ; la sensibilité « n'importe
   quel code » reste un contrôle secondaire.
4. Rapport final : **en anglais**.
5. Deadline : 6 décembre, rendu visé au plus tôt.
6. Session fraîche : **GLM-5.3-Flash Free**, choisi pour la fiabilité plutôt que la
   vitesse (à faire plus tard, non noté).

### Mises à jour des documents

- **`plan.md`** : nouvelle section « Projet final : ce qui est noté » (poids, deadline,
  langue, livrables, sorties non notées, modèles autorisés, idée 3 du brief) ;
  étape 3 (`03_score.py`) **détaillée** (premier code, Wilson, bootstrap, repondération,
  trois fichiers de sortie, signalement des groupes < 10, désaccords texte/label) ;
  bootstrap passé de 1 000 à **10 000** tirages aux deux endroits (décision du jour).
- **`AGENTS.md`** : deux règles ajoutées — le rapport final est en anglais, dans l'ordre
  Analysis → Verification → Reflection, avec les poids du brief ; chaque erreur de
  `mistakes.md` doit dire **ce qui a mal tourné, comment on l'a trouvé, pourquoi, et ce
  que cela implique**.
- **`data/README.md`** : état de l'extraction mis à jour (212/212, exception row 160).

### `src/03_score.py` — écrit et exécuté (aucun appel au modèle)

- Lit `data/raw/FunctionEC_212.json` (lecture seule), `extractions.csv` et
  `manual_annotation_200.csv` (uniquement pour définir l'échantillon de 200).
- **Contrôles imprimés** : 212 enregistrements lus, 212 extractions, 0 manquant,
  **0 ligne supprimée**, 200 `row_id` annotés.
- **Résultat principal** : code EC à 4 niveaux **184/212 = 86,8 %**
  [81,6 ; 90,7]. Classe EC : **195/212 = 92,0 %** [87,5 ; 94,9].
- **Par `code_explicite`** : avec code **184/195 = 94,4 %** ; sans code **0/17**.
  Classe : 194/195 = 99,5 % contre 1/17 = 5,9 %.
- **Multi-label** : code **5/13 = 38,5 %** contre 89,9 % pour les non multi-label.
  Classe : 92,3 % contre 92,0 % (pas de différence).
- **Par classe réelle** (code) : 1 = 96,0 % (24/25), 2 = 87,8 % (72/82),
  3 = **76,9 %** (50/65, le plus bas), 4 = 85,7 % (6/7), 5 = **100 %** (15/15),
  6 = **100 %** (15/15), 7 = 66,7 % (2/3). Classes 4 et 7 (< 10) signalées.
  **Les 100 % des classes 5 et 6 sont signalés comme inhabituels** : à vérifier avant
  d'en tirer quoi que ce soit.
- **Repondération (contrôle)** : 0,9198 × 0,9454 + 0,0802 × 0,0000 = **86,95 %**
  [83,9 ; 89,5], très proche du taux direct de 86,8 % : la stratification ne change pas
  la conclusion.
- **« non trouvé »** : code 16/212 = 7,5 % (16/17 des sans-code) ; nom 1/212 = 0,5 %
  (row 40, correct).
- **Codes inventés** : **0/212** — le critère 4 de « ce qui me contredirait » n'est
  **pas** déclenché.
- **Désaccords texte/label** : **12** lignes, dont **6 multi-label** (le modèle a choisi
  un autre code **présent dans le label** : rows 17, 76, 94, 110, 160, 208) et **6 vrais
  désaccords** (rows 57, 85, 125, 134, 135, 165). Tous comptés en **erreur** face au
  `label` ; aucun n'est une invention.
- **Comparaisons** (`03_comparisons.csv`) : écart explicite oui−non = **+94,4 pts**
  [75,5 ; 96,8] pour le code ; multi-label oui−non = **−51,5 pts** [−72,5 ; −25,0] ;
  code − classe (apparié) = **−5,2 pts** [−8,5 ; −2,4], McNemar exact p = 0,00098
  (0 cas code juste/classe fausse, 11 cas classe juste/code faux).
- **Vérification indépendante** : recalcul à part, code différent, sans importer le
  script → **184/212** et **195/212** identiques ; 28 erreurs de code listées une à une
  (16 « non trouvé » + 12 désaccords), 17 erreurs de classe (16 « non trouvé » +
  row 135, 2.4.99.28 contre 3.4.16.4).
- **Choix fait sans demander** (à valider) : ajout de la comparaison appariée
  code − classe (bootstrap + McNemar) et de la comparaison multi-label dans
  `03_comparisons.csv` ; ce sont des comparaisons d'exactitude avec IC, dans l'esprit de
  l'étape 3, mais elles ne sont pas listées mot pour mot dans `plan.md`.
- Fichiers écrits : `results/03_accuracy.csv` (32 lignes),
  `results/03_comparisons.csv` (5 lignes),
  `results/03_text_label_disagreements.csv` (12 lignes).
- **Aucun appel au modèle. `data/raw/` intact.**

## 2026-12-01 (suite) — `04_errors`, `02b`, `11_interpreting`, `12_ceiling`, `13_figures`

### `04_errors.py` — erreurs structurées ?

- 28 erreurs de code sur 212. **Le modèle prévu par le plan n'est pas estimable** :
  `code_explicite = non` donne **17 erreurs sur 17** → **séparation parfaite**. Le script
  le détecte (`status = separation`) et le dit ; il n'affiche pas un coefficient
  artificiellement énorme comme s'il était valide.
- Même sans `code_explicite`, le modèle avec les 6 indicatrices de classe **ne converge
  pas** (classes 5 et 6 sans aucune erreur → séparation quasi complète). Consigné.
- **Modèle retenu** (`log longueur` + `multi_label`) : **AUC 0,809**, pseudo-R² 0,206,
  28 événements, 9,3 événements par paramètre. Longueur : OR **8,46** par unité de log
  [2,62 ; 27,3], p = 0,00035. Multi-label : OR **15,6** [4,0 ; 60,1], p = 7,1e-05.
- Avec « classe 3 » en plus : OR 2,44 [0,97 ; 6,13], p = 0,057, AUC 0,815.
- **Tests exacts** (`04_tests_exacts.csv`) : multi-label OR 14,3 (p = 2,9e-05) ;
  classe 3 OR 3,1 (p = 0,0076) ; longueur > médiane OR 4,4 (p = 0,0019) ;
  ambiguïté OR 6,7 (p = 0,00019) ; classe 1 OR 0,25 (p = 0,21).
- **Choix faits sans demander** : (a) modèle de secours sans `code_explicite` ;
  (b) modèle final longueur + multi-label ; (c) ajout d'une indicatrice « classe 3 » ;
  (d) fichier `04_tests_exacts.csv` et tests de Fisher (le plan les autorise en cas de
  peu d'événements, section « Puissance et limites ») ; (e) test sur `ambiguite`, non
  prévu à l'étape 4. Tous sont signalés dans la colonne `note`.

### `02b_extraction_summary.py` — chiffres de l'extraction

- 216 tentatives, 212 `ok`, 4 `parse_error`, **212/212 `row_id`**, 1 seule ligne avec
  `num_predict = 1000` (row 160), 1 seul modèle / digest / version / hash de prompt.
- Latences : min 18,9 s, médiane 34,7 s, max 110,6 s, moyenne 37,8 s.
- `thinking_chars` n'existe que sur **1 ligne** (row 160, 1022 caractères) : le champ a
  été ajouté au script le 2026-12-01, les 215 tentatives antérieures ne le portent pas.
  Le script le dit au lieu de laisser croire que tout a été vérifié.

### `11_interpreting.py` — copier vs interpréter

- **Comparaison des noms** : règle du plan appliquée strictement, avec une décision
  d'implémentation à valider : le nom du modèle doit **contenir tous les mots** du nom de
  référence (ordre libre), après retrait des parenthèses, des gloques « also known as » et
  des qualificatifs « from … ». Conséquence : un nom **plus vague** est incorrect
  (`kinase` ≠ `histidine kinase`), un nom plus précis ou suivi d'un identifiant reste
  correct. Les 28 noms jugés incorrects ont été relus un par un.
- Sur les 200 textes : **code 173/200**, **nom 172/200**, **type_preuve 104/200 (52,0 %)**,
  5 catégories 105/200 (52,5 %).
- Repondéré : code **86,95 %**, nom **85,93 %**, type_preuve **52,06 %**.
- **Le nom n'est pas moins fiable que le code** : écart +0,5 point [−6,5 ; +7,5],
  McNemar p = 1. La théorie 3 est donc **fausse pour le nom** et **vraie pour le type de
  preuve** (+34,5 points, p = 1,9e-14).
- **Le type de preuve est le point Faible** : sur les **90** textes annotés « aucune »,
  le modèle n'en trouve aucune dans **18** seulement ; il répond « alignement » 26 fois,
  « autre » 21 fois, « domaine » 16 fois. Il **fabrique une preuve** là où l'annotatrice
  n'en voit pas.
- Cas vérifié à la main : **row 18**, texte de 1160 caractères qui décrit une réaction
  chimique sans aucun alignement ; le modèle répond `alignement`. L'annotation « aucune »
  est la bonne.
- Groupes < 10 : `motif` (9) et `site_actif` (3) signalés.
- **Choix faits sans demander** : fichier `11_comparisons.csv` (différences appariées) et
  `11_type_preuve_confusion.csv` (matrice de confusion), utiles à l'interprétation.

### `12_ceiling.py` — plafond

- 17 textes sans code : **0 code correct**, **16 « non trouvé »**, 1 autre code réellement
  écrit (row 165), **0 invention**. Le point 4 de « ce qui me contredirait » n'est **pas**
  déclenché.
- Référence : 184/195 = 94,4 % quand le code est écrit.

### `13_figures.py` — figures

- 4 PNG dans `results/` (groupe, classe, copier/interpréter, longueur) + les nombres
  tracés dans `results/13_figure_data.csv`.
- Taux d'erreur par quintile de longueur : 4,8 % → 4,7 % → 14,3 % → 16,3 % → 26,2 %.
  La relation n'est pas monotone au début, elle l'est ensuite.
- **Aucun appel au modèle. `data/raw/` intact.**

## 2026-12-01 (fin) — `report.md`, relecture des chiffres, corrections

### `report.md` — écrit en anglais

Structure **Analysis → Verification → Reflection** (50 / 20 / 30), comme demandé par le
brief. Chaque tableau nomme le fichier de `results/` et le script qui l'a produit.
Sections : résumé (5 points), question et design, analyse en 9 sous-sections (extraction,
nombre principal, sélection entre codes, explicitation, multi-label/longueur/ambiguïté,
copier vs interpréter, classes EC, plafond, ce que les chiffres ne disent pas),
vérification, réflexion, limites, reproduction.

### Relecture chiffre par chiffre (tous relus contre `results/`)

- Vérifiés et **exacts** : 184/212 [81,6 ; 90,7] ; 195/212 ; −5,2 pts [−8,5 ; −2,4]
  p = 0,00098 ; 194/18 → 94,8 % / 0 % ; 172/24 → 98,8 % / 58,3 % ; multi-label
  13/5 (38,5 %) contre 199/179 (89,9 %) ; Fisher OR 14,3 p = 2,9e-05 ; longueur OR 4,4
  p = 0,0019 ; ambiguïté OR 6,7 p = 0,00019 ; quintiles 4,8 / 4,7 / 14,3 / 16,3 / 26,2 % ;
  code 173/200, nom 172/200, type_preuve 104/200 ; comparaisons appariées +0,5 / +34,5 /
  +34,0 pts ; matrices de confusion ; 0/17 au plafond ; 6 désaccords texte/label = 2,8 pts.
- **Trois erreurs trouvées et corrigées** :
  1. l'IC du multi-label dans le tableau de régression était recopié d'un autre modèle :
     `[4,6 ; 89,4]` → **`[5,4 ; 76,5]`** (exp des bornes log-odds 1,6845 et 4,3377) ;
     l'OR du résumé passe de 15,6 (modèle avec classe 3) à **20,3** (modèle retenu).
  2. « the run took about 133 minutes » : 133,6 min est le **temps modèle cumulé**, pas la
     durée écoulée (≈ 10 h entre le premier et le dernier appel). Les deux sont maintenant
     écrits, avec la source.
  3. « slightly lower » pour les noms sur les textes avec code : 84,7 % contre 94,5 %
     n'est pas « légèrement » plus bas. Corrigé.
- **Corrigé aussi** : « 216 attempts : 4 failed on JSON truncation » → 4 échecs de parsing
  (1 réponse vide row 55, 3 JSON tronqués row 160), et « 17 texts that do not contain the
  reference code » → « contain none of the label's codes » (17 = aucun code du label ;
  18 = premier code absent).
- **Mesure ajoutée** : la première version du comparateur de noms donnait **91/200
  (45,5 %)** au lieu de 172/200 (86,0 %), soit **40 points** de sous-estimation, pas 20.
  Recalculé en réimplémentant l'ancienne règle sur les mêmes fichiers ; le chiffre est
  maintenant dans `mistakes.md` (entrée 12) et dans la réflexion du rapport.
- **Sources ajoutées** aux tableaux 2.4 et 2.7, et aux lignes 1–2 du tableau 2.5.

### `plan.md` — décisions 24 à 28

Nombre principal (code à 4 niveaux, premier code, 212) ; règle d'implémentation des noms
(containment) ; régression en séparation → modèle déclaré non estimable + modèle réduit +
tests exacts ; liste des fichiers de résultats supplémentaires du 2026-12-01 ; rappel
qu'aucune analyse causale, imputation ou suppression n'est faite.

### Reproductibilité

Pipeline complet relancé sans appel au modèle, dans l'ordre : `02b`, `03`, `04`, `11`,
`12`, `13`, `14`. **Aucun fichier de `results/` n'a changé** (git ne voit aucune
modification) et `14_verify.py` repasse **15/15**. Les chiffres du rapport sont donc
reproductibles à partir des données et du code.

### Reste à faire (non bloquant)

- **Recalcul humain** du nombre principal depuis `results/14_headline_check_export.csv`
  (Numbers : `COUNTIF(D2:D213;1)/212` → attendu 184/212) ; à consigner dans
  `verification.md` §3 et ici.
- Session fraîche avec GLM-5.3-Flash Free (sortie de séance, non notée).

## 2026-12-01 — Recalcul humain du nombre principal (fait)

- L'utilisatrice a ouvert `results/14_headline_check_export.csv` dans Numbers et calculé
  `COUNTIF(D2:D213;1)/212` sur la colonne `code_identique`.
- **Résultat : 0,86792452830188 = 184/212**, identique à `results/03_accuracy.csv`.
- C'est le seul contrôle qui n'exécute aucun code de l'agent. Il valide l'**arithmétique**
  sur la colonne exportée, pas l'analyse des 212 sorties brutes ni la comparaison au
  `label` (celles-ci restent couvertes par les contrôles 7, 8 et 13 de `14_verify.py`).
- Consigné dans `verification.md` §3 et dans le tableau du rapport (§3) ; les deux phrases
  « prepared and still to be done » ont été remplacées.

## 2026-12-01 — Deux rendus au lieu de trois (décision de l'utilisatrice)

Le brief dit : « At the end you hand in two things: your analysis, and a record of where
the agent went wrong and how you found out. » Trois fichiers avaient été préparés ; ils
sont ramenés à **deux rendus**.

| Rendu | Fichier | Axes |
|---|---|---|
| 1. L'analyse | `analysis.md` | Analysis 50 % + Verification 20 % (§3 + annexe A) |
| 2. La trace des erreurs | `mistakes.md` | Reflection 30 % |

### Ce qui a changé

- `report.md` → **`analysis.md`** (`git mv`).
- `verification.md` → **`annexes/verification.md`**, avec un en-tête « copie de travail,
  non rendue séparément ». L'utilisatrice a demandé d'en **garder une copie**.
- **Annexe A** ajoutée à `analysis.md` : le journal de vérification complet (A.1 les 15
  contrôles automatiques, A.2 les contrôles par lecture, A.3 les contrôles hors agent,
  A.4 ce qui n'est pas vérifié, A.5 ce que la vérification a changé).
- **§4 Reflection retirée** de `analysis.md` : elle dupliquait l'axe 30 %, qui est le
  second rendu. Une phrase renvoie à `mistakes.md`. Les sections suivantes sont
  renumérotées (Limitations §4, Reproduction §5).
- `mistakes.md` : contenu inchangé, mais c'est désormais **le rendu 2** ; son résumé final
  (quatre motifs récurrents + conséquence pratique) porte la réflexion.
- `plan.md` : tableau des **deux rendus** à la place de l'ancienne liste de livrables ;
  « Livrable 1 » pointe sur `analysis.md`, la vérification est sa §3 + annexe A.
- `AGENTS.md` : la règle sur le rapport final est remplacée par la règle des **deux
  rendus** (analysis.md + mistakes.md ; `annexes/` n'est pas rendu).
- `annexes/defence_sheet.md` : note de travail pour l'utilisatrice — 12 affirmations à
  pouvoir défendre (source, ce qui les contredirait), questions probables, passages qui
  sont de l'interprétation et non des faits, décision sur la déclaration d'usage de l'IA,
  contrôles avant envoi. **Non rendue.**

### Aucun chiffre modifié

Aucune analyse, aucun appel au modèle, aucune ligne de `results/` touchée. Contrôles
relancés : `14_verify.py` 15/15, `data/raw/` intact.

### Liste d'envoi

1. `analysis.md` (analyse + vérification).
2. `mistakes.md` (trace des erreurs).

Ne pas rendre : `annexes/`, `journal.md`, `plan.md`, `codebook.md`, `src/`, `data/`,
`results/`. Deadline : **6 décembre 2026**.
