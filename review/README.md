# Reviews

Three checks were made by instances of Claude that had not seen the work. None
of them is a human review. A fourth item was added after publication: a
verifier for the 14-car list that was sent in from outside; it is at the end
of this page.

## 1. An independent implementation (`checker/`)

**What it was given.** Only [`docs/SPEC.md`](../docs/SPEC.md) (without its last
section, which was added afterwards) and five files of trains labelled A to E.
It was told not to read this repository, not to search the web, and was not told
any expected answer. The prompt is in [`checker/PROMPT.md`](checker/PROMPT.md).

**What it did.** It wrote a fast C++ solver, a second C++ solver with no
shortcuts, and a brute-force Python version, cross-checked them against each
other, and reported its own tables: [`checker/REPORT.md`](checker/REPORT.md).

**Comparison with this repository's results.** Every value it reported agrees.

| What | This repository | Independent checker |
|---|---|---|
| `a(1, L)`, `L = 0, 1, 2` | 3 | 3 |
| `a(2, L)`, `L = 0..4` | 5, 6, 7, 7, 7 | 5, 6, 7, 7, 7 |
| Three stacks, blind: sorter wins for `n = 1..13` | yes (exhaustive; 13 took 2 h 25 min) | yes (exhaustive; 13 was run three times, with two move orders and two key layouts, taking 395 s, 299 s and 1,095 s) |
| Three stacks, `L = 1`: sorter wins for `n <= 11` | yes | yes, and also for `n = 12` |
| Two-stack sortable trains, `n = 1..9` | 1, 2, 6, 24, 120, 720, 5018, 39374, 337816 | the same |
| Three-stack sortable trains, `n = 7, 8` | all | all |
| Family A (2,721 trains of 14), three stacks, blind | no sorter sorts them all | no sorter sorts them all |
| The 1,152 trains in `data/families/k3_l0_n14.txt`, a subset of A | no sorter sorts them all | not given to the checker; its program was run on this file during the README review and says the same (`readme-review/logs/`) |
| Family B = `data/families/k2_l0_n5.txt` | no sorter | no sorter |
| Family C = `pq_n9.txt`, `L = 5` / `L = 6` | no sorter / some sorter | no sorter / some sorter |
| Family D = `k2_unsortable_n7.txt`, two stacks / three stacks | no sorter / some sorter | no sorter / some sorter |
| Family E (two of the three trains of B) | some sorter | some sorter |
| `c(2, L)`, `L = 0..5` | 5, 6, 7, 7, 8, 9 | 5, 6, 7, 7, 8, 9 |

**Limits it stated itself.**

- Its 13-car runs use all of its shortcuts and an overwriting table; it has no
  shortcut-free confirmation beyond 10 cars.
- For family A its answer needs one shortcut (a position is lost if the cars
  already in the machine could not be sorted even with nothing more arriving).
  With that switched off the run did not finish. The Rust solver uses the same
  idea, so on this one point the two programs are not independent in method,
  only in code. The idea itself is Lemma 1 in `docs/PROOFS.md`.
- It found three bugs in its own drafts, described in its report; none affects
  its reported numbers.
- A direct search at 14 cars did not finish within its 40-minute limit, so
  "the adversary wins at 14" rests on the family of trains alone.

**What it said about the definition.** Nine remarks, none changing an answer.
The ones that exposed a gap (the sorter in a restricted game knows the family;
"least n" needs monotonicity) led to the last section of `docs/SPEC.md` and to
a sentence after Lemma 3.

- It reported that, when it listed processes to see what was using memory, it
  saw the command lines of other jobs on the machine (program names and
  numeric arguments). That tells it no answer, but it is more than nothing.
- 337,816 rests on its fast program alone; its three-stack values with one
  item of lookahead for `n = 8..12` are from default options only; it did not
  determine whether the trains of family A are sortable offline.

**It was faster.** By the kept logs its solver is 12 to 22 times faster than
the one in `solver/` (both on a shared machine). I did not copy anything from
it.

## 2. A referee for the proofs (`referee/`)

**What it was given.** Only `docs/SPEC.md` and `docs/PROOFS.md`, with
instructions to look for errors and to test Theorem C and Propositions D and E
with programs of its own. Prompt: [`referee/PROMPT.md`](referee/PROMPT.md).
Report: [`referee/REPORT.md`](referee/REPORT.md).

**Verdict.** No false statement. Every lemma, theorem and proposition "correct
as written" or "correct, with a small gap".

**What it found, and what was done.**

| Finding | Action |
|---|---|
| Fact (F1) was badly worded and weaker in form than what the proofs use | rewritten as the referee suggested |
| Twice "nothing can be put on B" where 1 can | corrected to "nothing but 1" / removed |
| Theorem C, "P with leave 2 fails", first case: "1 has been output" not justified | one sentence added |
| Same proof, third case: assumed outputs are made at once | rewritten to use only facts true in every play |
| Same proof, fourth case: "on top of y" wrong when `r = 0` | reworded |
| Shortcut (b) was argued for the free game, then combined with Lemma 2 by assertion | argument added |
| "the starting position", "largest remaining number" ambiguous | reworded |
| Theorem B needs `k >= 2`; the delay of the sub-sorter should be stated | added |
| Section title said "worth more than"; Theorem A alone gives "at least" | title changed; strictness now derived from Theorem B |
| Items `a..e` clash with the quantities `a(k,L)`, `c(k,L)` | a sentence added; the letters were kept |
| The remark about Knuth's argument was stated as fact | now marked as a remark resting on a secondary source |
| The preamble claimed a machine check for every statement | corrected |

Its programs confirmed Theorem C for `r = 0..6` without any pruning and for
`r = 7..14` with one prune, the Corollary as a game for `r = 0..6`,
Propositions D and E, and several table entries. The report in `referee/` is
about the version of `PROOFS.md` before these changes
(`git log docs/PROOFS.md`).

## 3. A reader for the README (`readme-review/`)

**What it was given.** The whole repository, with instructions to find every
place where the README says more than the data and proofs support. Prompt:
[`readme-review/PROMPT.md`](readme-review/PROMPT.md). Report:
[`readme-review/REPORT.md`](readme-review/REPORT.md).

**Verdict.** No wrong result; every marked number matches the data and every
cheap command gives what the README says. Six serious problems in the
hand-written sentences, among them: the README described this review before it
existed; it said two independent programs had checked the 1,152-train list
when the second had only seen the larger list; "what nobody checked" was
incomplete; and one sentence in `docs/PROOFS.md` about the reference solver
was false.

**What was done.** [`readme-review/CHANGES.md`](readme-review/CHANGES.md) goes
through the report point by point. The README was largely rewritten. The
reviewer did not see the new version.

## 4. A verifier sent in from outside (`external-verifier/`), added after publication

A C++ program that checks the 1,152-train list arrived through the repository
owner, with a note signed as the work of an OpenAI Codex model. It does not use
the static test that item 1 above names as the point on which the earlier
programs were "not independent in method". It was read, run as received (its
output matches the note's figures exactly), run under sanitizers, and compared
with the Rust solver and with `checker/game.cpp` on 33 lists, on 2 of which no
sorter wins and on 31 of which one does: the three programs agree on all.
[`external-verifier/README.md`](external-verifier/README.md) has the details,
including what is not known about the program's origin and which of the note's
claims were not checked.
