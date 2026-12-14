"""Sufficient-context gate: abstain when the evidence the generator read does not contain the answer.

After Track F and E, insufficient-evidence questions are still answered with grounded non-answers
("the chunks do not specify ..."): the verifier accepts them because every sentence is supported. Following
Joren et al. (ICLR 2025, "Sufficient Context: A New Lens on Retrieval Augmented Generation Systems"), a
separate autorater judges whether the context is *sufficient*, i.e. contains the specific information the
question asks for, and the system abstains when it is not.

Design, fixed before any result was seen (so that the gate is not tuned on the development set):

* the autorater reads the user's question and the five chunks the final generation step read (whole
  chunks, as in Track F); it does not see the answer, the gold label or the reference answer;
* context counts as sufficient if it states the specific fact asked for, or shows that the question's
  premise is false (then a grounded correction is possible);
* model: the utility model of the reference system (Claude Haiku 4.5), one call per answered question;
* gate: a final ``answer`` whose context is rated insufficient becomes ``abstain``; clarifications and
  abstentions are left as they are. No threshold, no second rule.

One change was made after a 3-case smoke test: the rater rated a false-premise question (G01-006) as
insufficient although the chunks refute the premise, so the premise check became a separate field
(``premise_false``), and context counts as sufficient if either field is true, as defined above.

The gate runs after the pipeline, so it is evaluated offline on existing runs: ``--run full_e`` rates every
answered case, writes ``runs/<benchmark>/<run>_sc/`` (same traces with the gate applied) and the ratings to
``results/sufficiency_[<benchmark>_]<run>.json``. ``add_sufficiency_gate(rag)`` applies the same gate in a
live run.

Outcome: not adopted. On the development set the gate fixed all insufficient-evidence cases (primary action
accuracy 67 -> 68 of 80) but also blocked two answers whose evidence was partial or implicit. On the
original benchmark, which was not used to design it (``heldout_check.py``), it blocked 8 of 21 answers,
among them correct ones that combine several chunks (Q2, Q10), and mean correct answers fell from 10.3 to
5.7 with no gain in action accuracy.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import pickle
import shutil
import sys
import time

_HERE = pathlib.Path(__file__).resolve().parent
_WORK = _HERE.parent
for p in (_WORK.parent / "baseline" / "src",):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from agentic.llm import LLMClient  # noqa: E402
from baseline import config  # noqa: E402

RUNS = _WORK / "track_f" / "runs"
OUT = _HERE / "results"
K = 5  # chunks the generator reads

SYSTEM = """You check whether retrieved evidence is sufficient to answer a question about ETH Zurich.

The evidence is SUFFICIENT if it states the specific information the question asks for (the number, amount,
name, date, place, reason or property), so that a definitive answer can be given from the evidence alone,
or if it clearly shows that the question's premise is false.

The evidence is NOT SUFFICIENT if it only contains related information: the right topic or person but not
the specific fact asked for, a different year, a different entity, or a vague statement where a specific
value is asked for. Do not use outside knowledge.

First name what the question asks for and quote the evidence that states it (or leave the quote empty).
Then check whether the question assumes something (an event, a decision, a fact) that the evidence shows
to be false; if so, set premise_false to true. Then decide whether the evidence is sufficient."""

SCHEMA = {
    "type": "object",
    "properties": {
        "asked_for": {"type": "string"},
        "quote": {"type": "string"},
        "premise_false": {"type": "boolean"},
        "sufficient": {"type": "boolean"},
    },
    "required": ["asked_for", "quote", "premise_false", "sufficient"],
    "additionalProperties": False,
}


def chunk_texts() -> dict:
    with open(config.PATH_LANG_NORM_PKL, "rb") as fh:
        return {d.metadata["chunk_id"]: d.metadata.get("original_text") or d.page_content for d in pickle.load(fh)}


def generator_chunks(trace: dict) -> list:
    """IDs of the chunks the last generation step read (the last retrieve step logs the top K)."""
    steps = [s.get("top_ids", []) for s in trace.get("timeline", []) if s.get("step") == "retrieve"]
    return steps[-1][:K] if steps else []


def rate(llm: LLMClient, question: str, ids: list, texts: dict) -> dict:
    evidence = "\n\n".join(f"[{c}] {texts.get(c, '')}" for c in ids)
    t0, c0 = time.time(), llm.usage.est_cost_usd
    data = llm.complete_json(system=SYSTEM, user=f"Question: {question}\n\nEvidence:\n{evidence}",
                             schema=SCHEMA, model=config.AGENT_MODEL_UTILITY, max_tokens=400)
    premise_false = bool(data.get("premise_false", False))
    return {"sufficient": bool(data.get("sufficient", True)) or premise_false, "premise_false": premise_false,
            "asked_for": data.get("asked_for", ""),
            "quote": data.get("quote", ""), "chunks": ids, "latency_s": round(time.time() - t0, 2),
            "cost_usd": round(llm.usage.est_cost_usd - c0, 5)}


def gate(final: dict, rating: dict) -> dict | None:
    """The gated final block, or None if the gate leaves the final action unchanged."""
    if final.get("action") != "answer" or rating["sufficient"]:
        return None
    return {**final, "action": "abstain", "answer": None, "confidence": 0.0, "draft_answer": final.get("answer"),
            "sufficiency_gate": True}


def add_sufficiency_gate(rag, llm: LLMClient | None = None) -> None:
    """Wrap ``rag.answer`` so that an answer on insufficient context becomes an abstention."""
    original, texts, llm = rag.answer, chunk_texts(), llm or rag.llm

    def answer(qid, query, qa_item=None):
        trace = original(qid, query, qa_item)
        if trace.final.get("action") == "answer":
            r = rate(llm, query, generator_chunks({"timeline": trace.timeline}), texts)
            trace.log("sufficiency", sufficient=r["sufficient"], asked_for=r["asked_for"], quote=r["quote"])
            new = gate(trace.final, r)
            if new:
                trace.final = new
                trace.log("decide", action="abstain", reason="context rated insufficient → abstain")
                trace.log("final", **new)
        return trace

    rag.answer = answer


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, help="run folder under track_f/runs/<benchmark>/, e.g. full_e")
    ap.add_argument("--benchmark", choices=["shared", "original", "reliability"], default="shared")
    ap.add_argument("--limit", type=int, help="rate only the first N answered cases (smoke test)")
    args = ap.parse_args()

    src, dst = RUNS / args.benchmark / args.run, RUNS / args.benchmark / f"{args.run}_sc"
    prefix = "" if args.benchmark == "shared" else f"{args.benchmark}_"
    cache_path = OUT / f"sufficiency_{prefix}{args.run}.json"
    ratings = json.loads(cache_path.read_text()) if cache_path.exists() else {}
    traces = {f.stem: json.loads(f.read_text()) for f in sorted((src / "traces").glob("*.json"))}
    answered = [q for q, t in traces.items() if t["final"].get("action") == "answer"]
    todo = [q for q in answered if q not in ratings][: args.limit]

    llm, texts = LLMClient(), chunk_texts()
    for i, q in enumerate(todo, 1):
        ratings[q] = rate(llm, traces[q]["query"], generator_chunks(traces[q]), texts)
        print(f"{i}/{len(todo)} {q} sufficient={ratings[q]['sufficient']}", flush=True)
        OUT.mkdir(exist_ok=True)
        cache_path.write_text(json.dumps(ratings, indent=1, ensure_ascii=False))
    usage = llm.usage.as_dict()
    print("autorater usage this call:", usage)
    if any(q not in ratings for q in answered):
        print("not all answered cases rated; gated run not written")
        return 0

    # gated copy of the run
    if dst.exists():
        shutil.rmtree(dst)
    (dst / "traces").mkdir(parents=True)
    answers = json.loads((src / "answers.json").read_text())
    gated = []
    for q, t in traces.items():
        r = ratings.get(q)
        new = gate(t["final"], r) if r else None
        if r:
            t["timeline"].append({"step": "sufficiency", "sufficient": r["sufficient"], "asked_for": r["asked_for"],
                                  "quote": r["quote"]})
        if new:
            t["timeline"].append({"step": "decide", "action": "abstain", "reason": "context rated insufficient → abstain"})
            t["timeline"].append({"step": "final", **new})
            t["final"] = new
            answers[q].update(action="abstain", answer=None)
            gated.append(q)
        (dst / "traces" / f"{q}.json").write_text(json.dumps(t, indent=2, ensure_ascii=False))
    (dst / "answers.json").write_text(json.dumps(answers, indent=2, ensure_ascii=False))

    summary = json.loads((src / "run_summary.json").read_text())
    rated = [ratings[q] for q in answered]
    summary["sufficiency_gate"] = {"model": config.AGENT_MODEL_UTILITY, "rated": len(rated), "gated": gated,
                                   "mean_latency_s": round(sum(r["latency_s"] for r in rated) / len(rated), 2),
                                   "cost_usd": round(sum(r["cost_usd"] for r in rated), 4)}
    summary["llm_usage"]["est_cost_usd"] = round(summary["llm_usage"]["est_cost_usd"] + summary["sufficiency_gate"]["cost_usd"], 4)
    n = summary.get("n_questions", len(traces))
    summary["latency_avg_s"] = round(summary["latency_avg_s"] + sum(r["latency_s"] for r in rated) / n, 2)
    (dst / "run_summary.json").write_text(json.dumps(summary, indent=2))

    # judge verdicts carry over for the answers that are still answers
    judge = _WORK / ("shared_benchmark" if args.benchmark == "shared" else "benchmark_audit") / "_local_outputs"
    tag = f"shared_{args.run}" if args.benchmark == "shared" else f"{args.benchmark}_{args.run}"
    src_cache = judge / f"judge_runs_{tag}.json"
    if src_cache.exists():
        runs = [{q: v for q, v in r.items() if q not in gated} for r in json.loads(src_cache.read_text())]
        (judge / f"judge_runs_{tag}_sc.json").write_text(json.dumps(runs, indent=1))
    print(f"gated {len(gated)} of {len(answered)} answers:", gated)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
