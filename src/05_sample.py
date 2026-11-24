"""05_sample.py — tirage de l'échantillon stratifié pour l'annotation manuelle.

Strates :
  - tous les enregistrements SANS code EC explicite (le code exact du label
    n'apparaît pas comme sous-chaîne dans `solution`) ;
  - 23 enregistrements tirés parmi ceux AVEC code EC explicite.

Six row_id déjà annotés (ou à conserver) sont forcés dans l'échantillon :
2, 5, 8, 9, 10, 12. Les valeurs déjà présentes dans la feuille existante sont
conservées telles quelles.

Sorties :
  - data/derived/manual_annotation.csv : feuille à remplir à la main
    (texte + colonnes vides ; aucune info dérivée du label n'y figure).
  - results/05_sample.csv : composition de l'échantillon.

Aucune écriture dans data/raw/.
"""

from __future__ import annotations

import csv
import json
import random
from pathlib import Path

RAW = Path("data/raw/FunctionEC_212.json")
DERIVED = Path("data/derived")
RESULTS = Path("results")
ANNOTATION = DERIVED / "manual_annotation.csv"

SEED = 42
N_WITH_CODE = 23
REQUIRED_IDS = {2, 5, 8, 9, 10, 12}
FILL_COLUMNS = [
    "nom_enzyme_ref",
    "nom_present",
    "type_preuve_ref",
    "preuve_presente",
    "notes",
]


def has_explicit_code(record: dict) -> bool:
    """Le code EC exact du label apparaît-il comme sous-chaîne dans solution ?"""
    codes = [c[2:] for c in record["label"].split(",")]  # retire le préfixe "EC"
    return any(code in record["solution"] for code in codes)


def load_existing_annotations() -> dict[str, dict[str, str]]:
    """Valeurs déjà saisies, pour ne pas écraser le travail de l'utilisatrice."""
    if not ANNOTATION.exists():
        return {}
    with ANNOTATION.open(encoding="utf-8-sig", newline="") as f:
        return {row["row_id"]: row for row in csv.DictReader(f)}


def main() -> None:
    data = json.loads(RAW.read_text(encoding="utf-8"))
    print(f"Enregistrements chargés : {len(data)}")

    with_code: list[tuple[int, dict]] = []
    without_code: list[tuple[int, dict]] = []
    for row_id, record in enumerate(data, start=1):
        if has_explicit_code(record):
            with_code.append((row_id, record))
        else:
            without_code.append((row_id, record))

    print(f"  avec code EC explicite : {len(with_code)}")
    print(f"  sans code EC explicite : {len(without_code)} (tous conservés)")

    required_with = [(rid, rec) for rid, rec in with_code if rid in REQUIRED_IDS]
    required_without = [(rid, rec) for rid, rec in without_code if rid in REQUIRED_IDS]
    print(f"  row_id forcés dans la strate avec code : {sorted(r for r, _ in required_with)}")
    print(f"  row_id forcés dans la strate sans code : {sorted(r for r, _ in required_without)}")
    missing_required = REQUIRED_IDS - {rid for rid, _ in required_with + required_without}
    if missing_required:
        raise ValueError(f"row_id introuvables dans le dataset : {sorted(missing_required)}")

    slots = N_WITH_CODE - len(required_with)
    if slots < 0:
        raise ValueError(
            f"Trop de row_id forcés ({len(required_with)}) pour {N_WITH_CODE} places"
        )
    remaining = [(rid, rec) for rid, rec in with_code if rid not in REQUIRED_IDS]
    rng = random.Random(SEED)
    sampled_with = required_with + rng.sample(remaining, slots)

    sample = sorted(without_code + sampled_with, key=lambda x: x[0])
    print(
        f"Tirage (graine={SEED}) : {len(without_code)} sans code + "
        f"{len(sampled_with)} avec code ({len(required_with)} forcés + {slots} tirés)"
    )
    print(f"Échantillon final : {len(sample)} textes")

    existing = load_existing_annotations()
    kept = sum(1 for rid, _ in sample if rid in existing and any(existing[rid].get(c, "") for c in FILL_COLUMNS))
    print(f"Lignes déjà remplies conservées : {kept}")

    DERIVED.mkdir(parents=True, exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)

    with ANNOTATION.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["row_id", "solution", *FILL_COLUMNS])
        for row_id, record in sample:
            old = existing.get(str(row_id), {})
            writer.writerow(
                [row_id, record["solution"], *[old.get(c, "") for c in FILL_COLUMNS]]
            )
    print(f"Feuille d'annotation écrite : {ANNOTATION}")

    without_ids = {row_id for row_id, _ in without_code}
    with (RESULTS / "05_sample.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["row_id", "stratum", "multi_label"])
        for row_id, record in sample:
            stratum = "sans_code" if row_id in without_ids else "avec_code"
            writer.writerow([row_id, stratum, int("," in record["label"])])
    print(f"Composition écrite : {RESULTS / '05_sample.csv'}")


if __name__ == "__main__":
    main()
