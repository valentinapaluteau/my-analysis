"""12_ceiling.py — plafond atteignable quand le code EC n'est pas écrit (aucun appel au modèle).

Rôle
----
Étape 12 de `plan.md`, point 4 de « ce qui me contredirait » : le modèle retrouve-t-il le
bon code alors qu'il n'est **pas** écrit dans `solution` ? Si oui, ce n'est plus de
l'extraction : c'est une connaissance externe, ou une fuite d'information.

Méthode
-------
On prend les **17** enregistrements dont le texte ne contient aucun des codes du `label`
(définition `has_explicit_code` de `05_sample.py`, importée). Pour chacun :

- le code extrait est-il **le bon** (premier code du `label`) ?
- à défaut, est-il **écrit dans le texte** (autre code réellement présent) ?
- à défaut, est-il **absent du texte et du `label`** (invention) ?

Sortie : `results/12_ceiling.csv`.
"""

from __future__ import annotations

import csv
import importlib.util
import json
import math
import re
from pathlib import Path

RAW = Path("data/raw/FunctionEC_212.json")
EXTRACTIONS = Path("data/derived/extractions.csv")
OUT = Path("results/12_ceiling.csv")

Z = 1.959963984540054
CODE_RE = re.compile(r"^\d+\.\d+\.\d+\.\d+$")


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


def main() -> None:
    sample_mod = load_sample_module()
    data = json.loads(RAW.read_text(encoding="utf-8"))
    ext = {int(r["row_id"]): r for r in csv.DictReader(EXTRACTIONS.open(encoding="utf-8"))}

    sans_code = [i for i, rec in enumerate(data, 1) if not sample_mod.has_explicit_code(rec)]
    avec_code = [i for i, rec in enumerate(data, 1) if sample_mod.has_explicit_code(rec)]
    print(f"Enregistrements : {len(data)} | avec code : {len(avec_code)} | sans code : {len(sans_code)}")
    print(f"Lignes supprimées : 0")

    correct, non_trouve, autre_code_ecrit, invente = [], [], [], []
    detail = []
    for rid in sans_code:
        rec = data[rid - 1]
        first = rec["label"].split(",")[0][2:]
        got = ext[rid]["code_ec"].strip()
        if got == first:
            correct.append(rid)
            kind = "correct"
        elif got == "non trouvé":
            non_trouve.append(rid)
            kind = "non trouvé"
        elif CODE_RE.match(got) and got in rec["solution"]:
            autre_code_ecrit.append(rid)
            kind = "autre code écrit dans le texte"
        else:
            invente.append(rid)
            kind = "absent du texte et du label (invention)"
        detail.append((rid, first, got, kind))

    print("\nDétail des 17 textes sans code :")
    for rid, first, got, kind in detail:
        print(f"  row {rid:>3} | label {first:<10} | extrait {got:<10} | {kind}")

    def rate_row(metric, k, n, note=""):
        lo, hi = wilson(k, n)
        return {
            "metric": metric,
            "n": n,
            "count": k,
            "rate": f"{k / n:.6f}" if n else "",
            "ci_low": f"{lo:.6f}",
            "ci_high": f"{hi:.6f}",
            "ci_method": "wilson",
            "note": note,
        }

    out = [
        rate_row("textes_sans_code_explicite", len(sans_code), len(data),
                 "sous-ensemble défini par has_explicit_code (05_sample.py)"),
        rate_row("code_correct_sans_code", len(correct), len(sans_code),
                 "point 4 : si > 0, le modèle dépasse le texte"),
        rate_row("code_non_trouve_sans_code", len(non_trouve), len(sans_code),
                 "réponse correcte du point de vue de l'extraction"),
        rate_row("autre_code_ecrit_dans_le_texte", len(autre_code_ecrit), len(sans_code),
                 "le texte nomme un autre code que celui du label"),
        rate_row("code_invente_sans_code", len(invente), len(sans_code),
                 "absent du texte ET du label"),
    ]

    # Référence : exactitude quand le code est écrit.
    k_avec = sum(1 for rid in avec_code if ext[rid]["code_ec"].strip()
                 == data[rid - 1]["label"].split(",")[0][2:])
    out.append(rate_row("code_correct_avec_code", k_avec, len(avec_code),
                        "référence : plafond observé quand le code est écrit"))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    print(f"\nÉcrit : {OUT}")

    print(f"\nBilan : correct {len(correct)}/{len(sans_code)} | non trouvé {len(non_trouve)}"
          f" | autre code écrit {len(autre_code_ecrit)} | inventé {len(invente)}")
    print(f"          avec code écrit : {k_avec}/{len(avec_code)} = {k_avec/len(avec_code):.1%}")
    print("Aucune ligne supprimée. Aucun appel au modèle.")


if __name__ == "__main__":
    main()
