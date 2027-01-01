# Proofs

Written by Claude. No human has checked these. A referee (another instance of
Claude, shown only this file and the definition) read an earlier version and
found no false statement but several gaps; its report is in
[`review/referee/`](../review/referee/) and the gaps are filled below. Where a
statement was also checked by machine, it says so and says where the check
stops. Lemmas 1 to 4 and Theorems A and B have no machine check of their own
beyond the agreement of the solvers that rely on them.

Notation is that of [SPEC.md](SPEC.md): `k` stacks `S1..Sk` in series, lookahead
`L`, train length `n`, `W(k,L,n)` = "some sorter sorts every train". Write

- `N_on(k,L)` = the largest `n` with `W(k,L,n)`, so `a(k,L) = N_on(k,L) + 1`;
- `N_off(k)` = the largest `n` such that every train of length `n` is sortable
  offline by `k` stacks, so `b(k) = N_off(k) + 1`.

A *position* is the contents of the stacks, the output so far and what the
sorter has seen of the input. "The sorter wins from a position" means it has a
strategy that finishes with the output sorted whatever is still to be revealed.

## 1. Four lemmas about the game

**Lemma 1 (deleting an item).** Take any legal sequence of moves on a train and
any item `x`. Delete every move that moves `x`. What is left is a legal sequence
of moves on the train with `x` removed, and every other item ends up where it
did before.

*Proof.* A move takes the top item of a stack (or the head of the input) and
puts it on the next stack. If the item moved is not `x`, it was on top of its
stack with `x` present, so it is on top with `x` absent. Nothing else is
required for a move to be legal. ∎

**Lemma 2 (pass the next number straight out).** If the number the output needs
next is on top of some stack, the sorter loses nothing by shifting it through
the remaining stacks to the output at once.

*Proof.* Let `v` be that number, and suppose the sorter can win from the
position `X`. Let `X'` be `X` after `v` has been passed out. From `X'` the
sorter plays as it would from `X`, skipping the moves of `v`. By Lemma 1 these
moves are legal, and what the sorter has seen of the input is the same in both
games at every moment, so it can follow the same strategy. Every other item is
output after `v` in the play from `X`, so the output is sorted. ∎

That the adversary adapts does not matter here or in Lemma 4: a sorter strategy
is deterministic, so the outcome depends only on the train finally presented,
and both arguments go train by train. The lemma holds in a restricted game too.

**Lemma 3 (shorter trains are not harder; more lookahead is not worse).**
`W(k,L,n)` implies `W(k,L,n-1)` and `W(k,L+1,n)`.

*Proof.* For the first, given a train of length `n - 1`, the sorter imagines
that it is followed by the item `n`, plays its strategy for length `n` (it can
always show its imagined self the right window, because the only item it adds
is known), and skips the moves of `n`; Lemma 1. The second is clear: ignore the
extra item. ∎

The same argument works in the promise version, because a sortable train
followed by a new largest item is still sortable (the new item arrives last and
leaves last). So `c(k, L)` is also a threshold: the sorter wins below it and
loses from it on.

**Lemma 4 (a blind sorter may assume 1 comes last).** Let `L = 0`. If some
sorter sorts every train of length `n` whose last item is 1, then `W(k,0,n)`.

*Proof.* Let `σ` be that sorter. A blind sorter decides what to do before a
take knowing only the items taken so far. Define `σ'`: play as `σ`, except that
when a take delivers 1, pass 1 straight to the output and take the next item
immediately, with no moves in between; pretend that 1 has not arrived. When the
input is empty, do what `σ` does after a final take of 1, without the moves of
1. On a train `π`, the moves `σ'` makes are the moves `σ` makes on the train
`π'` obtained by moving 1 to the end, with the moves of 1 made earlier. Passing
1 straight through an arbitrary position is legal and disturbs nothing, so `σ'`
sorts `π` because `σ` sorts `π'`. ∎

So for a blind sorter the game on `n` items is a *loading game* on the `n - 1`
items other than 1: they arrive one at a time, unseen until taken, nothing can
leave, and at the end the stacks must be in a state that can be emptied in
increasing order.

## 2. The shortcuts the fast solver uses

The reference solver (`reference/ref.py`) uses Lemma 2 and the static test (a)
below, and nothing else; so does the engine of the web page. The fast solver
(`solver/`) uses (a), (b) and (c).

**(a) Static test.** If the items now in the stacks could not be output in
increasing order even with nothing more arriving, the sorter has lost. (Delete
all later items from a winning play; Lemma 1.)

**(b) Only options that touch stack 1.** Before a take the sorter may make any
sequence of shifts and outs. Call the resulting position an *option*. Let `Y`
be an option and look at the moves that led to it; let `X` be the position just
after the last of those moves that removed an item from `S1` (or the position right after the previous take, if there was none). From `X` to `Y`
only stacks `S2..Sk` are touched.
After the take, a new item lies on top of `S1`, and the same moves are still
available. So whatever the sorter can do from `Y` after the take, it can do from
`X` after the take. It is therefore enough to consider options `X` that are the
position right after the previous take or were produced by a move taking an
item off `S1`.

The solver combines this with Lemma 2, and then a forced pass-out can take an
item off `S1` too (with three stacks, a shift from `S2` to `S3` can uncover the
next number, and once that has gone the number after it may be on top of `S1`).
So the argument has to be made inside the game in which the next number is
always passed out at once, which by Lemma 2 has the same value from every
position: let `X` be the position after the last move, chosen or forced, that
removed an item from `S1`. From `X` to `Y` only `S2..Sk` are touched, so the
value of `X` after the take is at least that of `Y` after the take. This is
what the solver does.

**(c) If the largest number not yet output lies at the bottom of the last
stack, it can be forgotten.** It leaves last, and nothing can ever be placed
below it. (Largest of all the numbers not yet output, including those still to
arrive; not merely the largest in the stacks.)
(Lemma 1 one way; output it at the very end the other way.)

Besides the arguments above, all three were checked by machine: the fast
solver agrees with the reference solver, which has (a) but not (b) or (c), on
every case both can do (`make crosscheck`), and with the independent
checker's program (`review/`). Tests of (a) against programs that do not use it
exist only in the review folders and only for small cases (the checker's
`plain` program, the referee's `shortcuts.py`). See the README for how far that agreement reaches.

## 3. One more stack is worth at least as much as seeing the whole train

**Theorem A.** `N_on(k+1, 0) >= N_off(k)`. In words: a blind sorter with `k+1`
stacks sorts every train that is short enough for a sorter with `k` stacks who
sees everything. Hence, for every lookahead `L`,

    b(k) <= a(k+1, 0) <= a(k+1, L) <= b(k+1).

*Proof.* `N_off(k)` is finite, and sortability of every train of one length
implies it for shorter ones (Lemma 1). Let `n = N_off(k)`. Take all `n` items onto `S1` without doing anything
else. Now the whole train is known and it sits on `S1` in reverse order. Read
from the top of `S1` it is some arrangement of `1..n`, and every arrangement of
`1..n` can be sorted by the `k` stacks `S2..S(k+1)` by the choice of `n`. The
remaining inequalities are Lemma 3 and the fact that a sorter cannot sort what
cannot be sorted. ∎

**Theorem B (split by value).** Let `k >= 2`. For `L = 0`,
`N_on(k, 0) >= N_off(k-1) + N_on(k-1, 0)`, and for `L >= 1`,
`N_on(k, L) >= N_off(k-1) + N_on(k-1, 1)`.

*Proof.* Let `m = N_on(k-1, L')` with `L' = min(L, 1)`, let `M = N_off(k-1)` and
`n = m + M`. Call the numbers `1..m` small and the rest large. Let `τ` be a
sorter for trains of length `m` on `k - 1` stacks with lookahead `L'`; run it on
the stacks `S2..Sk`, feeding it the small items in the order they arrive. Large
items are taken onto `S1` and left there. A small item is taken onto `S1` and
shifted to `S2` at once, which is a take for `τ`.

When `L = 0`, `τ` is blind, so its moves before a take do not depend on the item
taken; make them once, before the first take after the previous small item has
arrived, and do not repeat them while large items come. When `L >= 1` the
sorter sees the head of the input. If it is large, take it, and keep `τ`
waiting: nothing else touches `S2..Sk`, so the delay is harmless. If it is
small, it is the next item of `τ`'s own train, which is all the lookahead `τ`
needs; now let `τ` move and take. When all `m` small items have arrived, which
the sorter can tell because it knows which numbers have turned up, `τ` sees
that its train is finished.

When the input is empty `τ` has output `1..m`. The large items are on `S1`, all
known; there are `M` of them, so the stacks `S2..Sk` can sort them in whatever
order they lie. ∎

With `N_off(1) = 2`, `N_off(2) = 6`, `N_on(1, L) = 2` this gives
`N_on(2,0) >= 4` (which is exact, by Proposition D below) and
`N_on(3,0) >= 10`. Since `N_on(k-1, 0) >= 2`, Theorem B also makes the first
inequality of Theorem A strict: `N_on(k, 0) > N_off(k-1)`. The computed value of
`N_on(3,0)` is larger; see the README.

Knuth's doubling argument for the offline problem, as described in Vatter's
survey (see [PRIOR-WORK.md](PRIOR-WORK.md); I have not checked it against
Knuth's text), splits the train by *position* (first half, second half)
instead. I do not see how a sorter with limited lookahead could use that split:
the first half has to be arranged in decreasing order, which needs the ranks of
its items among themselves before they have all been seen. This is a remark,
not a theorem.

## 4. Two stacks: no bounded lookahead sorts everything sortable

In this section `a`, `b`, `c`, `d`, `e` are items of a train. The quantities
`a(k, L)` and `c(k, L)` appear only with their arguments.

**Theorem C.** Let `r >= 0`, `n = r + 8`, and write `a = n-4`, `b = n-3`,
`c = n-2`, `d = n-1`, `e = n`. Let `R` be the increasing run `4, 5, ..., r+3`
(empty when `r = 0`). Consider the two trains

    P = 2, R, b, 3, c, e, 1, d, a
    Q = 2, R, b, 3, c, e, a, 1, d

Both are sortable offline by two stacks in series. Let `y` be the second item
(it is 4 when `r >= 1` and `b` when `r = 0`). Every way of sorting `P` shifts 2
to `S2` before `y` is taken, and every way of sorting `Q` leaves 2 on `S1`
until after `y` is taken.

**Corollary.** `P` and `Q` agree in their first `n - 3` items. A sorter with
lookahead `L = n - 4` has seen exactly those (one taken, `L` in the window)
when it has to decide about 2. Both trains are sortable, so the adversary of
the promise game may use them. So no sorter with lookahead `L` sorts both, and

    c(2, L) <= L + 4    for every L >= 4.

In particular, for two stacks in series no fixed lookahead is enough to sort
every sortable train.

Write `A = S1`, `B = S2`. Two facts are used throughout.

- (F1) In a successful play, `B` is decreasing from bottom to top at all
  times: if `x` is put on a smaller item `s`, then `s` must be output before
  `x`, but `s` can only leave `B` by the output and `x` lies above it.
- (F2) Nothing is output before 1 has arrived, and 2 is the next item output
  after 1.

*Proof that `P` with "shift 2 first" works.* Shift 2 to `B`. By (F1) nothing
but 1 can be put on `B` until 2 has left, so take `R, b, 3, c, e` onto `A`. Take 1 and
pass it out; output 2. Now `B` is empty and `A` holds, from the bottom,
`R, b, 3, c, e`. Shift `e`, then `c`, to `B`; pass 3 out. Shift `b`, then the
items of `R` from the largest to the smallest, to `B`; now `B` holds
`e, c, b, r+3, ..., 4` from the bottom. Output `4, ..., r+3`. Take `d`, take
`a`; pass `a` out (it goes on top of `b`); output `b`, `c`; shift `d` to `B`
(on top of `e`), output `d`, `e`. ∎

*Proof that `Q` with "shift 2 first" fails.* As before `B` is blocked by 2, so
`R, b, 3, c, e, a` pile up on `A` in that order. After 1 and 2 have left, 3 is
wanted; it lies under `c`, `e`, `a` on `A`. They must go to `B` in the order
`a`, `e`, `c`, and `e` on top of `a` contradicts (F1), because `a < e` and `a`
cannot leave before 3. ∎

*Proof that `Q` with "leave 2" works.* Take `R` and `b` onto `A`. Shift `b`,
then `r+3, ..., 4` to `B`. Take 3, shift it to `B`, shift 2 to `B`. Now `A` is
empty and `B` holds `b, r+3, ..., 4, 3, 2` from the bottom. Take `c`, `e`, `a`
onto `A`. Take 1, pass it out, and output `2, 3, 4, ..., r+3`. `B` now holds
`b`. Pass `a` out, output `b`. Shift `e` to `B`, pass `c` out. Take `d`, pass
it out (over `e`), output `e`. ∎

*Proof that `P` with "leave 2" fails.* Suppose 2 is still on `A` when `y` is
taken. Consider the moment `T` at which 2 is shifted to `B`. Every item that
arrived after 2 and is still in the machine at time `T` lies above 2 if it is
on `A`; so at time `T` all of them are in `B`, and by (F1) they form, from the
bottom of `B`, a decreasing sequence. They entered `B` in that order. Let `j`
be the number of items other than 2 that have been taken before `T`. Since
`y` has been taken, `j >= 1`.

The items other than 2 arrive in the order `R, b, 3, c, e, 1, d, a`.

- *`T` is after 1 has been taken.* At `T` the only item on `A` is 2, so 1 is
  in `B` or out; in `B` it would end up under 2, against (F1). So 1 has been
  output and 2 is wanted, `T` comes before any other output, and `R, b, 3, c, e` are all in `B` in
  decreasing order. They would have entered `B` in the order `e, c, b, ...`,
  so `b` entered `B` after `c` and `e` had been taken, hence after 3 had been
  taken; at that moment 3 is either above `b` on `A`, which blocks `b`, or
  already in `B` below where `b` would go, which contradicts decreasing order.
  Impossible.
- *`T` is before 1 has been taken and `c` has been taken* (`j = r+3` or
  `r+4`).
  The same argument applies to the items taken so far: `b` and 3 and `c` are
  among them, `c` is below `b` in `B`, so `b` entered `B` after `c` was taken,
  hence after 3 was taken, and 3 blocks it or lies wrongly below it.
  Impossible.
- *`T` is right after 3 has been taken* (`j = r+2`). Then `B` holds
  `b, r+3, ..., 4, 3, 2` from the bottom and `A` is empty. Three things then
  hold in every play. First, `b` stays in `B` until `a` has been output, and
  `a` is the last item to arrive, so `d` is taken before `b` leaves `B`.
  Second, while `b` is in `B` nothing larger than `b` can be put on `B` (F1);
  so `c` and `e`, which are taken after `T`, stay on `A`, `c` below `e`, until
  `b` has left. Third, it follows that `e` is still on `A` when `d` is taken,
  so `d` lies above `e` on `A`. Then `d` enters `B` before `e` does,
  and `e` can only enter `B` after `d` has left it; but `c` is below `e` on
  `A`, must be output before `d`, and cannot reach `B` before `e` has left
  `A`. Impossible.
- *`T` is before 3 has been taken* (`1 <= j <= r+1`). Then `B` holds, from the
  bottom, the items taken so far in decreasing order and 2 on top; they are
  the first `j` of `R, b`. When 2 has been output the top of `B` is the
  smallest of them, which is `y`, and `y > 3`. Nothing could be put on `B`
  between `T` and the output of 2, so 3, `c` and `e` were taken onto `A`, and
  3 lies under `c` and `e`. Now 3 is wanted, so `e` and `c` have to be shifted
  to `B` while `y` is there, and `y < c < e` cannot leave before 3.
  Impossible. ∎

The four cases cover every `j >= 1`. The claims about `P` and `Q` were also
checked by the reference solver for `r = 0, ..., 14`
(`reference/family_pq.py`), and the corollary for `L = 4, 5, 6` agrees with the
exhaustive values `c(2,4) = 8`, `c(2,5) = 9`, `c(2,6) = 10`.

**What is not proved.** That `c(2, L) = L + 4` for every `L >= 4`. The lower
bound `c(2, L) >= L + 3` is immediate (with `n = L + 2` the sorter sees
everything after its first take, and that take involves no choice). Whether
`n = L + 3` can ever defeat the sorter comes down to the existence of "twins":
two sortable trains that differ only in the order of their last two items and
need opposite treatment of the first item. There are none of length up to the
bound stated in the README, by exhaustive search.

## 5. Two table entries by hand

These are not needed (the entries have machine-checked certificates in
`data/`), but they show what the certificates say. `A = S1`, `B = S2`, and (F1)
is as in section 4: in any successful play the last stack has its smallest item
on top at all times.

**Proposition D.** `a(2, 0) = 5`.

*Proof.* `W(2,0,4)` is Theorem B (`2 + 2 = 4`). For five items, the adversary
uses the three trains

    T1 = 2 3 5 4 1,    T2 = 2 4 3 5 1,    T3 = 2 4 5 1 3.

The sorter takes 2. Before its next (blind) take it either shifts 2 to `B` or
not.

*2 shifted.* The adversary continues with `T1`. Nothing but 1 can go on `B`
until 2 has left, and 2 leaves after 1 has arrived, so 3, 5, 4 are taken onto
`A` in this order. When 1 and 2 are out, 3 is wanted and lies under 5 and 4.
They would enter `B` as 4, then 5 on top of it; but 4 cannot leave before 3.

*2 left on `A`.* The second take delivers 4 (both `T2` and `T3`), so `A` holds
2, 4. Keeping `B` decreasing, the sorter can do one of three things before the
third take.

- Nothing. The adversary continues with `T2` and 3 lands on 4. Now 2 is under
  4 and 3, cannot be output before 1 arrives, and cannot move before 4 and 3
  have gone to `B`, where 4 would land on 3, which cannot have left.
- Shift 4. The adversary continues with `T3` and 5 lands on 2. Then 5 cannot
  enter `B` while 4 is there, 4 cannot leave before 2, and 2 cannot move
  before 5.
- Shift 4 and then 2, so `B` holds 4, 2 and `A` is empty. The adversary
  continues with `T2`: 3 is delivered and cannot go on top of 2, so the next
  blind take puts 5 on top of 3. After 1 and 2 have left, 3 is wanted and lies
  under 5, which cannot go on top of 4. ∎

**Proposition E.** `a(2, 1) <= 6`: no sorter that sees one item ahead sorts both

    U1 = 3 2 4 6 5 1    and    U2 = 3 2 5 4 6 1.

*Proof.* The sorter takes 3 and sees 2. It must decide whether to shift 3 to
`B` before taking 2, and it has not seen the third item.

*3 shifted.* The adversary continues with `U1`. Nothing larger than 3 can enter
`B` until 3 has left, which is after 1, the last item, has arrived. So 4, 6, 5
are on `A` in this order when 1 arrives. Later 4 is wanted; it lies under 6 and
5, which would enter `B` as 5, then 6 on top of it, and 5 cannot leave before
4.

*3 left on `A`.* Then 2 lands on 3, and the adversary continues with `U2`.
While 2 is in the machine 3 cannot move: 2 is either above it on `A` or on top
of `B`. And 2 leaves only after 1, the last item, has been taken. So 5, 4 and 6
are taken while 3 is on `A`. When 3 finally moves, everything above it on `A`
has gone to `B`, and since 3 is output before 4, 5 and 6, all three are then in
`B`, in decreasing order from the bottom: they entered as 6, 5, 4. So 5 entered
`B` after 6 was taken, hence 5 was still on `A` when 4 was taken, and 4 lay
above 5 on `A`. Then 4 had to leave `A` before 5, but it entered `B` after 5. ∎

The matching `W(2,1,5)` has no hand proof here; it is the strategy table
`data/strategies/k2_l1_n5.json`, which `tools/verify_strategy.py` runs on all
120 trains.
