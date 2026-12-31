"""Compare results of spiral-fit-repair's score.py fibre by fibre.

    python -m spiralrepair.score fibres.npz umbilicus.json 9000 12000 ours=FOLDER --out ours.json      (their ruler, unchanged)
    python paired_fibres.py ours.json:ours other.json:other published.json

The share of fibre length that stays within a quarter and half a winding (and within 42 um) is compared on the fibres that all
files hold. Whole fibres are drawn again 4,000 times, weighted by their length. Files from `results/scores/` of
spiral-fit-repair can be given as they are.

    --covered            count each method only where it has a value itself. Otherwise a sample without a value is wrong
    --until 20261125     only the fibres drawn up to this day, which is part of their names

Several blocks of one scroll are joined with +, in the same order for every method:

    python paired_fibres.py low.json+high.json:ours low.json+high.json:other

Every block is printed, then all of them together. A fibre that runs through two blocks counts as one there: its lengths are
added up, and it is drawn again as a whole.
"""
import argparse
import json
import re

import numpy as np

COLUMNS = {"1/10": 2, "1/4": 3, "1/2": 4, "1": 5, "17 um": 6, "42 um": 7, "84 um": 8, "168 um": 9}


def drawn(name):
    """the day in the name of a fibre; one without a day comes after all others"""
    m = re.search(r"_(20\d{6})T", name)
    return m[1] if m else "9"


def load(spec, until="9"):
    """name of the method, its files (one per block), and what they hold: {fibre: samples, covered, samples within each limit}"""
    m = re.fullmatch(r"(.+\.json)(?::(.+))?", spec)
    if not m:
        raise SystemExit(f"{spec} is not FILE.json or FILE.json:NAME")
    files, name, blocks = re.split(r"(?<=\.json)\+(?=.*\.json)", m[1]), m[2], []
    for f in files:
        d = json.load(open(f))
        if isinstance(d.get("fibres"), list):                                # published file: one result
            rows, name = d["fibres"], name or re.split(r"[\\/]", f)[-1][:-5]
        else:
            name = name or next(iter(d))
            rows = d[name]["per_fibre"]
        blocks.append({re.sub("#0$", "", r[0]): r[1:] for r in rows if drawn(r[0]) <= until})
    return name, files, blocks


def compare(names, blocks, base=0):
    """blocks[b][m]: what method m holds in block b. Within a block only fibres count that all methods hold. The shares are
    shares of column `base`: 0 = all samples, 1 = those with a value."""
    held = [set.intersection(*(set(t) for t in tables)) for tables in blocks]
    if not all(held):
        raise SystemExit("no fibre is in all files")
    same, data = sorted(set.union(*held)), []
    for tables in zip(*blocks):                                              # one method, block after block
        width = min(len(t[f]) for t, h in zip(tables, held) for f in h)
        data.append(sum(np.array([t[f][:width] if f in h else [0] * width for f in same], float) for t, h in zip(tables, held)))
    twice = sum(sum(f in h for h in held) > 1 for f in same)
    print("%d fibres in all files (%s)" % (len(same), ", ".join(str(len(set().union(*tables))) for tables in zip(*blocks)))
          + (", %d of them in more than one block" % twice if len(blocks) > 1 else ""))
    share = lambda x, c, pick, base=base: 100 * x[pick, c].sum(-1) / x[pick, base].sum(-1)
    everything = np.arange(len(same))
    print("%-28s" % "" + "".join("%9s" % c for c in COLUMNS) + "  covered")
    for name, x in zip(names, data):
        print("%-28s" % name[:28] + "".join("%9.1f" % share(x, c, everything) if c < x.shape[1] else "        -"
                                            for c in COLUMNS.values()) + "%9.1f" % share(x, 1, everything, 0))
    draws = np.random.default_rng(0).integers(0, len(same), (4000, len(same)))
    for name, x in zip(names[1:], data[1:]):
        out = []
        for c in ("1/4", "1/2", "42 um"):
            i = COLUMNS[c]
            if i < min(x.shape[1], data[0].shape[1]):
                d = share(data[0], i, draws) - share(x, i, draws)
                out.append("%s %+.1f [%+.1f, %+.1f]" % ((c, share(data[0], i, everything) - share(x, i, everything))
                                                        + tuple(np.percentile(d, [2.5, 97.5]))))
        print("%s - %s: %s" % (names[0], name, "   ".join(out)))


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument("results", nargs="+", help="FILE.json or FILE.json:NAME, one per method; the first against the others")
    q.add_argument("--covered", action="store_true")
    q.add_argument("--until", default="9", metavar="YYYYMMDD")
    a = q.parse_args()
    names, files, methods = zip(*(load(s, a.until) for s in a.results))
    if len({len(m) for m in methods}) > 1:
        raise SystemExit("every method needs one file for each block")
    blocks = list(zip(*methods))
    if len(blocks) > 1:
        for f, tables in zip(files[0], blocks):
            print("== %s" % f)
            compare(names, [tables], int(a.covered))
        print("== all %d blocks" % len(blocks))
    compare(names, blocks, int(a.covered))


if __name__ == "__main__":
    main()
