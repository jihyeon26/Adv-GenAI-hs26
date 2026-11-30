"""Retrieval on the shared development benchmark against its evidence chunk IDs (no LLM).

    python trustworthy_rag/shared_benchmark/retrieval_check.py

For every ANSWER case with evidence chunk IDs, each Track F variant (reference,
bm25_fixed, rerank, and retrieval = both changes) retrieves the top 8 for the original question in every
mode the agent can choose, exactly as ``RetrievalCoordinator.retrieve`` returns
them to the agent. Reported per variant and mode: Hit@5 (an evidence chunk among
the five the generator reads), Hit@8, MRR@8, plus per-category Hit@5.

This is the retrieval step only: the agent's own mode choice, query rewriting and
recovery come in with the agentic runs.

Writes ``results/retrieval_check.{json,md}``.
"""
from __future__ import annotations

import collections
import json
import pathlib
import sys
import time

_HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_HERE.parent / "track_f"))

from retrieval_f import FixedBM25, Reranker, RerankingCoordinator  # noqa: E402  (sets up paths)
from agentic.retrieval import ALL_MODES, RetrievalCoordinator  # noqa: E402
from baseline.orchestration import BaselineSystem  # noqa: E402
from baseline.retrievers import load_bm25, load_dense, load_graphrag  # noqa: E402
from shared_benchmark import VERSION, labels  # noqa: E402

OUT = _HERE / "results"
VARIANTS = ["reference", "bm25_fixed", "rerank", "retrieval"]
MODES = ["bm25", "dense", "graphrag", "waterfall", "voting", "confidence"]
assert set(MODES) == set(ALL_MODES)


def main() -> int:
    labs = {q: l for q, l in labels().items() if l["expected_behavior"] == "answer" and l["evidence_chunk_ids"]}
    bm25, dense, graph = load_bm25(), load_dense(), load_graphrag()
    sys_ref = BaselineSystem(bm25=bm25, dense=dense, graph=graph)
    sys_fix = BaselineSystem(bm25=FixedBM25(bm25), dense=dense, graph=graph)
    rr = Reranker()
    coords = {"reference": RetrievalCoordinator(sys_ref), "bm25_fixed": RetrievalCoordinator(sys_fix),
              "rerank": RerankingCoordinator(sys_ref, rr), "retrieval": RerankingCoordinator(sys_fix, rr)}

    ranks: dict = {}  # case -> variant -> mode -> first evidence rank in top 8 (None if absent)
    t0 = time.time()
    for i, (q, lab) in enumerate(labs.items(), 1):
        gold = set(lab["evidence_chunk_ids"])
        ranks[q] = {}
        for v, co in coords.items():
            ranks[q][v] = {}
            for m in MODES:
                ids = [c.chunk_id for c in co.retrieve(lab["question"], m, top_k=8)]
                ranks[q][v][m] = next((r for r, c in enumerate(ids, 1) if c in gold), None)
        print(f"{i}/{len(labs)} {q} ({time.time() - t0:.0f}s)", flush=True)

    def agg(qs, v, m):
        rs = [ranks[q][v][m] for q in qs]
        n = len(rs)
        return {"n": n, "hit5": sum(1 for r in rs if r and r <= 5), "hit8": sum(1 for r in rs if r),
                "mrr8": round(sum(1 / r for r in rs if r) / n, 3)}

    qs = list(labs)
    summary = {v: {m: agg(qs, v, m) for m in MODES} for v in VARIANTS}
    cats = collections.defaultdict(list)
    for q in qs:
        cats[labs[q]["category"]].append(q)
    by_cat = {c: {v: {m: agg(cq, v, m)["hit5"] for m in MODES} for v in VARIANTS} for c, cq in cats.items()}

    OUT.mkdir(exist_ok=True)
    (OUT / "retrieval_check.json").write_text(json.dumps(
        {"benchmark_version": VERSION, "n_cases": len(qs), "summary": summary, "by_category_hit5": by_cat,
         "ranks": ranks}, indent=1), encoding="utf-8")

    n = len(qs)
    L = [f"# Retrieval on the shared development benchmark v{VERSION} (no LLM)", "",
         f"{n} ANSWER cases with evidence chunk IDs; original question; top 8 per mode as returned to the agent. "
         "Hit@5 = an evidence chunk among the five chunks the generator reads.", "",
         "## Hit@5 / Hit@8 (of %d), MRR@8" % n, "",
         "| Mode | " + " | ".join(VARIANTS) + " |", "|---|" + "---|" * len(VARIANTS)]
    for m in MODES:
        L.append(f"| {m} | " + " | ".join(
            f"{summary[v][m]['hit5']} / {summary[v][m]['hit8']}, {summary[v][m]['mrr8']:.2f}" for v in VARIANTS) + " |")
    L += ["", "## Hit@5 by category (reference → retrieval, per mode)", "",
          "| Category | n | " + " | ".join(MODES) + " |", "|---|---|" + "---|" * len(MODES)]
    for c, cq in sorted(cats.items(), key=lambda x: -len(x[1])):
        L.append(f"| {c} | {len(cq)} | " + " | ".join(
            f"{by_cat[c]['reference'][m]} → {by_cat[c]['retrieval'][m]}" for m in MODES) + " |")
    lost = sorted(q for q in qs if any(ranks[q]["reference"][m] and ranks[q]["reference"][m] <= 5
                                       and not (ranks[q]["retrieval"][m] and ranks[q]["retrieval"][m] <= 5) for m in MODES))
    never = sorted(q for q in qs if not any(ranks[q][v][m] for v in VARIANTS for m in MODES))
    L += ["", f"Cases in the reference top 5 of some mode but not in the retrieval top 5 of that mode: "
          f"{', '.join(lost) or 'none'}.", f"Cases whose evidence no variant retrieves in any mode: {', '.join(never) or 'none'}."]
    (OUT / "retrieval_check.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    sys.exit(main())
