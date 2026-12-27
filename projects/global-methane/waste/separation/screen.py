"""Approximate plate search. Cross-check selected geometries with solid.py."""
import csv
import sys
from pathlib import Path
from time import perf_counter
import numpy as np
from plate import Plan, WIDTH, REFERENCE, THICKNESS, condense, contact, vertical, weights


def designs():
    for length in (18, 24, 30):
        for t in (.75, 1., 1.25, 1.5):
            yield Plan(length), t
        for p in (6, 8, 12, 16, 24):
            for w in (2, 4, 6, 8, 10, 12, 16):
                if p-w < 2 or w > .75*p:
                    continue
                for t in (.25, .375, .5, .75):
                    for lip in (0, 1, 2):
                        yield Plan(length, p, w, t, lip), THICKNESS


def label(g, thick):
    return g.code if g.pitch else f"{g.code}-{thick:g}"


def profiles(x):
    """Deliberately constructed shape challenges. Values in mm."""
    yield "flat", x * 0
    for span in (16, 24, 32, 48, 64):
        for phase in (0, .25, .5):
            wave = np.sin(2*np.pi*(x/span + phase))
            yield f"wave{span}_{phase}", .20*wave
    for i in (0., 2., 4., 6., 8.):
        z = x - WIDTH/2 - i
        yield f"dip{i}", -.32*np.exp(-.5*(z/5)**2)
        yield f"crown{i}", .32*np.exp(-.5*(z/5)**2)


def score(x, C):
    results = []
    wt = weights(x)
    H = vertical(x, C)
    for name, z in profiles(x):
        f, gap, d = contact(H, z, WIDTH*REFERENCE)
        results.append((np.average(gap, weights=wt), np.average(gap>.020, weights=wt),
                        np.max(f / wt), d, np.average(f/wt<.01, weights=wt)))
    mg, miss, peak, approach, weak = np.array(results).T
    return dict(mean_um=1000*mg.mean(), p90_um=1000*np.percentile(mg, 90),
                miss20=miss.mean(), weak=weak.mean(), peak=peak.max(),
                flat_peak=peak[0], flat_um=mg[0]*1000, travel=approach[0])


def experiment(path, step):
    start = perf_counter()
    with Path(path).open("w", newline="") as f:
        for i, (g, t) in enumerate(designs()):
            x, C = condense(g, step, thickness=t)
            data = dict(code=label(g,t), **score(x, C))
            if i == 0:
                writer = csv.DictWriter(f, fieldnames=data,lineterminator="\n")
                writer.writeheader()
            writer.writerow({k: v if k == 'code' else f"{v:.7g}" for k,v in data.items()})
            if i % 25 == 0:
                f.flush()
                print(f"{i+1} designs after {perf_counter()-start:.1f} seconds", flush=True)


if __name__ == "__main__":
    experiment(sys.argv[1], float(sys.argv[2]) if len(sys.argv)>2 else 1.)
