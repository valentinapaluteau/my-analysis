"""01_load.py — load and validate the raw dataset.

Role
----
First step of the plan (`plan.md`, "Analyses prévues", point 1). The script **filters
nothing**: it checks that the file is the one we think it is, that the fields and the
types are as expected, and it **records** the counts that will be used later (strata,
multi-label, EC classes).

It reads `data/raw/FunctionEC_212.json` **read-only** and writes only
`results/01_overview.csv`.

What the script looks at in the `label`
---------------------------------------
Only **counts**: number of codes per record (multi-label), presence of the exact code in
`solution` (`code_explicite`), class = first digit. These counts are needed for the
reweighting described in `plan.md` and were already used by `05_sample.py`. **No
per-row variable derived from the `label` is written here**: the `label` must not be
able to reach the extraction.

The definition of `code_explicite` is **imported** from `05_sample.py` (not copied), so
that the two scripts cannot diverge.

Output: `results/01_overview.csv` (section, variable, value, n, note).
"""

from __future__ import annotations

import csv
import importlib.util
import json
import re
import statistics
from collections import Counter
from pathlib import Path

RAW = Path("data/raw/FunctionEC_212.json")
SAMPLE_40 = Path("results/05_sample.csv")
SAMPLE_160 = Path("results/08_sample_160.csv")
OUT = Path("results/01_overview.csv")

EXPECTED_FIELDS = ["input", "task", "rubrics", "kind", "solution", "label"]
N_RECORDS = 212
LABEL_RE = re.compile(r"^EC\d+\.\d+\.\d+\.\d+(,EC\d+\.\d+\.\d+\.\d+)*$")


def load_sample_module():
    """Charge 05_sample.py pour réutiliser `has_explicit_code` (nom numérique)."""
    path = Path(__file__).with_name("05_sample.py")
    spec = importlib.util.spec_from_file_location("sample_05", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Impossible de charger {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> None:
    sample_mod = load_sample_module()

    raw_text = RAW.read_text(encoding="utf-8")
    data = json.loads(raw_text)
    print(f"Fichier lu : {RAW} ({len(raw_text)} caractères)")
    print(f"Enregistrements : {len(data)}")
    if len(data) != N_RECORDS:
        raise ValueError(f"{N_RECORDS} enregistrements attendus, {len(data)} trouvés")

    rows: list[dict[str, object]] = []

    def add(section: str, variable: str, value: object, n: object = "", note: str = "") -> None:
        rows.append({"section": section, "variable": variable, "value": value, "n": n, "note": note})

    # --- structure -----------------------------------------------------------
    bad_fields = 0
    bad_types = 0
    empty_strings = 0
    bad_labels = 0
    bad_rubrics = 0
    for i, record in enumerate(data, start=1):
        if sorted(record) != sorted(EXPECTED_FIELDS):
            bad_fields += 1
            print(f"  row {i} : champs inattendus {sorted(record)}")
            continue
        for field in EXPECTED_FIELDS:
            value = record[field]
            expected = list if field == "rubrics" else str
            if not isinstance(value, expected):
                bad_types += 1
                print(f"  row {i} : {field} de type {type(value).__name__}")
            if isinstance(value, str) and not value.strip():
                empty_strings += 1
                print(f"  row {i} : {field} vide")
        if not LABEL_RE.match(record["label"]):
            bad_labels += 1
            print(f"  row {i} : label non conforme {record['label']!r}")
        for rubric in record["rubrics"]:
            if not isinstance(rubric, dict) or set(rubric) != {"dimension", "evidence"}:
                bad_rubrics += 1

    add("dataset", "enregistrements", len(data), note="aucun filtre appliqué")
    add("dataset", "champs_attendus", ", ".join(EXPECTED_FIELDS), note="6 champs")
    add("dataset", "champs_inattendus_ou_manquants", bad_fields)
    add("dataset", "types_inattendus", bad_types)
    add("dataset", "chaines_vides", empty_strings)
    add("dataset", "label_non_conforme", bad_labels, note="format ECd.d.d.d, séparateur virgule")
    add("dataset", "rubriques_non_conformes", bad_rubrics, note="attendu : dimension + evidence")

    if bad_fields or bad_types or empty_strings or bad_labels:
        raise ValueError("structure non conforme : voir les lignes ci-dessus")

    # --- doublons (signalés, jamais supprimés) --------------------------------
    dup_counts: dict[str, int] = {}
    for field in ("input", "solution"):
        counts = Counter(record[field] for record in data)
        dup = sum(1 for value, n in counts.items() if n > 1)
        dup_counts[field] = dup
        add("dataset", f"doublons_{field}", dup, note="groupes de valeurs identiques (aucune suppression)")

    lengths = [len(record["solution"]) for record in data]
    add("longueur_solution", "min", min(lengths))
    add("longueur_solution", "mediane", statistics.median(lengths))
    add("longueur_solution", "moyenne", f"{statistics.mean(lengths):.0f}")
    add("longueur_solution", "max", max(lengths))

    # --- label : comptages seulement -----------------------------------------
    multi_label = sum(1 for record in data if "," in record["label"])
    with_code = [i for i, record in enumerate(data, start=1) if sample_mod.has_explicit_code(record)]
    without_code = [i for i in range(1, len(data) + 1) if i not in set(with_code)]

    add("label", "multi_label", multi_label, note="plusieurs codes : premier retenu + drapeau")
    add("label", "avec_code_explicite", len(with_code), note="code exact présent dans solution")
    add("label", "sans_code_explicite", len(without_code))
    add("label", "total", len(with_code) + len(without_code), note="contrôle : = enregistrements")

    classes = Counter(rec["label"][2] for rec in data)  # premier chiffre après "EC"
    for cls in sorted(classes):
        add("classe_ec", f"classe_{cls}", classes[cls], note="premier chiffre du label")

    # --- cohérence avec l'échantillon annoté ---------------------------------
    sample_ids: dict[int, str] = {}
    for path, expected in ((SAMPLE_40, 40), (SAMPLE_160, 160)):
        with path.open(encoding="utf-8-sig") as f:
            sample_rows = list(csv.DictReader(f))
        if len(sample_rows) != expected:
            raise ValueError(f"{path} : {expected} lignes attendues, {len(sample_rows)}")
        for row in sample_rows:
            sample_ids[int(row["row_id"])] = row["stratum"]

    with_code_set, without_code_set = set(with_code), set(without_code)
    mismatch = [
        rid
        for rid, stratum in sample_ids.items()
        if (stratum == "avec_code") != (rid in with_code_set)
    ]
    add("echantillon", "lignes", len(sample_ids))
    add("echantillon", "avec_code", sum(1 for s in sample_ids.values() if s == "avec_code"))
    add("echantillon", "sans_code", sum(1 for s in sample_ids.values() if s == "sans_code"))
    add("echantillon", "hors_echantillon", len(data) - len(sample_ids))
    add("echantillon", "strate_incoherente", len(mismatch), note="doit être 0")
    if mismatch:
        raise ValueError(f"strates incohérentes pour les row_id {sorted(mismatch)}")

    # --- repondération : valeurs attendues par plan.md -----------------------
    n_avec, n_sans = len(with_code), len(without_code)
    add(
        "reponderation",
        "poids_avec",
        f"{n_avec / len(data):.4f}",
        note=f"attendu par plan.md : 195/212 = {195 / 212:.4f}",
    )
    add(
        "reponderation",
        "poids_sans",
        f"{n_sans / len(data):.4f}",
        note=f"attendu par plan.md : 17/212 = {17 / 212:.4f}",
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["section", "variable", "value", "n", "note"])
        writer.writeheader()
        writer.writerows(rows)

    print()
    print(
        f"Doublons (aucune suppression) : input={dup_counts['input']} groupe(s), "
        f"solution={dup_counts['solution']} groupe(s)"
    )
    print(
        f"Longueur de solution : min={min(lengths)}, médiane={statistics.median(lengths)}, "
        f"moyenne={statistics.mean(lengths):.0f}, max={max(lengths)}"
    )
    print(f"Multi-label : {multi_label}")
    print(f"Avec code explicite : {n_avec} | sans : {n_sans} | total : {len(data)}")
    print("Classes EC : " + ", ".join(f"{c}={n}" for c, n in sorted(classes.items())))
    print(
        f"Échantillon : {len(sample_ids)} lignes "
        f"({sum(1 for s in sample_ids.values() if s == 'avec_code')} avec code, "
        f"{sum(1 for s in sample_ids.values() if s == 'sans_code')} sans), "
        f"{len(data) - len(sample_ids)} hors échantillon, strates cohérentes"
    )
    print(f"\nÉcrit : {OUT} ({len(rows)} lignes)")
    print("Aucun filtre, aucune suppression, aucune écriture dans data/raw/.")


if __name__ == "__main__":
    main()
