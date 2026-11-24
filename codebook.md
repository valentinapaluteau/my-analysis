# Codebook — annotation manuelle

Ce document définit comment remplir la feuille d'annotation
`data/derived/manual_annotation.csv`. Il ne remplace pas `plan.md` : en cas de
contradiction, `plan.md` fait foi.

## 1. Objectif

Construire une **vérité terrain manuelle** pour les deux colonnes que le fichier ne
fournit pas :

- `nom_enzyme` — le nom de l'enzyme tel qu'il est écrit dans le texte ;
- `type_preuve` — le type de preuve cité dans le texte.

L'annotation sert ensuite à mesurer l'exactitude de l'extraction automatique.

## 2. Échantillon

- **40 textes** : les 17 enregistrements sans code EC explicite + 23 tirés parmi les 195
  qui en ont un (tirage stratifié, graine fixée, `05_sample.py`).
- **6 `row_id` forcés** : 2, 5, 8, 9, 10, 12 (déjà réservés à l'annotation).
- L'échantillon est volontairement **non représentatif** (les cas sans code sont
  sur-représentés) : tout taux global doit être repondéré (voir `plan.md`).

## 3. Principe : annotation à l'aveugle

- On annote **uniquement à partir de `solution`**.
- On ne regarde **ni le `label`, ni la sortie du modèle** avant d'avoir rempli la ligne.
  Sinon, l'annotation est influencée par la réponse à évaluer.
- On ne complète **jamais** avec des connaissances externes : si le texte ne dit pas,
  on écrit `non trouvé` (pour le nom) ou `aucune` (pour la preuve).

## 4. Identifiant

- `row_id` = position de l'enregistrement dans le tableau JSON, **à partir de 1**
  (1 à 212). Le fichier `data/raw/` étant en lecture seule, cet identifiant est stable.

## 5. Colonnes de la feuille

| Colonne | Valeurs possibles | Règle |
|---|---|---|
| `row_id` | 1–212 | fourni par le script, ne pas modifier |
| `nom_enzyme_ref` | texte ou `non trouvé` | nom de l'enzyme tel qu'écrit dans le texte |
| `nom_present` | `oui` / `non` | le texte nomme-t-il un enzyme ? |
| `type_preuve_ref` | `alignement`, `domaine`, `motif`, `site_actif`, `autre`, `aucune` | **première** preuve citée, selon la définition stricte du §8 |
| `preuve_presente` | `oui` / `non` | `oui` si au moins une preuve au sens du §8, sinon `non` |
| `notes` | texte libre | cas litigieux, ambiguïtés, synonymes |

## 6. Règle des noms d'enzymes

Un nom extrait est **correct** si, après normalisation, il désigne le même enzyme.
Seules les différences listées ci-dessous sont tolérées.

### 6.1 Différences tolérées

1. **Casse** — première lettre ou mot entier (`Histidine Kinase` ≡ `histidine kinase`).
2. **Tirets** — un tiret en plus ou en moins (`protein-histidine kinase` ≡
   `protein histidine kinase`).
3. **Mot `protein` / `protéine`** — présent ou absent, c'est pareil
   (`histidine kinase` ≡ `histidine protein kinase`).
4. **Article initial `The`** — `The Kinase` ≡ `Kinase` ; `the` / `a` / `an` en tête
   sont ignorés.
5. **Nom complet + acronyme / alias explicite** — si le texte écrit
   `tau-tubulin kinase 1 (TTBK1)`, alors `tau-tubulin kinase 1`, `TTBK1` et
   `tau-tubulin kinase 1 (TTBK1)` sont **tous corrects**. Même chose avec plusieurs
   alias : `catalase (KatA, DR1998)` accepte `catalase`, `KatA` ou `DR1998`.
   Sont aussi acceptés les alias **explicitement introduits** par le texte :
   `also known as`, `also called`, `a.k.a.`, `other name`, `X is acceptable`,
   `formerly`. L'équivalence doit être **écrite dans le texte** (ou dans tes `notes`
   qui recopient le texte), jamais supposée par connaissance externe.
   Dans tous les cas, l'annotation garde le **premier terme** ; les alias vont dans
   `notes` et sont recensés dans `data/derived/name_aliases.csv` pour la comparaison.
   Si la référence contient `(…)`, la forme **sans la parenthèse** est aussi acceptée
   (c'est le premier terme) : `mRNA capping enzyme large subunit (E1)` ≡
   `mRNA capping enzyme large subunit` ≡ `E1`.
6. **Fusion de protéines** — l'annotation contient **toute la fusion** ; les séparateurs
   `,` / `and` / `And` / `AND` / `-` / `/` sont équivalents et **tous les composants
   sont requis**. Ex. `TNNI3K and FPGT` ≡ `TNNI3K, FPGT` ≡ `TNNI3K-FPGT` ;
   `TNNI3K` seul est **incorrect**. L'ordre des composants n'est pas pénalisé.
7. **Nom hypothétique** — si le nom est seulement **proposé** (`may be`, `might be`,
   `could be`, `appears to be`, `suggests`, `possibly`, `likely`, `we hypothesize`),
   il n'y a **pas de nom** : `nom_present = non`, `nom_enzyme_ref = non trouvé`.
   Exception : `putative X` est traité comme le nom `X` (usage standard), à mentionner
   dans `notes`.

### 6.2 Ce que tu écris dans la feuille

- S'il existe **plusieurs formes équivalentes** dans le texte, écris la **première
  rencontrée** (en général le nom complet) et mets les autres dans `notes`.
  Ex. `tau-tubulin kinase 1 (TTBK1)` → `nom_enzyme_ref = tau-tubulin kinase 1`,
  `notes = "Also TTBK1"`.
- Les alias ainsi notés sont recensés dans `data/derived/name_aliases.csv` (une ligne
  par alias) : c'est cette table qui sert à la comparaison, pas le texte libre de
  `notes`. La référence reste le **premier terme**.
- Pour une **fusion**, écris tous les composants, séparés comme dans le texte.

### 6.3 Différences non tolérées

- **Un mot manquant** : `kinase` seul n'est pas `histidine kinase` → **incorrect**
  (trop vague). Exceptions : `protein`/`protéine`, les articles en tête et les formes
  équivalentes du §6.1.
- Un seul composant d'une **fusion** → **incorrect**.
- Enzyme différent, nom inventé, simple classe enzymatique → **incorrect**.
- Synonymes et abréviations **non explicitement donnés dans le texte**, variantes
  d'orthographe → **pas acceptés automatiquement** : noter le cas dans `notes` pour
  décision humaine. Les alias explicitement introduits (`also known as`, parenthèses…)
  sont, eux, acceptés (voir §6.1.5).

### 6.4 Normalisation appliquée

minuscules → suppression des articles en tête → tirets remplacés par des espaces →
suppression des jetons `protein`/`protéine` → comparaison des mots restants. Pour une
fusion : comparaison de l'**ensemble** des composants, quel que soit l'ordre. Pour un
alias : le nom extrait est comparé à la **référence + les alias de
`name_aliases.csv`** ; toute autre forme reste incorrecte.

## 7. Synonymes

**Aucune liste de synonymes n'est appliquée automatiquement.** C'est une décision
explicite : deux noms différents qui désignent le même enzyme (par ex.
`endoglucanase` / `cellulase`) sont **signalés** dans `notes`, pas acceptés d'office.
Seule exception : les **alias explicitement donnés par le texte** (parenthèses,
`also known as`, `also called`, `a.k.a.`, `other name`, `X is acceptable`, `formerly`),
recensés dans `data/derived/name_aliases.csv` (§6.1.5) : ils sont acceptés parce que
c'est le texte lui-même qui établit l'équivalence. La référence garde le **premier
terme**.

Si tu veux plus tard une liste blanche de synonymes, elle devra être ajoutée ici,
versionnée, et appliquée de façon identique à tous les cas.

## 8. `type_preuve` — définition stricte

Une **preuve** est un passage qui **relie explicitement un fait sur la séquence à la
conclusion enzyme/EC**. Ce n'est ni un titre de section, ni une simple affirmation.

### 8.1 Comment la reconnaître : 3 questions

| Question | Si « non » |
|---|---|
| 1. Est-ce un **fait sur cette séquence** ? (identité, domaine, motif, résidu, annotation, caractéristique) | ce n'est pas une preuve |
| 2. Ce fait est-il **utilisé pour soutenir** l'identité de l'enzyme ou l'EC ? | ce n'est pas une preuve |
| 3. Est-ce **spécifique à cette séquence** (et non une définition générale) ? | ce n'est pas une preuve |

**Preuve = oui aux 3 questions.**

Les indices de la question 2 sont des **verbes ou connecteurs** :

- *shows*, *reveals*, *indicates*, *confirms*, *demonstrates* ;
- *is consistent with*, *characteristic of*, *which classifies it as* ;
- *identified as*, *annotated as*, *matches*, *therefore*, *based on*.

### 8.2 Les six types (français → anglais)

| Code CSV | Terme anglais | Ce que ça couvre |
|---|---|---|
| `alignement` | **alignment** / BLAST identity / sequence identity | comparaison de séquence, identité, BLAST |
| `domaine` | **domain** | domaines, architecture protéique, InterPro/Pfam |
| `motif` | **motif** | motif court, signature, séquence conservée |
| `site_actif` | **active site** | résidus catalytiques, triade catalytique |
| `autre` | **other** (database annotation) | annotation de base de données, phylogénie, expérience |
| `aucune` | **none** | aucune preuve au sens strict |

> **Ce sont des indices, pas des mots-clés obligatoires.** « 100 % identity with PDB
> 4ODP » est une preuve `alignement` même si le mot *BLAST* n'apparaît pas ;
> « catalytic triad » est `site_actif` même sans les mots *active site*.

#### Motif ou site actif ?

Les deux catégories **se recouvrent** : un motif catalytique (triade catalytique,
C-X2-C, signature d'enzyme) peut être décrit comme un `motif` ou comme un `site_actif`.
L'annotatrice a signalé avoir **hésité entre les deux dans les deux sens**.

Règle de départage :

- `site_actif` si le texte parle de **résidus catalytiques**, de **triade catalytique**,
  de **mécanisme** ou de résidus directement impliqués dans la catalyse ;
- `motif` si le texte parle de **motif**, de **signature** ou de **séquence conservée**
  sans rôle catalytique explicitement attribué ;
- en cas de doute, retenir le **terme dominant du passage** et noter l'autre dans
  `notes` (ex. « motif ; site actif possible »).

Cette frontière étant instable, `plan.md` prévoit une **analyse de sensibilité** qui
fusionne `motif` et `site_actif` ; si les conclusions changent, le résultat est déclaré
fragile.

### 8.3 Ce qui n'est **pas** une preuve

- une **définition générale** (« Hydrolases are enzymes that… ») ;
- une **répétition de la réponse** (« the EC number is 5.2.1.8 ») ;
- une **description fonctionnelle non reliée** à la classification
  (« cleaves the amide bond… ») ;
- des **statistiques de composition** non reliées à la conclusion
  (« 95 amino acids », « high aromatic content ») ;
- une **spéculation** (« suggests it may be… ») non rattachée à une conclusion
  enzyme/EC.

### 8.4 Plusieurs preuves : laquelle retenir ?

- Retenir la **première citée dans l'ordre de lecture** (paragraphes puis phrases).
- Noter toutes les autres dans `notes`, avec leur catégorie.
- Si une même phrase contient plusieurs types, retenir le **premier type nommé** et
  noter les autres.

### 8.5 Cohérence `preuve_presente` / `type_preuve_ref`

- `preuve_presente = oui` ⟺ `type_preuve_ref` ≠ `aucune`.
- `preuve_presente = non` ⟺ `type_preuve_ref = aucune`.
- `aucune` = le texte est complet et ne contient aucune preuve au sens strict.
  (On n'utilise **pas** `non trouvé` côté annotation : le texte est toujours lisible.)

### 8.6 Exemples réels

**row_id 10** — quatre preuves, dans l'ordre :

| Ordre | Passage | Type |
|---|---|---|
| 1 | BLAST, 100 % identité PDB 4ODP | `alignement` ← retenu |
| 2 | UniProt, plusieurs entrées | `autre` |
| 3 | Enzyme Commission Classification | `autre` |
| 4 | Functional Description | `autre` |

→ `preuve_presente = oui`, `type_preuve_ref = alignement`,
`notes = "UniProt ; EC classification ; functional description"`.

**row_id 14** — pas de preuve au sens strict : les observations (« 95 amino acids »,
« aromatic residues », « no glycosylation motifs ») ne sont pas reliées à EC 3.5.1.28,
et la description fonctionnelle n'est pas présentée comme justification.

→ `preuve_presente = non`, `type_preuve_ref = aucune`,
`notes = "observations de composition non reliées à l'EC ; description fonctionnelle non présentée comme preuve"`。

## 9. Cas particuliers

- **Multi-label** : le texte peut décrire plusieurs enzymes. Annoter le nom principal
  (celui qui correspond à la première fonction décrite) et le signaler dans `notes`.
- **« non trouvé »** : à utiliser quand le fait n'est pas écrit. Ne pas déduire.
- **Texte qui nomme seulement la classe** (`hydrolase`, `transferase`…) : ce n'est
  **pas** un nom d'enzyme → `nom_present = non`.
- **Deux noms équivalents dans le texte** : garder le **premier terme** (souvent le nom
  complet) et noter l'autre dans `notes` (voir §6.1 et §6.2).
- **Alias explicite** : `nom complet (ACRONYME)`, `also known as X`, `X is acceptable` →
  le premier terme est la référence, mais l'alias seul est **accepté** comme réponse du
  modèle (voir §6.1.5).
- **Fusion** : écrire **tous** les composants (séparateurs équivalents, ordre libre) ;
  un seul composant ne suffit pas (voir §6.1).
- **Nom hypothétique** : `may be`, `appears to be`, `suggests`… → **pas de nom**
  (`nom_present = non`, `nom_enzyme_ref = non trouvé`), même si le texte propose une
  classe (voir §6.1).
- **Nom descriptif** (`cellulose-binding domain of Endoglucanase C`) : accepté si c'est
  la forme écrite dans le texte, mais à signaler dans `notes` — la comparaison
  automatique peut être plus stricte que nécessaire.
- **Nom tronqué ou faute de frappe** : ne pas corriger en silence ; signaler dans
  `notes` et vérifier dans le texte. Les corrections validées par l'annotatrice sont
  appliquées via `data/derived/manual_annotation_corrections.csv` (jamais à la main
  dans la feuille).

## 10. Ce qu'on ne fait pas

- Pas de connaissances externes.
- Pas de correction orthographique du texte.
- Pas de suppression de ligne : un cas difficile se documente dans `notes`.

## 11. Limites de l'annotation (déclarées)

- **Une seule annotatrice.** La vérité terrain est subjective : pas de second
  annotateur, donc pas de coefficient d'accord (kappa). Ce biais est **accepté** pour
  tester les règles du projet, mais il interdit de présenter `nom_enzyme` et
  `type_preuve` comme une vérité objective.
- **Vérification externe possible.** L'annotatrice a parfois vérifié des cas avec un
  modèle externe (Claude). L'indépendance de la vérité terrain n'est donc pas totale
  pour ces cas, et il n'est pas possible de savoir lesquels. Les résultats sur ces deux
  colonnes sont **exploratoires**.
- **Frontière `motif` / `site_actif` instable** → analyse de sensibilité fusionnée.
- **Noms descriptifs, tronqués ou ambigus** → signalés par
  `07_import_annotations.py` dans `results/07_annotation_audit.csv`. Les corrections
  validées par l'annotatrice sont appliquées via
  `data/derived/manual_annotation_corrections.csv` ; les alias explicites sont dans
  `data/derived/name_aliases.csv`. Toute nouvelle incohérence doit être tranchée avant
  l'analyse.
- **Aucune généralisation** au-delà des 40 textes annotés sans réserve explicite.
