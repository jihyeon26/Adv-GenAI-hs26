"""Where the evidence sits in its chunk, relative to the 700-character cut (no LLM).

    python trustworthy_rag/shared_benchmark/evidence_cut.py

The generator and the verifier see each chunk only as ``Chunk.short(700)``
(``agentic/generator.py:52``, ``agentic/verifier.py:62``): the first 700
characters, while chunks average about 1,570. For every ANSWER case, the
evidence passage quoted in the benchmark is located in its evidence chunks
(6-word windows after normalisation, since the index text is lower-cased and
transliterated) and classified as visible (ends within 700 characters), partly
cut, or hidden (starts after 700). A case counts as visible if any of its evidence
chunks shows the passage in full.

It also checks every evidence chunk ID of the benchmark: whether it exists in the
shared index, and whether it is among the 707 chunks judged in the starting
benchmark's qrels (the subsample).

Writes ``results/evidence_cut.{json,md}``.
"""
from __future__ import annotations

import collections
import json
import pickle
import re
import sys
import pathlib

_HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_HERE.parents[1] / "baseline" / "src"))

from baseline import config  # noqa: E402
from shared_benchmark import VERSION, cases  # noqa: E402

CUT = 700
WIN = 6
OUT = _HERE / "results"
_TR = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss", "’": "'", "‘": "'", "“": '"', "”": '"'})


def norm_with_map(text: str):
    """Lower-cased alphanumeric words joined by single spaces, with each character's source offset."""
    out, src = [], []
    prev_space = True
    for i, ch in enumerate(text):
        for c in ch.lower().translate(_TR):
            if c.isalnum():
                out.append(c)
                src.append(i)
                prev_space = False
            elif not prev_space:
                out.append(" ")
                src.append(i)
                prev_space = True
    return "".join(out).strip(), src


def locate(passage: str, chunk_text: str):
    """(start, end) character span in the chunk covered by 6-word windows of the passage, or None."""
    words = norm_with_map(passage)[0].split()
    hay, src = norm_with_map(chunk_text)
    spans = []
    for i in range(0, max(1, len(words) - WIN + 1)):
        w = " ".join(words[i:i + WIN])
        if len(w) < 15:
            continue
        for m in re.finditer(re.escape(w), hay):
            spans.append((src[m.start()], src[m.end() - 1] + 1))
    if not spans:
        return None
    return min(s for s, _ in spans), max(e for _, e in spans)


def main() -> int:
    with open(config.PATH_LANG_NORM_PKL, "rb") as fh:
        index = {d.metadata["chunk_id"]: d.metadata["original_text"] for d in pickle.load(fh)}
    pool = {fp.stem for fp in config.PATH_QRELS_FIXED.glob("*.json")}
    all_ids = sorted({cid for c in cases() for cid in c["evidence_chunk_ids"]})
    id_check = {"cases_with_ids": sum(1 for c in cases() if c["evidence_chunk_ids"]),
                "id_mentions": sum(len(c["evidence_chunk_ids"]) for c in cases()),
                "unique_ids": len(all_ids), "in_index": sum(i in index for i in all_ids),
                "in_qrels_subsample": sum(i in pool for i in all_ids), "qrels_subsample_size": len(pool)}
    rows, per_case = {}, {}
    for c in cases():
        if c["expected_final_outcome"] != "ANSWER" or not c["evidence_chunk_ids"]:
            continue
        note = c["evidence_passage_or_search_note"] or ""
        res = {}
        for cid in c["evidence_chunk_ids"]:
            text = index[cid].replace("\n", " ").strip()  # as Chunk.short sees it
            span = locate(note, text)
            if span is None:
                res[cid] = {"status": "not located", "len": len(text)}
            else:
                s, e = span
                status = "visible" if e <= CUT else ("hidden" if s >= CUT else "partly cut")
                res[cid] = {"status": status, "start": s, "end": e, "len": len(text)}
        st = [r["status"] for r in res.values()]
        case_status = next((x for x in ("visible", "partly cut", "hidden") if x in st), "not located")
        rows[c["case_id"]] = {"category": c["category"], "case": case_status, "chunks": res}
        per_case[c["case_id"]] = case_status

    counts = collections.Counter(per_case.values())
    chunk_counts = collections.Counter(r["status"] for row in rows.values() for r in row["chunks"].values())
    OUT.mkdir(exist_ok=True)
    (OUT / "evidence_cut.json").write_text(json.dumps(
        {"benchmark_version": VERSION, "cut": CUT, "evidence_ids": id_check, "case_counts": counts, "chunk_counts": chunk_counts,
         "cases": rows}, indent=1), encoding="utf-8")

    n = len(rows)
    L = [f"# Evidence position vs. the {CUT}-character cut (shared benchmark v{VERSION}, no LLM)", "",
         f"{n} ANSWER cases with evidence chunk IDs. A case is *visible* if at least one evidence chunk shows the "
         f"whole quoted passage within the first {CUT} characters.", "",
         f"Evidence chunk IDs: {id_check['unique_ids']} unique ({id_check['id_mentions']} mentions in "
         f"{id_check['cases_with_ids']} cases); {id_check['in_index']} in the shared index; "
         f"{id_check['in_qrels_subsample']} among the {id_check['qrels_subsample_size']} chunks judged in the starting qrels.", "",
         "| Case status | Cases | Evidence chunks |", "|---|---:|---:|"]
    for s in ("visible", "partly cut", "hidden", "not located"):
        L.append(f"| {s} | {counts.get(s, 0)} | {chunk_counts.get(s, 0)} |")
    L += ["", "Cases whose evidence is not fully visible to the generator:", ""]
    for q, row in rows.items():
        if row["case"] in ("partly cut", "hidden"):
            spans = "; ".join(f"`{cid}` {r['status']} ({r.get('start')}–{r.get('end')} of {r['len']})"
                              for cid, r in row["chunks"].items())
            L.append(f"- {q} ({row['category']}): {spans}")
    L += ["", "*not located*: the quoted passage could not be matched (paraphrased note or German/English mismatch); "
          "these cases are left out of the visible / cut split."]
    (OUT / "evidence_cut.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    sys.exit(main())
