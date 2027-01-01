#!/usr/bin/env python3
"""Compare brute.py (plain rules) with the fast program on every small case.
Usage: crosscheck.py [pure|memo] kmax-list...   (see bottom)"""
import subprocess, sys, time, itertools, random, os
import brute

def fast(args):
    out = subprocess.run(["./game"] + args, capture_output=True, text=True).stdout
    return out

def fastW(k, L, n, opts=()):
    o = fast(["W", str(k), str(L), str(n)] + list(opts))
    return "= TRUE" in o, o

def fastR(k, L, fn, opts=()):
    o = fast(["R", str(k), str(L), fn] + list(opts))
    assert "SORTER" in o, o
    return "SOME SORTER" in o, o

bad = 0
def check(name, a, b):
    global bad
    if a != b:
        bad += 1
        print("MISMATCH", name, "brute=", a, "fast=", b)

mode = sys.argv[1]
t0 = time.time()
if mode == "W":
    # W(k,L,n): list of (k, L, n, memo)
    cases = []
    for k in (1, 2, 3):
        for L in range(0, 6):
            for n in range(1, 8):
                cases.append((k, L, n))
    limit_pure = {1: 6, 2: 5, 3: 4}      # pure recursion (no table) up to this n
    limit_memo = {1: 7, 2: 7, 3: 6}      # with table on the literal position
    skip_before = tuple(int(x) for x in sys.argv[2].split(",")) if len(sys.argv) > 2 else None
    for (k, L, n) in cases:
        if skip_before and (k, L, n) < skip_before:
            continue
        if (k == 2 and L >= 3 and n >= 7) or (k == 3 and n >= 6 and L >= 1):
            continue   # too slow for the Python brute force; covered by plain.cpp
        f, _ = fastW(k, L, n)
        if n <= limit_pure[k]:
            check("W pure %d %d %d" % (k, L, n), brute.W(k, L, n, False), f)
        if n <= limit_memo[k]:
            t1 = time.time()
            b = brute.W(k, L, n, True)
            check("W memo %d %d %d" % (k, L, n), b, f)
            print("W(%d,%d,%d) brute=%s fast=%s  (%.1fs)" % (k, L, n, b, f, time.time() - t1), flush=True)
elif mode == "R":
    # random restricted families
    rnd = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
    cnt = 0
    for trial in range(int(sys.argv[3]) if len(sys.argv) > 3 else 300):
        k = rnd.choice([1, 2, 2, 2, 3])
        n = rnd.choice([3, 4, 5, 5, 6, 6] if k < 3 else [4, 5, 6])
        L = rnd.choice([0, 0, 0, 1, 2, 3])
        size = rnd.choice([1, 2, 2, 3, 3, 4, 5, 8, 12])
        import math
        size = min(size, math.factorial(n))
        F = set()
        base = list(range(1, n + 1))
        while len(F) < size:
            p = base[:]
            rnd.shuffle(p)
            F.add(tuple(p))
        F = sorted(F)
        fn = "/tmp/checker_fam_%d.txt" % os.getpid()
        with open(fn, "w") as fh:
            for p in F:
                fh.write(" ".join(map(str, p)) + "\n")
        b = brute.R(k, L, F, True)
        for opts in ((), ("greedy=0", "dead=0", "closed=0", "empty=0", "etc=0"), ("adv=0",)):
            f, _ = fastR(k, L, fn, opts)
            check("R k=%d L=%d F=%s opts=%s" % (k, L, F, opts), b, f)
        cnt += 1
        print("trial", trial, "k", k, "L", L, "n", n, "size", size, "brute", b, flush=True)
    print("restricted random families checked:", cnt)
elif mode == "count":
    for k in (1, 2, 3):
        for n in range(1, {1: 8, 2: 7, 3: 6}[k]):   # larger n take the Python brute force too long
            b = brute.count(k, n, True)
            o = fast(["count", str(k), str(n)])
            f = int(o.split("=")[3].split()[0]) if False else int(o.split(") = ")[1].split()[0])
            check("count %d %d" % (k, n), b, f)
            print("count(k=%d,n=%d) brute=%d fast=%d" % (k, n, b, f), flush=True)
print("mismatches:", bad, " time %.1fs" % (time.time() - t0))
