"""11_interpreting.py — colonnes « copier » vs colonnes « interpréter » (aucun appel au modèle).

Rôle
----
Étape 11 de `plan.md`. Sur les **200 textes annotés à la main** (référence faite avant
tout résultat de modèle), on compare trois colonnes :

| Type | Colonne | Référence |
|---|---|---|
| copier | `code_ec` | premier code du `label` |
| interpréter | `nom_enzyme` | `nom_enzyme_ref` + alias explicites (`name_aliases.csv`) |
| interpréter | `type_preuve` | `type_preuve_ref` (codebook §8) |

L'échantillon est **stratifié** (17 sans code + 183 avec code) : tout taux global est
**repondéré** `(195/212) × p_avec + (17/212) × p_sans`, jamais la moyenne simple des 200.
Le taux non repondéré est affiché, mais étiqueté « échantillon, non représentatif ».

Sorties
-------
- `results/11_columns.csv` : exactitude par colonne, par strate, repondérée, avec IC.
  `type_preuve` est donné en **6 catégories** (principal) et en **5 catégories**
  (sensibilité : `motif` + `site_actif` fusionnés).
- `results/11_comparisons.csv` : différences appariées copier − interpréter.
- `results/11_type_preuve_confusion.csv` : matrice de confusion de `type_preuve`.

Comparaison des noms
--------------------
Règle de `plan.md` (section « Règle de comparaison des noms d'enzymes ») : casse et
ponctuation ignorées, `protein`/`protéine` ignoré, article initial ignoré, alias
explicites acceptés, forme sans parenthèses et contenu des parenthèses acceptés, fusions
complètes (tous les composants requis). Tout autre écart = incorrect.
"""

from __future__ import annotations

import csv
import importlib.util
import json
import math
import random
import re
import unicodedata
from collections import Counter
from pathlib import Path

RAW = Path("data/raw/FunctionEC_212.json")
EXTRACTIONS = Path("data/derived/extractions.csv")
ANNOTATION = Path("data/derived/manual_annotation_200.csv")
ALIASES = Path("data/derived/name_aliases.csv")

OUT_COLUMNS = Path("results/11_columns.csv")
OUT_COMPARISONS = Path("results/11_comparisons.csv")
OUT_CONFUSION = Path("results/11_type_preuve_confusion.csv")

SEED = 42
N_BOOT = 10_000
Z = 1.959963984540054
SMALL_GROUP = 10
CATEGORIES = ["alignement", "domaine", "motif", "site_actif", "autre", "aucune"]


# --------------------------------------------------------------------------- utils


def load_sample_module():
    path = Path(__file__).with_name("05_sample.py")
    spec = importlib.util.spec_from_file_location("sample_05", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Impossible de charger {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def wilson(k: int, n: int) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    denom = 1 + Z * Z / n
    centre = (p + Z * Z / (2 * n)) / denom
    demi = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / denom
    return (max(0.0, centre - demi), min(1.0, centre + demi))


def percentile_ci(values: list[float], alpha: float = 0.05) -> tuple[float, float]:
    vals = sorted(values)
    lo = vals[int(math.floor(alpha / 2 * (len(vals) - 1)))]
    hi = vals[int(math.ceil((1 - alpha / 2) * (len(vals) - 1)))]
    return (lo, hi)


def exact_mcnemar(b: int, c: int) -> float:
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(0, k + 1)) / 2**n)


def fmt(x: float) -> str:
    return "" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.6f}"


# --------------------------------------------------------------------------- noms

LEADING = {"the", "a", "an"}
DROP_TOKENS = {"protein", "proteine", "protéine"}
FUSION_RE = re.compile(r",|;|&|\band\b|\+")
PUNCT_RE = re.compile(r"[^a-z0-9]+")


def strip_accents(text: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c)
    )


def norm_name(text: str) -> str:
    """Casse, ponctuation, accents, `protein`, article initial : tout est neutralisé."""
    s = strip_accents(text.lower())
    s = PUNCT_RE.sub(" ", s)
    tokens = [t for t in s.split() if t not in DROP_TOKENS]
    while tokens and tokens[0] in LEADING:
        tokens.pop(0)
    return " ".join(tokens)


CONNECTOR_RE = re.compile(r",?\s*(?:also known as|also called|a\.?k\.?a\.?|formerly)\b.*", re.I)
FROM_RE = re.compile(r"\s+from\s+.*", re.I)


def main_name(text: str) -> str:
    """Nom principal : avant la première virgule, parenthèse ou glose du texte."""
    s = CONNECTOR_RE.sub("", text)
    s = FROM_RE.sub("", s)
    s = re.sub(r"\([^)]*\)", " ", s)
    s = s.split(",")[0]
    return norm_name(s)


def name_forms(text: str) -> list[str]:
    """Formes acceptées : nom principal, nom entier, contenu des parenthèses."""
    forms = {norm_name(text), main_name(text)}
    for inner in re.findall(r"\(([^)]*)\)", text):
        forms.add(norm_name(inner))
        for part in re.split(r"[,/]", inner):
            forms.add(norm_name(part))
    return [f for f in forms if f]


def name_matches(extracted: str, ref: str, aliases: list[str]) -> bool:
    """Le nom extrait désigne-t-il la même enzyme que la référence (règle du plan) ?

    Règle retenue, stricte dans un sens : le nom du modèle doit **contenir tous les mots**
    du nom de référence (ordre libre à l'intérieur du nom). Un nom plus vague
    (`kinase` au lieu de `histidine kinase`) est donc incorrect ; un nom plus précis ou
    accompagné d'un identifiant entre parenthèses reste correct.
    """
    got_tokens = set(norm_name(extracted).split())
    if not got_tokens:
        return False
    for text in [ref, *aliases]:
        ref_tokens = set(main_name(text).split())
        if not ref_tokens:
            continue
        if ref_tokens <= got_tokens:
            return True

    # Fusions : tous les composants requis, ordre libre (séparateurs , ; & and +).
    ref_parts = [norm_name(p) for p in FUSION_RE.split(ref) if norm_name(p)]
    if len(ref_parts) >= 2:
        got_parts = [norm_name(p) for p in FUSION_RE.split(extracted) if norm_name(p)]
        if sorted(got_parts) == sorted(ref_parts):
            return True
        # "TNNI3K-FPGT" : tiret comme séparateur de fusion, seulement entre deux jetons.
        if len(ref_parts) == 2 and "-" in extracted:
            got_parts = [norm_name(p) for p in extracted.split("-") if norm_name(p)]
            if sorted(got_parts) == sorted(ref_parts):
                return True
    return False


# --------------------------------------------------------------------------- données


def main() -> None:
    sample_mod = load_sample_module()

    data = json.loads(RAW.read_text(encoding="utf-8"))
    ext = {int(r["row_id"]): r for r in csv.DictReader(EXTRACTIONS.open(encoding="utf-8"))}
    anno = {int(r["row_id"]): r for r in csv.DictReader(ANNOTATION.open(encoding="utf-8-sig"))}

    aliases: dict[int, list[str]] = {}
    for row in csv.DictReader(ALIASES.open(encoding="utf-8-sig")):
        aliases.setdefault(int(row["row_id"]), []).append(row["alias"])

    print(f"Textes annotés : {len(anno)} | extractions : {len(ext)} | alias : {sum(map(len, aliases.values()))}")

    rows = []
    for rid, a in anno.items():
        rec = data[rid - 1]
        first = rec["label"].split(",")[0][2:]
        e = ext[rid]
        nom_ref = a["nom_enzyme_ref"].strip()
        nom_present = a["nom_present"].strip()
        tp_ref = a["type_preuve_ref"].strip()

        # Nom : si l'annotation dit qu'il n'y a pas de nom, « non trouvé » est correct.
        if nom_present == "non":
            nom_ok = e["nom_enzyme"].strip() == "non trouvé"
        else:
            nom_ok = name_matches(e["nom_enzyme"], nom_ref, aliases.get(rid, []))

        # Type de preuve : « non trouvé » correct si l'annotation est « aucune ».
        tp_ext = e["type_preuve"].strip()
        tp_ok = tp_ext == tp_ref or (tp_ext == "non trouvé" and tp_ref == "aucune")

        rows.append(
            {
                "row_id": rid,
                "stratum": "sans_code" if not sample_mod.has_explicit_code(rec) else "avec_code",
                "code_ok": int(e["code_ec"].strip() == first),
                "nom_ok": int(nom_ok),
                "tp_ok": int(tp_ok),
                "tp_ok_5": int(
                    ("motif" if tp_ext in ("motif", "site_actif") else tp_ext)
                    == ("motif" if tp_ref in ("motif", "site_actif") else tp_ref)
                    or (tp_ext == "non trouvé" and tp_ref == "aucune")
                ),
                "nom_extrait": e["nom_enzyme"].strip(),
                "nom_ref": nom_ref,
                "nom_present": nom_present,
                "tp_ext": tp_ext,
                "tp_ref": tp_ref,
            }
        )

    n_avec = sum(1 for r in rows if r["stratum"] == "avec_code")
    n_sans = len(rows) - n_avec
    print(f"Strates : avec code {n_avec} | sans code {n_sans}")
    print(f"Lignes supprimées : 0")

    N_avec = sum(1 for rid in range(1, len(data) + 1) if sample_mod.has_explicit_code(data[rid - 1]))
    N_sans = len(data) - N_avec
    N = len(data)

    out: list[dict] = []
    rng = random.Random(SEED)

    def stratum_stats(flag: str, subset: list[dict]) -> tuple[float, float, int, int]:
        avec = [r for r in subset if r["stratum"] == "avec_code"]
        sans = [r for r in subset if r["stratum"] == "sans_code"]
        p_avec = sum(r[flag] for r in avec) / len(avec) if avec else float("nan")
        p_sans = sum(r[flag] for r in sans) / len(sans) if sans else float("nan")
        return p_avec, p_sans, len(avec), len(sans)

    def add(metric, group, subset, k, n, rate, lo, hi, method, note=""):
        out.append(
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

    for metric, flag in (
        ("code_ec_copier", "code_ok"),
        ("nom_enzyme_interpreter", "nom_ok"),
        ("type_preuve_6cat", "tp_ok"),
        ("type_preuve_5cat_sensibilite", "tp_ok_5"),
    ):
        k = sum(r[flag] for r in rows)
        lo, hi = wilson(k, len(rows))
        add(metric, "echantillon_200_non_repondere", rows, k, len(rows), k / len(rows), lo, hi,
            "wilson", "échantillon stratifié : non représentatif du dataset")

        for lab, sub in (
            ("avec_code", [r for r in rows if r["stratum"] == "avec_code"]),
            ("sans_code", [r for r in rows if r["stratum"] == "sans_code"]),
        ):
            k2 = sum(r[flag] for r in sub)
            lo2, hi2 = wilson(k2, len(sub))
            add(metric, lab, sub, k2, len(sub), k2 / len(sub), lo2, hi2, "wilson",
                f"groupe < {SMALL_GROUP} : taux instable" if len(sub) < SMALL_GROUP else "")

        p_avec, p_sans, _, _ = stratum_stats(flag, rows)
        est = (N_avec / N) * p_avec + (N_sans / N) * p_sans
        avec = [r for r in rows if r["stratum"] == "avec_code"]
        sans = [r for r in rows if r["stratum"] == "sans_code"]
        draws = []
        for _ in range(N_BOOT):
            a = rng.choices(avec, k=len(avec))
            s = rng.choices(sans, k=len(sans))
            draws.append(
                (N_avec / N) * sum(r[flag] for r in a) / len(a)
                + (N_sans / N) * sum(r[flag] for r in s) / len(s)
            )
        lo3, hi3 = percentile_ci(draws)
        add(metric, "repondere_dataset_212", rows, round(est * len(rows)), len(rows), est, lo3, hi3,
            f"bootstrap_stratifie_{N_BOOT}",
            f"({N_avec}/{N})×{p_avec:.4f} + ({N_sans}/{N})×{p_sans:.4f}")

    # Par catégorie annotée de type_preuve (6 catégories).
    for cat in CATEGORIES:
        sub = [r for r in rows if r["tp_ref"] == cat]
        if not sub:
            continue
        k = sum(r["tp_ok"] for r in sub)
        lo, hi = wilson(k, len(sub))
        add("type_preuve_6cat", f"type_preuve_ref={cat}", sub, k, len(sub), k / len(sub), lo, hi,
            "wilson", f"groupe < {SMALL_GROUP} : taux instable" if len(sub) < SMALL_GROUP else "")

    # Confusion type_preuve (6 catégories).
    confusion: Counter = Counter((r["tp_ref"], r["tp_ext"]) for r in rows)
    OUT_CONFUSION.parent.mkdir(parents=True, exist_ok=True)
    with OUT_CONFUSION.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["type_preuve_ref \\ extrait", *CATEGORIES, "non trouvé", "total"])
        for ref in CATEGORIES:
            line = [confusion.get((ref, ext), 0) for ext in CATEGORIES]
            nt = confusion.get((ref, "non trouvé"), 0)
            w.writerow([ref, *line, nt, sum(line) + nt])
    print(f"Écrit : {OUT_CONFUSION}")

    # Comparaisons appariées copier − interpréter.
    comp: list[dict] = []
    base = [r for r in rows]

    def paired(name, flag_a, flag_b, method_boot=True):
        b = sum(1 for r in base if r[flag_a] and not r[flag_b])
        c = sum(1 for r in base if r[flag_b] and not r[flag_a])
        diff = (sum(r[flag_a] for r in base) - sum(r[flag_b] for r in base)) / len(base)
        if method_boot:
            diffs = []
            for _ in range(N_BOOT):
                draw = rng.choices(base, k=len(base))
                diffs.append(
                    sum(r[flag_a] for r in draw) / len(draw) - sum(r[flag_b] for r in draw) / len(draw)
                )
            lo, hi = percentile_ci(diffs)
            method = f"bootstrap_apparie_{N_BOOT}"
        else:
            lo, hi, method = float("nan"), float("nan"), ""
        comp.append(
            {
                "comparison": name,
                "n": len(base),
                "rate_a": fmt(sum(r[flag_a] for r in base) / len(base)),
                "rate_b": fmt(sum(r[flag_b] for r in base) / len(base)),
                "diff": fmt(diff),
                "ci_low": fmt(lo),
                "ci_high": fmt(hi),
                "method": method,
                "note": (
                    f"McNemar exact : a juste/b faux = {b}, b juste/a faux = {c}, "
                    f"p = {exact_mcnemar(b, c):.4g}"
                ),
            }
        )

    paired("code_ec − nom_enzyme", "code_ok", "nom_ok")
    paired("code_ec − type_preuve (6 cat.)", "code_ok", "tp_ok")
    paired("nom_enzyme − type_preuve (6 cat.)", "nom_ok", "tp_ok")

    OUT_COLUMNS.parent.mkdir(parents=True, exist_ok=True)
    with OUT_COLUMNS.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["metric", "group", "n", "correct", "rate", "ci_low", "ci_high", "ci_method", "note"],
        )
        w.writeheader()
        w.writerows(out)
    print(f"Écrit : {OUT_COLUMNS} ({len(out)} lignes)")

    with OUT_COMPARISONS.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["comparison", "n", "rate_a", "rate_b", "diff", "ci_low", "ci_high", "method", "note"],
        )
        w.writeheader()
        w.writerows(comp)
    print(f"Écrit : {OUT_COMPARISONS} ({len(comp)} lignes)")

    # --- diagnostics lisibles (pas un fichier de résultats : contrôle de l'agent)
    print("\nNoms jugés incorrects (à relire) :")
    for r in rows:
        if not r["nom_ok"]:
            print(f"  row {r['row_id']:>3} | extrait: {r['nom_extrait'][:60]!r} | "
                  f"réf: {r['nom_ref'][:60]!r}")
    print(f"  total : {sum(1 for r in rows if not r['nom_ok'])}")

    print("\nType_preuve : erreurs les plus fréquentes")
    for (ref, got), n in confusion.most_common():
        if ref != got and got != "non trouvé":
            print(f"  réf {ref:<10} -> extrait {got:<10} : {n}")

    print("\nRécapitulatif (200, non repondéré)")
    for metric, flag in (("code_ec", "code_ok"), ("nom_enzyme", "nom_ok"),
                         ("type_preuve", "tp_ok"), ("type_preuve 5 cat", "tp_ok_5")):
        k = sum(r[flag] for r in rows)
        print(f"  {metric:<20} {k}/{len(rows)} = {k/len(rows):.1%}")
    print("Aucune ligne supprimée. Aucun appel au modèle.")


if __name__ == "__main__":
    main()
