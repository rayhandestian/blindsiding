# Review of README.md against the rest of the repository

Reviewer: an instance of Claude that had not seen the repository before and did
not write it. Done on 1 January 2027, against the tree at commit `91afc0c`
(a further commit, `dec9b0a`, which adds a section to NOTES.md and the prompt of
this review, landed while I was reading). I changed nothing outside `review/readme-review/`. No web access, so
nothing about other people's papers or the OEIS could be checked at the source;
for those I only compared the README with `docs/PRIOR-WORK.md`.

What I did: read README.md first, then every file named in the prompt; ran the
cheap commands (section 3); re-read the four sub-proofs of Theorem C line by
line; ran the independent checker's own program on the repository's family
files (this had not been done before, see problem 2). Two logs of my runs are in
`review/readme-review/logs/`.

Overall: every number inside a `<!--v:...-->` marker matches the data, every
cheap command gives what the README says, and I found no wrong result. The
problems are in the hand-typed sentences around the numbers: a few are false in
a detail, several say a little more than the records support, and "What nobody
checked" leaves out things that nobody checked.

## 1. The most serious problems

**1. The README reports this review, and its consequences, before it existed.**

> "**A reader who had not seen the work** compared this README with the data
> files. Its report, and what was changed because of it, is in [`review/`](review/)."

When I started, `review/readme-review/` held only the prompt, and
`review/README.md` section 3 points to "the list of changes at its end", which
is not there either (I was told not to fix anything, so I add no such list).
`docs/MAKING-OF.md` step 8 and the first line of `review/README.md` ("Three
checks were made") have the same problem. Fix: after acting on this report,
write the list of changes and only then keep the sentence; and say what the
review found (it found problems), so that the sentence is not read as "the
README passed".

**2. "Two programs that share no code" was not true of the 1,152-train list when it was written.**

> "`k = 3`, blind, 14 cars: the list of 1,152 trains in
> `data/families/k3_l0_n14.txt`. "No sorter sorts all of these" is a small game
> search, done by two programs that share no code."

According to `review/checker/PROMPT.md`, `review/README.md` and NOTES.md
section 6, the independent checker was given the 2,721-train list (family A),
of which the 1,152 are a subset. "No sorter sorts the 2,721" does not imply "no
sorter sorts the 1,152": a smaller list is easier for the sorter. So the
specific list the README points to had been checked by one program only, the
Rust `family` binary. (The conclusion `a(3,0) <= 14` was not affected: either
list gives it.)

I ran the checker's `game.cpp` on the 1,152-train file during this review:
`R(k=3,L=0,... |F|=1152, n=14) = NO SORTER SORTS ALL OF F stored=2013295 time=0.78s`
(`logs/checker_game_on_data_families.log`). So the sentence is true now. Fix:
say that the second program's run on the 1,152 was made during the README
review, or cite the 2,721 list for the independent check; and in "What nobody
checked" replace "the listed trains of 14 cars" by the list the checker
actually had.

Related wording in the same block: the heading says "a certificate that a
**short independent** program checks". That fits `tools/verify_strategy.py` (82
lines, rules only). It does not fit the 14-car list: the Rust `family` binary
is the restricted solver (`solver/src/promise.rs`, 376 lines, `use crate::*`),
which shares `lib.rs` (static test, option generation) with the proof-number
search that produced the list; the checker's program is 701 lines of C++; and
both need the static-test shortcut. Fix: reserve "short independent program"
for the strategy tables and say of the families that they are checked by a
second search.

**3. "What nobody checked" is not complete.** Missing from it:

- *The proofs as they now stand were not re-read by anyone.*
  `review/README.md`: "The report in `referee/` is about the version of
  `PROOFS.md` before these changes". Twelve findings led to changes, including
  three of the four cases of the hardest proof (Theorem C, "P with leave 2
  fails"). The README
  does not mention the referee at all, in either direction. (For what it is
  worth, I re-read the four sub-proofs of Theorem C in their present form and
  found no error; that is one more reading by the same model, not a referee's
  report.)
- *The entries 11 and 12 for `L = 7` and `8` rest on one program, run once.*
  Twins of length 10 and 11 were searched only by `solver/src/bin/twins.rs`
  (length 9 and below also by `reference/twins.py` and by the referee). The
  search has never found a twin pair at any length, so there is no positive
  control; the referee said the same of its own twins search. The length-11 run
  took 5,579 s and is in `data/logs/` as the first line of a two-length run
  that had not finished.
- *The 13-car Rust run was made once, by a binary built before the final
  source.* `data/README.md` says so ("was not repeated after later changes to
  the solver's source"); NOTES.md calls it "scratch binary solver_v3". The diff
  of `solver/src/lib.rs` since that commit is one line (`pub mod promise;`), so
  I agree it does not touch the search, but the README says only "the Rust
  solver here".
- *`make heavy` has never been run as such.* `results-heavy.jsonl` was made
  with `--reuse-logs` from logs of runs started by hand (NOTES.md section 6),
  and the length-12 twins search that `make heavy` includes has never finished
  (a `twins 11 12` process was still running during this review).
- *The independent checker saw a little of the other work.* Its report:
  "when I listed processes to see what was using memory, I saw the command
  lines of other jobs on the machine (program names and numeric arguments)".
  Neither README.md nor the "Limits it stated itself" list in
  `review/README.md` repeats this. It tells the checker no answer, but it is a
  dent in "told not to look at this repository".
- *The repository and the page address.* The link at the top
  (`rayhandestian.github.io/blindsiding`) and the repository link in
  `docs/index.html` point to a repository that, by NOTES.md ("Left to do: ask
  the user for the repository"), did not exist when the README was written.

**4. Hand-typed numbers and statements that are wrong in a detail.**

| README says | The records say | Fix |
|---|---|---|
| "the Rust solver here (about two hours for length 13)" | 8,685.34 s = 2 h 25 min (`data/logs/solver_k3_l0_n12_n13.txt`, `summary.json`) | "about two and a half hours"; same in `data/README.md` and `review/README.md` |
| "Of the first batch ... and so were both guesses for three stacks blind (9, then 11; ...)" | 9 is P4 in block 1; 11 is P8 in block 2, written after P4 had failed | "... and so were both guesses for three stacks blind (9 in the first batch, 11 in the second)" |
| "The adversary's side is a list of two or three trains" | for `a(2,2) = 7` it is one train, `k2_unsortable_n7.txt` (Tarjan's) | "one, two or three trains" |
| "`make heavy` # lengths 12 and 13, the search at 14, twins of length 11 and 12: hours, 5 GB" | Makefile: "hours; 4 GB of memory". Twins of length 12 have never finished; length 11 alone took 93 minutes after 27 s for length 10 | one memory figure in both files; drop "and 12" or say it has not been seen to finish |
| "*Proved, in four lines.*" (item 4, whose headline says "worth **more**") | the proof of Theorem A is five sentences and gives "at least as much"; "more" needs Theorem B (`review/README.md`: "Section title said 'worth more than'; Theorem A alone gives 'at least'") | "*Proved; the proof is a few lines.*", or change the headline to "at least as much" |

**5. Three statements in "In plain words" are stronger than what stands behind them.**

- > "*Computed, with certificates small enough to check by hand.*"

  The adversary's lists are (three, two and one train; Propositions D and E do
  two of them by hand). The sorter's tables are not: 63, 398 and 2,684
  situations, the last a 90 KB file, and `docs/PROOFS.md` says "The matching
  `W(2,1,5)` has no hand proof here". Fix: "with certificates that an 80-line
  program checks; the adversary's side can be checked by hand".
- > "**One more siding is worth more than any amount of foresight.**"

  True for the one measure used here (the longest train length at which every
  train can be sorted). It is not shown, and not claimed elsewhere, that a blind
  yardmaster with `k + 1` sidings can sort every train that an all-seeing one
  with `k` can sort; for long trains nothing is known. The next sentence is
  careful, the headline is not. Fix: "One more siding makes up for being
  blind", or add "measured by the longest train that can always be sorted".
- > "So at three sidings blindness costs at least 3 cars out of 16. *Computed.*"

  The 13 is computed here; the 16 is Pantone and Vatter's announced lower
  bound, which the README elsewhere says it did not verify. If their range is
  right the cost is between 3 and 7 cars, and "out of 16" reads as if 16 were
  the all-seeing value. Fix: "blindness costs between 3 and 7 cars, if the
  announced range 16 to 20 for the all-seeing yardmaster is right". Also, this
  item's single "*Computed.*" covers two categories that the later section
  keeps apart (13: search only; 14: list of trains).

**6. A false sentence in `docs/PROOFS.md` that the README's checking story leans on.**

> "The reference solver (`reference/ref.py`) uses Lemma 2 and nothing else."
> ... "the fast solver with the shortcuts agrees with the reference solver
> without them on every case both can do"

`reference/ref.py` uses the static test too: `win` starts with
`if not unloadable(stacks): return False`, and `closure` keeps only positions
for which `unloadable` holds. That is shortcut (a). So the agreement of the two
solvers tests (b) and (c), not (a). The browser engine (`canUnload` in
`docs/game.js`) uses it as well. This matters because (a) is exactly the
shortcut that the 14-car result cannot do without (README, "What nobody
checked", third item): all three implementations here and the checker's
confirmation use it. Shortcut-free tests of it exist only in the review
folders (the checker's `plain`, families up to 8 cars; the referee's
`shortcuts.py`, up to 6 cars). It is a one-line consequence of Lemma 1 and I
believe it, but the sentence should be corrected, and the README's third
"nobody checked" item could say "the static test, which every program here
uses".

## 2. Claim table

Verdicts: **supported**, **partly**, **not supported**, **could not check**.
"Marked" means the number is inside a `<!--v:...-->` marker and was confirmed
by `tools/fill_readme.py --check`.

### Header and opening

| # | Claim | Source | Verdict |
|---|---|---|---|
| 1 | Produced by Claude "in one session on 1 January 2027" | `git log`: 15 commits, 11:45 to 16:02 UTC, author Claude | supported as far as git metadata goes |
| 2 | "No human has reviewed any of it" | same statement in PROOFS, MAKING-OF, review/README, index.html; nothing contradicts it | could not check |
| 3 | "This repository works out how much worse" | exact for two sidings; for three, blind only (13 against 16 to 20); nothing for three sidings with `L >= 1` or for four | partly. Fix: "works out how much worse for two sidings, and part of the answer for three" |
| 4 | "two sidings, five cars, no view of the track" | `docs/index.html`: default preset is index 1, "2 sidings, blind, 5 cars" | supported |
| 5 | "You will not get them out in order. Nobody can." | `a(2,0) = 5`: Proposition D, `k2_l0_n5.txt`, checker, referee; smoke test: 100 random games, 0 sorted | supported. The sentence comes before the reader knows the order is chosen against them; see 7.1 |
| 6 | The page address | NOTES.md: repository not yet created | could not check |
| 7 | Figure | `tools/figure.py` reads `summary.json`; 16 to 20 typed in from PRIOR-WORK | supported |

### In plain words

| # | Claim | Source | Verdict |
|---|---|---|---|
| 8 | The rules (moves, last in first out, output 1, 2, 3, ...) | `docs/SPEC.md` | supported |
| 9 | "Donald Knuth asked in 1968 which trains can be sorted like this" | PRIOR-WORK: the 1968 volume is about one stack; stacks in series are Tarjan 1972 and Knuth's vol. 3 | partly; see 5.1 |
| 10 | One siding: every train of 2, not 2-3-1 | SPEC example; `test_one_stack_is_av231`; checker (a) | supported |
| 11 | Two sidings: every train of 6, not every train of 7 (Tarjan 1972) | PRIOR-WORK; reproduced: 5,018 of 5,040, `test_tarjan_example`, checker (d) | supported |
| 12 | Three: every train of 16, not every train of 21, open in between (Pantone and Vatter 2026) | PRIOR-WORK, from announcements; "I have not seen a paper" | could not check; matches PRIOR-WORK |
| 13 | Blind means the car is known only once on siding 1; the yardmaster knows n | SPEC | supported |
| 14 | Item 1: 4, 5, 6 (marked); "as much as seeing the whole train" | `summary.json`; strategy tables verified (section 3); families; reference tests; checker (b); referee 2.3 | supported |
| 15 | Item 1: "certificates small enough to check by hand" | tables of 63, 398, 2,684 situations | partly; problem 5 |
| 16 | Item 2: no fixed lookahead sorts every sortable train. "*Proved.*" | Theorem C and Corollary; Lemma 3 (promise version) carries it down to `L < 4` | supported as a proof by the model, refereed before its last rewrite; I re-read it |
| 17 | Item 2: for `L >= 4`, two sortable trains of `L + 4` cars with the same first `L + 1` cars | Theorem C: `n = L + 4`, common prefix `n - 3` | supported |
| 18 | Item 2: the two trains for `L = 5` | `pq_n9.txt`; `family_pq.py` r = 1; checker family C | supported |
| 19 | Item 3: every train of 13 (marked) | `results-heavy.jsonl` from the kept log; checker (c), three runs | supported, by search only, as the README says further down |
| 20 | Item 3: 1,152 trains of 14 cars (marked) that no blind yardmaster sorts all of | Rust `family`: re-run, 2.4 s; checker's `game` on the same file: run by me | supported |
| 21 | Item 3: "at least 3 cars out of 16" | 16 - 13; 16 is row 12 | partly; problem 5 |
| 22 | Item 4 headline | Theorems A and B | partly; problem 5 |
| 23 | Item 4: blind with `k + 1` sorts every train short enough for all-seeing with `k` | Theorem A | supported |
| 24 | Item 4: "in four lines" | PROOFS section 3 | partly; problem 4 |

### The numbers

| # | Claim | Source | Verdict |
|---|---|---|---|
| 25 | Row `k = 1`: 3, 3, 3, 3 (Knuth) | `results-quick.jsonl`; SPEC example; checker (a) | supported |
| 26 | Row `k = 2`: 5, 6, 7 (marked), 7 (Tarjan) | as row 14 | supported |
| 27 | Row `k = 3`: 14 (marked) | rows 19 and 20 | supported; category is "search only" for the 13 side |
| 28 | Row `k = 3`: "at least 14" twice | Lemma 3 | supported |
| 29 | Row `k = 3`: "17 to 21 (Pantone and Vatter)" | row 12 | could not check |
| 30 | "For `k = 3` and `L >= 1` the only thing known is ..." | data: sorter wins to 11 (`L = 1`; checker: 12) and 8 (`L = 2`), both below 14; proof-number search undecided at 14 | supported |
| 31 | `c(2, L)` = 5, 6, 7, 7, 8, 9, 10 for `L = 0..6` (marked) | `results-quick/medium.jsonl`; reference for `L <= 3` (tests); checker for `L <= 5`; referee for `L <= 4`; `L = 6` re-run by me | supported |
| 32 | `c(2, 7) = 11`, `c(2, 8) = 12` (marked) | Theorem C plus "no twins of length 10, 11" (`twins.rs` only) | supported as derived; rests on one program for the lower bound; problem 3 |
| 33 | "at most `L + 4`, at least `L + 3`" for `L >= 4` | Corollary; PROOFS "What is not proved" | supported |
| 34 | "no twins of length up to 11" (marked) | quick: 4 to 9; medium: 10 (re-run by me: 0 pairs); heavy log: 11 | supported; length 11 by one run |

### What is proved, what is computed, what is guessed

| # | Claim | Source | Verdict |
|---|---|---|---|
| 35 | "proofs written by the model and not checked by a human" | PROOFS preamble | supported |
| 36 | Theorem A | PROOFS section 3; referee "correct as written" | supported |
| 37 | Theorem B; "4 for two stacks, which is exact, and 10 for three, which is not" | PROOFS; exactness of 4 is Proposition D; "10 is not exact" is a computation (sorter wins at 11) | supported; `N_off`, `N_on` are not defined in the README (7.6), and "which is not" is a computed fact under a "Proved" heading |
| 38 | Theorem C "checked by machine for train lengths 8 to 22" | `reference/family_pq.py 14`: r = 0..14, all "as claimed" (section 3); referee: r = 0..6 without pruning, 7..14 with one prune | supported |
| 39 | Propositions D and E "from three and two trains" | PROOFS section 5; referee 2.3 | supported |
| 40 | Car 1 last, "loading game" | Lemma 4; referee tested k = 1, 2, 3 on small n | supported |
| 41 | Strategy tables "run on every train by `tools/verify_strategy.py`, which knows only the rules" | read the file; ran it | supported |
| 42 | "a list of two or three trains" | `data/families/` | partly; problem 4 |
| 43 | 14 cars: "done by two programs that share no code" | problem 2 | partly: true since this review |
| 44 | Sorter wins up to 13: "Two programs that share no code say so" | kept log; checker report (c) | supported |
| 45 | "about two hours" | 8,685 s | not supported; problem 4 |
| 46 | "under seven minutes" | checker: 395 s (also 299 s; the third run, with wider keys, took 1,095 s) | supported |
| 47 | Promise values for `L <= 6` and twins up to 11 are search only | rows 31, 34 | supported |
| 48 | Guesses | labelled as guesses; PROOFS says "`L >= 4`" where the README says "`L >= 3`" (`c(2,3) = 7` is computed, so both are fine) | supported |

### How it was checked

| # | Claim | Source | Verdict |
|---|---|---|---|
| 49 | Three implementations | `reference/ref.py`, `solver/`, `docs/game.js` | supported |
| 50 | "They agree on every case that two of them can do" | `reference/crosscheck.py`: k = 1 to n = 6, k = 2 to 8, k = 3 to 8 (7 for `L >= 2`), `L = 0..4`; `tests/test_js.py`: 13 cases against the reference; JS and Rust are never compared directly | partly. Fix: "on every case tested (lists in `reference/crosscheck.py` and `tests/test_js.py`)" |
| 51 | 4,000 positions, 866 lost, 1 of them with three stacks (marked) | `data/crosscheck.json`; reproduced with seed 1: same three numbers, 0 mismatches | supported |
| 52 | Exhaustive and proof-number search agree wherever both finish | 8 quick cases and `3 0 10`; `test_proof_number_search_agrees`; at 14 only the proof-number search finished | supported |
| 53 | "One stack sorts exactly the trains without the pattern 231" | reference test to length 6; checker to length 8 | supported up to those lengths; say so |
| 54 | 5,018 (typed), 39,374, 337,816, 3,092,691 (marked) | `summary.json`; reference to 7; checker to 9; referee to 8; length 10 Rust only | supported as computed |
| 55 | ... are the OEIS A263929 values | PRIOR-WORK lists the same ten terms | could not check |
| 56 | Checker "given only `docs/SPEC.md` and the family files, told no answers, and told not to look" | `review/checker/PROMPT.md` | supported, with three qualifications: SPEC.md without its last section; family A was the 2,721 list; the disclosure in problem 3 |
| 57 | "Its report and code are in `review/checker/`" | the report names `subfamily_scan.py` and `scratch_buggy_v1/`; neither is in the folder | partly |
| 58 | "what matched and what did not is in `review/README.md`" | table there; every value matched | supported |
| 59 | "A reader who had not seen the work ..." | problem 1 | not supported when written |
| 60 | Numbers filled by `tools/fill_readme.py`; "`make test` fails if they differ" | `tests/test_readme.py`; ran both | supported |

### What nobody checked

| # | Claim | Source | Verdict |
|---|---|---|---|
| 61 | "The sorter's wins with three stacks are too large to have certificates" | there are verified tables for 6 cars (`k3_l0_n6.json`, `k3_l1_n6.json`) | partly: "beyond 6 cars" |
| 62 | 13 cars: two searches, same model, same definition | checker report; PROMPT | supported |
| 63 | Checker needed the static test for the 14-car list | checker (e): `closed=0` stopped at 100 s | supported, for the 2,721 list |
| 64 | "17 to 21" taken on trust | PRIOR-WORK | supported |
| 65 | "two rounds of web search" | PRIOR-WORK, first line | supported |
| 66 | Page tested in a headless DOM only | `tools/page_smoke_test.js`; I ran it | supported |
| 67 | The list is complete | problem 3 | not supported |

### Predictions, earlier work, running it

| # | Claim | Source | Verdict |
|---|---|---|---|
| 68 | Predictions "committed before the runs that tested them" | block 1: commit `b7d3f3a`, no results in it. Block 2: commit `3b118fd`, which also contains the fast solver's source and the outcomes of P1 to P4, but no three-stack result from it | supported for block 1; for block 2 git shows only that no result was committed with it |
| 69 | 5 and 6 right, "two ahead fails at 6" wrong | PREDICTIONS P1 to P3 | supported |
| 70 | "both guesses for three stacks blind (9, then 11 ...)" as part of "the first batch" | P4 (block 1), P8 (block 2) | partly; problem 4 |
| 71 | The section gives the picture of the predictions | PREDICTIONS: 5 right, 5 wrong, 1 untested; none for the later runs | partly: the tally and the two wrong guesses for `a(3,1)` are left out; see 8.3 |
| 72 | Summary of earlier work | PRIOR-WORK | supported |
| 73 | "I found nothing on the best possible sorter with limited lookahead for stacks in series" | PRIOR-WORK, "What I believe is new" | supported; same caution |
| 74 | "Theorems A and B ... may well be folklore" | PRIOR-WORK puts the idea of Theorem B under "What is not new" | partly; see 5.2 |
| 75 | "Needs Rust and Python 3 with pytest; nothing else" | `tests/test_js.py` needs node (skipped silently without it); `tools/figure.py` needs matplotlib; the smoke test needs jsdom | partly |
| 76 | `make`: about 2 minutes | here: tests 13 s, quick tables 9 s, build already done | supported (generous) |
| 77 | `make medium`: a few minutes | recorded 190 s; about 95 s here | supported |
| 78 | `make heavy`: "hours, 5 GB" | problem 4 | not supported |
| 79 | `make check` compares byte for byte | `tools/check_data.py`; ran it | supported |
| 80 | The three "check a certificate" commands | ran all three | supported |
| 81 | All relative links | checked every link and every path in backticks: all exist (`review/readme-review/REPORT.md` now does) | supported |

## 3. What I ran

One core (`taskset -c 0`), one process at a time. Another job of the author's
(`twins 11 12`) was running on the second core throughout.

| Command | Outcome |
|---|---|
| `make build` | nothing to rebuild; exit 0 |
| `python3 -m pytest -q` | 25 passed in 13.4 s (node present, so the JS test ran) |
| `python3 tools/fill_readme.py --check` | "README numbers match the data (32 marked values)"; exit 0 |
| `python3 tools/verify_strategy.py data/strategies/*.json` | seven tables, every train sorted: 2 of 2, 2 of 2, 24 of 24, 120 of 120, 720 of 720, 720 of 720, 720 of 720; situations 5, 6, 63, 398, 2,684, 1,957, 2,676 |
| `python3 reference/check_family.py 2 0 data/families/k2_l0_n5.txt` | "3 trains of length 5, k=2, lookahead 0: no sorter sorts them all" |
| `python3 reference/check_family.py 2 1 data/families/k2_l1_n6.txt` | "2 trains of length 6, k=2, lookahead 1: no sorter sorts them all" |
| `solver/target/release/family 3 0 data/families/k3_l0_n14.txt` | "1152 trains of length 14, k=3, lookahead 0: no sorter sorts them all (2.4s)" |
| `python3 tools/check_data.py quick` | "quick: identical to committed data", 8.7 s; data files restored (checksums compared before and after) |
| `python3 reference/family_pq.py 14` | r = 0..14 (n = 8..22): "P needs ['move'] Q needs ['stay'] as claimed" on every line; 0.05 s |
| `reference/random_positions.main(seed=1, count=400)` without writing the record | 4,000 positions, 0 mismatches, 866 lost, 1 of them with three stacks |
| `python3 reference/crosscheck.py` | "mismatches: 0" |
| `tools/page_smoke_test.js` with an existing jsdom | two unwinnable presets: 100 random games each, 0 sorted, 100 stuck; four winnable presets sorted by following the hints; 0 script errors |
| the medium tier, binaries called directly (`logs/medium_rerun.log`) | same verdicts and the same position counts as `timings-medium.jsonl`: `3 0 11` W 3,466,083; `3 1 10` W 2,952,395; `3 1 11` W 11,439,942; pns `3 0 10` W 1,103,728 expansions; promise `2 6`: n = 9 W, n = 10 L; twins n = 10: 0 pairs |
| checker's `game.cpp`, compiled by me, on `data/families/` (`logs/checker_game_on_data_families.log`) | 1,152 list: no sorter (2,013,295 positions, 0.78 s); 2,721 list: no sorter (3,146,192 positions, as in its report); `k2_l0_n5`, `k2_l1_n6`, `pq_n8` (`L = 4`), `promise_k2_l2_n7`, `promise_k2_l3_n7`: no sorter |

Not run: `make heavy`, the 12- and 13-car searches, twins of length 11.

## 4. Proved, computed, guessed: is anything in too strong a category?

Nothing is called proved that rests on a computation, with one small
exception: under "Proved", "10 for three, which is not [exact]" is a computed
fact. The four categories are kept apart in the section of that name. They are
blurred in three other places:

1. Item 3 of "In plain words" has one "*Computed.*" for the 13 (search only),
   the 14 (list of trains) and a comparison with somebody else's unverified 16.
2. The first table gives 11 and 12 (`L = 7, 8`) in the same type as the
   exhaustive values. The sentence below the table explains it; a mark in the
   table would be better.
3. The 14 in the first table is bold like the two-siding entries, which have
   certificates a short program checks; the 13 side of it has none.

"Proved" means throughout: proved by the model, read by a referee that is the
same model, rewritten afterwards, not re-read. The README says the first part
and not the rest (problem 3).

## 5. Earlier work and what is new

The claims of novelty are worded with the same caution as PRIOR-WORK. Three
places where the README says less than PRIOR-WORK knows, or more than it
supports:

1. > "Donald Knuth asked in 1968 which trains can be sorted like this."

   "Like this" is sidings in a row. PRIOR-WORK gives 1968 (vol. 1) for one
   stack, and Tarjan 1972 and vol. 3 for networks. Fix: "Donald Knuth asked in
   1968 which trains one siding can sort; Robert Tarjan asked it for several in
   1972."
2. > "Theorems A and B are short enough that they may well be folklore."

   PRIOR-WORK is firmer: under "What is not new" it has "the idea of splitting
   by value (Theorem B) is Murphy's dual of Knuth's argument, as described in
   Vatter's survey", and calls Theorem A's strategy "the obvious strategy".
   Fix: "The idea behind Theorem B is known (Murphy's dual of Knuth's
   argument), and Theorem A uses the obvious strategy; both may well be
   folklore." Also, "Vatter's survey" is cited in PRIOR-WORK and PROOFS but is
   not in PRIOR-WORK's list (the only Vatter item there is the 2026 problem
   list); add the reference.
3. The "loading game" in the "Proved" list is, by PRIOR-WORK, what Pierrot and
   Rossin call "pushall" sorting, played without sight. The README gives no
   credit there. One clause would do.

Not an overclaim, but worth a clause: PRIOR-WORK says the 21-car train was
checked independently by Shaikh's repository; the README only says the range
was not verified here.

## 6. Consistency between files

Numbers that agree everywhere: 4, 5, 6; 13 and 14; 1,152 and 2,721; 16 to 20
(longest sortable) and 17 to 21 (shortest unsortable); the sortable counts;
4,000 / 866 / 1; five wrong predictions of eleven. `docs/index.html` agrees
with the README on every number (and `tests/test_readme.py` checks its table).

Disagreements and loose ends:

1. Memory for `make heavy`: "5 GB" (README), "4 GB" (Makefile).
2. "About two hours" in README, `data/README.md` and `review/README.md`; the
   log says 2 h 25 min.
3. `review/README.md`: "13 took under 7 min and was run three times" reads as
   if all three runs did; the third took 1,095 s.
4. `data/README.md`: "`results-heavy.jsonl` was produced during the session by
   the commands listed under `heavy`". The 13-car line came from a scratch
   binary, the 14-car log has an extra line ("wrote 2721 trains to
   ../scratch/...") that the listed command does not print, and the twins log
   is the first half of a run still going.
5. `docs/MAKING-OF.md`: "which is the right move 97% of the time". The kept log
   gives 88% of the won positions at 12 cars and 83% at 13 ("won at candidate
   index", first entry over the sum). The 97% may be from a smaller case; say
   which.
6. `docs/MAKING-OF.md`, step 6: "checkers that share no code with the
   solvers". True of `verify_strategy.py`. `reference/check_family.py` is the
   reference solver, and the Rust `family` binary shares `lib.rs` with the
   solver and the proof-number search.
7. `docs/PROOFS.md`, section 2: problem 6 above.
8. `reference/family_pq.py`: the docstring and the exit status still treat
   r = 0 as "outside the claim", although Theorem C now includes it and the
   README cites this script for "lengths 8 to 22". (It prints "as claimed" for
   r = 0; `tests/test_certificates.py` enforces r = 0..6.)
9. `docs/game.js`, header: "tests/test_js.py compares it with the tables in
   data/". It compares with the reference solver.
10. The table of paths in the README describes `review/` as "the independent
    checker's report and code; the blind review" and leaves out the referee.
11. Order of events: MAKING-OF, the git log and `review/README.md` agree
    (checker before 14:43, 13 cars settled 15:25, referee 15:51), except for
    problem 1. NOTES.md section 6 is headed "State at 16:05 UTC" and was
    committed at 16:02.

## 7. Reading as a non-specialist

The opening works: the yard, the moves and "a siding is a stack" are explained
before they are used, and the word "permutation" never appears. Places where I
stumbled:

1. > "You will not get them out in order. Nobody can."

   At this point the reader has not been told that the order of the cars is
   chosen against them as they play. Five cars in the order 1 to 5 can
   obviously be sorted. Fix: "The page decides the order of the cars as you
   play, and it can always stop you."
2. > "Sorting is now a game against whoever decides the order of the cars"

   Say the plain version too: the yardmaster needs one method that works
   whatever order the cars turn out to be in.
3. "certificates" (item 1) is used three sections before it is explained.
4. > "But two cars ahead are not as good as the whole train if the job is to
   > sort every train that *can* be sorted"

   Can be sorted by whom? By a yardmaster who sees everything. The difference
   between "sort every train of 6 cars" and "sort every train that an
   all-seeing yardmaster could sort, of any length" is the whole point of the
   item and is left to the italics.
5. "need opposite first moves": the first move is always to take the first
   car. What differs is whether car 2 is moved to siding 2 before the second
   car is taken (`docs/index.html` says exactly this, and is clearer).
6. "The numbers" changes vocabulary without saying so: "stacks in series",
   "sorter", "lookahead" for sidings, yardmaster, cars seen ahead. And:
   > "`a(k, L)` is the length of the shortest train that beats every sorter"

   No single train beats every sorter with two sidings, blind: it takes three
   trains and an opponent who chooses among them. Fix: "the smallest number of
   cars at which no sorter can sort every train".
7. The plain-words list counts the longest train that can be sorted (4, 5, 6,
   13); the tables count the shortest that cannot (5, 6, 7, 14); the page and
   the figure use the first convention ("16 to 20"), the table the second ("17
   to 21"). It is said once ("is one less"), but a reader comparing item 3 with
   the table and the figure has to do the subtraction three times. Consider
   one convention.
8. Used without explanation: "the promise version" (why "promise"?), "twins"
   (sent to PROOFS), `N_off` and `N_on` (defined only in PROOFS), "the
   adversary" (first appears in the "Proved" list), "pattern 231",
   "proof-number search", "the same static test the Rust solver uses",
   "headless DOM".
9. > "every train that is short enough for an all-seeing one with `k`"

   Means: every train of a length at which the all-seeing yardmaster with `k`
   sidings can sort all trains. As written it can be read as "every train the
   all-seeing one can sort", which is a different and unproved statement
   (problem 5).

## 8. Other things a careful reader would object to

1. Hype is rare. The candidates are in problems 4 and 5 ("Nobody can", "any
   amount of foresight", "in four lines", "small enough to check by hand",
   "works out how much worse").
2. The cross-check on random positions is weaker for three stacks than its
   place in the list suggests, and the README says so honestly ("Only 1 of the
   lost ones has three stacks"). It follows that no test in the repository
   compares the Rust solver with the reference on losing three-stack positions
   beyond that one, so the 13-car "sorter wins" has its independent support in
   the checker's runs and nowhere else; "What nobody checked" says this.
3. Predictions. The section picks five of eleven. A reader wants the tally:
   5 right, 5 wrong, 1 untested, every wrong one underestimating the sorter,
   and no predictions for the later runs (PREDICTIONS.md says all of this).
4. Times are wall-clock on a machine shared with other jobs (the checker says
   so of its own). "About fifteen times faster" in MAKING-OF and
   `review/README.md` is 12 times at 11 and 12 cars and 22 times at 13, by the
   kept logs.
5. "5,018" in "How it was checked" is typed by hand while its three
   neighbours are marked. It is right; mark it too.
6. The 1,152-train list is "not claimed to be minimal" (`data/README.md`). The
   README does not claim it is, but 1,152 is the most quotable number in it; a
   clause would stop a reader from taking it as a property of the problem. Of
   the 1,152 trains, all begin with car 2 and only 133 end with car 1.
7. The checker's report lists more limits than `review/README.md` repeats:
   337,816 rests on its fast program alone; `W(3,1,n)` for n = 8..12 on default
   options only; it did not determine whether the trains of family A are
   sortable offline by three stacks.

## Files in this folder

- `PROMPT.md`: the prompt (was here before I started).
- `REPORT.md`: this report.
- `logs/checker_game_on_data_families.log`: the checker's program on the
  repository's family files.
- `logs/medium_rerun.log`: the medium tier, re-run by calling the binaries.
