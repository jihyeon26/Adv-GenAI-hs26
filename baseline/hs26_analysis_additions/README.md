# HS26 Analysis Additions

Code and results added in HS26 on top of the reference system. The scripts
import the reference code from `baseline/src/` without modifying it and are run
from the repository root, e.g.
`python baseline/hs26_analysis_additions/bm25_defects/measure_bm25_defects.py`.

```text
hs26_analysis_additions/
├── reproduction/
│   └── results/                    # reruns of the reference system on the original indexes (14 Nov 2026)
├── trace_audit/
│   ├── resolve_traces.py           # chunk IDs in the decision traces → chunk text and qrels label
│   └── results/{b0,rerun_20261114}/Q*.md  # one file per question: reference run, 14 Nov rerun
├── bm25_defects/
│   ├── measure_bm25_defects.py     # BM25 alone with the two defects switchable (no LLM)
│   └── results/
└── reranking/
    ├── analyze_rerank_headroom.py  # relevant chunks in the top-100 vs. top-5 of the reference runs
    └── results/
```
