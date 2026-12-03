"""15_fresh_run.py — compare the fresh-session run with the first extraction (no model call).

Role
----
The brief lists session outputs that are *not graded*: re-running the question in a fresh
session. `fresh_run/` holds a second extraction made by a session that had not seen the
first one, with a byte-identical copy of `02_extract.py`
(sha256 42050b4b2fc201828e2717ff4541692f400c9cd24d6d65c5b43e282fad402f16), the same model
digest, the same frozen prompt and the same parameters.

This script answers two questions, on the records present in **both** runs:

1. **Stability** — are the two extractions the same, column by column?
2. **Accuracy on the same records** — do the two runs score the same against the reference
   (first code of the `label`; manual annotation for the name and the evidence type)?

It does not replace the headline: the headline is computed on the 212 records by
`03_score.py`. The fresh run is a stability check, and its accuracy is reported only on the
records it completed.

The name and evidence-type comparisons **reuse the functions of `11_interpreting.py`**
(`name_matches`) rather than re-implementing the rules, so the two runs are judged by exactly
the same comparator.

Outputs
-------
- `results/15_fresh_run.csv`      : one row per comparison.
- `results/15_fresh_run_diffs.csv`: one row per (record, column) that differs between runs.

No filter, no deletion: every record present in both files is compared.
"""

from __future__ import annotations

import csv
import importlib.util
import json
from pathlib import Path

RAW = Path("data/raw/FunctionEC_212.json")
FIRST = Path("data/derived/extractions.csv")
FRESH = Path("fresh_run/data/derived/extractions.csv")
ANNOTATION = Path("data/derived/manual_annotation_200.csv")
ALIASES = Path("data/derived/name_aliases.csv")
COMPARATOR = Path("src/11_interpreting.py")
OUT = Path("results/15_fresh_run.csv")
DIFFS = Path("results/15_fresh_run_diffs.csv")

COLUMNS = ["code_ec", "classe_ec", "nom_enzyme", "type_preuve"]


def load_comparator():
    """Load src/11_interpreting.py by path (its name starts with a digit)."""
    spec = importlib.util.spec_from_file_location("interpreting", COMPARATOR)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> None:
    data = json.loads(RAW.read_text(encoding="utf-8"))
    first = {int(r["row_id"]): r for r in csv.DictReader(FIRST.open(encoding="utf-8"))}
    fresh = {int(r["row_id"]): r for r in csv.DictReader(FRESH.open(encoding="utf-8"))}
    common = sorted(set(first) & set(fresh))

    anno = {int(r["row_id"]): r for r in csv.DictReader(ANNOTATION.open(encoding="utf-8-sig"))}
    aliases: dict[int, list[str]] = {}
    for row in csv.DictReader(ALIASES.open(encoding="utf-8-sig")):
        aliases.setdefault(int(row["row_id"]), []).append(row["alias"])
    interp = load_comparator()

    print(f"records read          : {len(data)}")
    print(f"first run             : {len(first)} rows")
    print(f"fresh run             : {len(fresh)} rows")
    print(f"compared (both runs)  : {len(common)} rows")
    missing = sorted(set(first) - set(fresh))
    print(f"not in the fresh run  : {missing}")

    rows = []

    def add(comparison, n, correct, note):
        rows.append(
            {
                "comparison": comparison,
                "n": n,
                "correct": correct,
                "rate": f"{correct / n:.6f}" if n else "",
                "note": note,
            }
        )

    # 1. stability, column by column
    diffs = []
    for col in COLUMNS:
        same = 0
        for rid in common:
            a, b = first[rid][col].strip(), fresh[rid][col].strip()
            if a == b:
                same += 1
            else:
                diffs.append({"row_id": rid, "column": col, "first_run": a, "fresh_run": b})
        add(f"identique_{col}", len(common), same,
            "memes deux passages, meme modele et meme prompt")

    # 2. accuracy of each run on the same records
    for name, table in (("premier_passage", first), ("session_neuve", fresh)):
        add(f"code_exact_{name}", len(common),
            sum(1 for rid in common
                if table[rid]["code_ec"].strip() == data[rid - 1]["label"].split(",")[0][2:]),
            "code EC a 4 niveaux contre le premier code du label")
        add(f"classe_exacte_{name}", len(common),
            sum(1 for rid in common
                if table[rid]["classe_ec"].strip() == data[rid - 1]["label"].split(",")[0][2:][0]),
            "classe EC (premier chiffre) contre le premier code du label")

        judged = [rid for rid in common if rid in anno]
        add(f"nom_exact_{name}", len(judged),
            sum(1 for rid in judged
                if interp.name_matches(table[rid]["nom_enzyme"], anno[rid]["nom_enzyme_ref"],
                                       aliases.get(rid, []))),
            "sur les textes annotes presents dans les deux passages, comparateur de 11_interpreting.py")
        add(f"type_preuve_exact_{name}", len(judged),
            sum(1 for rid in judged
                if table[rid]["type_preuve"].strip() == anno[rid]["type_preuve_ref"].strip()
                or (table[rid]["type_preuve"].strip() == "non trouvé"
                    and anno[rid]["type_preuve_ref"].strip() == "aucune")),
            "sur les textes annotes presents dans les deux passages")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["comparison", "n", "correct", "rate", "note"])
        w.writeheader()
        w.writerows(rows)
    with DIFFS.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["row_id", "column", "first_run", "fresh_run"])
        w.writeheader()
        w.writerows(diffs)

    print()
    for r in rows:
        print(f"  {r['comparison']:<28} {r['correct']:>3}/{r['n']:<3} = {r['rate']}")
    print(f"\n{len(diffs)} difference(s) on {len(common)} rows:")
    for d in diffs:
        print(f"  row {d['row_id']:>3} {d['column']:<11} {d['first_run']!r} -> {d['fresh_run']!r}")
    print(f"\nWritten: {OUT} ({len(rows)} rows)")
    print(f"Written: {DIFFS} ({len(diffs)} rows)")
    print("No model call. data/raw/ untouched.")


if __name__ == "__main__":
    main()
