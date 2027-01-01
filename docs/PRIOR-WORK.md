# Prior work, and what is new here

Searched on 1 January 2027, twice: once before choosing the question and once
after the results were in. The searches were web searches plus reading the
pages listed below; I did not have the full text of Atkinson's report or
Murphy's thesis. If something below turns out to be known, it will be corrected
here with a date.

## The offline problem (what everybody has studied)

- **Donald Knuth**, *The Art of Computer Programming*, vol. 1, section 2.2.1
  (1968): one stack sorts exactly the permutations without the pattern 231, and
  the greedy rule is optimal. Vol. 3, section 5.2.4, exercises 19 and 20: the
  doubling argument (if `t` stacks sort everything of length `n`, then `t + 1`
  sort everything of length `2n`).
- **Robert Tarjan**, [Sorting using networks of queues and stacks](https://doi.org/10.1145/321694.321704),
  J. ACM 19 (1972): the shortest train two stacks in series cannot sort has 7
  items, for example 2435761.
- **M. D. Atkinson**, [Sorting permutations with networks of stacks](https://carleton.ca/scs/?p=15050),
  Carleton University TR-210 (1992): all 22 unsortable trains of length 7 for two
  stacks; every train of length 13 is sortable by three; a shortest unsortable
  train ends in 1. (Known to me only through the two sources below.)
- **M. M. Murphy**, [PhD thesis](https://hdl.handle.net/10023/11023),
  St Andrews (2003): the set of minimal unsortable trains for two stacks is
  infinite.
- **Adeline Pierrot and Dominique Rossin**,
  [2-stack sorting is polynomial](https://arxiv.org/abs/1304.2860) and
  [2-stack pushall sortable permutations](https://arxiv.org/abs/1303.4376):
  whether two stacks can sort a given train can be decided in polynomial time.
  "Pushall" sorting (everything goes into the stacks before anything comes out)
  is what a blind sorter is reduced to here (Lemma 4 in [PROOFS.md](PROOFS.md)).
- **Andrew Elvey Price and Anthony Guttmann**,
  [Permutations sortable by two stacks in series](https://arxiv.org/abs/1510.08663);
  [OEIS A263929](https://oeis.org/A263929): 1, 2, 6, 24, 120, 720, 5018, 39374,
  337816, 3092691, ... The programs here reproduce these up to length 10 as a
  side effect.
- **Vincent Vatter**, [An assortment of problems in permutation patterns](https://arxiv.org/abs/2602.16355)
  (2026), Question 5.4, attributed there to Waton: how long is the shortest train
  three stacks in series cannot sort? This paper is also my source for the
  history of the offline problem; where other files say "Vatter's survey",
  they mean it.
- **Jay Pantone and Vincent Vatter** (2026): that length is between 17 and 21.
  Every train of length 16 is sortable, and
  6-3-12-8-17-5-2-11-7-19-14-10-4-18-13-21-16-9-20-15-1 is not. Announced in
  the updates section of Vatter's paper, in a
  [MathFest talk](https://vincevatter.com/talks/2026-mathfest-stacks/) and in a
  [JMM 2027 abstract](https://meetings.ams.org/math/jmm2027/meetingapp.cgi/Paper/69031);
  I have not seen a paper. Everything here that mentions "16" or "17 to 21" for
  three stacks is their result, taken on trust from those announcements.
- **Nehal Ahmed Shaikh**, [three-stacks](https://github.com/nehalahmedshaikh/three-stacks):
  an independent unsortable train of length 22 with a machine-checked proof, and
  a check of the length-21 one. Reading that repository's README is how I
  learned of the Pantone and Vatter bounds.

## Sorters that do not see everything

- **Murray Elder and Vincent Vatter**,
  [Problems and conjectures presented at the Third International Conference on Permutation Patterns](https://arxiv.org/abs/math/0505504)
  (2005), describe the general machine as having "complete lookahead". That is
  the only place I found the word used for stacks in series.
- **Julian West's** two-stack-sortable permutations are those sorted by a fixed
  greedy rule (always the rightmost legal move), which looks only at the next
  item.
  **Atkinson, Murphy and Ruškuc** studied the leftmost-move rule for two stacks,
  and **Rebecca Smith**, [Comparing algorithms for sorting with t stacks in series](https://arxiv.org/abs/math/0404176)
  (2004), compared the two rules for `t` stacks. These are particular sorters
  without foresight. The question here is about the best possible one.
- For stacks in **parallel** the online problem has a literature in operations
  research, because it is online colouring of permutation and circle graphs:
  **Demange, Di Stefano and Leroy-Beaulieu**,
  [On the online track assignment problem](https://doi.org/10.1016/j.dam.2012.01.002) (2012);
  **Olsen and Gross**, [An asymptotically optimal algorithm for online stacking](https://arxiv.org/abs/2006.05740) (2020).
  Those ask how many tracks an online assigner needs. I have only read their
  abstracts.

## What I believe is new

I found no earlier statement of any of these. That is a statement about two
web searches, not about the literature.

1. The question itself for stacks in series: the length of the shortest train
   that defeats every sorter with `k` stacks and lookahead `L`.
2. The values for two stacks: 5 (blind), 6 (one item ahead), 7 (two or more,
   which is the offline value).
3. The promise version for two stacks and Theorem C: two sortable trains of
   length `L + 4` that no sorter with lookahead `L` can both sort, for every
   `L >= 4`. The trains are explicit.
4. Three stacks, blind: the bounds in the README, and the family of trains of
   length 14.
5. Theorems A and B. Both are a few lines long and use the same ideas as the
   classical doubling arguments (Knuth; Tarjan; Murphy), so I would not be
   surprised if they are folklore. Theorem A: a blind sorter with one more stack
   does at least as well as a sorter who sees everything.

## What is not new

- Everything about the offline problem, including every number quoted for it.
- The counts of sortable trains that the programs print on the way.
- The idea of holding everything back and sorting at the end (Theorem A) is the
  obvious strategy; the idea of splitting by value (Theorem B) is Murphy's dual
  of Knuth's argument, as described in Vatter's survey.
