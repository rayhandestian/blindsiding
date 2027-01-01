# The prompt given to the referee

Verbatim.

---

You are a referee. You have not seen this work before. Your job is to find errors in a short mathematical write-up, not to be polite about it.

Read two files, and only these two, in the repository /home/claude/work:
  - docs/SPEC.md   (the definition of a game about sorting with stacks in series)
  - docs/PROOFS.md (lemmas, Theorems A, B, C, Propositions D, E, with proofs)
Do not read any other file in /home/claude/work (no README, no notes, no code, no data, no review folder), and do not read anything under /home/claude/checker, /home/claude/prior or /home/claude/others. Do not search the web. You may write and run your own small programs (put them in /home/claude/referee/, which you should create) to test statements; keep them simple and independent: write them from SPEC.md alone.

What to do:
1. Check every lemma, theorem and proposition in PROOFS.md line by line. For each, say one of: "correct as written", "correct but the proof has a gap" (say exactly where and how to fill it), "statement is wrong" (give a counterexample), or "I could not decide" (say why). Pay particular attention to:
   - Lemma 2 and Lemma 4 (are the simulation arguments airtight? does the adversary being adaptive matter?),
   - section 2, shortcut (b) ("only options that touch stack 1"): is the domination argument valid, including when the sorter has lookahead, and including the remark about passing the next number out?
   - Theorem B for L >= 1 (is lookahead 1 for the sub-sorter really available?),
   - Theorem C: all four sub-proofs and especially the case analysis showing that P cannot be sorted when 2 is left on stack 1. Is every case covered? Are the boundary cases r = 0 and r = 1 handled by the text as written (e.g. is "y" right, is the run R allowed to be empty everywhere it is used)? Is fact (F1) stated correctly and used correctly? Is the Corollary's count of what the sorter has seen right (off-by-one)?
   - Propositions D and E: are all sorter options really covered?
2. Independently test Theorem C by program for r = 0..6: write your own brute-force search (from SPEC.md) that, for each of the two trains P and Q, decides whether it can be sorted offline by two stacks when the first decision is forced each way (2 shifted to stack 2 before the second item is taken / 2 still on stack 1 when the second item is taken). Report what you find.
3. Independently test Proposition D and E by program: the three trains of D with two stacks and a blind sorter; the two trains of E with two stacks and lookahead 1 (restricted game as defined in SPEC.md). Also check W(2,0,4) is true.
4. List anything that is unclear, ambiguous, overstated, or where the text says "proved" but what is given is only a sketch.

Write your report to /home/claude/referee/REPORT.md: a table of verdicts first, then details. Be specific (quote the sentence you object to). If everything holds, say so plainly, and say what you did not check. Use at most one CPU core and 2 GB of memory; the machine is shared. Your final message should be a short summary of the report.
