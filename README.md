# The Cell Router as an Architectural Element — data and code

Open-science repository for the paper *The Cell Router as an Architectural
Element: A Design-Space Analysis of Request Routing in Cell-Based Architectures*.
It contains the paper, the multivocal-literature-review (MLR) corpus and coding
behind it, and the scripts that recompute every empirical number the paper
reports from its own review.

- **Paper:** [`paper/paper.md`](paper/paper.md) (LaTeX [`paper/main.tex`](paper/main.tex); PDF built from the LaTeX)
- **Repository:** https://github.com/jonathanmorais/cell-router-design-space
- **License:** [MIT](LICENSE)

## What the paper is

A design-space analysis of the *cell router* — the thin layer that maps each
request to its cell in a cell-based architecture. The paper derives a taxonomy
of six routing design dimensions (RQ1), maps each design choice to seven quality
attributes (RQ2), gives a decision model (RQ3), and measures how much of this
design knowledge is validated by peer-reviewed work (RQ4). The evidence comes
from a multivocal literature review following Garousi, Felderer & Mäntylä (2019).

> **Scope of the review (read first).** The search reported here is a **targeted,
> single-reviewer seed search**, not an exhaustive dual-screened systematic
> review. It stops when the six design dimensions reach saturation on the seed
> corpus of 17 sources. This is stated in the paper's Method and Threats
> sections, and it is the honest limit of the current version. The protocol for
> the full search is in [`protocol/mlr_protocol.md`](protocol/mlr_protocol.md).

## Reproducing the numbers

The scripts use only the Python standard library (Python ≥ 3.10). The full run is
well under one second.

```sh
make check      # print every recomputed number to the terminal (no extra tooling)
make all        # regenerate results/*.json, each with an osaudit provenance block
make verify     # run the osaudit open-science audit (must exit 0 for Gate 5)
```

`make all` and `make verify` need [osaudit](https://github.com/ASSERT-KTH/osaudit):

```sh
uv tool install git+https://github.com/ASSERT-KTH/osaudit
```

`make all` regenerates each file in [`results/`](results/) through `osaudit run`,
which records the command, the inputs and their SHA-256, the git commit and a
time anchor inside the file. `osaudit run` refuses to run on a tree with
uncommitted changes, so commit first, run `make all`, then commit the
regenerated `results/`.

> **Note.** The `results/*.json` committed in this first draft were produced by
> the plain scripts (`make check`). Run `make all` in an environment with
> osaudit to re-stamp them with provenance blocks before relying on `make verify`
> for Gate 5.

## Where every number comes from (Gate 4)

Every empirical number the paper reports from its own review is in a committed
results file, recomputed by a committed script from the committed corpus
([`data/extraction/corpus.json`](data/extraction/corpus.json)).

| Paper claim | Command | Value in |
|---|---|---|
| **17** sources in the corpus | `make results/corpus.json` | `results/corpus.json` → `sources_total` |
| **14** grey-literature, **3** peer-reviewed | `make results/corpus.json` | `grey`, `peer_reviewed` |
| tier split **3 / 8 / 3 / 3** (t1/t2/t3/formal) | `make results/corpus.json` | `by_tier` |
| D1 addressed by **8** sources (gateway 6, DNS 2, …) | `make results/coverage.json` | `results/coverage.json` → `coverage.D1` |
| D4 addressed by **12** sources (tenant 5, infra 4, …) | `make results/coverage.json` | `coverage.D4` |
| per-dimension option frequencies (Table 1) | `make results/coverage.json` | `coverage.*` |
| **17** distinct design facts | `make results/validation_gap.json` | `results/validation_gap.json` → `design_facts_total` |
| **2** facts with peer-reviewed support | `make results/validation_gap.json` | `design_facts_with_peer_reviewed_support` |
| **15** facts attested by grey literature only | `make results/validation_gap.json` | `design_facts_grey_only` |
| **26** QA claims (**23** acknowledged, **3** inferred) | `make results/validation_gap.json` | `qa_claims_total`, `qa_claims_by_provenance` |
| **18** positive, **8** negative coded effects | `make results/validation_gap.json` | `qa_claims_by_direction` |

**Numbers the review does not itself produce** — values quoted from the cited
sources (AWS's 10-cell / 90% example; 28 shuffle shards; GitLab's 99.999%
target), the methodology (Garousi 2019; seven decision questions), and the
2010–2026 search window — are declared, each with its reason and source, in
[`osaudit.toml`](osaudit.toml) under `[[numbers.allow]]`.

## Layout

```
paper/            the paper (Markdown source, LaTeX; PDF built from the LaTeX)
data/raw/search1/ the search strategy and log
data/extraction/  the coded corpus (corpus.json) and the coding form
protocol/         the MLR protocol
scripts/          the recompute scripts (stdlib only)
results/          recomputed aggregates
osaudit.toml      the open-science audit configuration
Makefile          make check | all | verify | clean
```

## Archiving

Before (or with) submission, archive a snapshot (e.g. on
[Zenodo](https://zenodo.org)) and add the DOI here and in the paper.

## How to cite

Please cite the paper; a `CITATION.cff` / BibTeX entry will be added once the
preprint has a public identifier.
