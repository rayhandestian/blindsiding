#!/usr/bin/env python3
"""SPEC: with k = 1 the offline-sortable trains are exactly those with no i<j<l and p[l] < p[i] < p[j].
Compare that with the list printed by ./game list 1 n."""
import subprocess
from itertools import permutations, combinations
for n in range(1, 9):
    out = subprocess.run(["./game", "list", "1", str(n)], capture_output=True, text=True).stdout
    got = set(tuple(map(int, l.split())) for l in out.splitlines() if l.strip())
    want = set(p for p in permutations(range(1, n + 1))
               if not any(p[l] < p[i] < p[j] for i, j, l in combinations(range(n), 3)))
    print(n, len(got), len(want), "same" if got == want else "DIFFERENT")
