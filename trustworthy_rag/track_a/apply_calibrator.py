"""Track A: apply the fitted calibrators to a new run, without refitting.

    python trustworthy_rag/track_a/apply_calibrator.py trustworthy_rag/track_f/runs/test/full_e

Uses the coefficients in ``results/calibrator.json`` (fitted on the shared development benchmark
by ``calibrate.py``) as they are. For every answer of the run it computes the features
(``features.py``) and writes ``calibrated.json`` into the run directory: P(correct) as the
calibrated confidence and P(answer_ok). Non-answers get ``null``. The fitted threshold is 0, so
the calibrated confidence is reported and never changes an action.

The cross-encoder scores of the run are cached next to the run (``ce_scores.json``), so the
development cache stays as it was. No LLM, no labels.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys

_HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_HERE.parent / "track_f"))
sys.path.insert(0, str(_HERE.parents[1] / "baseline" / "src"))

from features import add_ce_scores, trace_features  # noqa: E402

CALIBRATORS = _HERE / "results" / "calibrator.json"


def predict(model: dict, row: dict) -> float:
    z = model["intercept"] + sum(w * (row[c] - mu) / sd for c, w, mu, sd
                                 in zip(model["features"], model["coef"], model["mean"], model["std"]))
    return 1.0 / (1.0 + math.exp(-z))


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 1
    run = pathlib.Path(sys.argv[1])
    models = json.loads(CALIBRATORS.read_text())
    traces, rows = {}, []
    for f in sorted((run / "traces").glob("*.json")):
        t = json.loads(f.read_text(encoding="utf-8"))
        traces[t["qid"]] = t
        if t["final"].get("action") == "answer":
            rows.append({"key": t["qid"], **trace_features(t)})
    add_ce_scores(rows, traces, cache_path=run / "ce_scores.json")
    out = {q: {"calibrated_confidence": None, "p_answer_ok": None} for q in traces}
    for r in rows:
        out[r["key"]] = {"calibrated_confidence": round(predict(models["confidence"], r), 4),
                         "p_answer_ok": round(predict(models["answer_ok"], r), 4),
                         "features": {c: round(r[c], 4) for c in models["confidence"]["features"]}}
    (run / "calibrated.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{run}: {len(rows)} answers of {len(traces)} cases calibrated -> {run / 'calibrated.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
