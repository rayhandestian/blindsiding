#!/usr/bin/env python3
"""Put the numbers from data/summary.json into README.md.

A number in the README that comes from the data is written as
    <!--v:KEY-->value<!--/v-->
and this script rewrites the value. `--check` changes nothing and fails if any
value in the README differs from the data.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import derive


def commas(x):
    return '{:,}'.format(x)


def values():
    s = derive.main()
    v = {}
    for key, d in s['free'].items():
        k, L = key.split(',')
        v['can_%s_%s' % (k, L)] = str(d['sorter_wins_up_to'])
        if d['adversary_wins_from'] is not None:
            v['cannot_%s_%s' % (k, L)] = str(d['adversary_wins_from'])
        v['exact_%s_%s' % (k, L)] = 'yes' if d['exact'] else 'no'
    for L, d in s['c2'].items():
        v['c2_%s' % L] = str(d['value'])
        v['c2can_%s' % L] = str(d['value'] - 1)
    v['c2_known_up_to'] = str(max(int(L) for L in s['c2']))
    v['twins_none_up_to'] = str(s['twins_none_up_to'])
    for name, d in s['families'].items():
        v['family_%s' % name.replace('.txt', '')] = commas(d['trains'])
    for n, c in s['sortable_counts_k2'].items():
        v['sortable2_%s' % n] = commas(c)
    for field, val in s.get('shrink_k3_l0_n14', {}).items():
        v['shrink_%s' % field] = commas(val)
    for field, val in s.get('crosscheck', {}).items():
        v['crosscheck_%s' % field] = commas(val)
    for name, d in s['big_runs'].items():
        slug = name.replace(' ', '_').replace('=', '')
        for field, val in d.items():
            if field == 'secs':
                v['%s_minutes' % slug] = '%d' % round(val / 60)
            else:
                v['%s_%s' % (slug, field)] = commas(val)
    return v


def main(check=False):
    path = os.path.join(ROOT, 'README.md')
    text = open(path).read()
    v = values()
    missing = []

    def repl(m):
        key = m.group(1)
        if key not in v:
            missing.append(key)
            return m.group(0)
        return '<!--v:%s-->%s<!--/v-->' % (key, v[key])

    new = re.sub(r'<!--v:([A-Za-z0-9_.=-]+)-->(.*?)<!--/v-->', repl, text, flags=re.S)
    if missing:
        print('no data for:', sorted(set(missing)))
        return 1
    if check:
        if new != text:
            old_vals = dict(re.findall(r'<!--v:([A-Za-z0-9_.=-]+)-->(.*?)<!--/v-->', text, flags=re.S))
            for k2, val in old_vals.items():
                if v.get(k2) != val:
                    print('README says %s = %r, data says %r' % (k2, val, v.get(k2)))
            return 1
        print('README numbers match the data (%d marked values)' % len(re.findall(r'<!--v:', text)))
        return 0
    open(path, 'w').write(new)
    print('README filled (%d marked values)' % len(re.findall(r'<!--v:', new)))
    return 0


if __name__ == '__main__':
    sys.exit(main(check='--check' in sys.argv))
