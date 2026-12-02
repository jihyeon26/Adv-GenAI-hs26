"""Check the clarification guard on answers it was not designed on, and apply it to the full_e run.

The guard's trigger was written while looking at the shared development set. The original benchmark
(25 QA + 15 reliability questions) has its own answers from the reference system, so it shows how often
the trigger fires on answers that should stay answers. The first version also fired on any answer with
three or more list items; this script reports both rules.

``--apply`` re-applies the current guard to ``runs/shared/full_e``: a trace whose clarification came only
from the removed list rule gets its draft answer back (the guard runs after the pipeline, so the draft
is exactly what the pipeline produced).
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

_HERE = pathlib.Path(__file__).resolve().parent
ROOT = _HERE.parents[1]
sys.path.insert(0, str(_HERE))
from answer_handling import needs_clarification  # noqa: E402

LIST_ITEM = re.compile(r"(?m)^\s*(?:[-*•]|\d+\.)\s+")  # the removed rule: three or more list items
BENCH = ROOT / "baseline" / "Baseline" / "benchmark"
SETS = {
    "QA, original run": ROOT / "baseline/results/agentic/traces",
    "QA, rerun": ROOT / "trustworthy_rag/reproduction/results/agentic_rerun_20261114T203051Z/traces",
    "reliability": ROOT / "baseline/results/agentic/reliability/traces",
}
FULL_E = ROOT / "trustworthy_rag/track_f/runs/shared/full_e"
OUT = _HERE / "results"


def expected() -> dict:
    qa = json.loads((BENCH / "reliability_labels.json").read_text())
    rel = {x["id"]: x for x in json.loads((BENCH / "benchmark_reliability.json").read_text())}
    return {**{k: v["expected_behavior"] for k, v in qa.items()}, **{k: v["expected_behavior"] for k, v in rel.items()}}


def check() -> dict:
    exp, rows, summary = expected(), [], {}
    for name, d in SETS.items():
        s = {"answers": 0, "wording": 0, "list": 0, "wording_wrong": 0, "list_wrong": 0}
        for f in sorted(d.glob("*.json")):
            fin = json.loads(f.read_text())["final"]
            if fin.get("action") != "answer":
                continue
            a = fin.get("answer") or ""
            s["answers"] += 1
            wording, lst = needs_clarification(a), len(LIST_ITEM.findall(a)) >= 3
            wrong = exp.get(f.stem) != "clarify"
            s["wording"] += wording
            s["list"] += lst
            s["wording_wrong"] += wording and wrong
            s["list_wrong"] += lst and wrong
            if wording or lst:
                rows.append({"set": name, "id": f.stem, "expected": exp.get(f.stem), "wording": wording, "list": lst,
                             "question": json.loads(f.read_text())["query"]})
        summary[name] = s
    return {"summary": summary, "fired": rows}


def apply() -> list:
    answers = json.loads((FULL_E / "answers.json").read_text())
    changed = []
    for f in sorted((FULL_E / "traces").glob("*.json")):
        t = json.loads(f.read_text())
        fin = t["final"]
        if not fin.get("clarification_guard") or needs_clarification(fin.get("draft_answer")):
            continue
        t["timeline"] = t["timeline"][:-2]  # drop the guard's decide + final steps
        t["final"] = {k: v for k, v in t["timeline"][-1].items() if k not in ("step", "t_ms")}
        f.write_text(json.dumps(t, indent=2, ensure_ascii=False))
        a = answers[f.stem]
        a.update(action="answer", answer=t["final"]["answer"])
        a.pop("clarifying_question", None)
        changed.append(f.stem)
    (FULL_E / "answers.json").write_text(json.dumps(answers, indent=2, ensure_ascii=False))
    return changed


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="re-apply the current guard to the full_e run")
    args = ap.parse_args()
    res = check()
    OUT.mkdir(exist_ok=True)
    (OUT / "guard_check.json").write_text(json.dumps(res, indent=2, ensure_ascii=False))
    lines = ["# Clarification guard on the original benchmark", "",
             "Answers of the reference system; a firing on a question whose expected behaviour is not `clarify` is wrong.", "",
             "| answers | n | wording fires (wrong) | list rule fires (wrong) |", "|---|---|---|---|"]
    for name, s in res["summary"].items():
        lines.append(f"| {name} | {s['answers']} | {s['wording']} ({s['wording_wrong']}) | {s['list']} ({s['list_wrong']}) |")
    lines += ["", "| set | id | expected | rule | question |", "|---|---|---|---|---|"]
    for r in res["fired"]:
        rule = "+".join(k for k in ("wording", "list") if r[k])
        lines.append(f"| {r['set']} | {r['id']} | {r['expected']} | {rule} | {r['question']} |")
    (OUT / "guard_check.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    if args.apply:
        print("re-applied to full_e:", apply())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
