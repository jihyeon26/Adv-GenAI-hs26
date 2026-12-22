# Adv-GenAI-hs26

HS26 Advanced Generative AI capstone (group G10): evaluating and improving a
trustworthy agentic RAG system, starting from the FS26 reference system.

| Path | Content |
|---|---|
| `notebooks/` | One notebook per project step (1–4), with explanations and the saved results |
| `trustworthy_rag/` | HS26 code, results and decision traces ([README](trustworthy_rag/README.md)) |
| `baseline/` | Reference system as provided |

The notebooks read only committed files, so they run without the corpus, the indexes or an API key.

## Setup for new runs

The corpus, retriever indexes and relevance labels are not in Git:

- `full_corpus` package (instructor) → `baseline/Baseline/storage/full_corpus/`
- raw HKNews articles → `data/HKNews/`
- relevance labels → `baseline/Baseline/benchmark/score/{fixed_size,semantic}/`

Install the environment as described in `baseline/README.md` and set `ANTHROPIC_API_KEY` in
`baseline/.env`. The final system (Track F + E) then answers a test question with:

```bash
python trustworthy_rag/track_f/run_track_f.py --variant full_e --benchmark test --cases G01-001 --out _local_outputs/demo
```

The answer and its decision trace are written to `_local_outputs/demo/`.
