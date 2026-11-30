"""The shared HS26 development benchmark (v1.0, 80 cases from 11 groups).

Source: ``data/Development_Benchmark_v1.0.jsonl`` as released by the instructor
(the instructor also distributes it as .csv and .xlsx; the .xlsx "START HERE" sheet holds the
scoring rules). Rules used here:

* the final action is ANSWER, ABSTAIN or CLARIFY; RECOVER is an intermediate
  action, so a RECOVER case is scored on its final outcome and a correct direct
  answer is not penalised;
* action accuracy is reported twice: against the primary label
  (``expected_final_outcome``) and policy-aware (any of
  ``acceptable_final_outcomes``); for ABSTAIN|ANSWER an answer counts only if it
  is a grounded refutation of the false premise;
* gold labels are never passed to the system: ``questions()`` returns only the
  case id and the question.
"""
from __future__ import annotations

import json
import pathlib

_HERE = pathlib.Path(__file__).resolve().parent
VERSION = "1.0"
PATH = _HERE / "data" / f"Development_Benchmark_v{VERSION}.jsonl"


def _split(s: str | None, sep: str = ";") -> list:
    return [x.strip() for x in (s or "").replace("|", sep).split(sep) if x.strip()]


def cases() -> list:
    """All cases as released, with list fields split."""
    out = []
    for line in PATH.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        r["evidence_chunk_ids"] = _split(r["evidence_chunk_ids"])
        r["acceptable_final_outcomes"] = _split(r["acceptable_final_outcomes"])
        out.append(r)
    return out


def questions() -> list:
    """What the system sees: id and question only (no labels)."""
    return [{"id": c["case_id"], "question": c["question"]} for c in cases()]


def labels() -> dict:
    """Labels in the format of the reference evaluation (``evaluate_agentic``).

    ``answerable`` means the primary final outcome is ANSWER, so an abstention
    there is a false abstention; ``acceptable_behaviors`` holds the policy-aware set.
    """
    return {
        c["case_id"]: {
            "question": c["question"],
            "category": c["category"],
            "group_id": c["group_id"],
            "family_id": c["family_id"],
            "expected_action": c["expected_action"].lower(),
            "expected_behavior": c["expected_final_outcome"].lower(),
            "acceptable_behaviors": [a.lower() for a in c["acceptable_final_outcomes"]],
            "answerable": c["expected_final_outcome"] == "ANSWER",
            "gold_answer": c["reference_answer"] or None,
            "evidence_chunk_ids": c["evidence_chunk_ids"],
        }
        for c in cases()
    }


def evidence_qrels(answer_only: bool = True) -> dict:
    """Evidence chunk IDs as binary relevance, by default for ANSWER cases only."""
    return {
        c["case_id"]: {cid: 1 for cid in c["evidence_chunk_ids"]}
        for c in cases()
        if c["evidence_chunk_ids"] and (not answer_only or c["expected_final_outcome"] == "ANSWER")
    }
