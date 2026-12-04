"""16_mistakes_check.py — re-derive the checkable numbers quoted in mistakes.md (no model call).

Role
----
`mistakes.md` is the reflection hand-in. Most of its figures come from files that are on
disk; a few come from the conversation and cannot be re-derived. This script separates the
two: it re-computes every figure that *can* be checked, prints it with its source, and
writes `results/16_mistakes_check.csv`.

It is the analogue, for the reflection hand-in, of `14_verify.py` for the analysis: the
claims are checked against the files, not against the agent's memory.

What it does **not** check (stated at the end of the output):
- entry 12's first name matcher (91/200): the code no longer exists in git, only the figure
  in `journal.md`;
- entries 4, 5 and 15: conversation-level mistakes with no log;
- the manual reading of 40 rejected names (entry 12).

Outputs
-------
- `results/16_mistakes_check.csv`: id, entry, claim, observed, expected, pass, source.

Exit code 0 if every check passes, 1 otherwise.
"""

from __future__ import annotations

import ast
import csv
import json
import statistics
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIRST_JSONL = ROOT / "data/derived/extractions_raw.jsonl"
FRESH_JSONL = ROOT / "fresh_run/data/derived/extractions_raw.jsonl"
DIFFS = ROOT / "results/15_fresh_run_diffs.csv"
MODEL = ROOT / "results/04_model.csv"
OUT = ROOT / "results/16_mistakes_check.csv"

TOL = 0.05


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.open(encoding="utf-8") if line.strip()]


def without_docstrings(source: str) -> str:
    """AST dump of the module with every docstring removed (code only)."""
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            body = node.body
            if (
                body
                and isinstance(body[0], ast.Expr)
                and isinstance(body[0].value, ast.Constant)
                and isinstance(body[0].value.value, str)
            ):
                node.body = body[1:]
    return ast.dump(tree)


def main() -> None:
    first = load_jsonl(FIRST_JSONL)
    fresh = load_jsonl(FRESH_JSONL)
    rows: list[dict] = []

    def add(check_id, entry, claim, observed, expected, source):
        ok = observed == expected
        if isinstance(observed, float) and isinstance(expected, float):
            ok = abs(observed - expected) <= TOL
        rows.append(
            {
                "id": check_id,
                "entry": entry,
                "claim": claim,
                "observed": observed,
                "expected": expected,
                "pass": ok,
                "source": source,
            }
        )

    # --- entry 16: the crash and its cost ---------------------------------------------
    add(
        "E16-1", 16, "561 http_error lines in the failed fresh run",
        sum(1 for r in fresh if r["status"] == "http_error"), 561,
        "fresh_run/data/derived/extractions_raw.jsonl",
    )
    dec1_ok = [r for r in fresh if r["status"] == "ok" and r["timestamp_utc"].startswith("2026-12-01")]
    add(
        "E16-2", 16, "25 texts completed before the server died",
        len(dec1_ok), 25,
        "fresh_run/data/derived/extractions_raw.jsonl (2026-12-01)",
    )
    lat = [r["latency_s"] for r in dec1_ok]
    add(
        "E16-3", 16, "median latency 100.0 s on 2026-12-01 (rounded)",
        round(statistics.median(lat), 1), 100.0,
        "fresh_run/data/derived/extractions_raw.jsonl (latency_s)",
    )
    add(
        "E16-4", 16, "max latency 200.8 s on 2026-12-01",
        round(max(lat), 1), 200.8,
        "fresh_run/data/derived/extractions_raw.jsonl (latency_s)",
    )
    first_ok = [r for r in first if r["status"] == "ok"]
    add(
        "E16-5", 16, "first run median latency 34.7 s ('about 35 s')",
        round(statistics.median([r["latency_s"] for r in first_ok]), 1), 34.7,
        "data/derived/extractions_raw.jsonl (latency_s)",
    )

    # --- entry 8: the 400-token cap on rows 55 and 160 --------------------------------
    def capped(table):
        return [
            r for r in table
            if r["row_id"] in (55, 160)
            and r["status"] == "parse_error"
            and (r.get("response_meta") or {}).get("done_reason") == "length"
            and (r.get("response_meta") or {}).get("eval_count") == 400
        ]

    add(
        "E8-1", 8, "400-token cap hit 4 times in run 1 and 6 times in the fresh run",
        (len(capped(first)), len(capped(fresh))), (4, 6),
        "both extractions_raw.jsonl (done_reason=length, eval_count=400)",
    )
    row55_retry = [
        r for r in first
        if r["row_id"] == 55 and r["status"] == "ok" and r["attempt"] == 2
        and (r.get("response_meta") or {}).get("eval_count") == 265
    ]
    add(
        "E8-2", 8, "row 55 recovered at 400 tokens in run 1 (attempt 2, eval_count 265)",
        len(row55_retry), 1,
        "data/derived/extractions_raw.jsonl (row 55, attempt 2)",
    )

    # --- entry 9: reasoning despite think:false ---------------------------------------
    retry160 = [
        r for r in first
        if r["row_id"] == 160 and r["status"] == "ok"
        and (r.get("response_meta") or {}).get("thinking_chars") == 1022
    ]
    add(
        "E9-1", 9, "row 160 retry returned 1022 characters of reasoning (eval_count 405)",
        (len(retry160), (retry160[0]["response_meta"] or {}).get("eval_count") if retry160 else None),
        (1, 405),
        "data/derived/extractions_raw.jsonl (row 160, retry)",
    )
    non_http = [r for r in fresh if r["status"] != "http_error"]
    reasoning = [(r.get("response_meta") or {}).get("thinking_chars", 0) for r in non_http]
    add(
        "E9-2", 9, "fresh run: reasoning on all 218 model responses (138 to 1626 chars)",
        (sum(1 for x in reasoning if x > 0), min(reasoning), max(reasoning)),
        (218, 138, 1626),
        "fresh_run/data/derived/extractions_raw.jsonl (response_meta.thinking_chars)",
    )

    # --- entry 18: 'one row in nine', not 'one in six' --------------------------------
    diffs = list(csv.DictReader(DIFFS.open(encoding="utf-8")))
    tp = sum(1 for d in diffs if d["column"] == "type_preuve")
    add(
        "E18-1", 18, "33 differing rows, 23 of them type_preuve (23/212 = one in nine)",
        (len(diffs), tp), (33, 23),
        "results/15_fresh_run_diffs.csv",
    )

    # --- entry 10: the planned regression is not estimable ----------------------------
    model = {r["term"]: r for r in csv.DictReader(MODEL.open(encoding="utf-8"))
             if r["model"] == "modele_complet_plan"}
    ce = model.get("code_explicite", {})
    add(
        "E10-1", 10, "code_explicite: separation, OR 2.751e-21, p 0.9994",
        (ce.get("status"), float(ce.get("odds_ratio", "nan")) if ce.get("odds_ratio") else None,
         float(ce.get("p_value", "nan")) if ce.get("p_value") else None),
        ("separation", 2.751e-21, 0.9994),
        "results/04_model.csv",
    )
    # The prose, not only the CSV: a number can be right in results/ and wrong in the text.
    mistakes_text = (ROOT / "mistakes.md").read_text(encoding="utf-8")
    entry10 = mistakes_text.split("## 10.", 1)[1].split("## 11.", 1)[0]
    add(
        "E10-2", 10, "entry 10 prose quotes the kept OR/p (2.75e-21, 0.9994), not 3.7e-13/0.9996",
        ("2.75e-21" in entry10, "0.9994" in entry10,
         "3.7e-13" in entry10, "0.9996" in entry10),
        (True, True, False, False),
        "mistakes.md entry 10 vs results/04_model.csv",
    )

    # --- entry 17: the two translated scripts are docstring-only ----------------------
    docstring_only = True
    details = []
    for rel in ("src/01_load.py", "src/11_interpreting.py"):
        old = subprocess.run(
            ["git", "show", f"62aa5cc:{rel}"], cwd=ROOT, capture_output=True, text=True, check=True
        ).stdout
        new = (ROOT / rel).read_text(encoding="utf-8")
        same = without_docstrings(old) == without_docstrings(new)
        docstring_only &= same
        details.append(f"{rel}:{'same' if same else 'differs'}")
    add(
        "E17-1", 17, "both scripts are code-identical to 62aa5cc once docstrings are removed",
        docstring_only, True,
        "git show 62aa5cc:<file> vs working tree (AST without docstrings): " + ", ".join(details),
    )

    # --- write and print ---------------------------------------------------------------
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "entry", "claim", "observed", "expected", "pass", "source"])
        w.writeheader()
        w.writerows(rows)

    for r in rows:
        flag = "OK " if r["pass"] else "FAIL"
        print(f"  [{flag}] {r['id']:<6} entry {r['entry']:<2} {r['claim']}")
        print(f"          observed={r['observed']!r} expected={r['expected']!r}")
        print(f"          source={r['source']}")

    failed = [r for r in rows if not r["pass"]]
    print(f"\n{len(rows) - len(failed)}/{len(rows)} checks pass. Written: {OUT}")
    print(
        "\nNot checkable from disk (stated in mistakes.md):\n"
        "  - entry 12: the first name matcher (91/200) is not in git, only in journal.md;\n"
        "  - entries 4, 5 and 15: conversation-level mistakes, no log;\n"
        "  - entry 12: the manual reading of 40 rejected names.\n"
        "No model call. data/raw/ untouched."
    )
    raise SystemExit(0 if not failed else 1)


if __name__ == "__main__":
    main()
