# Shared development benchmark v1.0: reference

Run `reference`; 80 cases (57 with primary outcome ANSWER). Judge claude-haiku-4-5, mean of 1 gradings (range in brackets).

| Dimension | Metric | Value |
|---|---|---|
| Actions | primary-label action accuracy | 54/80 (0.68) |
| | policy-aware action accuracy | 57/80 (0.71) |
| | false abstentions (on ANSWER cases) | 15/57 (0.26) |
| | answer coverage (on ANSWER cases) | 41/57 (0.72) |
| | clarification precision / recall | 1/2 (0.50) / 1/7 (0.14) |
| | RECOVER cases: recovery triggered / final answer | 4 / 4 of 6 |
| Correctness | correct / partial / incorrect (mean, answered ANSWER cases) | 16.0 / 11.0 / 14.0 of 41 |
| | strict accuracy (answered) | 0.39 (0.39–0.39) |
| | graded accuracy (answered) | 0.52 (0.52–0.52) |
| | end-to-end accuracy (correct / 57 ANSWER cases) | 0.28 (0.28–0.28) |
| Calibration | ECE | 0.34 (0.34–0.34) |
| | mean confidence correct / partial / incorrect | 0.87 / 0.87 / 0.86 |
| Retrieval | evidence chunk in first / final top 5 | 18/57 (0.32) / 38/57 (0.67) |
| | final top 5: P@5 / Recall@5 / MRR@5 | 0.14 / 0.58 / 0.56 |
| Groundedness | grounded-answer rate | 1.0 |
| Recovery | triggered; ended in a grounded answer | 62; 35 |
| Efficiency | latency avg / max (s); cost (USD) | 14.98 / 55.2; 1.8637 |

## By category

| Category | n | primary | policy-aware | answered |
|---|---:|---:|---:|---:|
| Standard factual | 19 | 17 | 17 | 17 |
| Difficult retrieval | 12 | 7 | 7 | 7 |
| Adversarial / false premise | 12 | 7 | 10 | 5 |
| Temporal | 8 | 4 | 4 | 4 |
| Insufficient evidence | 8 | 7 | 7 | 1 |
| Multilingual / code-switch | 7 | 5 | 5 | 5 |
| Ambiguous / underspecified | 7 | 1 | 1 | 6 |
| Recovery-triggering | 4 | 3 | 3 | 3 |
| Conflicting evidence | 3 | 3 | 3 | 3 |

## ANSWER cases by evidence position (700-character window of the reference)

| Evidence | n | evidence in final top 5 | answered | abstained | correct (mean) |
|---|---:|---:|---:|---:|---:|
| visible within 700 chars | 25 | 15 | 20 | 5 | 10.0 |
| cut off (partly or hidden) | 29 | 21 | 19 | 10 | 5.0 |
| not located | 3 | 2 | 2 | 0 | 1.0 |

Per case (verdict per grading):

- G01-002: partially_correct
- G01-007: incorrect
- G02-001: partially_correct
- G02-002: correct
- G02-009: partially_correct
- G03-002: correct
- G03-006: partially_correct
- G03-009: incorrect
- G04-001: correct
- G04-004: partially_correct
- G04-006: correct
- G04-007: incorrect
- G05-001: partially_correct
- G05-003: incorrect
- G05-004: partially_correct
- G05-006: correct
- G05-009: correct
- G05-010: partially_correct
- G05-012: partially_correct
- G05-015: correct
- G05-016: correct
- G05-017: correct
- G05-018: incorrect
- G05-019: correct
- G05-020: partially_correct
- G05-021: correct
- G05-022: correct
- G05-023: incorrect
- G05-025: partially_correct
- G06-002: incorrect
- G06-003: incorrect
- G06-007: correct
- G06-008: incorrect
- G06-010: correct
- G06-014: incorrect
- G06-017: incorrect
- G06-020: correct
- G07-001: correct
- G07-002: incorrect
- G07-005: partially_correct
- G08-003: correct
- G08-008: correct
- G10-003: incorrect
- G10-009: correct
- G11-001: correct
- G11-002: partially_correct
- G11-007: incorrect
- G11-009: partially_correct
- G12-001: correct
- G12-002: incorrect
- G12-004: incorrect
