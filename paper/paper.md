# The Cell Router as an Architectural Element: A Design-Space Analysis of Request Routing in Cell-Based Architectures

*Draft v0.1, 2026-12-17. Internal draft; not submitted.*

**Abstract.** Cell-based architectures split a workload into independent copies, called cells, so that a failure, a bad deployment or an overload is bounded to one cell. A thin *router* sends each request to the cell that owns it. The router is the one component every request crosses and the one component shared by all cells, so it is the natural place for the isolation the pattern promises to break: provider guidance itself states that the routing layer "cannot follow the same compartmentalization strategy" as the cells. That tension is well known to practitioners but has not been studied as an architectural problem. The knowledge about how to build the router lives almost entirely in engineering blogs, provider guidance and conference talks, not in peer-reviewed work. This paper treats the cell router as a first-class architectural element and asks four questions: what design decisions define it (RQ1), how those decisions affect quality attributes and where the conflict between blast-radius containment and mapping consistency arises (RQ2), how to choose a configuration (RQ3), and which practitioner claims lack peer-reviewed validation (RQ4). We follow the multivocal-literature-review (MLR) method, which brings grey literature into a review alongside academic work, and we analyse the result with a design-space catalogue and quality-attribute scenarios in the style of architecture-evaluation methods. From a targeted seed corpus of 17 sources, of which 14 are grey literature and only 3 are peer-reviewed, we derive a taxonomy of six routing design dimensions, a mapping of each design choice to seven quality attributes, and a decision model. We find that 15 of the 17 distinct design facts we record are attested only by grey literature, and that the dominant prescription — a stateless hash of the partition key — optimises mapping consistency at the cost of the flexibility that large, uneven tenants demand. We do not claim to discover the router's shared-fate problem; we organise the scattered knowledge about it into a form that can be reasoned about and built on.

**Keywords:** cell-based architecture, cellular architecture, request routing, cell router, blast radius, fault isolation, shuffle sharding, partition key, quality attributes, multivocal literature review, software architecture

**Data and code:** the review corpus, the coding, and the scripts that recompute every empirical number this paper reports from its own review are openly available at https://github.com/jonathanmorais/cell-router-design-space

---

## Introduction

Modern online services are expected to stay available through hardware faults, bad deployments and overloads. A long line of engineering practice addresses this by limiting the *scope of impact* of a failure instead of trying to prevent every failure [@aws-cell; @shuffle]. The *cell-based architecture* is the most complete expression of that idea: a workload is divided into multiple isolated instances, called *cells*, each independent and serving a subset of requests. If a workload uses 10 cells and one fails, 90% of requests are unaffected [@aws-cell].

Every cell-based system has one component that sits in front of the cells: the *cell router*. It presents a single endpoint to clients and sends each request to the cell that owns its *partition key*, such as a customer or account id [@aws-cell]. The router is described everywhere as the component that must be kept "as thin as possible" [@aws-cell; @infoq-adopt]. The reason is structural. The cells are compartments; the router is not. It is the one element every request crosses and the one element shared by all cells, so it is where the isolation the pattern promises is most at risk. Provider guidance states this directly: "the router layer is a shared component between cells, and therefore cannot follow the same compartmentalization strategy as with cells" [@aws-cell-routing]. A router that fails, or that routes to the wrong cell, converts a per-cell problem into a fleet-wide one.

This tension — the component that enables isolation is itself the one that cannot be isolated — is understood by the engineers who run these systems. What is missing is any consolidated, analysable account of how to resolve it. The design knowledge is spread across provider whitepapers, architecture-center pages, engineering blogs and conference talks, each describing one company's choices. Our search (Section 3) found only three peer-reviewed sources that touch cell routing at all, and none that treats it as a design problem in its own right. As a result there is no taxonomy of the choices a router designer faces, no account of how those choices trade off against each other, and no guidance for making them beyond "keep it thin."

This paper fills that gap. We treat the cell router as a first-class architectural element and study its *design space*: the decisions a designer must make, the options for each, and how the options affect the system's quality attributes.

### Research Questions

- **RQ1 (taxonomy).** What design decisions characterise the cell router, and what options exist for each?
- **RQ2 (analysis).** How does each design choice affect the relevant quality attributes, and specifically where does the conflict between blast-radius containment and mapping consistency or availability arise?
- **RQ3 (decision model).** How should a designer choose a routing configuration given the dominant quality drivers and operational constraints?
- **RQ4 (research agenda).** Which claims in the grey literature about cell routing lack peer-reviewed validation, and what open problems does that reveal?

### Contributions

1. A taxonomy of six design dimensions for the cell router, with the options observed across industry (Table 1), derived from a multivocal literature review.
2. A mapping of each design choice to seven quality attributes, expressed as quality-attribute scenarios, that locates the blast-radius-versus-consistency conflict in concrete design terms (Tables 2 and 3).
3. A decision model that selects a region of the design space from a system's dominant quality drivers (Fig. 1).
4. A research agenda: the set of routing design facts that practice asserts but peer-reviewed work has not examined (Table 4).

We are explicit about what is *not* a contribution. The shared-fate nature of the router is stated by AWS itself [@aws-cell-routing]; we do not claim to discover it. Our contribution is to turn scattered, informal, and largely unvalidated practitioner knowledge into a taxonomy, a trade-off analysis and a decision model that can be checked, criticised and built on.

### Method and Paper Organisation

The knowledge we review is mostly grey literature, so a review that excluded it would miss its subject. We therefore follow the multivocal-literature-review (MLR) guidelines [@garousi-mlr] and analyse the result with a design-space catalogue and quality-attribute scenarios adapted from architecture-evaluation practice [@atam]. Section 2 gives background and related work; Section 3 describes the method; Section 4 answers RQ1; Section 5 answers RQ2; Section 6 answers RQ3; Section 7 answers RQ4 and discusses implications; Section 8 states the threats to validity; Section 9 concludes.

## Background and Related Work

**Cell-based architecture.** A cell is a complete, independent copy of a workload that serves a subset of requests [@aws-cell]. Microsoft documents the same pattern as *Deployment Stamps* [@azure-stamps]. The pattern descends from the *bulkhead* principle of isolating resource pools, and is often combined with *shuffle sharding*, in which each customer is assigned a pseudo-random combination of workers rather than one fixed cell: with eight workers and two per customer there are 28 shuffle shards, so the impact of a problem falls to a small fraction of customers [@shuffle]. Large operators have adopted cells: Slack made each availability zone a cell [@slack-cells], Roblox built cells as "blast walls" inside its data centres [@roblox-cells], GitLab is building cells to scale GitLab.com [@gitlab-topo], and Okta runs tenant cells [@okta-wp]. The academic footprint is small: Physalia is a cellular control plane for Amazon EBS [@physalia], a 2025 book chapter treats cell-based architecture in general [@seremet2025], and a journal article surveys failure-isolation boundaries [@katoch-ijasis]. None of these studies the router.

**The router.** Provider guidance describes the router as a thin layer that maps a partition key to a cell [@aws-cell; @aws-cell-routing] and lists concrete realisations — DNS (Route 53), an API gateway, or edge functions [@aws-cell-routing]. GitLab routes through a central *Topology Service* that holds the list of cells and classifies each request [@gitlab-topo]; Azure warns that "a centralized traffic routing service can be a complex component to design" [@azure-stamps]; and practitioner guidance recommends storing the cell mapping where "the control plane can fail without affecting routing" [@infoq-adopt]. These are exactly the design choices we systematise.

**Software architecture evaluation.** Our analytical frame is standard in software engineering. We describe the router as a *design space* of decisions and options, and we make the effect of each option on a quality attribute concrete through *quality-attribute scenarios* — a source, a stimulus, a response and a response measure — as used in architecture-evaluation methods such as ATAM [@atam], against a quality-attribute vocabulary consistent with ISO/IEC 25010 [@iso25010].

**Positioning.** To our knowledge this is the first study to treat the cell router as a first-class architectural element, to catalogue its design space, and to analyse the blast-radius-versus-consistency trade-off that practice describes but has not examined systematically.

## Research Method

We follow the MLR guidelines of Garousi, Felderer & Mäntylä (2019) [@garousi-mlr], which extend systematic-review practice to include grey literature. The full protocol is in the repository (`protocol/mlr_protocol.md`); this section summarises it and states the limits of the run reported here.

**Why an MLR.** The guidelines give seven questions for deciding whether to include grey literature; an MLR is warranted when one or more are answered yes [@garousi-mlr]. For cell routing, several are: the peer-reviewed evidence is scarce, the contextual design knowledge is important, and there is a large volume of practitioner material. The decisive point is that the relevant knowledge resides in grey literature, which is the condition the guidelines name for an MLR.

**Search.** The search has a formal-literature stream (arXiv cs.SE and cs.DC, Semantic Scholar, Google Scholar, DBLP) and a grey-literature stream (Google web search plus purposive seeds: AWS Well-Architected and Builders' Library, Azure Architecture Center, WSO2, and engineering blogs and talks from Slack, Roblox, DoorDash, InfoQ, USENIX SREcon and Okta), over the window 2010–2026. Records using "cell" or "cellular" in the telecom, battery or biological sense were excluded. The search reported here is **targeted and single-reviewer**: a seed search that stops at saturation of the design dimensions, not an exhaustive dual-screened systematic search. Section 8 returns to this limit.

**Corpus.** The search yielded a seed corpus of 17 sources. Of these, 14 are grey literature and 3 are peer-reviewed. By the Garousi grey-literature tiers, 3 are tier 1 (standards and white papers), 8 are tier 2 (vendor documentation, recorded talks, practitioner outlets) and 3 are tier 3 (blogs), with 3 peer-reviewed. Each source was retrieved and checked against its original page before coding. Three pages were reachable only through search excerpts; claims from them are kept narrow or marked as inferred.

**Coding and synthesis.** Each source was coded with a fixed form (`data/extraction/EXTRACTION_FORM.md`) against the six design dimensions and seven quality attributes defined below, recording only what the source states. We then synthesise the coding into a taxonomy (Section 4), a design-space-by-quality-attribute mapping with quality-attribute scenarios (Section 5), a decision model (Section 6), and a validation-gap analysis (Section 7). Every count we report is recomputed from the committed corpus by a script in `scripts/`.

**Quality appraisal.** Grey-literature sources are weighted by tier and by an authority/objectivity/corroboration checklist [@garousi-mlr]; a claim attested by a single tier-3 source is reported but not treated as established. Of the 26 quality-attribute claims we record, 23 are author-acknowledged in the source and 3 are reader-inferred.

## A Taxonomy of Cell-Router Design (RQ1)

Coding the corpus yields six design dimensions. They are orthogonal: a router is one choice from each. Table 1 lists the options and how many corpus sources address each dimension.

- **D1 — Routing locus: where the routing logic runs.** Options: a client-side **SDK**, **DNS**, a dedicated **gateway** or routing tier, the **service mesh**, or the **edge** (CDN/edge functions). Eight sources address it; the gateway is most common (6 sources), followed by DNS (2) [@aws-cell; @aws-cell-routing; @azure-stamps; @gitlab-topo; @wso2-cell; @infoq-adopt], with the edge at Slack [@slack-cells] and the mesh at DoorDash [@doordash-zone].
- **D2 — Mapping strategy: how a request is mapped to a cell.** Options: a **hash** of the partition key, an explicit **lookup table**, a **range**, a **geographic** rule, a **tenant attribute**, or **shuffle** sharding. The AWS prescription is a cryptographic hash with modular arithmetic [@aws-cell; @aws-cell-routing]; GitLab uses an explicit classification table in its Topology Service [@gitlab-topo]; shuffle sharding is a mapping variant of its own [@shuffle].
- **D3 — Placement state: where the key-to-cell mapping lives.** Options: **stateless** derivation (recompute from the key), a **replicated map** read by each router, or a **centralized lookup** service. The stateless hash needs no state (3 sources); Azure and GitLab keep a centralized mapping (2) [@azure-stamps; @gitlab-topo]; one practitioner design keeps a replicated map in an object store [@infoq-adopt].
- **D4 — Granularity: the unit the router places.** Options: **tenant**, **partition key**, **session**, **request**, or **infrastructure** (an availability zone or machine group). This is the most-discussed dimension (12 sources): tenant (5), infrastructure (4) and partition key (3) [@aws-cell; @azure-stamps; @slack-cells; @roblox-cells; @okta-wp; @physalia; @seremet2025].
- **D5 — Failure behaviour: what the router does when its state or control plane is impaired.** Options: **fail static** (serve the last-known mapping), **fail to lookup** (fall back to a central service), or **fail closed**. Fail-static is the recommended default (4 sources) and follows the static-stability principle [@infoq-adopt; @aws-static]; GitLab's design falls back to its lookup service [@gitlab-topo].
- **D6 — Rebalance and migration: how tenants move between cells.** Options: direct **cutover**, **drain then cutover**, or **dual-write / dual-read**. Most sources describe cutover-style migration through the control plane (5), and migration is repeatedly called one of the hardest parts of the pattern [@okta-wp; @infoq-dist]; Slack drains an AZ before cutting over [@slack-cells].

**Table 1.** The cell-router design space. Coverage counts are recomputed by `scripts/dimension_coverage.py` into `results/coverage.json`.

| Dim | Decision | Options (observed frequency) | Sources addressing |
|---|---|---|---|
| D1 | Routing locus | gateway (6), DNS (2), edge (1), service-mesh (1); SDK (0) | 8 |
| D2 | Mapping strategy | hash (2), lookup-table (1), shuffle (1); range, geo, tenant-attribute (0) | 4 |
| D3 | Placement state | stateless (3), centralized-lookup (2), replicated-map (1) | 5 |
| D4 | Granularity | tenant (5), infrastructure (4), partition-key (3); session, request (0) | 12 |
| D5 | Failure behaviour | fail-static (4), fail-to-lookup (1); fail-closed (0) | 5 |
| D6 | Rebalance/migration | cutover (5), drain-cutover (1); dual-write (0) | 6 |

The zeros are as informative as the counts. No source in the corpus describes an SDK-resident router, a range- or attribute-based mapping, per-session or per-request granularity, or a fail-closed router. These are options the design space allows but that practice does not report — candidates for the research agenda (Section 7).

## Design-Space Analysis: Quality-Attribute Trade-offs (RQ2)

We assess the design options against seven quality attributes: **QA1** blast-radius containment, **QA2** router availability, **QA3** added latency, **QA4** mapping consistency, **QA5** evolvability/operability, **QA6** operational cost/complexity, and **QA7** observability/debuggability. To keep the assessment falsifiable, each attribute is expressed as a quality-attribute scenario (Table 2).

**Table 2.** Quality-attribute scenarios for the cell router (abbreviated).

| QA | Source → stimulus | Response measure |
|---|---|---|
| QA1 | One cell becomes 100% unavailable | Fraction of tenants or requests affected beyond that cell |
| QA2 | The router's control plane or state store is impaired | Whether the router keeps serving, and at what correctness |
| QA3 | A request arrives at the routing tier | Added latency before it reaches its cell |
| QA4 | A tenant's cell assignment changes | Time until all routers agree; rate of misroutes meanwhile |
| QA5 | A new cell is added, or a large tenant is moved | Operator effort and risk to complete the change |
| QA6 | The routing layer is operated for a year | Infrastructure and operational cost of the layer |
| QA7 | A tenant reports errors in one cell | Ability to attribute traffic and faults to the cell from telemetry |

Table 3 maps each design choice to the attributes it most affects, with the direction of the effect and the sources. The entries are an analytical synthesis of the coded claims, not measurements; 18 of the 26 coded effects are positive and 8 are negative.

**Table 3.** How routing design choices affect quality attributes. "+" improves, "−" harms, blank = no strong reported effect.

| Choice | QA1 | QA2 | QA3 | QA4 | QA5 | QA6 | Sources |
|---|:--:|:--:|:--:|:--:|:--:|:--:|---|
| D1 SDK router | + | + | + | − | − |  | (design-space; unobserved) |
| D1 DNS | + | + | + | − |  | + | [@aws-cell-routing] |
| D1 Gateway/tier | **−** | **−** | − | + |  |  | [@aws-cell-routing; @azure-stamps; @infoq-adopt] |
| D1 Service mesh | + |  | − | + | − | − | [@doordash-zone] |
| D2 Hash (stateless) | + | + | + | + | **−** |  | [@aws-cell; @aws-cell-routing] |
| D2 Lookup table | + |  | − | + | + | − | [@gitlab-topo] |
| D2 Shuffle | + |  |  | + |  |  | [@shuffle] |
| D3 Centralized lookup | **−** | **−** |  | **+** |  | − | [@azure-stamps; @gitlab-topo] |
| D3 Replicated map | + | + |  | − |  |  | [@infoq-adopt] |
| D5 Fail static |  | + |  | − |  |  | [@infoq-adopt; @aws-static] |
| D6 Drain + cutover | + |  |  |  | + | − | [@slack-cells] |

### The central trade-off

The matrix makes the router's defining conflict concrete. The choices that are best for **mapping consistency (QA4)** are a centralized lookup (D3) behind a gateway (D1) — a single source of truth that every router reads. Those same choices are worst for **blast-radius containment (QA1)** and **router availability (QA2)**, because they make the routing layer a component on which all cells depend synchronously. This is the shared-fate problem in design terms: the gateway and the centralized lookup both carry "−" on QA1. GitLab accepts this and compensates by treating its Topology Service as a critical component, targeting 99.999% availability [@gitlab-topo]; Azure accepts it and compensates by replicating the routing service across regions and syncing the mapping [@azure-stamps]. The opposite corner — a stateless hash (D2/D3) with fail-static behaviour (D5) — keeps the router cheap, fast and available with no shared state, which is why provider guidance defaults to it [@aws-cell; @aws-cell-routing; @infoq-adopt]. Fail-static is the explicit mitigation that lets a router keep serving when its control plane is down, at the price of serving a stale mapping (QA4 "−") [@infoq-adopt; @aws-static].

### What the dominant prescription hides

The stateless hash is prescribed as *the* mapping [@aws-cell; @aws-cell-routing], but the matrix shows its cost: it is poor for **evolvability (QA5)**. A hash fixes the key-to-cell assignment, so moving one large or hot tenant to its own cell — a routine need in multi-tenant SaaS [@okta-wp] — cannot be expressed as a hash and forces either a remap of many tenants or an exception table. An explicit lookup table (D2) pays with a read on the request path (QA3 "−") and a shared store (QA6 "−") but makes per-tenant placement and migration a data change rather than a re-hash (QA5 "+"). The right choice therefore depends on tenant heterogeneity, which the "always hash" guidance does not mention. This is the kind of nuance a systematic design-space view surfaces and a single engineering blog does not.

## A Decision Model for Cell-Router Design (RQ3)

The trade-offs in Section 5 reduce to a small decision model that selects a region of the design space from a system's dominant quality driver. It is prescriptive guidance derived from the synthesis, not an evaluated artefact.

```mermaid
flowchart TD
  A[Start: what dominates?] --> B{Tenants uniform and<br/>placement stable?}
  B -- yes --> C[Stateless hash D2<br/>stateless state D3<br/>fail-static D5]
  B -- no --> D{Need per-tenant placement<br/>or frequent migration?}
  D -- yes --> E[Lookup table D2<br/>replicated map D3<br/>fail-static D5]
  D -- no --> F{Isolation the top driver,<br/>consistency tolerant?}
  F -- yes --> G[Edge/DNS locus D1<br/>drain+cutover D6]
  F -- no --> H[Centralized lookup D3<br/>+ multi-region replication<br/>+ 5-nines SLO]
  C --> I[Keep the router thin]
  E --> I
  G --> I
  H --> I
```

**Figure 1.** Decision model for selecting a cell-router configuration. Every path ends in the invariant that the router stays thin; the branches differ in how placement state is held and how the router behaves under change and failure.

The model encodes three rules that follow from Table 3. First, prefer a **stateless hash with fail-static behaviour** when tenants are uniform and placement is stable, because it maximises QA1/QA2/QA3 at little cost. Second, when per-tenant placement or frequent migration is required, accept a **lookup table with a replicated map**, trading QA3/QA6 for the QA5 the system actually needs — but keep **fail-static** so the shared store does not become a shared fate. Third, when a **centralized lookup** is unavoidable for strong mapping consistency, treat it as the critical component it is: replicate it and hold it to a high availability target, as GitLab and Azure do [@gitlab-topo; @azure-stamps]. The model's value is that it ties the choice to the driver instead of to convention.

## Discussion and Research Agenda (RQ4)

### The validation gap

The corpus lets us quantify how much of this design knowledge is validated. We treat each (dimension, option) pair as a *design fact* and ask which facts any peer-reviewed source attests. Of 17 distinct design facts recorded, only 2 have any peer-reviewed support, and both concern cell *granularity* (D4), not routing mechanism; the remaining 15 — every fact about routing locus, mapping strategy, placement state, failure behaviour and migration — rest on grey literature alone (Table 4). The design of the cell router is, at present, an entirely practitioner-held body of knowledge.

**Table 4.** The validation gap. Recomputed by `scripts/validation_gap.py` into `results/validation_gap.json`.

| Measure | Value |
|---|---|
| Distinct design facts (dimension, option) | 17 |
| Facts with any peer-reviewed support | 2 |
| Facts attested by grey literature only | 15 |
| Quality-attribute claims coded | 26 (23 author-acknowledged, 3 reader-inferred) |

### Open problems

The gap, and the zero-coverage cells of Table 1, define an agenda.

1. **P1 — Measure the trade-off.** No source measures the blast radius or the added latency of the routing-locus options (D1) empirically. A controlled comparison of SDK, DNS, gateway and mesh routers under cell failure would turn Table 3 from reasoned signs into evidence. This is the natural cross-listing to cs.DC.
2. **P2 — Placement under heterogeneity.** The hash-versus-lookup-table trade-off (QA4 versus QA5) needs study for workloads with large, uneven tenants, where the dominant prescription is weakest.
3. **P3 — Fail-static correctness.** Fail-static trades mapping consistency for availability; the rate and cost of misroutes it produces during a control-plane outage are unquantified.
4. **P4 — The unobserved options.** SDK-resident routing, range/attribute mappings, and per-session granularity appear in no source. Whether they are genuinely inferior or merely unreported is open.

### Implications

For practitioners, the taxonomy and decision model offer a vocabulary and a defensible basis for a choice that is today made by analogy to a blog post. For researchers, the validation gap is an opening: a widely deployed architectural component whose design rules are untested is an unusual and tractable target for empirical software-engineering work.

## Threats to Validity

**Construct validity.** "Cell" and "router" are overloaded. We excluded telecom, battery and biological uses of "cell" (protocol criterion EC1), but a grey-literature source may use "router" loosely; we coded only explicit routing-layer statements.

**Internal validity.** Coding was done by a single reviewer, so it carries that reviewer's bias; the guidelines prefer two. We mitigate by coding only stated claims, marking inferred claims as such (3 of 26), publishing the full coding, and making every count script-recomputable. The quality-attribute directions in Table 3 are reasoned, not measured, and are labelled as such.

**External validity.** The corpus skews to hyperscalers and to AWS in particular, so the taxonomy reflects large multi-tenant cloud systems and may not transfer to small deployments. The decision model is derived from this corpus and is not yet evaluated.

**Reliability.** The search is targeted and single-reviewer, not exhaustive; a different search could add sources and shift the coverage counts, though the six dimensions reached saturation on the seed set. All search strings, inclusion criteria, the corpus and the scripts are committed, so the review is reproducible and extensible.

## Conclusion

The cell router is the component that makes cell-based isolation possible and the component least able to be isolated itself. Practice has known this for years and has accumulated a large, informal body of knowledge about how to build the router — almost none of it examined in peer-reviewed work. This paper organised that knowledge: a taxonomy of six design dimensions (RQ1), a mapping of each choice to seven quality attributes that locates the blast-radius-versus-consistency conflict in concrete terms (RQ2), a decision model that ties the choice to the dominant quality driver (RQ3), and a measurement of how little of this is validated — 15 of 17 design facts rest on grey literature alone (RQ4). The contribution is not the observation that the router is a shared-fate component, which providers state themselves, but the systematisation that lets that observation be reasoned about, argued with, and tested. The agenda that follows is empirical: measure the trade-offs the taxonomy names, starting with the routing-locus options no source has yet compared.

## AI Use Disclosure

*[To be completed: the search, source coding and drafting were performed with large-language-model assistance under the author's supervision; the author set the criteria, checked each source against its original page, and approved the coding and the text. State models used and the extent of human verification before submission.]*

## References
