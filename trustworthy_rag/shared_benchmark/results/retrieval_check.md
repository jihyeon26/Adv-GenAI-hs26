# Retrieval on the shared development benchmark v1.0 (no LLM)

57 ANSWER cases with evidence chunk IDs; original question; top 8 per mode as returned to the agent. Hit@5 = an evidence chunk among the five chunks the generator reads.

## Hit@5 / Hit@8 (of 57), MRR@8

| Mode | reference | bm25_fixed | rerank | retrieval |
|---|---|---|---|---|
| bm25 | 15 / 16, 0.22 | 44 / 45, 0.67 | 16 / 16, 0.28 | 52 / 53, 0.84 |
| dense | 35 / 39, 0.48 | 35 / 39, 0.48 | 49 / 51, 0.81 | 49 / 51, 0.81 |
| graphrag | 26 / 28, 0.37 | 26 / 28, 0.37 | 31 / 32, 0.50 | 31 / 32, 0.50 |
| waterfall | 16 / 16, 0.26 | 44 / 49, 0.66 | 49 / 51, 0.81 | 53 / 54, 0.86 |
| voting | 31 / 32, 0.41 | 45 / 48, 0.61 | 49 / 51, 0.81 | 53 / 54, 0.86 |
| confidence | 31 / 32, 0.41 | 44 / 49, 0.59 | 51 / 53, 0.84 | 53 / 54, 0.86 |

## Hit@5 by category (reference → retrieval, per mode)

| Category | n | bm25 | dense | graphrag | waterfall | voting | confidence |
|---|---|---|---|---|---|---|---|
| Standard factual | 19 | 6 → 18 | 15 → 17 | 10 → 12 | 6 → 18 | 13 → 18 | 13 → 18 |
| Difficult retrieval | 12 | 5 → 9 | 6 → 11 | 5 → 6 | 6 → 10 | 7 → 10 | 7 → 10 |
| Temporal | 8 | 3 → 8 | 5 → 8 | 6 → 6 | 3 → 8 | 5 → 8 | 5 → 8 |
| Multilingual / code-switch | 7 | 0 → 7 | 3 → 4 | 0 → 2 | 0 → 7 | 0 → 7 | 0 → 7 |
| Adversarial / false premise | 4 | 0 → 4 | 2 → 4 | 2 → 2 | 0 → 4 | 2 → 4 | 2 → 4 |
| Recovery-triggering | 4 | 1 → 4 | 2 → 3 | 1 → 1 | 1 → 4 | 2 → 4 | 2 → 4 |
| Conflicting evidence | 3 | 0 → 2 | 2 → 2 | 2 → 2 | 0 → 2 | 2 → 2 | 2 → 2 |

Cases in the reference top 5 of some mode but not in the retrieval top 5 of that mode: G05-020, G06-020.
Cases whose evidence no variant retrieves in any mode: G03-004.
