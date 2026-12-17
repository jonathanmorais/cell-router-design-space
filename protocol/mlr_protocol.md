# Multivocal Literature Review Protocol
## The Cell Router as an Architectural Element: A Design-Space Analysis of Request Routing in Cell-Based Architectures

**Protocol version:** 0.1 (draft)
**Date:** 2026-12-17
**Target venue:** arXiv cs.SE (+ possible cross-list cs.DC); full-paper submission to an SE venue (e.g., ECSA, ICSA, or *Journal of Systems and Software* / *Information and Software Technology*)
**Methodological anchor:** Garousi, V., Felderer, M., & Mäntylä, M. V. (2019). *Guidelines for including grey literature and conducting multivocal literature reviews in software engineering.* Information and Software Technology, 106, 101–121. DOI: 10.1016/j.infsof.2018.09.006 (preprint: arXiv:1707.02553).

> **Status note.** This is a *protocol* (the plan), written and frozen *before* the main search, in the spirit of SLR/MLR pre-registration. Record every deviation from this protocol in §10 (Deviations Log) with date and rationale.

---

## 1. Motivation — Why an MLR (and not a plain SLR)?

Garousi et al. (2019) give seven questions to decide whether grey literature (GL) should be included. An MLR is justified when one or more are "yes". For this topic:

| # | Garousi decision question | Answer | Evidence / rationale |
|---|---------------------------|--------|----------------------|
| 1 | Is the subject "complex" and not solvable with formal literature alone? | **Yes** | Peer-reviewed treatment of the cell router specifically is effectively absent (see §2 of the lit-scan). |
| 2 | Is there a lack of volume/quality of evidence in the formal literature? | **Yes** | No academic paper treats the router as a pattern or analyzes the isolation vs. shared-fate trade-off. |
| 3 | Is contextual / big-picture information important? | **Yes** | The design rationale lives in cloud-provider guidance and operational post-mortems. |
| 4 | Is the goal to corroborate scientific outcomes with practical experience? | **Partly** | We systematize practice into an analyzable design space. |
| 5 | Is the goal to challenge/falsify assumptions across academia/practice? | **Yes** | Dominant practitioner prescription (hash + modular arithmetic) is stated as "the" method; we test where it breaks. |
| 6 | Would a synthesis benefit both communities? | **Yes** | Practitioners get a decision model; researchers get a taxonomy + research agenda. |
| 7 | Is there a large volume of practitioner sources (high interest)? | **Yes** | AWS Well-Architected, AWS Builders' Library, InfoQ, USENIX SREcon, and many engineering blogs. |

**Decision:** MLR is warranted. The knowledge relevant to the research questions resides predominantly in grey literature; a formal-literature-only SLR would systematically miss the object of study.

---

## 2. Goal and Research Questions

**Goal (GQM template).**
Analyze *request-routing mechanisms in cell-based architectures*
for the purpose of *characterizing and evaluating their design space*
with respect to *their effect on quality attributes, especially blast-radius containment vs. mapping consistency/availability*
from the viewpoint of *software architects and reliability engineers*
in the context of *large-scale, multi-tenant cloud systems.*

**Research questions.**

- **RQ1 (descriptive / taxonomy).** What design decisions characterize the cell router, and what options exist for each?
- **RQ2 (analytical).** How does each design choice affect the relevant quality attributes — and specifically, where does the conflict between blast-radius containment and mapping consistency/availability arise?
- **RQ3 (prescriptive).** What decision model guides the selection of a routing configuration given the dominant quality drivers and operational constraints?
- **RQ4 (research agenda — MLR-specific).** What claims in the grey literature are unvalidated by peer-reviewed evidence, and what open problems does this reveal?

> RQ4 is standard good practice in an MLR: the review's own by-product is a map of what practice asserts but research has not tested.

---

## 3. Search Strategy

### 3.1 Two streams

**Formal literature (FL).**
- Databases: Scopus, IEEE Xplore, ACM Digital Library, Web of Science, DBLP, arXiv (cs.SE, cs.DC).
- Record each database's hit count and date of search.

**Grey literature (GL).**
- General web search engine: Google (primary). Use a clean/incognito session; log the date and locale; capture the first *N* pages until the stopping criterion (§3.4) is met.
- Targeted sources (purposive, "known-authoritative" seeds):
  - AWS Well-Architected — *Reducing the Scope of Impact with Cell-Based Architecture*; AWS Builders' Library; AWS Solutions guidance.
  - Vendor/engineering blogs: Slack, DoorDash, Shopify, Uber, Roblox, Netflix, Facebook/Meta, Azure/Google Cloud architecture centers.
  - Practitioner outlets: InfoQ, The Morning Paper, USENIX SREcon talks/abstracts, QCon.
  - Standards/reference: WSO2 Cell-Based Reference Architecture.
  - Code & configuration: GitHub repositories implementing cell routing (as 3rd-tier artifacts / existence proofs).

### 3.2 Search strings (seed set — refine during a calibration run)

Core concept block × role block:

```
("cell-based architecture" OR "cell based architecture" OR "cellular architecture"
   OR "cells architecture" OR bulkhead)
AND ("cell router" OR "cell routing" OR "routing layer" OR "request routing"
   OR "partition mapping" OR "shuffle sharding")
AND ("blast radius" OR "fault isolation" OR "failure isolation"
   OR "scope of impact" OR "single point of failure" OR "shared fate")
```

- Adapt syntax per database (field tags, wildcards). Keep a per-source string log.
- For Google GL search, run simplified variants (search engines do not honor long boolean strings well), e.g. `cell-based architecture cell router blast radius`, `cell router partition mapping tenant`, `cell routing single point of failure`.

### 3.3 Supplementary search

- **Backward snowballing:** references of included FL + links cited by included GL.
- **Forward snowballing:** Google Scholar "cited by" on key FL/seed sources.
- **Author/outlet tracking:** follow prolific practitioner authors and the AWS/Slack/DoorDash tags.

### 3.4 Stopping criteria for grey literature

Stop collecting GL when **any** holds (Garousi effort/evidence-bounded stopping):
1. **Theoretical saturation:** new sources add no new design dimension, option, or quality-attribute claim across one full extra results page.
2. **Effort bound:** top 100 Google results per primary query screened.
3. **Evidence exhaustion:** the same canonical sources (AWS pages, the same few blogs) recur.

Record which criterion triggered the stop, per query.

---

## 4. Source Selection — Inclusion / Exclusion Criteria

Apply to title/snippet first, then full text. Two reviewers where feasible; log disagreements and resolution (if solo, do a second pass after ≥48h and report self-agreement).

**Inclusion (IC).**
- IC1: Source discusses request routing / request distribution in a cell-based (or explicitly equivalent bulkhead/cellular) architecture.
- IC2: Source describes a design decision, mechanism, trade-off, failure mode, or operational practice of the routing layer.
- IC3: Any source type — FL or GL (tiered per §5).
- IC4: Language: English (and/or Portuguese; declare the set).

**Exclusion (EC).**
- EC1: "Cellular" in the unrelated sense (telecom/mobile core networks, e.g., SoftCell), or biological/other-domain "cell".
- EC2: Mentions cells only in passing, with nothing on the routing layer.
- EC3: Pure marketing with no technical/design content.
- EC4: Duplicate / superseded version of the same source (keep the most complete/recent; log the merge).
- EC5: Inaccessible full text after reasonable effort.

Produce a **PRISMA-style flow** (identified → screened → eligible → included) covering *both* streams, with separate counts for FL and GL.

---

## 5. Grey-Literature Quality Assessment

Classify every GL source into a tier (Garousi GL spectrum) and score it with the checklist below (adapted from Garousi's GL quality criteria / AACODS). Flag — never silently drop — low-scoring sources; weight the synthesis by tier and score.

**GL tiers.**
- **1st tier (higher control):** books, magazines, government/standards reports, white papers (e.g., AWS Well-Architected whitepaper).
- **2nd tier (moderate):** annual reports, news, recorded conference talks (USENIX SREcon, QCon), vendor documentation pages, Q&A sites, wiki articles.
- **3rd tier (lower control):** blog posts, forum threads, tweets, GitHub READMEs/code.

**Quality checklist (score each 0 / 0.5 / 1).**

| Dimension | Question |
|-----------|----------|
| **Authority** | Is the producing organization/author reputable and identifiable? Do they have relevant operational experience (e.g., runs cells in production)? |
| **Methodology** | Is the source's claim backed by stated reasoning, data, incident evidence, or just assertion? |
| **Objectivity** | Is it balanced, or vendor-promotional? Are limitations acknowledged? |
| **Date** | Is it dated and sufficiently current (cell-based practice evolves)? |
| **Novelty / position** | Does it add a distinct dimension/option/claim, or echo a canonical source? |
| **Impact / outlet** | Is it cited, referenced, or widely linked by other practitioners? |
| **Corroboration** | Is the claim independently supported by ≥1 other source (FL or GL)? |

Sources below a pre-set threshold (e.g., mean < 0.5) are retained only as *existence proofs*, not as evidence for a quality-attribute claim.

---

## 6. Data Extraction

One extraction record per included source. Store as a structured table (CSV/spreadsheet). Fields:

**6.1 Provenance**
- ID, citation, URL, source type (FL / GL tier), author/org, date, quality score (§5).

**6.2 Design-space coding (feeds RQ1 — the taxonomy).**
Tag the source against the a-priori dimension scheme (refine inductively; log new dimensions):

| Dim | Decision | Example coded values |
|-----|----------|----------------------|
| D1 | Where routing logic lives | client-side SDK · DNS · dedicated gateway/tier · service mesh · edge/CDN |
| D2 | Mapping strategy | hash of partition key · explicit lookup table · range-based · geographic · tenant-attribute |
| D3 | Where placement state lives | stateless derivation · replicated map · centralized lookup service |
| D4 | Routable-unit granularity | per-tenant · per-partition · per-session · per-request |
| D5 | Router failure behavior | fail static · fail to central lookup · fail closed |
| D6 | Rebalance / migration mechanism | direct cutover · drain + cutover · dual-write/dual-read |

**6.3 Quality-attribute claims (feeds RQ2).**
For each source, extract any stated or implied effect of a design choice on:
QA1 blast-radius containment · QA2 router availability · QA3 added latency · QA4 mapping consistency · QA5 evolvability/operability · QA6 operational cost/complexity · QA7 observability/debuggability.
Record: the claim, the direction (+/−), the design choice it attaches to, and whether it is **author-acknowledged** (with locator: quote/section) or **reader-inferred**.

**6.4 Evidence basis (feeds RQ4).**
- Is the claim backed by: production data · incident/post-mortem · benchmark · reasoning only · assertion only?
- FL corroboration: is there any peer-reviewed support? (Yes/No/Partial).

---

## 7. Data Synthesis

Three synthesis products, mapped to the RQs:

**7.1 Taxonomy (RQ1).** Thematic synthesis of D1–D6 and their options, consolidated from the extraction coding. Report dimension frequency across sources and note dimensions mentioned by practice but absent from FL.

**7.2 Design-space × quality-attribute mapping (RQ2).**
- Build the dimensions × QA matrix. Each cell summarizes the net effect, with the supporting source IDs and their tier/quality.
- Make each QA falsifiable via **quality-attribute scenarios (ATAM-style)**: `source → stimulus → environment → response → response measure`. Example (QA1): *"One cell is 100% down; 1/N of traffic reaches the router; expected response: 0% impact on the other N−1 cells; measure: fraction of tenants affected."*
- Surface the central tension explicitly: configurations optimal for QA4 (mapping consistency, e.g., centralized gateway) tend to degrade QA1 (isolation) — the "router as shared-fate component".

**7.3 Decision model (RQ3).** Derive guidance mapping dominant quality drivers + constraints → recommended region of the design space, including explicit mitigations (e.g., fail-static to preserve QA1 when a lookup tier is required for QA4).

**7.4 Research agenda (RQ4).** Tabulate practitioner claims lacking FL validation → open research problems.

---

## 8. Threats to Validity

Report under the standard SE headings, instantiated for an MLR:
- **Construct validity:** term ambiguity ("cell", "cellular", "router"); mitigated by EC1 and the concept block.
- **Internal validity:** GL bias (vendor promotion), author expertise variance; mitigated by §5 quality weighting and corroboration.
- **External validity:** findings skew toward hyperscaler (esp. AWS) context; state this limit on generalizability.
- **Conclusion validity:** solo-reviewer bias; mitigated by dual screening where possible, self-agreement check, and the frozen protocol.
- **Reliability / replicability:** all strings, dates, counts, and the extraction sheet are published as a replication package.

---

## 9. Reporting & Deliverables

- PRISMA-style flow diagram (FL + GL).
- Taxonomy figure (D1–D6).
- Design-space × QA matrix + ATAM scenario set.
- Decision model (flow/table).
- Research-agenda table (RQ4).
- Replication package: search log, inclusion decisions, extraction sheet, quality scores.
- AI-assistance disclosure statement.

---

## 10. Deviations Log

| Date | Protocol section | Deviation | Rationale |
|------|------------------|-----------|-----------|
| | | | |

---

## 11. Timeline / Roles (fill in)

| Phase | Owner | Target date |
|-------|-------|-------------|
| Protocol freeze | | |
| Calibration search (string tuning on ~20 sources) | | |
| Main search (FL + GL) | | |
| Screening | | |
| Extraction | | |
| Synthesis | | |
| Draft | | |

---

### Key references (methodology)
- Garousi, Felderer & Mäntylä (2019), *Information and Software Technology* 106:101–121. DOI 10.1016/j.infsof.2018.09.006.
- Kitchenham & Charters (2007), *Guidelines for performing SLRs in SE* (baseline MLR builds on).
- Kazman, Klein & Clements (2000), *ATAM: Method for Architecture Evaluation* (CMU/SEI-2000-TR-004) — QA scenarios.
- Page et al. (2021), *PRISMA 2020 statement* — flow/reporting.
