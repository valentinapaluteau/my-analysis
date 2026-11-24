"""06_reader.py — génère une version lisible de la feuille d'annotation.

Source : data/derived/manual_annotation.csv (row_id + solution uniquement).
Sortie  : annotation_reader.html (67 cartes, texte intégral).

Aucune information dérivée du label, aucune sortie de modèle.
"""

from __future__ import annotations

import csv
import html
from pathlib import Path

SOURCE = Path("data/derived/manual_annotation.csv")
OUTPUT = Path("annotation_reader.html")

STYLE = """
:root { color-scheme: light dark; }
body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
       max-width: 900px; margin: 0 auto; padding: 24px; line-height: 1.55; }
h1 { font-size: 1.4rem; margin-bottom: 4px; }
.intro { color: #666; font-size: 0.9rem; margin-bottom: 24px; }
.card { border: 1px solid #d0d0d0; border-radius: 10px; padding: 16px 20px;
        margin-bottom: 20px; background: rgba(127,127,127,0.04); }
.card h2 { font-size: 1rem; margin: 0 0 10px; color: #b4532a; }
.text { white-space: pre-wrap; font-size: 0.95rem; }
nav { margin-bottom: 24px; font-size: 0.85rem; }
nav a { display: inline-block; margin: 2px 4px 2px 0; padding: 2px 7px;
        border: 1px solid #ccc; border-radius: 6px; text-decoration: none; color: inherit; }
@media print { nav { display: none; } .card { break-inside: avoid; } }
"""


def main() -> None:
    with SOURCE.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    print(f"Lignes lues : {len(rows)}")
    missing = [r["row_id"] for r in rows if not r.get("solution", "").strip()]
    print(f"Solutions vides : {len(missing)}")

    parts = [
        "<!DOCTYPE html>",
        '<html lang="fr">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        "<title>Lecteur d'annotation — my-analysis</title>",
        f"<style>{STYLE}</style>",
        "</head>",
        "<body>",
        "<h1>Lecteur d'annotation</h1>",
        '<p class="intro">67 textes à annoter. Chaque carte contient le numéro de ligne '
        "(<code>row_id</code>) et le texte intégral de <code>solution</code>. "
        "Aucun label, aucune sortie de modèle. Remplir "
        "<code>data/derived/manual_annotation.csv</code>.</p>",
        "<nav>",
    ]
    for r in rows:
        rid = html.escape(r["row_id"])
        parts.append(f'<a href="#row-{rid}">{rid}</a>')
    parts.append("</nav>")

    for r in rows:
        rid = html.escape(r["row_id"])
        text = html.escape(r["solution"])
        parts += [
            f'<section class="card" id="row-{rid}">',
            f"<h2>row_id {rid}</h2>",
            f'<div class="text">{text}</div>',
            "</section>",
        ]

    parts += ["</body>", "</html>"]
    OUTPUT.write_text("\n".join(parts), encoding="utf-8")
    print(f"Fichier écrit : {OUTPUT} ({len(rows)} cartes)")


if __name__ == "__main__":
    main()
