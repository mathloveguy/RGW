"""Select extrudable sections by the 3-D model. No climate or financial inputs."""
from dataclasses import dataclass
from time import perf_counter
import csv
import sys
import numpy as np
from plate import Plan, WIDTH, REFERENCE, MODULUS, THICKNESS, contact
from solid import assemble
from screen import profiles


@dataclass(frozen=True)
class Spec:
    plan: Plan
    stock: float = THICKNESS
    trim: float = 0.

    @property
    def key(self):
        p = self.plan
        if not p.pitch:
            return f"L{p.length}-plain-{self.stock:g}"
        return f"{p.code}-E{self.trim:g}"

    def build(self, dx=1., ny=8, nz=(1, 2), stock_error=0., floor_error=0.,
              E=MODULUS, nu=.38):
        p = self.plan
        x = (np.arange(round(WIDTH/dx))+.5)*dx
        cuts = p.thin(x, np.zeros_like(x))
        if self.trim:
            if not np.isclose(self.trim/dx, round(self.trim/dx)):
                raise ValueError("End rebate must align with the grid")
            cuts |= np.minimum(x,WIDTH-x)<self.trim
        return assemble(p, dx, ny, nz, E, nu, self.stock+stock_error, floor_error,
                        pattern=cuts)


def sections():
    # Broaden the simple comparator to thin stock, including a short projection.
    for length in (8, 10, 12, 15, 18, 21, 24, 30):
        for t in (.35, .4, .45, .5, .55, .6, .65, .7, .75, .8, .9, 1., 1.25, 1.5):
            yield Spec(Plan(length), t)
    # Include end rebates to take load away from the two outermost stiff lanes.
    for length in (12, 15, 18, 21, 24):
        for pitch, groove in [(4,2),(6,2),(6,4),(8,2),(8,4),(8,6),(12,4),(12,6),(12,8)]:
            for floor in (.2,.25,.30,.375,.50):
                for trim in (0, groove//2):
                    yield Spec(Plan(length,pitch,groove,floor),trim=trim)


def window(x, wt, width=2):
    # Evaluate all physical bins centered on the line nodes. Assign each nodal
    # reaction to its quadrature share of the line, splitting end fractions.
    ends = np.cumsum(wt)
    left = x[(x >= width/2)&(x <= x[-1]-width/2)] - width/2
    overlap = (np.minimum(ends[None,:],left[:,None]+width)
               - np.maximum((ends-wt)[None,:],left[:,None])).clip(min=0.)
    assert np.max(abs(overlap.sum(axis=1)-width)) < 1e-7
    return overlap / width


def stats(x, wt, C, cases, spring=3., load=REFERENCE):
    H = C + np.diag(1/(spring*wt))
    bins = window(x,wt)
    results = []
    for name,z in cases:
        f, gap, d = contact(H, z, WIDTH*load)
        gap = np.maximum(gap,0.)
        loads = f / wt
        results.append((np.average(gap,weights=wt)*1000, np.average(gap>.020,weights=wt),
                        np.average(loads<.01,weights=wt), (bins@loads).max(),
                        max(loads), d))
    return np.array(results)


def summary(result):
    mg, miss, weak, peak, node, approach = result.T
    return dict(mean_um=mg.mean(), p90_um=np.percentile(mg,90), worst_um=max(mg),
                miss20=miss.mean(), weak=weak.mean(), peak2=max(peak),
                node=max(node), flat2=peak[0], flat_um=mg[0], travel=approach[0])


def eligible(p, d):
    # Internal comparison envelope only, no material strength certification.
    return (0 < d["travel"] < min(.10*p.length, 1.5) and d["peak2"] < .4
            and d["flat2"] < .20 and d["node"] < .65 and d["flat_um"] < 1)


def search(file):
    start = perf_counter()
    with open(file, 'w', newline='') as stream:
        for i,g in enumerate(sections()):
            a = g.build()
            x, wt, C, _ = a.boundary()
            result = stats(x,wt,C,profiles(x))
            d = summary(result)
            row = dict(code=g.key, keep=int(eligible(g.plan,d)), **d)
            if not i:
                w = csv.DictWriter(stream, fieldnames=list(row), lineterminator="\n")
                w.writeheader()
            w.writerow({k:round(float(v),7) if k not in ("code","keep") else v
                        for k,v in row.items()})
            del a
            if i%25 == 0:
                stream.flush()
                print(i+1, round(perf_counter()-start,1), flush=True)


if __name__ == "__main__":
    search(sys.argv[1])
