"""Is each starting-benchmark gold answer actually in the corpus, and are its qrels on topic?

    python baseline/hs26_analysis_additions/benchmark_audit/audit_gold_evidence.py

For each of the 25 questions, the distinctive facts of the gold answer are
searched (regular expressions, after the same normalisation for both sides:
lowercase, umlauts as ae/oe/ue, markdown links reduced to their text) in

* the shared chunk index (``docs_fixed_norm.pkl``, field ``original_text``), and
* the text of all 4,390 raw HKNews articles (``../raw_corpus.py``).

A question is "in index" if every fact is found in the index, "partly" if some
are, "raw only" if a fact is found only in the raw articles, and "not in corpus"
if none is found anywhere. Open-ended questions without a checkable fact are
marked as such.

The qrels check counts, per question, the chunks labelled relevant (>= 0.5) and
how many of them mention the question's topic at all (a lexical proxy). The
expected actions in ``reliability_labels.json`` are derived from these counts
(``gold_chunks``), so off-topic labels also change what the benchmark expects.
Writes ``results/gold_evidence.{json,md}``. Nothing is modified, no LLM is called.
"""
from __future__ import annotations

import json
import pathlib
import pickle
import re
import sys

_HERE = pathlib.Path(__file__).resolve().parent
REPO = _HERE.parents[2]
sys.path.insert(0, str(REPO / "baseline" / "src"))
sys.path.insert(0, str(_HERE.parent))

from baseline import config  # noqa: E402
from raw_corpus import articles  # noqa: E402

OUT = _HERE / "results"
B0 = REPO / "baseline" / "results" / "agentic"
_UML = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss"})

# question -> distinctive facts of the gold answer (None = open-ended, no single checkable fact)
FACTS = {
    1: {"Kübler as president": r"kuebler.{0,300}praesident|praesident.{0,300}kuebler|kuebler.{0,300}president|president.{0,300}kuebler"},
    2: {"Springman": r"springman", "Dissertori": r"dissertori"},
    3: {"ERC grant + Donner": r"donner.{0,400}erc|erc.{0,400}donner",
        "ERC grant + Ensslin": r"ensslin.{0,400}erc|erc.{0,400}ensslin",
        "ERC grant + Yiwen Chu": r"yiwen chu.{0,400}erc|erc.{0,400}yiwen chu",
        "ERC grant + Sterken": r"sterken.{0,400}erc|erc.{0,400}sterken",
        "ERC grant + Crivelli": r"crivelli.{0,400}erc|erc.{0,400}crivelli"},
    4: {"26 November 2018 landing": r"26\.? november 2018"},
    5: {"Schubert on the cost of flying": r"schubert.{0,300}(fliegen|flug|flight|air travel)|(fliegen|flug|flight|air travel).{0,300}schubert"},
    6: {"e-Sling": r"\be.?sling\b"},
    7: None,
    8: None,
    9: {"alpine plants + lowland species moving up": r"(alpine plant|alpenpflanz).{0,600}(lower|tiefer|lowland|upward|nach oben|hoeher)"},
    10: {"fertiliser production without carbon emissions": r"fertili[sz]\w* without carbon|carbon.free fertili|duenger ohne (co2|kohlenstoff|emission)"},
    11: None,
    12: {"13,500 t CO2 from computing": r"13[ ,.'’]?500 ?(t|tons|tonnen)", "about 40 GWh": r"40 ?gwh"},
    13: {"pseudocereals": r"pseudocereal|pseudogetreide", "molecular plant breeding": r"molecular plant breeding|molekulare pflanzenzuechtung"},
    14: None,
    15: {"Emma Slack": r"emma slack", "IgA antibodies clump the bacteria": r"\biga\b.{0,400}(clump|enchain|verkett|klump)|(clump|enchain|verkett|klump).{0,400}\biga\b"},
    16: {"ETH+ programme": r"eth\+|eth plus|eth-plus", "Open ETH": r"\bopen.?eth\b"},
    17: {"zebra finches / songbirds": r"zebra ?finch|zebrafink|songbird|singvoeg"},
    18: {"Chinese University of Hong Kong": r"chinese university of hong kong", "DGIST": r"daegu|dgist"},
    19: {"quantum electronics since 1988": r"(quantenelektronik|quantum electronics).{0,300}1988|1988.{0,300}(quantenelektronik|quantum electronics)",
         "Quantum Computing Hub": r"quantum computing hub"},
    20: {"~3.5 % more students per year": r"3[.,]5 ?(%|percent|per cent|prozent).{0,300}(student|studierend|doktorand)"
                                           r"|(student|studierend|doktorand).{0,300}3[.,]5 ?(%|percent|per cent|prozent)"},
    21: None,
    22: {"Tibet glacier collapse": r"tibet.{0,400}(glacier|gletscher)|(glacier|gletscher).{0,400}tibet", "Aru Co": r"aru co"},
    23: None,
    24: {"barrier-free ETH": r"barrier.?free|barrierefrei", "Cybathlon": r"cybathlon"},
    25: None,
}

# question -> topic words for the qrels check (lexical proxy for "on topic")
TOPIC = {
    1: r"president|praesident", 2: r"rector|rektor", 3: r"\berc\b|european research council",
    4: r"insight|mars", 5: r"schubert|fly|flug|fliegen", 6: r"sling|airplane|aircraft|flugzeug",
    7: r"alumn|nobel", 8: r"climate|klima", 9: r"alpine|alpen|plant|pflanz",
    10: r"fertili[sz]|duenger|ammoni", 11: r"research|forschung", 12: r"electricity|strom|energy|energie|comput|rechen",
    13: r"pseudocereal|pseudogetreide|quinoa|amaranth|buckwheat|buchweizen", 14: r"cancer|krebs|tumou?r",
    15: r"diarrh|durchfall|salmonell|intestin|darm", 16: r"eth\+|eth plus|\bplus\b",
    17: r"bird|vogel|voegel|song|gesang", 18: r"hong ?kong", 19: r"quantum|quanten",
    20: r"student|studierend", 21: r"stud", 22: r"tibet|glacier|gletscher",
    23: r"fund|financ|budget|finanz", 24: r"disab|behinder|barrier|cybathlon|assistive",
    25: r"competition|wettbewerb|contest|challenge|cybathlon",
}


def norm(text: str) -> str:
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text or "")
    return " ".join(text.lower().translate(_UML).split())


def main() -> int:
    with open(config.PATH_LANG_NORM_PKL, "rb") as fh:
        index = {d.metadata["chunk_id"]: norm(d.metadata["original_text"]) for d in pickle.load(fh)}
    raw = {a["path"]: norm(a["text"]) for a in articles()}
    labels = json.loads((config.PATH_BENCHMARK / "reliability_labels.json").read_text(encoding="utf-8"))
    answers = json.loads((B0 / "answers.json").read_text(encoding="utf-8"))
    verdicts = json.loads((B0 / "evaluation_metrics.json").read_text())["correctness"]["per_query"]

    qrels: dict = {}
    for fp in config.PATH_QRELS_FIXED.glob("*.json"):
        for qid, pl in json.loads(fp.read_text(encoding="utf-8")).items():
            if pl.get("relevance_score", 0) >= 0.5:
                qrels.setdefault(qid, []).append((fp.stem, pl["relevance_score"], pl.get("relevance_reason", "")))

    rows = {}
    for q in range(1, 26):
        qid = str(q)
        facts = {}
        for name, pat in (FACTS[q] or {}).items():
            rx = re.compile(pat)
            in_idx = sorted(c for c, t in index.items() if rx.search(t))
            in_raw = sorted(p for p, t in raw.items() if rx.search(t))
            facts[name] = {"index_chunks": in_idx, "raw_articles": in_raw}
        if FACTS[q] is None:
            status = "open-ended"
        elif all(f["index_chunks"] for f in facts.values()):
            status = "in index"
        elif any(f["index_chunks"] for f in facts.values()):
            status = "partly in index"
        elif any(f["raw_articles"] for f in facts.values()):
            status = "raw only"
        else:
            status = "not in corpus"

        trx = re.compile(TOPIC[q])
        rel = qrels.get(qid, [])
        off = [(c, s, r) for c, s, r in rel if not trx.search(index.get(c, ""))]
        rows[qid] = {
            "question": labels[qid]["question"], "gold_status": status, "facts": facts,
            "expected": labels[qid]["expected_behavior"], "b0_action": answers[qid]["action"],
            "b0_verdict": (verdicts.get(qid) or {}).get("verdict"),
            "qrels_relevant": len(rel), "qrels_off_topic": len(off),
            "off_topic_examples": [{"chunk_id": c, "score": s, "judge_reason": r,
                                    "chunk_start": index.get(c, "")[:200]} for c, s, r in
                                   sorted(off, key=lambda x: -x[1])[:3]],
        }

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "gold_evidence.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")

    lines = ["# Starting benchmark: gold facts in the corpus and qrels on topic", "",
             "Facts found by regular expression in the shared index and in the raw articles. qrels: chunks with "
             "relevance >= 0.5; off topic = the chunk does not mention the question's topic at all (lexical proxy).", "",
             "| Q | Gold facts | Found in index / raw (per fact) | Expected | B0 action | B0 verdict | qrels relevant | off topic |",
             "|---|---|---|---|---|---|---:|---:|"]
    for qid, r in rows.items():
        per_fact = "; ".join(f"{n}: {len({c.rsplit('_fixed_', 1)[0] for c in f['index_chunks']})}/{len(f['raw_articles'])}"
                             for n, f in r["facts"].items()) or "–"
        lines.append(f"| {qid} | {r['gold_status']} | {per_fact} | {r['expected']} | {r['b0_action']} | "
                     f"{r['b0_verdict'] or '–'} | {r['qrels_relevant']} | {r['qrels_off_topic']} |")
    lines += ["", "Index counts are documents (chunk IDs without the chunk number); raw counts are articles.", "",
              "## Off-topic qrels for questions whose gold facts are not in the corpus", ""]
    for qid, r in rows.items():
        if r["gold_status"] in ("not in corpus", "raw only") and r["off_topic_examples"]:
            lines.append(f"**Q{qid}** ({r['question']}): {r['qrels_off_topic']} of {r['qrels_relevant']} relevant chunks off topic.")
            for e in r["off_topic_examples"]:
                lines.append(f"- `{e['chunk_id']}` ({e['score']}): judge “{e['judge_reason']}” – chunk: “{e['chunk_start'][:140]}…”")
            lines.append("")
    (OUT / "gold_evidence.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
