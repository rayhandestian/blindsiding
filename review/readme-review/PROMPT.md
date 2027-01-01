# The prompt given to the README reviewer

Verbatim.

---

You are reviewing a small research repository before it is published. You have not seen it before and you did not write it. The repository is at /home/claude/work. Your job is to find every place where the write-up says more than the data and proofs support, says something false, or would mislead a reader. Do not fix anything yourself and do not modify any file outside /home/claude/work/review/readme-review/.

Read README.md first, as an outsider would. Then check it against the rest: docs/SPEC.md, docs/PROOFS.md, docs/PRIOR-WORK.md, docs/MAKING-OF.md, PREDICTIONS.md, NOTES.md, data/ (results-*.jsonl, summary.json, families/, strategies/, logs/, README.md), review/README.md with review/checker/REPORT.md and review/referee/REPORT.md, the Makefile, tools/, reference/, tests/, docs/index.html. Ignore scratch/ and solver/target/.

Do these things:
1. For every number and every factual claim in README.md, find where it comes from (a data file, a log, a proof, a review report, a cited paper) and say whether it is supported. Make a table: claim, source, verdict (supported / not supported / partly / could not check). Include the claims in the "In plain words" list, both tables, "What is proved, what is computed, what is guessed", "How it was checked", "What nobody checked", and "Predictions".
2. Check the numbers that are NOT wrapped in <!--v:...--> markers especially (those are typed by hand): times ("about two hours", "under seven minutes"), counts of trains, "3 cars out of 16", "lengths 8 to 22", the number of predictions right and wrong, and anything about other people's results (Knuth, Tarjan, Pantone and Vatter: 16, 17 to 21, 21).
3. Run what can be run cheaply and report the outcome: `make build` then `python3 -m pytest -q`; `python3 tools/fill_readme.py --check`; `python3 tools/verify_strategy.py data/strategies/*.json`; `python3 reference/check_family.py 2 0 data/families/k2_l0_n5.txt`; `python3 reference/check_family.py 2 1 data/families/k2_l1_n6.txt`; `solver/target/release/family 3 0 data/families/k3_l0_n14.txt`; `python3 tools/check_data.py quick`. Do not run anything that takes more than about five minutes, and do not run `make heavy`.
4. Check that the README keeps apart what is proved, what is computed with a certificate, what is computed by search only, and what is guessed, and that nothing is in a stronger category than it deserves. In particular: is anything called "proved" that rests on a computation? Is "what nobody checked" complete, or is something missing from it?
5. Check the statements about what is new and about prior work for overclaiming. You may not search the web; judge only whether the wording matches the caution in docs/PRIOR-WORK.md.
6. Check consistency between files: do README.md, docs/index.html, docs/MAKING-OF.md, PREDICTIONS.md, review/README.md and data/README.md agree with each other on every number and on the order of events? Do all relative links in README.md point to files that exist?
7. Read as a non-specialist: is the opening understandable without knowing what a stack or a permutation is? Point to sentences that are unclear or that use a term before explaining it.
8. Note anything else a careful reader would object to: hype, vague words, missing caveats, places where the text is hard to follow.

Write your report to /home/claude/work/review/readme-review/REPORT.md. Put a short list of the most serious problems first (or say there are none), then the claim table, then the results of what you ran, then the smaller points. Quote the sentence you object to each time and say what would fix it. Use at most one CPU core. Your final message should be a short summary of the report.
