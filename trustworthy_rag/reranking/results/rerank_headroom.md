# Reranking headroom (original baseline, committed runs)

qrels: 707 judged chunks, relevance >= 0.5; 24 questions with relevant chunks.

| Strategy | relevant in top-5 | relevant in top-100 | top-100 only (reranker could recover) | median first relevant rank | judged share top-5 / top-100 |
|---|---|---|---|---|---|
| Confidence | 9/24 | 22/24 | 13/24 | 6 | 0.19 / 0.18 |
| Voting | 8/24 | 21/24 | 13/24 | 6 | 0.17 / 0.19 |
| Waterfall | 5/24 | 21/24 | 16/24 | 15 | 0.19 / 0.17 |
