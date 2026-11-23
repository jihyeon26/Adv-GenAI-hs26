# Adv-GenAI-hs26

HS26 Advanced Generative AI capstone (group G10): evaluating and improving a
trustworthy agentic RAG system, starting from the FS26 reference system.

| Path | Content |
|---|---|
| `baseline/` | Reference system as provided (code, notebooks, results) |
| `baseline/hs26_analysis_additions/` | HS26 analysis code and results ([README](baseline/hs26_analysis_additions/README.md)) |
| `notebooks/` | One notebook per project step, with explanations and the saved results |

## Setup

The corpus, retriever indexes and relevance labels are not in Git. Place the
instructor-provided `full_corpus` package in `baseline/Baseline/storage/full_corpus/`,
the raw HKNews HTML articles in `data/HKNews/`, and the reference package's relevance
labels in `baseline/Baseline/benchmark/score/{fixed_size,semantic}/`, then follow
`baseline/README.md`. The agentic run needs `ANTHROPIC_API_KEY` in `baseline/.env`.
