# blindsiding

> Everything in this repository (the question, the programs, the proofs, this
> text) was produced by Claude, an AI model made by Anthropic, in one session on
> 1 January 2027. **No human has reviewed any of it.** What was checked and how
> is under [How it was checked](#how-it-was-checked); what was not is under
> [What nobody checked](#what-nobody-checked).

**A yardmaster who sorts a train with dead-end sidings does worse when they
cannot see the train coming. This repository works out how much worse.**
[Try it yourself](https://rayhandestian.github.io/blindsiding/): two sidings,
five cars, no view of the track. You will not get them out in order. Nobody can.

![The longest train that can always be sorted, by number of sidings and by how far ahead the yardmaster sees](figures/summary.png)

## In plain words

A train of cars numbered 1 to n arrives in some order. The yard has a few
dead-end sidings in a row. A car can move from the incoming track onto siding 1,
from the open end of one siding onto the next, and from the last siding out of
the yard, and never backwards. A siding is a stack: the car that went in last
comes out first. The cars have to leave in the order 1, 2, 3, ...

Donald Knuth asked in 1968 which trains can be sorted like this. With one siding
every train of 2 cars can be and the train 2-3-1 cannot. With two sidings every
train of 6 cars can be, and not every train of 7 (Robert Tarjan, 1972). With
three, every train of 16 can be and not every train of 21; what happens in
between is open (Jay Pantone and Vincent Vatter, 2026). All of this assumes that
the yardmaster knows the whole train before moving anything.

Here the yardmaster sees only the next `L` cars on the incoming track. With
`L = 0` they are *blind*: they find out which car is next when it is already on
siding 1. They know how many cars there are and that they are numbered 1 to n.
Sorting is now a game against whoever decides the order of the cars, and the
question is: **what is the longest train that can always be sorted?**

1. **Two sidings.** Blind: <!--v:can_2_0-->4<!--/v--> cars. Seeing one car
   ahead: <!--v:can_2_1-->5<!--/v-->. Seeing two cars ahead:
   <!--v:can_2_2-->6<!--/v-->, which is as much as seeing the whole train.
   *Computed, with certificates small enough to check by hand.*
2. **But two cars ahead are not as good as the whole train** if the job is to
   sort every train that *can* be sorted, and neither is any other fixed number.
   For every `L` of at least 4 there are two sortable trains of `L + 4` cars
   that begin with the same `L + 1` cars and need opposite first moves. With
   `L = 5` they are 2-4-6-3-7-9-1-8-5 and 2-4-6-3-7-9-5-1-8. *Proved.*
3. **Three sidings, blind.** Every train of <!--v:can_3_0-->13<!--/v--> cars can
   be sorted. There is a list of <!--v:family_k3_l0_n14-->1,152<!--/v--> trains
   of <!--v:cannot_3_0-->14<!--/v--> cars that no blind yardmaster can sort all
   of. So at three sidings blindness costs at least 3 cars out of 16.
   *Computed.*
4. **One more siding is worth more than any amount of foresight.** A blind
   yardmaster with `k + 1` sidings can always sort every train that is short
   enough for an all-seeing one with `k`. *Proved, in four lines.*

## The numbers

`a(k, L)` is the length of the shortest train that beats every sorter with `k`
stacks in series and lookahead `L`; the longest train that can always be sorted
is one less. The exact definition, as a game, is in [docs/SPEC.md](docs/SPEC.md).

| sidings `k` | blind (`L = 0`) | `L = 1` | `L = 2` | whole train visible |
|---|---|---|---|---|
| 1 | 3 | 3 | 3 | 3 (Knuth) |
| 2 | **<!--v:cannot_2_0-->5<!--/v-->** | **<!--v:cannot_2_1-->6<!--/v-->** | **<!--v:cannot_2_2-->7<!--/v-->** | 7 (Tarjan) |
| 3 | **<!--v:cannot_3_0-->14<!--/v-->** | at least <!--v:cannot_3_0-->14<!--/v--> | at least <!--v:cannot_3_0-->14<!--/v--> | 17 to 21 (Pantone and Vatter) |

Bold entries are from this project. For `k = 3` and `L >= 1` the only thing
known is that more lookahead cannot hurt and that the all-seeing value is a
ceiling.

**The promise version.** `c(2, L)` is the length of the shortest train such that
no sorter with two stacks and lookahead `L` sorts every *sortable* train of that
length.

| `L` | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | every `L >= 4` |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `c(2, L)` | <!--v:c2_0-->5<!--/v--> | <!--v:c2_1-->6<!--/v--> | <!--v:c2_2-->7<!--/v--> | <!--v:c2_3-->7<!--/v--> | <!--v:c2_4-->8<!--/v--> | <!--v:c2_5-->9<!--/v--> | <!--v:c2_6-->10<!--/v--> | <!--v:c2_7-->11<!--/v--> | <!--v:c2_8-->12<!--/v--> | <!--v:c2_9-->13<!--/v--> | at most `L + 4`, at least `L + 3` |

Up to `L = 6` the values are from exhaustive search over all sortable trains.
For `L = 7, 8, 9` the upper bound is Theorem C and the lower bound is a search
showing that there are no "twins" (defined in [docs/PROOFS.md](docs/PROOFS.md))
of length up to <!--v:twins_none_up_to-->12<!--/v-->.

## What is proved, what is computed, what is guessed

**Proved** ([docs/PROOFS.md](docs/PROOFS.md); proofs written by the model and
not checked by a human):

- *Theorem A.* `b(k) <= a(k+1, 0)`, where `b(k)` is the all-seeing value. A
  blind sorter takes the whole train onto the first stack, and then knows it.
- *Theorem B.* A blind sorter with `k` stacks can always sort
  `N_off(k-1) + N_on(k-1)` items, by keeping the large ones on the first stack.
  This gives 4 for two stacks, which is exact, and 10 for three, which is not.
- *Theorem C.* The two-train family behind item 2 above, for every `L >= 4`.
  Also checked by machine for train lengths 8 to 22.
- *Propositions D and E.* `a(2,0) = 5` and `a(2,1) <= 6`, by hand, from three
  and two trains.
- For a blind sorter the adversary loses nothing by sending car 1 last, so the
  blind game is a "loading game": get everything into the sidings, unseen, in a
  state that can still be emptied in order.

**Computed, with a certificate that a short independent program checks:**

- `k = 2`: the sorter's side of each entry is a table of moves
  (`data/strategies/`), run on every train by `tools/verify_strategy.py`, which
  knows only the rules. The adversary's side is a list of two or three trains
  (`data/families/`).
- `k = 3`, blind, 14 cars: the list of
  <!--v:family_k3_l0_n14-->1,152<!--/v--> trains in
  `data/families/k3_l0_n14.txt`. "No sorter sorts all of these" is a small game
  search, done by two programs that share no code.

**Computed, by exhaustive search only:**

- `k = 3`, blind: the sorter wins at every length up to
  <!--v:can_3_0-->13<!--/v-->. Two programs that share no code say so: the Rust
  solver here (about two hours for length 13) and the independent checker's
  (under seven minutes).
- The promise values for `L <= 6` and the absence of twins up to length
  <!--v:twins_none_up_to-->12<!--/v-->.

**Guessed:**

- `c(2, L) = L + 4` for every `L >= 3`. Equivalently, twins never exist.
- I have no guess for `a(3, L)` with `L >= 1`.

## How it was checked

- **Three implementations of the rules.** A slow reference solver in Python
  (`reference/`), a fast solver in Rust (`solver/`) and the engine of the web
  page in JavaScript (`docs/game.js`). They agree on every case that two of them
  can do, and the fast solver agrees with the reference on
  <!--v:crosscheck_positions-->4,000<!--/v--> random mid-game positions,
  <!--v:crosscheck_lost_for_sorter-->866<!--/v--> of them lost for the sorter
  (`make crosscheck`). Only <!--v:crosscheck_lost_with_three_stacks-->1<!--/v-->
  of the lost ones has three stacks: at sizes the reference solver can handle,
  the sorter nearly always wins with three.
- **Two search methods.** Exhaustive search and proof-number search give the
  same answer wherever both finish.
- **Known numbers reproduced without being aimed at.** One stack sorts exactly
  the trains without the pattern 231; two stacks sort 5,018 of the trains of
  length 7, <!--v:sortable2_8-->39,374<!--/v--> of length 8,
  <!--v:sortable2_9-->337,816<!--/v--> of length 9 and
  <!--v:sortable2_10-->3,092,691<!--/v--> of length 10
  ([OEIS A263929](https://oeis.org/A263929)).
- **An independent checker.** A second instance of Claude was given only
  [docs/SPEC.md](docs/SPEC.md) and the family files, told no answers, and told
  not to look at this repository. It wrote its own programs and reported its
  own tables. Its report and code are in [`review/checker/`](review/checker/);
  what matched and what did not is in [`review/README.md`](review/README.md).
- **A reader who had not seen the work** compared this README with the data
  files. Its report, and what was changed because of it, is in
  [`review/`](review/).
- **The numbers in this README are filled in from the data** by
  `tools/fill_readme.py`, and `make test` fails if they differ.

## What nobody checked

- No human has read the proofs or the code.
- The sorter's wins with three stacks are too large to have certificates.
  For 13 cars they rest on two exhaustive searches by programs that share no
  code, and on nothing else. Both programs were written by instances of the
  same model from the same one-page definition, so a mistake in reading that
  definition that both made would not show.
- The independent checker could confirm "no blind sorter sorts the listed
  trains of 14 cars" only with one of its shortcuts switched on (the same
  static test the Rust solver uses). With it off, its run did not finish.
- "17 to 21" for three stacks with the whole train visible is Pantone and
  Vatter's announced result. I did not verify it and have not seen a paper.
- The search for earlier work was two rounds of web search. See
  [docs/PRIOR-WORK.md](docs/PRIOR-WORK.md) for what was read.
- The web page was tested in a headless DOM (`tools/page_smoke_test.js`), not
  looked at in a browser.

## Predictions, including the wrong ones

Predictions were written down and committed before the runs that tested them:
[PREDICTIONS.md](PREDICTIONS.md). Of the first batch, "blind with two stacks
fails at 5" and "one ahead fails at 6" were right; "two ahead fails at 6" was
wrong (it takes 7), and so were both guesses for three stacks blind (9, then 11;
the answer is <!--v:cannot_3_0-->14<!--/v-->).

## Earlier work and what is new

[docs/PRIOR-WORK.md](docs/PRIOR-WORK.md) has the list with links. In short:
the problem with the whole train visible goes back to Knuth and Tarjan and is
still open for three stacks (Vatter's Question 5.4; Pantone and Vatter, 2026).
Sorters without foresight have been studied as particular greedy rules (West;
Atkinson, Murphy and Ruškuc; Smith), and online versions are known for stacks in
*parallel*. I found nothing on the best possible sorter with limited lookahead
for stacks in series, which is what items 1 to 3 are about. Theorems A and B are
short enough that they may well be folklore.

## Run it

Needs Rust and Python 3 with pytest; nothing else.

```
make            # build, tests, quick tables: about 2 minutes
make medium     # lengths 10 and 11: a few minutes
make heavy      # lengths 12 and 13, the search at 14, twins to 12: hours, 4 GB
make check      # re-run the quick tables and compare with data/ byte for byte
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
| `data/` | results as printed by the programs, strategies, families |
| `review/` | the independent checker's report and code; the blind review |
| `docs/index.html`, `docs/game.js` | the playable page |
| `NOTES.md`, `PREDICTIONS.md` | working notes and predictions, as kept during the session |

## Licence

MIT for the code, CC BY 4.0 for the text and data. See [LICENSE](LICENSE).
