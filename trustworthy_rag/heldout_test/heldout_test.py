"""The held-out test questions for the final evaluation (v1.0, 43 cases).

Source: ``data/Test_Execution_ONLY_v1.0.csv`` as released by the instructor: case id and
question only, no labels. The system configuration was frozen (git tag ``freeze``) before
the questions were run; they are not used for tuning.
"""
from __future__ import annotations

import csv
import pathlib

_HERE = pathlib.Path(__file__).resolve().parent
VERSION = "1.0"
PATH = _HERE / "data" / f"Test_Execution_ONLY_v{VERSION}.csv"


def questions() -> list:
    """What the system sees: id and question only."""
    with open(PATH, encoding="utf-8-sig", newline="") as fh:
        return [{"id": r["case_id"], "question": r["question"]} for r in csv.DictReader(fh)]
