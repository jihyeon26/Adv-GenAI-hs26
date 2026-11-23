"""Evaluate an agentic run on the corrected starting benchmark (the comparison baseline).

    python baseline/hs26_analysis_additions/benchmark_audit/evaluate_corrected.py               # B0
    python baseline/hs26_analysis_additions/benchmark_audit/evaluate_corrected.py --run DIR --tag NAME

The corrected benchmark (``labels_corpus.json``) keeps the 25 questions and changes
only what the audit showed to be wrong: the expected action of Q1, Q6, Q12, Q17,
Q18 and Q20, and the gold answers of the questions whose answers are not, or only
partly, in the corpus. Each change is documented in the file.

Every run is evaluated the same way:

* behaviour (expected vs. actual action, abstentions, answer coverage) with the
  reference function ``evaluate_agentic.behaviour_metrics``;
* correctness with the reference judge ``evaluate_agentic.judge_correctness`` (same
  prompt and model), repeated ``--repeats`` times because the judge varies between
  runs; accuracy, ECE (``calibration_plot.expected_calibration_error``) and
  confidence by verdict are averaged over the repeats;
* retrieval of the final top-5 chunks against the chunks containing a gold fact
  (``results/gold_evidence.json``), with ``evaluate_agentic.retrieval_metrics``;
* groundedness, recovery and efficiency, which do not depend on the labels.

Judge verdicts are cached in ``_local_outputs/judge_runs_<tag>.json``.
Writes ``results/corrected_<tag>.{json,md}``.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import statistics
import sys

_HERE = pathlib.Path(__file__).resolve().parent
_SRC = _HERE.parents[1] / "src"
sys.path.insert(0, str(_SRC))
sys.path.insert(0, str(_SRC / "scripts"))

from baseline import config  # noqa: E402
from calibration_plot import _SCORE, expected_calibration_error  # noqa: E402
from evaluate_agentic import (behaviour_metrics, groundedness_metrics, judge_correctness,  # noqa: E402
                              load_traces, recovery_metrics, retrieval_metrics)

OUT = _HERE / "results"
VERDICTS = ["correct", "partially_correct", "incorrect"]


def fact_qrels() -> dict:
    audit = json.loads((OUT / "gold_evidence.json").read_text(encoding="utf-8"))
    return {q: {c: 1 for f in r["facts"].values() for c in f["index_chunks"]}
            for q, r in audit.items() if r["gold_status"] in ("in index", "partly in index")}


def correctness(run: dict, conf: dict) -> dict:
    qids = sorted(run, key=int)
    scores = [_SCORE[run[q]] for q in qids]
    return {"counts": {v: sum(run[q] == v for q in qids) for v in VERDICTS},
            "strict_accuracy": sum(s == 1.0 for s in scores) / len(qids),
            "graded_accuracy": sum(scores) / len(qids),
            "ece": expected_calibration_error([conf[q] for q in qids], scores)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default=str(config.PATH_AGENTIC_RESULTS))
    ap.add_argument("--tag", default="b0")
    ap.add_argument("--repeats", type=int, default=3)
    args = ap.parse_args()

    run_dir = pathlib.Path(args.run)
    traces = load_traces(run_dir)
    labels = json.loads((_HERE / "labels_corpus.json").read_text(encoding="utf-8"))

    cache = _HERE / "_local_outputs" / f"judge_runs_{args.tag}.json"
    runs = json.loads(cache.read_text()) if cache.exists() else []
    while len(runs) < args.repeats:
        res = judge_correctness(traces, labels)
        if "error" in res:
            print(res["error"])
            return 1
        runs.append({q: v["verdict"] for q, v in res["per_query"].items()})
        cache.parent.mkdir(exist_ok=True)
        cache.write_text(json.dumps(runs, indent=1))
        print(f"judge run {len(runs)}/{args.repeats} done")
    runs = runs[: args.repeats]

    conf = {q: float(t["final"].get("confidence") or 0.0) for q, t in traces.items()}
    per_run = [correctness(r, conf) for r in runs]
    mean = lambda k: statistics.mean(p[k] for p in per_run)  # noqa: E731
    span = lambda k: (min(p[k] for p in per_run), max(p[k] for p in per_run))  # noqa: E731
    by_verdict = {v: [conf[q] for r in runs for q in r if r[q] == v] for v in VERDICTS}
    summary = json.loads((run_dir / "run_summary.json").read_text())

    res = {
        "run": str(run_dir.relative_to(_HERE.parents[2])) if run_dir.is_relative_to(_HERE.parents[2]) else str(run_dir),
        "tag": args.tag, "judge_model": config.AGENT_MODEL_UTILITY, "repeats": args.repeats,
        "behaviour": behaviour_metrics(traces, labels),
        "correctness": {
            "n_judged": len(runs[0]),
            "mean_counts": {v: statistics.mean(p["counts"][v] for p in per_run) for v in VERDICTS},
            "strict_accuracy": mean("strict_accuracy"), "strict_accuracy_range": span("strict_accuracy"),
            "graded_accuracy": mean("graded_accuracy"), "graded_accuracy_range": span("graded_accuracy"),
            "ece": mean("ece"), "ece_range": span("ece"),
            "mean_confidence_by_verdict": {v: (statistics.mean(x) if x else None) for v, x in by_verdict.items()},
            "per_query_runs": {q: [r[q] for r in runs] for q in sorted(runs[0], key=int)},
        },
        "retrieval_final_top5_gold_fact": retrieval_metrics(traces, labels, fact_qrels()),
        "groundedness": groundedness_metrics(traces),
        "recovery": {k: v for k, v in recovery_metrics(traces).items() if k != "recovered_qids"},
        "efficiency": {"latency_avg_s": summary.get("latency_avg_s"), "latency_max_s": summary.get("latency_max_s"),
                       "est_cost_usd": summary.get("llm_usage", {}).get("est_cost_usd")},
    }
    OUT.mkdir(exist_ok=True)
    (OUT / f"corrected_{args.tag}.json").write_text(json.dumps(res, indent=2), encoding="utf-8")

    b, c, r = res["behaviour"], res["correctness"], res["retrieval_final_top5_gold_fact"]
    mc = c["mean_confidence_by_verdict"]
    rng = lambda k: f"{c[k]:.2f} ({c[k + '_range'][0]:.2f}–{c[k + '_range'][1]:.2f})"  # noqa: E731
    lines = [f"# Corrected benchmark: {args.tag}", "",
             f"Run `{res['run']}`. Labels `labels_corpus.json`; judge {config.AGENT_MODEL_UTILITY}, "
             f"mean of {args.repeats} gradings (range in brackets).", "",
             "| Dimension | Metric | Value |", "|---|---|---|",
             f"| Actions | expected → actual | {json.dumps(b['confusion_expected_vs_actual'])} |",
             f"| | abstentions correct / false | {b['abstention']['correct']} / {b['abstention']['false']} |",
             f"| | answer coverage on answerable | {b['answer_coverage_on_answerable']['answered']}/{b['answer_coverage_on_answerable']['answerable']} |",
             f"| | clarifications correct / unnecessary | {b['clarification'].get('correct', 0)} / {b['clarification'].get('false', 0)} |",
             f"| Correctness | correct / partial / incorrect (mean) | " + " / ".join(f"{c['mean_counts'][v]:.1f}" for v in VERDICTS) + f" of {c['n_judged']} |",
             f"| | strict accuracy | {rng('strict_accuracy')} |",
             f"| | graded accuracy | {rng('graded_accuracy')} |",
             f"| Calibration | ECE | {rng('ece')} |",
             f"| | mean confidence correct / partial / incorrect | " + " / ".join("–" if mc[v] is None else f"{mc[v]:.2f}" for v in VERDICTS) + " |",
             f"| Retrieval | final top-5 vs. gold-fact chunks: P@5 / Recall@5 / MRR@5 ({r.get('n_with_gold')} questions) | "
             f"{r.get('P@5', 0):.2f} / {r.get('Recall@5', 0):.2f} / {r.get('MRR@5', 0):.2f} |",
             f"| Groundedness | grounded-answer rate | {res['groundedness'].get('grounded_answer_rate')} |",
             f"| Recovery | triggered; ended in a grounded answer | {res['recovery'].get('n_recovered')}; {res['recovery'].get('recovery_success')} |",
             f"| Efficiency | latency avg / max (s); cost (USD) | {res['efficiency']['latency_avg_s']} / {res['efficiency']['latency_max_s']}; {res['efficiency']['est_cost_usd']} |",
             "", "Per question (verdict per grading):", ""]
    lines += [f"- Q{q}: {', '.join(v)}" for q, v in c["per_query_runs"].items()]
    (OUT / f"corrected_{args.tag}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
