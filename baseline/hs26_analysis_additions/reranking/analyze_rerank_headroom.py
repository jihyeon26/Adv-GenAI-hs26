"""Reranking headroom of the original baseline, from committed outputs only.

    python baseline/hs26_analysis_additions/reranking/analyze_rerank_headroom.py

Uses the previous team's committed top-100 runs (results/baseline/run_*.json)
and the original qrels (Baseline/benchmark/score/fixed_size, relevance >= 0.5,
as in baseline.evaluation.load_qrels). No retriever is rebuilt, no LLM is called.

For each orchestration strategy it reports how often a relevant chunk is
retrieved somewhere in the top-100 but not in the top-5 (the part a reranker
could recover), and how much of each ranking was judged at all (qrels are
pooled from earlier runs, so unjudged chunks are counted as non-relevant).
Writes reranking/results/rerank_headroom.{json,md}.
"""
from __future__ import annotations

import json
import pathlib
import statistics
import sys
from collections import defaultdict

_HERE = pathlib.Path(__file__).resolve().parent
_SRC = _HERE.parents[1] / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from baseline import config  # noqa: E402

STRATEGIES = ("Confidence", "Voting", "Waterfall")
OUT_DIR = _HERE / "results"


def load_qrels() -> tuple[dict, set]:
    relevant, judged = defaultdict(set), set()
    for fp in config.PATH_QRELS_FIXED.glob("*.json"):
        judged.add(fp.stem)
        for qid, payload in json.loads(fp.read_text(encoding="utf-8")).items():
            if payload.get("relevance_score", 0.0) >= 0.5:
                relevant[qid].add(fp.stem)
    return dict(relevant), judged


def analyse(strategy: str, relevant: dict, judged: set) -> dict:
    run = json.loads((config.PATH_RESULTS / f"run_{strategy}.json").read_text(encoding="utf-8"))
    per_query, first_ranks = {}, []
    for qid, scores in run.items():
        if not relevant.get(qid):
            continue
        ranked = [cid for cid, _ in sorted(scores.items(), key=lambda kv: -kv[1])]
        ranks = [i + 1 for i, cid in enumerate(ranked) if cid in relevant[qid]]
        first = ranks[0] if ranks else None
        if first:
            first_ranks.append(first)
        per_query[qid] = {
            "first_relevant_rank": first,
            "relevant_in_top5": sum(r <= 5 for r in ranks),
            "relevant_in_top100": len(ranks),
            "judged_share_top5": sum(c in judged for c in ranked[:5]) / max(len(ranked[:5]), 1),
            "judged_share_top100": sum(c in judged for c in ranked) / max(len(ranked), 1),
        }
    pq = per_query.values()
    n = len(per_query)
    return {
        "queries": n,
        "hit_at_5": sum(q["relevant_in_top5"] > 0 for q in pq),
        "hit_at_100": sum(q["relevant_in_top100"] > 0 for q in pq),
        "rerank_recoverable": sum(q["relevant_in_top5"] == 0 and q["relevant_in_top100"] > 0 for q in pq),
        "median_first_relevant_rank": statistics.median(first_ranks) if first_ranks else None,
        "mean_judged_share_top5": round(statistics.mean(q["judged_share_top5"] for q in pq), 3),
        "mean_judged_share_top100": round(statistics.mean(q["judged_share_top100"] for q in pq), 3),
        "per_query": per_query,
    }


def main() -> int:
    relevant, judged = load_qrels()
    res = {s: analyse(s, relevant, judged) for s in STRATEGIES}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "rerank_headroom.json").write_text(json.dumps(res, indent=2), encoding="utf-8")

    lines = [
        "# Reranking headroom (original baseline, committed runs)",
        "",
        f"qrels: {len(judged)} judged chunks, relevance >= 0.5; {len(relevant)} questions with relevant chunks.",
        "",
        "| Strategy | relevant in top-5 | relevant in top-100 | top-100 only (reranker could recover) "
        "| median first relevant rank | judged share top-5 / top-100 |",
        "|---|---|---|---|---|---|",
    ]
    for s, r in res.items():
        lines.append(
            f"| {s} | {r['hit_at_5']}/{r['queries']} | {r['hit_at_100']}/{r['queries']} | "
            f"{r['rerank_recoverable']}/{r['queries']} | {r['median_first_relevant_rank']:g} | "
            f"{r['mean_judged_share_top5']:.2f} / {r['mean_judged_share_top100']:.2f} |"
        )
    (OUT_DIR / "rerank_headroom.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
