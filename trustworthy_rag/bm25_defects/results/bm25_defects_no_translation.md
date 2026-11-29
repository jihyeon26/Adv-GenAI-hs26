# BM25 defects on the original index (without query translation)

BM25 alone, 25 questions, top_k=100; qrels relevance >= 0.5 (24 questions with relevant chunks). hit@k = questions with a relevant chunk in the top k.

| Variant | chunks_returned_mean | P_5 | recall_5 | recall_10 | recall_100 | recip_rank | ndcg_cut_10 | hit_at_5 | hit_at_10 | hit_at_100 | judged_share_top10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| original | 8.000 | 0.050 | 0.002 | 0.004 | 0.004 | 0.135 | 0.049 | 6/24 | 8/24 | 8/24 | 0.225 |
| normalised query | 8.000 | 0.075 | 0.005 | 0.027 | 0.027 | 0.194 | 0.071 | 8/24 | 11/24 | 11/24 | 0.210 |
| k cap lifted | 100.000 | 0.050 | 0.002 | 0.006 | 0.067 | 0.153 | 0.058 | 6/24 | 9/24 | 17/24 | 0.216 |
| both fixed | 100.000 | 0.075 | 0.005 | 0.028 | 0.116 | 0.218 | 0.077 | 8/24 | 11/24 | 21/24 | 0.192 |
