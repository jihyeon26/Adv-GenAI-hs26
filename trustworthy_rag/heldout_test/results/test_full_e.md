# Held-out test benchmark v1.0: full_e

Run `full_e`; 43 cases (31 with primary outcome ANSWER). Judge claude-haiku-4-5, mean of 3 gradings (range in brackets).

| Dimension | Metric | Value |
|---|---|---|
| Actions | primary-label action accuracy | 41/43 (0.95) |
| | policy-aware action accuracy | 42/43 (0.98) |
| | false abstentions (on ANSWER cases) | 0/31 (0.00) |
| | answer coverage (on ANSWER cases) | 31/31 (1.00) |
| | clarification precision / recall | 4/4 (1.00) / 4/4 (1.00) |
| | RECOVER cases: recovery triggered / final answer | 1 / 5 of 5 |
| Correctness | correct / partial / incorrect (mean, answered ANSWER cases) | 26.7 / 4.3 / 0.0 of 31 |
| | strict accuracy (answered) | 0.86 (0.84–0.87) |
| | graded accuracy (answered) | 0.93 (0.92–0.94) |
| | end-to-end accuracy (correct / 31 ANSWER cases) | 0.86 (0.84–0.87) |
| Calibration | ECE | 0.05 (0.05–0.05) |
| | mean confidence correct / partial / incorrect | 0.89 / 0.89 / – |
| Retrieval | evidence chunk in first / final top 5 | 24/31 (0.77) / 29/31 (0.94) |
| | final top 5: P@5 / Recall@5 / MRR@5 | 0.27 / 0.85 / 0.80 |
| Groundedness | grounded-answer rate | 1.0 |
| Recovery | triggered; ended in a grounded answer | 12; 6 |
| Efficiency | latency avg / max (s); cost (USD) | 28.76 / 60.21; 2.5954 |

## By category

| Category | n | primary | policy-aware | answered |
|---|---:|---:|---:|---:|
| Standard factual | 11 | 11 | 11 | 11 |
| Insufficient evidence | 7 | 6 | 6 | 1 |
| Recovery-triggering | 5 | 5 | 5 | 5 |
| Ambiguous / underspecified | 4 | 4 | 4 | 0 |
| Difficult retrieval | 4 | 4 | 4 | 4 |
| Temporal | 4 | 4 | 4 | 4 |
| Conflicting evidence | 3 | 3 | 3 | 3 |
| Multilingual / code-switch | 3 | 3 | 3 | 3 |
| Adversarial / false premise | 2 | 1 | 2 | 2 |

Per case (verdict per grading):

- G01-001: correct, correct, correct
- G01-010: partially_correct, partially_correct, partially_correct
- G02-003: correct, correct, correct
- G02-004: correct, correct, correct
- G02-010: correct, correct, correct
- G03-001: correct, correct, correct
- G03-003: correct, correct, correct
- G04-002: correct, correct, correct
- G04-003: correct, correct, correct
- G04-008: correct, correct, correct
- G05-005: correct, correct, correct
- G05-007: correct, correct, partially_correct
- G05-014: correct, correct, correct
- G05-024: correct, correct, correct
- G06-001: correct, correct, correct
- G06-006: correct, correct, correct
- G06-011: correct, correct, correct
- G06-013: correct, correct, correct
- G07-004: correct, correct, correct
- G07-006: partially_correct, partially_correct, partially_correct
- G07-009: correct, correct, correct
- G07-010: correct, correct, correct
- G08-001: correct, correct, correct
- G08-010: partially_correct, partially_correct, partially_correct
- G10-001: correct, correct, correct
- G10-002: correct, correct, correct
- G10-004: correct, correct, correct
- G10-010: correct, correct, correct
- G11-006: correct, correct, correct
- G11-008: partially_correct, partially_correct, partially_correct
- G11-010: correct, correct, correct
- G12-008: correct, correct, correct
- G12-009: correct, correct, correct
