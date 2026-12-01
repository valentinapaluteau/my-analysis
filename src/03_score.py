"""03_score.py — exactitude de l'extraction contre le `label` (aucun appel au modèle).

Rôle
----
Étape 3 de `plan.md`. Pour chaque réponse du modèle, on compare :

- le **code EC à 4 niveaux** (nombre principal du rapport) au **premier code** du `label` ;
- la **classe EC** (premier chiffre) au premier chiffre de ce même premier code.

Le `label` n'est lu **qu'ici**, après l'extraction, jamais pendant.

Ce que le script écrit
----------------------
- `results/03_accuracy.csv` : exactitude + IC à 95 %, global, par classe EC réelle,
  par `code_explicite`, par multi-label, plus le taux repondéré de l'échantillon de 200
  (contrôle de cohérence) et les taux de « non trouvé ».
- `results/03_comparisons.csv` : différences entre groupes avec IC.
- `results/03_text_label_disagreements.csv` : cas où le code extrait est réellement écrit
  dans le texte mais diffère du `label`, et contrôle des codes inventés.

Règles
------
- Aucune ligne n'est supprimée : une réponse « non trouvé » est une **erreur** pour le code.
- Un code extrait écrit dans le texte mais différent du `label` reste une **erreur** face
  au `label`, mais il est listé à part : ce n'est pas une invention.
- Aucune moyenne simple sur les 200 : le taux global de l'échantillon est repondéré
  `(195/212) × p_avec + (17/212) × p_sans`.
- Groupes de moins de 10 enregistrements signalés dans la colonne `note`.
- Aucun test causal, aucune régression.

Graine du bootstrap : 42, 10 000 tirages (fixée dans `plan.md`).
"""

from __future__ import annotations

import csv
import importlib.util
import json
import math
import random
import re
from collections import Counter
from pathlib import Path

RAW = Path("data/raw/FunctionEC_212.json")
EXTRACTIONS = Path("data/derived/extractions.csv")
ANNOTATION_200 = Path("data/derived/manual_annotation_200.csv")

OUT_ACCURACY = Path("results/03_accuracy.csv")
OUT_COMPARISONS = Path("results/03_comparisons.csv")
OUT_DISAGREEMENTS = Path("results/03_text_label_disagreements.csv")

SEED = 42
N_BOOT = 10_000
Z = 1.959963984540054  # quantile normal à 95 %
SMALL_GROUP = 10
CODE_RE = re.compile(r"^\d+\.\d+\.\d+\.\d+$")

CLASSES = ["1", "2", "3", "4", "5", "6", "7"]


# --------------------------------------------------------------------------- utils


def load_sample_module():
    """Charge 05_sample.py pour réutiliser `has_explicit_code` (une seule définition)."""
    path = Path(__file__).with_name("05_sample.py")
    spec = importlib.util.spec_from_file_location("sample_05", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Impossible de charger {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def wilson(k: int, n: int) -> tuple[float, float]:
    """Intervalle de Wilson à 95 % pour une proportion."""
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    denom = 1 + Z * Z / n
    centre = (p + Z * Z / (2 * n)) / denom
    demi = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / denom
    return (max(0.0, centre - demi), min(1.0, centre + demi))


def newcombe(k1: int, n1: int, k2: int, n2: int) -> tuple[float, float]:
    """IC à 95 % de p1 − p2 par la méthode hybride de Newcombe (score, non apparié)."""
    p1, p2 = k1 / n1, k2 / n2
    l1, u1 = wilson(k1, n1)
    l2, u2 = wilson(k2, n2)
    diff = p1 - p2
    bas = diff - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2)
    haut = diff + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)
    return (bas, haut)


def percentile_ci(values: list[float], alpha: float = 0.05) -> tuple[float, float]:
    """IC percentile (2,5 % / 97,5 %) d'une distribution bootstrap."""
    vals = sorted(values)
    lo = vals[int(math.floor(alpha / 2 * (len(vals) - 1)))]
    hi = vals[int(math.ceil((1 - alpha / 2) * (len(vals) - 1)))]
    return (lo, hi)


def fmt(x: float) -> str:
    return "" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.6f}"


def exact_mcnemar(b: int, c: int) -> float:
    """p-value exacte bilatérale du test de McNemar (binomiale, p = 0,5)."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    prob = sum(math.comb(n, i) for i in range(0, k + 1)) / 2**n
    return min(1.0, 2 * prob)


# --------------------------------------------------------------------------- données


def parse_label(label: str) -> tuple[str, list[str]]:
    """Retourne (premier code sans préfixe EC, liste de tous les codes sans préfixe)."""
    codes = [c.strip()[2:] for c in label.split(",")]
    return codes[0], codes


def main() -> None:
    sample_mod = load_sample_module()

    data = json.loads(RAW.read_text(encoding="utf-8"))
    print(f"Enregistrements lus (lecture seule) : {len(data)}")

    rows = list(csv.DictReader(EXTRACTIONS.open(encoding="utf-8")))
    print(f"Extractions lues : {len(rows)} lignes")

    by_id = {int(r["row_id"]): r for r in rows}
    missing = sorted(set(range(1, len(data) + 1)) - set(by_id))
    extra = sorted(set(by_id) - set(range(1, len(data) + 1)))
    print(f"row_id 1..{len(data)} présents : {len(by_id)} | manquants : {missing or 'aucun'}")
    if extra:
        print(f"row_id hors dataset (ignorés) : {extra}")
    if missing:
        raise SystemExit(f"Arrêt : extractions manquantes pour {missing}. Aucune ligne n'est imputée.")
    print(f"Lignes supprimées : 0 (aucune imputation, aucune exclusion)")

    # Échantillon de 200 annoté à la main : sert uniquement au contrôle repondéré.
    anno_ids = []
    if ANNOTATION_200.exists():
        with ANNOTATION_200.open(encoding="utf-8-sig", newline="") as f:
            anno_ids = [int(r["row_id"]) for r in csv.DictReader(f)]
    print(f"Échantillon annoté (200) lu : {len(anno_ids)} row_id")

    records = []
    for rid in range(1, len(data) + 1):
        rec = data[rid - 1]
        first, all_codes = parse_label(rec["label"])
        ext = by_id[rid]
        rec_out = {
            "row_id": rid,
            "solution": rec["solution"],
            "premier_code": first,
            "tous_codes": all_codes,
            "classe_reelle": first[0],
            "multi_label": len(all_codes) > 1,
            "explicite": sample_mod.has_explicit_code(rec),
            "code_ec": ext["code_ec"].strip(),
            "classe_ec": ext["classe_ec"].strip(),
            "nom_enzyme": ext["nom_enzyme"].strip(),
        }
        rec_out["code_ok"] = rec_out["code_ec"] == first
        rec_out["classe_ok"] = rec_out["classe_ec"] == rec_out["classe_reelle"]
        rec_out["code_ok_any"] = rec_out["code_ec"] in all_codes
        rec_out["code_dans_texte"] = (
            bool(CODE_RE.match(rec_out["code_ec"]))
            and rec_out["code_ec"] in rec_out["solution"]
        )
        # Variante plus stricte de `code_explicite` : c'est le PREMIER code du label,
        # celui qui sert de référence, qui est écrit (ou non) dans le texte.
        rec_out["premier_dans_texte"] = first in rec_out["solution"]
        # Nombre de codes EC distincts écrits dans le texte : 0, 1, ou 2 et plus.
        codes_texte = set(re.findall(r"\b\d+\.\d+\.\d+\.\d+\b", rec_out["solution"]))
        rec_out["nb_codes_texte"] = len(codes_texte)
        records.append(rec_out)

    print("\nContrôles de cohérence")
    n_ok_code = sum(r["code_ok"] for r in records)
    n_ok_classe = sum(r["classe_ok"] for r in records)
    print(f"  code EC exact (4 niveaux) : {n_ok_code}/{len(records)}")
    print(f"  classe EC exacte          : {n_ok_classe}/{len(records)}")
    print(f"  code absent du texte ET du label (inventé) : "
          f"{sum(1 for r in records if not r['code_dans_texte'] and r['code_ec'] not in r['tous_codes'] and CODE_RE.match(r['code_ec']))}")
    print(f"  code écrit dans le texte mais ≠ premier code du label : "
          f"{sum(1 for r in records if r['code_dans_texte'] and not r['code_ok'])}")

    # ------------------------------------------------------------------ accuracy
    acc_rows: list[dict] = []

    def add(metric, group, subset, flag, method="wilson", rate=None, ci=None, note=""):
        n = len(subset)
        k = sum(int(r[flag]) for r in subset) if flag else 0
        if ci is None:
            lo, hi = wilson(k, n) if method == "wilson" else (float("nan"), float("nan"))
        else:
            lo, hi = ci
        if rate is None:
            rate = k / n if n else float("nan")
        if flag and n and k == n:
            note = (note + " ; " if note else "") + (
                "100 % : résultat inhabituel, à vérifier avant de conclure"
            )
        acc_rows.append(
            {
                "metric": metric,
                "group": group,
                "n": n,
                "correct": k,
                "rate": fmt(rate),
                "ci_low": fmt(lo),
                "ci_high": fmt(hi),
                "ci_method": method,
                "note": note,
            }
        )

    def small(n: int) -> str:
        return f"groupe < {SMALL_GROUP} : taux instable, ne pas interpréter seul" if 0 < n < SMALL_GROUP else ""

    # Global, strates, classes réelles, multi-label : code EC et classe.
    for metric, flag in (("code_ec_4niveaux", "code_ok"), ("classe_ec", "classe_ok")):
        add(metric, "tous", records, flag)
        for lab, sub in (
            ("code_explicite=oui", [r for r in records if r["explicite"]]),
            ("code_explicite=non", [r for r in records if not r["explicite"]]),
            ("multi_label=oui", [r for r in records if r["multi_label"]]),
            ("multi_label=non", [r for r in records if not r["multi_label"]]),
        ):
            add(metric, lab, sub, flag, note=small(len(sub)))
        for c in CLASSES:
            sub = [r for r in records if r["classe_reelle"] == c]
            add(metric, f"classe_reelle={c}", sub, flag, note=small(len(sub)))
        # Décomposition : le PREMIER code du label est-il écrit dans le texte ?
        for lab, sub in (
            ("premier_code_ecrit=oui", [r for r in records if r["premier_dans_texte"]]),
            ("premier_code_ecrit=non", [r for r in records if not r["premier_dans_texte"]]),
        ):
            add(metric, lab, sub, flag, note=small(len(sub)))
        # Nombre de codes EC distincts écrits dans le texte.
        for lab, sub in (
            ("codes_ec_dans_texte=0", [r for r in records if r["nb_codes_texte"] == 0]),
            ("codes_ec_dans_texte=1", [r for r in records if r["nb_codes_texte"] == 1]),
            ("codes_ec_dans_texte=2+", [r for r in records if r["nb_codes_texte"] >= 2]),
        ):
            note = small(len(sub))
            if flag == "code_ok" and sub and all(r[flag] for r in sub):
                note = (note + " ; " if note else "") + (
                    "100 % : résultat inhabituel, à vérifier avant de conclure"
                )
            add(metric, lab, sub, flag, note=note)

    # Sensibilité multi-label : le code extrait est l'un quelconque des codes du label.
    add("code_ec_sensibilite_nimporte_quel_code", "tous", records, "code_ok_any",
        note="contrôle de robustesse, pas le nombre principal")

    # Taux de « non trouvé ».
    non_trouve = [r for r in records if r["code_ec"] == "non trouvé"]
    add("taux_code_non_trouve", "tous", records, None,
        rate=len(non_trouve) / len(records), ci=wilson(len(non_trouve), len(records)),
        note="réponse du modèle, comptée en erreur pour le code")
    sub = [r for r in records if not r["explicite"]]
    k = sum(1 for r in sub if r["code_ec"] == "non trouvé")
    add("taux_code_non_trouve", "code_explicite=non", sub, None,
        rate=k / len(sub), ci=wilson(k, len(sub)), note=small(len(sub)))
    sub = [r for r in records if r["explicite"]]
    k = sum(1 for r in sub if r["code_ec"] == "non trouvé")
    add("taux_code_non_trouve", "code_explicite=oui", sub, None,
        rate=k / len(sub), ci=wilson(k, len(sub)))
    k = sum(1 for r in records if r["nom_enzyme"] == "non trouvé")
    add("taux_nom_non_trouve", "tous", records, None,
        rate=k / len(records), ci=wilson(k, len(records)),
        note="1 seul cas, correct (nom seulement hypothétique)")

    # Contrôle : aucun code inventé (critère 4 de « ce qui me contredirait »).
    inventes = [
        r for r in records
        if CODE_RE.match(r["code_ec"])
        and not r["code_dans_texte"]
        and r["code_ec"] not in r["tous_codes"]
    ]
    add("code_invente", "tous", records, None,
        rate=len(inventes) / len(records), ci=wilson(len(inventes), len(records)),
        note="code extrait absent du texte ET de tout code du label ; 0 attendu")

    # Taux repondéré de l'échantillon de 200 (contrôle de cohérence, pas le nombre principal).
    if anno_ids:
        anno = [r for r in records if r["row_id"] in set(anno_ids)]
        avec = [r for r in anno if r["explicite"]]
        sans = [r for r in anno if not r["explicite"]]
        N_avec = sum(1 for r in records if r["explicite"])
        N_sans = sum(1 for r in records if not r["explicite"])
        N = len(records)
        rng = random.Random(SEED)
        print(f"\nÉchantillon de 200 : {len(anno)} lignes ({len(avec)} avec code, {len(sans)} sans code)")
        print(f"Population : N_avec={N_avec}, N_sans={N_sans}, N={N}")
        for metric, flag in (("code_ec_4niveaux", "code_ok"), ("classe_ec", "classe_ok")):
            p_avec = sum(int(r[flag]) for r in avec) / len(avec)
            p_sans = sum(int(r[flag]) for r in sans) / len(sans)
            est = (N_avec / N) * p_avec + (N_sans / N) * p_sans
            draws = []
            for _ in range(N_BOOT):
                a = rng.choices(avec, k=len(avec))
                s = rng.choices(sans, k=len(sans))
                draws.append(
                    (N_avec / N) * sum(int(r[flag]) for r in a) / len(a)
                    + (N_sans / N) * sum(int(r[flag]) for r in s) / len(s)
                )
            lo, hi = percentile_ci(draws)
            acc_rows.append(
                {
                    "metric": metric,
                    "group": "repondere_echantillon_200",
                    "n": len(anno),
                    "correct": "",
                    "rate": fmt(est),
                    "ci_low": fmt(lo),
                    "ci_high": fmt(hi),
                    "ci_method": f"bootstrap_stratifie_{N_BOOT}",
                    "note": (
                        f"contrôle de cohérence : ({N_avec}/{N})×{p_avec:.4f} + "
                        f"({N_sans}/{N})×{p_sans:.4f} ; aucune moyenne simple sur 200"
                    ),
                }
            )
            print(f"  {metric} repondéré : {est:.4f} [{lo:.4f} ; {hi:.4f}]")

    # ------------------------------------------------------------------ comparaisons
    comp_rows: list[dict] = []

    def add_comp(name, a, b, flag, method="newcombe", note=""):
        ka, kb = sum(int(r[flag]) for r in a), sum(int(r[flag]) for r in b)
        pa, pb = ka / len(a), kb / len(b)
        lo, hi = newcombe(ka, len(a), kb, len(b))
        comp_rows.append(
            {
                "comparison": name,
                "group_a": "oui",
                "n_a": len(a),
                "rate_a": fmt(pa),
                "group_b": "non",
                "n_b": len(b),
                "rate_b": fmt(pb),
                "diff": fmt(pa - pb),
                "ci_low": fmt(lo),
                "ci_high": fmt(hi),
                "method": method,
                "note": note,
            }
        )

    for metric, flag in (("code_ec_4niveaux", "code_ok"), ("classe_ec", "classe_ok")):
        add_comp(
            f"{metric} : code_explicite oui − non",
            [r for r in records if r["explicite"]],
            [r for r in records if not r["explicite"]],
            flag,
            note="Newcombe (score, non apparié) ; contradiction si IC contient 0 ou écart < 5 pts",
        )
        add_comp(
            f"{metric} : multi_label oui − non",
            [r for r in records if r["multi_label"]],
            [r for r in records if not r["multi_label"]],
            flag,
            note=small(sum(1 for r in records if r["multi_label"])),
        )
        add_comp(
            f"{metric} : premier code du label écrit oui − non",
            [r for r in records if r["premier_dans_texte"]],
            [r for r in records if not r["premier_dans_texte"]],
            flag,
            note="variante stricte de code_explicite (premier code seulement)",
        )

    # Comparaison appariée code vs classe sur les mêmes 212 enregistrements.
    b = sum(1 for r in records if r["code_ok"] and not r["classe_ok"])
    c = sum(1 for r in records if r["classe_ok"] and not r["code_ok"])
    rng = random.Random(SEED)
    diffs = []
    for _ in range(N_BOOT):
        draw = rng.choices(records, k=len(records))
        diffs.append(
            sum(int(r["code_ok"]) for r in draw) / len(draw)
            - sum(int(r["classe_ok"]) for r in draw) / len(draw)
        )
    lo, hi = percentile_ci(diffs)
    comp_rows.append(
        {
            "comparison": "code_ec_4niveaux − classe_ec (apparié)",
            "group_a": "code_ec_4niveaux",
            "n_a": len(records),
            "rate_a": fmt(n_ok_code / len(records)),
            "group_b": "classe_ec",
            "n_b": len(records),
            "rate_b": fmt(n_ok_classe / len(records)),
            "diff": fmt((n_ok_code - n_ok_classe) / len(records)),
            "ci_low": fmt(lo),
            "ci_high": fmt(hi),
            "method": f"bootstrap_apparie_{N_BOOT}",
            "note": (
                f"McNemar exact : code juste/classe fausse = {b}, classe juste/code faux = {c}, "
                f"p = {exact_mcnemar(b, c):.4g}"
            ),
        }
    )

    # ------------------------------------------------------------------ sorties
    OUT_ACCURACY.parent.mkdir(parents=True, exist_ok=True)
    with OUT_ACCURACY.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["metric", "group", "n", "correct", "rate", "ci_low", "ci_high", "ci_method", "note"],
        )
        w.writeheader()
        w.writerows(acc_rows)
    print(f"\nÉcrit : {OUT_ACCURACY} ({len(acc_rows)} lignes)")

    with OUT_COMPARISONS.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=[
                "comparison", "group_a", "n_a", "rate_a", "group_b", "n_b", "rate_b",
                "diff", "ci_low", "ci_high", "method", "note",
            ],
        )
        w.writeheader()
        w.writerows(comp_rows)
    print(f"Écrit : {OUT_COMPARISONS} ({len(comp_rows)} lignes)")

    with OUT_DISAGREEMENTS.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=[
                "row_id", "code_extrait", "premier_code_label", "tous_les_codes_label",
                "code_est_dans_le_label", "code_extrait_ecrit_dans_texte",
                "classe_extraite", "classe_reelle", "note",
            ],
        )
        w.writeheader()
        n_dis = 0
        n_multi = 0
        for r in records:
            if r["code_ec"] == "non trouvé" or r["code_ok"]:
                continue
            if not r["code_dans_texte"]:
                continue
            n_dis += 1
            dans_label = "oui" if r["code_ok_any"] else "non"
            if r["code_ok_any"]:
                n_multi += 1
                note = (
                    "code présent dans le label mais pas en premier : erreur selon la règle "
                    "du premier code, correct si l'on accepte n'importe quel code"
                )
            else:
                note = (
                    "le texte écrit ce code, le label en retient un autre : compté en erreur "
                    "face au label, mais le modèle n'a rien inventé"
                )
            w.writerow(
                {
                    "row_id": r["row_id"],
                    "code_extrait": r["code_ec"],
                    "premier_code_label": r["premier_code"],
                    "tous_les_codes_label": ",".join(r["tous_codes"]),
                    "code_est_dans_le_label": dans_label,
                    "code_extrait_ecrit_dans_texte": "oui",
                    "classe_extraite": r["classe_ec"],
                    "classe_reelle": r["classe_reelle"],
                    "note": note,
                }
            )
    print(f"Écrit : {OUT_DISAGREEMENTS} ({n_dis} ligne(s) dont {n_multi} multi-label)")

    print("\nRécapitulatif")
    print(f"  code EC exact    : {n_ok_code}/{len(records)} = {n_ok_code/len(records):.1%}")
    print(f"  classe EC exacte : {n_ok_classe}/{len(records)} = {n_ok_classe/len(records):.1%}")
    print(f"  non trouvé (code): {len(non_trouve)}/{len(records)}")
    print(f"  désaccords texte/label : {n_dis}")
    print("Aucun filtre, aucune suppression. Aucun appel au modèle.")


if __name__ == "__main__":
    main()
