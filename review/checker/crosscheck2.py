#!/usr/bin/env python3
"""Compare plain (plain.cpp, no shortcuts) with game (game.cpp, fast) and game with shortcuts off,
and with plain run with its optional dead/closed checks.
Usage: crosscheck2.py W | R seed trials | count | opts"""
import subprocess, sys, time, random, os

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True).stdout

def val(o):
    if "= TRUE" in o or "SOME SORTER" in o: return True
    if "= FALSE" in o or "NO SORTER" in o: return False
    raise RuntimeError("no result: " + o)

OPTSETS = [
    [],
    ["greedy=0", "dead=0", "closed=0", "empty=0", "etc=0", "relabel=0", "compact=0"],
    ["compact=0"], ["relabel=0"], ["greedy=0"], ["dead=0"], ["closed=0"], ["empty=0"], ["etc=0"], ["adv=0"],
    ["closed1=1"], ["orde=tb", "ordf=tda"], ["tablemb=1"], ["tablemb=1", "compact=0"], ["verify=1"],
]
bad = 0
mode = sys.argv[1]
t0 = time.time()
if mode == "W":
    cases = [(1, L, n) for L in range(0, 4) for n in range(1, 9)] + \
            [(2, L, n) for L in range(0, 7) for n in range(1, 9)] + \
            [(3, L, n) for L in range(0, 3) for n in range(1, 8)]
    for (k, L, n) in cases:
        t1 = time.time()
        p = val(run(["./plain", "W", str(k), str(L), str(n)]))
        for extra in (["dead"], ["closed"], ["dead", "closed", "outfirst"]):
            pf = val(run(["./plain", "W", str(k), str(L), str(n)] + extra))
            if pf != p:
                bad += 1
                print("MISMATCH plain vs plain+flags W", k, L, n, p, pf, extra)
        res = []
        for opts in OPTSETS:
            g = val(run(["./game", "W", str(k), str(L), str(n)] + opts))
            res.append(g)
            if g != p:
                bad += 1
                print("MISMATCH W", k, L, n, "plain", p, "game", g, opts)
        print("W(%d,%d,%d) plain=%s game(all %d option sets)=%s  %.1fs" % (k, L, n, p, len(OPTSETS), set(res), time.time() - t1), flush=True)
elif mode == "R":
    rnd = random.Random(int(sys.argv[2]))
    trials = int(sys.argv[3])
    sortable_cache = {}
    def sortable(k, n):
        if (k, n) not in sortable_cache:
            o = run(["./game", "list", str(k), str(n)])
            sortable_cache[(k, n)] = [tuple(map(int, l.split())) for l in o.splitlines() if l.strip()]
        return sortable_cache[(k, n)]
    for trial in range(trials):
        k = rnd.choice([1, 2, 2, 2, 3, 3])
        n = rnd.choice([5, 6, 7, 8] if k < 3 else [5, 6, 7])
        L = rnd.choice([0, 0, 0, 1, 2, 3, 4])
        size = rnd.choice([1, 2, 3, 4, 6, 10, 20, 40])
        kind = rnd.choice(["random", "sortable", "sortable", "prefix"])
        if kind == "random":
            pool = None
        else:
            pool = sortable(k, n)
        F = set()
        base = list(range(1, n + 1))
        if kind == "prefix":
            # trains sharing a random prefix: closer to an interesting adversary family
            pre = rnd.choice(pool)[:rnd.randint(1, n - 2)]
            pool = [p for p in pool if p[:len(pre)] == pre]
        tries = 0
        while len(F) < size and tries < 1000:
            tries += 1
            if pool is None:
                p = base[:]; rnd.shuffle(p); F.add(tuple(p))
            else:
                F.add(rnd.choice(pool))
        F = sorted(F)
        fn = "/tmp/checker_fam2_%d.txt" % os.getpid()
        with open(fn, "w") as fh:
            for p in F:
                fh.write(" ".join(map(str, p)) + "\n")
        p = val(run(["./plain", "R", str(k), str(L), fn]))
        for extra in (["dead"], ["closed"], ["dead", "closed", "outfirst"]):
            pf = val(run(["./plain", "R", str(k), str(L), fn] + extra))
            if pf != p:
                bad += 1
                print("MISMATCH plain vs plain+flags R", k, L, F, p, pf, extra)
        res = []
        for opts in OPTSETS:
            g = val(run(["./game", "R", str(k), str(L), fn] + opts))
            res.append(g)
            if g != p:
                bad += 1
                print("MISMATCH R k=%d L=%d F=%s plain=%s game=%s %s" % (k, L, F, p, g, opts))
        print("trial", trial, "k", k, "L", L, "n", n, "kind", kind, "|F|", len(F), "plain", p, "game", set(res), flush=True)
elif mode == "count":
    for k, n in [(1, n) for n in range(1, 9)] + [(2, n) for n in range(1, 9)] + [(3, n) for n in range(1, 8)]:
        p = int(run(["./plain", "count", str(k), str(n)]).split("= ")[1].split()[0])
        for opts in OPTSETS:
            g = int(run(["./game", "count", str(k), str(n)] + opts).split(") = ")[1].split()[0])
            if g != p:
                bad += 1
                print("MISMATCH count", k, n, p, g, opts)
        print("count(k=%d,n=%d) plain=%d game=%d" % (k, n, p, g), flush=True)
print("mismatches:", bad, " time %.1fs" % (time.time() - t0))
