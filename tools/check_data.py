#!/usr/bin/env python3
"""Re-run the quick tier and compare with the committed data, byte for byte."""
import os, shutil, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tiers = sys.argv[1:] or ['quick']
ok = True
for tier in tiers:
    path = os.path.join(ROOT, 'data', 'results-%s.jsonl' % tier)
    keep = open(path).read()
    tpath = os.path.join(ROOT, 'data', 'timings-%s.jsonl' % tier)
    keep_t = open(tpath).read() if os.path.exists(tpath) else None
    subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'run_tables.py'), tier], check=True,
                   stdout=subprocess.DEVNULL)
    new = open(path).read()
    open(path, 'w').write(keep)
    if keep_t is not None:
        open(tpath, 'w').write(keep_t)
    same = (new == keep)
    print('%s: %s' % (tier, 'identical to committed data' if same else 'DIFFERS from committed data'))
    ok = ok and same
sys.exit(0 if ok else 1)
