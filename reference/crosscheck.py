"""Compare the fast solver with the reference on every case both can do."""
import subprocess, sys, time
sys.path.insert(0, 'reference')
from ref import sorter_wins
cases = []
for k in (1, 2, 3):
    for ell in range(0, 5):
        nmax = {1: 6, 2: 8, 3: 8}[k]
        if k == 3 and ell >= 2: nmax = 7
        cases.append((k, ell, nmax))
bad = 0
for k, ell, nmax in cases:
    out = subprocess.run(['solver/target/release/solver', str(k), str(ell), str(nmax)],
                         capture_output=True, text=True).stdout.split('\n')
    fast = {}
    for line in out:
        f = line.split()
        if len(f) >= 4:
            fast[int(f[2][2:])] = f[3]
    for n in range(1, nmax + 1):
        if n not in fast:
            break  # fast solver stops at the first loss
        t = time.time()
        r = 'W' if sorter_wins(n, k, ell) else 'L'
        ok = (r == fast[n])
        bad += (not ok)
        print(k, ell, n, r, fast[n], 'ok' if ok else 'MISMATCH', '%.1fs' % (time.time() - t), flush=True)
        if r == 'L':
            break
print('mismatches:', bad)
