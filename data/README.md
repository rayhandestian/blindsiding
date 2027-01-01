# Data

Everything here is produced by the programs in this repository.

| File | Made by | What it is |
|---|---|---|
| `results-quick.jsonl`, `results-medium.jsonl`, `results-heavy.jsonl` | `tools/run_tables.py` | one record per line of program output: who wins each game |
| `timings-*.jsonl` | same | the same records with running times and table sizes; these vary from run to run and are not compared with anything |
| `summary.json` | `tools/derive.py` | the headline numbers, derived from the result files; the README is filled from this |
| `crosscheck.json` | `reference/random_positions.py` | fast solver against reference solver on random positions |
| `strategies/*.json` | `reference/strategy.py` | tables of moves for the small cases the sorter wins; checked by `tools/verify_strategy.py` |
| `families/*.txt` | the solvers (see below) | lists of trains that no sorter of the stated kind can sort all of |
| `logs/` | the long runs, as printed | kept because they take hours to repeat |

## Families

| File | Stacks | Lookahead | Statement |
|---|---|---|---|
| `k2_l0_n5.txt` | 2 | 0 | no blind sorter sorts all three |
| `k2_l1_n6.txt` | 2 | 1 | no sorter seeing one item ahead sorts both |
| `k2_unsortable_n7.txt` | 2 | any | Tarjan's train; it cannot be sorted at all |
| `promise_k2_l2_n7.txt` | 2 | 2 | both are sortable; no sorter seeing two ahead sorts both |
| `promise_k2_l3_n7.txt` | 2 | 3 | both are sortable; no sorter seeing three ahead sorts both |
| `pq_n8.txt`, `pq_n9.txt` | 2 | 4, 5 | the trains P and Q of Theorem C for r = 0 and r = 1 |
| `k3_l0_n14.txt` | 3 | 0 | no blind sorter sorts all 1,152 |

The small families were shrunk until no train could be dropped
(`solver/src/bin/family.rs`). The family of 1,152 was read off a proof-number
search (2,721 trains) and shrunk once by re-solving the game restricted to
those trains; it is not claimed to be minimal.

## The long runs

`results-heavy.jsonl` was produced during the session by the commands listed
under `heavy` in `tools/run_tables.py`; their printed output is in `logs/`.
The 13-item run took about two hours and was not repeated after later changes
to the solver's source, none of which touch the search (`git log solver/src/lib.rs`).
`make heavy` repeats all of them.
