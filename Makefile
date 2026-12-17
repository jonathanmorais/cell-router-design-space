# Regenerate every results file and audit the repository.
#
# Each results file is produced through `osaudit run`, which records its
# provenance (command, inputs + sha256, git commit, time anchor) in the file.
# `osaudit run` refuses to run on a tree with uncommitted changes, so commit
# first, then `make all`, then commit the regenerated results/.
#
# The instruments use only the Python standard library; the full run is < 1 s.

OSAUDIT      ?= osaudit
PYTHON       ?= python3
OSAUDIT_NOW  ?= 2026-12-17T00:00:00Z
export OSAUDIT_NOW

RESULTS = results/corpus.json results/coverage.json results/validation_gap.json

CORPUS = data/extraction/corpus.json

.PHONY: all demo verify check clean

## all: regenerate every results file with provenance (one target per paper artifact)
all: $(RESULTS)

results/corpus.json: scripts/corpus_counts.py $(CORPUS)
	$(OSAUDIT) run --input data/extraction -o $@ -- $(PYTHON) scripts/corpus_counts.py

results/coverage.json: scripts/dimension_coverage.py $(CORPUS)
	$(OSAUDIT) run --input data/extraction -o $@ -- $(PYTHON) scripts/dimension_coverage.py

results/validation_gap.json: scripts/validation_gap.py $(CORPUS)
	$(OSAUDIT) run --input data/extraction -o $@ -- $(PYTHON) scripts/validation_gap.py

## demo: fast smoke run - the full run is already < 1 s, so demo == all
demo: all

## verify: run every osaudit static check (must exit 0 for arXiv endorsement Gate 5)
verify:
	$(OSAUDIT)

## check: print the numbers without provenance (no git/osaudit needed), for a quick look
check:
	@echo "== corpus =="         ; $(PYTHON) scripts/corpus_counts.py
	@echo "== coverage =="       ; $(PYTHON) scripts/dimension_coverage.py
	@echo "== validation gap ==" ; $(PYTHON) scripts/validation_gap.py

## clean: remove generated results
clean:
	rm -f $(RESULTS)
