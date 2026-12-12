# Corrected benchmark: original_full_e

Run `trustworthy_rag/track_f/runs/original/full_e`. Labels `labels_corpus.json`; judge claude-haiku-4-5, mean of 3 gradings (range in brackets).

| Dimension | Metric | Value |
|---|---|---|
| Actions | expected → actual | {"answer": {"abstain": 1, "answer": 14, "clarify": 1}, "clarify": {"answer": 3}, "abstain": {"abstain": 2, "answer": 4}} |
| | abstentions correct / false | 2 / 1 |
| | answer coverage on answerable | 14/16 |
| | clarifications correct / unnecessary | 0 / 1 |
| Correctness | correct / partial / incorrect (mean) | 10.3 / 7.0 / 3.7 of 21 |
| | strict accuracy | 0.49 (0.48–0.52) |
| | graded accuracy | 0.66 (0.62–0.69) |
| Calibration | ECE | 0.26 (0.22–0.30) |
| | mean confidence correct / partial / incorrect | 0.90 / 0.90 / 0.88 |
| Retrieval | final top-5 vs. gold-fact chunks: P@5 / Recall@5 / MRR@5 (13 questions) | 0.46 / 0.47 / 0.72 |
| Groundedness | grounded-answer rate | 1.0 |
| Recovery | triggered; ended in a grounded answer | 6; 3 |
| Efficiency | latency avg / max (s); cost (USD) | 36.95 / 114.98; 1.5457 |

Per question (verdict per grading):

- Q2: correct, correct, correct
- Q3: partially_correct, partially_correct, incorrect
- Q4: correct, correct, correct
- Q7: partially_correct, partially_correct, partially_correct
- Q8: partially_correct, partially_correct, incorrect
- Q9: partially_correct, partially_correct, partially_correct
- Q10: correct, correct, correct
- Q11: incorrect, incorrect, incorrect
- Q12: correct, correct, partially_correct
- Q13: correct, partially_correct, correct
- Q14: incorrect, incorrect, incorrect
- Q15: partially_correct, partially_correct, partially_correct
- Q16: partially_correct, partially_correct, partially_correct
- Q18: incorrect, incorrect, incorrect
- Q19: correct, correct, correct
- Q20: correct, correct, correct
- Q21: correct, correct, correct
- Q22: correct, correct, correct
- Q23: partially_correct, partially_correct, partially_correct
- Q24: correct, correct, correct
- Q25: correct, correct, correct
