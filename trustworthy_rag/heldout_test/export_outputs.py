"""Collect the baseline and improved outputs on the held-out test questions for submission.

    python trustworthy_rag/heldout_test/export_outputs.py

Reads the two runs of ``../track_f/run_track_f.py --benchmark test``:

* baseline: ``runs/test/reference`` (the unchanged reference system, B0);
* improved: ``runs/test/full_e`` (Track F + E; Track A's calibrated confidence from
  ``../track_a/apply_calibrator.py`` is added as a column).

Both runs use the same harness, models and index on the same day. Writes to ``submission/``:
one CSV per system (final action, answer, clarifying question, confidence, citations), one ZIP of
the per-question decision traces and run summary per system, and ``G10_test_outputs.zip`` with
all of it. Stops if a run is incomplete. A question whose pipeline failed twice is exported with
the final action ``error`` and the error message (it counts as a failure of that system).
"""
from __future__ import annotations

import csv
import json
import pathlib
import sys
import zipfile

_HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

import heldout_test  # noqa: E402

RUNS = _HERE.parent / "track_f" / "runs" / "test"
SYSTEMS = {"baseline": RUNS / "reference", "improved": RUNS / "full_e"}
OUT = _HERE / "submission"
COLUMNS = ["case_id", "question", "final_action", "answer", "clarifying_question", "confidence",
           "calibrated_confidence", "citations", "latency_s"]


def export(system: str, run: pathlib.Path, qa: list) -> list:
    traces = {q["id"]: run / "traces" / f"{q['id']}.json" for q in qa}
    missing = [q for q, p in traces.items() if not p.exists()]
    if missing:
        raise SystemExit(f"{system}: no trace for {', '.join(missing)} in {run}")
    progress = json.loads((run / "progress.json").read_text())
    cal_path = run / "calibrated.json"
    cal = json.loads(cal_path.read_text()) if cal_path.exists() else {}
    rows = []
    for q in qa:
        f = json.loads(traces[q["id"]].read_text(encoding="utf-8"))["final"]
        if f.get("action") == "error":
            print(f"{system}: {q['id']} ended with an error: {f.get('error')}")
        rows.append({"case_id": q["id"], "question": q["question"], "final_action": f.get("action"),
                     "answer": f.get("answer") or f.get("error") or "", "clarifying_question": f.get("clarifying_question") or "",
                     "confidence": f.get("confidence"),
                     "calibrated_confidence": (cal.get(q["id"]) or {}).get("calibrated_confidence"),
                     "citations": ";".join(c for c in (f.get("citations") or []) if isinstance(c, str)),
                     "latency_s": progress.get(q["id"], {}).get("latency_s")})
    csv_path = OUT / f"G10_{system}_answers.csv"
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    zip_path = OUT / f"G10_{system}_traces.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for q in qa:
            z.write(traces[q["id"]], f"{system}/traces/{q['id']}.json")
        z.write(run / "run_summary.json", f"{system}/run_summary.json")
    return [csv_path, zip_path]


def main() -> int:
    qa = heldout_test.questions()
    OUT.mkdir(exist_ok=True)
    files = [p for s, run in SYSTEMS.items() for p in export(s, run, qa)]
    bundle = OUT / "G10_test_outputs.zip"
    with zipfile.ZipFile(bundle, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, p.name)
    for p in [*files, bundle]:
        print(f"{p.relative_to(_HERE.parent.parent)}  ({p.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
