"""10b_alias_candidates.py — extrait les alias de noms d'enzymes des `notes`.

Pourquoi
--------
Le lot 40 a ses alias recensés à la main (`data/derived/name_aliases.csv`, 46 alias sur
30 lignes). Le lot 160 a une cinquantaine de lignes dont les `notes` donnent un alias
explicite (« also known as… », « also name ok… ») qui n'est **pas** recensé : en l'état,
une réponse du modèle donnant l'alias exact serait comptée fausse, ce qui **sous-estime**
l'exactitude des noms.

Ce script ne décide rien : il **propose**. Il écrit les candidats avec un verdict
proposé et une raison, et n'écrit **jamais** dans `name_aliases.csv`.
L'annotatrice valide la colonne `verdict` ; l'application se fera ensuite, à part.

Règles de proposition (dérivées de `plan.md`, « Règle de comparaison des noms »)
-------------------------------------------------------------------------------
- Un alias n'est accepté que s'il est **explicitement introduit** par le texte ou les
  `notes` (« also known as », « also called », « also name ok », « a.k.a. », « formerly »…).
- Une formulation **spéculative** (« could be », « may be », « might be ») sur l'identité
  de l'enzyme n'est pas un alias (`plan.md`, règle des noms, point 7) → *rejeter*.
  Exception : « name could be X » porte sur le **nom**, pas sur l'identité → *accepter*.
- Ligne sans nom (`nom_present = non`) : aucun alias n'est possible → *rejeter*.
- Un **nom d'espèce** (« Pectobacterium chrysanthemi ») n'est pas un alias → *rejeter*.
- Un **commentaire d'annotation** (« but I was not sure », guillemets français) → *rejeter*.
- Un segment **tronqué** (parenthèse ou gras non fermé) → *à trancher*.
- Alias **identique** à la référence → *ignorer*.
- Alias **plus complet** que la référence → *accepter* ; alias **plus vague** (sous-chaîne,
  « nom trop vague » du `plan.md`) → *à trancher*.
- Alias qui désigne une **famille/superfamille** → *à trancher*.

Entrées / sorties
-----------------
- lit `results/10_annotation_audit.csv` (produit par `10_merge_annotations.py`) ;
- lit `data/derived/name_aliases.csv` pour ne pas reproposer l'existant ;
- écrit `results/10b_alias_candidates.csv` et `results/10b_alias_counts.csv`.

Aucune écriture dans `data/raw/` ni dans `name_aliases.csv`. Aucun appel de modèle.
"""

from __future__ import annotations

import csv
import re
from collections import Counter
from pathlib import Path

AUDIT = Path("results/10_annotation_audit.csv")
ALIASES = Path("data/derived/name_aliases.csv")
OUT_CANDIDATES = Path("results/10b_alias_candidates.csv")
OUT_COUNTS = Path("results/10b_alias_counts.csv")

# Introduiteurs, du plus long au plus court (l'alternance suit cet ordre).
INTRODUCERS: list[tuple[str, str]] = [
    (r"also\s+name\s+could\s+be", "explicite"),
    (r"name\s+could\s+be", "explicite"),
    (r"name\s+can\s+also\s+be", "explicite"),
    (r"also\s+know(?:n)?\s+as", "explicite"),
    (r"also\s+known\s+as", "explicite"),
    (r"also\s+called", "explicite"),
    (r"also\s+named", "explicite"),
    (r"also\s+ok\s+name", "explicite"),
    (r"also\s+name\s+ok", "explicite"),
    (r"ok\s+name", "explicite"),
    (r"other\s+name", "explicite"),
    (r"complete\s+name\s+with", "explicite"),
    (r"full\s+name", "explicite"),
    (r"a\.?k\.?a\.?", "explicite"),
    (r"formerly", "explicite"),
    (r"could\s+also\s+be", "speculatif"),
    (r"could\s+be", "speculatif"),
    (r"may\s+be", "speculatif"),
    (r"might\s+be", "speculatif"),
    (r"also\s+be", "speculatif"),
    (r"also\s+name", "explicite"),
    (r"also", "explicite"),
]

ORGANISMS = [
    "yeast", "e. coli", "escherichia", "bacillus", "human", "mouse", "drosophila",
    "arabidopsis", "plant", "bacteria", "bacterium", "virus", "chlorella", "chlamydia",
]
GENUS = [
    "pectobacterium", "bacillus", "escherichia", "saccharomyces", "homo", "mus",
    "arabidopsis", "drosophila", "chlamydia", "thermus", "pyrococcus", "chlorella",
    "erwinia", "dickeya", "yersinia", "streptomyces", "lactococcus", "sulfolobus",
]
META = ("«", "»", "not sure", "pas sûre", "je ne suis pas")
PARASITE_PREFIX = ("just ", "only ", "the ", "or ")
SUFFIX_NOISE = (" is acceptable", " acceptable", " is ok", " ok")
FAMILY = re.compile(r"\b(family|superfamily)\b")


def norm(text: str) -> str:
    text = text.lower().replace("*", "").replace("_", " ")
    return " ".join(re.sub(r"[^a-z0-9]+", " ", text).split())


def build_pattern() -> re.Pattern[str]:
    alternation = "|".join(f"(?:{p})" for p, _ in INTRODUCERS)
    return re.compile(rf"\b({alternation})\b", re.IGNORECASE)


PATTERN = build_pattern()


def introducer_kind(matched: str) -> str:
    for pattern, kind in INTRODUCERS:
        if re.fullmatch(pattern, matched, re.IGNORECASE):
            return kind
    raise ValueError(f"introduiteur non reconnu : {matched!r}")


def segments(notes: str) -> list[tuple[str, str, str]]:
    """Découpe les notes en (introduiteur, nature, segment) après chaque introduiteur."""
    hits = list(PATTERN.finditer(notes))
    out: list[tuple[str, str, str]] = []
    for i, hit in enumerate(hits):
        end = hits[i + 1].start() if i + 1 < len(hits) else len(notes)
        body = notes[hit.end() : end]
        # On s'arrête à la fin de la phrase : la suite ne concerne pas le nom.
        body = re.split(r"[.;]\s|\.$", body, maxsplit=1)[0]
        out.append((hit.group(1), introducer_kind(hit.group(1)), body.strip(" ,:;-")))
    return out


SEPARATORS = (", ", " or ", " and ", "/", ";")


def split_aliases(body: str) -> list[str]:
    """Découpe en alias sans couper à l'intérieur d'une parenthèse (« 1,4-beta… »)."""
    body = body.replace("**", "").strip()
    if body.startswith("(") and body.endswith(")"):
        body = body[1:-1]
    parts: list[str] = []
    depth = 0
    current = ""
    i = 0
    while i < len(body):
        char = body[i]
        if char == "(":
            depth += 1
        elif char == ")":
            depth = max(0, depth - 1)
        if depth == 0:
            matched = next((s for s in SEPARATORS if body.startswith(s, i)), None)
            if matched:
                parts.append(current)
                current = ""
                i += len(matched)
                continue
        current += char
        i += 1
    parts.append(current)

    cleaned: list[str] = []
    for part in parts:
        part = part.strip().strip("*.,;:").strip()
        for prefix in PARASITE_PREFIX:
            if part.lower().startswith(prefix):
                part = part[len(prefix) :].strip()
        for suffix in SUFFIX_NOISE:
            if part.lower().endswith(suffix):
                part = part[: -len(suffix)].strip()
        part = re.sub(r"\s{2,}", " ", part)
        if part:
            cleaned.append(part)
    return cleaned


def outside_parentheses(text: str) -> str:
    return re.sub(r"\([^)]*\)", " ", text)


def with_parenthetical_variants(alias: str) -> list[str]:
    """« SHIP1 (SH2 domain-containing…) » donne aussi « SHIP1 » et le contenu.

    Le `plan.md` accepte la forme sans parenthèses quand la référence contient `(…)` ;
    on applique la même logique aux alias, pour ne pas pénaliser une réponse qui donne
    l'acronyme seul ou le nom long seul.
    """
    variants = [alias]
    if "(" in alias and ")" in alias:
        head = alias.split("(", 1)[0].strip(" ,;-")
        inner = alias.split("(", 1)[1].rsplit(")", 1)[0].strip(" ,;-")
        for extra in (head, inner):
            if extra and norm(extra) != norm(alias):
                variants.append(extra)
    return variants


def verdict(alias: str, reference: str, kind: str, has_name: bool) -> tuple[str, str]:
    key = norm(alias)
    ref = norm(reference)

    if not key:
        return "ignorer", "segment vide"
    if any(marker in alias.lower() for marker in META):
        return "rejeter", "commentaire d'annotation (doute), pas un alias"
    if kind == "speculatif":
        return "rejeter", "spéculation sur l'identité de l'enzyme (plan.md, règle des noms, point 7)"
    if not has_name:
        return "rejeter", "aucun nom retenu pour cette ligne (nom hypothétique ou absent)"
    if alias.count("(") != alias.count(")") or alias.count("*") % 2 == 1:
        return "a_trancher", "segment tronqué (parenthèse ou gras non fermé)"
    first, _, rest = alias.partition(" ")
    if first.lower() in GENUS and rest and rest.split()[0].islower():
        return "rejeter", "binôme latin : nom d'espèce, pas un alias de l'enzyme"
    if any(o in key for o in ORGANISMS) or re.search(r"\bin\b", key):
        return "a_trancher", "qualifié par un organisme : à vérifier"
    if key == ref:
        return "ignorer", "identique à la référence"
    if ref and ref in key:
        return "accepter", "alias explicitement introduit, plus complet que la référence"
    if ref and key in ref:
        return "a_trancher", "plus vague que la référence (nom potentiellement trop vague)"
    if FAMILY.search(outside_parentheses(key)):
        return "a_trancher", "désigne une famille ou une superfamille, pas un nom d'enzyme"
    if len(key) == 1 or key.isdigit():
        return "a_trancher", "trop court pour être un nom"
    return "accepter", "alias explicitement introduit, non spéculatif, non spécifique d'une espèce"


def main() -> None:
    with AUDIT.open(encoding="utf-8") as f:
        audit = list(csv.DictReader(f))
    existing: dict[int, set[str]] = {}
    if ALIASES.exists():
        with ALIASES.open(encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                existing.setdefault(int(row["row_id"]), set()).add(norm(row["alias"]))

    rows: list[dict[str, object]] = []
    for record in audit:
        notes = record["notes"]
        if not notes:
            continue
        row_id = int(record["row_id"])
        reference = record["nom_enzyme_ref"]
        has_name = record["nom_present"] == "oui"
        seen_here: set[str] = set()
        for introducer, kind, body in segments(notes):
            for alias in split_aliases(body):
                for variant in with_parenthetical_variants(alias):
                    key = norm(variant)
                    if not key or key in seen_here:
                        continue
                    seen_here.add(key)
                    if key in existing.get(row_id, set()):
                        v, raison = "déjà_recensé", "déjà dans name_aliases.csv"
                    else:
                        v, raison = verdict(variant, reference, kind, has_name)
                        if record["batch"] == "40" and v != "rejeter":
                            # Le lot 40 est le contrôle : ses alias ont été recensés à la
                            # main. Un candidat non retrouvé y est un artefact de découpage,
                            # pas une demande de validation.
                            v = "contrôle_lot40"
                            raison = (
                                "lot 40 déjà recensé à la main : candidat non retrouvé "
                                "(artefact de découpage ou alias manquant)"
                            )
                    rows.append(
                        {
                            "row_id": row_id,
                            "batch": record["batch"],
                            "nom_enzyme_ref": reference,
                            "introduiteur": introducer,
                            "alias_propose": variant,
                            "verdict": v,
                            "raison": raison,
                            "notes": notes,
                        }
                    )

    if not rows:
        raise ValueError("aucun candidat : vérifier results/10_annotation_audit.csv")

    with OUT_CANDIDATES.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    counts: list[dict[str, object]] = []
    for field in ("verdict", "batch"):
        for value, n in sorted(Counter(str(r[field]) for r in rows).items()):
            counts.append({"variable": field, "value": value, "n": n})
    for value, n in sorted(
        Counter(f"{r['batch']}/{r['verdict']}" for r in rows).items()
    ):
        counts.append({"variable": "batch_verdict", "value": value, "n": n})
    with OUT_COUNTS.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["variable", "value", "n"])
        writer.writeheader()
        writer.writerows(counts)

    print(f"Candidats écrits : {OUT_CANDIDATES} ({len(rows)} lignes)")
    print(f"Comptages : {OUT_COUNTS}")
    print()
    for value, n in sorted(Counter(str(r["verdict"]) for r in rows).items()):
        print(f"  {value:<15} {n}")
    n_rows = len({r["row_id"] for r in rows})
    print(f"  lignes concernées : {n_rows}")
    print()
    print("À TRANCHER :")
    for r in rows:
        if r["verdict"] == "a_trancher":
            print(f"  row {r['row_id']:>3} ({r['batch']}) : {r['alias_propose']!r} — {r['raison']}")
    print()
    print("REJETÉS :")
    for r in rows:
        if r["verdict"] == "rejeter":
            print(f"  row {r['row_id']:>3} ({r['batch']}) : {r['alias_propose']!r} — {r['raison']}")
    print("\nname_aliases.csv non modifié ; aucun appel de modèle.")


if __name__ == "__main__":
    main()
