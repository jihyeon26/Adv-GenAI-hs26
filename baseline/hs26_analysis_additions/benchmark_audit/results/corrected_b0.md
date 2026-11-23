# Corrected benchmark: b0

Run `baseline/results/agentic`. Labels `labels_corpus.json`; judge claude-haiku-4-5, mean of 3 gradings (range in brackets).

| Dimension | Metric | Value |
|---|---|---|
| Actions | expected → actual | {"answer": {"abstain": 1, "answer": 14, "clarify": 1}, "clarify": {"answer": 3}, "abstain": {"abstain": 3, "answer": 3}} |
| | abstentions correct / false | 3 / 1 |
| | answer coverage on answerable | 14/16 |
| | clarifications correct / unnecessary | 0 / 1 |
| Correctness | correct / partial / incorrect (mean) | 5.7 / 11.7 / 2.7 of 20 |
| | strict accuracy | 0.28 (0.25–0.30) |
| | graded accuracy | 0.57 (0.55–0.60) |
| Calibration | ECE | 0.32 (0.29–0.34) |
| | mean confidence correct / partial / incorrect | 0.91 / 0.89 / 0.84 |
| Retrieval | final top-5 vs. gold-fact chunks: P@5 / Recall@5 / MRR@5 (13 questions) | 0.28 / 0.21 / 0.45 |
| Groundedness | grounded-answer rate | 1.0 |
| Recovery | triggered; ended in a grounded answer | 11; 7 |
| Efficiency | latency avg / max (s); cost (USD) | 28.74 / 251.89; 0.9467 |

Per question (verdict per grading):

- Q2: partially_correct, partially_correct, partially_correct
- Q3: partially_correct, partially_correct, partially_correct
- Q4: correct, correct, correct
- Q7: partially_correct, partially_correct, partially_correct
- Q8: partially_correct, partially_correct, partially_correct
- Q9: correct, correct, correct
- Q10: incorrect, incorrect, incorrect
- Q11: incorrect, incorrect, partially_correct
- Q12: partially_correct, partially_correct, partially_correct
- Q13: partially_correct, partially_correct, partially_correct
- Q14: incorrect, incorrect, incorrect
- Q15: partially_correct, partially_correct, partially_correct
- Q16: partially_correct, partially_correct, partially_correct
- Q19: correct, partially_correct, correct
- Q20: correct, correct, correct
- Q21: partially_correct, partially_correct, partially_correct
- Q22: correct, correct, correct
- Q23: partially_correct, partially_correct, partially_correct
- Q24: correct, correct, correct
- Q25: partially_correct, partially_correct, partially_correct
