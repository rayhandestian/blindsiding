#!/usr/bin/env python3
"""Draw figures/summary.png from data/summary.json.

One bar per kind of yardmaster: the longest train it can always sort. Results of
this project are in the accent colour, earlier results in grey. Where only a
range is known the uncertain part is drawn lighter.
"""
import json
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLUE, BLUE_SOFT = '#257de0', '#a8cbf3'
GREY, GREY_SOFT = '#8a8a8a', '#d0d0d0'
INK, MUTED = '#191919', '#666666'

# From the literature, not from this project (see docs/PRIOR-WORK.md):
KNOWN_OFFLINE = {1: (2, 2), 2: (6, 6), 3: (16, 20)}   # sidings: (sure, at most)


def main():
    s = json.load(open(os.path.join(ROOT, 'data', 'summary.json')))
    free = s['free']

    def rng(k, L):
        d = free['%d,%d' % (k, L)]
        lo = d['sorter_wins_up_to']
        hi = d['adversary_wins_from'] - 1 if d['adversary_wins_from'] else None
        return lo, hi

    rows = []   # (label, lo, hi, new?)
    rows.append(('1 siding, blind or not', 2, 2, False))
    rows.append(None)
    for L, name in ((0, 'blind'), (1, 'sees 1 car ahead'), (2, 'sees 2 cars ahead')):
        lo, hi = rng(2, L)
        rows.append(('2 sidings, ' + name, lo, hi, True))
    rows.append(('2 sidings, sees the whole train', 6, 6, False))
    rows.append(None)
    lo, hi = rng(3, 0)
    rows.append(('3 sidings, blind', lo, hi, True))
    rows.append(('3 sidings, sees the whole train', KNOWN_OFFLINE[3][0], KNOWN_OFFLINE[3][1], False))

    fig, ax = plt.subplots(figsize=(9, 4.6), dpi=160)
    y = 0
    ticks, labels = [], []
    for r in rows:
        if r is None:
            y -= 0.55
            continue
        label, lo, hi, new = r
        strong, soft = (BLUE, BLUE_SOFT) if new else (GREY, GREY_SOFT)
        ax.barh(y, lo, height=0.62, color=strong, zorder=3, edgecolor='white', linewidth=1.5)
        if hi is not None and hi > lo:
            ax.barh(y, hi - lo, left=lo, height=0.62, color=soft, zorder=3, edgecolor='white', linewidth=1.5)
            text = '%d to %d' % (lo, hi)
            end = hi
        else:
            text = '%d' % lo
            end = lo
        ax.text(end + 0.25, y, text, va='center', ha='left', color=INK, fontsize=11, fontweight='bold')
        ticks.append(y)
        labels.append(label)
        y -= 1
    ax.set_yticks(ticks)
    ax.set_yticklabels(labels, fontsize=10.5, color=INK)
    ax.set_xlim(0, 22.5)
    ax.set_xticks(range(0, 21, 4))
    ax.tick_params(axis='x', colors=MUTED, labelsize=9.5, length=0)
    ax.tick_params(axis='y', length=0)
    ax.xaxis.grid(True, color='#e6e6e6', linewidth=0.8, zorder=0)
    for side in ('top', 'right', 'bottom', 'left'):
        ax.spines[side].set_visible(False)
    ax.set_xlabel('longest train that can always be sorted (cars)', color=MUTED, fontsize=10)
    ax.set_title('What a yardmaster can always sort', loc='left', color=INK, fontsize=13, fontweight='bold', pad=26)
    ax.text(0, 1.02, 'blue: this project     grey: Knuth 1968, Tarjan 1972, Pantone and Vatter 2026     lighter: not known exactly',
            transform=ax.transAxes, color=MUTED, fontsize=8.8, va='bottom')
    fig.tight_layout()
    os.makedirs(os.path.join(ROOT, 'figures'), exist_ok=True)
    out = os.path.join(ROOT, 'figures', 'summary.png')
    fig.savefig(out, facecolor='white')
    print('wrote', out)


if __name__ == '__main__':
    main()
