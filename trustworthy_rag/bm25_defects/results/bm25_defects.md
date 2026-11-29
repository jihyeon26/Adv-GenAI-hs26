# BM25 defects on the original index (with query translation)

BM25 alone, 25 questions, top_k=100; qrels relevance >= 0.5 (24 questions with relevant chunks). hit@k = questions with a relevant chunk in the top k.

| Variant | chunks_returned_mean | P_5 | recall_5 | recall_10 | recall_100 | recip_rank | ndcg_cut_10 | hit_at_5 | hit_at_10 | hit_at_100 | judged_share_top10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| original | 8.000 | 0.042 | 0.002 | 0.003 | 0.003 | 0.120 | 0.039 | 5/24 | 6/24 | 6/24 | 0.155 |
| normalised query | 8.000 | 0.075 | 0.005 | 0.027 | 0.027 | 0.184 | 0.066 | 8/24 | 9/24 | 9/24 | 0.115 |
| k cap lifted | 100.000 | 0.042 | 0.002 | 0.005 | 0.062 | 0.142 | 0.047 | 5/24 | 7/24 | 17/24 | 0.144 |
| both fixed | 100.000 | 0.075 | 0.005 | 0.027 | 0.113 | 0.212 | 0.071 | 8/24 | 9/24 | 21/24 | 0.108 |
