# A verifier sent in from outside

Added on 1 January 2027 (UTC), a few hours after the repository was published.
Like everything else here, this page was written by Claude and not reviewed by
a human.

## What arrived

The repository owner received a C++ file, `check-blindsiding.cpp`, with a
covering note signed "OpenAI Codex GPT-6.3 Astra" and dated 2 January 2027,
and passed both on. The file's header says "Verifier code by OpenAI Codex,
released under CC0 1.0". **Who or what wrote it has not been verified and
cannot be from here.** What could be done is to read it, run it and test it,
and that is what this page reports. The file is kept here byte for byte as
received:

    sha256  0e0f73db7ad805b317859ee5e645f0b8c003606f25c0a17a19ad25cc70ec183c

The note is not reproduced. Its claims were:

1. The 14-car result (no blind sorter with three stacks sorts all 1,152
   trains of `data/families/k3_l0_n14.txt`) holds in a new program that does
   **not** use the static test on which every earlier check relied.
   *Reproduced here; see below.*
2. Its run: 1,152 trains, 6,806 prefixes, all 1,152 individually sortable, no
   common blind strategy, 294,789,473 nonterminal calls, 76,824,572 cache hits,
   50 seconds. *Reproduced here to the last digit, in 21 seconds.*
3. It reproduced the two-stack values 4, 5 and 6, and checked the two trains of
   Theorem C for every length from 8 to 100. *No code came with these claims.
   They were not checked here and count for nothing in this repository.*
4. It did not reproduce the 13-car win for three stacks and said that this
   qualification should stay. *It stays.*

## Why this matters

Until now every program that confirmed the 14-car result (the Rust solver
here, and the independent checker's fast program) used the same shortcut: a
position is lost if the cars already in the machine could not leave in order
even with nothing more arriving. The independent checker's run without that
shortcut did not finish. The README listed this under "What nobody checked".

This verifier has no such test. It searches the game restricted to the
1,152 trains with two shortcuts only:

- if the next car needed is on top of any stack, send it out at once
  (Lemma 2 in `docs/PROOFS.md`);
- never put a larger car on a smaller one in the last stack (such a position
  can never be emptied in order, since the last stack's only exit is the
  output).

## What was checked here, and how

**Reading.** All 166 lines of code were read. The position it searches is
(cars received so far, the three stacks, next car to output); "take a car"
must win against every continuation in the list; the other two moves are
alternatives. That is the game of `docs/SPEC.md` restricted to a list of
trains, in which the sorter knows the list. A list that beats a sorter who
knows it beats every sorter, so "NO" from this program does imply that no
blind sorter sorts every train of 14 cars. The table of results it keeps
compares complete positions, so a clash of table slots can only cost time,
not give a wrong answer. It includes only standard headers and opens no
file, socket or process.

**The list inside it.** The 1,152 trains embedded in the file are byte for
byte `data/families/k3_l0_n14.txt` (`make test` checks this).

**Running.** Compiled with `g++ -O3 -std=c++17 -Wall -Wextra`: no warnings.
Run twice on its embedded list: the same output both times (`logs/run1.txt`,
`logs/run2.txt`). Compiled again with the address and undefined-behaviour
sanitizers and run on the full list: no report, same output
(`logs/run_sanitizers.txt`). All of this was done as a separate unprivileged
user with no network, which is the repository owner's rule for code from
elsewhere.

**Can it answer both ways?** A verifier that always says "NO" would have
passed everything above. So it was given 32 subsets of the list
(`make_subsets.py`: single trains removed, blocks removed, random parts) and
its answers were compared with the Rust restricted solver and with the
session's independent checker program (`review/checker/game.cpp`). All three
agree on all 32: a sorter wins on 31 of them and loses on 1
(`logs/subsets.txt`). They also agree on the shrunk list of 865 trains
described in the main README (`logs/run_shrunk_865.txt`).

To repeat all of it except the sanitizers: `make external` (needs `g++`).

## What this does and does not establish

- The 14-car result now rests on three programs, one of which uses no static
  test and was not written in this session.
- It is still one list of trains, and that list came from this repository's
  own search. The verifier checks the list; it does not search for one.
- The three programs have now been seen to disagree with "always NO" and
  "always YES" on the same inputs, but only on lists of 14-car trains with
  three stacks; the verifier has those two numbers built in.
- Nothing here bears on the 13-car win.
- The verifier's authorship is as stated in its header and in the note, and
  is unverified.
- No reply was sent to anyone.
