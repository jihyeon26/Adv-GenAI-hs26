"""Resolve the chunk IDs in decision traces to chunk text and relevance labels.

    python baseline/hs26_analysis_additions/trace_audit/resolve_traces.py \
        [--traces baseline/results/agentic/traces] [--label b0] [--qids 1 3 4 5 14 20]

The reference traces store only chunk IDs (top-5 per retrieval step and the
final citations). This script looks each ID up in the original chunk corpus
(``docs_fixed_norm.pkl``) and in the original qrels, and writes one Markdown
file per question to ``results/<label>/Q<id>.md`` with, for every retrieval step,
the chunk's article title, date, language, qrels label and the first characters
of its text. The inherited code and traces are only read.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import pickle
import sys

_HERE = pathlib.Path(__file__).resolve().parent
_SRC = _HERE.parents[1] / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from baseline import config  # noqa: E402

DEFAULT_TRACES = config.REPO_ROOT / "results" / "agentic" / "traces"
SNIPPET = 400


def load_chunks() -> dict:
    with open(config.PATH_LANG_NORM_PKL, "rb") as fh:
        docs = pickle.load(fh)
    return {d.metadata["chunk_id"]: d.metadata for d in docs}


def load_scores() -> dict:
    """qid -> chunk_id -> relevance score (all judged chunks, not only >= 0.5)."""
    scores: dict = {}
    for fp in config.PATH_QRELS_FIXED.glob("*.json"):
        for qid, payload in json.loads(fp.read_text(encoding="utf-8")).items():
            scores.setdefault(qid, {})[fp.stem] = payload.get("relevance_score")
    return scores


def label(qid: str, cid: str, scores: dict) -> str:
    s = scores.get(qid, {}).get(cid)
    if s is None:
        return "unjudged"
    return f"**relevant** ({s:.2f})" if s >= 0.5 else f"not relevant ({s:.2f})"


def describe(cid: str, qid: str, chunks: dict, scores: dict) -> str:
    m = chunks.get(cid)
    if m is None:
        return f"- `{cid}`: not in the chunk corpus"
    text = " ".join(m.get("original_text", "").split())[:SNIPPET]
    return (f"- `{cid}` · {m.get('language')} · {m.get('year')}-{m.get('month')} · "
            f"{m.get('filename')} · {label(qid, cid, scores)}\n  > {text}…")


def render(trace: dict, chunks: dict, scores: dict) -> str:
    qid = str(trace["qid"])
    out = [f"# Q{qid}: {trace['query']}", ""]
    prof = trace.get("profile", {})
    out += [f"Profile: {json.dumps(prof, ensure_ascii=False)}", ""]
    for step in trace["timeline"]:
        head = f"## t={step.get('t_ms')} ms · {step.get('step')}"
        if step.get("step") == "retrieve":
            out += [f"{head} · mode={step.get('mode')} · n_chunks={step.get('n_chunks')}",
                    f"Query: {step.get('query')}", ""]
            out += [describe(cid, qid, chunks, scores) for cid in step.get("top_ids", [])]
            out.append("")
        elif step.get("step") == "final":
            continue  # rendered once below
        else:
            rest = {k: v for k, v in step.items() if k not in ("step", "t_ms")}
            out += [head, "", "```json", json.dumps(rest, indent=1, ensure_ascii=False)[:1500], "```", ""]
    final = trace.get("final", {})
    out += ["## Final", "", "```json", json.dumps(final, indent=1, ensure_ascii=False), "```", "", "Citations:", ""]
    out += [describe(cid, qid, chunks, scores) for cid in final.get("citations", []) or []]
    n_rel = sum(1 for s in scores.get(qid, {}).values() if s is not None and s >= 0.5)
    out += ["", f"Relevant chunks in the qrels for Q{qid}: {n_rel}"]
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--traces", type=pathlib.Path, default=DEFAULT_TRACES)
    ap.add_argument("--label", default="b0", help="output subfolder name")
    ap.add_argument("--qids", nargs="*", help="question IDs (default: all traces)")
    args = ap.parse_args()

    chunks, scores = load_chunks(), load_scores()
    out_dir = _HERE / "results" / args.label
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = sorted(args.traces.glob("*.json"), key=lambda p: int(p.stem))
    if args.qids:
        paths = [p for p in paths if p.stem in set(args.qids)]
    for p in paths:
        trace = json.loads(p.read_text(encoding="utf-8"))
        (out_dir / f"Q{p.stem}.md").write_text(render(trace, chunks, scores), encoding="utf-8")
    print(f"wrote {len(paths)} files to {out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
