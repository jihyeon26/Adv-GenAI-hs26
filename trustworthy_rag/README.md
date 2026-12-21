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
│   └── results/                    # gold_evidence_review.md (manual check of "not in corpus"), corrected_<run>.*
├── trace_audit/
│   ├── resolve_traces.py           # chunk IDs in the decision traces → chunk text and qrels label
│   └── results/{b0,rerun_20261114}/Q*.md  # one file per question: reference run, 14 Nov rerun
├── bm25_defects/
│   ├── measure_bm25_defects.py     # BM25 alone with the two defects switchable (no LLM)
│   └── results/
├── reranking/
│   ├── analyze_rerank_headroom.py  # relevant chunks in the top-100 vs. top-5 of the reference runs
│   └── results/
├── benchmark_contribution/         # Step 2: our ten cases
│   ├── G10_cases.csv               # the cases as submitted (question, labels, evidence, validation)
│   ├── check_contribution.py       # evidence chunks in the shared index, quote found (no LLM)
│   └── results/
├── shared_benchmark/               # Steps 2–4: the shared development benchmark
│   ├── data/Development_Benchmark_v1.0.jsonl
│   ├── shared_benchmark.py         # loader: questions only for the system, labels and evidence IDs for scoring
│   ├── evidence_cut.py             # evidence IDs vs. index and qrels; evidence position vs. the 700-character window
│   ├── evidence_recheck.py         # top-5 evidence misses re-checked for the answer in other chunks
│   ├── retrieval_check.py          # retrieval variants x modes vs. evidence chunk IDs (no LLM)
│   ├── evaluate_shared.py          # actions (primary / policy-aware), correctness (reference judge), evidence Hit@5 (also --benchmark test)
│   └── results/                    # evidence_cut.*, evidence_recheck.*, retrieval_check.*, shared_<variant>.*
├── track_a/                        # Step 3: improvement (Track A)
│   ├── features.py                 # answer-level features from a trace (+ cross-encoder score of the cited chunk)
│   ├── calibrate.py                # calibrated confidence (out-of-fold), threshold sweep as abstention rule (no LLM)
│   ├── apply_calibrator.py         # fitted calibrators applied to a new run as they are (no refit, no LLM)
│   └── results/                    # calibration.{json,md}, calibrator.json, ce_scores.json
├── track_e/                        # Step 3: improvement (Track E)
│   ├── answer_handling.py          # generator rules (missing fact, false premise, ambiguity) + clarification guard
│   ├── check_guard.py              # clarification guard on the original benchmark answers (no LLM)
│   ├── sufficient_context.py       # sufficient-context gate, applied offline to a run (tested, not adopted)
│   ├── heldout_check.py            # Track E and the gate on the original 25 + 15 reliability cases (no LLM)
│   └── results/                    # guard_check, sufficiency_*, heldout_check
├── track_f/                        # Step 3: improvement (Track F)
│   ├── retrieval_f.py              # fixed BM25, cross-encoder reranking, whole-chunk evidence (wraps the reference code)
│   ├── run_track_f.py              # agentic run per variant → runs/{shared,original,reliability,test}/<variant>/
│   └── runs/<benchmark>/<variant>/  # traces, answers.json, run_summary.json (settings, models, commit, index checksum)
└── heldout_test/                   # Step 4: final evaluation on the held-out test questions
    ├── data/Test_Execution_ONLY_v1.0.csv  # test questions as released (43 cases, no labels)
    ├── data/Test_Benchmark_PRIVATE_v1.0.jsonl  # reference answers and expected actions, released after the runs
    ├── heldout_test.py             # loader: case id and question only
    ├── export_outputs.py           # baseline and improved outputs (CSV + decision traces) for submission
    ├── submission/                 # G10_{baseline,improved}_answers.csv (traces: ../track_f/runs/test/)
    └── results/                    # test_<run>.{json,md}: ../shared_benchmark/evaluate_shared.py --benchmark test
```
