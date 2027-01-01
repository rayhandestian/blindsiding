"""Check directly that no single train can be removed from a losing family:
the family is losing, and the family without any one train is not.
Usage: check_minimal.py K ELL FAMILY [--jobs N]     (exit 0 if so)"""
import os, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shrink_family import losing

k, ell, src = sys.argv[1:4]
jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 2
rows = [l.strip() for l in open(src) if l.strip()]
assert losing(k, ell, rows), "not a losing family"
with ThreadPoolExecutor(jobs) as ex:
    still = list(ex.map(lambda i: losing(k, ell, rows[:i] + rows[i + 1:]), range(len(rows))))
bad = [i + 1 for i, s in enumerate(still) if s]
print(f"{len(rows)} trains: losing; removable single trains: {len(bad)} {bad[:10]}")
sys.exit(1 if bad else 0)
