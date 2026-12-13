"""Independent floating-point replay of R12 and R13 (EUROPEAN.md, EU_PROOF.md).

This script shares no code with eu_case.py, eu_box.py or eu_mixed.py. It
reads the IEEE European LV Test Feeder v2 CSV files, builds each bus's path
impedance from the sequence line codes, and solves the constant-power loads
in volts and amperes by fixed-point iteration on the 55 load voltages. The
source and transformer follow the specification in EU_PROOF.md section 1.

It then checks:
0. the unscaled peak against IEEE's own OpenDSS snapshot at minute 566,
   across all 2,718 bus-phase magnitudes;
1. the published single-dispatch values and all-on ranges;
2. that the seven on/off phase patterns first fail inside each published
   bracket, by bisection on the multiplier;
3. at each bracket's lower end, an adversarial search over the 55 individual
   fractions (random corners, random interior points and coordinate descent
   over a grid of five values per customer) for any voltage outside the band;
4. the R13 witnesses: LOAD29 alone on A with all of B, common A fractions,
   and the failing 20% common fraction at 1.5265.

A search that finds nothing is evidence, not proof. Floating point only.

Run from the repository root with the original ZIP:
    python3 projects/grid-envelopes/eu_replay.py European_LV_Test_Feeder_v2.zip
"""
import argparse
import csv
import io
import math
import re
import sys
import zipfile
from hashlib import sha256
from xml.etree import ElementTree as ET

import numpy as np

DIGEST = "47fcb8188d958426cdeae225e3b82591c55a97e70e0e65dc6b7ce8e560446ddc"
VLL, VBASE = 416.0, 416.0 / math.sqrt(3)
U = np.exp(-2j * math.pi / 3 * np.arange(3))          # A, B, C


def table(z, name):
    text = z.read(f"European_LV_CSV/{name}.csv").decode("utf-8-sig").splitlines()
    while not text[0].split(",")[0].strip() in ("Name", "time"):
        text = text[1:]
    return [{k.strip(): v.strip() for k, v in r.items()} for r in csv.DictReader(text)]


def feeder(path):
    data = open(path, "rb").read()
    if sha256(data).hexdigest() != DIGEST:
        sys.exit("unexpected archive")
    z = zipfile.ZipFile(io.BytesIO(data))
    codes = {r["Name"]: r for r in table(z, "LineCodes")}
    parent, zline = {}, {}
    for r in table(z, "Lines"):
        a, b = int(r["Bus1"]), int(r["Bus2"])
        c = codes[r["LineCode"]]
        assert r["Units"] == "m" and c["Units"] == "km" and r["Phases"] == "ABC"
        km = float(r["Length"]) / 1000
        z1 = complex(float(c["R1"]), float(c["X1"]))
        z0 = complex(float(c["R0"]), float(c["X0"]))
        assert b not in parent
        parent[b] = a
        zline[b] = km * (z1 * np.eye(3) + (z0 - z1) / 3 * np.ones((3, 3)))
    buses = sorted({1} | set(parent) | set(parent.values()))
    assert len(parent) == 905 and len(buses) == 906 and 1 not in parent
    order, kids = [1], {}
    for b, a in parent.items():
        kids.setdefault(a, []).append(b)
    for b in order:
        order += sorted(kids.get(b, []))
    assert len(order) == 906
    zpath = {1: np.zeros((3, 3), complex)}
    for b in order[1:]:
        zpath[b] = zpath[parent[b]] + zline[b]
    shapes = {r["Name"]: r for r in table(z, "LoadShapes")}
    loads = []
    for r in table(z, "Loads"):
        shape = shapes[r["Yearly"]]
        assert shape["File"].endswith(".csv") and shape["useactual"] == "TRUE"
        prof = table(z, "Load Profiles/" + shape["File"][:-4])
        assert prof[565]["time"] == "09:26:00" and r["Model"] == "1" and r["PF"] == "0.95"
        loads.append((int(r["Bus"]), "ABC".index(r["phases"]), float(r["kW"]) * float(prof[565]["mult"])))
    assert len(loads) == 55
    # Head: transformer series impedance on each phase, plus the 11 kV source
    # (3,000 A three-phase, X/R 4) referred to 416 V and seen through the delta
    # winding, which removes the zero sequence.
    zt = VLL ** 2 / 800e3 * complex(0.004, 0.04)
    zs = (VLL / 11000) ** 2 * 11000 / (math.sqrt(3) * 3000) * complex(1, 4) / math.sqrt(17)
    head = zt * np.eye(3) + zs * (np.eye(3) - np.ones((3, 3)) / 3)
    # Common-path impedance between every bus-phase and every load.
    index = {b: k for k, b in enumerate(order)}
    Z = np.zeros((906, 3, 55), complex)
    for j, (lb, ph, _) in enumerate(loads):
        anc = set()
        b = lb
        while True:
            anc.add(b)
            if b == 1:
                break
            b = parent[b]
        meet = {}
        for b in order:
            meet[b] = b if b in anc else meet[parent[b]]
            Z[index[b], :, j] = (head + zpath[meet[b]])[:, ph]
    return dict(order=order, index=index, loads=loads, Z=Z.reshape(906 * 3, 55))


def snapshot_volts(path):
    """Bus-phase voltage magnitudes (V) from IEEE's OpenDSS peak snapshot workbook."""
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    outer = zipfile.ZipFile(path)
    x = zipfile.ZipFile(io.BytesIO(outer.read(
        "Solutions/OpenDSS/Snapshots/Snapshot_566min_On Peak.xlsx")))
    strings = []
    if "xl/sharedStrings.xml" in x.namelist():
        strings = ["".join(t.text or "" for t in si.iter(ns + "t"))
                   for si in ET.fromstring(x.read("xl/sharedStrings.xml")).iter(ns + "si")]
    ref, header = {}, None
    for _, el in ET.iterparse(x.open("xl/worksheets/sheet1.xml")):   # sheet "Voltages"
        if el.tag != ns + "row":
            continue
        cells = {}
        for c in el.iter(ns + "c"):
            v = c.find(ns + "v")
            val = None if v is None else v.text
            if c.get("t") == "s" and val is not None:
                val = strings[int(val)]
            cells[re.match(r"[A-Z]+", c.get("r")).group(0)] = val
        el.clear()
        if header is None:
            header = {v.strip(): k for k, v in cells.items()}
            continue
        for n in (1, 2, 3):
            node, mag = cells.get(header[f"Node{n}"]), cells.get(header[f"Magnitude{n}"])
            if node is not None and mag is not None:
                ref[(cells[header["Bus"]].strip(), int(float(node)))] = float(mag)
    return ref


class Grid:
    def __init__(self, f, tan_override=None, packaged=False):
        self.f = f
        self.bus = np.array([f["index"][b] * 3 + ph for b, ph, _ in f["loads"]])
        self.ph = np.array([ph for _, ph, _ in f["loads"]])
        self.p = np.array([kw for _, _, kw in f["loads"]]) * 1000
        t = np.full(55, math.sqrt(39) / 19)
        if packaged:                     # pandapower's B and C ratios, about 1/1000 (EU_PROOF.md 1)
            t[self.ph != 0] /= 1000
        for j, v in (tan_override or {}).items():
            t[j] = v
        self.t = t
        self.v0 = 1.05 * VBASE * np.tile(U, 906)
        self.Zl = f["Z"][self.bus]

    def solve(self, lam, frac):
        s = lam * self.p * np.asarray(frac, float) * (1 + 1j * self.t)
        v = self.v0[self.bus].copy()
        for _ in range(200):
            i = np.conj(s / v)
            nv = self.v0[self.bus] - self.Zl @ i
            if np.max(np.abs(nv - v)) < 1e-11:
                v = nv
                break
            v = nv
        else:
            raise RuntimeError("no convergence")
        i = np.conj(s / v)
        return np.abs(self.v0 - self.f["Z"] @ i) / VBASE

    def name(self, row):
        return f"{self.f['order'][row // 3]}{'ABC'[row % 3]}"


PATTERNS = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1) if a or b or c]


def pattern(g, on):
    return np.array([1.0 if on[p] else 0.0 for p in g.ph])


def pattern_ok(g, lam, lo, hi=1.10):
    return all(lo <= v.min() and v.max() <= hi for v in (g.solve(lam, pattern(g, on)) for on in PATTERNS))


def bisect(g, lo, a, b):
    assert pattern_ok(g, a, lo) and not pattern_ok(g, b, lo)
    for _ in range(40):
        m = (a + b) / 2
        a, b = (m, b) if pattern_ok(g, m, lo) else (a, m)
    return a


def search(g, lam, lo, hi, rng, n_random=3000, grid=(0.0, 0.25, 0.5, 0.75, 1.0)):
    """Smallest minimum and largest maximum voltage found over individual choices."""
    best = {"min": (np.inf, None), "max": (-np.inf, None)}

    def score(fr):
        v = g.solve(lam, fr)
        k1, k2 = int(v.argmin()), int(v.argmax())
        if v[k1] < best["min"][0]:
            best["min"] = (v[k1], fr.copy(), k1)
        if v[k2] > best["max"][0]:
            best["max"] = (v[k2], fr.copy(), k2)
        return v[k1], v[k2]

    starts = [pattern(g, on) for on in PATTERNS]
    for _ in range(n_random):
        starts.append(rng.integers(0, 2, 55).astype(float))
    for _ in range(n_random // 3):
        starts.append(rng.random(55))
    for fr in starts:
        score(fr)
    for key, sign in (("min", 1.0), ("max", -1.0)):
        seeds = [pattern(g, on) for on in PATTERNS] + [best[key][1]]
        for fr in seeds:
            fr = fr.copy()
            cur = sign * score(fr)[0 if key == "min" else 1]
            improved = True
            while improved:
                improved = False
                for j in range(55):
                    keep = fr[j]
                    for val in grid:
                        if val == keep:
                            continue
                        fr[j] = val
                        new = sign * score(fr)[0 if key == "min" else 1]
                        if new < cur - 1e-13:
                            cur, keep, improved = new, val, True
                    fr[j] = keep
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("zip")
    ap.add_argument("--random", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    f = feeder(a.zip)
    g = Grid(f)
    row = {g.name(k): k for k in range(2718)}
    print(f"peak demand {g.p.sum() / 1000:.3f} kW over 55 customers")

    # 0. IEEE's OpenDSS solution at the unscaled peak (node n is phase n).
    ref = snapshot_volts(a.zip)
    v = g.solve(1.0, np.ones(55)) * VBASE
    err = np.array([v[k] - ref[(str(f["order"][k // 3]), k % 3 + 1)] for k in range(2718)])
    k = int(np.argmax(np.abs(err)))
    print(f"unscaled peak vs IEEE OpenDSS snapshot: largest error {abs(err[k]):.5f} V at "
          f"{g.name(k)}, mean {err.mean():+.5f} V over 2,718 magnitudes")
    assert np.abs(err).max() < 0.005

    # 1. Published point values (EUROPEAN.md regression and solver tables).
    v = g.solve(1.60, np.ones(55))
    print(f"1.60 all on: {v.min():.6f}-{v.max():.6f} (published 0.954691-1.067307)")
    v = g.solve(1.60, pattern(g, (0, 1, 0)))
    print(f"1.60 B only, 639B: {v[row['639B']]:.9f} (published 0.944663556, below 0.944664)")
    v = g.solve(2.00, np.ones(55))
    print(f"2.00 all on: {v.min():.6f}-{v.max():.6f} (published 0.927758-1.071964)")
    v = g.solve(2.00, pattern(g, (1, 1, 0)))
    print(f"2.00 A and B, 604C: {v[row['604C']]:.9f} (published 1.087788716)")

    # 2. Pattern thresholds against the published brackets.
    for lo, (L, Uu) in ((0.95, (1.5266, 1.5269)), (0.90, (2.1800, 2.1810))):
        lam = bisect(g, lo, 1.0, 2.5)
        print(f"band {lo}-1.10: seven-pattern threshold {lam:.6f}, bracket [{L}, {Uu}]")
        assert L <= lam <= Uu

        # 3. Adversarial search just inside the bracket's lower end.
        best = search(g, L, lo, 1.10, rng, a.random)
        vmin, frmin, kmin = best["min"]
        vmax, frmax, kmax = best["max"]
        on_min = "".join("ABC"[p] for p in range(3) if frmin[g.ph == p].mean() > 0.5)
        print(f"  at {L}: lowest found {vmin:.9f} at {g.name(kmin)} "
              f"(mostly on: {on_min or 'none'}; fractions not 0 or 1: "
              f"{int(((frmin > 0) & (frmin < 1)).sum())}); highest found {vmax:.9f} at {g.name(kmax)}")
        assert vmin >= lo and vmax <= 1.10, "violation found inside a claimed pass"
        pat = min(g.solve(L, pattern(g, on)).min() for on in PATTERNS)
        print(f"  pattern minimum at {L}: {pat:.9f}; search minus pattern {vmin - pat:+.2e}")

    # 2b. Packaged column: same circuit, B and C reactive ratios divided by 1,000.
    gp = Grid(f, packaged=True)
    v = gp.solve(1.60, pattern(gp, (0, 1, 0)))
    print(f"packaged 1.60 B only, 639B: {v[row['639B']]:.9f} (DSS 0.951896898)")
    v = gp.solve(2.00, pattern(gp, (1, 1, 0)))
    print(f"packaged 2.00 A and B, 604C: {v[row['604C']]:.9f} (DSS 1.101131223, above 1.101130)")
    for lo, (L, Uu) in ((0.95, (1.6277, 1.6281)), (0.90, (1.9564, 1.9568))):
        lam = bisect(gp, lo, 1.0, 2.5)
        print(f"packaged band {lo}-1.10: seven-pattern threshold {lam:.6f}, bracket [{L}, {Uu}]")
        assert L <= lam <= Uu
        best = search(gp, L, lo, 1.10, rng, a.random)
        print(f"  at {L}: lowest found {best['min'][0]:.9f} at {gp.name(best['min'][2])}; "
              f"highest found {best['max'][0]:.9f} at {gp.name(best['max'][2])}")
        assert best["min"][0] >= lo and best["max"][0] <= 1.10, "violation inside a claimed pass"
        pat = max(gp.solve(L, pattern(gp, on)).max() for on in PATTERNS)
        print(f"  pattern maximum at {L}: {pat:.9f}; search minus pattern {best['max'][0] - pat:+.2e}")
    for lam, lo_pub, hi_pub in ((1.60, 0.951889, 1.090751),):
        best = search(gp, lam, 0.95, 1.10, rng, a.random)
        print(f"packaged {lam}: search range {best['min'][0]:.6f}-{best['max'][0]:.6f}, "
              f"proved within {lo_pub}-{hi_pub}")
        assert lo_pub <= best["min"][0] and best["max"][0] <= hi_pub

    # 4. R13: LOAD29 (index 28) at power factor 0.8.
    g13 = Grid(f, {28: 0.75})
    witness = pattern(g13, (0, 1, 0))
    witness[28] = 1.0
    for lam, lo_pub, hi_pub in ((1.515, 0.949266294, 0.949266845),
                                (1.5048, 0.950005101, 0.950005642),
                                (1.5050, 0.949990622, 0.949991166)):
        x = g13.solve(lam, witness).min()
        print(f"R13 {lam}: all B + LOAD29 minimum {x:.9f}, published [{lo_pub}, {hi_pub}]")
        assert lo_pub - 1e-8 <= x <= hi_pub + 1e-8
    s_grid = np.linspace(0, 1, 401)
    cm = []
    for s in s_grid:
        fr = pattern(g13, (0, 1, 0)) + s * (g13.ph == 0)
        cm.append(g13.solve(1.515, fr).min())
    k = int(np.argmin(cm))
    print(f"R13 1.515: lowest common A fraction minimum {cm[k]:.9f} at s={s_grid[k]:.4f} "
          f"(published lower bound 0.950180374)")
    assert min(cm) >= 0.950180374 - 1e-9
    pats = min(g13.solve(1.5265, pattern(g13, on)).min() for on in PATTERNS)
    fr = pattern(g13, (0, 1, 0)) + 0.2 * (g13.ph == 0)
    x = g13.solve(1.5265, fr)[row["639B"]]
    print(f"R13 1.5265: seven patterns minimum {pats:.9f} (published at least 0.950018469); "
          f"A at 20% with B, 639B {x:.9f} (published 0.949965150-0.949965677)")
    best = search(g13, 1.5048, 0.95, 1.10, rng, a.random)
    print(f"R13 at 1.5048: lowest found {best['min'][0]:.9f} at {g13.name(best['min'][2])}, "
          f"LOAD29 fraction {best['min'][1][28]:.2f}; highest {best['max'][0]:.9f}")
    assert best["min"][0] >= 0.95 and best["max"][0] <= 1.10


if __name__ == "__main__":
    main()
