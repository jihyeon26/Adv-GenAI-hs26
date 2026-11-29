# Evaluating and improving the trustworthy agentic RAG system (HS26)

Code and results added in HS26, kept apart from the reference system in
`../baseline/`, which is left unchanged. The scripts import the reference code
from `baseline/src/` and are run from the repository root, e.g.
`python trustworthy_rag/bm25_defects/measure_bm25_defects.py`.

```text
trustworthy_rag/
├── raw_corpus.py                   # plain text of the raw HKNews articles, regex search
├── reproduction/
│   └── results/                    # reruns of the reference system on the original indexes (14 Nov 2026)
├── index_coverage/
│   ├── measure_index_coverage.py   # raw articles vs. the shared chunk index
│   └── results/
├── benchmark_audit/
│   ├── audit_gold_evidence.py      # gold-answer facts in the index / raw corpus, qrels on topic (no LLM)
│   ├── labels_corpus.json          # corrected starting benchmark: the baseline for later comparisons
│   ├── evaluate_corrected.py       # evaluate a run on the corrected benchmark (reference judge, 3 gradings)
│   └── results/                    # gold_evidence_review.md: manual check of the "not in corpus" cases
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
