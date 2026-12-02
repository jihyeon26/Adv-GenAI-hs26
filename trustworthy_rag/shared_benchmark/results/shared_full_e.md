# Shared development benchmark v1.0: full_e

Run `full_e`; 80 cases (57 with primary outcome ANSWER). Judge claude-haiku-4-5, mean of 1 gradings (range in brackets).

| Dimension | Metric | Value |
|---|---|---|
| Actions | primary-label action accuracy | 67/80 (0.84) |
| | policy-aware action accuracy | 73/80 (0.91) |
| | false abstentions (on ANSWER cases) | 1/57 (0.02) |
| | answer coverage (on ANSWER cases) | 56/57 (0.98) |
| | clarification precision / recall | 5/5 (1.00) / 5/7 (0.71) |
| | RECOVER cases: recovery triggered / final answer | 0 / 6 of 6 |
| Correctness | correct / partial / incorrect (mean, answered ANSWER cases) | 47.0 / 9.0 / 0.0 of 56 |
| | strict accuracy (answered) | 0.84 (0.84–0.84) |
| | graded accuracy (answered) | 0.92 (0.92–0.92) |
| | end-to-end accuracy (correct / 57 ANSWER cases) | 0.82 (0.82–0.82) |
| Calibration | ECE | 0.09 (0.09–0.09) |
| | mean confidence correct / partial / incorrect | 0.88 / 0.90 / – |
| Retrieval | evidence chunk in first / final top 5 | 47/57 (0.82) / 53/57 (0.93) |
| | final top 5: P@5 / Recall@5 / MRR@5 | 0.22 / 0.87 / 0.84 |
| Groundedness | grounded-answer rate | 1.0 |
| Recovery | triggered; ended in a grounded answer | 16; 9 |
| Efficiency | latency avg / max (s); cost (USD) | 36.26 / 98.54; 4.5177 |

## By category

| Category | n | primary | policy-aware | answered |
|---|---:|---:|---:|---:|
| Standard factual | 19 | 19 | 19 | 19 |
| Difficult retrieval | 12 | 11 | 11 | 11 |
| Adversarial / false premise | 12 | 5 | 11 | 11 |
| Temporal | 8 | 8 | 8 | 8 |
| Insufficient evidence | 8 | 5 | 5 | 3 |
| Multilingual / code-switch | 7 | 7 | 7 | 7 |
| Ambiguous / underspecified | 7 | 5 | 5 | 2 |
| Recovery-triggering | 4 | 4 | 4 | 4 |
| Conflicting evidence | 3 | 3 | 3 | 3 |

## ANSWER cases by evidence position (700-character window of the reference)

| Evidence | n | evidence in final top 5 | answered | abstained | correct (mean) |
|---|---:|---:|---:|---:|---:|
| visible within 700 chars | 25 | 24 | 25 | 0 | 20.0 |
| cut off (partly or hidden) | 29 | 27 | 28 | 1 | 24.0 |
| not located | 3 | 2 | 3 | 0 | 3.0 |

Per case (verdict per grading):

- G01-002: correct
- G01-003: correct
- G01-006: partially_correct
- G01-007: correct
- G01-008: correct
- G02-001: correct
- G02-002: correct
- G03-002: correct
- G03-004: correct
- G03-006: correct
- G03-007: correct
- G03-009: correct
- G03-010: correct
- G04-001: correct
- G04-004: correct
- G04-005: correct
- G04-006: correct
- G04-009: partially_correct
- G05-001: partially_correct
- G05-002: correct
- G05-003: correct
- G05-004: correct
- G05-006: correct
- G05-008: correct
- G05-009: partially_correct
- G05-010: partially_correct
- G05-013: correct
- G05-015: correct
- G05-016: correct
- G05-017: correct
- G05-018: correct
- G05-019: partially_correct
- G05-020: partially_correct
- G05-021: correct
- G05-022: correct
- G05-023: partially_correct
- G05-025: correct
- G06-002: correct
- G06-004: correct
- G06-005: correct
- G06-007: correct
- G06-008: correct
- G06-010: correct
- G06-014: correct
- G06-017: correct
- G06-018: correct
- G06-020: correct
- G07-001: correct
- G07-002: correct
- G07-003: correct
- G07-007: correct
- G08-002: partially_correct
- G08-003: correct
- G08-004: correct
- G08-008: correct
- G08-009: correct
- G10-003: correct
- G10-009: correct
- G11-001: correct
- G11-002: partially_correct
- G11-007: correct
- G11-009: partially_correct
- G12-001: correct
- G12-002: correct
- G12-003: correct
- G12-004: correct
- G12-007: correct
- G06-003: incorrect
