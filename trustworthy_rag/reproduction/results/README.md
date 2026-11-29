# Reproduction runs on the original indexes (14 November 2026)

Both runs used the unchanged reference code and the instructor-provided
`full_corpus` artifacts on Google Colab (NVIDIA L4).

| Folder | Run | Result |
|---|---|---|
| `baseline_rerun_20261114T191145Z/` | `run_baseline.py`, 25 questions × Waterfall / Voting / Confidence | Every metric except latency equals `baseline/results/baseline/metrics_summary.csv`, except Voting Recall@100 (0.1293 → 0.1224): on Q5, recall@100 drops from 1/3 to 1/6 |
| `agentic_rerun_20261114T203051Z/` | `run_agentic.py`, full system, 25 questions | 25 traces, no errors; 18 answer / 3 clarify / 4 abstain; 97 calls, USD 0.85, 14.3 s avg (max 63.0 s); same final action as `baseline/results/agentic/answers.json` except Q10 and Q14 (answer → clarify) |

`baseline_rerun_*/` also records the GPU (`gpu.txt`) and the installed packages
(`pip_freeze.txt`); `agentic_rerun_*/run_summary.json` holds the model usage.
