# What was changed after the README review

The report ([REPORT.md](REPORT.md)) is about the README and the other files as
they were at commit "Notes: state for pickup". This list goes through it in
its own order. The reviewer did not see the result.

## The most serious problems

1. *The README described this review before it existed.* True. The sentence
   was written as a placeholder while the review was running. It now says what
   the review found, and `review/README.md` section 3 is written.
2. *"Two programs that share no code" was not true of the 1,152-train list.*
   True: the independent checker had been given the 2,721-train list. The
   README now says which program saw which list and that the checker's program
   was run on the 1,152 by the reviewer (log kept in `logs/`). "A short
   independent program" is now said only of the strategy tables.
3. *"What nobody checked" was incomplete.* Added: the proofs were not re-read
   after the referee's changes; the entries for `L = 7, 8` rest on one twins
   search; the 13-car Rust run was made once by an earlier build; `make heavy`
   was never run as one command; the checker saw other jobs' command lines (in
   "How it was checked" and in `review/README.md`). The referee is now
   mentioned. The remark that the repository link did not exist yet is moot
   once it is published.
4. *Hand-typed details.* "About two hours" is now "2 hours 25 minutes"
   (README, `data/README.md`, `review/README.md`). The prediction sentence now
   says which batch each guess was in. "Two or three trains" is "one, two or
   three". Memory for `make heavy` is 5 GB in both places. "Proved, in four
   lines" is gone.
5. *Three overstatements in "In plain words".* "Small enough to check by hand"
   now applies only to the adversary's lists. The headline of item 4 is "One
   more siding makes up for being blind", with the length measure and the
   limit of the claim stated. "3 cars out of 16" is "between 3 and 7 cars, if
   the announced 16 to 20 is right", and item 3 labels its two halves
   separately.
6. *A false sentence in `docs/PROOFS.md`.* True: the reference solver uses the
   static test as well as Lemma 2. Corrected there, and "What nobody checked"
   now says that every program here uses that test.

## Categories (report section 4)

- Item 3 now has two labels. The 13 in the first table has a mark and a note
  ("no certificate"). The entries for `L = 7, 8` in the second table are
  marked.
- "10 for three, which is not exact" under "Proved" now says that this part is
  from the computations.
- The "Proved" heading says what "proved" means here.

## Earlier work (section 5)

- The Knuth sentence now gives Knuth one siding (1968) and Tarjan several
  (1972).
- Theorem B is described as a known idea (Murphy's dual), Theorem A as the
  obvious strategy.
- The loading game is credited to Pierrot and Rossin's pushall sorting.
- `docs/PRIOR-WORK.md` now says that "Vatter's survey" is the 2026 problem
  paper.
- Shaikh's independent check of the 21-car train is mentioned.

## Consistency (section 6)

1, 2: fixed (see 4 above). 3: the three run times are given. 4:
`data/README.md` now says exactly where each heavy result came from. 5: the 97%
is now said of 9 and 10 cars, with the 83 to 88% for 12 and 13. 6: reworded.
7: see 6 above. 8: `reference/family_pq.py` now treats `r = 0` as part of the
claim. 9: the comment in `docs/game.js` is corrected. 10: the path table
mentions the referee. 11: the heading in `NOTES.md` now says "about 16:00".
Two source files of the checker's discarded first draft were missing from
`review/checker/`; they are now in `review/checker/scratch_buggy_v1/`.

## Reading as a non-specialist (section 7)

1: "Nobody can" is replaced by a sentence saying that the page decides the
order as you play. 2: the plain version ("one method that works whatever order
the cars turn out to be in") is added. 3: "certificate" is explained where it
is first used. 4, 5, 9: item 2 and item 4 are rewritten to say what is compared
with what, and what "opposite" refers to. 6: the definition of `a(k, L)` no
longer speaks of one train beating every sorter, and the change of vocabulary
is announced. 7: the README now uses one convention (the longest train that can
be sorted) in the list, both tables, the figure and the page; `a` and `c`,
which are one more, appear only as pointers to the proofs. 8: "promise" and
"twins" are explained where they appear; `N_off` and `N_on` are no longer used
in the README; "adversary" is replaced by "opponent", which is introduced in
the opening; "pattern 231" is spelled out. "Proof-number search" and "headless
DOM" are left as they are.

## Other points (section 8)

3: the predictions section gives the tally. 4: "fifteen times faster" is now
"12 to 22 times, by the kept logs, on a shared machine". 5: 5,018 is marked.
6: the README says the list of 1,152 is not the shortest possible. 7: the
checker's further limits are listed in `review/README.md`.

## Not changed

- The times are still wall-clock times on a shared machine; the README does
  not claim otherwise, and `data/README.md` notes the pause in the twins run.
- No test compares the Rust solver with the reference on lost three-stack
  positions beyond the one found at random. The README says so.
