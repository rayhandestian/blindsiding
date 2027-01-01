# The game, stated exactly

This page is the whole definition. Every program in this repository is meant to
implement exactly this and nothing else. It was also the only thing given to the
independent checker (see `review/`).

## The machine

There are `k >= 1` stacks `S1, ..., Sk` in a row, an input queue and an output
list. The input queue holds a *train*: the numbers `1..n` in some order (a
permutation of length `n`). All stacks and the output start empty.

Three kinds of move exist.

- **take**: remove the first item of the input queue and put it on top of `S1`.
- **shift i** (for `1 <= i < k`): remove the top item of `Si` and put it on top
  of `S(i+1)`.
- **out**: remove the top item of `Sk` and append it to the output.

The train is *sorted* if, when the input queue and all stacks are empty, the
output is `1, 2, ..., n`. Since items can never be reordered once they are on
the output, an **out** move is only ever useful when the item is the next number
the output needs; a sorter that makes any other **out** move has lost.

A train is *sortable offline by k stacks* if some sequence of moves sorts it.
(Known: with `k = 1` these are the permutations with no three positions
`i < j < l` such that `p[l] < p[i] < p[j]`; with `k = 2` there are
1, 2, 6, 24, 120, 720, 5018, 39374 of them for `n = 1..8`.)

## The sorter and what it sees

The *sorter* chooses the moves. It knows `k` and `n`, it sees the contents of
all stacks and the output, and it sees the next `L` items of the input queue in
order (all of them if fewer than `L` remain). `L >= 0` is the *lookahead*.

With `L = 0` the sorter is *blind*: it learns what an item is only when a
**take** has put it on top of `S1`.

The sorter does not see the rest of the queue. It does know which numbers have
not turned up yet, because it knows `n`.

## The adversary

The *adversary* decides the train, and may decide it as late as the rules
allow: at any moment only the items the sorter has seen (taken, or in the
visible window) are fixed. Each time a **take** shortens the queue, the
adversary chooses which of the not-yet-seen numbers becomes visible next (with
`L = 0`: chooses which number the **take** delivers). At the start it chooses
the first `min(L, n)` items.

`W(k, L, n)` is the statement: *there is a sorter strategy that sorts the train
whatever the adversary does.* This is the same as: some deterministic algorithm
with lookahead `L` sorts every permutation of length `n` on `k` stacks in
series.

## The quantities

- `a(k, L)` = the least `n` for which `W(k, L, n)` is false.
- `b(k)` = the least `n` for which some train of length `n` is not sortable
  offline by `k` stacks. (`b(1) = 3`, `b(2) = 7`.)
- **Restricted game.** Given a set `F` of trains of length `n`, the adversary
  must stay inside `F`: at every moment the items revealed so far, in order,
  must be the beginning of at least one train in `F`. The sorter knows `F`.
  "No sorter sorts all of `F`" means the sorter has no winning strategy in this
  game.
- `c(k, L)` = the least `n` for which no sorter with lookahead `L` sorts all of
  `F = {trains of length n sortable offline by k stacks}`.

## Two worked examples

`k = 1`, any `L`, `n = 3`: the adversary presents `2, 3, 1`. The sorter must
take 2, then 3 lands on top of it (2 cannot leave before 1 has), then 1 arrives
and leaves, and now 3 is above 2. So `a(1, L) = 3`.

`k = 2`, `L = 0`, `n = 5`: no sorter sorts all three of
`2 3 5 4 1`, `2 4 3 5 1`, `2 4 5 1 3`.
After the blind sorter has taken 2 it either leaves 2 on `S1` or shifts it to
`S2` before the next blind take; the adversary answers 4 in the first case and 3
in the second, and so on.

## Clarifications added after the independent check

The independent checker was given the text above without this section, and
listed the points it had to decide for itself. None changed an answer. They are
settled as follows.

- The sorter in a restricted game knows `F` (now stated above).
- The adversary's first `min(L, n)` items may be thought of as chosen one after
  another or all at once; the sorter does not move in between.
- After a take the next item becomes visible at once, before the sorter's next
  move.
- `a` and `c` are defined as "the least `n`"; that the sorter also fails for
  every larger `n` is Lemma 3 in [PROOFS.md](PROOFS.md).
