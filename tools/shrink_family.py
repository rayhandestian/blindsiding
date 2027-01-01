"""Which trains of a losing family are needed?

A family is 'losing' if no sorter sorts every train in it. Removing a train
can only help the sorter, so a train whose removal alone lets a sorter win is
needed in every losing sub-family.

Phase A: for each train, is the family without it still losing?   (parallel)
Phase B: go through the removable trains in file order and remove each one
         for good if the family is still losing without it.        (serial)
The result of phase B is a losing family from which no single train can be
removed.

Usage: shrink_family.py K ELL FAMILY OUT_JSON OUT_FAMILY [--jobs N]
"""
import json, os, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
FAMILY_BIN = os.path.join(HERE, "..", "solver", "target", "release", "family")


def losing(k, ell, rows):
    """True if no sorter sorts all of rows (the Rust restricted solver)."""
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        f.write("\n".join(rows) + "\n")
        name = f.name
    try:
        r = subprocess.run([FAMILY_BIN, str(k), str(ell), name], capture_output=True, text=True)
        out = r.stdout
        if "no sorter sorts them all" in out:
            assert r.returncode == 0
            return True
        assert "SOME SORTER SORTS THEM ALL" in out and r.returncode == 1, (r.returncode, out, r.stderr)
        return False
    finally:
        os.unlink(name)


def main():
    k, ell, src, out_json, out_family = sys.argv[1:6]
    jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 2
    rows = [l.strip() for l in open(src) if l.strip()]
    t0 = time.time()
    assert losing(k, ell, rows), "the family is not losing to begin with"

    with ThreadPoolExecutor(jobs) as ex:
        alone = list(ex.map(lambda i: losing(k, ell, rows[:i] + rows[i + 1:]), range(len(rows))))
    removable = [i for i, a in enumerate(alone) if a]
    t1 = time.time()
    print(f"phase A: {len(removable)} of {len(rows)} can be removed alone ({t1 - t0:.0f}s)", flush=True)

    gone = set()
    for i in removable:
        cand = [r for j, r in enumerate(rows) if j not in gone and j != i]
        if losing(k, ell, cand):
            gone.add(i)
    kept = [r for j, r in enumerate(rows) if j not in gone]
    assert losing(k, ell, kept)
    t2 = time.time()
    print(f"phase B: removed {len(gone)}, kept {len(kept)} ({t2 - t1:.0f}s)", flush=True)

    open(out_family, "w").write("\n".join(kept) + "\n")
    json.dump(
        {
            "source": os.path.basename(src),
            "k": int(k),
            "lookahead": int(ell),
            "trains": len(rows),
            "removable_alone": len(removable),
            "removable_alone_lines": [i + 1 for i in removable],
            "removed_greedily": len(gone),
            "removed_greedily_lines": sorted(i + 1 for i in gone),
            "kept": len(kept),
        },
        open(out_json, "w"),
        indent=1,
    )


if __name__ == "__main__":
    main()
