#!/usr/bin/env python3
"""Theorem C for r = 0..14 with the F1-pruned wide-key search only (offline2w_f1)."""
import subprocess, os
here = os.path.dirname(os.path.abspath(__file__))
ok = True
for r in range(0, 15):
    n = r + 8
    a, b, c, d, e = n - 4, n - 3, n - 2, n - 1, n
    R = list(range(4, r + 4))
    P = [2] + R + [b, 3, c, e, 1, d, a]
    Q = [2] + R + [b, 3, c, e, a, 1, d]
    for name, t, expect in (("P", P, (1, 1, 0)), ("Q", Q, (1, 0, 1))):
        got = tuple(int(subprocess.run([os.path.join(here, "offline2w_f1"), "train", str(m)] + list(map(str, t)),
                    capture_output=True, text=True, check=True).stdout.split()[0]) for m in (0, 1, 2))
        ok &= got == expect
        print(r, n, name, got, "OK" if got == expect else "MISMATCH")
print("ALL OK" if ok else "MISMATCH")
