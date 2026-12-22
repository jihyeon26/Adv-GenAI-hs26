# Evaluating and improving the trustworthy agentic RAG system (HS26)

Code and results added in HS26. The scripts import the reference code from `../baseline/`, which is
left unchanged, and are run from the repository root.

| Step | Folder | Content |
|---|---|---|
| 1 | `reproduction/` | Reruns of the unchanged reference system |
| 1 | `trace_audit/` | Decision traces with chunk text and relevance labels, one file per question |
| 1 | `bm25_defects/` | BM25 with its two defects switched on and off |
| 1 | `benchmark_audit/` | Gold answers checked against the corpus; corrected labels and their evaluation |
| 1 | `index_coverage/` | Raw articles compared with the shared index |
| 1 | `reranking/` | How much reranking the top 100 could gain |
| 2 | `benchmark_contribution/` | Our ten cases (`G10_cases.csv`) and their evidence check |
| 2–4 | `shared_benchmark/` | Development benchmark, evidence and retrieval checks, evaluation (`evaluate_shared.py`) |
| 3 | `track_f/` | Fixed BM25, reranking, whole-chunk evidence; `run_track_f.py` runs every system variant |
| 3 | `track_a/` | Calibrated confidence and threshold sweep |
| 3 | `track_e/` | Answer rules, clarification guard; sufficient-context gate (tested, not adopted) |
| 4 | `heldout_test/` | Test questions and released labels, submitted outputs, results |

Agentic runs are in `track_f/runs/<benchmark>/<variant>/` (answers, settings and one decision trace per
question). The variants are `reference` (unchanged system), `full` (Track F), `full_e` (Track F + E, the
final system) and `full_e_sc` (with the rejected gate). Numbers cited in the report and notebooks come from
the `results/` folders; each script starts with a description of what it does.
