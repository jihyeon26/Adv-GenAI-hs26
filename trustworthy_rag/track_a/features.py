"""Answer-level features for confidence calibration (Track A), read from decision traces.

Every feature is available when the system has produced its answer, so a calibrated
confidence can replace the reference formula and drive the final answer/abstain
decision. None uses a gold label.

* ``conf``      - the reference confidence 0.4·sufficiency + 0.4·grounding + 0.2·(1 − contradiction)
* ``suff``      - the sufficiency signal of the final evidence
* ``hedge``     - the answer says that the evidence lacks (part of) what was asked
                  ("the chunks do not specify ...", "not mentioned", "depends on", ...)
* ``log_len``   - log of the answer length in characters (long answers list alternatives)
* ``n_recover`` - number of recovery steps before the answer
* ``ce_cited``  - cross-encoder score (``BAAI/bge-reranker-v2-m3``) of the question against the best
                  chunk the answer cites; computed offline from the index, cached in
                  ``results/ce_scores.json``
"""
from __future__ import annotations

import json
import math
import pathlib
import re
import sys

_HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parent / "track_f"))

HEDGE = re.compile(
    r"\b(do(es)?|did) not (specify|state|mention|give|provide|contain|describe|indicate|include|say|address|identify)"
    r"|\bnot (explicitly |directly )?(specified|stated|mentioned|given|available|addressed)"
    r"|\bno (specific )?(information|details?|figures?|data)\b|\bcannot be (determined|answered)\b"
    r"|\b(is|are) ambiguous\b|\bdepends on\b",
    re.IGNORECASE,
)
FEATURES = ["conf", "suff", "hedge", "log_len", "n_recover", "ce_cited"]
CE_CACHE = _HERE / "results" / "ce_scores.json"


def trace_features(trace: dict) -> dict:
    f = trace["final"]
    answer = f.get("answer") or ""
    s = f.get("signals") or {}
    return {
        "conf": float(f.get("confidence") or 0.0),
        "suff": float(s.get("sufficiency", 0.0)),
        "hedge": int(bool(HEDGE.search(answer))),
        "log_len": math.log1p(len(answer)),
        "n_recover": sum(1 for x in trace.get("timeline", []) if x.get("step") == "recover"),
    }


def cited_chunks(trace: dict) -> list:
    cites = [c for c in (trace["final"].get("citations") or []) if isinstance(c, str)]
    if cites:
        return cites
    steps = [x.get("top_ids", []) for x in trace.get("timeline", []) if x.get("step") == "retrieve"]
    return steps[-1][:5] if steps else []


def add_ce_scores(rows: list, traces: dict, cache_path: pathlib.Path = CE_CACHE) -> None:
    """Set ``ce_cited`` on every row (keys ``key``: "<run>|<qid>"), scoring missing pairs offline."""
    cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}
    todo = [(traces[r["key"]]["query"], c) for r in rows for c in cited_chunks(traces[r["key"]])
            if f"{traces[r['key']]['query']}||{c}" not in cache]
    if todo:
        import pickle

        from baseline import config
        from retrieval_f import Reranker

        with open(config.PATH_LANG_NORM_PKL, "rb") as fh:
            text = {d.metadata["chunk_id"]: d.metadata["original_text"] for d in pickle.load(fh)}
        model = Reranker()
        pairs = sorted(set(todo))
        scores = model.model.predict([(q, text.get(c, "")) for q, c in pairs], batch_size=16, show_progress_bar=False)
        for (q, c), s in zip(pairs, scores):
            cache[f"{q}||{c}"] = float(s)
        cache_path.parent.mkdir(exist_ok=True)
        cache_path.write_text(json.dumps(cache, indent=0, ensure_ascii=False), encoding="utf-8")
    for r in rows:
        t = traces[r["key"]]
        vals = [cache[f"{t['query']}||{c}"] for c in cited_chunks(t)]
        r["ce_cited"] = max(vals) if vals else -10.0
