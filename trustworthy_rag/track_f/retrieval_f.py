"""Track F: better evidence for the agentic pipeline.

Changes to the evidence the agent works with, each switchable, without modifying
the reference code:

* **BM25 fixes** (``FixedBM25``): the query is normalised like the BM25 index
  (stemmed, punctuation removed) and LangChain's default cap of 4 results per
  language is lifted, so BM25 returns the requested number of candidates
  (see ``../bm25_defects``).
* **Cross-encoder reranking** (``RerankingCoordinator``): every retrieval the
  agent makes, in whatever mode the policy chose and with the possibly rewritten
  query, first fetches a pool of candidates (default 100) and then returns the top
  8 by the score of a multilingual cross-encoder (``BAAI/bge-reranker-v2-m3``)
  instead of the fusion or retriever score.
* **Whole-chunk evidence** (``widen_evidence``): the LLM steps read the whole
  chunk instead of its first 700 characters (800 for sufficiency).

``build_rag`` assembles the reference ``AgenticRAG`` with either or both changes;
everything else (profiler, signals, generator, verifier, policy) is unchanged.
"""
from __future__ import annotations

import pathlib
import sys
from functools import lru_cache
from typing import List, Optional

_HERE = pathlib.Path(__file__).resolve().parent
_ADD = _HERE.parent
for p in (_ADD.parent / "baseline" / "src", _ADD / "bm25_defects"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from agentic import AgenticRAG  # noqa: E402
from agentic.retrieval import RetrievalCoordinator  # noqa: E402
from agentic.state import Chunk  # noqa: E402
from baseline.orchestration import BaselineSystem  # noqa: E402
from baseline.retrievers import load_bm25, load_dense, load_graphrag  # noqa: E402
from measure_bm25_defects import search as bm25_search  # noqa: E402

RERANK_MODEL = "BAAI/bge-reranker-v2-m3"


class FixedBM25:
    """The reference BM25 index with the two query-time defects fixed."""

    def __init__(self, bm25):
        self.inner = bm25

        @lru_cache(maxsize=None)
        def translate(query: str, lang: str) -> str:
            return bm25.translator.translate(query, lang)

        self._translate = translate

    def __getattr__(self, name):  # translator, retrievers, _detect_lang, ...
        return getattr(self.inner, name)

    def search(self, query: str, top_k: int = 100, **_) -> list:
        docs = bm25_search(self.inner, query, top_k, True, True, self._translate)
        for rank, d in enumerate(docs, start=1):
            d.metadata["bm25_score"] = float(top_k - rank)  # same rank score as the reference
        return docs


def pick_device() -> str:
    import torch

    if torch.cuda.is_available():
        return "cuda"
    if torch.backends.mps.is_available():
        return "mps"
    return "cpu"


class Reranker:
    """Cross-encoder scores for (query, chunk) pairs, cached per pair."""

    def __init__(self, model: str = RERANK_MODEL, device: Optional[str] = None, batch: int = 16):
        from sentence_transformers import CrossEncoder

        self.name = model
        self.model = CrossEncoder(model, device=device or pick_device(), max_length=512)
        self.batch = batch
        self.cache: dict = {}

    def score(self, query: str, chunks: List[Chunk]) -> List[float]:
        todo = [c for c in chunks if (query, c.chunk_id) not in self.cache]
        if todo:
            scores = self.model.predict([(query, c.text) for c in todo], batch_size=self.batch,
                                        show_progress_bar=False)
            for c, s in zip(todo, scores):
                self.cache[(query, c.chunk_id)] = float(s)
        return [self.cache[(query, c.chunk_id)] for c in chunks]


class RerankingCoordinator(RetrievalCoordinator):
    """Fetch a candidate pool in the requested mode, return the top-k by cross-encoder score."""

    def __init__(self, system: BaselineSystem, reranker: Reranker, pool: int = 100) -> None:
        super().__init__(system)
        self.reranker = reranker
        self.pool = pool

    def retrieve(self, query: str, mode: str, top_k: int = 8) -> List[Chunk]:
        candidates = super().retrieve(query, mode, top_k=self.pool)
        scores = self.reranker.score(query, candidates)
        ranked = sorted(zip(candidates, scores), key=lambda x: -x[1])[:top_k]
        for c, s in ranked:
            c.score = s
        return [c for c, _ in ranked]


def widen_evidence(chars: Optional[int] = None) -> None:
    """Let the LLM steps read the whole chunk (or at least ``chars`` characters).

    The reference reads ``Chunk.short(800)`` for the sufficiency signal and
    ``Chunk.short(700)`` in the generator and the verifier, while chunks average
    about 1,570 characters (at most about 3,000), so the evidence of many cases is cut
    off (see ``../shared_benchmark/evidence_cut.py``). This replaces every such window,
    in this process only.
    """
    original = Chunk.short

    def short(self, n: int = 600) -> str:
        return original(self, len(self.text) if chars is None else max(n, chars))

    Chunk.short = short


def build_rag(fix_bm25: bool, rerank: bool, pool: int = 100, model: str = RERANK_MODEL, **kwargs) -> AgenticRAG:
    """The reference AgenticRAG with the Track F changes switched on or off."""
    bm25 = load_bm25()
    system = BaselineSystem(bm25=FixedBM25(bm25) if fix_bm25 else bm25, dense=load_dense(), graph=load_graphrag())
    rag = AgenticRAG(system, **kwargs)
    if rerank:
        rag.coord = RerankingCoordinator(system, Reranker(model), pool=pool)
    return rag
