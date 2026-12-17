#!/usr/bin/env python3
"""Recompute the design-space coverage counts reported in the paper (Table 1).

For each design dimension D1-D6, prints the number of corpus sources that address
it and the frequency of each option, as one JSON object on stdout. Reads only the
committed corpus; the output is a deterministic function of that input.

Usage:
    python scripts/dimension_coverage.py [corpus.json]
"""
import json
import sys
from collections import Counter

ROOT = __file__.rsplit("/scripts/", 1)[0]
DEF_CORPUS = f"{ROOT}/data/extraction/corpus.json"

DIMS = ["D1", "D2", "D3", "D4", "D5", "D6"]


def main(argv):
    corpus_path = argv[0] if argv else DEF_CORPUS
    corpus = json.load(open(corpus_path, encoding="utf-8"))
    sources = corpus["sources"]

    # Controlled vocabulary per dimension (keys like "D1_routing_locus").
    vocab = {}
    for key, opts in corpus.get("dimension_vocabulary", {}).items():
        vocab[key.split("_", 1)[0]] = list(opts)

    coverage = {}
    for d in DIMS:
        sources_addressing = [s for s in sources if d in s.get("dimensions", {})]
        # Start every vocabulary option at 0 so unobserved options are explicit,
        # computed zeros (not prose), and traceable.
        option_freq = Counter({opt: 0 for opt in vocab.get(d, [])})
        for s in sources_addressing:
            for opt in s["dimensions"][d]:
                option_freq[opt] += 1
        coverage[d] = {
            "sources_addressing": len(sources_addressing),
            "option_frequency": dict(sorted(option_freq.items(), key=lambda kv: (-kv[1], kv[0]))),
        }

    result = {"coverage": coverage}
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
