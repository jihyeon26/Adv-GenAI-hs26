"""Held-out check of Track E and the sufficient-context gate on the original benchmark (no LLM).

The generator rules, the clarification guard and the sufficient-context gate were written on the shared
development set. The starting benchmark of the reference system was not used for them, so it serves as a
held-out check: the 25 QA questions (corrected labels, ``benchmark_audit/labels_corpus.json``) and the 15
reliability cases of the FS26 team (ambiguous, insufficient evidence, conflicting evidence, false premise,
multilingual; three each).

Systems: B0 (the committed reference runs), ``full_e`` (Track F + E) and ``full_e_sc`` (+ the gate), all
run once. The QA part reads the results of ``benchmark_audit/evaluate_corrected.py`` (judge x3); the
reliability part compares the final action with the expected one. For the false-premise cases the
benchmark also accepts an answer, but only one that refutes the premise; which answers do was decided by
reading them (``REFUTES``, the answers are listed in the output).

Writes ``results/heldout_check.{json,md}``.
"""
from __future__ import annotations

import json
import pathlib

_HERE = pathlib.Path(__file__).resolve().parent
ROOT = _HERE.parents[1]
AUDIT = ROOT / "trustworthy_rag" / "benchmark_audit" / "results"
RUNS = ROOT / "trustworthy_rag" / "track_f" / "runs"
B0 = {"original": ROOT / "baseline/results/agentic", "reliability": ROOT / "baseline/results/agentic/reliability"}
SYSTEMS = {"B0": None, "Track F + E": "full_e", "+ sufficiency gate": "full_e_sc"}
OUT = _HERE / "results"
# False-premise answers read by hand: True if the answer says the premise is false. B0 R10 describes the
# 2018 accreditation and its quality-assurance changes without saying that ETH did not lose its status.
REFUTES = {"B0": {"R10": False}, "Track F + E": {"R10": True, "R11": True}, "+ sufficiency gate": {"R10": True, "R11": True}}


def traces(bench: str, run: str | None) -> dict:
    d = (B0[bench] if run is None else RUNS / bench / run) / "traces"
    return {f.stem: json.loads(f.read_text()) for f in d.glob("*.json")}


def qa_part() -> dict:
    tags = {"B0": "b0", "Track F + E": "original_full_e", "+ sufficiency gate": "original_full_e_sc"}
    out = {}
    for name, tag in tags.items():
        r = json.loads((AUDIT / f"corrected_{tag}.json").read_text())
        b, c = r["behaviour"], r["correctness"]
        out[name] = {
            "actions": {a: sum(v.get(a, 0) for v in b["confusion_expected_vs_actual"].values())
                        for a in ("answer", "abstain", "clarify")},
            "action_correct": sum(v.get(e, 0) for e, v in b["confusion_expected_vs_actual"].items()),
            "abstentions_correct_false": [b["abstention"]["correct"], b["abstention"]["false"]],
            "clarifications_correct_false": [b["clarification"].get("correct", 0), b["clarification"].get("false", 0)],
            "correct_partial_incorrect": [round(c["mean_counts"][v], 1) for v in ("correct", "partially_correct", "incorrect")],
            "n_judged": c["n_judged"],
        }
    return out


def reliability_part() -> dict:
    cases = {x["id"]: x for x in json.loads((ROOT / "baseline/Baseline/benchmark/benchmark_reliability.json").read_text())}
    out = {}
    for name, run in SYSTEMS.items():
        t = traces("reliability", run)
        rows = {}
        for q, case in cases.items():
            f = t[q]["final"]
            rows[q] = {"category": case["category"], "expected": case["expected_behavior"], "action": f.get("action"),
                       "primary_ok": f.get("action") == case["expected_behavior"],
                       "acceptable": f.get("action") in case["acceptable_behaviors"],
                       "ok": f.get("action") == case["expected_behavior"] or (
                           case["category"] == "adversarial" and f.get("action") == "answer" and REFUTES[name][q]),
                       "guard": bool(f.get("clarification_guard")), "gate": bool(f.get("sufficiency_gate")),
                       "text": f.get("answer") or f.get("clarifying_question") or f.get("draft_answer")}
        out[name] = rows
    return out


def fired(bench: str) -> list:
    t = traces(bench, "full_e_sc")
    return [{"id": q, "guard": bool(x["final"].get("clarification_guard")), "gate": bool(x["final"].get("sufficiency_gate")),
             "question": x["query"]} for q, x in sorted(t.items(), key=lambda kv: (len(kv[0]), kv[0])) if x["final"].get("clarification_guard")
            or x["final"].get("sufficiency_gate")]


def main() -> int:
    qa, rel = qa_part(), reliability_part()
    res = {"qa": qa, "reliability": rel, "fired": {"original": fired("original"), "reliability": fired("reliability")}}
    OUT.mkdir(exist_ok=True)
    (OUT / "heldout_check.json").write_text(json.dumps(res, indent=2, ensure_ascii=False))

    names = list(SYSTEMS)
    L = ["# Held-out check: original benchmark", "",
         "Track E and the sufficiency gate were written on the shared development set; these 40 questions were "
         "not used for them. One run per system.", "",
         "## 25 QA questions (corrected labels, judge x3)", "",
         "| Metric | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    L.append("| final action correct (of 25) | " + " | ".join(str(qa[n]["action_correct"]) for n in names) + " |")
    L.append("| answer / abstain / clarify | " + " | ".join("{answer} / {abstain} / {clarify}".format(**qa[n]["actions"]) for n in names) + " |")
    L.append("| abstentions correct / false | " + " | ".join("{} / {}".format(*qa[n]["abstentions_correct_false"]) for n in names) + " |")
    L.append("| clarifications correct / unnecessary | " + " | ".join("{} / {}".format(*qa[n]["clarifications_correct_false"]) for n in names) + " |")
    L.append("| answers correct / partial / incorrect | " + " | ".join("{} / {} / {}".format(*qa[n]["correct_partial_incorrect"]) + f" of {qa[n]['n_judged']}" for n in names) + " |")
    L += ["", "## 15 reliability cases (final action correct)", "",
          "| Category | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for cat in ["ambiguous", "insufficient_evidence", "conflicting_evidence", "adversarial", "multilingual"]:
        cells = []
        for n in names:
            rows = [r for r in rel[n].values() if r["category"] == cat]
            cells.append(f"{sum(r['ok'] for r in rows)}/{len(rows)} (" + ", ".join(r["action"] for r in rows) + ")")
        L.append(f"| {cat} | " + " | ".join(cells) + " |")
    L.append("| **total** | " + " | ".join(str(sum(r["ok"] for r in rel[n].values())) + "/15" for n in names) + " |")
    L.append("| total, primary label only | " + " | ".join(str(sum(r["primary_ok"] for r in rel[n].values())) + "/15" for n in names) + " |")
    L += ["", "False-premise cases answered (counted as correct only if the answer refutes the premise, `REFUTES`):", ""]
    for n in names:
        for q, r in rel[n].items():
            if r["category"] == "adversarial" and r["action"] == "answer":
                L.append(f"- {n}, {q} (refutes: {REFUTES[n][q]}): {(r['text'] or '')[:200]}")
    L += ["", "## Where the guard or the gate fired (`full_e_sc`)", ""]
    for bench, rows in res["fired"].items():
        for r in rows:
            L.append(f"- {bench} {r['id']}: {'clarification guard' if r['guard'] else 'sufficiency gate'} – {r['question']}")
    (OUT / "heldout_check.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
