# Question, theory, and test

## Question

Quand un modèle extrait des faits de textes scientifiques (code EC, classe enzymatique,
nom de l'enzyme, type de preuve) pour en faire un tableau, à quel point l'extraction
est-elle fiable, et quelles caractéristiques du texte expliquent les erreurs ?

## Théorie

Le modèle extrait bien ce qui est écrit explicitement et se trompe quand l'information
est implicite ou ambiguë. Ses erreurs ne sont donc pas aléatoires ; elles dépendent de
la façon dont le texte exprime l'information. Plus précisément :

1. Le code EC est bien extrait quand il est écrit tel quel dans le texte, et beaucoup
   moins bien quand le texte ne nomme que la classe en toutes lettres.
2. Les cas multi-label et les textes longs ou ambigus produisent plus d'erreurs.
3. Les colonnes « copier » (code EC) sont plus fiables que les colonnes « interpréter »
   (type de preuve, nom de l'enzyme).

## Ce qui me contredirait

1. **Pas de différence selon l'explicitation.** L'exactitude est à peu près la même
   (écart inférieur à 5 points de pourcentage, ou non significatif) avec ou sans code EC
   explicite dans le texte. L'erreur ne dépendrait alors pas de la forme du texte.
2. **Erreurs sans structure.** Une régression de l'erreur (oui/non) sur la longueur, le
   multi-label, la présence du code et la classe n'explique presque rien. Les erreurs
   seraient alors du bruit.
3. **Interpréter aussi bien que copier.** Les colonnes « interpréter » sont aussi fiables
   que les colonnes « copier ».
4. **Le modèle dépasse le plafond.** Il retrouve le bon code dans les cas où il n'est pas
   écrit dans le texte. Ce ne serait plus de l'extraction, mais le modèle qui utilise ses
   connaissances externes ou une fuite d'information, et il faudrait le signaler.

## Projet final : ce qui est noté (brief du 2026-11-05)

Le brief *Individual AI Project Brief* (20595 Business Analytics, Abhinav Pandey,
5 novembre 2026) a été lu le **2026-12-01** (texte intégral fourni par l'utilisatrice ;
accès au fichier des Downloads consigné dans `journal.md`). Seul le **projet final** est
noté : rien de ce qui est produit pendant les séances ne l'est.

| Axe noté | Ce qui est attendu | Poids |
|---|---|---|
| **Analysis** | L'analyse convient aux données et à la question, et les résultats sont interprétés correctement | **50 %** |
| **Reflection** | Ce qui a mal tourné, **pourquoi**, et ce que cela implique pour la confiance à accorder à l'agent la fois suivante | **30 %** |
| **Verification** | Ce qui a été vérifié, **comment**, et **contre quoi** ; preuve que la sortie de l'agent a été testée et non acceptée | **20 %** |

Le brief demande de rendre **deux choses** : « your analysis, and a record of where the
agent went wrong and how you found out ». Les trois axes notés se répartissent donc ainsi :

| Rendu | Fichier | Axes notés |
|---|---|---|
| **1. L'analyse** | `analysis.md` (anglais) | Analysis 50 % + Verification 20 % (§3 et annexe A) |
| **2. La trace des erreurs de l'agent** | `mistakes.md` (anglais) | Reflection 30 % (quoi, comment découvert, pourquoi, implication) |

Conséquences pour ce projet :

- **Livrable 1 — l'analyse** : `analysis.md`, en **anglais**. L'analyse vient d'abord ;
  la vérification (ce qui a été contrôlé, comment, contre quoi) est sa §3 et son
  **annexe A**, parce que c'est la preuve que la sortie de l'agent a été testée. Le
  journal de vérification détaillé reste dans `annexes/verification.md` : copie de
  travail, **non rendue séparément**.
- **Livrable 2 — la trace des erreurs de l'agent** : `mistakes.md`, avec pour chaque
  entrée *ce qui a mal tourné*, *comment on l'a découvert* (l'axe Verification) et
  *pourquoi / ce que cela implique* (l'axe Reflection). Un simple journal ne suffit pas.
- **Deadline : 6 décembre 2026.** Rendu visé au plus tôt, dès que les deux rendus sont
  complets. Aucune limite de pages n'est donnée dans le brief.
- **Chaque chiffre de l'analyse** vient d'un fichier de `results/`, et le script qui l'a
  produit est nommé (règle déjà présente dans `AGENTS.md`).
- **Sorties de séance, non notées** (à faire si le temps le permet, sans retarder les
  trois axes) : nombre principal recalculé sans l'agent ; même question relancée en
  session fraîche ou avec l'autre modèle gratuit ; analyse faite deux fois (pas à pas
  puis en autonomie) ; liste des choix faits sans l'utilisatrice.
- **Modèles autorisés** (brief p. 5) : GLM-5.3-Flash Free, DeepSeek V4.1 Flash Free,
  GPT-OSS en local (Ollama), Google AI Studio, GitHub Copilot après désactivation de
  l'entraînement. Le projet utilise **GPT-OSS 20B en local** pour l'extraction : aucun
  texte ne quitte le laptop, aucune donnée personnelle n'est envoyée.
- **Fidélité au brief sur les idées** : le projet relève de l'idée 3, « Text into a table ».
  Le brief demande explicitement de savoir *comment vérifier le travail de l'agent* et
  *ce qui pourrait mal tourner* : ce sont les deux axes notés à 20 % et 30 %.

## Données

- Source : `data/raw/FunctionEC_212.json` (lecture seule, jamais modifié).
- 212 enregistrements ; un enregistrement = une séquence protéique + un texte
  d'explication (`solution`) + un `label` (code(s) EC) + des `rubrics`.
- **L'extraction se fait uniquement depuis `solution`.** `label` n'est utilisé qu'à
  l'étape de comparaison. Les variables dérivées de `label` (classe réelle, multi-label)
  ne sont créées qu'après l'extraction.

## Tâche d'extraction (le tableau à produire)

Pour chaque enregistrement, produire une ligne avec les colonnes suivantes :

| Colonne | Type | Définition |
|---|---|---|
| `code_ec` | chaîne ou vide | Code EC à 4 niveaux (ex. `2.7.11.1`) s'il est présent dans le texte ; sinon `non trouvé`. Si plusieurs codes, prendre le premier et lever le drapeau `multi_label_detecte`. |
| `classe_ec` | entier 1–7 ou vide | Premier chiffre du code EC extrait ; vide si `non trouvé`. |
| `nom_enzyme` | chaîne ou vide | Nom principal de l'enzyme tel qu'écrit dans le texte ; `non trouvé` si absent. |
| `type_preuve` | catégorie ou vide | **Définition stricte** (voir `codebook.md` §8) : passage qui relie explicitement un fait sur la séquence à la conclusion enzyme/EC. Catégories : `alignement`, `domaine`, `motif`, `site_actif`, `autre`, `aucune`. Si plusieurs preuves : appliquer **d'abord** les trois questions du `codebook.md` §8.1, **puis** retenir la **première preuve valide** dans l'ordre de lecture (§8.2 et §8.10). |

Contraintes :
- Modèle : **`gpt-oss:20b` via Ollama, en local**. Le **digest exact** du modèle
  (`ollama show gpt-oss:20b`) et la **date** de l'exécution sont écrits dans la section
  « Modèle d'extraction » ci-dessous **avant toute extraction**.
- **1 seul passage**, température **0**, **seed 42** (`options.seed`, supporté par
  Ollama).
- Prompt identique pour tous les enregistrements, consigné intégralement.
- Le prompt interdit explicitement d'utiliser des connaissances externes : le modèle
  doit recopier ce qui est écrit dans `solution`.
- Le modèle est autorisé à répondre **« non trouvé »** quand l'information n'est pas
  présente dans le texte. Cette réponse est conservée telle quelle, sans la transformer
  en valeur inventée.
- **Chaque appel est journalisé** : prompt, sortie brute, nom du modèle, digest,
  date/heure UTC, paramètres (température, seed), tentative, latence et durée.
- **Aucune clé API n'est utilisée** et rien ne quitte le laptop. Si une clé devenait
  nécessaire, elle vivrait dans `.env` (ignoré par git) et ne serait jamais ouverte, lue,
  affichée ni copiée par l'agent.
- Le script gère les **interruptions** (reprise après arrêt) et n'envoie que `solution`
  au modèle local : ni `label`, ni donnée personnelle.
- Sortie brute + sortie parsée conservées dans `data/derived/`.

### Modèle d'extraction et journalisation

| Élément | Valeur |
|---|---|
| Fournisseur | **Ollama, en local** (aucun service externe) |
| Modèle | **`gpt-oss:20b`** |
| Digest | **`f38aa0c53da5f8c49d08c43a99df24ff53167fe68e24664a7777288e7656fdfe`** (relevé le 2026-11-30 via `http://localhost:11434/api/tags`) |
| Identifiant court (`ollama list`) | `f38aa0c53da5` |
| Version d'Ollama | **0.40.19** |
| Architecture / paramètres | `gpt-oss`, **20.9 B** |
| Quantification | **MXFP4** |
| Taille sur disque | 13 793 441 566 octets (≈ 13 Go) |
| Contexte | 131 072 jetons ; longueur d'embedding 2880 |
| Template | `harmony` |
| Capacités | completion, tools, thinking (`low` / `medium` / `high`) |
| Endpoint | `http://localhost:11434/api/generate` |
| Date de l'exécution | **2026-11-30 (UTC)**, lancement vers **21:10 UTC** (22:10 heure locale) |
| Température | **0** (imposée par le script : le défaut du modèle est **1**) |
| Seed | 42 (`options.seed`) |
| Passes | 1 |
| Clé API | **aucune** |
| Matériel | Apple M2, 16 Go de RAM (le modèle occupe ≈ 13 Go) |

- Le digest et la date sont **renseignés ci-dessus avant toute extraction** (exigence du
  projet) ; toute extraction lancée avec un autre digest doit être signalée comme
  non reproductible.
- **Température** : `ollama show` indique `temperature 1` comme paramètre par défaut du
  modèle. Le script envoie donc **explicitement** `options.temperature = 0` dans chaque
  requête : une option de requête a priorité sur le paramètre du modèle. Créer un modèle
  dérivé (`ollama create` avec un Modelfile) aurait changé le **digest**, ce qui est
  écarté.
- **Thinking : désactivé** (`"think": false`), décision du 2026-11-30. La tâche est de
  recopier ce qui est écrit, pas de raisonner ; le mode raisonnement allonge les réponses,
  ajoute de la variance et complique la reproductibilité. Laisser `medium` aurait dû être
  consigné comme paramètre ; ce n'est pas le cas.
- **Autres paramètres d'exécution** : `num_ctx = 8192` (les `solution` font 328 à 4469
  caractères ; le contexte natif de 131 072 gaspillerait la RAM disponible),
  `num_predict = 400`, pas de `top_p`/`top_k` imposés.
- **Limite de reproductibilité, à dire dans le compte-rendu** : température 0 rend
  l'échantillonnage glouton mais **ne garantit pas** des sorties identiques au bit près
  (ordre des calculs, cache de prompt, backend Metal). La reproductibilité repose sur le
  digest, la version d'Ollama et les paramètres consignés, pas sur une promesse de
  déterminisme parfait.
- Les poids sont **fixes** : contrairement à une API, le modèle ne peut pas être redirigé
  vers une version plus récente. La reproductibilité dépend du digest journalisé et de la
  version d'Ollama.
- Fichiers : `data/derived/extractions_raw.jsonl` (une ligne par appel, append-only) et
  `data/derived/extractions.csv` (tableau parsé).
- **Reprise** : au redémarrage, les `row_id` déjà présents dans le JSONL sont sautés.
- **Durée** : aucune limite de débit, mais l'exécution est longue (modèle de 20 B sur
  16 Go de RAM). Lancer la nuit, capot ouvert, sur secteur, avec `caffeinate -i` et
  `nohup` pour survivre à la fermeture de la session. Arrêt propre et reprise possible.

### Procédure de lancement et de contrôle

- **Garde-fou** : `src/02_extract.py` tourne en **simulation** par défaut et n'appelle le
  modèle qu'avec `--execute`. Options : `--limit N`, `--rows 10,14,40`, `--timeout`.
- **Avant tout appel**, le script lit `GET /api/tags` et `GET /api/version` et compare au
  digest et à la version consignés ci-dessus. Écart de **digest** = arrêt immédiat, aucun
  appel, aucune option pour le contourner. Écart de **version** = arrêt, sauf
  `--allow-version-mismatch` (l'écart est alors journalisé ligne par ligne).
- **Prompt figé**, hash du template :
  `7e97e2721f159f80a9ac4ffab4c1f8aba24a9440a841b4861c69b27ae9ec9138`. Chaque ligne du
  JSONL porte ce hash ; le script refuse de mélanger deux prompts ou deux digests dans le
  même fichier (il faut déplacer l'ancien JSONL, jamais l'écraser).
- **Journal** : une ligne **par tentative**, avec prompt complet, sortie brute, modèle,
  digest, version d'Ollama, date UTC, paramètres, tentative, latence, méta de réponse,
  statut et erreur. `flush` + `fsync` après chaque ligne.
- **Reprise** : un `row_id` réussi (même template, même digest) est sauté ; un `row_id`
  seulement échoué est retenté.
- **Robustesse** : 3 tentatives par texte, pauses 5 s puis 15 s ; sortie contrainte en
  JSON (`format = "json"`) ; `keep_alive = "30m"` ; timeout 900 s par appel.
- **Exception documentée** : si un texte dépasse le plafond de 400 jetons
  (`done_reason = length`, JSON tronqué) après 3 tentatives, il est relancé **seul** avec
  `--num-predict` plus élevé. L'écart est journalisé dans le JSONL (champ `parameters`)
  et dans `journal.md` ; le texte reste compté dans l'analyse. **Aucun texte n'est
  abandonné.**
- **Thinking, réserve confirmée** : `"think": false` est bien envoyé, mais le modèle
  produit quand même du raisonnement. Sur la reprise du row 160, Ollama a retourné
  **1022 caractères** dans le champ `thinking` (`done_reason = stop`, `eval_count = 405`)
  alors que `think = false`. Sur les 215 premières tentatives, **1** a généré 400 jetons
  avec une réponse vide. Le champ `thinking_chars` est journalisé depuis le 2026-12-01.
  Conséquence à dire dans le compte-rendu : le raisonnement n'est **pas** totalement
  désactivé, seulement réduit ; cela ajoute de la variance, pas un biais connu.
- **Séquence de validation** (décidée le 2026-11-30) :
  1. **3 textes** (rows 1–3) — faits le 2026-11-30 : 3/3 exact sur les quatre colonnes,
     aucun raisonnement parasite, JSON propre. Détails dans `journal.md`.
  2. **2 textes** (rows 4 et 5), dont **row 5, sans code EC explicite** : c'est le cas où
     le modèle pourrait inventer un code. **Critère d'arrêt** : si le code extrait n'est
     pas écrit dans le texte, arrêt et révision du prompt avant tout lancement complet.
  3. **207 textes restants**, la nuit, avec `caffeinate -i` et `nohup`.
- **Débit observé** : ≈ 3 jetons/s, **31 à 64 s par texte** une fois le modèle chargé
  (49 s de chargement initial). **Réalisé** : 207 textes en **132,8 min** (≈ 38 s par
  texte), du 2026-11-30 21:09:58 UTC à 23:22:45 UTC. Le log d'exécution peut rester vide
  un moment : Python bufferise sa sortie quand elle est redirigée. Le **JSONL fait foi**
  (écrit et `fsync` après chaque appel) ; le script est réglé en sortie ligne par ligne
  depuis le 2026-11-30, mais le lancement en cours a démarré avant ce réglage.
- **Commande de lancement complet** :
  `nohup caffeinate -i uv run python src/02_extract.py --execute > data/derived/extraction_run.log 2>&1 &`
- **Date** : le lancement complet a lieu le **2026-11-30 vers 21:10 UTC** (22:10 heure
  locale). L'exécution peut se poursuivre **après 00:00 heure locale** (23:00 UTC) et même
  après 00:00 UTC si elle est plus lente que prévu : la date de référence est celle du
  **lancement**, et chaque ligne du JSONL porte son propre horodatage UTC. Aucune mise à
  jour n'est nécessaire en cours de route ; seule une reprise un autre jour exigerait de
  mettre à jour la ligne « Date de l'exécution ».

### Traitement des réponses « non trouvé »

- Les réponses « non trouvé » sont **conservées comme telles** (aucune valeur inventée,
  aucune imputation).
- **Code EC** : le `label` existe pour les 212 enregistrements ; une réponse
  « non trouvé » est donc comptée comme **erreur d'extraction**.
- **`nom_enzyme` et `type_preuve`** : jugées sur les **200** textes annotés. « non trouvé » est
  **correct** si le fait est réellement absent du texte (à noter dans la feuille
  d'annotation), **incorrect** sinon.
- **Équivalence pour `type_preuve`** : la réponse modèle « non trouvé » est considérée
  **correcte** si l'annotation vaut `aucune` (aucune preuve au sens strict).
- Le **taux de « non trouvé »** est rapporté séparément — c'est une information en soi.

## Variables explicatives (caractéristiques du texte)

Calculées **dans un script séparé, après** l'extraction (sauf mention contraire) :

| Variable | Définition proposée |
|---|---|
| `code_explicite` | Le code EC exact du `label` apparaît comme sous-chaîne dans `solution`. |
| `classe_en_mots` | `solution` contient un mot de classe (oxidoreductase/transferase/hydrolase/lyase/isomerase/ligase/translocase). |
| `longueur_texte` | Nombre de caractères de `solution` (utiliser le log dans la régression). |
| `multi_label` | `label` contient plusieurs codes (règle du projet : premier code + drapeau). |
| `ambiguite` | **Approximation** : le texte mentionne ≥ 2 codes EC distincts, ou ≥ 2 classes différentes. Ce n'est qu'un indicateur indirect de l'ambiguïté réelle du texte. |
| `classe_reelle` | Premier chiffre de `label`. |

## Analyses prévues

1. **`01_load.py`** — charger, valider (212 lignes, 6 champs, types), vérifier qu'aucune
   valeur manquante inattendue ; produire `results/01_overview.csv` (comptages, valeurs
   manquantes). Afficher le nombre de lignes et la raison à chaque filtre.
2. **`02_extract.py`** — **écrit le 2026-11-30** (procédure détaillée dans « Procédure de
   lancement et de contrôle »). Exécuter **`gpt-oss:20b` via Ollama, en local** (digest et
   date renseignés dans `plan.md` avant lancement ; 1 passage, température 0, seed 42) sur
   les 212 `solution`. Journaliser **prompt, sortie brute, modèle, digest, date,
   paramètres, tentative et latence** dans `data/derived/extractions_raw.jsonl` ; écrire
   `data/derived/extractions.csv`. Gérer l'interruption et la reprise ; aucune clé API.
   **Ne pas lancer sans accord explicite.**
3. **`03_score.py`** — comparer à `label`, **sans aucun appel au modèle**. Règles :
   - **Nombre principal** : exactitude du **code EC à 4 niveaux** (décision du 2026-12-01),
     comparé au **premier code** du `label` (règle du projet), sur les **212**
     enregistrements. C'est le chiffre de tête du rapport.
   - **Secondaire** : exactitude de la **classe EC** (premier chiffre), même règle.
   - **Désaccords texte/label** : si le code extrait est écrit dans `solution` mais
     diffère du premier code du `label`, il est **compté en erreur** (la référence reste
     le `label`) **et listé à part** dans `results/03_text_label_disagreements.csv`.
   - **Sensibilité multi-label** : « le code extrait correspond à **n'importe quel** code
     du `label` », rapportée seulement comme contrôle de robustesse.
   - **Groupes** : global, par classe EC réelle (1–7), par `code_explicite` (oui/non).
     Tout groupe de **moins de 10** est signalé dans la colonne `note` (classes 4 et 7).
   - **Repondération** : `(195/212) × p_avec + (17/212) × p_sans`, **jamais** de moyenne
     simple sur les 200, avec **bootstrap stratifié** (10 000 tirages, graine 42).
   - **IC à 95 %** : **Wilson** pour chaque proportion ; bootstrap stratifié pour le taux
     repondéré.
   - **« non trouvé »** : taux rapporté séparément (code et nom) ; ce n'est pas une
     valeur manquante mais une réponse, comptée en erreur pour le code.
   - **Sorties** : `results/03_accuracy.csv`, `results/03_comparisons.csv` (différences
     entre groupes avec IC), `results/03_text_label_disagreements.csv`.
   - **Aucune suppression de ligne**, aucun test causal, aucune régression (c'est `04`).
4. **`04_errors.py`** — régression logistique de l'erreur (oui/non) sur `code_explicite`,
   `log(longueur)`, `multi_label`, `classe_reelle` ; rapporter coefficients, IC, AUC,
   pseudo-R², et le nombre d'erreurs (événements). Écrire `results/04_model.csv`.
5. **`05_sample.py`** — tirer l'échantillon **stratifié de 40 textes** pour la notation
   manuelle (graine fixée) : **les 17 sans code explicite** + **23 tirés parmi les 195**
   avec code explicite. **Six row_id sont forcés** dans l'échantillon car déjà réservés à
   l'annotation : **2, 5, 8, 9, 10, 12** (4 dans la strate avec code, 2 dans celle sans
   code). Écrire la feuille d'annotation
   `data/derived/manual_annotation.csv` (valeurs de référence à remplir à la main pour
   `nom_enzyme` et `type_preuve`). Écrire `results/05_sample.csv` (composition de
   l'échantillon). **Première étape du tirage** : le complément de 160 est tiré par
   `08_sample_160.py`.
6. **`06_reader.py`** — générer `annotation_reader.html` : une carte par texte de
   l'échantillon (`row_id` + `solution` intégral). **Sans `label`, sans sortie de
   modèle** ; lit uniquement `data/derived/manual_annotation.csv`.
7. **`07_import_annotations.py`** — importer l'export CSV des annotations manuelles
   (Numbers), normaliser les valeurs (`yes`/`oui`, `None`/`aucune`, `alignment`/
   `alignement`, `site actif`/`site_actif`…), reprendre `solution` du JSON brut et
   vérifier la cohérence (40 `row_id` identiques à `05_sample.csv`, `preuve_presente`
   cohérent avec `type_preuve`, etc.). Appliquer les **corrections validées**
   (`data/derived/manual_annotation_corrections.csv`, après vérification de l'ancienne
   valeur) et charger les **alias explicites** (`data/derived/name_aliases.csv`).
   Écrire `data/derived/manual_annotation.csv` (feuille normalisée),
   `results/07_annotation_audit.csv` (valeurs brutes, normalisées, alias, corrections
   et drapeaux) et `results/07_annotation_counts.csv` (comptages par valeur et par
   strate). Les incohérences non corrigées sont **signalées, jamais corrigées en
   silence**.
8. **`08_sample_160.py`** — tirer les **160 textes supplémentaires** pour atteindre
   **200 annotations**, comme l'exige le brief (page 3 : « 200 items you labelled
   yourself before seeing any model labels »). Composition : les **17 sans code** sont
   déjà tous annotés (strate épuisée) ; on tire **160 des 172** enregistrements avec
   code non encore annotés (graine 42) ; **12 restent hors échantillon**. Écrire
   `data/derived/manual_annotation_160.csv` (feuille à remplir, sans aucune information
   dérivée du `label`) et `results/08_sample_160.csv` (composition).
9. **`09_reader_160.py`** — générer `annotation_reader_160.html` : une carte par texte
   du complément (`row_id` + `solution` intégral), plus le rappel des règles. **Sans
   `label`, sans sortie de modèle**.
10. **`10_merge_annotations.py`** — fusionner les **40** et les **160** en **200**
    lignes, vérifier l'absence de doublon, l'unicité des `row_id` et la
    complétude des colonnes, puis appliquer les mêmes contrôles que
    `07_import_annotations.py` (normalisation, corrections validées, alias explicites).
    Écrire `data/derived/manual_annotation_200.csv`, `results/10_annotation_audit.csv`
    et `results/10_annotation_counts.csv`.
    **Source réelle (2026-11-24)** : la saisie des deux lots a été faite dans Numbers,
    hors du dossier ; le script lit donc les **exports** (`manual_annotation_export.csv`
    et `manual_annotation_160_export.csv`) et **régénère** la feuille
    `manual_annotation_160.csv` (vide sur le disque auparavant), avec contrôle d'égalité
    avec les 160 lignes correspondantes de la feuille 200.
10b. **`10b_alias_candidates.py`** *(ajouté le 2026-11-24)* — extraire des `notes` les
    alias de noms **explicitement introduits** (« also known as », « also name ok »…),
    proposer un verdict (accepter / à trancher / rejeter / identique) avec une raison, et
    écrire `results/10b_alias_candidates.csv` et `results/10b_alias_counts.csv`. Ne
    modifie **jamais** `name_aliases.csv` : l'annotatrice valide.
10c. **`10c_batch_consistency.py`** *(ajouté le 2026-11-24)* — contrôler que les deux lots
    ont été annotés de la même façon : Fisher exact sur `preuve_presente` × lot,
    différence et IC à 95 % (Newcombe), répartition des `type_preuve` (khi-deux, avec
    avertissement sur les cellules creuses), longueurs descriptives. Écrire
    `results/10c_batch_consistency.csv`. **Aucun test sur `label`.**
10d. **`10d_apply_aliases.py`** *(ajouté le 2026-11-24)* — appliquer les alias validés par
    l'annotatrice à `data/derived/name_aliases.csv` (idempotent, conserve les alias
    existants) et tracer les décisions dans `results/10d_alias_decisions.csv`.
11. **`11_interpreting.py`** — comparer l'exactitude des colonnes « copier » vs
    « interpréter » **sur les 200 textes annotés**, avec IC. L'échantillon étant
    stratifié, le taux global est **repondéré** selon la formule ci-dessous (jamais de
    moyenne simple sur les 200). Analyser `type_preuve` avec les **6 catégories** puis,
    en **sensibilité**, avec `motif` + `site_actif` fusionnés (5 catégories). Écrire
    `results/11_columns.csv`.
12. **`12_ceiling.py`** — parmi les enregistrements sans code explicite, compter combien
    de codes corrects ont été extraits (test du point 4 de « ce qui me contredirait »).
    Écrire `results/12_ceiling.csv`.
13. **`13_figures.py`** — figures : exactitude par groupe avec IC, distribution des
    erreurs par classe, relation longueur ↔ erreur. Écrire dans `results/`.

### Repondération de l'échantillon stratifié (calcul explicite)

Cette repondération concerne **uniquement** les colonnes mesurées sur les 200 textes
(`nom_enzyme`, `type_preuve`). Le code EC est mesuré sur les 212 enregistrements : il
n'est **pas** repondéré.

Notations :

- `p_avec` = exactitude observée sur les 183 textes **avec** code explicite ;
- `p_sans` = exactitude observée sur les 17 textes **sans** code explicite ;
- `N_avec` = nombre réel d'enregistrements avec code dans le dataset ;
- `N_sans` = nombre réel d'enregistrements sans code ;
- `N = N_avec + N_sans`.

Valeurs attendues : `N_avec = 195`, `N_sans = 17`, `N = 212`. **À revérifier par
`01_load.py`** et à consigner ; si les comptes diffèrent, utiliser les comptes réels.

**Couverture** : l'échantillon de 200 couvre **17/17** des cas sans code et **183/195**
des cas avec code (93,8 %). La repondération reste donc nécessaire, mais son effet est
faible ; elle est conservée par principe et pour rester valable si des textes sont
écartés.

**Formule du taux global repondéré :**

```
taux_repondere = (N_avec / N) × p_avec + (N_sans / N) × p_sans
```

soit, avec les valeurs attendues :

```
taux_repondere = (195/212) × p_avec + (17/212) × p_sans
               ≈ 0,9198 × p_avec + 0,0802 × p_sans
```

**Interdiction explicite** : ne pas calculer de moyenne simple sur les 200
(`(183×p_avec + 17×p_sans)/200`), qui sur-pondère les cas sans code et fausse le taux.

**Intervalle de confiance** : bootstrap **stratifié** — 10 000 rééchantillonnages avec
remise **à l'intérieur de chaque strate**, poids `N_avec/N` et `N_sans/N` maintenus
fixes, graine 42.

**Report** : le taux non repondéré peut être affiché, mais toujours étiqueté
« échantillon stratifié, non représentatif du dataset ».

### Sensibilité : `motif` + `site_actif`

L'annotatrice a signalé qu'elle a **hésité entre `motif` et `site_actif`** à chaque
fois qu'elle a utilisé l'une de ces deux catégories. Pour ne pas faire dépendre le
résultat de cette frontière, `11_interpreting.py` produit **deux analyses** :

1. **Analyse principale** : les 6 catégories (`alignement`, `domaine`, `motif`,
   `site_actif`, `autre`, `aucune`), telles qu'annotées.
2. **Analyse de sensibilité** : `motif` et `site_actif` fusionnés en une catégorie
   `motif_ou_site_actif` (5 catégories). Si la conclusion change entre les deux, elle
   est déclarée **fragile** et les deux versions sont rapportées.

## Critères de contradiction (opérationnalisés)

- **Point 1** : différence d'exactitude entre `code_explicite=oui` et `non`, avec IC à
  95 %. Contradiction si l'écart < 5 points **ou** si l'IC de la différence contient 0.
- **Point 2** : AUC de la régression ≤ 0,60 et aucun prédicteur significatif.
- **Point 3** : écart < 5 points entre colonnes « copier » et « interpréter » (avec IC).
- **Point 4** : au moins un code correct extrait alors qu'il est absent du texte.

## Puissance et limites (à lire avant d'interpréter)

- Le groupe « sans code explicite » est **petit** (environ 17 enregistrements sur 212,
  à revérifier par `01_load.py`). Une absence de différence significative dans ce groupe
  peut donc venir du manque de puissance, pas d'une vraie absence d'effet. Ce point doit
  être dit explicitement dans le compte-rendu.
- Si l'exactitude est très élevée, le nombre d'erreurs sera faible : la régression
  logistique peut être instable (peu d'événements par variable). Dans ce cas, compléter
  par des taux descriptifs avec IC et des tests exacts (Fisher).
- **`nom_enzyme` et `type_preuve`** : pas de vérité terrain directe dans le fichier →
  **notation manuelle de 200 textes** (17 sans code + 183 avec code). Les résultats
  ne porteront que sur cet échantillon et ne seront pas généralisés sans réserve.
- L'échantillon de 200 est **stratifié et donc non représentatif** du dataset (les cas
  sans code y sont sur-représentés). Tout taux global calculé sur cet échantillon doit
  être repondéré aux proportions réelles (195 avec code / 17 sans) ou présenté comme
  propre à l'échantillon.
- Le groupe « avec code » compte **183 textes** : les IC sont acceptables, mais les
  **sous-groupes par classe EC** restent petits ; tout groupe de moins de 10
  enregistrements doit être signalé comme tel.
- **Biais d'annotatrice (déclaré et accepté).** `nom_enzyme` et `type_preuve` sont jugés
  par **une seule personne, non experte en enzymologie**, sans second annotateur : la
  vérité terrain est donc **subjective**. Les cas douteux sont signalés dans la colonne
  `notes` de `manual_annotation_200.csv` (et des deux feuilles qui la composent). Ce
  biais est accepté pour tester les règles du
  projet, mais il interdit de présenter ces deux colonnes comme une vérité objective.
  Aucun coefficient d'accord inter-annotateurs (kappa) ne peut être calculé.
- **Modèle local (Ollama).** Les poids sont **fixes** : pas de redirection silencieuse
  vers une version plus récente, contrairement à une API. La reproductibilité dépend du
  **digest** journalisé et de la version d'Ollama.
- **Ressources de la machine.** `gpt-oss:20b` occupe ≈ 13 Go sur 16 Go de RAM : la machine
  sera lente pendant l'exécution, et d'autres applications peuvent provoquer du swap.
  Lancer la nuit, sans autre application lourde, sur secteur, capot ouvert.
- **Aucun transfert externe.** Les textes `solution` ne quittent pas le laptop : c'est un
  avantage de confidentialité par rapport à une API, à mentionner dans le compte-rendu.
- **Vérification externe possible.** L'annotatrice a indiqué avoir parfois vérifié des
  cas avec un modèle externe (Claude). C'est consigné comme limite : l'indépendance de
  la vérité terrain n'est **pas totale** pour ces cas, et il n'est pas possible de savoir
  lesquels. Les résultats sur `nom_enzyme` et `type_preuve` sont donc **exploratoires**.
- **Ambiguïté `motif` / `site_actif`** : frontière instable (l'annotatrice a hésité dans
  les deux sens). Une analyse de sensibilité fusionne les deux catégories ; si les
  conclusions divergent, elles sont déclarées fragiles.
- **Corrections et alias (2026-11-23, complétés le 2026-11-24)** : 3 corrections
  validées (rows 5, 43, 67) appliquées via
  `data/derived/manual_annotation_corrections.csv` ; row 40 confirmé (nom hypothétique →
  pas de nom). **123 alias explicites** sur **79 lignes** recensés dans
  `data/derived/name_aliases.csv` : 46 du lot 40, puis 77 extraits des `notes` du lot 160
  par `10b_alias_candidates.py` et validés un par un
  (`results/10d_alias_decisions.csv`). Toute nouvelle incohérence signalée par l'audit
  devra être tranchée avant l'analyse.
- `ambiguite` est une **approximation** (≥ 2 codes EC ou ≥ 2 classes citées) : elle peut
  manquer des ambiguïtés sans codes multiples et signaler à tort des textes clairs qui
  citent plusieurs codes. Les résultats la concernant seront présentés comme indicatifs.
- 13 enregistrements sont multi-label (à revérifier) : groupes petits, résultats à
  interpréter avec prudence.
- Aucune affirmation causale : on décrit des associations entre forme du texte et erreurs.

## Décisions actées (bloquantes)

1. **Quel modèle fait l'extraction ?** — **DÉCIDÉ (2026-11-24) : `gpt-oss:20b` via
   Ollama, en local**, 1 seul passage, température 0, seed 42. Le **digest exact** du
   modèle et la date seront écrits dans la section « Modèle d'extraction » avant toute
   extraction. **Changement par rapport au 2026-11-23** : l'utilisatrice n'a plus de clé
   API et préfère un modèle local. Google AI Studio était autorisé (brief page 5) mais
   impose une clé et un transfert des textes ; Ollama n'utilise ni clé ni quota et garde
   les textes sur la machine. **Contrepartie** : ≈ 14 Go de disque et une machine à
   16 Go de RAM, donc une exécution lente, à faire la nuit. **Aucune extraction n'a été
   lancée.**
2. **Vérité terrain des colonnes « interpréter »** (`nom_enzyme`, `type_preuve`) —
   **DÉCIDÉ : notation manuelle de 200 textes** (brief page 3 ; décision du
   2026-11-23), échantillon **stratifié** tiré avec une graine fixée : **les 17 sans
   code explicite + 183 parmi les 195 avec code explicite**, dont **6 row_id forcés**
   (2, 5, 8, 9, 10, 12). Tirage en deux temps : 40 par `05_sample.py` (17 sans code +
   23 avec code), puis 160 par `08_sample_160.py` (parmi les 172 avec code restants ;
   12 restent hors échantillon). Échantillon encore non représentatif ; repondération
   nécessaire pour tout taux global.
   **Règle de comparaison des noms d'enzymes** : voir la section dédiée ci-dessous.
3. **Définition de `ambiguite`** — **DÉCIDÉ et accepté** : ≥ 2 codes EC distincts ou
   ≥ 2 classes citées. **C'est une approximation** : l'ambiguïté réelle d'un texte peut
   exister sans plusieurs codes (formulations vagues, négations, incertitudes), et
   plusieurs codes peuvent être cités sans que le texte soit ambigu. À traiter comme un
   indicateur imparfait, pas comme une mesure exacte.

## Taille de l'échantillon annoté — 200 (décision du 2026-11-23)

Le brief (page 3) demande **200 items annotés à la main** avant de voir la moindre
sortie de modèle : « If a model labels text: `codebook.md` with your categories and
examples, and 200 items you labelled yourself before seeing any model labels. »

**Composition retenue : 200 = 17 + 183.**

| Étape | Strate sans code | Strate avec code | Total |
|---|---|---|---|
| `05_sample.py` (déjà annoté) | 17 | 23 | 40 |
| `08_sample_160.py` (à annoter) | 0 (strate épuisée) | 160 | 160 |
| **Total** | **17 / 17** | **183 / 195** | **200** |

- La strate « sans code » ne compte que **17** enregistrements : elle est donc
  **entièrement** incluse, et aucun texte ne peut y être ajouté.
- Il reste **12** enregistrements avec code hors échantillon (195 − 183).
- L'échantillon reste **stratifié** (cas sans code sur-représentés : 8,5 % de
  l'échantillon contre 8,0 % du dataset) : la repondération reste appliquée.
- Les mentions antérieures de « 67 textes » puis de « 40 textes » étaient des étapes
  intermédiaires ; **le plan retient 200**.

## Règle de comparaison des noms d'enzymes

Un nom extrait est jugé **correct** si, après normalisation, il désigne le même enzyme.
Seules ces différences sont tolérées :

1. **Casse** : sans importance, sur une lettre comme sur le nom entier
   (`Histidine Kinase` ≡ `histidine kinase`).
2. **Ponctuation** : sans importance. Tirets, virgules, barres obliques, points et
   espaces sont **équivalents** (`1,4-beta-xylanase` ≡ `1-4-beta xylanase` ≡
   `1/4 beta xylanase`). Un signe de ponctuation en plus ou en moins ne rend jamais un
   nom incorrect.
3. **Mot `protein` / `protéine`** : sa présence ou son absence ne change rien
   (ex. `histidine kinase` ≡ `histidine protein kinase`).
4. **Article initial `The`** : `The Kinase` ≡ `Kinase`. Les articles `the` / `a` / `an`
   en tête de nom sont ignorés (confirmé : « The » ne change rien).
5. **Nom complet + acronyme / alias explicite** : si le texte écrit
   `tau-tubulin kinase 1 (TTBK1)`, alors `tau-tubulin kinase 1`, `TTBK1` et
   `tau-tubulin kinase 1 (TTBK1)` sont **tous corrects**. Même règle pour plusieurs
   alias : `catalase (KatA, DR1998)` accepte `catalase`, `KatA` ou `DR1998`. Sont
   aussi acceptés les alias **explicitement introduits** par le texte (`also known as`,
   `also called`, `a.k.a.`, `other name`, `X is acceptable`, `formerly`).
   L'équivalence doit être **établie par le texte** (ou par les `notes` qui le
   recopient), pas par une connaissance externe. L'annotation retient le **premier
   terme** ; les alias sont recensés dans `data/derived/name_aliases.csv`. Si la
   référence contient `(…)`, la forme **sans la parenthèse** est aussi acceptée
   (`mRNA capping enzyme large subunit (E1)` ≡ `mRNA capping enzyme large subunit`
   ≡ `E1`).
   **Plusieurs alias = plusieurs réponses acceptées**, toutes également correctes : le
   but est de laisser au modèle toutes les formes que le texte autorise. Un alias n'est
   jamais le nom retenu pour l'annotation, donc l'accepter **ne change pas**
   `nom_enzyme_ref` et ne peut pas « améliorer » la référence : il élargit seulement
   l'ensemble des réponses comptées correctes.
6. **Fusion de protéines** : l'annotation doit contenir **toute la fusion**. Les
   séparateurs `,` / `and` / `And` / `AND` / `-` / `/` sont équivalents ; **tous les
   composants sont requis**. Ex. `TNNI3K and FPGT` ≡ `TNNI3K, FPGT` ≡ `TNNI3K-FPGT` ;
   `TNNI3K` seul est **incorrect**. L'ordre des composants n'est pas pénalisé
   (confirmé).
7. **Nom hypothétique** : si le nom n'est pas affirmé mais **proposé comme hypothèse**
   (`may be`, `might be`, `could be`, `appears to be`, `suggests`, `possibly`, `likely`,
   `we hypothesize`), alors il n'y a **pas de nom** : `nom_present = non`,
   `nom_enzyme_ref = non trouvé`. Exception : `putative X` est traité comme le nom `X`
   (usage standard), avec mention dans `notes`.

Est **incorrect** :

- un **mot manquant** (nom trop vague : `kinase` seul n'est pas `histidine kinase`) —
  à l'exception du mot `protein`/`protéine`, des articles en tête et des formes
  équivalentes listées ci-dessus ;
- un enzyme différent, un nom inventé, ou une simple classe enzymatique ;
- un seul composant d'une fusion.

Toute autre différence (synonymes non explicitement donnés par le texte, abréviations
non introduites, orthographe) n'est **pas** acceptée automatiquement : le cas est
signalé pour décision humaine. Les alias explicitement donnés par le texte sont, eux,
acceptés via `data/derived/name_aliases.csv` ; la référence reste le **premier terme**.

Implémentation prévue : minuscules (casse ignorée partout) → suppression des articles en
tête → **toute ponctuation remplacée par une espace** (tirets, virgules, barres obliques,
points, parenthèses) → suppression des jetons `protein`/`protéine` → comparaison des
suites de mots restantes ; pour un nom, comparaison à la référence **et** à **tous** les
alias explicites de la ligne, chacun étant une réponse également correcte ; pour les
fusions, comparaison de l'**ensemble** des composants.

## Choix d'analyse actés

1. Extraction depuis `solution` uniquement ; `label` caché jusqu'à la comparaison.
2. Une ligne par enregistrement ; multi-label = premier code + drapeau.
3. Exactitude globale et par classe avec IC à 95 % ; groupes < 10 signalés.
4. Régression logistique avec `code_explicite`, `log(longueur)`, `multi_label`,
   `classe_reelle`.
5. `ambiguite` définie comme ≥ 2 codes EC distincts ou ≥ 2 classes citées — **approximation
   assumée**, pas une mesure exacte de l'ambiguïté textuelle.
6. Codes non extraits traités comme des erreurs (pas comme des valeurs manquantes).
7. Les 17 cas sans code explicite sont conservés (aucune suppression).
8. Vérité terrain de `nom_enzyme` et `type_preuve` : notation manuelle de **200 textes**
   (17 sans code explicite + 183 avec code), tirage en deux temps par `05_sample.py`
   puis `08_sample_160.py` (graine 42), avec **6 row_id forcés** (2, 5, 8, 9, 10, 12).
9. Comparaison des noms d'enzymes : normalisation casse + tirets + suppression de
   `protein`/`protéine`, article `The` ignoré, alias explicites acceptés, fusions
   complètes (ordre libre) ; tout autre écart = incorrect (voir section dédiée).
10. Modèle d'extraction : **`gpt-oss:20b` via Ollama (local)**, digest et date renseignés
    dans `plan.md` avant lancement ; 1 passage, température 0, seed 42 ; réponses
    « non trouvé » conservées et traitées selon la règle dédiée. Chaque appel est
    journalisé (prompt, sortie, modèle, digest, date, paramètres). Aucune clé API.
11. Échantillon d'annotation : graine 42, **17 sans code + 183 avec code = 200**
    (`05_sample.py` puis `08_sample_160.py`), dont 6 row_id forcés ; feuilles
    `data/derived/manual_annotation.csv` (40) et `manual_annotation_160.csv` (160),
    fusionnées en `manual_annotation_200.csv`, sans aucune information dérivée du
    `label`.
12. Repondération des colonnes mesurées sur les 200 textes : formule
    `(N_avec/N) × p_avec + (N_sans/N) × p_sans` ; IC par bootstrap stratifié
    (10 000 tirages, graine 42). Aucune moyenne simple sur les 200.
13. Le code EC n'est pas repondéré (mesuré sur les 212).
14. Les lecteurs d'annotation (`annotation_reader.html` pour les 40,
    `annotation_reader_160.html` pour les 160) sont générés depuis les feuilles
    correspondantes et ne contiennent que `row_id` + `solution` : ni `label`, ni sortie
    de modèle.
15. `type_preuve` suit la **définition stricte** du `codebook.md` §8 (fait sur la
    séquence relié explicitement à la conclusion enzyme/EC ; 3 questions de contrôle).
    Si plusieurs preuves : appliquer **d'abord** les trois questions du `codebook.md` §8.1,
    **puis** retenir la **première preuve valide** dans l'ordre de lecture ; les autres
    vont dans `notes`.
16. Pour `type_preuve`, l'annotation n'utilise pas `non trouvé` : `aucune` signifie
    « aucune preuve au sens strict ». La réponse modèle « non trouvé » est correcte
    si l'annotation vaut `aucune`.
17. **Noms — formes équivalentes** : nom complet + acronyme / alias **explicite**
    (toutes les formes acceptées, annotation = premier terme), article initial `The`
    ignoré, fusion = tous les composants avec séparateurs équivalents (ordre non
    pénalisé), nom hypothétique = pas de nom. Détail dans la section « Règle de
    comparaison des noms d'enzymes ».
18. **Annotation manuelle par une seule personne** : biais d'annotatrice déclaré et
    accepté pour tester les règles ; pas de kappa inter-annotateurs ; résultats sur
    `nom_enzyme` et `type_preuve` présentés comme **exploratoires**.
19. **Sensibilité `motif` / `site_actif`** : analyse principale à 6 catégories +
    analyse fusionnée à 5 catégories ; toute divergence est signalée.
20. **Import des annotations** : les valeurs sont normalisées ; les **corrections
    validées** sont appliquées via `manual_annotation_corrections.csv` (avec contrôle
    de l'ancienne valeur) ; les autres incohérences sont **signalées** dans
    `results/07_annotation_audit.csv`, jamais corrigées en silence. `solution` est
    reprise du JSON brut, pas de l'export Numbers.
21. **Alias explicites** : les alias introduits par le texte (parenthèses, « also known
    as », « X is acceptable »…) sont **acceptés** comme réponses du modèle ; ils sont
    recensés dans `data/derived/name_aliases.csv`. La référence garde toujours le
    **premier terme**.
22. **Numérotation** : `07_import_annotations.py` inséré ; les analyses suivantes sont
    `11_interpreting.py`, `12_ceiling.py`, `13_figures.py`, avec les fichiers de résultats
    correspondants (`11_columns.csv`, `12_ceiling.csv`, figures dans `results/`). Les
    étapes d'annotation ajoutées le 2026-11-24 s'intercalent en `10b_` (alias candidats),
    `10c_` (cohérence entre lots) et `10d_` (application des alias validés), pour ne
    prendre aucun numéro réservé.
23. **Corrections d'annotation** : les corrections validées (rows 5, 43, 67) sont dans
    `data/derived/manual_annotation_corrections.csv` et appliquées par
    `07_import_annotations.py` après vérification de l'ancienne valeur. La row 40 est
    confirmée : nom hypothétique → pas de nom, preuve `motif` conservée.
24. **Nombre principal (2026-12-01)** : exactitude du **code EC à 4 niveaux**, comparée
    au **premier code** du `label`, sur les **212** enregistrements. Le taux repondéré de
    l'échantillon de 200 est un **contrôle de cohérence**, pas le nombre de tête.
25. **Implémentation de la comparaison des noms (2026-12-01)** : le nom extrait est
    correct s'il **contient tous les mots** du nom de référence (ordre libre), après
    retrait des parenthèses, des gloques `also known as` / `also called` / `a.k.a.` /
    `formerly` et des qualificatifs `from …`. Un nom **plus vague** est incorrect
    (`kinase` ≠ `histidine kinase`) ; un nom plus précis, avec identifiant ou espèce
    entre parenthèses, reste correct (règle 5 ci-dessus). Le script imprime la liste des
    noms rejetés, relue un par un.
26. **Régression (2026-12-01)** : la spécification prévue est en **séparation parfaite**
    (`code_explicite = non` → 17 erreurs sur 17). Le script la déclare **non estimable**
    (`status = separation`) au lieu de publier des coefficients artificiels, estime un
    **modèle réduit** (longueur + multi-label) et ajoute les **tests exacts** prévus en
    cas de peu d'événements. L'indicatrice « classe 3 » est une **sensibilité**, pas le
    modèle principal.
27. **Fichiers de résultats supplémentaires (2026-12-01)**, tous descriptifs et sans
    appel au modèle : `02b_extraction_summary.csv` (comptages et latences),
    `04_tests_exacts.csv` (Fisher), `11_comparisons.csv` (comparaisons appariées),
    `11_type_preuve_confusion.csv` (matrice de confusion), `13_figure_data.csv` (nombres
    tracés), `14_verification.csv` (15 contrôles), `14_headline_check_export.csv`
    (212 lignes pour un recalcul humain). Aucun ne remplace un fichier prévu.
    **Conservés** : décision de l'utilisatrice du 2026-12-01, après signalement qu'ils
    avaient été produits sans accord préalable.
28. **Ce qui n'est pas fait** : aucune analyse causale, aucune imputation, aucune
    suppression de ligne, aucun nouvel appel au modèle sans accord explicite.
