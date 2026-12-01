"""13_figures.py — figures du rapport (aucun appel au modèle).

Rôle
----
Étape 13 de `plan.md`. Chaque figure est construite à partir d'un fichier de `results/`
déjà produit par un autre script, et les **nombres tracés** sont réexportés dans
`results/13_figure_data.csv` pour que chaque valeur de la figure soit traçable.

Figures (labels en anglais, comme le rapport final) :

1. `13_fig1_accuracy_by_group.png` — code EC et classe, avec et sans code explicite, IC 95 %.
2. `13_fig2_accuracy_by_class.png` — code EC par classe réelle, IC 95 %, groupes < 10 hachurés.
3. `13_fig3_copy_vs_interpret.png` — code / nom / type de preuve sur les 200 textes, IC 95 %.
4. `13_fig4_length_and_error.png` — taux d'erreur par quintile de longueur du texte, IC 95 %.

Aucune ligne n'est recalculée à partir du JSON brut sauf la longueur (quintiles), qui est
une caractéristique du texte et non un résultat.
"""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RESULTS = Path("results")
RAW = Path("data/raw/FunctionEC_212.json")
EXTRACTIONS = Path("data/derived/extractions.csv")

Z = 1.959963984540054
SMALL_GROUP = 10


def wilson(k: int, n: int) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    denom = 1 + Z * Z / n
    centre = (p + Z * Z / (2 * n)) / denom
    demi = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / denom
    return (max(0.0, centre - demi), min(1.0, centre + demi))


def read_results(name: str) -> list[dict]:
    with (RESULTS / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def bar_panel(ax, labels, rates, los, his, counts, title, color, hatch_flags=None):
    x = range(len(labels))
    err = [[r - lo for r, lo in zip(rates, los)], [hi - r for r, hi in zip(rates, his)]]
    bars = ax.bar(x, rates, yerr=err, capsize=4, color=color, edgecolor="black", linewidth=0.6)
    if hatch_flags:
        for bar, flag in zip(bars, hatch_flags):
            if flag:
                bar.set_hatch("//")
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, rotation=20, ha="right", fontsize=8)
    ax.set_ylim(0, 1.18)
    ax.set_ylabel("Accuracy (95% CI)")
    ax.set_title(title, fontsize=9)
    for i, (r, k) in enumerate(zip(rates, counts)):
        ax.text(i, max(r + 0.05, 0.07), f"{r:.0%}\n(n={k})", ha="center", fontsize=7)
    ax.grid(axis="y", alpha=0.3, linewidth=0.5)


def main() -> None:
    acc = read_results("03_accuracy.csv")
    cols = read_results("11_columns.csv")
    data = json.loads(RAW.read_text(encoding="utf-8"))
    ext = {int(r["row_id"]): r for r in csv.DictReader(EXTRACTIONS.open(encoding="utf-8"))}

    figure_data: list[dict] = []

    def record(figure, group, n, rate, lo, hi):
        figure_data.append(
            {"figure": figure, "group": group, "n": n, "rate": f"{rate:.6f}",
             "ci_low": f"{lo:.6f}", "ci_high": f"{hi:.6f}"}
        )

    # --- figure 1 : exactitude par groupe
    sel = [
        ("code EC", "code_ec_4niveaux", "tous", "all"),
        ("code EC", "code_ec_4niveaux", "code_explicite=oui", "explicit"),
        ("code EC", "code_ec_4niveaux", "code_explicite=non", "not explicit"),
        ("EC class", "classe_ec", "tous", "all"),
        ("EC class", "classe_ec", "code_explicite=oui", "explicit"),
        ("EC class", "classe_ec", "code_explicite=non", "not explicit"),
    ]
    rows_by_key = {(r["metric"], r["group"]): r for r in acc}
    labels, rates, los, his, counts, colors = [], [], [], [], [], []
    for metric_label, metric, group, short in sel:
        r = rows_by_key[(metric, group)]
        v = float(r["rate"])
        labels.append(f"{metric_label}\n{short}")
        rates.append(v)
        los.append(float(r["ci_low"]))
        his.append(float(r["ci_high"]))
        counts.append(int(r["n"]))
        colors.append("#4C72B0" if metric_label == "code EC" else "#DD8452")
        record("fig1", f"{metric}/{group}", int(r["n"]), v, float(r["ci_low"]), float(r["ci_high"]))

    fig, ax = plt.subplots(figsize=(8, 4.2))
    bar_panel(ax, labels, rates, los, his, counts,
              "Accuracy by group: exact 4-level EC code vs EC class", colors)
    fig.tight_layout()
    fig.savefig(RESULTS / "13_fig1_accuracy_by_group.png", dpi=200)
    plt.close(fig)

    # --- figure 2 : par classe réelle
    sub = [r for r in acc if r["metric"] == "code_ec_4niveaux" and r["group"].startswith("classe_reelle=")]
    labels = [r["group"].split("=")[1] for r in sub]
    rates = [float(r["rate"]) for r in sub]
    los = [float(r["ci_low"]) for r in sub]
    his = [float(r["ci_high"]) for r in sub]
    counts = [int(r["n"]) for r in sub]
    flags = [n < SMALL_GROUP for n in counts]
    for r in sub:
        record("fig2", r["group"], int(r["n"]), float(r["rate"]), float(r["ci_low"]), float(r["ci_high"]))
    fig, ax = plt.subplots(figsize=(7, 3.8))
    bar_panel(ax, [f"class {c}" for c in labels], rates, los, his, counts,
              "Exact 4-level EC code accuracy by true EC class", "#55A868", flags)
    ax.text(0.99, 0.02, "hatched: fewer than 10 records", transform=ax.transAxes,
            ha="right", fontsize=7, style="italic")
    fig.tight_layout()
    fig.savefig(RESULTS / "13_fig2_accuracy_by_class.png", dpi=200)
    plt.close(fig)

    # --- figure 3 : copier vs interpréter
    kept = {"code_ec_copier", "nom_enzyme_interpreter", "type_preuve_6cat"}
    sub = [r for r in cols if r["group"] == "repondere_dataset_212" and r["metric"] in kept]
    labels = {"code_ec_copier": "EC code\n(copy)", "nom_enzyme_interpreter": "Enzyme name\n(interpret)",
              "type_preuve_6cat": "Evidence type\n(interpret)"}
    rates = [float(r["rate"]) for r in sub]
    los = [float(r["ci_low"]) for r in sub]
    his = [float(r["ci_high"]) for r in sub]
    counts = [int(r["n"]) for r in sub]
    for r in sub:
        record("fig3", r["metric"], int(r["n"]), float(r["rate"]), float(r["ci_low"]), float(r["ci_high"]))
    fig, ax = plt.subplots(figsize=(6, 4))
    bar_panel(ax, [labels[r["metric"]] for r in sub], rates, los, his, counts,
              "Copy columns vs interpret columns (200 annotated texts, reweighted)",
              ["#4C72B0", "#4C72B0", "#C44E52"])
    fig.tight_layout()
    fig.savefig(RESULTS / "13_fig3_copy_vs_interpret.png", dpi=200)
    plt.close(fig)

    # --- figure 4 : longueur et erreur (quintiles)
    lengths, errors = [], []
    for rid, rec in enumerate(data, 1):
        first = rec["label"].split(",")[0][2:]
        lengths.append((len(rec["solution"]), rid))
        errors.append(0 if ext[rid]["code_ec"].strip() == first else 1)
    order = sorted(range(len(lengths)), key=lambda i: lengths[i][0])
    n = len(order)
    bounds = [round(n * q / 5) for q in range(6)]
    labels, rates, los, his, counts = [], [], [], [], []
    for q in range(5):
        idx = order[bounds[q]:bounds[q + 1]]
        k = sum(errors[i] for i in idx)
        lo, hi = wilson(k, len(idx))
        labels.append(f"Q{q + 1}\n{lengths[idx[0]][0]}–{lengths[idx[-1]][0]} ch")
        rates.append(k / len(idx))
        los.append(lo)
        his.append(hi)
        counts.append(len(idx))
        record("fig4", f"length_quintile_{q + 1}", len(idx), k / len(idx), lo, hi)
    fig, ax = plt.subplots(figsize=(7, 3.8))
    bar_panel(ax, labels, rates, los, his, counts,
              "EC code error rate by text length quintile", "#C44E52")
    fig.tight_layout()
    fig.savefig(RESULTS / "13_fig4_length_and_error.png", dpi=200)
    plt.close(fig)

    with (RESULTS / "13_figure_data.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["figure", "group", "n", "rate", "ci_low", "ci_high"])
        w.writeheader()
        w.writerows(figure_data)

    print(f"Figures écrites : 4 PNG dans {RESULTS}/")
    for name in sorted(RESULTS.glob("13_fig*.png")):
        print(f"  {name.name} ({name.stat().st_size // 1024} Ko)")
    print(f"Écrit : {RESULTS / '13_figure_data.csv'} ({len(figure_data)} lignes)")
    print("Aucun appel au modèle.")


if __name__ == "__main__":
    main()
