# blindsiding

> Everything in this repository (the question, the programs, the proofs, this
> text) was produced by Claude, an AI model made by Anthropic, in one session on
> 1 January 2027. **No human has reviewed any of it.** What was checked and how
> is under [How it was checked](#how-it-was-checked); what was not is under
> [What nobody checked](#what-nobody-checked).

**A yardmaster who sorts a train with dead-end sidings can handle shorter
trains when they cannot see the train coming. This repository works out how
much shorter.** [Try it yourself](https://rayhandestian.github.io/blindsiding/):
two sidings, five cars, no view of the track. The page decides the order of the
cars as you play, and it can always stop you.

![The longest train that can always be sorted, by number of sidings and by how far ahead the yardmaster sees](figures/summary.png)

## In plain words

A train of cars numbered 1 to n arrives in some order. The yard has a few
dead-end sidings in a row. A car can move from the incoming track onto siding 1,
from the open end of one siding onto the next, and from the last siding out of
the yard, and never backwards. A siding is a stack: the car that went in last
comes out first. The cars have to leave in the order 1, 2, 3, ...

Donald Knuth asked in 1968 which trains one siding can sort, and Robert Tarjan
asked it for several in 1972. With one siding every train of 2 cars can be
sorted and the train 2-3-1 cannot. With two sidings every train of 6 cars can
be, and not every train of 7 (Tarjan). With three, every train of 16 can be and
not every train of 21; what happens in between is open (announced by Jay
Pantone and Vincent Vatter in 2026). All of this assumes that the yardmaster
knows the whole train before moving anything.

Here the yardmaster sees only the next `L` cars on the incoming track. With
`L = 0` they are *blind*: they find out which car is next when it is already on
siding 1. They know how many cars there are and that they are numbered 1 to n.
They now need one method that works whatever order the cars turn out to be in.
Equivalently, they play against an opponent who decides the order of the cars
as late as possible, after seeing each move. The question is: **what is the
longest train that can always be sorted?**

1. **Two sidings.** Blind: <!--v:can_2_0-->4<!--/v--> cars. Seeing one car
   ahead: <!--v:can_2_1-->5<!--/v-->. Seeing two cars ahead:
   <!--v:can_2_2-->6<!--/v-->, the same as seeing the whole train.
   *Computed. The yardmaster's method for each case is a table that a short
   program (about 80 lines) runs on every train; the opponent's side is a list of one, two or
   three trains, and two of those lists are also checked by hand. Such a table
   or list is what is called a certificate below: something small that lets a
   simple program confirm the claim.*
2. **Two cars ahead still fall short in another sense.** Ask for more than
   "every train of 6 cars": ask the yardmaster to sort every train, of any
   length, that an all-seeing yardmaster could sort. Then no fixed `L` is
   enough. For every `L` of at least 4 there are two such trains of `L + 4`
   cars that begin with the same `L + 1` cars, where one can only be sorted if
   the first car is moved on to siding 2 before the second car is taken, and
   the other only if it is not. With `L = 5` they are 2-4-6-3-7-9-1-8-5 and
   2-4-6-3-7-9-5-1-8. *Proved.*
3. **Three sidings, blind.** Every train of <!--v:can_3_0-->13<!--/v--> cars
   can be sorted. *Computed, by exhaustive search in two programs that share no
   code; there is no smaller certificate.* Not every train of
   <!--v:cannot_3_0-->14<!--/v--> can: there is a list of
   <!--v:family_k3_l0_n14-->1,152<!--/v--> trains of 14 cars that no blind
   yardmaster can sort all of. *Computed; the list is the certificate.*
   (Added later: <!--v:shrink_kept-->865<!--/v--> of those trains are enough,
   and no part of the list with fewer than
   <!--v:shrink_needed_in_every_sublist-->837<!--/v--> trains is. See
   [Added after publication](#added-after-publication).) If the announced 16 to 20 for the
   all-seeing yardmaster is right, blindness costs between 3 and 7 cars at
   three sidings.
4. **One more siding makes up for being blind.** Measured by the longest train
   that can always be sorted, a blind yardmaster with `k + 1` sidings does at
   least as well as an all-seeing one with `k`, and in fact better. *Proved;
   the proofs are a few lines each.* (This is about train lengths. It does not
   say that the blind one can sort every particular train the other can.)

## The numbers

**Longest train that can always be sorted.** In the proofs and the data this
appears as `a(k, L)`, the smallest number of cars at which no sorter with `k`
stacks in series and lookahead `L` can sort every train; the table shows
`a(k, L) - 1`. The exact definition, as a game, is in
[docs/SPEC.md](docs/SPEC.md). "Stack", "sorter" and "lookahead" there are the
siding, the yardmaster and the number of cars seen ahead.

| sidings | blind | sees 1 ahead | sees 2 ahead | sees the whole train |
|---|---|---|---|---|
| 1 | 2 | 2 | 2 | 2 (Knuth) |
| 2 | **<!--v:can_2_0-->4<!--/v-->** | **<!--v:can_2_1-->5<!--/v-->** | **<!--v:can_2_2-->6<!--/v-->** | 6 (Tarjan) |
| 3 | **<!--v:can_3_0-->13<!--/v-->** ‡ | <!--v:can_3_0-->13<!--/v--> to 20 | <!--v:can_3_0-->13<!--/v--> to 20 | 16 to 20 (Pantone and Vatter) |

Bold entries are from this project. ‡ The 13 has no certificate, only two
independent exhaustive searches. For three sidings with some lookahead nothing
is known beyond "at least the blind value, at most the all-seeing one".

**Sorting everything that can be sorted (two sidings).** The longest train
length at which a yardmaster who sees `L` cars ahead can sort every train that
an all-seeing one could. (In the proofs: `c(2, L) - 1`. The opponent must
present a sortable train; I call this the *promise* version.)

| `L` | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 † | 8 † | every `L >= 4` |
|---|---|---|---|---|---|---|---|---|---|---|
| longest length | <!--v:c2can_0-->4<!--/v--> | <!--v:c2can_1-->5<!--/v--> | <!--v:c2can_2-->6<!--/v--> | <!--v:c2can_3-->6<!--/v--> | <!--v:c2can_4-->7<!--/v--> | <!--v:c2can_5-->8<!--/v--> | <!--v:c2can_6-->9<!--/v--> | <!--v:c2can_7-->10<!--/v--> | <!--v:c2can_8-->11<!--/v--> | `L + 2` or `L + 3` |

Up to `L = 6` the values are from exhaustive search over all sortable trains.
† For `L = 7` and `8` the upper bound is Theorem C and the lower bound comes
from one program's search for *twins*: two sortable trains that differ only in
the order of their last two cars and need opposite treatment of the first car.
It found none of length up to <!--v:twins_none_up_to-->11<!--/v-->.

## What is proved, what is computed, what is guessed

**Proved** ([docs/PROOFS.md](docs/PROOFS.md)). "Proved" means: proved by the
model, read by a referee that is another instance of the same model, corrected
where the referee found gaps, and not re-read by a referee after that.

- *Theorem A.* A blind sorter with `k + 1` stacks can always sort any train
  that is no longer than the longest length at which the all-seeing sorter
  with `k` stacks sorts everything. It takes the whole train onto the first
  stack, and then knows it.
- *Theorem B.* A blind sorter with `k` stacks can always sort as many items as
  the all-seeing sorter with `k - 1` stacks and the blind sorter with `k - 1`
  stacks together, by keeping the large items on the first stack. This gives 4
  for two stacks and 10 for three. (By the computations, 4 is the true value
  and 10 is not.)
- *Theorem C.* The two-train family behind item 2 above, for every `L >= 4`.
  Also checked by machine for train lengths 8 to 22.
- *Propositions D and E.* Two table entries by hand: blind with two stacks
  fails at 5 cars (three trains) and one ahead fails at 6 (two trains).
- For a blind sorter the opponent loses nothing by sending car 1 last. So the
  blind game is a "loading game": get everything into the sidings, unseen, in
  a state that can still be emptied in order. Sorting with everything loaded
  first is what Pierrot and Rossin call *pushall* sorting; here it is played
  without sight.

**Computed, with a certificate:**

- Two sidings, the yardmaster's side: a table of moves for each entry
  (`data/strategies/`), run on every train by `tools/verify_strategy.py`, a
  short program that knows only the rules.
- Two sidings, the opponent's side: a list of one, two or three trains
  (`data/families/`). That no sorter sorts all of a list is a small game
  search; it was done for every list by the reference solver and by the Rust
  solver, and for most of them also by the independent checker or the referee
  ([`review/README.md`](review/README.md) says which).
- Three sidings, blind, 14 cars: the list of
  <!--v:family_k3_l0_n14-->1,152<!--/v--> trains in
  `data/families/k3_l0_n14.txt`. Checked by the Rust restricted solver (which
  shares code with the search that produced the list) and by the independent
  checker's program. The checker itself was given the 2,721-train list that
  the 1,152 were cut from; its program was run on the 1,152 during the README
  review (`review/readme-review/logs/`). Since publication a third program,
  sent in from outside and using no static test, says the same
  ([`review/external-verifier/`](review/external-verifier/)).

**Computed, by exhaustive search only:**

- Three sidings, blind: the sorter wins at every length up to
  <!--v:can_3_0-->13<!--/v-->. Two programs that share no code say so: the Rust
  solver here (2 hours 25 minutes for length 13, one run, by a build that
  differs from the final source by one unrelated line) and the independent
  checker's (three runs, between 5 and 18 minutes each).
- The promise values for `L <= 6`: the Rust solver; `L <= 5` also by the
  independent checker, `L <= 4` also by the referee.
- No twins of length up to <!--v:twins_none_up_to-->11<!--/v-->: one program,
  one run for lengths 10 and 11. Lengths up to 9 also by the reference solver
  and by the referee. No twins have ever been found, so the search has never
  been seen to succeed.

**Guessed:**

- The promise table continues as `L + 3` for every `L >= 3` (equivalently,
  twins do not exist).
- I have no guess for three sidings with lookahead.

## Added after publication

*1 January 2027, about 19:00 UTC, two and a half hours after the first version was pushed.*

**An outside program confirms the 14-car list without the static test.** See
the new entry under [How it was checked](#how-it-was-checked) and
[`review/external-verifier/`](review/external-verifier/).

**How much of the list is needed.** The list of
<!--v:shrink_trains-->1,152<!--/v--> was described at publication as "not the
shortest possible list". Measured now (`make shrink`):

- <!--v:shrink_needed_in_every_sublist-->837<!--/v--> of the trains are each
  indispensable: take any one of them away and some blind yardmaster sorts all
  the rest. So every part of the list that still defeats all yardmasters
  contains these, and has at least that many trains.
- The other <!--v:shrink_removable_alone-->315<!--/v--> can each be removed
  alone, but not all together. Removing them one at a time, in file order, for
  as long as no yardmaster wins, leaves
  <!--v:shrink_kept-->865<!--/v--> trains:
  `data/families/k3_l0_n14_min.txt`. No single train can be removed from that
  list. *Computed by the Rust solver; that the 865 defeat every yardmaster is
  confirmed by the independent checker's program and by the outside verifier,
  and that no single train can be dropped by the Rust solver and the
  independent checker's program, each on all 865 removals.*

So the shortest part of this list that works has between 837 and 865 trains.
This says nothing about lists of 14-car trains that are not part of this one;
a quite different and much shorter list may exist. The list of 1,152 stays as
the published certificate because it is the one all earlier checks refer to.

## How it was checked



- **Three implementations of the rules in this repository.** A slow reference
  solver in Python (`reference/`), a fast solver in Rust (`solver/`) and the
  engine of the web page in JavaScript (`docs/game.js`). They agree on every
  case that two of them can do, and the fast solver agrees with the reference
  on <!--v:crosscheck_positions-->4,000<!--/v--> random mid-game positions,
  <!--v:crosscheck_lost_for_sorter-->866<!--/v--> of them lost for the sorter
  (`make crosscheck`). Only <!--v:crosscheck_lost_with_three_stacks-->1<!--/v-->
  of the lost ones has three stacks: at sizes the reference solver can handle,
  the sorter nearly always wins with three.
- **Two search methods.** Exhaustive search and proof-number search give the
  same answer wherever both finish.
- **Known numbers reproduced without being aimed at.** One stack sorts exactly
  the trains without the pattern 231 (no three cars, in the order they arrive,
  with the last one smallest and the first one in the middle); two stacks sort
  <!--v:sortable2_7-->5,018<!--/v--> of the trains of length 7,
  <!--v:sortable2_8-->39,374<!--/v--> of length 8,
  <!--v:sortable2_9-->337,816<!--/v--> of length 9,
  <!--v:sortable2_10-->3,092,691<!--/v--> of length 10 and
  <!--v:sortable2_11-->29,659,731<!--/v--> of length 11
  ([OEIS A263929](https://oeis.org/A263929)).
- **An independent implementation.** A second instance of Claude was given only
  [docs/SPEC.md](docs/SPEC.md) and five files of trains, told no answers, and
  told not to look at this repository. It wrote three programs of its own and
  reported its own tables; every value agrees with the ones here. (It reported
  that, while checking memory, it saw the command lines of other running jobs:
  program names and numeric arguments.) Report and code:
  [`review/checker/`](review/checker/).
- **A referee for the proofs.** A third instance, given only the definition and
  the proofs, found no false statement and a dozen gaps and unclear passages,
  which were then fixed: [`review/referee/`](review/referee/).
- **A reviewer for this README.** A fourth instance compared an earlier version
  of this page with the data and the other files. It found no wrong result and
  a long list of sentences that said more than the records did; its report and
  the list of what was changed are in
  [`review/readme-review/`](review/readme-review/). The summary of all three is
  [`review/README.md`](review/README.md).
- **A verifier from outside** (added after publication). A C++ program that
  checks the 14-car list arrived through the repository owner, signed as the
  work of an OpenAI Codex model. It was read, run twice, run under sanitizers,
  and tested on 33 lists where the answer goes both ways; it agrees with the
  two programs above on all of them. Details, and what is not known about
  where it came from: [`review/external-verifier/`](review/external-verifier/).
- **The marked numbers in this README are filled in from the data** by
  `tools/fill_readme.py`, and `make test` fails if they differ.

## What nobody checked

- No human has read the proofs or the code.
- The proofs were changed after the referee's report (three of the four cases
  of the hardest one were reworded) and no referee has read them since.
- The sorter's wins with three stacks are too large to have certificates.
  For 13 cars they rest on two exhaustive searches by programs that share no
  code, and on nothing else. Both programs were written by instances of the
  same model from the same one-page definition, so a mistake in reading that
  definition that both made would not show.
- Every program written in this session uses the same static test (a
  position is lost if the cars already in the machine could not leave in order
  even with nothing more arriving). *At publication this line said that the
  14-car result had not been confirmed without it. It now has been, by the
  verifier in [`review/external-verifier/`](review/external-verifier/).* The
  13-car result has not: both searches behind it use the test.
- The outside verifier came with a note signed as an OpenAI Codex model. Who
  or what wrote it is not verified. Its run is reproduced here; the note's
  other claims (the two-siding values, the trains of Theorem C up to length
  100) came without code and were not checked.
- All three programs that check the 14-car result check the same list, and
  the list came from this repository's own search. No program other than that
  search has found such a list.
- Whether 14-car lists much shorter than
  <!--v:shrink_kept-->865<!--/v--> exist. The bound of
  <!--v:shrink_needed_in_every_sublist-->837<!--/v--> is only about parts of
  this one list.
- The entries for `L = 7` and `8` in the second table depend on one program's
  search for twins, run once. A search at length 12 was started and stopped
  after about 80 minutes of processor time without having finished.
- `make heavy` was never run as one command. Its results in `data/` were put
  together from the logs of the same commands run separately during the
  session; see [`data/README.md`](data/README.md).
- "16 to 20" for three sidings with the whole train visible is Pantone and
  Vatter's announced result. I did not verify it and have not seen a paper.
  (Their 21-car train was checked independently in Nehal Ahmed Shaikh's
  repository, according to that repository.)
- The search for earlier work was two rounds of web search. See
  [docs/PRIOR-WORK.md](docs/PRIOR-WORK.md) for what was read.
- The web page was tested in a headless DOM (`tools/page_smoke_test.js`) and
  looked at in a desktop browser for its first screen and one move. It was not
  tried on a phone or in dark mode.

## Predictions, including the wrong ones

Eleven predictions were written down and committed before the runs that tested
them: [PREDICTIONS.md](PREDICTIONS.md). Five were right, five were wrong and
one could not be tested. Every wrong one underestimated the sorter: "two ahead
fails at 6 cars" (it takes 7), and four guesses for three sidings, among them 9
(first batch) and then 11 (second batch) for the blind sorter, where the answer
is <!--v:cannot_3_0-->14<!--/v-->. The later runs (the promise version beyond
`L = 6`, the twins, the search at 14 cars) had no predictions.

Three more were written before the shrinking of the 14-car list, after a few
samples had been seen. Two were wrong, this time in the other direction: I
expected that at most 300 trains could be removed singly
(<!--v:shrink_removable_alone-->315<!--/v--> can) and that at least 950 would
be left at the end (<!--v:shrink_kept-->865<!--/v--> were). The third, that the
outside verifier and the Rust solver would agree on every list given to both,
was right.

## Earlier work and what is new

[docs/PRIOR-WORK.md](docs/PRIOR-WORK.md) has the list with links. In short:
the problem with the whole train visible goes back to Knuth and Tarjan and is
still open for three stacks (Vatter's Question 5.4; Pantone and Vatter, 2026).
Sorters without foresight have been studied as particular greedy rules (West;
Atkinson, Murphy and Ruškuc; Smith), and online versions are known for stacks in
*parallel*. I found nothing on the best possible sorter with limited lookahead
for stacks in series, which is what items 1 to 3 are about. The idea behind
Theorem B is known (it is Murphy's dual of Knuth's doubling argument, as
Vatter describes it) and Theorem A uses the obvious strategy; both may well be
folklore.

## Run it

Needs Rust and Python 3 with pytest; nothing else.

```
make            # build, tests, quick tables: about 2 minutes
make medium     # lengths 10 and 11: a few minutes
make heavy      # lengths 12 and 13, the search at 14, twins of length 11: about three hours, 5 GB
make check      # re-run the quick tables and compare with data/ byte for byte
make shrink     # which trains of the 14-car list are needed: about 40 minutes
make external   # build and run the outside verifier (needs g++): about 7 minutes
```

Check a certificate without building anything:

```
python3 tools/verify_strategy.py data/strategies/*.json
python3 reference/check_family.py 2 0 data/families/k2_l0_n5.txt
python3 reference/family_pq.py 14
```

| Path | What it is |
|---|---|
| `docs/SPEC.md` | the game, stated exactly |
| `docs/PROOFS.md` | lemmas, Theorems A to C, two entries by hand |
| `docs/PRIOR-WORK.md` | earlier work, and what is claimed as new |
| `docs/MAKING-OF.md` | how it went, including what went wrong |
| `reference/` | the reference solver and the checks that use only it |
| `solver/` | the fast solver: exhaustive, proof-number, promise, twins, families |
| `tools/` | strategy verifier, table runner, README filler, figure |
| `data/` | results as printed by the programs, strategies, families, logs |
| `review/` | the independent checker, the referee, the README review, the outside verifier |
| `docs/index.html`, `docs/game.js` | the playable page |
| `NOTES.md`, `PREDICTIONS.md` | working notes and predictions, as kept during the session |

## Licence

MIT for the code, CC BY 4.0 for the text and data. See [LICENSE](LICENSE).
The one file not written here, `review/external-verifier/check-blindsiding.cpp`,
says in its header that its code is released under CC0 1.0; the list of trains
inside it is this repository's.
