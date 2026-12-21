"""Top-5 evidence misses re-checked against the chunk text (no LLM).

    python trustworthy_rag/shared_benchmark/evidence_recheck.py

Evidence Hit@5 counts a retrieval as a hit only if one of the case's listed
evidence chunks is in the top 5. Other chunks can hold the same fact: another
chunk or the other language version of the same article, or another article.
For every top-5 miss of the reference system (``reference``, B0 on the test set) and Track F + E (``full_e``), first and
final retrieval, on the development and the test benchmark, this checks whether
the top-5 chunk texts together contain the key facts of the reference answer.

The key facts are regular expressions per case (``FACTS``; every group must
match, alternatives inside a group), written from the reference answers and
required to match the case's own evidence chunks. Only the chunk text counts,
because the generator sees each chunk's ID and text but not the article date.
Every match was read by hand; matches that do not state the fact are listed in
``NOT_STATED`` and not counted. Writes ``results/evidence_recheck.{json,md}``.
"""
from __future__ import annotations

import collections
import json
import pathlib
import pickle
import re
import sys
import unicodedata

_HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_HERE.parents[1] / "baseline" / "src"))

from baseline import config  # noqa: E402
import shared_benchmark  # noqa: E402

TR = _HERE.parent
TEST_LABELS = TR / "heldout_test" / "data" / "Test_Benchmark_PRIVATE_v1.0.jsonl"
OUT = _HERE / "results"
RUNS = {"reference": "Reference (B0)", "full_e": "Track F + E"}

FACTS = {
 "G01-001": [r"1995", r"mayor", r"exoplanet"],
 "G01-002": [r"40 ?(to|bis|-) ?70 ?(percent|prozent|%)", r"elderly|older|aelter|senior|rehabilit"],
 "G01-003": [r"magnet\w* bacteri|magnetische\w* bakteri|magnetotak", r"liquid|fluid|fluessig"],
 "G01-006": [r"human medicine|humanmedizin", r"cohort|jahrgang|kohorte|third year|studienjahr"],
 "G01-007": [r"student project house", r"(october|oktober) 2021|2021/10"],
 "G01-008": [r"becker van slooten"],
 "G01-010": [r"25000|25 000", r"student|studierend"],
 "G02-003": [r"e756del", r"malaria"],
 "G03-001": [r"\bibm", r"swiss physical society|physikalischen gesellschaft|physical society"],
 "G03-002": [r"34 (forschungsgruppen|research groups)"],
 "G03-003": [r"\b166\b", r"spin.?off"],
 "G03-004": [r"(102|ueber 100|more than 100|over 100)\b[^.]{0,40}professor"],
 "G03-006": [r"shanghai|arwu", r"19 ?th|19\. ?(platz|rang)|(platz|rang) 19", r"20 ?th|20\. ?(platz|rang)|(platz|rang) 20"],
 "G03-009": [r"2008", r"mesot", r"eth[- ]?(board|rat)"],
 "G03-010": [r"second term|zweite amtszeit|not (stand|seek|run)|nicht (mehr )?(zur verfuegung|kandidieren)", r"guzzella"],
 "G04-002": [r"(25|55) ?(kilogram|kilo|kg)", r"5 ?(tonnes|tons|tonnen)"],
 "G04-004": [r"auterion", r"10 (million|mio)"],
 "G04-005": [r"8[.,]5 (million|mio)"],
 "G04-006": [r"euler", r"(may|mai) 2014|2014/05/euler", r"lugano|cscs"],
 "G04-008": [r"\b300\b[^.]{0,30}(researcher|forsch|scientist|wissenschaft)", r"\b350\b[^.]{0,30}(researcher|forsch|scientist|wissenschaft)"],
 "G05-002": [r"\b51\b|35 (eth )?professors", r"center for learning systems|\bcls\b"],
 "G05-003": [r"800 ?(nanomet|nm)"],
 "G05-004": [r"wolfrum", r"vice president|vizepraesident"],
 "G05-007": [r"dead.?box", r"membrane?.?less|membranlos"],
 "G05-009": [r"space resources challenge"],
 "G05-010": [r"8000 (proteins|proteine)"],
 "G05-014": [r"signal.to.noise|signal-rausch|\bsnr\b"],
 "G05-016": [r"77 ?(percent|prozent|%)"],
 "G05-018": [r"(one|a|1|einer|eine) minute", r"btry"],
 "G05-020": [r"ackermann", r"task ?force"],
 "G05-025": [r"cscs|swiss national supercomputing", r"nanocrystal|nanokristall"],
 "G06-001": [r"1976", r"pv eth|pensionierten|retired"],
 "G06-005": [r"eth week", r"food|ernaehrung|nahrung"],
 "G06-006": [r"karlen", r"(october|oktober) 2014|1\.? ?(october|oktober) 2014"],
 "G06-007": [r"eldora", r"compass"],
 "G06-010": [r"one.fifth|a fifth|20 ?(%|percent|prozent)|fuenftel", r"snsf|\bsnf\b|nationalfonds|national science foundation"],
 "G06-013": [r"\bl2\b|lagrange", r"james webb"],
 "G06-017": [r"tapias", r"choose|waehlen|entscheiden"],
 "G06-020": [r"id438432129|ch\.ethz\.ethz\b"],
 "G07-001": [r"(1 january|1\. januar|january 1,?) 2019", r"mesot"],
 "G07-003": [r"spaldin", r"benoist"],
 "G07-006": [r"(more than|mehr als|over) 20", r"(around|rund|etwa|about|some) 25"],
 "G07-009": [r"anybotics", r"2016|one year later, eth established"],
 "G07-010": [r"queloz", r"origins? of life|ursprung des lebens|origin and prevalence"],
 "G08-002": [r"\bqs\b", r"12 ?th|12\. ?(platz|rang)|(platz|rang) 12"],
 "G08-004": [r"guzzella", r"president|praesident"],
 "G08-009": [r"800 (million|mio)", r"1[.,]6 (billion|mrd|milliard)"],
 "G10-001": [r"anybotics", r"anymal"],
 "G10-002": [r"giardini", r"insight"],
 "G10-003": [r"51 teams", r"20 (countries|laender|nations)"],
 "G10-004": [r"queloz"],
 "G10-010": [r"scientifica", r"\brisk|risiko"],
 "G11-001": [r"600 (million|mio)", r"climeworks"],
 "G11-002": [r"600 (million|mio)", r"climeworks"],
 "G11-003": [r"matousek"],
 "G11-006": [r"exoplanet", r"physic|physik", r"queloz"],
 "G11-007": [r"\bqs\b", r"12 ?th|12\. ?(platz|rang)", r"11 ?th|11\. ?(platz|rang)"],
 "G11-010": [r"origin and prevalence of life|ursprung und (die )?verbreitung", r"(five|fuenf) (departments|departemente)"],
 "G12-002": [r"lithium.?mangan", r"vanadium"],
 "G12-003": [r"magnecko", r"magnet"],
}

# matches read by hand that do not state the fact (not counted)
NOT_STATED = {
    ("G05-020", "reference", "final"): "podcast note names Ackermann and Stadler, not who heads the task force",
    ("G06-017", "reference", "final"): "other passages of the Tapias article, not the quoted statement",
    ("G08-004", "reference", "final"): "Guzzella called president, but 2016 only in the article date",
}


def norm(t: str) -> str:
    t = t.lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        t = t.replace(a, b)
    t = "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c))
    t = re.sub(r"(\d)[,'’ ](\d{3})\b", r"\1\2", t)
    return re.sub(r"\s+", " ", t)


def has_facts(case: str, ids: list, index: dict) -> bool:
    text = " || ".join(index.get(i, "") for i in ids)
    return all(re.search(g, text) for g in FACTS[case])


def top5(trace: dict, which: str) -> list:
    steps = [s.get("top_ids", []) for s in trace.get("timeline", []) if s.get("step") == "retrieve"]
    return ((steps[0] if which == "first" else steps[-1]) if steps else [])[:5]


def main() -> int:
    with open(config.PATH_LANG_NORM_PKL, "rb") as fh:
        index = {d.metadata["chunk_id"]: norm(d.metadata["original_text"]) for d in pickle.load(fh)}
    default_path = shared_benchmark.PATH
    rows, cases_out, unchecked = [], {}, []
    for bench, path in (("shared", default_path), ("test", TEST_LABELS)):
        shared_benchmark.PATH = path
        qrels = shared_benchmark.evidence_qrels()
        bad = [q for q in qrels if q in FACTS and not has_facts(q, list(qrels[q]), index)]
        assert not bad, f"key facts do not match their own evidence chunks: {bad}"
        for run in RUNS:
            tdir = TR / "track_f" / "runs" / bench / run / "traces"
            traces = {p.stem: json.loads(p.read_text()) for p in tdir.glob("*.json")}
            for which in ("first", "final"):
                hits = misses = elsewhere = 0
                for q in sorted(qrels):
                    ids = top5(traces[q], which)
                    if any(c in qrels[q] for c in ids):
                        hits += 1
                        continue
                    misses += 1
                    if q not in FACTS:
                        unchecked.append((bench, run, which, q))
                        continue
                    ok = has_facts(q, ids, index) and (q, run, which) not in NOT_STATED
                    elsewhere += ok
                    cases_out.setdefault(f"{bench}/{run}/{which}", {})[q] = ok
                rows.append({"benchmark": bench, "system": RUNS[run], "retrieval": which, "n": len(qrels),
                             "labelled_hits": hits, "misses": misses, "answer_in_other_chunks": elsewhere,
                             "answer_in_top5": hits + elsewhere})
    assert not unchecked, unchecked
    OUT.mkdir(exist_ok=True)
    (OUT / "evidence_recheck.json").write_text(json.dumps(
        {"rows": rows, "misses": cases_out, "not_stated": {" ".join(k): v for k, v in NOT_STATED.items()}},
        indent=1, ensure_ascii=False), encoding="utf-8")
    L = ["# Top-5 evidence misses re-checked against the chunk text", "",
         "| Benchmark | System | Retrieval | Listed evidence in top 5 | Misses | Answer in other top-5 chunks | Answer in top 5 |",
         "|---|---|---|---:|---:|---:|---:|"]
    for r in rows:
        L.append(f"| {r['benchmark']} | {r['system']} | {r['retrieval']} | {r['labelled_hits']}/{r['n']} | {r['misses']} | "
                 f"{r['answer_in_other_chunks']} | {r['answer_in_top5']}/{r['n']} |")
    L += ["", "Cases whose answer is in other top-5 chunks:", ""]
    for k, v in cases_out.items():
        found = [q for q, ok in v.items() if ok]
        if found:
            L.append(f"- {k}: {', '.join(found)}")
    (OUT / "evidence_recheck.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
