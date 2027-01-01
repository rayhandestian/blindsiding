#!/usr/bin/env python3
"""Run the solvers and write their results to data/.

usage: run_tables.py TIER [TIER ...]      TIER is quick, medium or heavy

Each tier is a list of commands. Every line a program prints is parsed into a
record; the records of a tier go to data/results-TIER.jsonl, sorted, without
timings, so that a second run produces the same bytes. Timings go to
data/timings-TIER.jsonl, which is not compared with anything.
"""
import json
import os
import re
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(ROOT, 'solver', 'target', 'release')
FAM = os.path.join(ROOT, 'data', 'families')

# (program, args, env)
TIERS = {
    'quick': [
        ('solver', ['1', '0', '4'], {}),
        ('solver', ['1', '1', '4'], {}),
        ('solver', ['1', '2', '4'], {}),
        ('solver', ['2', '0', '8'], {}),
        ('solver', ['2', '1', '8'], {}),
        ('solver', ['2', '2', '8'], {}),
        ('solver', ['2', '3', '8'], {}),
        ('solver', ['2', '4', '8'], {}),
        ('solver', ['2', '5', '8'], {}),
        ('solver', ['2', '6', '8'], {}),
        ('solver', ['3', '0', '10'], {}),
        ('solver', ['3', '1', '9'], {}),
        ('solver', ['3', '2', '8'], {}),
        ('pns', ['1', '0', '3', '100000'], {}),
        ('pns', ['2', '0', '4', '100000'], {}),
        ('pns', ['2', '0', '5', '100000'], {}),
        ('pns', ['2', '1', '5', '100000'], {}),
        ('pns', ['2', '1', '6', '100000'], {}),
        ('pns', ['2', '2', '6', '100000'], {}),
        ('pns', ['2', '2', '7', '100000'], {}),
        ('pns', ['3', '0', '9', '10000000'], {}),
        ('promise', ['2', '0', '8'], {}),
        ('promise', ['2', '1', '8'], {}),
        ('promise', ['2', '2', '8'], {}),
        ('promise', ['2', '3', '8'], {}),
        ('promise', ['2', '4', '8'], {}),
        ('promise', ['2', '5', '9'], {}),
        ('twins', ['4', '9'], {}),
        ('family', ['2', '0', os.path.join(FAM, 'k2_l0_n5.txt')], {}),
        ('family', ['2', '1', os.path.join(FAM, 'k2_l1_n6.txt')], {}),
        ('family', ['2', '2', os.path.join(FAM, 'k2_unsortable_n7.txt')], {}),
        ('family', ['2', '2', os.path.join(FAM, 'promise_k2_l2_n7.txt')], {}),
        ('family', ['2', '3', os.path.join(FAM, 'promise_k2_l3_n7.txt')], {}),
        ('family', ['2', '4', os.path.join(FAM, 'pq_n8.txt')], {}),
        ('family', ['2', '5', os.path.join(FAM, 'pq_n9.txt')], {}),
        ('family', ['3', '0', os.path.join(FAM, 'k3_l0_n14.txt')], {}),
    ],
    'medium': [
        ('solver', ['3', '0', '11', '11'], {'STORE_MIN': '3'}),
        ('solver', ['3', '1', '10', '10'], {}),
        ('pns', ['3', '0', '10', '100000000'], {}),
        ('promise', ['2', '6', '10', '9'], {}),
        ('twins', ['10', '10'], {}),
    ],
    'heavy': [
        ('solver', ['3', '0', '12', '12'], {'STORE_MIN': '4'}),
        ('solver', ['3', '0', '13', '13'], {'STORE_MIN': '4'}),
        ('solver', ['3', '1', '11', '11'], {'STORE_MIN': '3'}),
        ('pns', ['3', '0', '14', '100000000'], {}),
        ('twins', ['11', '12'], {}),
    ],
}


def parse(program, line):
    """Turn one output line into (record, timing) or None."""
    line = line.strip()
    if program == 'solver':
        m = re.match(r'k=(\d+) l=(\d+) n=(\d+) ([WL]) positions=(\d+) .*secs=([\d.]+)', line)
        if m:
            k, l, n, r, pos, secs = m.groups()
            return ({'program': 'solver', 'game': 'free', 'k': int(k), 'lookahead': int(l), 'n': int(n),
                     'sorter_wins': r == 'W'}, {'positions_stored': int(pos), 'secs': float(secs)})
    elif program == 'pns':
        m = re.match(r'pns k=(\d+) l=(\d+) n=(\d+) (\S) pn=\d+ dn=\d+ expansions=(\d+) table=(\d+) secs=([\d.]+)', line)
        if m:
            k, l, n, r, exp, tab, secs = m.groups()
            return ({'program': 'pns', 'game': 'free', 'k': int(k), 'lookahead': int(l), 'n': int(n),
                     'sorter_wins': {'W': True, 'L': False}.get(r)},
                    {'expansions': int(exp), 'table': int(tab), 'secs': float(secs)})
    elif program == 'promise':
        m = re.match(r'promise k=(\d+) l=(\d+) n=(\d+) ([WL]) sortable=(\d+) .*secs=([\d.]+)$', line)
        if m:
            k, l, n, r, srt, secs = m.groups()
            return ({'program': 'promise', 'game': 'promise', 'k': int(k), 'lookahead': int(l), 'n': int(n),
                     'sorter_wins': r == 'W', 'sortable_trains': int(srt)}, {'secs': float(secs)})
    elif program == 'twins':
        m = re.match(r'twins n=(\d+) sortable=(\d+) twin_pairs=(\d+) secs=([\d.]+)', line)
        if m:
            n, srt, tw, secs = m.groups()
            return ({'program': 'twins', 'game': 'twins', 'k': 2, 'n': int(n), 'sortable_trains': int(srt),
                     'twin_pairs': int(tw)}, {'secs': float(secs)})
    elif program == 'family':
        m = re.match(r'(\d+) trains of length (\d+), k=(\d+), lookahead (\d+): (.*) \(([\d.]+)s\)', line)
        if m:
            cnt, n, k, l, verdict, secs = m.groups()
            return ({'program': 'family', 'game': 'family', 'k': int(k), 'lookahead': int(l), 'n': int(n),
                     'trains': int(cnt), 'sorter_wins': verdict != 'no sorter sorts them all'},
                    {'secs': float(secs)})
    return None


def run_tier(tier):
    records, timings = [], []
    for program, args, env in TIERS[tier]:
        e = dict(os.environ)
        e.update(env)
        t0 = time.time()
        cmd = [os.path.join(BIN, program)] + args
        label = ' '.join([program] + [os.path.relpath(a, ROOT) if os.path.isabs(a) else a for a in args])
        print('running', label, flush=True)
        out = subprocess.run(cmd, capture_output=True, text=True, env=e)
        if out.returncode not in (0,):
            print(out.stdout, out.stderr)
            raise SystemExit('failed: ' + label)
        for line in out.stdout.splitlines():
            p = parse(program, line)
            if p:
                rec, tim = p
                if program == 'family':
                    rec['file'] = os.path.relpath(args[2], ROOT)
                records.append(rec)
                t = dict(rec)
                t.update(tim)
                timings.append(t)
        print('   %.1fs' % (time.time() - t0), flush=True)
    records.sort(key=lambda r: json.dumps(r, sort_keys=True))
    os.makedirs(os.path.join(ROOT, 'data'), exist_ok=True)
    with open(os.path.join(ROOT, 'data', 'results-%s.jsonl' % tier), 'w') as f:
        for r in records:
            f.write(json.dumps(r, sort_keys=True) + '\n')
    with open(os.path.join(ROOT, 'data', 'timings-%s.jsonl' % tier), 'w') as f:
        for r in timings:
            f.write(json.dumps(r, sort_keys=True) + '\n')
    print('%s: %d records' % (tier, len(records)))


if __name__ == '__main__':
    tiers = sys.argv[1:] or ['quick']
    for t in tiers:
        run_tier(t)
