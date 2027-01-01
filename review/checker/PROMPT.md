# The prompt given to the independent checker

Verbatim. `/home/claude/checker_input/` held the files now in `input/`:
`SPEC.md` as it was then (without the later "Clarifications" section) and five
families of trains. Family A is the 2,721-train list written by the
proof-number search; `data/families/k3_l0_n14.txt` is a subset of it. B is
`data/families/k2_l0_n5.txt`, C is `pq_n9.txt`, D is `k2_unsortable_n7.txt`,
and E is two of the three trains of B, as a control that should be sortable.

---

You are an independent checker. Your job is to implement a small combinatorial game from its written definition and report what you compute. You have NOT been told the expected answers, on purpose: please do not try to find them.

STRICT RULES ABOUT WHAT YOU MAY READ
- Read ONLY the files in /home/claude/checker_input/ (SPEC.md and family_A.txt ... family_E.txt).
- Do NOT read, list, grep or open anything under /home/claude/work, /home/claude/prior, /home/claude/others, or any other directory in /home/claude. Do not search the web. Do not look for existing solutions. The point of your work is that it shares nothing with another implementation that exists on this machine.
- Work only inside /home/claude/checker/ (create files there).

WHAT TO DO
1. Read /home/claude/checker_input/SPEC.md carefully. It defines a machine (k stacks in series), a sorter with lookahead L, an adversary, the statement W(k, L, n), and a "restricted game" on a set F of trains. If anything in the spec is ambiguous or seems wrong, write down exactly what and which reading you chose. That feedback is valuable.
2. Write your own program from scratch (C, C++ or Go preferred for speed; your choice) that decides W(k, L, n) exactly by game-tree search, and that decides the restricted game for a family F read from a file (one train per line, numbers separated by spaces). Correctness matters far more than elegance. Prefer a plain, obviously-correct formulation of the rules; any shortcut you add to make it faster must be one you can justify in a sentence, and please list every shortcut in your report. Also write a tiny brute-force version (e.g. Python, no shortcuts at all) and check that the two agree on every case small enough for the slow one.
3. Compute and report:
   (a) For k = 1: W(1, L, n) for L = 0, 1, 2 and n = 1..4.
   (b) For k = 2: W(2, L, n) for L = 0, 1, 2, 3, 4 and n = 1..8.
   (c) For k = 3 and L = 0: W(3, 0, n) for n = 1, 2, 3, ... as far as you can get. These get expensive quickly (the number of positions grows by roughly a factor of 10 for each extra item once n passes 9). Go as far as you can with at most about 40 minutes of compute for the largest case, and say where you stopped and why. Also k = 3 and L = 1 for n up to 10 if feasible.
   (d) The number of trains of length n that are sortable offline by k stacks, for k = 2 and n = 1..9, and for k = 3 and n = 1..8.
   (e) Restricted games. For each of these, answer "some sorter sorts all of F" or "no sorter sorts all of F":
       family_A.txt with k = 3, L = 0
       family_B.txt with k = 2, L = 0
       family_C.txt with k = 2, L = 5 and also with k = 2, L = 6
       family_D.txt with k = 2, L = 0; with k = 2, L = 7; and with k = 3, L = 0
       family_E.txt with k = 2, L = 0
   (f) c(2, L) as defined in the spec, for L = 0, 1, 2, 3, 4, 5 (you will need train lengths up to 9).
4. Write /home/claude/checker/REPORT.md containing: the tables for (a)-(f) in plain text; for each number how it was obtained and how long it took; the list of shortcuts your fast program uses and why each is sound; any disagreement between your fast and slow programs (and how you resolved it); every ambiguity you found in SPEC.md; and anything you could not finish. Keep your source files in /home/claude/checker/ too.

RESOURCE LIMITS (the machine is shared with other long jobs)
- Use at most ONE CPU core at a time and at most 4 GB of memory. Do not start parallel jobs.
- No single run longer than about 40 minutes.
- If a computation is infeasible, say so rather than guessing. Never report a value you did not compute.

Your final message should be a short summary of REPORT.md: the tables, the ambiguities, and what you could not finish.
