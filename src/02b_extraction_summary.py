"""02b_extraction_summary.py — comptages de l'extraction, pour que chaque chiffre du
rapport vienne d'un fichier de `results/` (aucun appel au modèle).

Rôle
----
Le script ne fait que **compter** ce qui est déjà sur disque :

- `data/derived/extractions_raw.jsonl` : une ligne par tentative (journal append-only) ;
- `data/derived/extractions.csv` : une ligne par `row_id` réussi.

Sortie : `results/02b_extraction_summary.csv` (`section`, `variable`, `value`, `n`, `note`).

Ce qu'il vérifie au passage
---------------------------
- 212 `row_id` distincts et réussis, aucun manquant, aucun doublon ;
- un seul modèle, un seul digest, une seule version d'Ollama, un seul hash de prompt ;
- écart éventuel de `num_predict` (exception documentée du row 160) ;
- caractères de raisonnement renvoyés malgré `think = false` ;
- latences (min / médiane / max) et durée totale.
"""

from __future__ import annotations

import csv
import json
import statistics
from collections import Counter
from pathlib import Path

RAW_JOURNAL = Path("data/derived/extractions_raw.jsonl")
EXTRACTIONS = Path("data/derived/extractions.csv")
OUT = Path("results/02b_extraction_summary.csv")

N_RECORDS = 212


def main() -> None:
    lines = [json.loads(l) for l in RAW_JOURNAL.open(encoding="utf-8") if l.strip()]
    rows = list(csv.DictReader(EXTRACTIONS.open(encoding="utf-8")))
    print(f"Lignes JSONL (tentatives) : {len(lines)}")
    print(f"Lignes CSV (row_id réussis) : {len(rows)}")

    ok = [l for l in lines if l["status"] == "ok"]
    ok_ids = sorted({l["row_id"] for l in ok})
    missing = sorted(set(range(1, N_RECORDS + 1)) - set(ok_ids))
    csv_ids = [int(r["row_id"]) for r in rows]
    if missing:
        raise SystemExit(f"Arrêt : row_id manquants {missing}")
    if csv_ids != list(range(1, N_RECORDS + 1)):
        raise SystemExit("Arrêt : le CSV n'est pas dans l'ordre 1..212 sans trou.")

    out: list[dict] = []

    def add(section, variable, value, n="", note=""):
        out.append({"section": section, "variable": variable, "value": value, "n": n, "note": note})

    # --- journal
    add("journal", "lignes_tentatives", len(lines), len(lines))
    add("journal", "tentatives_ok", len(ok), len(lines))
    add("journal", "tentatives_parse_error", sum(1 for l in lines if l["status"] == "parse_error"), len(lines))
    add("journal", "row_id_reussis", len(ok_ids), N_RECORDS)
    add("journal", "row_id_manquants", len(missing), N_RECORDS, str(missing))
    add("journal", "rows_avec_plusieurs_tentatives",
        len({l["row_id"] for l in ok if l["attempt"] > 1}), len(ok_ids),
        str(sorted({l["row_id"] for l in ok if l["attempt"] > 1})))

    for field, label in (
        ("model", "modeles_distincts"),
        ("digest", "digests_distincts"),
        ("ollama_version", "versions_ollama"),
        ("prompt_template_sha256", "hash_prompt"),
    ):
        values = sorted({str(l.get(field)) for l in lines})
        add("journal", label, len(values), len(lines), " | ".join(values))

    # --- paramètres et thinking
    params = Counter(
        (l["parameters"].get("temperature"), l["parameters"].get("seed"),
         l["parameters"].get("num_ctx"), l["parameters"].get("num_predict"),
         l["parameters"].get("think"), l["parameters"].get("format"))
        for l in lines
    )
    for (t, seed, ctx, npred, think, fmt), count in params.items():
        add("parametres", "temperature|seed|num_ctx|num_predict|think|format",
            f"{t}|{seed}|{ctx}|{npred}|{think}|{fmt}", count)
    deviations = [l["row_id"] for l in lines if l["parameters"].get("num_predict") != 400]
    add("parametres", "lignes_avec_num_predict_different_de_400", len(deviations), len(lines),
        f"row_id {sorted(set(deviations))} ; exception documentée (texte tronqué à 400 jetons)")

    present = [l for l in lines if "thinking_chars" in (l.get("response_meta") or {})]
    thinking = [l for l in present if l["response_meta"]["thinking_chars"]]
    add("thinking", "lignes_avec_champ_thinking_chars", len(present), len(lines),
        "champ ajouté au script le 2026-12-01 : les tentatives antérieures ne l'ont pas")
    add("thinking", "tentatives_avec_thinking_non_vide", len(thinking), len(present),
        f"raisonnement renvoyé malgré think=false ; row_id {[l['row_id'] for l in thinking]}")
    add("thinking", "caracteres_thinking_max",
        max((l["response_meta"]["thinking_chars"] for l in present), default=0), len(present))

    # --- latences
    lat = [l["latency_s"] for l in ok]
    for label, value in (
        ("latence_min_s", min(lat)),
        ("latence_mediane_s", statistics.median(lat)),
        ("latence_max_s", max(lat)),
        ("latence_moyenne_s", round(statistics.mean(lat), 1)),
    ):
        add("latence", label, round(value, 1), len(lat))

    # --- durées
    stamps = sorted(l["timestamp_utc"] for l in lines)
    add("dates", "premier_appel_utc", stamps[0], len(stamps))
    add("dates", "dernier_appel_utc", stamps[-1], len(stamps))

    # --- champs extraits (CSV)
    add("csv", "lignes", len(rows), N_RECORDS)
    add("csv", "multi_label_detecte", sum(int(r["multi_label_detecte"]) for r in rows), len(rows))
    add("csv", "code_non_trouve", sum(1 for r in rows if r["code_ec"] == "non trouvé"), len(rows))
    add("csv", "nom_non_trouve", sum(1 for r in rows if r["nom_enzyme"] == "non trouvé"), len(rows))
    add("csv", "parse_ok_false", sum(1 for r in rows if r.get("parse_ok") not in ("1", "")), len(rows))
    add("csv", "parse_flags_non_vides", sum(1 for r in rows if r["parse_flags"]), len(rows),
        str(dict(Counter(f.split(":")[0] for r in rows for f in r["parse_flags"].split(";") if f))))

    for field in ("classe_ec", "type_preuve"):
        for value, count in sorted(Counter(r[field] for r in rows).items()):
            add("csv", f"{field}={value if value else '(vide)'}", count, len(rows))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["section", "variable", "value", "n", "note"])
        w.writeheader()
        w.writerows(out)
    print(f"Écrit : {OUT} ({len(out)} lignes)")
    print("Aucun appel au modèle. data/raw/ intact.")


if __name__ == "__main__":
    main()
