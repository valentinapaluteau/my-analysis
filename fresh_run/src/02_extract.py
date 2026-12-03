"""02_extract.py — extraction des faits par `gpt-oss:20b` via Ollama, en local.

Rôle
----
Étape 2 du plan. Envoie **uniquement** le champ `solution` de chaque enregistrement au
modèle local et demande un objet JSON à quatre clés (`code_ec`, `classe_ec`,
`nom_enzyme`, `type_preuve`). Le `label` n'est **jamais** lu ni envoyé : il ne sert qu'à
`03_score.py`.

Garde-fous
----------
- **Aucun appel par défaut** : le script tourne en simulation et affiche le prompt. Il
  faut `--execute` pour appeler le modèle. C'est volontaire : le projet interdit toute
  extraction sans accord explicite.
- **Digest vérifié avant tout appel** via `GET /api/tags`, comparé à la valeur consignée
  dans `plan.md`. En cas d'écart : arrêt immédiat, aucun appel.
- **Version d'Ollama vérifiée** (`GET /api/version`) : écart = arrêt, sauf
  `--allow-version-mismatch` (la version est alors journalisée ligne par ligne).
- **Prompt figé** : un `prompt_template_sha256` est écrit dans chaque ligne. Si le
  fichier JSONL contient déjà des lignes produites avec un autre template, le script
  s'arrête au lieu de mélanger deux prompts.
- **Reprise** : un `row_id` déjà réussi (même template, même digest) est sauté.
- **Journal append-only** : une ligne par tentative, `flush` + `fsync` après chaque
  écriture, pour survivre à une coupure.
- **Aucune écriture dans `data/raw/`.**

Paramètres (décidés le 2026-11-30, consignés dans `plan.md`)
------------------------------------------------------------
- température **0** envoyée explicitement (`options.temperature`) : le défaut du modèle
  est **1** ;
- `seed = 42`, 1 passage ;
- `num_ctx = 8192`, `num_predict = 400` ;
- **thinking désactivé** (`"think": false`) ;
- `format = "json"` (sortie contrainte à du JSON valide) ;
- `keep_alive = "30m"` pour ne pas recharger le modèle entre deux appels ;
- aucune clé API, rien ne quitte le laptop.

Réserve honnête : température 0 rend l'échantillonnage glouton mais **ne garantit pas**
des sorties identiques au bit près (ordre des calculs, cache de prompt, backend Metal).
La reproductibilité repose sur le digest, la version d'Ollama et les paramètres
journalisés.

Sorties
-------
- `data/derived/extractions_raw.jsonl` : journal complet (append-only).
- `data/derived/extractions.csv` : tableau parsé, une ligne par `row_id` réussi.

Usage
-----
    uv run python src/02_extract.py                 # simulation, aucun appel
    uv run python src/02_extract.py --limit 3       # simulation sur 3 textes
    uv run python src/02_extract.py --execute --limit 3   # essai (accord requis)
    uv run python src/02_extract.py --execute       # les 212 (accord requis)
    uv run python src/02_extract.py --execute --rows 10,14,40
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

RAW = Path("data/raw/FunctionEC_212.json")
DERIVED = Path("data/derived")
JSONL = DERIVED / "extractions_raw.jsonl"
OUT_CSV = DERIVED / "extractions.csv"

BASE_URL = "http://localhost:11434"
MODEL = "gpt-oss:20b"
EXPECTED_DIGEST = "f38aa0c53da5f8c49d08c43a99df24ff53167fe68e24664a7777288e7656fdfe"
EXPECTED_OLLAMA_VERSION = "0.40.19"
N_RECORDS = 212

TEMPERATURE = 0
SEED = 42
NUM_CTX = 8192
NUM_PREDICT = 400
KEEP_ALIVE = "30m"
THINK = False

MAX_ATTEMPTS = 3
BACKOFF_S = (5, 15)

PROOF_CATEGORIES = ("alignement", "domaine", "motif", "site_actif", "autre", "aucune")
NOT_FOUND = "non trouvé"

START_MARK = "<<<DEBUT_TEXTE>>>"
END_MARK = "<<<FIN_TEXTE>>>"

# Prompt identique pour tous les enregistrements. Le hash porte sur le template
# (avec le placeholder), pas sur le texte substitué.
PROMPT_TEMPLATE = f"""Tu extrais des faits d'un texte scientifique qui décrit une protéine.
Tu réponds UNIQUEMENT à partir du texte fourni. Tu n'utilises aucune connaissance
externe : si une information n'est pas écrite dans le texte, tu réponds "{NOT_FOUND}".
Tu ne devines pas, tu ne complètes pas, tu ne traduis pas.

{START_MARK}
{{solution}}
{END_MARK}

Produis un objet JSON avec exactement ces quatre clés.

1. "code_ec" : le ou les codes EC à quatre niveaux écrits dans le texte, recopiés tels
   quels (par exemple "2.7.11.1"). S'il y a plusieurs codes, sépare-les par une virgule,
   le premier étant celui que tu retiens. Si aucun code EC à quatre niveaux n'est écrit,
   réponds "{NOT_FOUND}". N'invente jamais un code et n'en déduis pas un à partir du nom.

2. "classe_ec" : le premier chiffre du code EC que tu as retenu (entier de 1 à 7), ou
   "{NOT_FOUND}" si tu n'as pas trouvé de code.

3. "nom_enzyme" : le nom de l'enzyme tel qu'il est écrit dans le texte. Recopie la forme
   du texte, sans la traduire ni la compléter. Si le texte ne nomme aucun enzyme, ou ne
   fait que le proposer comme hypothèse ("pourrait être", "suggère", "likely"), réponds
   "{NOT_FOUND}".

4. "type_preuve" : la première preuve, dans l'ordre de lecture, qui relie explicitement
   un fait observé sur cette séquence à l'identité de l'enzyme ou à sa classe EC. Une
   preuve doit répondre oui aux trois questions :
   (1) est-ce un fait sur cette séquence (identité, domaine, motif, résidu, annotation) ?
   (2) ce fait est-il utilisé pour soutenir l'identité de l'enzyme ou de l'EC ?
   (3) ce fait est-il observé sur la séquence fournie, et non une propriété générale de
       l'enzyme ou de sa famille ?
   Choisis une seule valeur parmi : "alignement", "domaine", "motif", "site_actif",
   "autre". Si aucune preuve ne répond oui aux trois questions, réponds "aucune".

Réponds uniquement avec le JSON, sans texte autour, au format :
{{"code_ec": "...", "classe_ec": "...", "nom_enzyme": "...", "type_preuve": "..."}}"""

TEMPLATE_SHA = hashlib.sha256(PROMPT_TEMPLATE.encode("utf-8")).hexdigest()

CODE_RE = re.compile(r"\b\d+\.\d+\.\d+\.\d+\b")


# --------------------------------------------------------------------------- #
# Appels HTTP (stdlib uniquement : aucune dépendance à installer)
# --------------------------------------------------------------------------- #
def http_json(path: str, payload: dict | None = None, timeout: float = 30) -> dict:
    url = f"{BASE_URL}{path}"
    data = None
    headers = {"Accept": "application/json"}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def server_info() -> tuple[str, str]:
    """Renvoie (digest du modèle, version d'Ollama). Aucune génération."""
    tags = http_json("/api/tags")
    digest = ""
    for model in tags.get("models", []):
        if model.get("name") == MODEL or model.get("model") == MODEL:
            digest = model.get("digest", "")
            break
    version = http_json("/api/version").get("version", "")
    return digest, version


def check_server(allow_version_mismatch: bool) -> tuple[str, str]:
    digest, version = server_info()
    print(f"Serveur       : {BASE_URL}")
    print(f"Modèle        : {MODEL}")
    print(f"Digest        : {digest or '(introuvable)'}")
    print(f"Attendu       : {EXPECTED_DIGEST}")
    print(f"Ollama        : {version or '(inconnue)'} (attendu {EXPECTED_OLLAMA_VERSION})")

    if not digest:
        raise SystemExit(
            f"ARRÊT : le modèle {MODEL} n'est pas visible sur {BASE_URL}. "
            "Lancer `ollama list` puis réessayer."
        )
    if digest != EXPECTED_DIGEST:
        raise SystemExit(
            "ARRÊT : le digest ne correspond pas à celui consigné dans plan.md.\n"
            f"  attendu : {EXPECTED_DIGEST}\n"
            f"  observé : {digest}\n"
            "Aucun appel n'a été fait. Ne pas contourner sans mettre plan.md à jour."
        )
    if version != EXPECTED_OLLAMA_VERSION:
        message = (
            f"Version d'Ollama différente de celle consignée dans plan.md "
            f"({version} au lieu de {EXPECTED_OLLAMA_VERSION})."
        )
        if not allow_version_mismatch:
            raise SystemExit(
                f"ARRÊT : {message}\n"
                "Relancer avec --allow-version-mismatch pour journaliser l'écart, "
                "ou mettre plan.md à jour."
            )
        print(f"AVERTISSEMENT : {message} (écart journalisé)")
    return digest, version


# --------------------------------------------------------------------------- #
# Lecture / reprise
# --------------------------------------------------------------------------- #
def load_raw() -> list[dict]:
    data = json.loads(RAW.read_text(encoding="utf-8"))
    if len(data) != N_RECORDS:
        raise SystemExit(f"ARRÊT : {N_RECORDS} enregistrements attendus, {len(data)} lus.")
    for i, record in enumerate(data, start=1):
        if not isinstance(record.get("solution"), str) or not record["solution"].strip():
            raise SystemExit(f"ARRÊT : solution vide ou absente au row_id {i}.")
        if START_MARK in record["solution"] or END_MARK in record["solution"]:
            raise SystemExit(
                f"ARRÊT : le texte du row_id {i} contient un marqueur de délimitation."
            )
    return data


def load_journal() -> list[dict]:
    if not JSONL.exists():
        return []
    lines: list[dict] = []
    with JSONL.open(encoding="utf-8") as f:
        for number, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                lines.append(json.loads(line))
            except json.JSONDecodeError:
                raise SystemExit(
                    f"ARRÊT : {JSONL} ligne {number} n'est pas du JSON valide. "
                    "Le fichier est append-only : l'inspecter à la main."
                )
    return lines


def completed_row_ids(lines: list[dict], digest: str) -> set[int]:
    done: set[int] = set()
    for line in lines:
        if line.get("status") == "ok" and line.get("digest") == digest:
            if line.get("prompt_template_sha256") == TEMPLATE_SHA:
                done.add(int(line["row_id"]))
    return done


def check_journal_compatible(lines: list[dict], digest: str) -> None:
    """Refuse de mélanger deux prompts ou deux modèles dans le même journal."""
    templates = {line.get("prompt_template_sha256") for line in lines if line.get("status") == "ok"}
    digests = {line.get("digest") for line in lines if line.get("status") == "ok"}
    if templates and templates != {TEMPLATE_SHA}:
        raise SystemExit(
            "ARRÊT : le journal contient des lignes produites avec un autre prompt.\n"
            f"  templates présents : {sorted(t for t in templates if t)}\n"
            f"  template courant   : {TEMPLATE_SHA}\n"
            "Déplacer l'ancien JSONL (ne pas l'écraser) avant de relancer."
        )
    if digests and digests != {digest}:
        raise SystemExit(
            "ARRÊT : le journal contient des lignes produites avec un autre digest.\n"
            f"  digests présents : {sorted(d for d in digests if d)}\n"
            f"  digest courant   : {digest}\n"
            "Déplacer l'ancien JSONL avant de relancer."
        )


# --------------------------------------------------------------------------- #
# Analyse tolérante de la réponse
# --------------------------------------------------------------------------- #
def strip_code_fence(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z0-9]*\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    return text.strip()


def parse_response(raw: str) -> tuple[dict | None, list[str]]:
    """Renvoie (objet parsé ou None, drapeaux). Ne lève jamais."""
    flags: list[str] = []
    text = strip_code_fence(raw)
    if not text:
        return None, ["reponse_vide"]
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return None, ["json_absent"]
    try:
        payload = json.loads(text[start : end + 1])
    except json.JSONDecodeError:
        return None, ["json_invalide"]
    if not isinstance(payload, dict):
        return None, ["json_pas_un_objet"]

    missing = [key for key in ("code_ec", "classe_ec", "nom_enzyme", "type_preuve") if key not in payload]
    if missing:
        flags.append("cles_manquantes:" + ",".join(missing))

    code_raw = payload.get("code_ec", "")
    if isinstance(code_raw, list):
        code_raw = ", ".join(str(x) for x in code_raw)
    code_raw = str(code_raw).strip()

    codes = CODE_RE.findall(code_raw)
    if len(codes) > 1:
        flags.append("multi_label_detecte")
    if codes:
        code_ec = codes[0]
    elif code_raw.lower() in {"", NOT_FOUND, "non trouve", "none", "null", "n/a"}:
        code_ec = NOT_FOUND
    else:
        code_ec = code_raw
        flags.append("code_ec_non_parse")

    classe_ec = code_ec.split(".")[0] if CODE_RE.fullmatch(code_ec) else ""

    name = payload.get("nom_enzyme", "")
    name = str(name).strip() if name is not None else ""
    if not name:
        name = NOT_FOUND
        flags.append("nom_vide")

    proof = payload.get("type_preuve", "")
    proof = str(proof).strip() if proof is not None else ""
    proof_norm = normalize_proof(proof)
    if proof_norm in PROOF_CATEGORIES:
        proof = proof_norm
    else:
        flags.append("type_preuve_hors_liste")
        proof = proof or "aucune"

    parsed = {
        "code_ec": code_ec,
        "classe_ec": classe_ec,
        "nom_enzyme": name,
        "type_preuve": proof,
        "multi_label_detecte": "multi_label_detecte" in flags,
        "parse_flags": flags,
        "parse_ok": not missing and not any(
            flag in {"reponse_vide", "json_absent", "json_invalide", "json_pas_un_objet"} for flag in flags
        ),
    }
    return parsed, flags


def normalize_proof(value: str) -> str:
    text = (
        value.lower()
        .replace("é", "e")
        .replace("è", "e")
        .replace("ê", "e")
        .replace("à", "a")
        .replace("ç", "c")
    )
    text = re.sub(r"[^a-z0-9]+", "_", text).strip("_")
    mapping = {
        "alignement": "alignement",
        "alignment": "alignement",
        "blast": "alignement",
        "domaine": "domaine",
        "domain": "domaine",
        "motif": "motif",
        "motifs": "motif",
        "signature": "motif",
        "site_actif": "site_actif",
        "site_catalytique": "site_actif",
        "active_site": "site_actif",
        "residu_catalytique": "site_actif",
        "autre": "autre",
        "other": "autre",
        "aucune": "aucune",
        "none": "aucune",
        "no_evidence": "aucune",
        "non_trouve": "aucune",
    }
    return mapping.get(text, text)


# --------------------------------------------------------------------------- #
# Appel du modèle
# --------------------------------------------------------------------------- #
def build_prompt(solution: str) -> str:
    return PROMPT_TEMPLATE.replace("{solution}", solution)


def call_model(prompt: str, timeout: float) -> tuple[str, dict]:
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "think": THINK,
        "format": "json",
        "keep_alive": KEEP_ALIVE,
        "options": {
            "temperature": TEMPERATURE,
            "seed": SEED,
            "num_ctx": NUM_CTX,
            "num_predict": NUM_PREDICT,
        },
    }
    response = http_json("/api/generate", payload, timeout=timeout)
    meta = {
        "done": response.get("done"),
        "done_reason": response.get("done_reason"),
        "eval_count": response.get("eval_count"),
        "prompt_eval_count": response.get("prompt_eval_count"),
        "total_duration_ns": response.get("total_duration"),
        "load_duration_ns": response.get("load_duration"),
        # `think: false` ne garantit pas que le modèle n'émette aucun jeton de
        # raisonnement : ce champ permet de le détecter a posteriori.
        "thinking_chars": len(response.get("thinking") or ""),
    }
    return response.get("response", ""), meta


def append_journal(entry: dict) -> None:
    DERIVED.mkdir(parents=True, exist_ok=True)
    with JSONL.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())


# --------------------------------------------------------------------------- #
# Écriture du tableau parsé
# --------------------------------------------------------------------------- #
def write_csv(lines: list[dict]) -> None:
    latest: dict[int, dict] = {}
    for line in lines:
        if line.get("status") == "ok" and line.get("parsed"):
            latest[int(line["row_id"])] = line

    rows = []
    for row_id in sorted(latest):
        line = latest[row_id]
        parsed = line["parsed"]
        rows.append(
            {
                "row_id": row_id,
                "code_ec": parsed["code_ec"],
                "classe_ec": parsed["classe_ec"],
                "nom_enzyme": parsed["nom_enzyme"],
                "type_preuve": parsed["type_preuve"],
                "multi_label_detecte": int(parsed["multi_label_detecte"]),
                "parse_ok": int(parsed["parse_ok"]),
                "parse_flags": "|".join(parsed["parse_flags"]),
                "attempts": line["attempt"],
                "latency_s": f"{line['latency_s']:.1f}",
                "timestamp_utc": line["timestamp_utc"],
                "model": line["model"],
                "digest": line["digest"],
                "ollama_version": line["ollama_version"],
                "prompt_template_sha256": line["prompt_template_sha256"],
            }
        )

    DERIVED.mkdir(parents=True, exist_ok=True)
    tmp = OUT_CSV.with_suffix(".csv.tmp")
    with tmp.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["row_id"])
        writer.writeheader()
        writer.writerows(rows)
    os.replace(tmp, OUT_CSV)
    print(f"Tableau parsé : {OUT_CSV} ({len(rows)} ligne(s))")


# --------------------------------------------------------------------------- #
# Principal
# --------------------------------------------------------------------------- #
def main() -> None:
    global NUM_PREDICT

    # Sortie écrite ligne par ligne même quand stdout part dans un fichier.
    # Sans cela, Python bufferise par blocs (~8 Ko) et le log reste vide pendant
    # des dizaines de minutes, alors que le JSONL est déjà à jour.
    sys.stdout.reconfigure(line_buffering=True)

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true", help="appeler réellement le modèle")
    parser.add_argument("--limit", type=int, default=None, help="ne traiter que N textes")
    parser.add_argument("--rows", type=str, default=None, help="row_id précis, ex. 10,14,40")
    parser.add_argument("--timeout", type=float, default=900.0, help="délai max par appel (s)")
    parser.add_argument(
        "--num-predict",
        type=int,
        default=NUM_PREDICT,
        help="plafond de jetons générés (défaut : 400 ; à n'augmenter que pour un texte bloqué, "
        "en le consignant dans le journal)",
    )
    parser.add_argument(
        "--allow-version-mismatch",
        action="store_true",
        help="journaliser un écart de version d'Ollama au lieu de s'arrêter",
    )
    args = parser.parse_args()

    # Permet d'augmenter le plafond pour un seul texte bloqué, sans changer le défaut.
    if args.num_predict != NUM_PREDICT:
        print(
            f"ATTENTION : num_predict = {args.num_predict} au lieu de {NUM_PREDICT}. "
            "Écart à consigner dans le journal et dans plan.md."
        )
        NUM_PREDICT = args.num_predict

    data = load_raw()
    print(f"Textes lus    : {len(data)} (lecture seule de {RAW})")

    lines = load_journal()
    if lines:
        print(f"Journal       : {len(lines)} ligne(s) déjà présentes")

    # En simulation, on n'exige pas le serveur : on veut pouvoir relire le prompt.
    digest = EXPECTED_DIGEST
    version = EXPECTED_OLLAMA_VERSION
    if args.execute:
        digest, version = check_server(args.allow_version_mismatch)
        check_journal_compatible(lines, digest)
    else:
        try:
            observed_digest, observed_version = server_info()
            state = "identique" if observed_digest == EXPECTED_DIGEST else "DIFFÉRENT"
            print(f"Serveur       : joignable (digest {state}, Ollama {observed_version})")
            if observed_digest != EXPECTED_DIGEST:
                print("  -> l'exécution s'arrêterait ici : digest non conforme.")
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            print(f"Serveur       : injoignable ({exc}) — l'exécution s'arrêterait ici.")

    done = completed_row_ids(lines, digest)
    pending = [row_id for row_id in range(1, len(data) + 1) if row_id not in done]

    if args.rows:
        wanted = {int(x) for x in args.rows.split(",") if x.strip()}
        unknown = wanted - set(range(1, len(data) + 1))
        if unknown:
            raise SystemExit(f"ARRÊT : row_id hors bornes : {sorted(unknown)}")
        pending = [row_id for row_id in pending if row_id in wanted]
        print(f"Sélection     : {len(pending)} row_id demandé(s) et non encore réussis")
    if args.limit is not None:
        pending = pending[: args.limit]
        print(f"Limite        : {len(pending)} texte(s)")

    print(
        f"Paramètres    : T={TEMPERATURE}, seed={SEED}, num_ctx={NUM_CTX}, "
        f"num_predict={NUM_PREDICT}, think={THINK}, format=json, keep_alive={KEEP_ALIVE}"
    )
    print(f"Template      : sha256={TEMPLATE_SHA}")
    print(f"Déjà réussis  : {len(done)} | restants : {len(data) - len(done)}")

    if not pending:
        print("\nRien à faire : tous les textes demandés sont déjà dans le journal.")
        write_csv(lines)
        return

    if not args.execute:
        first = pending[0]
        prompt = build_prompt(data[first - 1]["solution"])
        print("\n" + "=" * 78)
        print(f"SIMULATION — aucun appel au modèle. Prompt pour row_id {first} :")
        print("=" * 78)
        print(prompt)
        print("=" * 78)
        print(f"\n{len(pending)} texte(s) seraient traités.")
        print("Relancer avec --execute pour appeler le modèle (accord explicite requis).")
        return

    # ---------------- exécution réelle ----------------
    started = time.time()
    ok = failed = 0
    try:
        for position, row_id in enumerate(pending, start=1):
            solution = data[row_id - 1]["solution"]
            prompt = build_prompt(solution)
            prompt_sha = hashlib.sha256(prompt.encode("utf-8")).hexdigest()
            parsed: dict | None = None
            last_error = ""

            for attempt in range(1, MAX_ATTEMPTS + 1):
                began = time.time()
                try:
                    raw, meta = call_model(prompt, args.timeout)
                except (urllib.error.URLError, TimeoutError, OSError) as exc:
                    latency = time.time() - began
                    last_error = f"{type(exc).__name__}: {exc}"
                    append_journal(
                        journal_entry(
                            row_id, attempt, "http_error", prompt, prompt_sha,
                            "", None, [], latency, digest, version, last_error, {},
                        )
                    )
                    print(f"  [{position}/{len(pending)}] row {row_id} tentative {attempt} : {last_error}")
                    if attempt < MAX_ATTEMPTS:
                        time.sleep(BACKOFF_S[min(attempt - 1, len(BACKOFF_S) - 1)])
                    continue

                latency = time.time() - began
                parsed, flags = parse_response(raw)
                status = "ok" if parsed and parsed["parse_ok"] else "parse_error"
                append_journal(
                    journal_entry(
                        row_id, attempt, status, prompt, prompt_sha,
                        raw, parsed, flags, latency, digest, version, "", meta,
                    )
                )
                if status == "ok":
                    break
                last_error = ",".join(flags) or "réponse inexploitable"
                print(f"  [{position}/{len(pending)}] row {row_id} tentative {attempt} : {last_error}")
                if attempt < MAX_ATTEMPTS:
                    time.sleep(BACKOFF_S[min(attempt - 1, len(BACKOFF_S) - 1)])

            if parsed and parsed["parse_ok"]:
                ok += 1
                code = parsed["code_ec"]
                print(
                    f"[{position}/{len(pending)}] row {row_id:>3} ok  "
                    f"{latency:5.1f}s  code={code}  nom={parsed['nom_enzyme'][:40]!r}"
                )
            else:
                failed += 1
                print(f"[{position}/{len(pending)}] row {row_id:>3} ÉCHEC après {MAX_ATTEMPTS} tentatives")

            # Réécriture périodique : le tableau reste utilisable même si le run s'arrête.
            if position % 10 == 0:
                write_csv(load_journal())
    except KeyboardInterrupt:
        print("\nInterruption demandée : arrêt propre.")
    finally:
        lines = load_journal()
        write_csv(lines)
        elapsed = time.time() - started
        print(
            f"\nBilan : {ok} réussi(s), {failed} échec(s), {elapsed / 60:.1f} min. "
            f"Reprise possible en relançant la même commande."
        )
        if failed:
            print("Les échecs restent dans le journal avec leur statut ; ils seront retentés.")
            sys.exit(1)


def journal_entry(
    row_id: int,
    attempt: int,
    status: str,
    prompt: str,
    prompt_sha: str,
    raw: str,
    parsed: dict | None,
    flags: list[str],
    latency: float,
    digest: str,
    version: str,
    error: str,
    meta: dict,
) -> dict:
    return {
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "row_id": row_id,
        "attempt": attempt,
        "status": status,
        "model": MODEL,
        "digest": digest,
        "ollama_version": version,
        "parameters": {
            "temperature": TEMPERATURE,
            "seed": SEED,
            "num_ctx": NUM_CTX,
            "num_predict": NUM_PREDICT,
            "think": THINK,
            "format": "json",
            "keep_alive": KEEP_ALIVE,
        },
        "prompt_template_sha256": TEMPLATE_SHA,
        "prompt_sha256": prompt_sha,
        "prompt": prompt,
        "raw_output": raw,
        "parsed": parsed,
        "parse_flags": flags,
        "latency_s": round(latency, 3),
        "error": error,
        "response_meta": meta,
    }


if __name__ == "__main__":
    main()
