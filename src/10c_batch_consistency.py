"""10c_batch_consistency.py — contrôle de cohérence entre les deux lots d'annotation.

Question posée
--------------
Les 40 premiers textes et les 160 suivants ont-ils été annotés **de la même façon** ?
Écart observé sur `preuve_presente` : 29/40 (72,5 %) contre 81/160 (50,6 %).

Deux causes possibles, non départageables ici : les textes diffèrent, ou les règles
d'annotation se sont **durcies** entre les deux saisies (la vérification des preuves est
intervenue après le lot 40). Ce script ne tranche pas la cause : il dit seulement si
l'écart est compatible avec le hasard.

Test principal
--------------
Fisher exact bilatéral sur `preuve_presente` (oui/non) × lot (40/160), avec :
- différence de proportions et IC à 95 % (**Newcombe**, méthode hybride par scores) ;
- table de contingence complète dans la sortie.

Contrôles secondaires
---------------------
- répartition de `type_preuve_ref` par lot (table + khi-deux, **cellules creuses**),
  puis version fusionnée `aucune` vs autre type en Fisher ;
- descriptif de la longueur de `solution` par lot (médiane, moyenne) — **descriptif**,
  sans test : il ne dit pas si les textes sont plus difficiles, seulement s'ils sont
  plus longs.

Aucun test sur `label` : ce script ne regarde pas les réponses du modèle, seulement
l'annotation. Aucun appel de modèle, aucune écriture dans `data/raw/`.

Sortie : `results/10c_batch_consistency.csv`.
"""

from __future__ import annotations

import csv
import json
import math
import statistics
from pathlib import Path

from scipy.stats import chi2 as chi2_dist
from scipy.stats import fisher_exact

AUDIT = Path("results/10_annotation_audit.csv")
RAW = Path("data/raw/FunctionEC_212.json")
OUT = Path("results/10c_batch_consistency.csv")

Z = 1.959963984540054  # 95 %


def wilson(k: int, n: int) -> tuple[float, float]:
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    denom = 1 + Z * Z / n
    centre = (p + Z * Z / (2 * n)) / denom
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


def newcombe(k1: int, n1: int, k2: int, n2: int) -> tuple[float, float]:
    """IC à 95 % de p1 - p2 (Newcombe, méthode hybride par scores)."""
    p1, p2 = k1 / n1, k2 / n2
    l1, u1 = wilson(k1, n1)
    l2, u2 = wilson(k2, n2)
    diff = p1 - p2
    lower = diff - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2)
    upper = diff + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)
    return lower, upper


def chi2_two_by_k(table: list[list[int]]) -> tuple[float, int, float]:
    """Khi-deux d'indépendance (sans correction de continuité)."""
    n = sum(sum(r) for r in table)
    row_sums = [sum(r) for r in table]
    cols = len(table[0])
    col_sums = [sum(table[r][c] for r in range(len(table))) for c in range(cols)]
    stat = 0.0
    for r, row in enumerate(table):
        for c, cell in enumerate(row):
            expected = row_sums[r] * col_sums[c] / n
            if expected > 0:
                stat += (cell - expected) ** 2 / expected
    df = (len(table) - 1) * (cols - 1)
    return stat, df, float(chi2_dist.sf(stat, df))


def main() -> None:
    with AUDIT.open(encoding="utf-8") as f:
        audit = list(csv.DictReader(f))
    data = json.loads(RAW.read_text(encoding="utf-8"))
    lengths = {i + 1: len(record["solution"]) for i, record in enumerate(data)}

    lots = ("40", "160")
    per_lot = {lot: [r for r in audit if r["batch"] == lot] for lot in lots}
    rows_out: list[dict[str, object]] = []

    def add(section: str, metric: str, value: object, note: str = "") -> None:
        rows_out.append(
            {"section": section, "metric": metric, "value": value, "note": note}
        )

    # --- test principal : preuve_presente × lot -------------------------------
    a = sum(1 for r in per_lot["40"] if r["preuve_presente"] == "oui")
    n1 = len(per_lot["40"])
    c = sum(1 for r in per_lot["160"] if r["preuve_presente"] == "oui")
    n2 = len(per_lot["160"])
    b, d = n1 - a, n2 - c
    _, p_value = fisher_exact([[a, b], [c, d]], alternative="two-sided")
    diff = a / n1 - c / n2
    lo, hi = newcombe(a, n1, c, n2)

    add("preuve", "lot_40_oui", f"{a}/{n1}", f"{100 * a / n1:.1f} %")
    add("preuve", "lot_160_oui", f"{c}/{n2}", f"{100 * c / n2:.1f} %")
    add("preuve", "table_2x2", f"[[{a},{b}],[{c},{d}]]", "lignes = lots, colonnes = oui/non")
    add("preuve", "difference_proportions", f"{100 * diff:+.1f} pt", "lot 40 − lot 160")
    add("preuve", "IC95_newcombe", f"[{100 * lo:+.1f} ; {100 * hi:+.1f}] pt", "différence de proportions")
    add("preuve", "fisher_exact_p", f"{p_value:.4g}", "bilatéral, seuil 0,05")
    add(
        "preuve",
        "conclusion",
        "écart non compatible avec le hasard" if p_value < 0.05 else "écart compatible avec le hasard",
        "au seuil 0,05 ; ne dit rien de la cause",
    )

    # --- contrôle secondaire : type_preuve × lot ------------------------------
    types = ["alignement", "domaine", "motif", "site_actif", "autre", "aucune"]
    table = [
        [sum(1 for r in per_lot[lot] if r["type_preuve_ref"] == t) for t in types]
        for lot in lots
    ]
    for i, lot in enumerate(lots):
        add("type", f"lot_{lot}", "; ".join(f"{t}={table[i][j]}" for j, t in enumerate(types)))
    stat, df, p_type = chi2_two_by_k(table)
    sparse = sum(1 for row in table for cell in row if cell < 5)
    add("type", "khi2", f"{stat:.2f} (df={df})", "6 catégories × 2 lots")
    add("type", "khi2_p", f"{p_type:.4g}", "approximation, à lire avec prudence")
    add("type", "cellules_attendues_inferieures_a_5", sparse, "sur 12 cellules : khi-deux peu fiable")

    table2 = [
        [
            sum(1 for r in per_lot[lot] if r["type_preuve_ref"] != "aucune"),
            sum(1 for r in per_lot[lot] if r["type_preuve_ref"] == "aucune"),
        ]
        for lot in lots
    ]
    _, p_type2 = fisher_exact(table2, alternative="two-sided")
    add(
        "type",
        "au_moins_une_preuve_par_lot",
        f"40={table2[0][0]}/{n1} ; 160={table2[1][0]}/{n2}",
        "cohérent avec preuve_presente",
    )
    add("type", "fisher_p_version_fusionnee", f"{p_type2:.4g}", "aucune vs autre type")

    # --- descriptif : longueur des textes ------------------------------------
    for lot in lots:
        lens = [lengths[int(r["row_id"])] for r in per_lot[lot]]
        add("longueur", f"lot_{lot}_mediane", statistics.median(lens), "caractères de solution")
        add("longueur", f"lot_{lot}_moyenne", f"{statistics.mean(lens):.0f}", "caractères de solution")

    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["section", "metric", "value", "note"])
        writer.writeheader()
        writer.writerows(rows_out)

    print(f"Écrit : {OUT} ({len(rows_out)} lignes)")
    print()
    print(
        f"preuve oui : lot 40 = {a}/{n1} ({100 * a / n1:.1f} %), "
        f"lot 160 = {c}/{n2} ({100 * c / n2:.1f} %)"
    )
    print(f"différence = {100 * diff:+.1f} pt, IC95 Newcombe = [{100 * lo:+.1f} ; {100 * hi:+.1f}] pt")
    print(f"Fisher exact bilatéral : p = {p_value:.4g}")
    print(f"khi-deux types : {stat:.2f} (df={df}), p ≈ {p_type:.4g}, cellules < 5 : {sparse}/12")
    print("\nAucun test sur `label` ; aucun appel de modèle ; data/raw/ non modifié.")


if __name__ == "__main__":
    main()
