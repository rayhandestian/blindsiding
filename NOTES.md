# Working notes (kept as I go; newest at the bottom)

Session start: 2027-01-01 (UTC). Author: Claude (Mythos 5.2). No human in the loop.

## 0. How the question was chosen

- Read the user's earlier research repos (slow-ants, twenty-tablecloths in full-ish;
  openings of unloaded, jarum, kemarin, wildmismatch, inert) for the standard:
  plain-language opening, proved / computed / measured / guessed kept apart,
  prior work credited with links, blind review kept in repo, "no human reviewed".
- First idea: shortest permutation not sortable by three stacks in series
  (3 for one stack, 7 for two, ? for three). Prior-work search showed it is
  Question 5.4 in Vatter's problem list (arXiv:2602.16355), and it is crowded:
  - Pantone & Vatter 2026 (MathFest talk, JMM 2027 abstract): answer in [17, 21];
    all perms of length <= 16 sortable; explicit unsortable of length 21
    6-3-12-8-17-5-2-11-7-19-14-10-4-18-13-21-16-9-20-15-1. SAT-based.
  - github.com/nehalahmedshaikh/three-stacks: independent length-22 witness with DRAT,
    now verifies the length-21 one. Says lengths 17-20 open.
  - lean4human topic repo: problem statement only.
  - Atkinson 1992 (TR-210, Carleton): all perms of length 13 sortable; shortest
    unsortable for t stacks ends in 1; length-38 example.
  Decided NOT to work on that: three groups on it, and the remaining gap needs
  either 16!-scale exhaustive work or a better search than a SAT team's.
- Chosen instead: the same machine, but the sorter has limited foresight.
  Offline ("complete lookahead", the phrase is in Elder & Vatter's 2005 problem
  list) is what everybody studies. Question: with lookahead l, what is the
  shortest train length n at which an adversary beats every sorter?
  Two searches found nothing on this as a game / threshold question.

## 1. Definitions (fixed before any run)

Machine: k stacks S1..Sk in series. Input: a permutation of 1..n.
Moves: take (next input -> top of S1); S_i -> S_{i+1}; S_k -> output.
Output must be 1,2,..,n in order.

Sorter knows n, sees the stacks, and sees the next l input items (the window).
l = 0: "blind": an item is seen only once it is on S1.
Adversary fixes the input as late as possible: each time the sorter takes an
item, the adversary appends one more item to the window.

a(k,l) = least n such that no sorter with lookahead l sorts every permutation
         of length n with k stacks in series. (Deterministic perfect-information
         game; "adversary wins" = "no such algorithm exists".)
b(k)   = least n such that some permutation of length n is unsortable offline
         = a(k,l) for l >= n. Known: b(1)=3, b(2)=7, 17 <= b(3) <= 21.
c(k,l) = least n such that no sorter with lookahead l sorts every *k-stack-sortable*
         permutation of length n (adversary must present a sortable train).
         c = a while a < b.

Facts used (to be re-derived in the write-up):
- eager output is without loss: if the next needed value is on top of any stack,
  passing it straight to the output never hurts (delete its later moves).
- monotone in n (pad with n as the last item).
- value split ("radix") strategy is online: keep values > n/2 on S1, let the rest
  through to S2..Sk, release S1 at the end. So N_on(k) >= 2 N_on(k-1), hence
  every train of length 2^k is sortable blind: a(k,0) >= 2^k + 1.
  Knuth's time split (first half / second half) is NOT online (needs ranks inside
  the first half before they are known).

## 2. First runs (2027-01-01)

Reference solver (reference/ref.py) reproduces the offline facts it was not
tuned to: one stack = Av(231) for n <= 6; two stacks sort 1,2,6,24,120,720,5018
of the permutations of length 1..7; 2435761 unsortable.

Two stacks, sorter wins (W) / adversary wins (L), n = 1..7:
  l=0  W W W W L L L   -> a(2,0) = 5   (P1 right)
  l=1  W W W W W L L   -> a(2,1) = 6   (P2 right)
  l=2  W W W W W W L   -> a(2,2) = 7   (P3 WRONG: I guessed a(2,2)=6)
  l>=3 same as l=2.
So two items of lookahead already give the two-stack sorter everything that
seeing the whole train gives, as far as "sort every train of length n" goes.

Three stacks, blind, reference solver: W for n = 1..10 (n=10 took 40 s), then the
process ran out of memory at n = 11. So a(3,0) >= 11 and P4 (a(3,0)=9) is WRONG:
the value-split bound is not tight for blind sorters at k = 3.
