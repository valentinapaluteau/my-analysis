"""08_sample_160.py — tirage des 160 textes supplémentaires pour atteindre 200.

Contexte : le brief (page 3) demande **200 items annotés à la main** avant de voir
une sortie de modèle. L'échantillon initial (`05_sample.py`) en contient 40 :
17 sans code EC explicite + 23 avec code.

Composition visée : 200 = 17 + 183
  - les 17 « sans code » sont déjà tous annotés (la strate est épuisée) ;
  - la strate « avec code » compte 195 enregistrements, dont 23 déjà annotés ;
  - on tire donc **160** des **172** restants (graine 42) ; 12 restent hors échantillon.

Sorties :
  - data/derived/manual_annotation_160.csv : feuille à remplir (texte + colonnes vides,
    aucune information dérivée du label).
  - results/08_sample_160.csv : composition du complément (row_id, strate, multi_label).

Aucune écriture dans data/raw/. Aucun label affiché dans la feuille.
"""

from __future__ import annotations

import csv
import json
import random
from pathlib import Path

RAW = Path("data/raw/FunctionEC_212.json")
DERIVED = Path("data/derived")
RESULTS = Path("results")
PREVIOUS_SAMPLE = RESULTS / "05_sample.csv"
SHEET = DERIVED / "manual_annotation_160.csv"
COMPOSITION = RESULTS / "08_sample_160.csv"

SEED = 42
N_NEW = 160
TARGET_TOTAL = 200
FILL_COLUMNS = [
    "nom_enzyme_ref",
    "nom_present",
    "type_preuve_ref",
    "preuve_presente",
    "notes",
]


def has_explicit_code(record: dict) -> bool:
    """Le code EC exact du label apparaît-il comme sous-chaîne dans solution ?

    Même règle que `05_sample.py`, pour que les deux tirages soient comparables.
    """
    codes = [c[2:] for c in record["label"].split(",")]  # retire le préfixe "EC"
    return any(code in record["solution"] for code in codes)


def main() -> None:
    data = json.loads(RAW.read_text(encoding="utf-8"))
    print(f"Enregistrements chargés : {len(data)}")

    with_code: list[int] = []
    without_code: list[int] = []
    for row_id, record in enumerate(data, start=1):
        (with_code if has_explicit_code(record) else without_code).append(row_id)

    print(f"  avec code EC explicite : {len(with_code)}")
    print(f"  sans code EC explicite : {len(without_code)}")

    if not PREVIOUS_SAMPLE.exists():
        raise FileNotFoundError(
            f"{PREVIOUS_SAMPLE} absent : lancer d'abord src/05_sample.py"
        )
    with PREVIOUS_SAMPLE.open(encoding="utf-8-sig", newline="") as f:
        previous = list(csv.DictReader(f))
    previous_ids = {int(r["row_id"]) for r in previous}
    print(f"Échantillon déjà annoté : {len(previous_ids)} textes")

    already_without = previous_ids & set(without_code)
    already_with = previous_ids & set(with_code)
    print(f"  dont {len(already_without)} sans code et {len(already_with)} avec code")

    # La strate « sans code » est entièrement consommée : aucun texte ne peut
    # être ajouté là. Tout le complément vient donc de la strate « avec code ».
    remaining_without = [r for r in without_code if r not in previous_ids]
    print(f"  restants sans code : {len(remaining_without)} (strate épuisée)")

    candidates = sorted(r for r in with_code if r not in previous_ids)
    print(f"  candidats avec code (hors déjà annotés) : {len(candidates)}")

    if N_NEW > len(candidates):
        raise ValueError(
            f"Impossible de tirer {N_NEW} textes : seulement {len(candidates)} candidats"
        )

    rng = random.Random(SEED)
    drawn = sorted(rng.sample(candidates, N_NEW))
    print(f"Tirage (graine={SEED}) : {N_NEW} textes parmi {len(candidates)}")

    overlap = set(drawn) & previous_ids
    if overlap:
        raise ValueError(f"Chevauchement avec l'échantillon existant : {sorted(overlap)}")

    total = len(previous_ids) + len(drawn)
    print(f"Total annoté après fusion : {total} (cible {TARGET_TOTAL})")
    if total != TARGET_TOTAL:
        raise ValueError(f"Total {total} ≠ cible {TARGET_TOTAL}")
    excluded = len(candidates) - N_NEW
    print(f"Textes avec code laissés hors échantillon : {excluded}")

    DERIVED.mkdir(parents=True, exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)

    with SHEET.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["row_id", "solution", *FILL_COLUMNS])
        for row_id in drawn:
            writer.writerow([row_id, data[row_id - 1]["solution"], *[""] * len(FILL_COLUMNS)])
    print(f"Feuille d'annotation écrite : {SHEET} ({len(drawn)} lignes)")

    with COMPOSITION.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["row_id", "stratum", "multi_label", "batch"])
        for row_id in drawn:
            record = data[row_id - 1]
            writer.writerow(
                [row_id, "avec_code", int("," in record["label"]), "160"]
            )
    print(f"Composition écrite : {COMPOSITION}")
    print("Aucune écriture dans data/raw/.")


if __name__ == "__main__":
    main()
