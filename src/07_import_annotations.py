"""07_import_annotations.py — importe et normalise les annotations manuelles.

Source
------
Export CSV de Numbers (délimiteur `;`, encodage UTF-8 avec BOM), par défaut
`/Users/valentina/Documents/manual_annotation_export.csv` (ou chemin passé en
argument). Une copie est conservée dans
`data/derived/manual_annotation_export.csv` pour la reproductibilité.

Traitement
----------
- `solution` est reprise du JSON brut (`data/raw/FunctionEC_212.json`) et non de
  l'export : Numbers réécrit les retours à la ligne, donc les cellules exportées
  ne sont pas identiques au texte source.
- Les valeurs saisies sont normalisées (casse, anglais/français, espaces).
- Les corrections décidées par l'annotatrice sont lues dans
  `data/derived/manual_annotation_corrections.csv` et appliquées après
  vérification de l'ancienne valeur (aucune correction silencieuse).
- Les alias explicites (parenthèses, « also known as », notes) sont lus dans
  `data/derived/name_aliases.csv` ; ils sont acceptés comme réponses du modèle,
  mais la référence garde toujours le **premier terme**.
- Les autres incohérences sont signalées dans `flags` sans être corrigées.

Sorties
-------
- `data/derived/manual_annotation.csv` : feuille normalisée, 40 lignes.
- `results/07_annotation_audit.csv` : une ligne par texte, valeurs brutes et
  normalisées, alias acceptés, corrections appliquées + drapeaux.
- `results/07_annotation_counts.csv` : comptages par valeur et par strate.

Aucune écriture dans `data/raw/`.
"""

from __future__ import annotations

import csv
import json
import re
import shutil
import sys
import unicodedata
from collections import Counter
from pathlib import Path

RAW = Path("data/raw/FunctionEC_212.json")
DERIVED = Path("data/derived")
RESULTS = Path("results")
ANNOTATION = DERIVED / "manual_annotation.csv"
EXPORT_SNAPSHOT = DERIVED / "manual_annotation_export.csv"
CORRECTIONS = DERIVED / "manual_annotation_corrections.csv"
ALIASES = DERIVED / "name_aliases.csv"
SAMPLE = RESULTS / "05_sample.csv"
DEFAULT_EXPORT = Path("/Users/valentina/Documents/manual_annotation_export.csv")

N_ROWS = 40
EXPECTED_HEADER = [
    "row_id",
    "solution",
    "nom_enzyme_ref",
    "nom_present",
    "type_preuve_ref",
    "preuve_presente",
    "notes",
]

YES = {"yes", "oui", "y", "o", "true", "vrai"}
NO = {"no", "non", "n", "false", "faux"}

TYPE_PREUVE = {
    "alignment": "alignement",
    "alignement": "alignement",
    "blast": "alignement",
    "domain": "domaine",
    "domaine": "domaine",
    "motif": "motif",
    "site actif": "site_actif",
    "site_actif": "site_actif",
    "active site": "site_actif",
    "autre": "autre",
    "other": "autre",
    "none": "aucune",
    "aucune": "aucune",
    "non trouvé": "aucune",
    "non trouve": "aucune",
}

NO_NAME = {"", "none", "non trouvé", "non trouve", "aucun", "aucune", "n/a", "na"}
NON_ENZYME_TOKENS = {"mrna", "arnm", "dna", "adn", "rna", "arn", "atp", "protein", "enzyme"}


def strip_accents(text: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c)
    )


def norm_key(text: str) -> str:
    """Clé de comparaison : minuscules, sans accent, ponctuation -> espace."""
    text = strip_accents(text).lower().replace("*", "").replace("_", " ")
    return " ".join(re.sub(r"[^a-z0-9]+", " ", text).split())


def clean(text: str) -> str:
    return " ".join(text.replace("\u00a0", " ").split())


def map_yes_no(raw: str, column: str, row_id: int, problems: list[str]) -> str:
    key = norm_key(raw)
    if key in YES:
        return "oui"
    if key in NO:
        return "non"
    problems.append(f"row {row_id} : {column} = {raw!r} non reconnu")
    return ""


def map_type_preuve(raw: str, row_id: int, problems: list[str]) -> str:
    key = norm_key(raw)
    if key in TYPE_PREUVE:
        return TYPE_PREUVE[key]
    problems.append(f"row {row_id} : type_preuve_ref = {raw!r} non reconnu")
    return ""


def word_in_text(token: str, text: str) -> bool:
    return re.search(rf"\b{re.escape(token)}\b", text) is not None


def load_corrections() -> dict[int, list[dict[str, str]]]:
    """Corrections décidées par l'annotatrice (row_id, colonne, ancienne, nouvelle)."""
    if not CORRECTIONS.exists():
        return {}
    with CORRECTIONS.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        expected = ["row_id", "column", "old_value", "new_value", "reason"]
        if reader.fieldnames != expected:
            raise ValueError(f"En-tête inattendu dans {CORRECTIONS} : {reader.fieldnames}")
        out: dict[int, list[dict[str, str]]] = {}
        for row in reader:
            out.setdefault(int(row["row_id"]), []).append(row)
    return out


def load_aliases() -> dict[int, list[str]]:
    """Alias explicitement donnés dans le texte ou les notes (row_id -> alias)."""
    if not ALIASES.exists():
        return {}
    with ALIASES.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        expected = ["row_id", "alias", "source"]
        if reader.fieldnames != expected:
            raise ValueError(f"En-tête inattendu dans {ALIASES} : {reader.fieldnames}")
        out: dict[int, list[str]] = {}
        for row in reader:
            out.setdefault(int(row["row_id"]), []).append(row["alias"].strip())
    return out


def name_flags(name: str, nom_present: str, solution_key: str, notes: str) -> list[str]:
    """Contrôles automatiques ; ne modifie jamais la valeur annotée."""
    flags: list[str] = []
    key = norm_key(name)

    if nom_present == "non" and key not in NO_NAME:
        flags.append("nom_présent_alors_que_nom_present=non")
    if nom_present == "oui" and key in NO_NAME:
        flags.append("nom_present=oui_mais_nom_vide")
    if nom_present == "oui" and key in NON_ENZYME_TOKENS:
        flags.append("nom_non_enzymatique?")
    if "**" in name or key.startswith("residues "):
        flags.append("nom_descriptif")

    if nom_present == "oui" and key not in NO_NAME:
        missing = [t for t in key.split() if not word_in_text(t, solution_key)]
        if missing:
            prefixes = [
                t
                for t in missing
                if any(w.startswith(t) and w != t for w in solution_key.split())
            ]
            flags.append(
                "nom_tronqué?" if prefixes else "nom_non_littéral: " + ", ".join(missing)
            )

    if re.search(r"\bfusion\b", norm_key(notes)) or re.search(r"\band\b", key):
        flags.append("fusion")

    return flags


def main() -> None:
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_EXPORT
    if not source.exists():
        raise FileNotFoundError(f"Export Numbers introuvable : {source}")

    DERIVED.mkdir(parents=True, exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, EXPORT_SNAPSHOT)
    print(f"Export copié : {source} -> {EXPORT_SNAPSHOT}")

    with EXPORT_SNAPSHOT.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, delimiter=";")
        if reader.fieldnames != EXPECTED_HEADER:
            raise ValueError(f"En-tête inattendu : {reader.fieldnames}")
        rows = list(reader)
    print(f"Lignes lues dans l'export : {len(rows)}")
    if len(rows) != N_ROWS:
        raise ValueError(f"{N_ROWS} lignes attendues, {len(rows)} trouvées")

    data = json.loads(RAW.read_text(encoding="utf-8"))
    with SAMPLE.open(encoding="utf-8") as f:
        sample = {int(r["row_id"]): r for r in csv.DictReader(f)}

    ids = [int(r["row_id"]) for r in rows]
    if len(set(ids)) != len(ids):
        raise ValueError("row_id dupliqués dans l'export")
    if set(ids) != set(sample):
        missing = sorted(set(sample) - set(ids))
        extra = sorted(set(ids) - set(sample))
        raise ValueError(f"row_id incohérents — manquants : {missing} ; en trop : {extra}")
    print(f"row_id : {len(ids)} uniques, identiques à results/05_sample.csv")

    corrections_by_row = load_corrections()
    aliases_by_row = load_aliases()
    unknown = sorted((set(corrections_by_row) | set(aliases_by_row)) - set(sample))
    if unknown:
        raise ValueError(f"row_id hors échantillon dans corrections/alias : {unknown}")
    n_aliases = sum(len(v) for v in aliases_by_row.values())
    print(
        f"Corrections prévues : {sum(len(v) for v in corrections_by_row.values())} "
        f"sur {len(corrections_by_row)} ligne(s)"
    )
    print(f"Alias explicites : {n_aliases} sur {len(aliases_by_row)} ligne(s)")

    problems: list[str] = []
    audit: list[dict[str, object]] = []
    corrections_applied = 0
    for row in rows:
        row_id = int(row["row_id"])
        record = data[row_id - 1]

        nom_raw = clean(row["nom_enzyme_ref"])
        np_raw = clean(row["nom_present"])
        tp_raw = clean(row["type_preuve_ref"])
        pp_raw = clean(row["preuve_presente"])
        notes = clean(row["notes"])

        nom_present = map_yes_no(np_raw, "nom_present", row_id, problems)
        preuve_presente = map_yes_no(pp_raw, "preuve_presente", row_id, problems)
        type_preuve = map_type_preuve(tp_raw, row_id, problems)

        # `None` / `none` deviennent `non trouvé`, quel que soit nom_present ;
        # une valeur incohérente est signalée plus bas, jamais corrigée en silence.
        nom = "non trouvé" if norm_key(nom_raw) in NO_NAME else nom_raw

        entry: dict[str, object] = {
            "row_id": row_id,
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
                raise ValueError(f"row {row_id} : colonne inconnue dans les corrections : {column}")
            if str(entry[column]) != corr["old_value"]:
                raise ValueError(
                    f"row {row_id} : correction prévue sur {column} = {corr['old_value']!r}, "
                    f"valeur trouvée {entry[column]!r}"
                )
            entry[column] = corr["new_value"]
            applied.append(
                f"{column}: {corr['old_value']!r} -> {corr['new_value']!r} ({corr['reason']})"
            )
            corrections_applied += 1

        entry["alias_acceptes"] = " ; ".join(aliases_by_row.get(row_id, []))
        entry["corrections"] = " ; ".join(applied)

        flags = name_flags(
            str(entry["nom_enzyme_ref"]),
            str(entry["nom_present"]),
            norm_key(record["solution"]),
            notes,
        )
        if preuve_presente == "oui" and type_preuve == "aucune":
            flags.append("preuve_presente=oui_mais_type_preuve=aucune")
        if preuve_presente == "non" and type_preuve != "aucune":
            flags.append("preuve_presente=non_mais_type_preuve≠aucune")
        if preuve_presente == "non" and norm_key(notes).startswith("aucune"):
            flags.append("notes_contiennent_une_preuve?")
        entry["flags"] = " ; ".join(flags)

        audit.append(entry)

    if problems:
        print("\nVALEURS NON RECONNUES :")
        for p in problems:
            print("  -", p)
        raise ValueError(f"{len(problems)} valeur(s) non reconnue(s) — arrêt")

    audit.sort(key=lambda r: int(r["row_id"]))

    with ANNOTATION.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(EXPECTED_HEADER)
        for row in audit:
            writer.writerow(
                [
                    row["row_id"],
                    data[int(row["row_id"]) - 1]["solution"],
                    row["nom_enzyme_ref"],
                    row["nom_present"],
                    row["type_preuve_ref"],
                    row["preuve_presente"],
                    row["notes"],
                ]
            )
    print(f"Feuille normalisée écrite : {ANNOTATION}")

    with (RESULTS / "07_annotation_audit.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        writer = csv.DictWriter(f, fieldnames=list(audit[0].keys()))
        writer.writeheader()
        writer.writerows(audit)
    print("Audit écrit : results/07_annotation_audit.csv")

    count_rows: list[dict[str, object]] = []
    count_rows.append(
        {
            "variable": "total",
            "value": "all",
            "n": len(audit),
            "n_avec": sum(1 for r in audit if r["stratum"] == "avec_code"),
            "n_sans": sum(1 for r in audit if r["stratum"] == "sans_code"),
        }
    )
    count_rows.append(
        {
            "variable": "alias_explicite",
            "value": "lignes_avec_alias",
            "n": len(aliases_by_row),
            "n_avec": sum(1 for r in audit if r["stratum"] == "avec_code" and r["alias_acceptes"]),
            "n_sans": sum(1 for r in audit if r["stratum"] == "sans_code" and r["alias_acceptes"]),
        }
    )
    count_rows.append(
        {
            "variable": "alias_explicite",
            "value": "total_alias",
            "n": n_aliases,
            "n_avec": "",
            "n_sans": "",
        }
    )
    count_rows.append(
        {
            "variable": "correction",
            "value": "appliquée",
            "n": corrections_applied,
            "n_avec": sum(
                1
                for rid in corrections_by_row
                if sample[rid]["stratum"] == "avec_code"
            ),
            "n_sans": sum(
                1
                for rid in corrections_by_row
                if sample[rid]["stratum"] == "sans_code"
            ),
        }
    )
    for variable in ["nom_present", "type_preuve_ref", "preuve_presente"]:
        for value, n in sorted(Counter(r[variable] for r in audit).items()):
            n_avec = sum(1 for r in audit if r[variable] == value and r["stratum"] == "avec_code")
            n_sans = sum(1 for r in audit if r[variable] == value and r["stratum"] == "sans_code")
            count_rows.append(
                {"variable": variable, "value": value, "n": n, "n_avec": n_avec, "n_sans": n_sans}
            )
    for value, n in sorted(Counter(r["flags"] for r in audit if r["flags"]).items()):
        count_rows.append(
            {"variable": "flag", "value": value, "n": n, "n_avec": "", "n_sans": ""}
        )
    with (RESULTS / "07_annotation_counts.csv").open(
        "w", newline="", encoding="utf-8"
    ) as f:
        writer = csv.DictWriter(f, fieldnames=["variable", "value", "n", "n_avec", "n_sans"])
        writer.writeheader()
        writer.writerows(count_rows)

    print("\nCOMPTAGES (results/07_annotation_counts.csv)")
    print(f"  lignes : {len(audit)}")
    print(f"  alias explicites : {n_aliases} sur {len(aliases_by_row)} ligne(s)")
    print(f"  corrections appliquées : {corrections_applied}")
    for variable in ["nom_present", "type_preuve_ref", "preuve_presente"]:
        values = Counter(r[variable] for r in audit)
        print(f"  {variable} : " + ", ".join(f"{k}={v}" for k, v in sorted(values.items())))
    flagged = [r for r in audit if r["flags"]]
    print(f"  lignes avec au moins un drapeau : {len(flagged)}")
    for r in flagged:
        print(f"    row {r['row_id']:>3} : {r['flags']}")

    print("\nAucune écriture dans data/raw/.")


if __name__ == "__main__":
    main()
