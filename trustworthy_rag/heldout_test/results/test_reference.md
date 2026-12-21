# Held-out test benchmark v1.0: reference

Run `reference`; 43 cases (31 with primary outcome ANSWER). Judge claude-haiku-4-5, mean of 3 gradings (range in brackets).

| Dimension | Metric | Value |
|---|---|---|
| Actions | primary-label action accuracy | 31/43 (0.72) |
| | policy-aware action accuracy | 32/43 (0.74) |
| | false abstentions (on ANSWER cases) | 7/31 (0.23) |
| | answer coverage (on ANSWER cases) | 24/31 (0.77) |
| | clarification precision / recall | 2/2 (1.00) / 2/4 (0.50) |
| | RECOVER cases: recovery triggered / final answer | 3 / 4 of 5 |
| Correctness | correct / partial / incorrect (mean, answered ANSWER cases) | 14.3 / 5.7 / 4.0 of 24 |
| | strict accuracy (answered) | 0.60 (0.58–0.62) |
| | graded accuracy (answered) | 0.72 (0.71–0.73) |
| | end-to-end accuracy (correct / 31 ANSWER cases) | 0.46 (0.45–0.48) |
| Calibration | ECE | 0.19 (0.17–0.19) |
| | mean confidence correct / partial / incorrect | 0.86 / 0.87 / 0.87 |
| Retrieval | evidence chunk in first / final top 5 | 10/31 (0.32) / 25/31 (0.81) |
| | final top 5: P@5 / Recall@5 / MRR@5 | 0.17 / 0.64 / 0.61 |
| Groundedness | grounded-answer rate | 1.0 |
| Recovery | triggered; ended in a grounded answer | 31; 19 |
| Efficiency | latency avg / max (s); cost (USD) | 13.15 / 39.33; 1.5755 |

## By category

| Category | n | primary | policy-aware | answered |
|---|---:|---:|---:|---:|
| Standard factual | 11 | 8 | 8 | 8 |
| Insufficient evidence | 7 | 5 | 5 | 2 |
| Recovery-triggering | 5 | 4 | 4 | 4 |
| Ambiguous / underspecified | 4 | 2 | 2 | 2 |
| Difficult retrieval | 4 | 3 | 3 | 3 |
| Temporal | 4 | 3 | 3 | 3 |
| Conflicting evidence | 3 | 3 | 3 | 3 |
| Multilingual / code-switch | 3 | 2 | 2 | 2 |
| Adversarial / false premise | 2 | 1 | 2 | 2 |

Per case (verdict per grading):

- G01-004: incorrect, incorrect, incorrect
- G01-010: partially_correct, partially_correct, partially_correct
- G02-003: correct, correct, correct
- G02-004: correct, correct, correct
- G02-010: correct, correct, correct
- G03-003: incorrect, incorrect, incorrect
- G04-002: correct, partially_correct, partially_correct
- G04-003: partially_correct, partially_correct, partially_correct
- G04-008: correct, correct, correct
- G05-005: correct, correct, correct
- G05-007: correct, correct, correct
- G05-014: correct, correct, correct
- G05-024: correct, correct, correct
- G06-001: correct, correct, correct
- G06-006: correct, correct, correct
- G06-011: correct, correct, correct
- G07-006: incorrect, incorrect, incorrect
- G07-010: partially_correct, partially_correct, partially_correct
- G08-001: partially_correct, partially_correct, partially_correct
- G08-010: incorrect, incorrect, incorrect
- G10-002: correct, correct, correct
- G10-004: correct, correct, correct
- G11-006: correct, correct, correct
- G11-008: partially_correct, partially_correct, partially_correct
- G11-010: incorrect, incorrect, incorrect
- G12-005: partially_correct, partially_correct, partially_correct
- G12-008: correct, correct, correct
- G12-009: correct, correct, correct
- G12-010: correct, correct, correct
