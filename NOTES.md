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

## 3. Three stacks, fast solver (2027-01-01)

Fast solver v1 was no faster than Python (29 s at n=10) and died of memory at
n=11: its table of static ("can these stacks still be emptied in order")
results had 27M entries at n=10. v2: static test is an exact DFS with a bounded
lossy cache keyed by pattern; positions in an open-addressing table, 16 bytes
each; largest value at the bottom of the last stack is dropped (inert).
Cross-check against reference: 0 mismatches (but for k=3 every case both can do
is a sorter win, so this says little about losing positions at k=3. TODO:
compare on random mid-game positions).

k=3 l=0: n=10 W (1.63M positions, 15 s); n=11 W (16.4M positions, 190 s).
So a(3,0) >= 12. P8 (a(3,0)=11) WRONG.

Idea that came up while waiting, and is now refuted by the n=11 result:
  blind capacity N_on(k,0) = N_off(k-1) + N_on(k-1,0)
  (keep the big half on S1 until the end and sort it offline with k-1 stacks;
  pass the small half through and sort it blind with k-1 stacks).
  That gives 2+2 = 4 for k=2 (exact) and 6+4 = 10 for k=3, as a LOWER bound.
  It is a valid lower bound, but the sorter does better at k=3 (11 at least).
Valid general facts from that idea (to prove in the write-up):
  N_on(k,0) >= N_off(k-1)            (blind with one more stack beats clairvoyant)
  N_on(k,0) >= N_off(k-1) + N_on(k-1,0)
  N_on(k,l) <= N_off(k)

## 4. Results so far (2027-01-01 12:45 UTC)

k=3 l=0 n=12: W (178,323,567 positions, 2208 s, 4.4 GB). So a(3,0) >= 13.
k=3 l=1 n=11: W (29.3M positions, 306 s). (And a(3,1) >= a(3,0) >= 13.)
Exhaustive W-proofs cost about e*n! positions (the sorter mostly just holds
everything on stack 1, so the position is the whole prefix). n=13 needs ~2e9
positions = 32 GB: not possible as is.

Proof-number search (solver/src/bin/pns.rs) agrees on every case tried
(k=1,2 all; k=3 n<=9). On k=3 l=0 n=12 it was still undecided after 40M
expansions (pn=865, dn=457229), consistent with W.

WLOG for the blind game: the adversary sends 1 last. (Given a sorter that wins
whenever 1 is last: when 1 turns up early, pass it straight out and otherwise
carry on; the blind sorter's pre-take moves never depended on it.) So the blind
game on n items is a "loading game" on n-1 items: get them into the stacks,
blind, in a configuration that can be emptied in order.

### Promise version, two stacks (adversary must present a 2-sortable train)
Reference (Python) and Rust (solver/src/bin/promise.rs) agree for l=0..4.
  c(2,l) = 5, 6, 7, 7, 8, 9, 10   for l = 0..6
Sortable counts reproduced on the way: 5018, 39374, 337816, 3092691 (n=7..10).
(My memory said 336870 for n=9; that was wrong, 337816 matches the other repo.)
P6 right so far (finite, <= l+6).

"Twins" = two sortable trains differing only in the order of the last two items
that need opposite first decisions. None exist for n <= 9 (reference/twins.py),
so c(2,l) >= l+4 for l <= 6 and the computed values for l=4,5,6 are exactly l+4.

Defeating families printed by the solver (FAMILY=1):
  l=2 n=7: 2543761 2546137 2546317 2546371
  l=3 n=7: 2643517 2643571 2643751
  l=4 n=8: 25368147 25368174 25368417
  l=5 n=9:  2 4 6 3 7 9 | 1 8 5   and   ... | 5 1 8
  l=6 n=10: 2 4 5 7 3 8 10 | 1 9 6   and   ... | 6 1 9
The last two are one family: with r >= 1 and n = r+8, run R = 4..r+3,
a=n-4, b=n-3, c=n-2, d=n-1, e=n:
  P = 2, R increasing, b, 3, c, e, 1, d, a
  Q = 2, R increasing, b, 3, c, e, a, 1, d
Hand proof (to be written up and machine-checked for r up to ~15):
  P is sortable only if 2 has moved to stack 2 before 4 is taken;
  Q is sortable only if 2 is still on stack 1 when 4 is taken;
  both are sortable. They agree on the first n-3 items, and a sorter with
  lookahead n-4 has seen only those when it must decide.
  => c(2,l) <= l+4 for every l >= 5: no bounded lookahead sorts all
     two-stack-sortable trains.

## 5. Blind three stacks: threshold is 13 or 14 (12:55 UTC)

pns 3 0 14: L, proof found after 40.2M expansions (187 s). So a(3,0) <= 14.
With W at n=12: 13 <= a(3,0) <= 14. pns at n=13 undecided so far.

Solver speed-up: try "do nothing before the take" first and only build the list
of other options if that fails (97% of positions are won by doing nothing);
positions with fewer than STORE_MIN unrevealed items are not stored.
n=11: 18.7 s / 3.5M stored (was 190 s / 16.4M). Cross-check still 0 mismatches.
Exhaustive n=13 launched with STORE_MIN=4 (scratch/k3l0_n13.txt).

TODO verification of the n=14 loss: PNS and the exhaustive solver share
lib.rs (static test, option generation with the "stack 1" shortcut). Need a
certificate + checker that shares nothing, and a blind re-implementation.

## 6. State at about 16:00 UTC (for picking up after a restart)

Settled:
- a(2,0)=5, a(2,1)=6, a(2,l)=7 for l>=2. Certificates in data/ (strategy tables
  for the sorter, 2 or 3 trains for the adversary). Three implementations agree
  (Python reference, Rust, JS page engine) plus the checker's three programs.
- a(3,0)=14. Sorter wins at 13: my exhaustive run (scratch binary solver_v3,
  STORE_MIN=4, 142,553,217 stored positions, 8685 s wall) AND the independent
  checker's program (395 s, run three times). Adversary wins at 14: pns proof
  (40.2M expansions) -> 2,721 trains -> re-collected to 1,152
  (data/families/k3_l0_n14.txt); "no sorter sorts them" checked by the Rust
  restricted solver and by the checker's program (on the 2,721).
- a(3,1): sorter wins to 11 (mine), 12 (checker); pns undecided at 14 and 15
  after 80M expansions each. So 14 <= a(3,1) <= 21, nothing more.
- c(2,l) = 5,6,7,7,8,9,10 (l=0..6) exhaustive; 11, 12 (l=7,8) from "no twins of
  length 10, 11" + Theorem C. Twins of length 12: search still running
  (scratch/twins_11_12.txt). If none: c(2,9)=13; update README table, derive
  picks it up from data/logs/twins_n11_n12.txt automatically.
- Theorem C (P/Q family) proved by hand, refereed, machine-checked r=0..14.

Reviews: review/checker (independent implementation, done), review/referee
(proofs, done, gaps filled), review/readme-review (running at 16:05).

Pipeline: `python3 tools/run_tables.py quick medium`, then
`python3 tools/run_tables.py heavy --reuse-logs`, `python3 tools/fill_readme.py`,
`python3 tools/figure.py`, `python3 -m pytest -q`.

Left to do: apply README review; ask the user for the repository (name
blindsiding, public, Pages from /docs on main); push; final report.
Not done and not planned: a(3,1) exactly; visual check of the web page.

Lesson noted: I started to write a "prediction" for the twins searches after
the length-11 result was already in. That would have been a backdated
prediction. It was not written; PREDICTIONS.md says that the later runs had no
predictions.

## 7. Published (16:30 UTC)

- README review done; its findings and what was changed are in
  review/readme-review/. The README was largely rewritten after it.
- Repository created by the user: https://github.com/rayhandestian/blindsiding
  (public). Pushed branch main. Pages to be switched on by the user
  (branch main, folder /docs).
- The twins search at length 12 was stopped unfinished (about 80 minutes of
  processor time on that length). Length 11 stands: none. `make heavy` now
  runs length 11 only.
- The page was looked at once in a real browser through htmlpreview.github.io
  (first screen, one move): it renders and plays.

Open, if anyone picks this up:
- a(3,1): does one car of lookahead let three sidings sort 14 cars? The
  checker's program (review/checker/game.cpp) did blind 13 in 7 minutes; 14
  with one car ahead is perhaps ten hours for it.
- twins of length 12 and beyond; or a proof that twins never exist.
- a direct (certificate-free) confirmation that the adversary wins at 14.

## 8. After publication (1 January, 18:00 to 19:00 UTC)

- The owner passed on a C++ verifier for the 14-car list with a note signed
  "OpenAI Codex GPT-6.3 Astra". Origin unverifiable from here. Read it, ran it
  as an unprivileged user with no network (the owner's rule for outside code):
  output identical to the note's figures, 21 s. No static test in it, so the
  gap "14 cars never confirmed without the static test" is closed. Kept
  unmodified in review/external-verifier/ with logs and a rerun script.
- Controls: 32 subsets of the list plus the shrunk list; external verifier,
  Rust `family` and review/checker/game.cpp agree on all (31 sorter wins, 2
  losses).
- Shrinking (tools/shrink_family.py, 31 min): 315 of 1,152 removable alone,
  837 needed in every losing sublist, greedy pass leaves 865
  (data/families/k3_l0_n14_min.txt). Direct single-deletion check of the 865
  by Rust (tools/check_minimal.py) and by the checker's game.cpp: none can go.
- Predictions P12 to P14 were committed first (a91e0c1); P12 and P13 wrong.
- No reply was sent to anyone. The note's other claims (two-stack values,
  Theorem C to length 100, a slow-ants simulation) came without code and were
  not looked into.
- The note suggests three questions: do twins exist; can the list be made
  much smaller; a general theory of lookahead against extra stacks. The
  second is answered above only for sublists of this list.
