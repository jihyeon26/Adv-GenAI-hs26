"""How much of the raw HKNews corpus is in the shared chunk index?

    python baseline/hs26_analysis_additions/index_coverage/measure_index_coverage.py

Compares every raw article (text extracted from ``data/HKNews`` by
``../raw_corpus.py``) with the chunks of the shared index (``docs_fixed_norm.pkl``,
field ``original_text``). An article is matched to its chunks by file name, year and
month (same language first). Text coverage is the share of 40-character
shingles of the raw article (letters and digits only, umlauts as ae/oe/ue,
markdown links reduced to their text) that occur in the article's chunks.

It also splits each indexed article at its first section heading (h2/h3, after
removing the tags the original ``step_1_hybrid.py`` strips) and measures the
coverage of the text before and after it, and counts absent articles per
collection and year. The original notebook's en/de language filter is not the
cause: it removed 13 of 7,544 chunks (``Step_1_Full_corpus_Baseline_Setup.ipynb``,
cell 11).

The raw extraction keeps some text the original pipeline may have dropped on
purpose (bylines, captions), so coverage is approximate; absent articles are
not. Writes ``results/index_coverage.{json,md}``. Nothing is modified.
"""
from __future__ import annotations

import json
import pathlib
import pickle
import re
import statistics
import sys
from collections import Counter, defaultdict

_HERE = pathlib.Path(__file__).resolve().parent
REPO = _HERE.parents[2]
_SRC = REPO / "baseline" / "src"
sys.path.insert(0, str(_SRC))
sys.path.insert(0, str(_HERE.parent))

from bs4 import BeautifulSoup  # noqa: E402

from baseline import config  # noqa: E402
from raw_corpus import articles  # noqa: E402

OUT = _HERE / "results"
RAW_ROOT = REPO / "data" / "HKNews"
_UML = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss"})
SHINGLE = 40


def norm(text: str) -> str:
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return re.sub(r"[^a-z0-9]", "", text.lower().translate(_UML))


def coverage(text: str, body: str):
    raw = norm(text)
    if len(raw) < 2 * SHINGLE:
        return None
    sh = [raw[i:i + SHINGLE] for i in range(0, len(raw) - SHINGLE, SHINGLE)]
    return sum(s in body for s in sh) / len(sh)


def split_at_first_heading(path: pathlib.Path):
    soup = BeautifulSoup(path.read_text(encoding="utf-8", errors="ignore"), "lxml")
    for t in soup(["script", "style", "header", "footer", "nav", "aside", "img", "figure"]):
        t.decompose()
    h = (soup.body or soup).find(["h2", "h3"])
    if h is None:
        return None
    before = " ".join(x for x in reversed(list(h.find_all_previous(string=True))) if x.strip())
    after = " ".join(x for x in h.find_all_next(string=True) if x.strip())
    return before, after


def main() -> int:
    with open(config.PATH_LANG_NORM_PKL, "rb") as fh:
        docs = pickle.load(fh)
    chunks = defaultdict(lambda: defaultdict(list))  # key -> language -> chunk bodies
    for d in docs:
        m = d.metadata
        t = m["original_text"]
        body = t.split(":", 1)[1] if ":" in t else t  # drop the "title: " prefix
        chunks[(m["filename"], str(m["year"]), str(int(m["month"])))][m["language"]].append(norm(body))

    per_article, by_coll, absent_examples = [], defaultdict(Counter), []
    by_year = defaultdict(lambda: defaultdict(Counter))
    for a in articles():
        coll, year, month, fname = a["path"].split("/")
        lang = coll[:2]
        key = (fname, year, str(int(month)))
        by_coll[coll]["total"] += 1
        by_year[coll][year]["total"] += 1
        if key not in chunks:
            by_coll[coll]["absent"] += 1
            by_year[coll][year]["absent"] += 1
            if len(absent_examples) < 15:
                absent_examples.append(a["path"])
            continue
        langs = chunks[key]
        body = "".join(langs.get(lang) or next(iter(langs.values())))
        raw = norm(a["text"])
        sh = [raw[i:i + SHINGLE] for i in range(0, max(len(raw) - SHINGLE, 1), SHINGLE)]
        cov = sum(s in body for s in sh) / len(sh) if sh else 1.0
        by_coll[coll]["present"] += 1
        entry = {"path": a["path"], "coverage": round(cov, 3)}
        split = split_at_first_heading(RAW_ROOT / a["path"])
        if split:
            entry["before_heading"], entry["after_heading"] = (coverage(split[0], body), coverage(split[1], body))
        per_article.append(entry)

    covs = [x["coverage"] for x in per_article]
    total = sum(c["total"] for c in by_coll.values())
    absent = sum(c["absent"] for c in by_coll.values())
    summary = {
        "raw_articles": total, "absent_from_index": absent, "present": len(covs),
        "coverage_median": round(statistics.median(covs), 3), "coverage_mean": round(statistics.mean(covs), 3),
        "present_below_50pct": sum(c < 0.5 for c in covs), "present_below_25pct": sum(c < 0.25 for c in covs),
        "by_collection": {k: dict(v) for k, v in sorted(by_coll.items())},
        "index_chunks": len(docs), "index_doc_ids": len({d.metadata["doc_id"] for d in docs}),
    }
    pre = [x["before_heading"] for x in per_article if x.get("before_heading") is not None]
    post = [x["after_heading"] for x in per_article if x.get("after_heading") is not None]
    summary["before_first_heading_median"] = round(statistics.median(pre), 3)
    summary["after_first_heading_median"] = round(statistics.median(post), 3)
    summary["articles_split_at_heading"] = len(post)
    summary["absent_by_collection_year"] = {c: {y: f"{v['absent']}/{v['total']}" for y, v in sorted(ys.items())}
                                            for c, ys in sorted(by_year.items())}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "index_coverage.json").write_text(json.dumps(
        {"summary": summary, "absent_examples": absent_examples,
         "lowest_coverage": sorted(per_article, key=lambda x: x["coverage"])[:30]}, indent=2), encoding="utf-8")
    lines = ["# Coverage of the raw HKNews corpus by the shared chunk index", "",
             f"Index: {summary['index_chunks']} chunks from {summary['index_doc_ids']} documents.", "",
             "| Collection | Raw articles | In index | Absent |", "|---|---:|---:|---:|"]
    for k, v in summary["by_collection"].items():
        lines.append(f"| {k} | {v['total']} | {v.get('present', 0)} | {v.get('absent', 0)} |")
    lines += [f"| **Total** | **{total}** | **{len(covs)}** | **{absent}** |", "",
              f"Text coverage of indexed articles (share of raw text found in their chunks): median "
              f"{summary['coverage_median']:.2f}, mean {summary['coverage_mean']:.2f}; "
              f"{summary['present_below_50pct']} articles below 50 %, {summary['present_below_25pct']} below 25 %."]
    lines += ["", f"Text before an article's first section heading is almost never indexed: coverage median "
              f"{summary['before_first_heading_median']:.2f} before vs. {summary['after_first_heading_median']:.2f} after "
              f"the heading ({summary['articles_split_at_heading']} indexed articles with a heading).", "",
              "Absent articles per collection and year:", "",
              "| Collection | " + " | ".join(str(y) for y in range(2013, 2025)) + " |",
              "|---|" + "---:|" * 12]
    for c, ys in summary["absent_by_collection_year"].items():
        lines.append(f"| {c} | " + " | ".join(ys.get(str(y), "–") for y in range(2013, 2025)) + " |")
    (OUT / "index_coverage.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
