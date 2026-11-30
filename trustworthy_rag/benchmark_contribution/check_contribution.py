"""Evidence validation of the group's 10 benchmark cases against the shared index (no LLM).

    python trustworthy_rag/benchmark_contribution/check_contribution.py

For every case in ``G10_cases.csv``: the chunk IDs given as evidence (and those
marked as near-misses), whether each exists in the shared index, and whether the
quoted passage is found in it (same matching as ``../shared_benchmark/evidence_cut.py``),
with its position relative to the 700-character window the reference LLM steps read.

Writes ``results/contribution_check.{json,md}``.
"""
from __future__ import annotations

import csv
import json
import pickle
import re
import sys
import pathlib

_HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE.parents[1] / "baseline" / "src"))
sys.path.insert(0, str(_HERE.parent / "shared_benchmark"))

from baseline import config  # noqa: E402
from evidence_cut import CUT, locate  # noqa: E402

ID = re.compile(r"(near-miss:\s*)?([0-9a-f]{40}_fixed_\d+)")


def main() -> int:
    with open(config.PATH_LANG_NORM_PKL, "rb") as fh:
        index = {d.metadata["chunk_id"]: d.metadata["original_text"] for d in pickle.load(fh)}
    cases = list(csv.DictReader((_HERE / "G10_cases.csv").open(encoding="utf-8")))
    rows = {}
    for c in cases:
        chunks = []
        for near, cid in ID.findall(c["evidence_chunk_ids"]):
            text = index.get(cid, "").replace("\n", " ").strip()
            span = locate(c["evidence_passage_or_search_note"], text) if text else None
            chunks.append({"chunk_id": cid, "role": "near-miss" if near else "evidence", "in_index": cid in index,
                           "quote_found": span is not None,
                           "within_700": None if span is None else span[1] <= CUT})
        rows[c["case_id"]] = {"category": c["category"], "expected_final_outcome": c["expected_final_outcome"],
                              "chunks": chunks}
    out = _HERE / "results"
    out.mkdir(exist_ok=True)
    (out / "contribution_check.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")

    L = ["# Evidence validation of the G10 cases against the shared index (no LLM)", "",
         "| Case | Category | Final outcome | Evidence chunks in index | Quote found | Within 700 chars | Near-miss chunks |",
         "|---|---|---|---|---|---|---|"]
    for q, r in rows.items():
        ev = [x for x in r["chunks"] if x["role"] == "evidence"]
        nm = [x for x in r["chunks"] if x["role"] == "near-miss"]
        L.append(f"| {q} | {r['category']} | {r['expected_final_outcome']} | "
                 f"{sum(x['in_index'] for x in ev)}/{len(ev)} | {sum(x['quote_found'] for x in ev)}/{len(ev)} | "
                 f"{sum(bool(x['within_700']) for x in ev)}/{len(ev)} | {len(nm)} ({sum(x['in_index'] for x in nm)} in index) |")
    (out / "contribution_check.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    sys.exit(main())
