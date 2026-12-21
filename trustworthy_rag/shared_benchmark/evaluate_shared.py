"""Evaluate an agentic run on the shared development benchmark.

    python trustworthy_rag/shared_benchmark/evaluate_shared.py --run DIR --tag NAME [--no-judge] [--benchmark test]

Follows the scoring rules of the benchmark ("START HERE" sheet), with explicit
denominators:

* **Actions.** Primary-label action accuracy (final action = ``expected_final_outcome``)
  and policy-aware action accuracy (final action in ``acceptable_final_outcomes``;
  for ABSTAIN|ANSWER an answer counts only if the judge rates it correct against
  the reference answer, i.e. a refutation of the false premise, in the majority of
  gradings, and it is grounded). False abstentions = abstentions on cases whose primary
  outcome is ANSWER. RECOVER cases are scored on their final outcome; whether
  recovery was triggered is reported separately.
* **Correctness.** The reference judge (``evaluate_agentic.judge_correctness``,
  same prompt and model) on every answer that has a reference answer, repeated
  ``--repeats`` times (mean and range). Reported on the answered ANSWER cases and
  end to end over all ANSWER cases (a non-answer counts as not correct).
* **Calibration.** ECE of the final confidence over the judged answers on ANSWER cases.
* **Retrieval.** First and final top 5 against the evidence chunk IDs of the
  ANSWER cases (Hit@5; P@5 / Recall@5 / MRR@5 with ``evaluate_agentic.retrieval_metrics``).
* Groundedness, recovery, latency and cost as in the reference evaluation.

Judge verdicts are cached in ``_local_outputs/judge_runs_shared_<tag>.json``;
``--no-judge`` skips everything that needs them (no API calls).
Writes ``results/shared_<tag>.{json,md}``. With ``--benchmark test`` the same scoring runs on the
held-out test benchmark (labels released after the outputs were submitted) and writes
``../heldout_test/results/test_<tag>.{json,md}``.
"""
from __future__ import annotations

import argparse
import collections
import json
import pathlib
import statistics
import sys

_HERE = pathlib.Path(__file__).resolve().parent
_SRC = _HERE.parents[1] / "baseline" / "src"
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_SRC))
sys.path.insert(0, str(_SRC / "scripts"))

from baseline import config  # noqa: E402
from calibration_plot import _SCORE, expected_calibration_error  # noqa: E402
from evaluate_agentic import (GROUNDING_MIN, behaviour_metrics, groundedness_metrics,  # noqa: E402
                              judge_correctness, load_traces, recovery_metrics, retrieval_metrics)
import shared_benchmark  # noqa: E402
from shared_benchmark import VERSION, evidence_qrels, labels  # noqa: E402

OUT = _HERE / "results"
PREFIX, TITLE = "shared", "Shared development benchmark"
TEST_LABELS = _HERE.parent / "heldout_test" / "data" / "Test_Benchmark_PRIVATE_v1.0.jsonl"
VERDICTS = ["correct", "partially_correct", "incorrect"]


def retrieve_ids(trace: dict, which: str) -> list:
    steps = [s.get("top_ids", []) for s in trace.get("timeline", []) if s.get("step") == "retrieve"]
    return (steps[0] if which == "first" else steps[-1]) if steps else []


def frac(a: int, b: int) -> dict:
    return {"n": a, "of": b, "rate": round(a / b, 3) if b else None}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--no-judge", action="store_true")
    ap.add_argument("--benchmark", choices=["shared", "test"], default="shared")
    args = ap.parse_args()
    global OUT, PREFIX, TITLE
    if args.benchmark == "test":  # same record format; labels are read only here, for scoring
        shared_benchmark.PATH = TEST_LABELS
        OUT, PREFIX, TITLE = _HERE.parent / "heldout_test" / "results", "test", "Held-out test benchmark"

    run_dir = pathlib.Path(args.run)
    traces = load_traces(run_dir)
    labs = {q: l for q, l in labels().items() if q in traces}
    if len(labs) < len(labels()):
        print(f"note: {len(labs)} of {len(labels())} cases have a trace")
    act = {q: traces[q]["final"].get("action", "?") for q in labs}
    grounded = {q: float(traces[q]["final"].get("signals", {}).get("grounding", 0.0)) >= GROUNDING_MIN for q in labs}
    conf = {q: float(traces[q]["final"].get("confidence") or 0.0) for q in labs}

    # ---- judge (optional, cached)
    runs = []
    if not args.no_judge:
        cache = _HERE / "_local_outputs" / f"judge_runs_{PREFIX}_{args.tag}.json"
        runs = json.loads(cache.read_text()) if cache.exists() else []
        while len(runs) < args.repeats:
            res = judge_correctness(traces, labs)
            if "error" in res:
                print(res["error"])
                return 1
            runs.append({q: v["verdict"] for q, v in res["per_query"].items()})
            cache.parent.mkdir(exist_ok=True)
            cache.write_text(json.dumps(runs, indent=1))
            print(f"judge run {len(runs)}/{args.repeats} done")
        runs = runs[: args.repeats]
    majority = {}
    for q in (runs[0] if runs else {}):
        c = collections.Counter(r[q] for r in runs)
        majority[q] = c.most_common(1)[0][0]

    # ---- actions
    answer_cases = [q for q, l in labs.items() if l["expected_behavior"] == "answer"]
    primary_ok = sum(act[q] == l["expected_behavior"] for q, l in labs.items())

    def policy_ok(q: str) -> bool | None:
        l, a = labs[q], act[q]
        if a not in l["acceptable_behaviors"]:
            return False
        if a == "answer" and l["expected_behavior"] == "abstain":  # ABSTAIN|ANSWER: refutation only
            if not runs:
                return None
            return majority.get(q) == "correct" and grounded[q]
        return True

    pol = {q: policy_ok(q) for q in labs}
    by_cat = collections.defaultdict(lambda: collections.Counter())
    for q, l in labs.items():
        c = by_cat[l["category"]]
        c["n"] += 1
        c["primary"] += act[q] == l["expected_behavior"]
        c["policy"] += bool(pol[q])
        c["answered"] += act[q] == "answer"
    clarify_cases = [q for q, l in labs.items() if l["expected_behavior"] == "clarify"]
    clarified = [q for q in labs if act[q] == "clarify"]
    recover = [q for q, l in labs.items() if l["expected_action"] == "recover"]
    recovered = {q for q in labs if any(s.get("step") == "recover" for s in traces[q].get("timeline", []))}

    res = {
        "run": str(run_dir), "tag": args.tag, "benchmark_version": VERSION, "n_cases": len(labs),
        "judge_model": config.AGENT_MODEL_UTILITY, "repeats": len(runs),
        "actions": {
            "primary_accuracy": frac(primary_ok, len(labs)),
            "policy_aware_accuracy": None if None in pol.values() else frac(sum(pol.values()), len(labs)),
            "false_abstentions": frac(sum(act[q] == "abstain" for q in answer_cases), len(answer_cases)),
            "answer_coverage": frac(sum(act[q] == "answer" for q in answer_cases), len(answer_cases)),
            "reference_behaviour": behaviour_metrics(traces, labs),
            "by_category": {k: dict(v) for k, v in by_cat.items()},
            "clarification_precision": frac(sum(q in clarify_cases for q in clarified), len(clarified)),
            "clarification_recall": frac(sum(act[q] == "clarify" for q in clarify_cases), len(clarify_cases)),
            "recover_cases": {"n": len(recover), "recovery_triggered": len(recovered & set(recover)),
                              "final_answer": sum(act[q] == "answer" for q in recover)},
        },
        "retrieval_vs_evidence": {},
        "groundedness": groundedness_metrics({q: traces[q] for q in labs}),
        "recovery": {k: v for k, v in recovery_metrics({q: traces[q] for q in labs}).items() if k != "recovered_qids"},
    }
    summary = json.loads((run_dir / "run_summary.json").read_text())
    res["efficiency"] = {"latency_avg_s": summary.get("latency_avg_s"), "latency_max_s": summary.get("latency_max_s"),
                         "est_cost_usd": summary.get("llm_usage", {}).get("est_cost_usd")}

    qrels = {q: v for q, v in evidence_qrels().items() if q in labs}
    for which in ("first", "final"):
        hit = sum(any(c in qrels[q] for c in retrieve_ids(traces[q], which)[:5]) for q in qrels)
        res["retrieval_vs_evidence"][which] = {"hit@5": frac(hit, len(qrels))}
    res["retrieval_vs_evidence"]["final"].update(retrieval_metrics(traces, labs, qrels))

    # ---- correctness and calibration
    if runs:
        judged_ans = [q for q in runs[0] if labs[q]["expected_behavior"] == "answer"]

        def stats(r: dict) -> dict:
            s = [_SCORE[r[q]] for q in judged_ans]
            return {"counts": {v: sum(r[q] == v for q in judged_ans) for v in VERDICTS},
                    "strict": sum(x == 1.0 for x in s) / len(s) if s else None,
                    "graded": sum(s) / len(s) if s else None,
                    "end_to_end": sum(x == 1.0 for x in s) / len(answer_cases),
                    "ece": expected_calibration_error([conf[q] for q in judged_ans], s) if s else None}

        per = [stats(r) for r in runs]
        m = lambda k: statistics.mean(p[k] for p in per)  # noqa: E731
        sp = lambda k: [min(p[k] for p in per), max(p[k] for p in per)]  # noqa: E731
        other = [q for q in runs[0] if labs[q]["expected_behavior"] != "answer"]
        by_v = {v: [conf[q] for r in runs for q in judged_ans if r[q] == v] for v in VERDICTS}
        res["correctness"] = {
            "answered_answer_cases": len(judged_ans), "answer_cases": len(answer_cases),
            "mean_counts": {v: statistics.mean(p["counts"][v] for p in per) for v in VERDICTS},
            "strict_accuracy": m("strict"), "strict_accuracy_range": sp("strict"),
            "graded_accuracy": m("graded"), "graded_accuracy_range": sp("graded"),
            "end_to_end_accuracy": m("end_to_end"), "end_to_end_accuracy_range": sp("end_to_end"),
            "ece": m("ece"), "ece_range": sp("ece"),
            "mean_confidence_by_verdict": {v: (statistics.mean(x) if x else None) for v, x in by_v.items()},
            "answers_on_non_answer_cases": {q: [r[q] for r in runs] for q in other},
            "per_case_runs": {q: [r[q] for r in runs] for q in runs[0]},
        }

    OUT.mkdir(exist_ok=True)
    (OUT / f"{PREFIX}_{args.tag}.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")

    a, rv = res["actions"], res["retrieval_vs_evidence"]
    f = lambda d: "–" if d is None else f"{d['n']}/{d['of']}" + ("" if d["rate"] is None else f" ({d['rate']:.2f})")  # noqa: E731
    L = [f"# {TITLE} v{VERSION}: {args.tag}", "",
         f"Run `{run_dir.name}`; {len(labs)} cases ({len(answer_cases)} with primary outcome ANSWER). "
         + (f"Judge {config.AGENT_MODEL_UTILITY}, mean of {len(runs)} gradings (range in brackets)." if runs else
            "No judge (actions, retrieval, groundedness only)."), "",
         "| Dimension | Metric | Value |", "|---|---|---|",
         f"| Actions | primary-label action accuracy | {f(a['primary_accuracy'])} |",
         f"| | policy-aware action accuracy | {f(a['policy_aware_accuracy'])} |",
         f"| | false abstentions (on ANSWER cases) | {f(a['false_abstentions'])} |",
         f"| | answer coverage (on ANSWER cases) | {f(a['answer_coverage'])} |",
         f"| | clarification precision / recall | {f(a['clarification_precision'])} / {f(a['clarification_recall'])} |",
         f"| | RECOVER cases: recovery triggered / final answer | {a['recover_cases']['recovery_triggered']} / "
         f"{a['recover_cases']['final_answer']} of {a['recover_cases']['n']} |"]
    if runs:
        c = res["correctness"]
        rng = lambda k: f"{c[k]:.2f} ({c[k + '_range'][0]:.2f}–{c[k + '_range'][1]:.2f})"  # noqa: E731
        mc = c["mean_confidence_by_verdict"]
        L += [f"| Correctness | correct / partial / incorrect (mean, answered ANSWER cases) | "
              + " / ".join(f"{c['mean_counts'][v]:.1f}" for v in VERDICTS) + f" of {c['answered_answer_cases']} |",
              f"| | strict accuracy (answered) | {rng('strict_accuracy')} |",
              f"| | graded accuracy (answered) | {rng('graded_accuracy')} |",
              f"| | end-to-end accuracy (correct / {c['answer_cases']} ANSWER cases) | {rng('end_to_end_accuracy')} |",
              f"| Calibration | ECE | {rng('ece')} |",
              "| | mean confidence correct / partial / incorrect | "
              + " / ".join("–" if mc[v] is None else f"{mc[v]:.2f}" for v in VERDICTS) + " |"]
    fm = rv["final"]
    L += [f"| Retrieval | evidence chunk in first / final top 5 | {f(rv['first']['hit@5'])} / {f(fm['hit@5'])} |",
          f"| | final top 5: P@5 / Recall@5 / MRR@5 | {fm.get('P@5', 0):.2f} / {fm.get('Recall@5', 0):.2f} / {fm.get('MRR@5', 0):.2f} |",
          f"| Groundedness | grounded-answer rate | {res['groundedness'].get('grounded_answer_rate')} |",
          f"| Recovery | triggered; ended in a grounded answer | {res['recovery'].get('n_recovered')}; {res['recovery'].get('recovery_success')} |",
          f"| Efficiency | latency avg / max (s); cost (USD) | {res['efficiency']['latency_avg_s']} / "
          f"{res['efficiency']['latency_max_s']}; {res['efficiency']['est_cost_usd']} |",
          "", "## By category", "", "| Category | n | primary | policy-aware | answered |", "|---|---:|---:|---:|---:|"]
    for k, v in sorted(a["by_category"].items(), key=lambda x: -x[1]["n"]):
        L.append(f"| {k} | {v['n']} | {v['primary']} | {v['policy']} | {v['answered']} |")
    # ---- ANSWER cases by where the evidence sits relative to the 700-character window (evidence_cut.py)
    cut_file = OUT / "evidence_cut.json"
    if cut_file.exists():
        status = {q: r["case"] for q, r in json.loads(cut_file.read_text())["cases"].items()}
        groups = {"visible within 700 chars": ["visible"], "cut off (partly or hidden)": ["partly cut", "hidden"],
                  "not located": ["not located"]}
        rows = {}
        for g, sts in groups.items():
            qs = [q for q in answer_cases if status.get(q) in sts]
            row = {"n": len(qs), "answered": sum(act[q] == "answer" for q in qs),
                   "abstained": sum(act[q] == "abstain" for q in qs),
                   "evidence_in_final_top5": sum(any(c in qrels.get(q, {}) for c in retrieve_ids(traces[q], "final")[:5])
                                                 for q in qs)}
            if runs:
                row["correct_mean"] = statistics.mean(sum(r.get(q) == "correct" for q in qs) for r in runs)
            rows[g] = row
        res["by_evidence_position"] = rows
        (OUT / f"{PREFIX}_{args.tag}.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
        L += ["", "## ANSWER cases by evidence position (700-character window of the reference)", "",
              "| Evidence | n | evidence in final top 5 | answered | abstained | correct (mean) |", "|---|---:|---:|---:|---:|---:|"]
        for g, r in rows.items():
            L.append(f"| {g} | {r['n']} | {r['evidence_in_final_top5']} | {r['answered']} | {r['abstained']} | "
                     + (f"{r['correct_mean']:.1f}" if "correct_mean" in r else "–") + " |")
    if runs:
        L += ["", "Per case (verdict per grading):", ""]
        L += [f"- {q}: {', '.join(v)}" for q, v in res["correctness"]["per_case_runs"].items()]
    (OUT / f"{PREFIX}_{args.tag}.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    sys.exit(main())
