"""Subsets of the 1,152-train list, as controls for a verifier that must be
able to answer both ways. Deterministic (seeded)."""
import random, sys
src, out = sys.argv[1], sys.argv[2]
rows = [l.strip() for l in open(src) if l.strip()]
assert len(rows) == 1152
def w(name, sel):
    open(f"{out}/{name}.txt", "w").write("\n".join(sel) + "\n")
w("one_train", rows[:1])
w("second_car_5", [r for r in rows if r.split()[1] == "5"])
w("second_car_11", [r for r in rows if r.split()[1] == "11"])
for pct in (50, 75, 90, 95, 99):
    for seed in (1, 2, 3):
        rng = random.Random(1000 * pct + seed)
        w(f"random_{pct}pct_seed{seed}", [r for r in rows if rng.random() * 100 < pct])
for seed in (1, 2, 3, 4, 5, 6):
    rng = random.Random(seed)
    i = rng.randrange(len(rows))
    w(f"drop_one_seed{seed}", rows[:i] + rows[i + 1:])
# contiguous blocks removed (the list is sorted, so a block is a subtree-ish chunk)
for b in range(8):
    w(f"drop_block_{b}", rows[:b * 144] + rows[(b + 1) * 144:])
