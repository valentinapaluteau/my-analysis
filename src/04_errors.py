"""04_errors.py — les erreurs de code EC sont-elles structurées ? (aucun appel au modèle).

Rôle
----
Étape 4 de `plan.md`. On régresse l'**erreur de code EC** (1 = le code extrait diffère du
premier code du `label`, 0 = identique) sur les caractéristiques du texte :

- `code_explicite` (le code du label est écrit dans `solution`) ;
- `log(longueur_texte)` ;
- `multi_label` (le label contient plusieurs codes) ;
- `classe_reelle` (catégorielle, référence = classe 2, la plus fréquente).

Sortie : `results/04_model.csv` (coefficients, IC à 95 %, p-values, odds ratios, AUC,
pseudo-R² de McFadden, nombre d'événements, statut du modèle).

Point de méthode important
--------------------------
`code_explicite = non` donne **17 erreurs sur 17**. Un modèle logistique contenant cette
variable est donc en **séparation parfaite** : son coefficient n'est pas estimable et les
logiciels renvoient des valeurs artificiellement énormes. Le script **le détecte**, le
consigne (`status = separation`) et estime un **modèle réduit** sans cette variable, qui
reste interprétable. Les deux sont écrits dans le même fichier, avec le nombre
d'événements par paramètre.

Aucune ligne n'est supprimée, aucun test causal, aucune imputation.
"""

from __future__ import annotations

import csv
import importlib.util
import json
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

RAW = Path("data/raw/FunctionEC_212.json")
EXTRACTIONS = Path("data/derived/extractions.csv")
OUT = Path("results/04_model.csv")
OUT_TESTS = Path("results/04_tests_exacts.csv")

CODE_RE = re.compile(r"^\d+\.\d+\.\d+\.\d+$")
REF_CLASS = "2"


def load_sample_module():
    path = Path(__file__).with_name("05_sample.py")
    spec = importlib.util.spec_from_file_location("sample_05", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Impossible de charger {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def auc_score(y: np.ndarray, p: np.ndarray) -> float:
    """AUC par la statistique de rang de Mann-Whitney (pas de dépendance externe)."""
    pos = p[y == 1]
    neg = p[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    ranks = pd.Series(np.concatenate([pos, neg])).rank().to_numpy()
    return (ranks[: len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def build_frame() -> pd.DataFrame:
    sample_mod = load_sample_module()
    data = json.loads(RAW.read_text(encoding="utf-8"))
    ext = {int(r["row_id"]): r for r in csv.DictReader(EXTRACTIONS.open(encoding="utf-8"))}
    missing = sorted(set(range(1, len(data) + 1)) - set(ext))
    if missing:
        raise SystemExit(f"Arrêt : extractions manquantes pour {missing}.")
    rows = []
    for rid, rec in enumerate(data, 1):
        first = rec["label"].split(",")[0][2:]
        codes = re.findall(r"\b\d+\.\d+\.\d+\.\d+\b", rec["solution"])
        distinct_codes = set(codes)
        distinct_classes = {c.split(".")[0] for c in distinct_codes}
        rows.append(
            {
                "row_id": rid,
                "erreur": 0 if ext[rid]["code_ec"].strip() == first else 1,
                "code_explicite": 1 if sample_mod.has_explicit_code(rec) else 0,
                "log_longueur": math.log(len(rec["solution"])),
                "longueur": len(rec["solution"]),
                "multi_label": 1 if len(rec["label"].split(",")) > 1 else 0,
                "classe_reelle": first[0],
                "classe_3": 1 if first[0] == "3" else 0,
                "ambiguite": 1 if (len(distinct_codes) >= 2 or len(distinct_classes) >= 2) else 0,
            }
        )
    return pd.DataFrame(rows)


def fit(df: pd.DataFrame, predictors: list[str], name: str, note: str) -> list[dict]:
    """Ajuste un logit et renvoie une ligne par coefficient (+ une ligne de synthèse)."""
    X = df[predictors].copy()
    if "classe_reelle" in predictors:
        X = pd.concat(
            [X.drop(columns=["classe_reelle"]),
             pd.get_dummies(X["classe_reelle"], prefix="classe", drop_first=False)],
            axis=1,
        )
        # référence = classe 2 : on retire sa colonne, on garde les six autres.
        X = X.drop(columns=[f"classe_{REF_CLASS}"])
    X = sm.add_constant(X.astype(float))
    y = df["erreur"].astype(float)
    events = int(y.sum())

    # Détection de séparation : un prédicteur binaire avec 0 % ou 100 % d'erreurs.
    separation = []
    for col in predictors:
        if df[col].nunique() == 2:
            rates = df.groupby(col)["erreur"].mean()
            if (rates == 0).any() or (rates == 1).any():
                separation.append(col)

    try:
        model = sm.Logit(y, X).fit(disp=0, maxiter=200)
        converged = bool(model.mle_retvals.get("converged", True))
    except Exception as exc:  # noqa: BLE001 — on consigne au lieu de planter
        return [
            {
                "model": name,
                "term": "(echec)",
                "coef": "",
                "se": "",
                "ci_low": "",
                "ci_high": "",
                "p_value": "",
                "odds_ratio": "",
                "n": len(df),
                "events": events,
                "params": X.shape[1],
                "events_per_param": "",
                "auc": "",
                "mcfadden_r2": "",
                "status": "non_estimable",
                "note": f"{note} ; erreur : {type(exc).__name__}: {exc}",
            }
        ]

    pred = model.predict(X)
    auc = auc_score(y.to_numpy(), pred.to_numpy())
    r2 = model.prsquared
    if separation:
        status = "separation"
    elif not converged:
        status = "non_converge"
    else:
        status = "ok"

    out = []
    conf = model.conf_int()
    for term in X.columns:
        coef = float(model.params[term])
        lo, hi = float(conf.loc[term, 0]), float(conf.loc[term, 1])
        out.append(
            {
                "model": name,
                "term": term,
                "coef": f"{coef:.4f}",
                "se": f"{float(model.bse[term]):.4f}",
                "ci_low": f"{lo:.4f}",
                "ci_high": f"{hi:.4f}",
                "p_value": f"{float(model.pvalues[term]):.4g}",
                "odds_ratio": f"{math.exp(coef):.4g}",
                "n": len(df),
                "events": events,
                "params": X.shape[1],
                "events_per_param": f"{events / X.shape[1]:.1f}",
                "auc": f"{auc:.4f}",
                "mcfadden_r2": f"{r2:.4f}",
                "status": status,
                "note": note,
            }
        )
    out.append(
        {
            "model": name,
            "term": "(synthese)",
            "coef": "",
            "se": "",
            "ci_low": "",
            "ci_high": "",
            "p_value": "",
            "odds_ratio": "",
            "n": len(df),
            "events": events,
            "params": X.shape[1],
            "events_per_param": f"{events / X.shape[1]:.1f}",
            "auc": f"{auc:.4f}",
            "mcfadden_r2": f"{r2:.4f}",
            "status": status,
            "note": note,
        }
    )
    return out


def main() -> None:
    df = build_frame()
    print(f"Lignes : {len(df)} | erreurs de code : {int(df['erreur'].sum())}")
    print(f"Ligne(s) supprimée(s) : 0")
    print(f"code_explicite=non : {int(df.loc[df.code_explicite == 0, 'erreur'].sum())}"
          f"/{int((df.code_explicite == 0).sum())} erreurs")
    print(f"multi_label=oui    : {int(df.loc[df.multi_label == 1, 'erreur'].sum())}"
          f"/{int((df.multi_label == 1).sum())} erreurs")
    print("Erreurs par classe réelle :",
          {c: f"{int(g['erreur'].sum())}/{len(g)}"
           for c, g in df.groupby("classe_reelle")})

    rows: list[dict] = []
    rows += fit(
        df,
        ["code_explicite", "log_longueur", "multi_label", "classe_reelle"],
        "modele_complet_plan",
        "modèle prévu par plan.md ; code_explicite=non donne 17/17 erreurs → séparation",
    )
    rows += fit(
        df,
        ["log_longueur", "multi_label", "classe_reelle"],
        "modele_reduit_sans_code_explicite",
        "même spécification sans la variable séparante : reste non convergent (classes 5 et 6 sans erreur)",
    )
    rows += fit(
        df,
        ["log_longueur", "multi_label"],
        "modele_final_longueur_multilabel",
        "modèle estimable retenu : longueur + multi-label",
    )
    rows += fit(
        df,
        ["log_longueur", "multi_label", "classe_3"],
        "modele_final_plus_classe3",
        "choix à valider : ajoute « classe réelle = 3 » (classe au taux d'erreur le plus élevé, effectif suffisant)",
    )

    # Tests exacts : le plan les prévoit si les erreurs sont peu nombreuses (limites, §puissance).
    from scipy.stats import fisher_exact

    tests: list[dict] = []

    def fisher_row(name, a_mask, b_mask, note=""):
        a, b = df[a_mask], df[b_mask]
        ea, eb = int(a["erreur"].sum()), int(b["erreur"].sum())
        table = [[ea, len(a) - ea], [eb, len(b) - eb]]
        orr, p = fisher_exact(table)
        tests.append(
            {
                "comparison": name,
                "group_a": "oui",
                "n_a": len(a),
                "errors_a": ea,
                "rate_a": f"{ea / len(a):.4f}" if len(a) else "",
                "group_b": "non",
                "n_b": len(b),
                "errors_b": eb,
                "rate_b": f"{eb / len(b):.4f}" if len(b) else "",
                "odds_ratio": f"{orr:.4g}",
                "p_fisher": f"{p:.4g}",
                "note": note,
            }
        )

    fisher_row("code_explicite", df.code_explicite == 1, df.code_explicite == 0,
               "17/17 erreurs sans code écrit : séparation")
    fisher_row("multi_label", df.multi_label == 1, df.multi_label == 0)
    fisher_row("classe_reelle = 3", df.classe_3 == 1, df.classe_3 == 0)
    fisher_row("classe_reelle = 1", df.classe_reelle == "1", df.classe_reelle != "1")
    fisher_row("longueur > médiane", df.longueur > df.longueur.median(),
               df.longueur <= df.longueur.median())
    fisher_row("ambiguite (≥ 2 codes ou classes)", df.ambiguite == 1, df.ambiguite == 0)

    OUT_TESTS.parent.mkdir(parents=True, exist_ok=True)
    with OUT_TESTS.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(tests[0].keys()))
        w.writeheader()
        w.writerows(tests)
    print(f"Écrit : {OUT_TESTS} ({len(tests)} lignes)")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"Écrit : {OUT} ({len(rows)} lignes)")

    for r in rows:
        if r["term"] == "(synthese)":
            print(f"  {r['model']:<38} status={r['status']:<14} AUC={r['auc']} "
                  f"R2={r['mcfadden_r2']} événements/param={r['events_per_param']}")
    print("Aucun appel au modèle. data/raw/ intact.")


if __name__ == "__main__":
    main()
