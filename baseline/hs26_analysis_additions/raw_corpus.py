"""Plain text of the raw HKNews articles (``data/HKNews/``).

    python baseline/hs26_analysis_additions/raw_corpus.py "Kübler|Kuebler" --context 200

The first call extracts the text of every article into ``.cache/hknews_text.jsonl``;
later calls read the cache. Run as a script, it prints the articles matching a
case-insensitive regular expression.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "data" / "HKNews"
CACHE = ROOT / ".cache" / "hknews_text.jsonl"


def build_cache() -> None:
    from bs4 import BeautifulSoup

    CACHE.parent.mkdir(parents=True, exist_ok=True)
    with open(CACHE, "w", encoding="utf-8") as out:
        for path in sorted(CORPUS.rglob("*.html")):
            soup = BeautifulSoup(path.read_text(encoding="utf-8", errors="ignore"), "lxml")
            for tag in soup(["script", "style", "noscript"]):
                tag.decompose()
            text = " ".join(soup.get_text(" ").split())
            rel = path.relative_to(CORPUS).as_posix()
            out.write(json.dumps({"path": rel, "title": path.stem.replace("-", " "), "text": text},
                                 ensure_ascii=False) + "\n")


def articles():
    if not CACHE.is_file():
        build_cache()
    with open(CACHE, encoding="utf-8") as fh:
        for line in fh:
            yield json.loads(line)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("pattern")
    ap.add_argument("--context", type=int, default=160)
    ap.add_argument("--max", type=int, default=10)
    args = ap.parse_args()
    rx = re.compile(args.pattern, re.IGNORECASE)
    matched = 0
    for art in articles():
        hits = list(rx.finditer(art["text"]))
        if not hits:
            continue
        matched += 1
        if matched <= args.max:
            print(f"\n== {art['path']}  ({len(hits)} hits)")
            for m in hits[:2]:
                print("   …" + art["text"][max(0, m.start() - args.context):m.end() + args.context] + "…")
    print(f"\n{matched} matching articles")
    return 0


if __name__ == "__main__":
    sys.exit(main())
