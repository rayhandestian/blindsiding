# Predictions, written before the runs that test them

Each block is committed before the corresponding computation is run.
The git history is the evidence for the order. Outcomes are filled in afterwards
and never edited away; a wrong prediction stays on the page.

Definitions are in NOTES.md section 1: a(k,l) is the least train length at which
an adversary beats every sorter that has k stacks in series and sees l items
ahead; b(k) is the same with the whole train visible; c(k,l) is a(k,l) when the
adversary has to present a train that is sortable offline.

## Block 1 (2027-01-01, before any game value was computed)

Known before the run, by argument, not prediction:
- a(1,l) = 3 for every l.
- a(k,0) >= 2^k + 1 (value-split strategy), a(k,l) <= b(k), b(2) = 7.
  So a(2,l) is 5, 6 or 7 for every l, and a(2,l) = 7 for l >= 5.

Predictions:

| id | statement | my confidence |
|----|-----------|---------------|
| P1 | a(2,0) = 5 | 70% |
| P2 | a(2,1) = 6 | 50% |
| P3 | a(2,2) = 6 and a(2,3) = 7 | 35% |
| P4 | a(3,0) = 9, i.e. the value-split bound 2^k + 1 is exact for blind sorters at k = 3 | 50% |
| P5 | a(3,1) = 11 (pattern guess 2*a(2,1) - 1) | 25% |
| P6 | c(2,l) is finite for every l I can reach (no bounded lookahead sorts all two-stack-sortable trains), and c(2,l) <= l + 6 | 60% |
| P7 | a(k,l) is nondecreasing in l and in k in everything computed (this should be provable; listed as a check on the code) | 97% |

## Block 2 (2027-01-01, after the two-stack table and after learning a(3,0) >= 11 from the reference solver; before the fast solver was run on three stacks)

| id | statement | my confidence |
|----|-----------|---------------|
| P8 | a(3,0) = 11 | 45% |
| P9 | a(3,1) = 13 | 25% |
| P10 | a(3,l) stops growing at some l <= 6 that I can compute, i.e. a small lookahead already gives the three-stack sorter everything up to length 16 | 15% |
| P11 | the fast solver (with its shortcut of only considering positions produced by a step that takes an item off stack 1) agrees with the reference solver on every (k, l, n) both can do | 90% |

## Outcomes

- P1 right: a(2,0) = 5.
- P2 right: a(2,1) = 6.
- P3 WRONG: a(2,2) = 7, not 6. Two items of lookahead are as good as the whole train for two stacks.
- P4 WRONG: a(3,0) >= 11 (reference solver: sorter wins at n = 9 and n = 10).

- P5 WRONG: a(3,1) is at least 14, not 11 (it is at least a(3,0)).
- P6 right as far as computed: c(2,l) is finite for every l and at most l + 5;
  for l >= 4 it is at most l + 4, and that is now a theorem (PROOFS.md, Theorem C).
- P7 right in everything computed; it is Lemma 3 in PROOFS.md.
- P8 WRONG: a(3,0) = 14, not 11. The sorter wins at 11, 12 and 13.
- P9 WRONG: a(3,1) >= 14.
- P10 not tested: nothing is known about a(3,l) for l >= 1 beyond a(3,l) >= 14.
- P11 right: no mismatch on any whole game both solvers can do, nor on 4,000
  random mid-game positions. (The restricted-game solver did have a bug, a
  64-bit key used for trains longer than 12; it was found through a crash,
  not through a wrong answer in any recorded result.)

Score for the eleven: 5 right (P1, P2, P6, P7, P11), 5 wrong (P3, P4, P5, P8,
P9), 1 untested (P10). Every wrong one underestimated the sorter.

No predictions were written for the later runs (the promise version beyond
l = 6, the twins searches, the proof-number searches). Those results were not
predicted in advance and should be read that way.


## Block 3: how much of the 14-car list is needed (written 1 January 2027, 18:03 UTC)

Written before the run that tests it, and after these were already seen, so
it is not a blind guess: of six single trains removed at random from the
1,152-train list, five removals let a sorter win and one did not; removing any
one of eight consecutive blocks of 144 trains lets a sorter win; so does
removing a random 1%.

| # | Prediction | Confidence |
|---|---|---|
| P12 | Between 120 and 300 of the 1,152 trains can each be removed alone without letting a sorter win (six samples say about one in six) | 70% |
| P13 | Removing trains greedily, one at a time in file order, while no sorter wins, ends with a list of 950 to 1,100 trains | 60% |
| P14 | The external verifier (`review/external-verifier/`) and the Rust restricted solver give the same answer on every list on which both are run | 95% |

### Outcomes of block 3 (18:50 UTC)

- P12 WRONG, narrowly: 315 trains can each be removed alone, not 120 to 300.
- P13 WRONG: the greedy pass kept 865, not 950 to 1,100. Nearly all of the
  trains that can be removed alone (287 of 315) can be removed together.
- P14 right: the external verifier, the Rust restricted solver and also the
  session's independent checker program agree on all 33 lists tried (the 32
  subsets of `review/external-verifier/make_subsets.py` and the list of 865),
  and on the full list.

Unlike the first eleven, the two wrong ones here overestimated what the
adversary needs.
