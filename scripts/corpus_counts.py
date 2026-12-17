#!/usr/bin/env python3
"""Recompute the corpus-composition counts reported in the paper.

Reads the committed seed corpus and prints, as one JSON object on stdout, the
number of sources, the split between formal (peer-reviewed) and grey literature,
the grey-literature tier distribution, and the peer-reviewed count. No clock or
network is read, so the output is a deterministic function of the committed
input.

Usage:
    python scripts/corpus_counts.py [corpus.json]
"""
import json
import sys
from collections import Counter

ROOT = __file__.rsplit("/scripts/", 1)[0]
DEF_CORPUS = f"{ROOT}/data/extraction/corpus.json"


def main(argv):
    corpus_path = argv[0] if argv else DEF_CORPUS
    corpus = json.load(open(corpus_path, encoding="utf-8"))
    sources = corpus["sources"]

    by_type = Counter(s["type"] for s in sources)
    by_tier = Counter(str(s["tier"]) for s in sources)
    peer_reviewed = sum(1 for s in sources if s["peer_reviewed"])

    result = {
        "sources_total": len(sources),
        "formal": by_type.get("formal", 0),
        "grey": by_type.get("grey", 0),
        "peer_reviewed": peer_reviewed,
        "by_tier": dict(sorted(by_tier.items())),
    }
    # Internal consistency: the two literature types partition the corpus.
    assert result["formal"] + result["grey"] == result["sources_total"]
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
