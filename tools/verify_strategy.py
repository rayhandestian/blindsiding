#!/usr/bin/env python3
"""Run a sorter strategy table on every train and check that each comes out sorted.

This file shares no code with the solvers. It only knows the machine:
k stacks in series, take / shift / out, and what the sorter is allowed to see
(the stacks, the number of values already output, the next L items).

usage: verify_strategy.py TABLE.json [TABLE.json ...]
"""
import json
import sys
from itertools import permutations


def situation(stacks, out, window):
    return '|'.join(','.join(map(str, s)) for s in stacks) + ';%d;' % out + ','.join(map(str, window))


def run(table, k, L, train):
    """Returns None if the train is sorted, else a description of what went wrong."""
    n = len(train)
    stacks = [[] for _ in range(k)]
    out = 0
    pos = 0
    steps = 0
    while True:
        steps += 1
        if steps > 10 * n + 10:
            return 'does not terminate'
        sit = situation(stacks, out, train[pos:pos + L])
        if sit not in table:
            return 'no entry for situation ' + sit
        took = False
        for m in table[sit]:
            if took:
                return 'move after take in entry ' + sit
            if m == 't':
                if pos >= n:
                    return 'take from empty input at ' + sit
                stacks[0].append(train[pos])
                pos += 1
                took = True
            elif m == 'o':
                if not stacks[k - 1] or stacks[k - 1][-1] != out + 1:
                    return 'bad out at ' + sit
                stacks[k - 1].pop()
                out += 1
            else:
                i = int(m)
                if not (1 <= i < k) or not stacks[i - 1]:
                    return 'bad shift at ' + sit
                stacks[i].append(stacks[i - 1].pop())
        if not took:
            if pos == n and out == n and not any(stacks):
                return None
            return 'stops early at ' + sit


def main(paths):
    ok = True
    for path in paths:
        with open(path) as f:
            d = json.load(f)
        k, L, n, table = d['k'], d['lookahead'], d['n'], d['table']
        bad = 0
        total = 0
        first = None
        for train in permutations(range(1, n + 1)):
            total += 1
            r = run(table, k, L, train)
            if r is not None:
                bad += 1
                first = first or (train, r)
        print('%s: k=%d lookahead=%d n=%d, %d situations: %d of %d trains sorted%s' % (
            path, k, L, n, len(table), total - bad, total,
            '' if not bad else '  FIRST FAILURE %s: %s' % first))
        ok = ok and bad == 0
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
