# Independent check of the k-stacks sorting game

Everything here was computed from `/home/claude/checker_input/SPEC.md` and the five family files only.
I did not read any other directory, did not search the web, and was not told any expected value.
All programs are in this directory (`/home/claude/checker/`); raw outputs are in `logs/`.

Machine use: one process at a time, one core. The largest runs used a 3000 MB table (3.1 GB resident).
All times are wall-clock times on a machine that was busy with other jobs, so they are only rough.
One accident: an early run of my plain reference program (`plain W 3 0 8`) grew past my 4 GB allowance
and was killed by the kernel; `plain.cpp` now stops itself at 8 million positions (16 million where a
log says so).
Disclosure: when I listed processes to see what was using memory, I saw the command lines of other
jobs on the machine (program names and numeric arguments). I did not open their files or outputs and
used nothing from them.

## Summary

* (a) W(1,L,n): TRUE for n <= 2, FALSE for n = 3, 4 (L = 0, 1, 2).
* (b) W(2,L,n) is TRUE exactly for n <= 4 (L = 0), n <= 5 (L = 1), n <= 6 (L = 2, 3, 4).
* (c) W(3,0,n) is TRUE for every n from 1 to 13. n = 14 could not be decided directly in 40 minutes.
  W(3,1,n) is TRUE for every n from 1 to 12.
* (d) k = 2: 1, 2, 6, 24, 120, 720, 5018, 39374, 337816. k = 3: 1, 2, 6, 24, 120, 720, 5040, 40320.
* (e) A (k=3, L=0): no sorter. B (k=2, L=0): no sorter. C: no sorter with L = 5, some sorter with L = 6.
  D: no sorter with k = 2 (L = 0 and L = 7), some sorter with k = 3, L = 0. E (k=2, L=0): some sorter.
* (f) c(2,L) = 5, 6, 7, 7, 8, 9 for L = 0, 1, 2, 3, 4, 5.

## Programs

| file | what it is |
|---|---|
| `game.cpp` | the fast program (C++). Exact game-tree search with a table of solved positions. Every shortcut can be switched off on the command line. |
| `plain.cpp` | a second C++ implementation with **no shortcuts**: positions are copied values, every move and every adversary choice is tried, the table is keyed by the complete literal position (revealed prefix, number taken, all stacks, number output). It has three optional words (`dead`, `closed`, `outfirst`), off unless given; they are used only where this report says so (family A, the last three c(2,L) entries, one recount) and in the cross-checks. |
| `brute.py` | the tiny brute force (Python). Most literal version: the sorter may even make a wrong `out`; the outcome is judged only at the very end. Runs with no table at all (`pure`) or with a table on the literal position (`memo`). |
| `crosscheck.py` | compares `brute.py` with `game` |
| `crosscheck2.py` | compares `plain` with `game` under 15 different option sets (each shortcut off in turn, all off, both key layouts, tiny overwriting table, position-restore check) |
| `example_check.py`, `k1_pattern_check.py` | check worked example 2 / the k = 1 pattern statement of SPEC.md |
| `subfamily_scan.py` | decides the restricted game for every sub-family "trains of A with a given prefix" (see (e)) |
| `scratch_buggy_v1/` | my first draft and two throw-away analysis programs built from it. **It has a bug (see "Disagreements"); nothing in this report comes from it.** |

Build: `g++ -O2 -std=c++17 -o game game.cpp; g++ -O2 -std=c++17 -o plain plain.cpp`.

## Results

"TRUE" means: some sorter strategy sorts whatever the adversary does. Unless a row says otherwise, a
value was produced by `game` with default options and took under 0.01 s.

### (a) k = 1

| | n=1 | n=2 | n=3 | n=4 |
|---|---|---|---|---|
| L=0 | TRUE | TRUE | FALSE | FALSE |
| L=1 | TRUE | TRUE | FALSE | FALSE |
| L=2 | TRUE | TRUE | FALSE | FALSE |

Command: `game Wseq 1 L 4` (`logs/a_k1.log`). All 12 values also obtained by `plain` and by `brute.py`
(pure and memo) and by `game` under all 15 option sets.

### (b) k = 2

| | n=1 | n=2 | n=3 | n=4 | n=5 | n=6 | n=7 | n=8 |
|---|---|---|---|---|---|---|---|---|
| L=0 | TRUE | TRUE | TRUE | TRUE | FALSE | FALSE | FALSE | FALSE |
| L=1 | TRUE | TRUE | TRUE | TRUE | TRUE | FALSE | FALSE | FALSE |
| L=2 | TRUE | TRUE | TRUE | TRUE | TRUE | TRUE | FALSE | FALSE |
| L=3 | TRUE | TRUE | TRUE | TRUE | TRUE | TRUE | FALSE | FALSE |
| L=4 | TRUE | TRUE | TRUE | TRUE | TRUE | TRUE | FALSE | FALSE |

Command: `game Wseq 2 L 8` (`logs/b_k2.log`). All 40 values (and L = 5, 6 as well, same row as L = 4)
were also obtained by `plain` and by `game` under all 15 option sets (`logs/crosscheck2_W.log`);
`brute.py` with memo confirms n <= 7 for L <= 2 and n <= 6 for L = 3, 4, 5; `brute.py` with no table
confirms n <= 5.

So in the notation of SPEC.md: a(1,L) = 3 for L = 0,1,2; a(2,0) = 5, a(2,1) = 6, a(2,2) = a(2,3) = a(2,4) = 7.

### (c) k = 3

**L = 0 (blind):**

| n | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| W(3,0,n) | TRUE | TRUE | TRUE | TRUE | TRUE | TRUE | TRUE | TRUE | TRUE | TRUE | TRUE | TRUE | TRUE |
| time (one run for all n) | | | | | | | | 0.02 s | 0.1 s | 0.6 s | 3.7 s | 31 s | 395 s |
| positions stored, cumulative | 3 | 11 | 37 | 130 | 518 | 2 239 | 10 182 | 48 042 | 238 377 | 1 283 295 | 7 924 081 | 58 659 816 | 598 401 771 (*) |

Command: `game Wseq 3 0 13 tablemb=3000 timelimit=2400` (`logs/c_k3L0_seq13.log`). One process does
n = 1..13 in turn and keeps its table (shortcut R below makes positions of the n-item game that have
already output m items identical to positions of the (n-m)-item game).
(*) For n = 13 the 3000 MB table (393 216 000 slots) filled up; from then on new entries overwrote old
ones (208 847 195 overwrites), so the "stored" figure counts some positions more than once. Overwriting
cannot change a result (see shortcuts), only the running time.
Growth of the stored positions from one n to the next: x5.0 (n = 9), x5.4, x6.2, x7.4 (n = 12), and about
x10 at n = 13 (that last factor includes positions stored again after being overwritten).

How far these are confirmed by other means:

* n <= 7: `plain` (no shortcuts) and `game` under all 15 option sets agree; n <= 6 also `brute.py` with memo, n <= 4 `brute.py` with no table.
* n = 9 and n = 10: `game` with **every shortcut off** gives TRUE (6.5 M positions / 1.9 s and 75.7 M positions / 26 s).
* n <= 11: TRUE again with each of `greedy=0`, `dead=0`, `closed=0` (one at a time).
* n <= 12: TRUE again with the adversary's choices tried in the opposite order and without the look-up-first pass (`adv=0 etc=0`, 105 M positions, 50 s).
* n = 13: a second complete run with the adversary's choices tried in the opposite order
  (`game Wseq 3 0 13 adv=0 tablemb=3000`, `logs/c_k3L0_seq13_adv0.log`) also gives TRUE: 299 s,
  472 995 938 stores, 97 019 999 overwrites. Both n = 13 runs have every shortcut on and use the
  overwriting table; for n = 11, 12, 13 there is no run with all shortcuts off.

* n = 13, third run, other key layout: the n = 14 attempt below had to use the 128-bit keys (14 items
  do not fit my 64-bit layout) and re-did n = 1..13 on the way; it also found W(3,0,13) = TRUE (1095 s,
  773 613 842 stores in a 196 608 000-slot overwriting table, adversary order `adv=0`).

**Where I stopped and why.** n = 13 is the last value I could decide. For n = 14 I made one direct
attempt with the 40-minute limit: `game Wseq 3 0 14 adv=0 tablemb=3000 timelimit=2400`
(`logs/c_k3L0_seq14_attempt.log`). It spent about 20 minutes re-deriving n <= 13 with the wider keys and
the remaining 20 minutes on n = 14, and was stopped by the time limit **without a result**. Reasons: the
work grows by a factor of 7 to 10 per extra item, n = 14 needs 16-byte table entries (so the 3 GB table
holds half as many positions and was overwriting constantly), and half the budget went into n <= 13.
I did not try longer.

Indirect statement about n = 14: by (e), no blind sorter sorts all of family A on 3 stacks, and family A
consists of trains of length 14, so W(3,0,14) is FALSE **provided the family-A computation is right**
(that computation could not be repeated with the closed-position shortcut switched off, see (e)).
Together with the table this would give a(3,0) = 14.

**L = 1:**

| n | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| W(3,1,n) | TRUE | TRUE | TRUE | TRUE | TRUE | TRUE | TRUE | TRUE | TRUE | TRUE | TRUE | TRUE |

Command: `game Wseq 3 1 10` (`logs/c_k3L1.log`): 1.4 s for n = 10, 3 370 388 positions in total.
You asked for n <= 10; I also ran `game Wseq 3 1 12 tablemb=3000` (`logs/c_k3L1_seq12.log`): n = 11 took
15 s (22 389 231 positions cumulative), n = 12 took 185 s (168 521 696 positions, table not full).
n <= 7 also by `plain` and by `game` under all 15 option sets; n = 8..12 are from `game` with default
options only (one run each for n = 11, 12). I did not try n = 13 for L = 1.

### (d) Number of trains sortable offline

| n | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| k = 2 | 1 | 2 | 6 | 24 | 120 | 720 | 5018 | 39374 | 337816 |
| k = 3 | 1 | 2 | 6 | 24 | 120 | 720 | 5040 | 40320 | (not asked) |

Command: `game count k n` (`logs/d_counts.log`): every permutation is tried, each by a search with the
whole train visible; the table is shared between trains (its key contains the whole remaining queue).
k = 2, n = 9 took 1.6 s (4.2 M positions); k = 3, n = 8 took 0.4 s (1.6 M positions).
Agreement: the k = 2 values for n <= 8 are the ones quoted in SPEC.md; `plain` gives the same numbers for
k = 2, n <= 8 and k = 3, n <= 7, and `game` gives them under all 15 option sets
(`logs/crosscheck2_count.log`); `brute.py` agrees for k = 1, n <= 7, k = 2, n <= 6 and k = 3, n <= 5
(`logs/crosscheck_count.log`; larger n take it too long).
The two largest entries (`logs/d_counts_alt.log`): k = 3, n = 8 = 40320 (every train of length 8) is also
what `plain` without any shortcut gives, and what `game` gives with all shortcuts off. k = 2, n = 9 =
337816 is also what `game` gives with all shortcuts off (15.3 M positions, 5 s); `plain` did not finish
that one in 280 s, so 337816 rests on `game` alone (two settings).
For k = 1 the program gives 1, 2, 5, 14, 42, 132, 429, 1430 and the lists coincide with the pattern
condition stated in SPEC.md for n <= 8 (`k1_pattern_check.py`).
So b(1) = 3, b(2) = 7 as SPEC.md says, and b(3) > 8.

### (e) Restricted games

| family | trains | n | k | L | result | stored positions | time |
|---|---|---|---|---|---|---|---|
| A | 2721 | 14 | 3 | 0 | **no sorter sorts all of F** | 3 146 192 | 1.4 s |
| B | 3 | 5 | 2 | 0 | **no sorter sorts all of F** | 40 | 0 s |
| C | 2 | 9 | 2 | 5 | **no sorter sorts all of F** | 298 | 0 s |
| C | 2 | 9 | 2 | 6 | some sorter sorts all of F | 144 | 0 s |
| D | 1 | 7 | 2 | 0 | **no sorter sorts all of F** | 33 | 0 s |
| D | 1 | 7 | 2 | 7 | **no sorter sorts all of F** | 85 | 0 s |
| D | 1 | 7 | 3 | 0 | some sorter sorts all of F | 40 | 0 s |
| E | 2 | 5 | 2 | 0 | some sorter sorts all of F | 36 | 0 s |

Command: `game R k L file` (`logs/e_families.log`).

* B, C, D, E (7 rows): the same answers from `plain` and from `brute.py` with memo (`logs/e_families_plain_brute.log`).
  The single train of D is not offline sortable by 2 stacks (which is why lookahead does not help) and is
  by 3. All trains of B, C, E are offline sortable by 2 stacks.
* A: too large for `plain` and `brute.py`. `game` gives "no sorter" with each of these settings
  (`logs/e_familyA_option_sweep.log`): default; `adv=0`; `greedy=0`; `dead=0` (225 M positions, 78 s);
  `empty=0`; `etc=0`; other move order; 16 MB overwriting table. With `closed=0` the run did **not**
  finish (stopped at my 100 s limit with 134 M positions in a 2 GB table).
  Second implementation: I added to `plain.cpp` two optional checks, written separately from
  `game.cpp` (own code, own offline search, literal positions, no trie, no undo): `dead` (= shortcut D)
  and `closed` (= shortcut C). `plain R 3 0 family_A.txt dead closed outfirst` also answers **no sorter
  sorts all of F** (2 486 289 positions, under a minute; `logs/e_familyA_plain_dead_closed.log`).
  With `closed` but without `dead` it ran into my memory guard (16 M positions).
  So the answer for A is confirmed by two programs, but both need the closed-position argument
  (shortcut C) to be sound; for A itself there is no C-free confirmation. (C can only err by calling a
  winnable position lost, i.e. in the direction "no sorter", so this dependence matters. In every smaller
  case, C on and C off agree.)
  Also: each of the 312 sub-families "all trains of A with a given prefix of length 2..6" is sorted by
  some sorter (`subfamily_scan.py`, default options, `logs/e_familyA_prefix_subfamilies.log`), so A does
  not contain an obviously smaller losing part of that shape.
  I did not determine whether the trains of A are offline sortable by 3 stacks (my generic offline search
  was too slow for 2721 trains of length 14 and I stopped it); this was not asked.

### (f) c(2, L)

| L | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| c(2,L) | 5 | 6 | 7 | 7 | 8 | 9 |

Command: `game c 2 L 9` (`logs/f_c2.log`): for n = 1, 2, ... it lists the offline-2-sortable trains of
length n (sizes as in (d)), builds the restricted game on that list, and stops at the first n with "no
sorter". Longest single case: L = 5, n = 9 (337 816 trains), 1.8 s, 3.1 M positions.

The individual games behind the table:

| L | last n with "some sorter sorts all of F" | first n with "no sorter" |
|---|---|---|
| 0 | 4 | 5 |
| 1 | 5 | 6 |
| 2 | 6 | 7 |
| 3 | 6 | 7 |
| 4 | 7 | 8 |
| 5 | 8 | 9 |

Confirmation (`logs/f_c2_plain.log`): `plain` without shortcuts, on the same lists, reproduces both
columns for L = 0, 1, 2, 3 and the left column for L = 4; it hit its 8-million-position guard on L = 4,
n = 8. `plain` with its optional `dead closed` checks (the separately written versions of shortcuts D
and C) reproduces the remaining three entries: L = 4, n = 8 "no sorter"; L = 5, n = 8 "some sorter";
L = 5, n = 9 "no sorter". So c(2,4) = 8 and c(2,5) = 9 are confirmed by two programs, but not by a
completely shortcut-free run. `game` gives the same six values with
`closed=0`, with `dead=0`, with `adv=0` and with another move order; with all shortcuts off together it
gives the same values for L = 0..4 and "some sorter" for L = 5, n = 8, but did not finish L = 5, n = 9
within 100 s (`logs/f_c2_option_sweep.log`).
Consistency: family C (two trains of length 9, both offline 2-sortable) already beats every sorter with
lookahead 5, in agreement with c(2,5) <= 9.

## Shortcuts in the fast program, and why each is sound

The search is: value(position) = exists a sorter move such that for all adversary replies the value is
"win". The following are the only deviations from trying everything.

1. **Table of solved positions** (always on). The key determines the whole position. Unrestricted game:
   (number output m, every stack in order, visible window in order); the unseen set is then "everything
   above m that is not listed". Restricted game: (m, stacks, trie node of the revealed prefix). Two key
   layouts exist (128-bit nibble string with a leading marker; 64-bit packed fields) and give the same
   results. When the table is full, new entries overwrite old ones; since the full key is stored and
   compared, a lookup can never return the value of a different position, and an overwritten position is
   just searched again.
2. **Stop early** (always on). A sorter position is a win as soon as one move wins; a take is refuted as
   soon as one reveal loses. The orders in which moves and reveals are tried (`adv`, `orde`, `ordf`), the
   pass that first looks every reply up in the table (`etc`), and memory prefetching change speed only.
3. **G, greedy out** (`greedy`). While the top of Sk is the next number needed, it is output at once.
   Sound: nothing can be put on top of that item without losing (it would have to leave before it), so
   in any winning line the item just sits there until its `out`; doing the `out` first leaves the same
   options for everything else.
4. **D, dead push** (`dead`). A move that puts a larger item directly on a smaller one in Sk is counted
   as losing. Sound: items leave Sk only to the output, top first, so the larger would be output first.
5. **R, relabel** (`relabel`, unrestricted game only). All labels are reduced by m and the key starts
   with n - m. Sound: once 1..m are output, the rules only involve the order of the remaining numbers,
   so the position is the same as one of the (n-m)-item game. This is what lets one process reuse the
   table from n-1 when it does n.
6. **C, closed sub-position** (`closed`). Delete every unseen item; keep the stacks and the visible
   window as the whole remaining queue; renumber. If that fully known position cannot be sorted, the
   real position is counted as lost. Sound: in the real game the unseen items do arrive after the
   window, and deleting them (and their moves) from any successful run leaves a successful run of the
   closed position.
7. **E, empty first stack** (`empty`). If S1 is empty and the queue is not, only `take` is considered.
   Sound: a winning strategy's moves before its next take are a fixed sequence that never touches S1 and
   cannot depend on the item about to arrive; playing the take first and that sequence afterwards
   reaches the same position with the same information.
8. **Compact keys only:** a closed sub-position and a real position with the same stacks and queue and
   nothing unseen share one entry. Sound: they are the same situation (no adversary choice is left).
9. **Offline questions** (the counts in (d), and the lists F used for c(2,L)) are answered by the same
   search with the whole train revealed from the start, so the adversary never has a choice; shortcuts
   G, D, E and the table apply, C never triggers (nothing is unseen). The restricted game keeps the
   family as a trie of prefixes, which is only a data structure for "which numbers may come next".
10. There is a further shortcut C1 (`closed1`, keep one unseen item in the closed position). It is **off
   by default and was not used** for any number in this report; it is only exercised in the cross-checks.

Every one of G, D, R, C, E, the look-up-first pass, the compact layout and the overwriting table was
switched off/on in `crosscheck2.py`, and all settings agreed with `plain` on every case listed below.

## Cross-checks performed

* `brute.py` (no table) vs `game`: W(k,L,n) for k=1 (n<=6), k=2 (n<=5), k=3 (n<=4), L = 0..5. No mismatch.
* `brute.py` (table on literal position) vs `game`: W for k=1 n<=7; k=2 n<=7 (L<=2) and n<=6 (L=3,4,5);
  k=3 n<=6 (L=0) and n<=5 (L=1..5). No mismatch. (`logs/crosscheck_W_part1.log`, `_part2.log`; the first
  run was stopped because W(2,3,7) took too long in Python, the second continues after it.)
* `brute.py` vs `game` (3 option sets) on 1000 random families (k = 1..3, n = 3..6, L = 0..3, 1..12
  trains): no mismatch; 155 of them were "no sorter" (`logs/crosscheck_R.log`).
* `plain` vs `game` under 15 option sets, and vs `plain` with its optional checks (`dead`; `closed`; both
  with `outfirst`): W for k=1 (L<=3, n<=8), k=2 (L<=6, n<=8), k=3 (L<=2, n<=7): 109 cases, no mismatch
  (`logs/crosscheck2_W.log`).
* the same comparison on 600 random families (k = 1..3, n = 5..8, L = 0..4, up to 40 trains, random /
  random offline-sortable / sharing a prefix): no mismatch; only 49 of the 600 were "no sorter", so this
  test exercises the "some sorter" side much more than the other (`logs/crosscheck2_R.log`). An earlier
  run of the same script (400 families, other seed, before the optional checks existed) is in
  `logs/superseded/`: also no mismatch, 34 "no sorter".
* offline counts: see (d).
* `game verify=1` (one of the 15 settings) re-checks after every recursive call that the position was
  restored exactly.
* Worked example 2 of SPEC.md, checked with `brute.py` without table (`logs/example_check.log`): no
  sorter sorts the three trains; every two of the three can be sorted by one sorter; after `take 2`,
  leaving 2 on S1 and taking loses to the reply 4 and wins against the reply 3; shifting 2 to S2 and
  taking loses to the reply 3 and wins against the reply 4. So the example is right in every detail I
  could test.

## Disagreements between my programs, and how they were resolved

1. **Bug in my first draft (`scratch_buggy_v1/game_v1_buggy.cpp`): undoing an `out` did not restore the
   item.** The draft popped the item by decreasing the stack size and undid it by increasing the size
   again, but in between a deeper push could overwrite that array cell. I noticed it while rewriting
   the move code (before the brute force had run), and confirmed it by counting how often the cell had
   changed (1594 times in the k = 2, n = 7 count alone). Effect on results: the draft said W(2,2,6) =
   FALSE; `brute.py`, `plain` and the corrected `game` all say TRUE. The other 39 entries of table (b)
   and the offline counts happened to come out the same. All numbers in this report are from the
   corrected program; `verify=1` now guards against this class of error.
2. **Bug in the rewritten program: the move-order string tried "shift 1" even when k = 1** (a shift
   into a stack that does not exist). It made W(1,0,3) come out TRUE in one configuration. Caught at
   once because it contradicts worked example 1 of SPEC.md; fixed by clamping the loop to existing
   stacks; afterwards all k = 1 cases agree with `brute.py` and `plain`.
3. **Mistake made while adding the optional checks to `plain.cpp`:** I cached "which numbers may be
   revealed after this prefix" and forgot to empty the cache when the family changes, which made
   `plain count 2 7` print 5040 instead of 5018. Seen in the first test after the change and fixed (the
   cache is now emptied for every game). All `plain` results in this report, and all cross-checks
   against `plain`, were re-run with the final `plain.cpp` (the pre-change logs are in `logs/superseded/`).
4. With the final programs there is no disagreement between `game` (any option set), `plain` (with or
   without its optional checks) and `brute.py` on any case both could finish.

## Ambiguities and remarks on SPEC.md

None of these changed an answer as far as I can tell; I list the reading I chose.

1. **Wrong `out`.** SPEC says a sorter making an `out` of anything but the next needed number "has
   lost". `game` and `plain` simply do not offer such a move; `brute.py` allows it and judges the output
   at the end. Same results.
2. **Does the restricted-game sorter know F?** I assumed yes: the strategy is chosen after F is fixed
   ("some sorter sorts all of F" = there is one deterministic rule that sorts every train of F). The
   text says what the sorter sees during play but not that it is told F; I cannot think of another
   reading under which the family questions make sense.
3. **Initial window.** "At the start it chooses the first min(L, n) items": I let the adversary choose
   them one after another; since the sorter does not move in between, this is the same as choosing them
   at once. In the restricted game these items must also begin a train of F.
4. **When the new item becomes visible.** I read "each time a take shortens the queue, the adversary
   chooses which ... becomes visible next" as: immediately, before the sorter's next move, and only if
   an unseen number is left. With L = 0 the adversary chooses the delivered number after the sorter has
   committed to the take.
5. **No pass move, no obligation stated to finish.** Every move makes progress and whenever something
   is left in the queue or a stack some move exists, so every play ends with everything on the output
   (or with the sorter stuck behind a wrong order, which I count as lost).
6. **c(k, L) and a(k, L) as "least n".** The definitions do not say that failing at n implies failing
   at n + 1. The W tables are monotone in n everywhere I computed. For c I stop at the first failing n
   and did not test larger n.
7. **Restricted game with L >= 1 and a single train** (family D with L = 7): the sorter then simply sees
   the whole train, so the game is offline sortability. Fine, just noting that this is what that case
   tests.
8. SPEC's "Known" values (k = 1 pattern; k = 2 counts 1, 2, 6, 24, 120, 720, 5018, 39374; b(1) = 3,
   b(2) = 7) all agree with what I computed.

## Not finished / not checked

Not finished:

* **W(3,0,14) by direct search**: attempted once, stopped by the 40-minute limit, no result. What I have
  for n = 14 is only the indirect statement through family A.
* **W(3,1,n) beyond n = 12**: not attempted (you asked for n <= 10).
* `plain count 2 9` (shortcut-free recount of 337816): stopped after 280 s.
* `game` with all shortcuts off on c(2,5), n = 9: stopped after 100 s.
* `game closed=0` on family A: stopped after 100 s (134 M positions, still going).

Computed, but resting on less than a shortcut-free confirmation:

* **W(3,0,n) for n = 11, 12, 13.** All-shortcuts-off runs exist only up to n = 10. n = 11 has each of
  G, D, C switched off singly; n = 12 has two runs (different adversary order, with/without the look-up
  pass); n = 13 has three runs of the same program (two adversary orders, both key layouts), all with
  shortcuts G, D, R, C, E on and all with an overwriting table.
* **Family A ("no sorter")**, **c(2,4) = 8** and **c(2,5) = 9**: two separately written programs agree,
  but both use the closed-position argument (C) and the dead-push argument (D).
* **W(3,1,n) for n = 8..12**: `game` with default options only.
* The soundness arguments for the shortcuts are the short proofs given above; they were tested against
  the shortcut-free programs on every small case, not proved formally.

Not checked at all:

* whether the trains of family A are offline sortable by 3 stacks;
* c(2,L) beyond the first failing n; anything for k >= 4; L > 6 for k = 2 (beyond family D with L = 7);
* the random-family tests contain few "no sorter" cases with long trains (the longest losing families
  tested against a shortcut-free program have n = 8).
