#!/usr/bin/env python3
"""Check the details of worked example 2 in SPEC.md with the plain brute force (no memo)."""
import brute
B = [(2, 3, 5, 4, 1), (2, 4, 3, 5, 1), (2, 4, 5, 1, 3)]
k, L, n = 2, 0, 5
print("whole family B, blind, 2 stacks: sorter wins =", brute.R(k, L, B))
for sub in ([B[0], B[1]], [B[0], B[2]], [B[1], B[2]]):
    print("sub-family", sub, ": sorter wins =", brute.R(k, L, sub))
sw = brute.make_solver(k, L, n, B, False).sorter_wins
# after take 2 (forced: every train starts with 2)
print("after take 2, 2 on S1:                    sorter wins =", sw((2,), 1, ((2,), ()), ()))
# case 1: 2 stays on S1, sorter takes, adversary answers 4  /  answers 3
print("2 left on S1, take, adversary gives 4:    sorter wins =", sw((2, 4), 2, ((2, 4), ()), ()))
print("2 left on S1, take, adversary gives 3:    sorter wins =", sw((2, 3), 2, ((2, 3), ()), ()))
# case 2: 2 shifted to S2, sorter takes, adversary answers 3 / answers 4
print("2 shifted to S2, take, adversary gives 3: sorter wins =", sw((2, 3), 2, ((3,), (2,)), ()))
print("2 shifted to S2, take, adversary gives 4: sorter wins =", sw((2, 4), 2, ((4,), (2,)), ()))
