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
| `k3_l0_n14_min.txt` | 3 | 0 | 865 of the 1,152; no blind sorter sorts them all, and with any one removed some sorter does |

The small families were shrunk until no train could be dropped
(`solver/src/bin/family.rs`). The family of 1,152 was read off a proof-number
search (2,721 trains) and shrunk once by re-solving the game restricted to
those trains; it is not claimed to be minimal.

`k3_l0_n14_min.txt` and `shrink_k3_l0_n14.json` were made afterwards by
`tools/shrink_family.py` (`make shrink`; its printed output is
`logs/shrink_k3_l0_n14.txt`). The JSON lists, by line number in
`k3_l0_n14.txt`, the 315 trains that can each be removed alone and the 287 of
them that were removed one after another in file order. The other 837 trains
are in every part of the list that defeats all sorters, so such a part has
between 837 and 865 trains. `logs/check_minimal_k3_l0_n14_min.txt` is the
direct check that no single train can be removed from the 865.

## The long runs

`make heavy` was never run as one command. `results-heavy.jsonl` was put
together (`tools/run_tables.py heavy --reuse-logs`) from the printed output of
the same commands, run separately during the session and kept in `logs/`:

- `solver_k3_l0_n12_n13.txt`: 12 and 13 cars, blind, three stacks. The 13-car
  run took 2 hours 25 minutes and was made once, by a build of the solver from
  before one later change to `solver/src/lib.rs` (the line `pub mod promise;`),
  which does not touch the search.
- `pns_k3_l0_n14.txt`: the proof-number search at 14 cars. Its first line
  ("wrote 2721 trains ...") is from the extra argument that writes the trains
  out; `make heavy` does not pass it.
- `twins_n11.txt`: the search for twins of length 11. It is the output of
  `twins 11 12`, which was stopped during length 12 after about 80 minutes of
  processor time there without a result; `make heavy` runs length 11 only.
  The time printed for length 11 includes about 80 minutes during which the
  process was paused to give another run the processor; the search itself took
  about 6 minutes of processor time.
- `pns_*_undecided.txt`: proof-number searches that ran out of budget without
  an answer (13 cars blind; 14 and 15 cars with one car of lookahead). They
  are not used for any result.
