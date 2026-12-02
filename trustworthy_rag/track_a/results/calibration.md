# Track A: confidence calibration on the shared development benchmark (offline)

120 answers of the reference and Track F runs; out-of-fold predictions (5 folds grouped by question family). Calibrated features: ce_cited, hedge, log_len.

## Target `correct`

| Run | Answers (positive) | Confidence | AUROC | ECE | Brier |
|---|---|---|---:|---:|---:|
| reference | 51 (19) | reference | 0.53 | 0.50 | 0.48 |
| reference | 51 (19) | platt | 0.39 | 0.23 | 0.28 |
| reference | 51 (19) | calibrated | 0.66 | 0.23 | 0.24 |
| full | 69 (49) | reference | 0.59 | 0.17 | 0.23 |
| full | 69 (49) | platt | 0.48 | 0.17 | 0.23 |
| full | 69 (49) | calibrated | 0.63 | 0.18 | 0.20 |
| both | 120 (68) | reference | 0.56 | 0.31 | 0.34 |
| both | 120 (68) | platt | 0.46 | 0.07 | 0.25 |
| both | 120 (68) | calibrated | 0.69 | 0.20 | 0.22 |

Single-feature AUROC: conf 0.56, suff 0.54, hedge 0.31, log_len 0.30, n_recover 0.34, ce_cited 0.70

## Target `answer_ok`

| Run | Answers (positive) | Confidence | AUROC | ECE | Brier |
|---|---|---|---:|---:|---:|
| reference | 51 (30) | reference | 0.52 | 0.29 | 0.32 |
| reference | 51 (30) | platt | 0.29 | 0.26 | 0.28 |
| reference | 51 (30) | calibrated | 0.62 | 0.21 | 0.27 |
| full | 69 (58) | reference | 0.54 | 0.05 | 0.14 |
| full | 69 (58) | platt | 0.31 | 0.11 | 0.15 |
| full | 69 (58) | calibrated | 0.86 | 0.10 | 0.12 |
| both | 120 (88) | reference | 0.53 | 0.14 | 0.22 |
| both | 120 (88) | platt | 0.34 | 0.10 | 0.21 |
| both | 120 (88) | calibrated | 0.76 | 0.09 | 0.18 |

Single-feature AUROC: conf 0.53, suff 0.51, hedge 0.30, log_len 0.21, n_recover 0.36, ce_cited 0.66

Fitted calibrators (standardised features): confidence: ce_cited +0.70, hedge -0.69, log_len -0.25; answer_ok: ce_cited +0.26, hedge -0.53, log_len -0.86

## Reliability, target `correct` (all answers)

| Confidence | Bin | Answers | Mean confidence | Accuracy |
|---|---|---:|---:|---:|
| reference | 0.6–0.8 | 6 | 0.79 | 0.33 |
| reference | 0.8–1.0 | 114 | 0.88 | 0.58 |
| calibrated | 0.0–0.2 | 14 | 0.08 | 0.36 |
| calibrated | 0.2–0.4 | 24 | 0.31 | 0.33 |
| calibrated | 0.4–0.6 | 12 | 0.49 | 0.17 |
| calibrated | 0.6–0.8 | 45 | 0.74 | 0.82 |
| calibrated | 0.8–1.0 | 25 | 0.84 | 0.64 |

## Threshold sweep, Track F run (answers with P(answer_ok) < τ become abstentions; 80 cases, 57 ANSWER)

| τ | Action acc. (primary) | Policy-aware | False abstentions | Answered / correct (of 57) |
|---:|---:|---:|---:|---:|
| 0.00 | 0.78 | 0.82 | 3 | 54 / 45 |
| 0.10 | 0.78 | 0.82 | 3 | 54 / 45 |
| 0.20 | 0.75 | 0.80 | 5 | 52 / 44 |
| 0.30 | 0.74 | 0.79 | 6 | 51 / 43 |
| 0.40 | 0.72 | 0.78 | 7 | 50 / 42 |
| 0.50 | 0.76 | 0.79 | 7 | 50 / 42 |
| 0.60 | 0.76 | 0.79 | 8 | 49 / 41 |
| 0.70 | 0.78 | 0.80 | 9 | 48 / 40 |
| 0.80 | 0.74 | 0.75 | 13 | 44 / 38 |
| 0.90 | 0.53 | 0.53 | 31 | 26 / 21 |

Best τ on the development set: 0.00 (no threshold improves the action metrics; the calibrated confidence is reported, not used to abstain).
