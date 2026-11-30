"""10d_apply_aliases.py — applique les alias validés par l'annotatrice.

Contexte
--------
`10b_alias_candidates.py` **propose** des alias extraits des `notes` ; il n'écrit rien.
Ce script applique les verdicts **validés le 2026-11-24** et ajoute les alias retenus à
`data/derived/name_aliases.csv`.

Décisions intégrées (validées par l'annotatrice)
------------------------------------------------
- tous les candidats `accepter` du lot 160 sont retenus ;
- les 4 candidats `à trancher` sont tranchés : `RNA polymerase subunit beta` (row 83) et
  `HIS6` (row 166) **acceptés** ; `xylanase` (row 22) et `glycoside hydrolase family 10`
  (row 168) **rejetés** ;
- contrôle du lot 40 : `Acid phosphatase 1` (row 64) **accepté** ;
- row 35 : la note contient une faute de frappe (« known asenolpyruvyl transferase ») ;
  l'alias retenu est `asenolpyruvyl`, comme demandé ;
- les candidats `rejeter`, `ignorer`, `contrôle_lot40` et `déjà_recensé` ne sont **pas**
  ajoutés (le dernier est déjà présent).

Propriétés
----------
- **idempotent** : un alias déjà présent (même `row_id`, même forme normalisée) n'est pas
  ajouté deux fois ; relancer le script ne change rien.
- les 46 alias du lot 40 sont **conservés tels quels** (aucune réécriture de `source`).
- trace complète des décisions : `results/10d_alias_decisions.csv`.

Aucune écriture dans `data/raw/`. Aucun appel de modèle.
"""

from __future__ import annotations

import csv
import re
from pathlib import Path

CANDIDATES = Path("results/10b_alias_candidates.csv")
ALIASES = Path("data/derived/name_aliases.csv")
OUT_DECISIONS = Path("results/10d_alias_decisions.csv")

# (row_id, alias candidat) -> (décision, alias retenu, source)
OVERRIDES: dict[tuple[int, str], tuple[str, str, str]] = {
    (83, "RNA polymerase subunit beta"): ("accepter", "RNA polymerase subunit beta", "notes"),
    (166, "HIS6 in yeas"): ("accepter", "HIS6", "notes (mention d'organisme retirée)"),
    (22, "xylanase"): ("rejeter", "", "trop vague : ne dit pas endo-1,4-beta"),
    (168, "glycoside hydrolase family 10"): ("rejeter", "", "désigne une famille"),
    (64, "Acid phosphatase 1"): ("accepter", "Acid phosphatase 1", "notes"),
    (35, "known asenolpyruvyl transferase"): (
        "accepter",
        "asenolpyruvyl",
        "notes (faute de frappe « known asenolpyruvyl »)",
    ),
}
# Candidats du lot 40 marqués `contrôle_lot40` : acceptés seulement s'ils sont listés
# explicitement ci-dessus.
ACCEPT_ONLY_OVERRIDES_FOR_BATCH_40 = True


def norm(text: str) -> str:
    text = text.lower().replace("*", "").replace("_", " ")
    return " ".join(re.sub(r"[^a-z0-9]+", " ", text).split())


def main() -> None:
    with CANDIDATES.open(encoding="utf-8") as f:
        candidates = list(csv.DictReader(f))
    with ALIASES.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != ["row_id", "alias", "source"]:
            raise ValueError(f"En-tête inattendu dans {ALIASES} : {reader.fieldnames}")
        existing = list(reader)
    n_before = len(existing)
    print(f"Alias existants : {n_before}")

    present = {(int(r["row_id"]), norm(r["alias"])) for r in existing}
    decisions: list[dict[str, object]] = []
    added: list[dict[str, str]] = []

    for row in candidates:
        row_id = int(row["row_id"])
        alias = row["alias_propose"]
        verdict = row["verdict"]
        key = (row_id, alias)
        if key in OVERRIDES:
            decision, kept, source = OVERRIDES[key]
        elif verdict == "accepter":
            decision, kept, source = "accepter", alias, "notes"
        elif verdict == "déjà_recensé":
            decision, kept, source = "déjà présent", alias, row["raison"]
        elif verdict == "contrôle_lot40" and ACCEPT_ONLY_OVERRIDES_FOR_BATCH_40:
            decision, kept, source = "non retenu (contrôle lot 40, non demandé)", "", row["raison"]
        else:
            decision, kept, source = "rejeter", "", row["raison"]

        decisions.append(
            {
                "row_id": row_id,
                "batch": row["batch"],
                "alias_candidat": alias,
                "decision": decision,
                "alias_retenu": kept,
                "source": source,
            }
        )
        if decision == "accepter" and kept:
            if (row_id, norm(kept)) in present:
                continue
            present.add((row_id, norm(kept)))
            added.append({"row_id": str(row_id), "alias": kept, "source": source})

    merged = sorted(
        existing + added, key=lambda r: (int(r["row_id"]), norm(r["alias"]))
    )
    with ALIASES.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=["row_id", "alias", "source"])
        writer.writeheader()
        writer.writerows(merged)

    with OUT_DECISIONS.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(decisions[0].keys()))
        writer.writeheader()
        writer.writerows(decisions)

    print(f"Alias ajoutés   : {len(added)}")
    print(f"Alias après     : {len(merged)} sur {len({int(r['row_id']) for r in merged})} ligne(s)")
    print(f"Décisions       : {OUT_DECISIONS}")
    print()
    print("Ajoutés :")
    for r in added:
        print(f"  row {int(r['row_id']):>3} : {r['alias']!r} ({r['source']})")
    rejected = [d for d in decisions if d["decision"] in ("rejeter", "non retenu (contrôle lot 40, non demandé)")]
    print("\nNon retenus :")
    for d in rejected:
        print(f"  row {d['row_id']:>3} : {d['alias_candidat']!r} — {d['source']}")
    print("\nname_aliases.csv mis à jour ; data/raw/ non modifié ; aucun appel de modèle.")


if __name__ == "__main__":
    main()
