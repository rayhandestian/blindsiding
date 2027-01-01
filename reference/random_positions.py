"""Compare the fast solver with the reference on random mid-game positions.

The plain cross-check only reaches cases that the sorter wins when k = 3. Here
positions are drawn with some items already in the stacks, and only positions whose stacks could still be emptied
in order are kept, so a loss is a loss of the game and not a dead position.
Both solvers are asked who wins.
"""
import random, subprocess, sys
sys.path.insert(0, 'reference')
from ref import make_solver, unloadable

def random_position(rng, k, ell, n):
    m = rng.randint(1, n - 1)                 # items already in the stacks
    items = rng.sample(range(1, n + 1), m)
    stacks = [[] for _ in range(k)]
    for v in items:
        stacks[rng.randrange(k)].append(v)
    rest = [v for v in range(1, n + 1) if v not in items]
    rng.shuffle(rest)
    w = min(ell, len(rest))
    window = rest[:w]
    hidden = rest[w:]
    if ell > 0 and len(window) < ell and hidden:
        raise AssertionError
    return stacks, window, hidden

def main(seed=1, count=400, record=None, cases=((2, 0, 6), (2, 0, 7), (2, 1, 7), (2, 2, 7), (2, 3, 8), (3, 0, 8), (3, 0, 9), (3, 1, 8), (3, 2, 8), (3, 1, 9))):
    rng = random.Random(seed)
    lines, expect = [], []
    tally = {}
    for k, ell, n in cases:
        win = make_solver(n, k, ell)
        for _ in range(count):
            # only positions that are not already lost on the face of it
            while True:
                stacks, window, hidden = random_position(rng, k, ell, n)
                if unloadable(tuple(tuple(s) for s in stacks)):
                    break
            r = win(tuple(tuple(s) for s in stacks), 0, tuple(window), frozenset(hidden))
            expect.append('W' if r else 'L')
            lines.append('%d %d %d ; %s ; %s' % (k, ell, n, ' ; '.join(' '.join(map(str, s)) for s in stacks),
                                                  ' '.join(map(str, window))))
            tally[(k, ell, n, expect[-1])] = tally.get((k, ell, n, expect[-1]), 0) + 1
    out = subprocess.run(['solver/target/release/pos'], input='\n'.join(lines) + '\n',
                         capture_output=True, text=True).stdout.split()
    assert len(out) == len(expect), (len(out), len(expect))
    bad = [(l, e, o) for l, e, o in zip(lines, expect, out) if e != o]
    for key in sorted(tally):
        print(key, tally[key])
    print('positions:', len(lines), 'mismatches:', len(bad))
    for b in bad[:10]:
        print('  MISMATCH', b)
    if record:
        import json
        with open(record, 'w') as f:
            json.dump({'seed': seed, 'positions': len(lines), 'lost_for_sorter': expect.count('L'),
                       'lost_with_three_stacks': sum(v for k2, v in tally.items() if k2[0] == 3 and k2[3] == 'L'),
                       'mismatches': len(bad)}, f, indent=1, sort_keys=True)
            f.write('\n')
    return len(bad)

if __name__ == '__main__':
    sys.exit(1 if main(record='data/crosscheck.json') else 0)
