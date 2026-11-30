"""10_merge_annotations.py — fusionne les 40 et les 160 annotations manuelles.

Sources (dans le dossier projet, aucune lecture hors du projet)
---------------------------------------------------------------
- `data/derived/manual_annotation_export.csv`      : export brut des 40 (Numbers, `;`)
- `data/derived/manual_annotation_160_export.csv`  : export brut des 160 (Numbers, `;`)

Traitement
----------
- `solution` est reprise du JSON brut, jamais de l'export (Numbers réécrit les sauts
  de ligne).
- Les valeurs sont normalisées avec **exactement** les mêmes fonctions que
  `07_import_annotations.py` (importées, pas recopiées).
- Les corrections validées (`manual_annotation_corrections.csv`) et les alias explicites
  (`name_aliases.csv`) sont appliqués après vérification de l'ancienne valeur.
- Les incohérences sont **signalées**, jamais corrigées en silence.

Contrôles bloquants
-------------------
- 40 + 160 = 200 lignes ; `row_id` uniques ; aucun chevauchement entre les deux lots ;
  l'union doit être exactement celle de `05_sample.csv` + `08_sample_160.csv`.

Sorties
-------
- `data/derived/manual_annotation_200.csv` : feuille normalisée, 200 lignes (référence).
- `data/derived/manual_annotation_160.csv` : **remplie** avec le lot 160 normalisé, pour
  que la feuille de saisie ne reste pas vide. C'est une **sortie dérivée** : la source
  reste l'export Numbers (`manual_annotation_160_export.csv`). Un contrôle vérifie que
  ces 160 lignes sont identiques aux lignes correspondantes de la feuille 200.
- `results/10_annotation_audit.csv` : une ligne par texte.
- `results/10_annotation_counts.csv` : comptages par valeur et par strate.

Aucune écriture dans `data/raw/`.
"""

from __future__ import annotations

import csv
import importlib.util
import json
from collections import Counter
from pathlib import Path

RAW = Path("data/raw/FunctionEC_212.json")
DERIVED = Path("data/derived")
RESULTS = Path("results")

EXPORT_40 = DERIVED / "manual_annotation_export.csv"
EXPORT_160 = DERIVED / "manual_annotation_160_export.csv"
SAMPLE_40 = RESULTS / "05_sample.csv"
SAMPLE_160 = RESULTS / "08_sample_160.csv"

OUT_SHEET = DERIVED / "manual_annotation_200.csv"
OUT_SHEET_160 = DERIVED / "manual_annotation_160.csv"
OUT_AUDIT = RESULTS / "10_annotation_audit.csv"
OUT_COUNTS = RESULTS / "10_annotation_counts.csv"

N_40 = 40
N_160 = 160
N_TOTAL = 200


def load_import_module():
    """Charge 07_import_annotations.py pour réutiliser ses fonctions (nom numérique)."""
    path = Path(__file__).with_name("07_import_annotations.py")
    spec = importlib.util.spec_from_file_location("import_annotations", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Impossible de charger {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_export(path: Path, expected: int, label: str) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter=";")
        if reader.fieldnames is None:
            raise ValueError(f"{path} : en-tête illisible")
        fieldnames = [name.strip() for name in reader.fieldnames]
        if fieldnames != imp.EXPECTED_HEADER:
            raise ValueError(f"{path} : en-tête inattendu {reader.fieldnames}")
        rows = list(reader)
    print(f"{label} : {len(rows)} lignes lues")
    if len(rows) != expected:
        raise ValueError(f"{label} : {expected} lignes attendues, {len(rows)} trouvées")
    return rows


def normalise(rows, batch: str, sample, data, aliases_by_row, corrections_by_row, problems):
    out = []
    for row in rows:
        row_id = int(row["row_id"])
        record = data[row_id - 1]

        nom_raw = imp.clean(row["nom_enzyme_ref"])
        np_raw = imp.clean(row["nom_present"])
        tp_raw = imp.clean(row["type_preuve_ref"])
        pp_raw = imp.clean(row["preuve_presente"])
        notes = imp.clean(row["notes"])

        nom_present = imp.map_yes_no(np_raw, "nom_present", row_id, problems)
        preuve_presente = imp.map_yes_no(pp_raw, "preuve_presente", row_id, problems)
        type_preuve = imp.map_type_preuve(tp_raw, row_id, problems)
        nom = "non trouvé" if imp.norm_key(nom_raw) in imp.NO_NAME else nom_raw

        entry: dict[str, object] = {
            "row_id": row_id,
            "batch": batch,
            "stratum": sample[row_id]["stratum"],
            "multi_label": sample[row_id]["multi_label"],
            "nom_enzyme_brut": nom_raw,
            "nom_enzyme_ref": nom,
            "nom_present_brut": np_raw,
            "nom_present": nom_present,
            "type_preuve_brut": tp_raw,
            "type_preuve_ref": type_preuve,
            "preuve_presente_brut": pp_raw,
            "preuve_presente": preuve_presente,
            "notes": notes,
        }

        applied: list[str] = []
        for corr in corrections_by_row.get(row_id, []):
            column = corr["column"]
            if column not in entry:
                raise ValueError(
                    f"row {row_id} : colonne inconnue dans les corrections : {column}"
                )
            if str(entry[column]) != corr["old_value"]:
                raise ValueError(
                    f"row {row_id} : correction prévue sur {column} = "
                    f"{corr['old_value']!r}, valeur trouvée {entry[column]!r}"
                )
            entry[column] = corr["new_value"]
            applied.append(
                f"{column}: {corr['old_value']!r} -> {corr['new_value']!r} ({corr['reason']})"
            )

        entry["alias_acceptes"] = " ; ".join(aliases_by_row.get(row_id, []))
        entry["corrections"] = " ; ".join(applied)

        flags = imp.name_flags(
            str(entry["nom_enzyme_ref"]),
            str(entry["nom_present"]),
            imp.norm_key(record["solution"]),
            notes,
        )
        if preuve_presente == "oui" and type_preuve == "aucune":
            flags.append("preuve_presente=oui_mais_type_preuve=aucune")
        if preuve_presente == "non" and type_preuve != "aucune":
            flags.append("preuve_presente=non_mais_type_preuve≠aucune")
        if preuve_presente == "non" and imp.norm_key(notes).startswith("aucune"):
            flags.append("notes_contiennent_une_preuve?")
        if batch == "160" and not entry["alias_acceptes"] and notes:
            flags.append("alias_non_recensé")
        entry["flags"] = " ; ".join(flags)

        out.append(entry)
    return out


def write_counts(audit: list[dict[str, object]]) -> None:
    rows: list[dict[str, object]] = []

    def add(variable: str, value: str, n: int, n_avec, n_sans) -> None:
        rows.append(
            {"variable": variable, "value": value, "n": n, "n_avec": n_avec, "n_sans": n_sans}
        )

    add(
        "total",
        "all",
        len(audit),
        sum(1 for r in audit if r["stratum"] == "avec_code"),
        sum(1 for r in audit if r["stratum"] == "sans_code"),
    )
    for batch in ("40", "160"):
        subset = [r for r in audit if r["batch"] == batch]
        add(f"lot_{batch}", "lignes", len(subset), "", "")
    for variable in ["nom_present", "type_preuve_ref", "preuve_presente"]:
        for value, n in sorted(Counter(r[variable] for r in audit).items()):
            n_avec = sum(1 for r in audit if r[variable] == value and r["stratum"] == "avec_code")
            n_sans = sum(1 for r in audit if r[variable] == value and r["stratum"] == "sans_code")
            add(variable, str(value), n, n_avec, n_sans)
    add(
        "alias_explicite",
        "lignes_avec_alias",
        sum(1 for r in audit if r["alias_acceptes"]),
        "",
        "",
    )
    add(
        "alias_explicite",
        "total_alias",
        sum(len(str(r["alias_acceptes"]).split(" ; ")) for r in audit if r["alias_acceptes"]),
        "",
        "",
    )
    add(
        "correction",
        "appliquée",
        sum(1 for r in audit if r["corrections"]),
        "",
        "",
    )
    for value, n in sorted(Counter(r["flags"] for r in audit if r["flags"]).items()):
        add("flag", str(value), n, "", "")

    with OUT_COUNTS.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["variable", "value", "n", "n_avec", "n_sans"])
        writer.writeheader()
        writer.writerows(rows)


def sheet_line(row: dict[str, object], data: list[dict[str, object]]) -> list[object]:
    """Une ligne de feuille d'annotation, au format de `07_import_annotations.py`."""
    return [
        row["row_id"],
        data[int(row["row_id"]) - 1]["solution"],
        row["nom_enzyme_ref"],
        row["nom_present"],
        row["type_preuve_ref"],
        row["preuve_presente"],
        row["notes"],
    ]


def write_sheet(path: Path, rows: list[dict[str, object]], data: list[dict[str, object]]) -> None:
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(imp.EXPECTED_HEADER)
        for row in rows:
            writer.writerow(sheet_line(row, data))


def check_sheet_160(path: Path, merged: Path) -> int:
    """Vérifie que la feuille 160 est identique aux 160 lignes du lot 160 de la feuille 200."""
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows_160 = list(csv.DictReader(f))
    with merged.open(encoding="utf-8-sig", newline="") as f:
        rows_200 = list(csv.DictReader(f))
    reference = [r for r in rows_200 if r["row_id"] in {x["row_id"] for x in rows_160}]
    if len(rows_160) != N_160:
        raise ValueError(f"{path} : {N_160} lignes attendues, {len(rows_160)} trouvées")
    if len(reference) != N_160:
        raise ValueError(f"{merged} : {N_160} lignes du lot 160 attendues, {len(reference)}")
    diffs = 0
    for a, b in zip(rows_160, reference):
        for column in imp.EXPECTED_HEADER:
            if a[column] != b[column]:
                diffs += 1
                print(f"  DIVERGENCE row {a['row_id']} {column}: {a[column]!r} != {b[column]!r}")
    if diffs:
        raise ValueError(f"{diffs} divergence(s) entre {path} et {merged}")
    return len(rows_160)


def main() -> None:
    global imp
    imp = load_import_module()

    data = json.loads(RAW.read_text(encoding="utf-8"))
    print(f"Enregistrements chargés : {len(data)}")

    sample: dict[int, dict[str, str]] = {}
    for path, expected in ((SAMPLE_40, N_40), (SAMPLE_160, N_160)):
        with path.open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        if len(rows) != expected:
            raise ValueError(f"{path} : {expected} lignes attendues, {len(rows)} trouvées")
        for row in rows:
            rid = int(row["row_id"])
            if rid in sample:
                raise ValueError(f"row_id {rid} présent dans les deux échantillons")
            sample[rid] = row
    print(f"Échantillon total : {len(sample)} textes")

    rows_40 = read_export(EXPORT_40, N_40, "Export 40 ")
    rows_160 = read_export(EXPORT_160, N_160, "Export 160")

    ids_40 = [int(r["row_id"]) for r in rows_40]
    ids_160 = [int(r["row_id"]) for r in rows_160]
    print(f"row_id lus : {len(ids_40)} + {len(ids_160)}")

    if len(set(ids_40)) != len(ids_40):
        raise ValueError("row_id dupliqués dans l'export 40")
    if len(set(ids_160)) != len(ids_160):
        raise ValueError("row_id dupliqués dans l'export 160")
    overlap = set(ids_40) & set(ids_160)
    if overlap:
        raise ValueError(f"row_id présents dans les deux exports : {sorted(overlap)}")

    merged_ids = set(ids_40) | set(ids_160)
    missing = sorted(set(sample) - merged_ids)
    extra = sorted(merged_ids - set(sample))
    if missing or extra:
        raise ValueError(f"row_id incohérents — manquants : {missing} ; en trop : {extra}")
    print(f"Fusion : {len(merged_ids)} row_id uniques, identiques aux deux échantillons")

    corrections_by_row = imp.load_corrections()
    aliases_by_row = imp.load_aliases()
    unknown = sorted((set(corrections_by_row) | set(aliases_by_row)) - merged_ids)
    if unknown:
        raise ValueError(f"row_id hors échantillon dans corrections/alias : {unknown}")
    print(f"Corrections prévues : {sum(len(v) for v in corrections_by_row.values())}")
    print(f"Alias explicites : {sum(len(v) for v in aliases_by_row.values())}")

    problems: list[str] = []
    audit = normalise(rows_40, "40", sample, data, aliases_by_row, corrections_by_row, problems)
    audit += normalise(rows_160, "160", sample, data, aliases_by_row, corrections_by_row, problems)

    if len(audit) != N_TOTAL:
        raise ValueError(f"{N_TOTAL} lignes attendues, {len(audit)} produites")
    if problems:
        print("\nVALEURS NON RECONNUES :")
        for p in problems:
            print("  -", p)
        raise ValueError(f"{len(problems)} valeur(s) non reconnue(s) — arrêt")

    audit.sort(key=lambda r: int(r["row_id"]))

    with OUT_SHEET.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(imp.EXPECTED_HEADER)
        for row in audit:
            writer.writerow(sheet_line(row, data))
    print(f"Feuille fusionnée écrite : {OUT_SHEET} ({len(audit)} lignes)")

    # La feuille de saisie des 160 était vide sur le disque (la saisie vivait dans
    # Numbers) : on la remplit avec le lot 160 normalisé, par dérivation de l'export.
    write_sheet(OUT_SHEET_160, [r for r in audit if r["batch"] == "160"], data)
    n_verif = check_sheet_160(OUT_SHEET_160, OUT_SHEET)
    print(
        f"Feuille 160 remplie (dérivée de l'export, valeurs de la feuille 200) : "
        f"{OUT_SHEET_160} ({n_verif} lignes, 0 divergence)"
    )

    with OUT_AUDIT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(audit[0].keys()))
        writer.writeheader()
        writer.writerows(audit)
    print(f"Audit écrit : {OUT_AUDIT}")

    write_counts(audit)
    print(f"Comptages écrits : {OUT_COUNTS}")

    print(f"\nCOMPTAGES ({OUT_COUNTS})")
    print(f"  lignes : {len(audit)} (40 + 160)")
    for variable in ["nom_present", "type_preuve_ref", "preuve_presente"]:
        values = Counter(r[variable] for r in audit)
        print(f"  {variable} : " + ", ".join(f"{k}={v}" for k, v in sorted(values.items())))
    flagged = [r for r in audit if r["flags"]]
    print(f"  lignes avec au moins un drapeau : {len(flagged)}")
    for r in flagged[:20]:
        print(f"    row {r['row_id']:>3} ({r['batch']}) : {r['flags']}")
    if len(flagged) > 20:
        print(f"    … et {len(flagged) - 20} autres (voir {OUT_AUDIT})")
    n_alias_missing = sum(1 for r in audit if r["batch"] == "160" and not r["alias_acceptes"] and r["notes"])
    print(f"  lignes du lot 160 avec notes mais sans alias recensé : {n_alias_missing}")

    print("\nAucune écriture dans data/raw/.")


if __name__ == "__main__":
    main()
