"""09_reader_160.py — génère le lecteur HTML des 160 textes à annoter.

Source : data/derived/manual_annotation_160.csv (row_id + solution uniquement).
Sortie  : annotation_reader_160.html (160 cartes, texte intégral + rappel des règles).

Aucune information dérivée du label, aucune sortie de modèle.
"""

from __future__ import annotations

import csv
import html
from pathlib import Path

SOURCE = Path("data/derived/manual_annotation_160.csv")
OUTPUT = Path("annotation_reader_160.html")

STYLE = """
:root { color-scheme: light dark; }
body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
       max-width: 900px; margin: 0 auto; padding: 24px; line-height: 1.55; }
h1 { font-size: 1.4rem; margin-bottom: 4px; }
.intro { color: #666; font-size: 0.9rem; margin-bottom: 20px; }
.rules { border: 1px solid #d8c48a; background: rgba(216,196,138,0.12);
         border-radius: 10px; padding: 14px 18px; margin-bottom: 24px; font-size: 0.88rem; }
.rules h2 { font-size: 0.95rem; margin: 0 0 8px; }
.rules ul { margin: 6px 0 0 18px; padding: 0; }
.rules li { margin-bottom: 4px; }
.card { border: 1px solid #d0d0d0; border-radius: 10px; padding: 16px 20px;
        margin-bottom: 20px; background: rgba(127,127,127,0.04); }
.card h2 { font-size: 1rem; margin: 0 0 10px; color: #b4532a; }
.text { white-space: pre-wrap; font-size: 0.95rem; }
nav { margin-bottom: 24px; font-size: 0.85rem; }
nav a { display: inline-block; margin: 2px 4px 2px 0; padding: 2px 7px;
        border: 1px solid #ccc; border-radius: 6px; text-decoration: none; color: inherit; }
@media print { nav { display: none; } .card { break-inside: avoid; } }
"""

RULES = """
<h2>Ce qu'il faut remplir pour chaque texte</h2>
<ul>
  <li><code>nom_enzyme_ref</code> — nom principal de l'enzyme, <b>tel qu'écrit dans le
      texte</b>. S'il y a plusieurs formes, garder le <b>premier terme</b> et mettre les
      autres (alias) dans <code>notes</code>. Si le texte ne nomme aucun enzyme :
      <code>non trouvé</code>.</li>
  <li><code>nom_present</code> — <code>oui</code> / <code>non</code> : le texte
      nomme-t-il un enzyme ?</li>
  <li><code>type_preuve_ref</code> — <code>alignement</code>, <code>domaine</code>,
      <code>motif</code>, <code>site_actif</code>, <code>autre</code> ou
      <code>aucune</code>. Retenir la <b>première</b> preuve citée.</li>
  <li><code>preuve_presente</code> — <code>oui</code> / <code>non</code> : existe-t-il
      au moins un passage qui relie explicitement un fait sur la séquence à la
      conclusion enzyme/EC ? Un titre de section ou une simple affirmation ne compte
      pas.</li>
  <li><code>notes</code> — hésitations, alias, cas litigieux.</li>
</ul>
<h2>Règles de nom à garder en tête</h2>
<ul>
  <li>La casse, les tirets et le mot <code>protein</code>/<code>protéine</code> ne
      comptent pas.</li>
  <li>L'article initial <code>The</code> est ignoré.</li>
  <li>Un alias <b>explicitement donné par le texte</b> (parenthèses,
      <code>also known as</code>, <code>X is acceptable</code>) est accepté — mais la
      référence reste le premier terme.</li>
  <li>Pour une fusion, écrire <b>tous</b> les composants ; l'ordre ne compte pas.</li>
  <li>Un nom <b>hypothétique</b> (<code>may be</code>, <code>appears to be</code>,
      <code>suggests</code>) → pas de nom : <code>nom_present = non</code>.</li>
</ul>
<p style="margin:10px 0 0">Détail complet : <code>codebook.md</code> §6 à §8.</p>
"""


def main() -> None:
    with SOURCE.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    print(f"Lignes lues : {len(rows)}")
    missing = [r["row_id"] for r in rows if not r.get("solution", "").strip()]
    print(f"Solutions vides : {len(missing)}")
    duplicates = len(rows) - len({r["row_id"] for r in rows})
    print(f"row_id dupliqués : {duplicates}")

    parts = [
        "<!DOCTYPE html>",
        '<html lang="fr">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        "<title>Lecteur d'annotation — 160 textes — my-analysis</title>",
        f"<style>{STYLE}</style>",
        "</head>",
        "<body>",
        "<h1>Lecteur d'annotation — complément de 160 textes</h1>",
        '<p class="intro">160 textes à annoter, en complément des 40 déjà faits '
        "(total 200, conformément au brief). Chaque carte contient le numéro de ligne "
        "(<code>row_id</code>) et le texte intégral de <code>solution</code>. "
        "Aucun label, aucune sortie de modèle. Remplir "
        "<code>data/derived/manual_annotation_160.csv</code>.</p>",
        f'<div class="rules">{RULES}</div>',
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
