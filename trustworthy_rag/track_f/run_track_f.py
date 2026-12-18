"""Run the agentic system with the Track F changes on a benchmark.

    python trustworthy_rag/track_f/run_track_f.py --variant full [--benchmark shared] [--limit N]

Variants (one process each, so the retrievers are loaded once per run):

* ``reference`` - unchanged system, rerun here so that every variant shares the
                  same machine and day (the committed B0 is kept as is);
* ``retrieval`` - BM25 fixes and cross-encoder reranking of a 100-candidate pool;
* ``full``      - the Track F system: ``retrieval`` plus whole-chunk evidence for
                  the LLM steps (instead of the first 700 characters).

* ``full_e``    - ``full`` plus the Track E answer handling (``../track_e/answer_handling.py``):
                  generator rules for missing facts, false premises and ambiguous questions,
                  and a clarification guard on answers that list alternative readings.

``full`` vs. ``reference`` is the Track F result; ``retrieval`` separates the
retrieval changes from the evidence window (ablation). The two retrieval changes
are separated without the LLM in ``../shared_benchmark/retrieval_check.py``;
``bm25_fixed`` and ``rerank`` can still be run on their own.

Benchmarks: ``original`` (the 25 starting questions), ``reliability`` (the 15 cases the FS26 team
added), ``shared`` (the HS26 development benchmark) or ``test`` (the held-out test questions,
``../heldout_test/``). The system receives only the case id and the question.

The run writes the same files as the reference ``run_agentic.run_benchmark``
(``traces/<id>.json``, ``answers.json``, ``run_summary.json``), with two
differences in the harness, not in the system:

* it resumes: questions that already have a trace are kept, so an interrupted run
  continues where it stopped (per-question latency and cost are kept in
  ``progress.json``);
* a question whose pipeline raises (e.g. an empty LLM response that is not valid
  JSON, which the reference code does not catch) is retried once and otherwise
  recorded with the final action ``error`` instead of stopping the run.

The settings, model IDs, code commit, benchmark version and index checksum are
added to ``run_summary.json``.
Output: ``runs/<benchmark>/<variant>/``. Evaluate with
``../benchmark_audit/evaluate_corrected.py`` (original) or
``../shared_benchmark/evaluate_shared.py`` (shared).
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import pathlib
import subprocess
import sys
import time
from collections import Counter

_HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_HERE.parent / "shared_benchmark"))
sys.path.insert(0, str(_HERE.parent / "track_e"))
sys.path.insert(0, str(_HERE.parent / "heldout_test"))
sys.path.insert(0, str(_HERE.parents[1] / "baseline" / "src" / "scripts"))

from retrieval_f import RERANK_MODEL, build_rag, widen_evidence  # noqa: E402  (sets up the import paths)
from baseline import config  # noqa: E402
from run_agentic import load_benchmark  # noqa: E402
import shared_benchmark  # noqa: E402
import heldout_test  # noqa: E402
from answer_handling import RuledGenerator, add_clarification_guard  # noqa: E402

# variant: (BM25 fixes, reranking, whole-chunk evidence, Track E answer handling)
VARIANTS = {"reference": (False, False, False, False), "retrieval": (True, True, False, False),
            "full": (True, True, True, False), "full_e": (True, True, True, True),
            "bm25_fixed": (True, False, False, False), "rerank": (False, True, False, False)}


def sha256(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def run_resumable(rag, qa: list, out: pathlib.Path, name: str) -> dict:
    """``run_agentic.run_benchmark`` with resume and per-question error handling."""
    (out / "traces").mkdir(parents=True, exist_ok=True)
    prog_path = out / "progress.json"
    progress = json.loads(prog_path.read_text()) if prog_path.exists() else {}
    for item in qa:
        qid, query = str(item["id"]), item["question"]
        if (out / "traces" / f"{qid}.json").exists():
            continue
        u0, t0, err = rag.llm.usage.as_dict(), time.perf_counter(), None
        for attempt in (1, 2):
            try:
                trace = rag.answer(qid, query, item).to_dict()
                break
            except Exception as e:  # noqa: BLE001 - keep the run going, record the failure
                err = f"{type(e).__name__}: {e}"
                print(f"  {qid} attempt {attempt} failed: {err}", flush=True)
        else:
            trace = {"qid": qid, "query": query, "profile": None, "timeline": [],
                     "final": {"action": "error", "answer": None, "confidence": None, "error": err}}
        dt, u1 = time.perf_counter() - t0, rag.llm.usage.as_dict()
        (out / "traces" / f"{qid}.json").write_text(json.dumps(trace, indent=2, ensure_ascii=False), encoding="utf-8")
        progress[qid] = {"latency_s": round(dt, 2), "cost_usd": round(u1["est_cost_usd"] - u0["est_cost_usd"], 4),
                         "calls": u1["calls"] - u0["calls"], "input_tokens": u1["input_tokens"] - u0["input_tokens"],
                         "output_tokens": u1["output_tokens"] - u0["output_tokens"], "retried": err is not None}
        prog_path.write_text(json.dumps(progress, indent=1), encoding="utf-8")
        f = trace["final"]
        print(f"  {qid:<4} [{f.get('action'):>8}] conf={f.get('confidence')} ({dt:.1f}s) {query[:50]}", flush=True)

    answers, actions = {}, Counter()
    for item in qa:
        qid = str(item["id"])
        f = json.loads((out / "traces" / f"{qid}.json").read_text(encoding="utf-8"))["final"]
        actions[f.get("action", "?")] += 1
        answers[qid] = {"question": item["question"], "action": f.get("action"), "answer": f.get("answer"),
                        "clarifying_question": f.get("clarifying_question"), "confidence": f.get("confidence"),
                        "mode_used": f.get("mode_used"), "latency_s": progress.get(qid, {}).get("latency_s")}
    (out / "answers.json").write_text(json.dumps(answers, indent=2, ensure_ascii=False), encoding="utf-8")
    rec = [progress[str(i["id"])] for i in qa if str(i["id"]) in progress]
    lat = [r["latency_s"] for r in rec if r.get("latency_s") is not None]
    rec = [r for r in rec if r.get("cost_usd") is not None]  # questions run before progress.json have no usage
    return {
        "ablation": name, "n_questions": len(qa), "action_counts": dict(actions),
        "latency_avg_s": round(sum(lat) / len(lat), 2) if lat else None,
        "latency_max_s": max(lat) if lat else None,
        "models": {"generation": config.AGENT_MODEL_GENERATION, "verifier": config.AGENT_MODEL_VERIFIER,
                   "utility": config.AGENT_MODEL_UTILITY},
        "llm_usage": {k: round(sum(r[k] for r in rec), 4) for k in ("calls", "input_tokens", "output_tokens", "cost_usd")}
        | {"est_cost_usd": round(sum(r["cost_usd"] for r in rec), 4)},
        "n_with_usage": len(rec),
        "errors": [q for q, a in answers.items() if a["action"] == "error"],
        "retried": [q for q, r in progress.items() if r.get("retried")],
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", choices=list(VARIANTS), required=True)
    ap.add_argument("--benchmark", choices=["original", "reliability", "shared", "test"], default="original")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--cases", default=None, help="comma-separated case ids (smoke tests)")
    ap.add_argument("--pool", type=int, default=100)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    if not config.have_anthropic_key():
        print("no usable ANTHROPIC_API_KEY in baseline/.env")
        return 1
    fix_bm25, rerank, whole_chunks, track_e = VARIANTS[args.variant]
    name = args.variant
    out = pathlib.Path(args.out) if args.out else _HERE / "runs" / args.benchmark / name
    print(f"{args.benchmark}/{name} (bm25 fixed={fix_bm25}, rerank={rerank}, pool={args.pool}, "
          f"whole-chunk evidence={whole_chunks}, Track E={track_e}) -> {out}")

    if whole_chunks:
        widen_evidence()
    rag = build_rag(fix_bm25, rerank, pool=args.pool)
    if track_e:
        rag.generator = RuledGenerator(rag.llm, k=rag.generator.k)
        add_clarification_guard(rag)
    if args.benchmark == "shared":
        qa = shared_benchmark.questions()
    elif args.benchmark == "test":
        qa = heldout_test.questions()
    else:  # the system gets only the id and the question, never the labels in the benchmark record
        qa = [{"id": i["id"], "question": i["question"]} for i in load_benchmark(args.benchmark)]
    qa = qa[: args.limit] if args.limit else qa
    if args.cases:
        keep = set(args.cases.split(","))
        qa = [i for i in qa if str(i["id"]) in keep]
    summary = run_resumable(rag, qa, out, name)

    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=_HERE, capture_output=True, text=True).stdout.strip()
    dirty = bool(subprocess.run(["git", "status", "--porcelain", str(_HERE.parent)], cwd=_HERE,
                                capture_output=True, text=True).stdout.strip())
    summary["track_f"] = {
        "variant": args.variant, "bm25_fixed": fix_bm25, "rerank": rerank,
        "pool": args.pool if rerank else None, "rerank_model": RERANK_MODEL if rerank else None,
        "whole_chunk_evidence": whole_chunks, "track_e": track_e,
        "benchmark": args.benchmark,
        "benchmark_version": {"shared": shared_benchmark.VERSION, "test": heldout_test.VERSION}.get(args.benchmark),
        "n_questions": len(qa),
        "models": {"generation": config.AGENT_MODEL_GENERATION, "verifier": config.AGENT_MODEL_VERIFIER,
                   "utility": config.AGENT_MODEL_UTILITY},
        "index_sha256": sha256(config.PATH_LANG_NORM_PKL),
        "code_commit": commit + ("+uncommitted" if dirty else ""),
        "run_date": datetime.date.today().isoformat(),
    }
    (out / "run_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
