# Everything here can be rebuilt from a fresh clone.
#
#   make            build, run the tests, rebuild the quick tables (about 2 minutes)
#   make medium     the tables that take a few minutes each
#   make heavy      the long runs (about three hours; 5 GB of memory)
#   make check      confirm that the tables in data/ are what the programs produce
#
# Needs: Rust (cargo), Python 3 with pytest. No other packages.

PY ?= python3
BIN = solver/target/release

all: build test quick readme

build:
	cd solver && cargo build --release

test: build
	$(PY) -m pytest -q

quick: build
	$(PY) tools/run_tables.py quick

medium: build
	$(PY) tools/run_tables.py medium

heavy: build
	$(PY) tools/run_tables.py heavy

# strategy tables for the small cases the sorter wins, and their check
strategies:
	for c in "1 0 2" "1 1 2" "2 0 4" "2 1 5" "2 2 6" "3 0 6" "3 1 6"; do set -- $$c; \
	  $(PY) reference/strategy.py $$1 $$2 $$3 data/strategies/k$$1_l$$2_n$$3.json; done
	$(PY) tools/verify_strategy.py data/strategies/*.json

# the two-train family of Theorem C, by the reference solver, r = 0..14
pq:
	$(PY) reference/family_pq.py 14

crosscheck: build
	$(PY) reference/crosscheck.py
	$(PY) reference/random_positions.py

readme:
	$(PY) tools/fill_readme.py

# rebuild the quick tables into a scratch directory and compare with data/
check: build
	$(PY) tools/check_data.py

.PHONY: all build test quick medium heavy strategies pq crosscheck readme check
