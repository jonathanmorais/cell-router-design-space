#!/usr/bin/env python3
"""Recompute the validation-gap counts reported in the paper (RQ4, Table 4).

A design fact is a (dimension, option) pair asserted by at least one source. The
validation gap is the set of design facts asserted ONLY by non-peer-reviewed
(grey-literature) sources, with no peer-reviewed source attesting them. The
script also counts quality-attribute claims by provenance. Reads only the
committed corpus; deterministic.

Usage:
    python scripts/validation_gap.py [corpus.json]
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

    # Map each design fact (dim, option) to the set of source types asserting it.
    fact_types = {}
    for s in sources:
        for dim, opts in s.get("dimensions", {}).items():
            for opt in opts:
                fact_types.setdefault((dim, opt), set()).add(s["type"])

    design_facts_total = len(fact_types)
    facts_with_formal = sum(1 for types in fact_types.values() if "formal" in types)
    facts_grey_only = sorted(
        f"{dim}:{opt}" for (dim, opt), types in fact_types.items() if "formal" not in types
    )

    qa_provenance = Counter()
    qa_direction = Counter()
    for s in sources:
        for c in s.get("qa_claims", []):
            qa_provenance[c["provenance"]] += 1
            qa_direction[c["direction"]] += 1

    result = {
        "design_facts_total": design_facts_total,
        "design_facts_with_peer_reviewed_support": facts_with_formal,
        "design_facts_grey_only": len(facts_grey_only),
        "design_facts_grey_only_list": facts_grey_only,
        "qa_claims_total": sum(qa_provenance.values()),
        "qa_claims_by_provenance": dict(sorted(qa_provenance.items())),
        "qa_claims_by_direction": dict(sorted(qa_direction.items())),
    }
    assert result["design_facts_with_peer_reviewed_support"] + result["design_facts_grey_only"] == design_facts_total
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
