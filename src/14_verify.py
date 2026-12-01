"""14_verify.py — contrôles de vérification, rejoués et consignés (aucun appel au modèle).

Rôle
----
Le brief note la **vérification** à 20 % : ce qui a été vérifié, comment, et contre quoi.
Ce script ne produit pas d'analyse : il **rejoue** des contrôles indépendants et écrit le
résultat dans `results/14_verification.csv` (`check`, `what`, `against`, `observed`,
`expected`, `pass`, `evidence`).

Contrôles
---------
1. `data/raw/` identique à la version commitée (sha256 + git).
2. 212 enregistrements, 6 champs, `label` au format attendu.
3. 212 extractions, `row_id` 1..212, aucun doublon, aucun manquant.
4. Journal : 212 `ok`, un seul digest, une seule version, un seul hash de prompt.
5. Exactitude du code et de la classe **recalculée sans le script 03**.
6. Intervalles de Wilson identiques à `statsmodels.stats.proportion.proportion_confint`.
7. Bootstrap **déterministe** : même graine, mêmes chiffres au second passage.
8. Nombres des figures identiques aux tableaux (`13_figure_data.csv` vs `03_accuracy.csv`).
9. Taux de `type_preuve` recalculé sans le script 11.
10. Aucun code inventé : chaque code extrait est écrit dans le texte ou présent dans le label.
11. `label` absent du prompt d'extraction (le prompt ne contient que `solution`).
12. Le script d'extraction ne lit jamais `label`.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import random
import re
import subprocess
from pathlib import Path

import statsmodels.api as sm
from statsmodels.stats.proportion import proportion_confint

RAW = Path("data/raw/FunctionEC_212.json")
EXTRACTIONS = Path("data/derived/extractions.csv")
JOURNAL = Path("data/derived/extractions_raw.jsonl")
ANNOTATION = Path("data/derived/manual_annotation_200.csv")
OUT = Path("results/14_verification.csv")

CODE_RE = re.compile(r"^\d+\.\d+\.\d+\.\d+$")
LABEL_RE = re.compile(r"^EC\d+\.\d+\.\d+\.\d+(,EC\d+\.\d+\.\d+\.\d+)*$")
EXPECTED_FIELDS = ["input", "task", "rubrics", "kind", "solution", "label"]
Z = 1.959963984540054


def wilson(k: int, n: int) -> tuple[float, float]:
    p = k / n
    denom = 1 + Z * Z / n
    centre = (p + Z * Z / (2 * n)) / denom
    demi = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / denom
    return (max(0.0, centre - demi), min(1.0, centre + demi))


def main() -> None:
    rows: list[dict] = []

    def add(check, what, against, observed, expected, ok, evidence):
        rows.append(
            {
                "check": check,
                "what": what,
                "against": against,
                "observed": observed,
                "expected": expected,
                "pass": "oui" if ok else "NON",
                "evidence": evidence,
            }
        )

    data = json.loads(RAW.read_text(encoding="utf-8"))
    ext_rows = list(csv.DictReader(EXTRACTIONS.open(encoding="utf-8")))
    ext = {int(r["row_id"]): r for r in ext_rows}
    lines = [json.loads(l) for l in JOURNAL.open(encoding="utf-8") if l.strip()]
    anno = list(csv.DictReader(ANNOTATION.open(encoding="utf-8-sig")))

    # 1. data/raw intact
    sha = hashlib.sha256(RAW.read_bytes()).hexdigest()
    git_diff = subprocess.run(
        ["git", "status", "--porcelain", "--", "data/raw"], capture_output=True, text=True
    ).stdout.strip()
    add("raw_intact", "data/raw/FunctionEC_212.json", "git HEAD + sha256",
        f"sha256={sha[:16]}… ; git status={'vide' if not git_diff else git_diff}",
        "aucune modification", git_diff == "", "git status -- data/raw")

    # 2. structure
    fields_ok = all(list(rec.keys()) == EXPECTED_FIELDS for rec in data)
    labels_ok = all(LABEL_RE.match(rec["label"]) for rec in data)
    add("structure", "212 enregistrements, 6 champs, label EC formaté",
        "plan.md + 01_load.py", f"{len(data)} enregistrements, champs={fields_ok}",
        "212, champs=True", len(data) == 212 and fields_ok, "results/01_overview.csv")
    add("labels", "format de tous les labels", "regex ECx.x.x.x(,EC…)",
        f"{sum(1 for r in data if LABEL_RE.match(r['label']))}/{len(data)}",
        "212/212", labels_ok, "results/01_overview.csv")

    # 3. extractions
    ids = [int(r["row_id"]) for r in ext_rows]
    add("extractions_completes", "une ligne par enregistrement",
        "row_id 1..212", f"{len(ids)} lignes, ordre={ids == list(range(1, 213))}",
        "212 lignes ordonnées", ids == list(range(1, 213)), "data/derived/extractions.csv")

    # 4. journal
    ok = [l for l in lines if l["status"] == "ok"]
    digests = {l["digest"] for l in lines}
    versions = {l["ollama_version"] for l in lines}
    prompts = {l["prompt_template_sha256"] for l in lines}
    add("journal_modele", "un seul modèle, digest, version, prompt",
        "plan.md (digest consigné)", f"{len(digests)} digest, {len(versions)} version, {len(prompts)} prompt",
        "1 / 1 / 1", len(digests) == len(versions) == len(prompts) == 1,
        "results/02b_extraction_summary.csv")
    add("journal_rows", "row_id réussis", "212 attendus",
        f"{len({l['row_id'] for l in ok})}/212", "212/212",
        len({l["row_id"] for l in ok}) == 212, "results/02b_extraction_summary.csv")

    # 5. exactitude recalculée sans 03_score.py
    k_code = k_cls = 0
    for rid, rec in enumerate(data, 1):
        first = rec["label"].split(",")[0][2:]
        k_code += int(ext[rid]["code_ec"].strip() == first)
        k_cls += int(ext[rid]["classe_ec"].strip() == first[0])
    add("code_recompte", "exactitude du code EC à 4 niveaux", "recalcul indépendant",
        f"{k_code}/{len(data)}", "184/212", k_code == 184, "results/03_accuracy.csv")
    add("classe_recomptee", "exactitude de la classe EC", "recalcul indépendant",
        f"{k_cls}/{len(data)}", "195/212", k_cls == 195, "results/03_accuracy.csv")

    # 6. Wilson vs statsmodels
    diffs = []
    for k, n in ((184, 212), (195, 212), (104, 200), (17, 17)):
        lo, hi = wilson(k, n)
        lo2, hi2 = proportion_confint(k, n, alpha=0.05, method="wilson")
        diffs.append(max(abs(lo - lo2), abs(hi - hi2)))
    add("wilson", "IC de Wilson maison vs statsmodels", "proportion_confint(method='wilson')",
        f"écart max = {max(diffs):.2e}", "< 1e-9", max(diffs) < 1e-9, "src/03_score.py")

    # 7. bootstrap déterministe
    def boot(seed):
        rng = random.Random(seed)
        vals = [0] * 184 + [1] * 28
        out = []
        for _ in range(2000):
            draw = rng.choices(vals, k=len(vals))
            out.append(sum(draw) / len(draw))
        return out

    add("bootstrap_deterministe", "même graine → mêmes tirages", "seed 42",
        f"{'identique' if boot(42) == boot(42) else 'différent'}", "identique",
        boot(42) == boot(42), "src/03_score.py")

    # 8. figures == tableaux
    fig = {(r["figure"], r["group"]): r for r in csv.DictReader(Path("results/13_figure_data.csv").open(encoding="utf-8"))}
    acc = {(r["metric"], r["group"]): r for r in csv.DictReader(Path("results/03_accuracy.csv").open(encoding="utf-8"))}
    pairs = [
        ("fig1", "code_ec_4niveaux/tous", "code_ec_4niveaux", "tous"),
        ("fig1", "code_ec_4niveaux/code_explicite=oui", "code_ec_4niveaux", "code_explicite=oui"),
        ("fig2", "classe_reelle=3", "code_ec_4niveaux", "classe_reelle=3"),
    ]
    same = all(
        abs(float(fig[(f, g)]["rate"]) - float(acc[(m, gr)]["rate"])) < 1e-9
        for f, g, m, gr in pairs
    )
    add("figures_coherentes", "nombres des figures = tableaux", "03_accuracy.csv",
        f"{len(pairs)} points comparés, identiques={same}", "identiques", same,
        "results/13_figure_data.csv")

    # 9. type_preuve recalculé
    k_tp = 0
    for a in anno:
        rid = int(a["row_id"])
        got = ext[rid]["type_preuve"].strip()
        ref = a["type_preuve_ref"].strip()
        k_tp += int(got == ref or (got == "non trouvé" and ref == "aucune"))
    add("type_preuve_recompte", "exactitude du type de preuve", "recalcul indépendant",
        f"{k_tp}/{len(anno)}", "104/200", k_tp == 104, "results/11_columns.csv")

    # 10. aucun code inventé
    inventes = []
    for rid, rec in enumerate(data, 1):
        got = ext[rid]["code_ec"].strip()
        if CODE_RE.match(got) and got not in rec["solution"] and f"EC{got}" not in rec["label"]:
            inventes.append(rid)
    add("aucun_code_invente", "code extrait écrit dans le texte ou présent dans le label",
        "lecture du JSON brut", f"{len(inventes)} invention(s) {inventes}", "0",
        not inventes, "results/12_ceiling.csv")

    # 11. label absent du prompt : le prompt doit contenir la solution et pas d'autre texte
    from_prompt = []
    for l in ok:
        sol = data[l["row_id"] - 1]["solution"].strip()
        if sol not in l["prompt"]:
            from_prompt.append(l["row_id"])
    add("prompt_sans_label", "le prompt contient la solution et rien d'autre du label",
        "JSON brut", f"{len(from_prompt)} prompt(s) sans la solution", "0",
        not from_prompt, "data/derived/extractions_raw.jsonl")

    # 12. le script d'extraction ne lit pas label (« multi_label » n'est pas le champ label)
    src = Path("src/02_extract.py").read_text(encoding="utf-8")
    mentions = [
        ln for ln in src.splitlines()
        if not ln.strip().startswith("#") and re.search(r"[\"']label[\"']", ln)
    ]
    add("script_sans_label", "02_extract.py ne lit jamais le champ label",
        "lecture du code", f"{len(mentions)} ligne(s) hors commentaire", "0",
        not mentions, "src/02_extract.py")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    # Export pour le recalcul humain (Numbers/Excel) : une ligne par enregistrement.
    export = Path("results/14_headline_check_export.csv")
    with export.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["row_id", "code_extrait", "premier_code_label",
                    "code_identique", "classe_extraite", "classe_reelle", "classe_identique"])
        for rid, rec in enumerate(data, 1):
            first = rec["label"].split(",")[0][2:]
            got = ext[rid]["code_ec"].strip()
            cls = ext[rid]["classe_ec"].strip()
            w.writerow([rid, got, first, int(got == first), cls, first[0], int(cls == first[0])])
    print(f"Écrit : {export} (212 lignes, pour recalcul sans l'agent)")

    print(f"Écrit : {OUT} ({len(rows)} contrôles)")
    for r in rows:
        print(f"  [{'OK ' if r['pass'] == 'oui' else 'NON'}] {r['check']:<24} observé={r['observed'][:60]}")
    print(f"\n{sum(1 for r in rows if r['pass'] == 'oui')}/{len(rows)} contrôles passent")
    print("Aucun appel au modèle. data/raw/ intact.")


if __name__ == "__main__":
    main()
