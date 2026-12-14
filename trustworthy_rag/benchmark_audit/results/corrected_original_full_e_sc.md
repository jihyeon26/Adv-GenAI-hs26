# Corrected benchmark: original_full_e_sc

Run `trustworthy_rag/track_f/runs/original/full_e_sc`. Labels `labels_corpus.json`; judge claude-haiku-4-5, mean of 3 gradings (range in brackets).

| Dimension | Metric | Value |
|---|---|---|
| Actions | expected → actual | {"answer": {"abstain": 4, "answer": 11, "clarify": 1}, "clarify": {"answer": 1, "abstain": 2}, "abstain": {"abstain": 5, "answer": 1}} |
| | abstentions correct / false | 5 / 6 |
| | answer coverage on answerable | 11/16 |
| | clarifications correct / unnecessary | 0 / 1 |
| Correctness | correct / partial / incorrect (mean) | 5.7 / 4.7 / 2.7 of 13 |
| | strict accuracy | 0.44 (0.38–0.46) |
| | graded accuracy | 0.62 (0.58–0.65) |
| Calibration | ECE | 0.28 (0.24–0.32) |
| | mean confidence correct / partial / incorrect | 0.91 / 0.90 / 0.87 |
| Retrieval | final top-5 vs. gold-fact chunks: P@5 / Recall@5 / MRR@5 (13 questions) | 0.46 / 0.47 / 0.72 |
| Groundedness | grounded-answer rate | 1.0 |
| Recovery | triggered; ended in a grounded answer | 6; 1 |
| Efficiency | latency avg / max (s); cost (USD) | 39.14 / 114.98; 1.616 |

Per question (verdict per grading):

- Q3: partially_correct, partially_correct, incorrect
- Q4: correct, correct, correct
- Q8: partially_correct, partially_correct, incorrect
- Q9: partially_correct, partially_correct, partially_correct
- Q13: correct, partially_correct, correct
- Q14: incorrect, incorrect, incorrect
- Q15: partially_correct, partially_correct, partially_correct
- Q16: partially_correct, partially_correct, partially_correct
- Q18: incorrect, incorrect, incorrect
- Q21: correct, correct, correct
- Q22: correct, correct, correct
- Q24: correct, correct, correct
- Q25: correct, correct, correct
