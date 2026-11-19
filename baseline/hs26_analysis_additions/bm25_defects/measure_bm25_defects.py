"""Measure the two BM25 defects of the reference system on the original index.

    python baseline/hs26_analysis_additions/bm25_defects/measure_bm25_defects.py [--no-translate]

Defect 1 (query not normalised): the index holds lowercased, punctuation-free,
Snowball-stemmed text, but ``BilingualBM25.search`` passes the raw query, and
LangChain's ``BM25Retriever`` only splits it on whitespace ("mars?" never
matches the indexed "mar").
Defect 2 (k cap): each language's ``BM25Retriever`` keeps LangChain's default
``k=4``, so BM25 returns at most 8 chunks whatever ``top_k`` is requested.

Four variants of BM25 alone are scored on the 25 original questions against the
original qrels (relevance >= 0.5), with the same pytrec_eval metrics as
``run_baseline.py``. The ``original`` variant reproduces ``BilingualBM25.search``
exactly (asserted). The inherited code is imported, never modified. Writes
``results/bm25_defects.{json,md}``. No LLM is called.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
from functools import lru_cache
from typing import Dict, List, Tuple

_HERE = pathlib.Path(__file__).resolve().parent
_SRC = _HERE.parents[1] / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

import nltk  # noqa: E402
import numpy as np  # noqa: E402
import pytrec_eval  # noqa: E402
from nltk.stem import SnowballStemmer  # noqa: E402

from baseline import config  # noqa: E402
from baseline.evaluation import load_qa, load_qrels  # noqa: E402
from baseline.retrievers import load_bm25  # noqa: E402

OUT_DIR = _HERE / "results"
TOP_K = 100
METRICS = sorted(config.METRICS)
VARIANTS = {  # name: (normalise query, lift the k cap)
    "original": (False, False),
    "normalised query": (True, False),
    "k cap lifted": (False, True),
    "both fixed": (True, True),
}
_STEM = {"en": SnowballStemmer("english"), "de": SnowballStemmer("german")}


def normalise(text: str, lang: str) -> str:
    """Identical to ``normalize_documents`` in Step_1_Full_corpus_Baseline_Setup.ipynb."""
    text = re.sub(r"[^\w\säöüß]", "", text.lower())
    tokens = nltk.word_tokenize(text, language="german" if lang == "de" else "english")
    return " ".join(_STEM.get(lang, _STEM["en"]).stem(t) for t in tokens)


def search(bm25, query: str, top_k: int, norm: bool, lift_k: bool, translate) -> list:
    """``BilingualBM25.search`` with the two defects switchable (same merge logic)."""
    src = bm25._detect_lang(query)
    hits: List[Tuple[object, float]] = []
    for lang, retriever in bm25.retrievers.items():
        q = translate(query, lang) if (bm25.translator is not None and lang != src) else query
        if norm:
            q = normalise(q, lang)
        k_before = retriever.k
        retriever.k = top_k if lift_k else k_before
        try:
            docs = retriever.invoke(q)[:top_k]
        finally:
            retriever.k = k_before
        for rank, d in enumerate(docs, start=1):
            hits.append((d, float(top_k - rank)))
    best: Dict[str, object] = {}
    for d, _ in sorted(hits, key=lambda x: x[1], reverse=True):
        uid = d.metadata.get("chunk_id") or d.metadata.get("record_id")
        if uid not in best:
            best[uid] = d
        if len(best) >= top_k:
            break
    return list(best.values())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-translate", action="store_true",
                    help="skip M2M100 query translation (each index gets the source-language query)")
    args = ap.parse_args()

    for res in ("punkt", "punkt_tab"):
        try:
            nltk.data.find(f"tokenizers/{res}")
        except LookupError:
            nltk.download(res, quiet=True)

    bm25 = load_bm25(with_translator=not args.no_translate)

    @lru_cache(maxsize=None)
    def translate(query: str, lang: str) -> str:
        return bm25.translator.translate(query, lang)

    qa = load_qa()
    qrels = load_qrels()
    judged = {p.stem for p in config.PATH_QRELS_FIXED.glob("*.json")}

    # The 'original' variant must reproduce the inherited search exactly.
    for item in qa[:5]:
        ref = [d.metadata["chunk_id"] for d in bm25.search(item["question"], top_k=TOP_K)]
        mine = [d.metadata["chunk_id"] for d in search(bm25, item["question"], TOP_K, False, False, translate)]
        assert ref == mine, f"original variant differs from BilingualBM25.search on Q{item['id']}"

    results = {}
    for name, (norm, lift_k) in VARIANTS.items():
        run: Dict[str, Dict[str, float]] = {}
        returned, first_rel, judged10 = {}, {}, []
        for item in qa:
            qid = str(item["id"])
            docs = search(bm25, item["question"], TOP_K, norm, lift_k, translate)
            ids = [d.metadata["chunk_id"] for d in docs]
            run[qid] = {cid: float(TOP_K - r) for r, cid in enumerate(ids)}
            returned[qid] = len(ids)
            ranks = [r + 1 for r, cid in enumerate(ids) if cid in qrels.get(qid, {})]
            first_rel[qid] = ranks[0] if ranks else None
            if ids:
                judged10.append(sum(cid in judged for cid in ids[:10]) / len(ids[:10]))
        per_query = pytrec_eval.RelevanceEvaluator(qrels, set(METRICS)).evaluate(run)
        summary = {m: float(np.mean([s[m] for s in per_query.values()])) for m in METRICS}
        hit = lambda k: sum(1 for q in per_query if first_rel[q] and first_rel[q] <= k)  # noqa: E731
        summary.update({
            "queries_evaluated": len(per_query),
            "chunks_returned_mean": float(np.mean(list(returned.values()))),
            "hit_at_5": hit(5), "hit_at_10": hit(10), "hit_at_100": hit(100),
            "judged_share_top10": float(np.mean(judged10)),
        })
        results[name] = {"summary": summary, "first_relevant_rank": first_rel,
                         "chunks_returned": returned, "per_query": per_query}

    meta = {"top_k": TOP_K, "translation": not args.no_translate, "qrels_threshold": 0.5,
            "questions": len(qa), "questions_with_relevant": len(qrels)}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    suffix = "" if not args.no_translate else "_no_translation"
    (OUT_DIR / f"bm25_defects{suffix}.json").write_text(
        json.dumps({"meta": meta, "variants": results}, indent=2), encoding="utf-8")

    cols = ["chunks_returned_mean", "P_5", "recall_5", "recall_10", "recall_100", "recip_rank",
            "ndcg_cut_10", "hit_at_5", "hit_at_10", "hit_at_100", "judged_share_top10"]
    n = meta["questions_with_relevant"]
    lines = [f"# BM25 defects on the original index ({'with' if meta['translation'] else 'without'} query translation)",
             "", f"BM25 alone, 25 questions, top_k={TOP_K}; qrels relevance >= 0.5 ({n} questions with relevant chunks). "
             "hit@k = questions with a relevant chunk in the top k.", "",
             "| Variant | " + " | ".join(cols) + " |", "|---|" + "---:|" * len(cols)]
    for name, r in results.items():
        s = r["summary"]
        cells = [f"{s[c]:.0f}/{n}" if c.startswith("hit_") else f"{s[c]:.3f}" for c in cols]
        lines.append(f"| {name} | " + " | ".join(cells) + " |")
    (OUT_DIR / f"bm25_defects{suffix}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
