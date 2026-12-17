# Search strategy — cell-router design-space MLR (targeted / seed search)

This review follows the multivocal-literature-review (MLR) guidelines of Garousi,
Felderer & Mäntylä (2019). The search has two streams: formal (peer-reviewed)
literature and grey literature. The run recorded here is a **targeted, single-
reviewer seed search**, not an exhaustive dual-screened systematic search; it is
the honest equivalent of the "Search 2" stream in the companion observability
survey. Its scope and limits are stated in the paper's Method and Threats
sections. The protocol that governs the full search is in
`protocol/mlr_protocol.md`.

## Concept blocks

```
A (architecture): "cell-based architecture" OR "cellular architecture"
                  OR "cells architecture" OR bulkhead OR "deployment stamp"
B (router):       "cell router" OR "cell routing" OR "routing layer"
                  OR "request routing" OR "partition mapping" OR "shuffle sharding"
C (property):     "blast radius" OR "fault isolation" OR "failure isolation"
                  OR "scope of impact" OR "single point of failure" OR "shared fate"
```

## Formal-literature stream

- **Engines:** arXiv (cs.SE, cs.DC), Semantic Scholar, Google Scholar, DBLP.
- **Window:** 2010–2026.
- **Result:** the formal literature on the *cell router specifically* is sparse.
  Three peer-reviewed sources entered the corpus, none of which analyses the
  routing layer as a first-class design problem: a systems paper on cellular
  control planes (Physalia), a 2025 scientific-book chapter on cell-based
  architecture in general, and a journal article on failure-isolation boundaries
  at large scale. This sparsity is the primary justification for an MLR
  (Garousi criterion: relevant knowledge resides in grey literature).

## Grey-literature stream

- **General engine:** Google web search, clean session, 2026-12.
- **Targeted seeds (purposive, known-authoritative):** AWS Well-Architected
  "Reducing the Scope of Impact with Cell-Based Architecture" and its "Cell
  routing" page; AWS Builders' Library (shuffle sharding, static stability);
  Microsoft Azure "Deployment Stamps"; WSO2 Cell-Based Reference Architecture;
  engineering blogs (Slack, Roblox, DoorDash); practitioner outlets (InfoQ);
  recorded talks (USENIX SREcon); vendor whitepapers (Okta).
- **Exclusion of off-topic "cellular":** records using "cell"/"cellular" in the
  telecom, battery or biological sense were removed (criterion EC1 in the
  protocol).

## Stopping criterion

Collection stopped on theoretical saturation for the design dimensions: after the
seed set, additional grey-literature results restated the same routing locus,
mapping, placement-state, failure and rebalance options already recorded, adding
no new dimension or option.

## Provenance

Each source in `../../extraction/corpus.json` was retrieved and checked against
its original page before coding. Three pages (DoorDash, the Okta whitepaper, and
one Roblox section) were reachable only through search excerpts; claims based on
them are marked `reader-inferred` or kept narrow.
