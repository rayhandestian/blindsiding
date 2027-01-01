# Referee report on `docs/PROOFS.md`

Read: `docs/SPEC.md` and `docs/PROOFS.md` only. Nothing else in the repository,
no web. All programs are mine, written from SPEC.md, in this folder.

**Bottom line.** I found no false statement. Every lemma, theorem and
proposition is correct. Nothing needs a new idea; what I found are small gaps
in wording (each with a one- or two-line fill below), one badly phrased fact
(F1), some ambiguities, and a few sentences that overstate what is on the page.
My own programs agree with every claim I could test.

## 1. Verdicts

| Item | Verdict | Remark |
|---|---|---|
| Lemma 1 (deleting an item) | correct as written | induction left implicit; fine |
| Lemma 2 (pass next number out) | correct as written | adaptive adversary does not matter (3.2) |
| Lemma 3 (+ promise version, `c` is a threshold) | correct as written | window bookkeeping checked |
| Lemma 4 (blind: 1 comes last) + "loading game" | correct as written | adaptive adversary does not matter; tested for k = 1, 2, 3 |
| Sec. 2 (a) static test | correct | one-line proof is enough |
| Sec. 2 (b) options that touch stack 1 | correct, **small gap** | domination is valid for every lookahead; the interplay with Lemma 2 is described, not argued (3.5) |
| Sec. 2 (c) forget the largest at the bottom | correct | "largest remaining" is ambiguous (4.3) |
| Theorem A and the chain `b(k) <= a(k+1,0) <= a(k+1,L) <= b(k+1)` | correct as written | |
| Theorem B, L = 0 | correct as written | one sentence is awkward (4.5) |
| Theorem B, L >= 1 | correct as written | lookahead 1 for the sub-sorter is available (3.7); `k >= 2` is not stated |
| (F1) | correct in substance, **badly worded** | used correctly everywhere (3.8) |
| (F2) | correct | "right after" means "next", not "immediately" |
| Theorem C, statement | correct | confirmed by program for r = 0..6 without pruning |
| C: P with "shift 2 first" works | correct as written | checked move by move, r = 0 and r >= 1 |
| C: Q with "shift 2 first" fails | correct as written | |
| C: Q with "leave 2" works | correct as written | checked move by move, r = 0 and r >= 1 |
| C: P with "leave 2" fails | correct, **two small gaps** | cases cover every j >= 1; r = 0, 1 are fine; gaps in 3.9 |
| Corollary `c(2,L) <= L+4`, L >= 4 | correct as written | no off-by-one; confirmed as a game for r = 0..6 |
| "What is not proved" (`c >= L+3`, twins) | correct | reduction to twins is right; no twins for n <= 9 |
| Proposition D, `a(2,0) = 5` | correct as written | all sorter options covered |
| Proposition E, `a(2,1) <= 6` | correct as written | all sorter options covered |

## 2. Machine tests

All single-threaded, under 2 GB.

### 2.1 Theorem C, r = 0..6 (task 2)

`offline2.cpp`: depth-first search over all positions of two stacks for one
train, remembering dead positions. No pruning except that an out is made only
when it is the next number (SPEC). Three modes: unconstrained; first item
shifted off S1 before the second take; first item still on S1 at the second
take. `thmC.py` runs it. Result (1 = sortable):

| r | n | P any | P shift-2-first | P leave-2 | Q any | Q shift-2-first | Q leave-2 |
|---|---|---|---|---|---|---|---|
| 0 | 8 | 1 | 1 | 0 | 1 | 0 | 1 |
| 1 | 9 | 1 | 1 | 0 | 1 | 0 | 1 |
| 2 | 10 | 1 | 1 | 0 | 1 | 0 | 1 |
| 3 | 11 | 1 | 1 | 0 | 1 | 0 | 1 |
| 4 | 12 | 1 | 1 | 0 | 1 | 0 | 1 |
| 5 | 13 | 1 | 1 | 0 | 1 | 0 | 1 |
| 6 | 14 | 1 | 1 | 0 | 1 | 0 | 1 |

Exactly as Theorem C says. The two "0" columns are exhaustive searches (for
r = 6: 12.9 million and 4.7 million positions). The script also asserts that P
and Q are permutations of length n and share exactly n - 3 leading items.

Controls on my own program:
- it reproduces SPEC's counts 1, 2, 6, 24, 120, 720, 5018, 39374 for n = 1..8;
- the same search with the "S2 decreasing" prune gives the same answers for r = 0..6;
- `offline2.cpp` packs a position into 64 bits and is only valid for n <= 14
  (my first attempt to push it to r >= 7 gave nonsense for that reason). A
  second version with string keys (`offline2w.cpp`) gives identical answers and
  identical position counts at r = 2 and r = 5, and with the prune confirms
  the theorem for r = 0..14 (`thmC_f1.py`). r = 7..14 is therefore checked
  only with the prune.

### 2.2 Corollary as a game

`game.py` is a plain solver of the game in SPEC.md (adaptive adversary,
restricted family F, lookahead L; every move tried; no shortcut).
`tests2.py cor`: F = {P, Q}.

| r | n | L = n-5 | L = n-4 | L = n-3 |
|---|---|---|---|---|
| 0..6 | 8..14 | sorter loses | sorter loses | sorter wins |

So the count in the Corollary is right: with L = n - 4 the sorter loses, with
one more it wins. (r <= 4 without any prune and with the S2-decreasing prune,
agreeing; r = 5, 6 with the prune only.)

### 2.3 Propositions D and E, W(2,0,4) (task 3)

From `game.py`:

- `W(2,0,4)` true; `W(2,0,5)` false. So `a(2,0) = 5`.
- F = {T1, T2, T3}, two stacks, blind: **sorter loses**. Each pair of the three
  is won by the sorter, so all three trains are needed. With L = 1 the sorter
  wins on the three.
- F = {U1, U2}, two stacks, L = 1: **sorter loses**. Each alone is won; with
  L = 2 the sorter wins on the pair.
- `W(2,1,5)` true, `W(2,1,6)` false. So `a(2,1) = 6`; this confirms the entry
  that PROOFS.md leaves to a strategy table.

### 2.4 Other tests

- **Lemma 4** (`tests2.py lem4`): "sorter wins on all trains" equals "sorter
  wins on trains ending in 1" for k = 1 (n = 2, 3, 4), k = 2 (n = 3..6),
  k = 3 (n = 4, 5).
- **`c(2,L)` directly** (`tests2.py c`, restricted game on all offline-sortable
  trains, with the S2-decreasing prune): `c(2,0..4) = 5, 6, 7, 7, 8`, and the
  sorter wins for L = 5, n = 8. With the Corollary: `c(2,4) = 8`,
  `c(2,5) = 9`, as PROOFS.md says. Note `c(2,2) = 7 = L + 5`: the restriction
  "L >= 4" in the Corollary is needed, and is there.
- **Twins** (`offline2 twins N`): none for N = 4..9. N = 9 gives
  `c(2,6) >= 10`, hence `c(2,6) = 10` with the Corollary. I have no positive
  control for this search (no twins exist in range); the two forced modes it
  relies on are the ones validated by Theorem C.
- **Shortcuts (a), (b), (c) with Lemma 2** (`shortcuts.py`): a second solver
  using all four agrees with the plain solver on every position the plain
  solver reaches (most of them lost positions): k = 2 with (L, n) = (0,5),
  (1,5), (1,6), (2,6); k = 3 with n = 4 (L = 0, 1) and n = 5 (L = 0, 1, 2).
  About 2 million positions in all, no disagreement.
- `W(3,0,6)` is true, consistent with Theorem A (`N_on(3,0) >= N_off(2) = 6`).

## 3. Details

### 3.1 Lemma 1
Correct. Remark only: "the train with x removed" is not a train in SPEC's sense
(not `1..m`); the lemma is about relative order, and that is how it is used.

### 3.2 Lemma 2, and whether adaptivity matters
Correct. The simulation keeps a virtual position equal to the real one plus
`v`; the sequence of takes is the same, so what is revealed is the same, and
Lemma 1 gives legality. Adaptivity is harmless here and in Lemma 4 for one
reason, which the text could state once: a sorter strategy is deterministic,
so the result of a play depends only on the train finally presented, and the
argument is made train by train (SPEC says the same thing under `W`). The
proof works unchanged in a restricted game (the game behind `c(k,L)`), where a
solver will want it too; this is not said.

### 3.3 Lemma 3
Correct. I checked the window claim: if the real queue has at least L items
left the two windows are equal; if it has m < L left the imagined window is
those m items followed by n, which is known. The promise version is correct
(the imagined train is the real one followed by n, still sortable, so the
imagined adversary stays inside F).

### 3.4 Lemma 4
Correct. Points I checked and found in order: sigma outputs nothing before its
last take, so 1 is always the next number when it arrives; passing an item
from S1 straight through is always legal; sigma's moves before its j-th take
depend only on the first j - 1 items other than 1, which sigma' knows; at the
end Lemma 1 removes the moves of 1.

### 3.5 Section 2 (b)
The domination argument is valid, with any lookahead: at X and at Y the sorter
has seen the same items; after the take the same new item is revealed in both;
from X-after-take the sorter can replay the moves X -> Y (they touch only
S2..Sk and outs, and the new item on S1 is not in their way) and reach
Y-after-take exactly. So "for all adversary answers the sorter wins from Y
after the take" implies the same for X. Nothing depends on L or on F.

Gap: the paragraph proves (b) for the game with free moves, then says in one
line that passing the next number out "can take an item off S1 as well, and
the solver counts that as touching S1". That describes the program; it is not
an argument. Fill:

> By Lemma 2 the game in which the next number is always passed out at once has
> the same value as the free game from every position. Argue (b) inside that
> game: let X be the position after the last move, voluntary or forced, that
> removed an item from S1. From X to Y only S2..Sk are touched, so
> value(X after take) = free value(X after take) >= free value(Y after take)
> = value(Y after take).

The remark is needed for k >= 3: a voluntary shift from S2 to S3 can uncover
the next number v on S2; v goes out, and then v+1 may be on top of S1 and goes
out too. The position before that shift does not dominate the position after
it (after the take, v+1 would be buried). For k = 2 with Lemma 2 in force,
(b) is empty: the only voluntary move is "shift 1". In my tests for k = 3,
n <= 6 (`passout_remark.py`) dropping the remark never changed a value, so I
have no small example where it matters; I could not go further in 2 GB.

Also: "or the starting position, if there was none" should say "the position
right after the previous take" (4.2).

### 3.6 Theorem A
Correct. It tacitly uses that `N_off(k)` is finite and that sortability of all
trains of length n implies it for n - 1 (Lemma 1), and that `N_on` is a
threshold (Lemma 3). Worth one clause.

### 3.7 Theorem B
Correct.

L = 0: tau's moves before its j-th take depend only on the j - 1 small items
seen, so they can be made before the first real take after the (j-1)-th small
item has arrived, and not repeated while large items come. This is what the
text means.

L >= 1: the sub-sorter's lookahead 1 **is** available, because tau can be kept
waiting. After a small item has been handed to tau, tau is not asked for a
move until either the head of the real queue is small (that item is tau's next
item, which is its whole window) or all m small items have arrived (tau's
window is empty, and the real sorter knows this because it knows which numbers
have turned up). Meanwhile large items are taken onto S1. Delaying tau is
harmless since nothing else touches S2..Sk. The text has this in "If it is
large, take it"; it would be clearer to say that tau's moves *after* a take
are also postponed until its next item is at the head.

The reason the bound uses `N_on(k-1, 1)` and not `N_on(k-1, L)` is right: the
real window may be filled with large items.

`k >= 2` is needed and not stated. The numbers `N_on(2,0) >= 4`,
`N_on(3,0) >= 10` follow.

### 3.8 (F1) and (F2)
What is used throughout is: *in a successful play, S2 is decreasing from bottom
to top at all times.* That is true (S2's only exit is the output) and every
use in sections 4 and 5 is a correct use of it.

The statement is hard to read: "An item can be placed on top of a smaller item
in `B` only if that smaller item can never be wanted first, which never
happens here". The smaller item is *always* wanted first, in any train, so
"here" is misleading. And the conclusion "So `B` always has its smallest item
on top" drops "in a successful play" (section 5 restates it correctly) and is
weaker in form than what is then used ("they form ... a decreasing sequence");
the two are equivalent by induction on pushes, but say so. Suggested text:

> (F1) In a successful play, B is decreasing from bottom to top at all times:
> if x is put on a smaller item s, then s must be output before x, but s can
> only leave B by the output and x lies above it.

Twice the text says more than is true: "By (F1) nothing can be put on `B`
until 2 has left" and "By (F1) `B` accepts nothing until 2 has left". 1 can be
put on 2, and is, a few words later. Proposition D has it right ("Nothing but
1").

### 3.9 Theorem C
**Statement, y, empty R.** `y` is right: 4 if r >= 1, `b` if r = 0. I went
through all four proofs with r = 0 (P = 2 5 3 6 8 1 7 4, Q = 2 5 3 6 8 4 1 7)
and r = 1; every place where R is used ("Shift `b`, then `r+3, ..., 4`",
"Output `4, ..., r+3`", "output `2, 3, 4, ..., r+3`", "the first j of `R, b`")
reads correctly with R empty.

**P with "shift 2 first" works; Q with "leave 2" works.** Both sequences are
legal and sort. Checked by hand.

**Q with "shift 2 first" fails.** Correct. (If `d` is also taken before 3 is
freed it lies above `a` and changes nothing.)

**P with "leave 2" fails.** Correct. Cover: j is the number of items other
than 2 taken before T, order `R, b, 3, c, e, 1, d, a`. Bullet 4 is
1 <= j <= r+1, bullet 3 is j = r+2, bullet 2 is j = r+3 or r+4, bullet 1 is
j >= r+5. j = 0 is the excluded hypothesis. Nothing is missing.

- Bullet 1, gap. "Then 1 has been output" is not justified where it stands.
  Fill: at T the only item on A is 2, so 1 is in B or out; in B it would end
  up under 2, against (F1). The rest is right, including the point that 3
  cannot have been output when `b` enters B (no output other than 1 before T).
- Bullet 2. Correct. The heading "`e` or `c` has been taken" is just "`c` has
  been taken".
- Bullet 3, gap. "so `c` and `e` are taken onto `A`, then 1, and `2, 3, ...,
  r+3` are output. `B` holds `b`, `A` holds `c, e` from the bottom, and `d`,
  `a` are still to come" assumes that outputs are made as soon as possible and
  that `d` has not been taken yet. A play need not do that. Either cite Lemma
  2, or note that the argument after it uses only three things that hold in
  every play: `b` stays in B until `a` is output; so `c` and `e` (both larger
  than `b`) stay on A, `c` below `e`, until then; and `d` is taken before `a`.
  With that the contradiction (`d` above `e` above `c`, `c` due before `d`) is
  sound.
- Bullet 4. Correct for r = 0 (then j = 1, B holds `b`, 2) and r >= 1.
  "on top of `y`" should be "into B while `y` is there": when r = 0 the item
  `a` could lie between. The conclusion is the same by (F1).

**Corollary.** P and Q share the first 1 + r + 4 = n - 3 items and differ at
item n - 2. After the first take a sorter with lookahead L has seen 1 + L
items; with L = n - 4 that is n - 3. Before the second take it has either
shifted 2 or not (an out of 2 loses), and Theorem C says each choice loses
against one of the two trains. After the second take it would see the
difference, too late. Then n = L + 4, r = L - 4 >= 0. Correct, and confirmed
as a game (2.2). It would help to say explicitly that {P, Q} is a subset of F,
which is why the restricted adversary may use them.

**"What is not proved".** `c(2,L) >= L+3` is right (with n = L + 2 the sorter
has seen n - 1 items after the forced first take). The twins criterion is
right: with n = L + 3 the sorter knows all but the order of the last two items
when it decides about the first item, and everything after the second take.

### 3.10 Proposition D
Correct. After taking 2 the sorter has two positions to choose from; after 2, 4
on A it has exactly three (A = 2 4; A = 2, B = 4; B = 4 2), as listed. Each
adversary answer is consistent with what has been revealed (T2 and T3 share
2 4). Each of the four dead ends is argued correctly.

### 3.11 Proposition E
Correct. First take forced; then "3 to B or not" are the only two positions
before the second take, and the third item is still unseen. Both branches are
argued correctly. (In the first branch 2 may stay on A below 4, 6, 5; it does
not matter.)

## 4. Unclear, ambiguous or overstated

1. **Preamble.** "Each statement says how it was also checked by machine, and
   where the machine check stops." Not so for Lemmas 1-4 and Theorems A and B:
   no machine check is mentioned for them.
2. **Sec. 2 (b), "the starting position".** Read literally this is the start of
   the game. It must mean the position right after the previous take.
3. **Sec. 2 (c), "largest remaining number".** Must mean the largest number not
   yet output (and, after it is forgotten, the next one, and so on). If read as
   "largest number now in the stacks" the claim is false: a larger item still
   to come must never be put above it, and forgetting it loses that
   constraint.
4. **Sec. 2, "All three were checked in the only way available".** Each of the
   three has a proof on the page (short, but complete apart from 3.5). The
   sentence reads as if agreement of two programs were the only evidence.
5. **Theorem B, L = 0.** "make them before every take, once per small item" is
   hard to parse. Suggested: "make them once, before the first take after the
   previous small item has arrived".
6. **Notation clash in section 4.** `a`, `b`, `c` are items of the train and
   also the quantities `a(k,L)`, `b(k)`, `c(k,L)`; `c(2, L) <= L + 4` stands
   six lines below `c = n-2`. `A`, `B` are the stacks. Rename the items.
7. **(F2) "2 is output right after 1".** Means "is the next item output".
8. **Section 3 title, "worth more than".** Theorem A alone gives "at least as
   much" (`>=`). Strictness follows from Theorem B.
9. **Knuth remark.** The attribution and the claim that the positional split
   "is not available" are stated without proof or reference. It is a remark,
   but it reads as fact. I could not check it (no web).
10. **"`N_on(2,0) >= 4` (which is exact)".** Forward reference to Proposition D.
11. **Claims that point outside the two files.** "checked by the reference
    solver for r = 0, ..., 14", "no twins up to the bound stated in the
    README", "the computed value of `N_on(3,0)` is larger", the certificates
    in `data/`, `make crosscheck`. I was not allowed to look and cannot vouch
    for them. My own runs cover part (section 2).
12. **Sketch versus proof.** Nothing is labelled "proved" that is only a
    sketch. The thinnest places are (a) and (c) in section 2 (one parenthesis
    each; both suffice), the combination of (b) with Lemma 2 (3.5), and
    bullets 1 and 3 of the last proof of Theorem C (3.9).

## 5. What I did not check

- Any file other than the two named: no code, data, README, notes or review
  material of the repository. So nothing about whether the solvers implement
  what PROOFS.md says.
- Theorem C by machine without pruning beyond r = 6 (r = 7..14 only with the
  S2-decreasing prune). For general r the hand proof is the evidence; I
  checked it line by line.
- Theorem B by machine beyond `W(2,0,4)` and `W(2,1,4)`; `N_on(3,0) >= 10`
  rests on the proof.
- Twins beyond n = 9; `c(2,L)` beyond L = 6.
- Whether the remark on pass-outs in (b) is ever decisive (no example found
  for k = 3, n <= 6).
- The Knuth attribution.

## 6. Files in this folder

- `offline2.cpp` (valid for n <= 14), `offline2w.cpp` (string keys): offline
  search for two stacks with the first decision forced; `count`, `twins`.
- `thmC.py`, `thmC_f1.py`: Theorem C runs.
- `game.py`: plain game solver; Propositions D and E, `W(2,0,n)`, `W(2,1,n)`.
- `tests2.py`: Corollary as a game, Lemma 4, `c(2,L)`.
- `shortcuts.py`, `passout_remark.py`: section 2 shortcuts against the plain
  solver.
