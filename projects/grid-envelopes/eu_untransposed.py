#!/usr/bin/env python3
"""EU_UNTRANSPOSED checker: the IEEE European LV Test Feeder with untransposed four-core cable matrices
(EU_UNTRANSPOSED.md). Needs numpy. Single process. Imports eu_replay.py, cable_matrices.py and geis_limits.py unmodified.

Usage: python3 eu_untransposed.py European_LV_Test_Feeder_v2.zip

Cable matrices: Urquhart and Thomson, "Cable impedance data", v1.2, Loughborough University, CC BY-NC 3.0,
as transcribed in cable_matrices.py. Nothing untransposed is computed until the published transposed numbers of
EU_RETURN.md section 3 and the EUROPEAN.md (R12) brackets are reproduced.
"Certified" = rational interval arithmetic through geis_limits.certify, on the path matrix after it is scaled and
rounded to six decimals. Everything else is floating point.
"""
import itertools
import math
import os
import sys
import time
import zipfile

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
import numpy as np  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cable_matrices as CM  # noqa: E402
import eu_replay as E  # noqa: E402

T0 = time.time()
U = E.U
ONE = np.ones((3, 3))
CORNERS = np.array([p for p in itertools.product((0., 1.), repeat=3) if any(p)])
LITERAL = {"4c_95_SAC_XC": "4-core 95", "4c_185": "4-core 185", "4c_.35": "4-core 300"}
SMALL = ("4c_70", "4c_.1", "4c_.06")            # no published matrix of matching size
RETS = {"core n": [3], "n + concentric": [3, 4]}
PERMS = list(itertools.permutations(range(3)))  # PERMS[k][phase] = core. Cores 0,1,2,n in ring order; core 1 faces n.
PUBLISHED = {34: (30741, 29559), 406: (9274, 8833), 899: (5449, 5183)}  # EU_RETURN.md section 3, W: export, import


def seq(z1, z0):
    return z1 * np.eye(3) + (z0 - z1) / 3 * ONE


def seqparts(Zp):
    """Z1 and Z0 of the transposed equivalent."""
    d = np.trace(Zp) / 3
    o = (Zp.sum() - np.trace(Zp)) / 6
    return d - o, d + 2 * o


def cable(name, ret):
    return np.array(CM.G.loop_matrix(CM.full(name), RETS[ret]))


def asym(name, ret):
    Zp = cable(name, ret)
    return Zp - seq(*seqparts(Zp))


class Feeder:
    def __init__(self, path):
        self.f = E.feeder(path)                 # checks the archive digest; reused for loads, order and the head
        z = zipfile.ZipFile(path)
        self.codes = {r["Name"]: (complex(float(r["R1"]), float(r["X1"])), complex(float(r["R0"]), float(r["X0"])))
                      for r in E.table(z, "LineCodes")}
        self.par = {int(r["Bus2"]): (int(r["Bus1"]), r["LineCode"], float(r["Length"]) / 1000) for r in E.table(z, "Lines")}
        self.order, self.index, self.loads = self.f["order"], self.f["index"], self.f["loads"]
        self.head = self.f["Z"].reshape(906, 3, 55)[0]              # columns: head[:, phase of load j]
        kids = {}
        for b, (a, _, _) in self.par.items():
            kids.setdefault(a, []).append(b)
        # Cable run = maximal chain of one line code without a branch. Joints are assumed only between runs.
        self.run, self.nrun = {}, 0
        for b in self.order[1:]:
            a, c, _ = self.par[b]
            if a != 1 and len(kids[a]) == 1 and self.par[a][1] == c:
                self.run[b] = self.run[a]
            else:
                self.run[b], self.nrun = self.nrun, self.nrun + 1
        anc = {1: {1}}
        for b in self.order[1:]:
            anc[b] = anc[self.par[b][0]] | {b}
        lb = [l[0] for l in self.loads]
        self.meet = np.array([[0] * 55 for _ in range(906)])
        for j, t in enumerate(lb):
            m = {1: 1}
            self.meet[0, j] = 0
            for b in self.order[1:]:
                m[b] = b if b in anc[t] else m[self.par[b][0]]
                self.meet[self.index[b], j] = self.index[m[b]]
        self.ph = np.array([l[1] for l in self.loads])

    def paths(self, repl=None, perm=lambda run: 0):
        """3x3 path matrices from bus 1. repl: code -> 3x3 ohm/km in core order; perm(run) picks the core of each phase."""
        repl = repl or {}
        Z = np.zeros((906, 3, 3), complex)
        for b in self.order[1:]:
            a, c, km = self.par[b]
            if c in repl:
                o = PERMS[perm(self.run[b])]
                m = repl[c][np.ix_(o, o)]
            else:
                m = seq(*self.codes[c])
            Z[self.index[b]] = Z[self.index[a]] + km * m
        return Z

    def common(self, paths):
        """Same layout as eu_replay.feeder()['Z']: bus-phase by load, head included."""
        Z = np.empty((906, 3, 55), complex)
        for j in range(55):
            Z[:, :, j] = paths[self.meet[:, j]][:, :, self.ph[j]] + self.head[:, j]
        return Z.reshape(2718, 55)


# ---------------------------------------------------------------- one three-phase prosumer at a time, lines only
def v2one(Z, P, s=230.):
    """|V2| for batches: Z (n,3,3) ohm, P (n,3) W, export positive."""
    V = np.broadcast_to(s * U, P.shape).copy()
    for _ in range(300):
        new = s * U + np.einsum("nij,nj->ni", Z, P / V.conj())
        d = np.abs(new - V).max()
        V = new
        if d < 1e-11:
            return np.abs(V @ U) / 3
    raise RuntimeError("no convergence")


def one_limits(Z, sgn):
    """Smallest seven-corner limit at 1 V for each matrix (W), and the binding corner."""
    n = len(Z)
    ZZ, C = np.repeat(Z, 7, 0), np.tile(CORNERS, (n, 1))
    lo, hi = np.zeros(7 * n), .0141 * 230 ** 2 / np.array([abs(seqparts(m)[0]) for m in Z]).repeat(7)
    for _ in range(45):
        mid = (lo + hi) / 2
        ok = v2one(ZZ, sgn * mid[:, None] * C) < 1
        lo, hi = np.where(ok, mid, lo), np.where(ok, hi, mid)
    L = lo.reshape(n, 7)
    return L.min(1), L.argmin(1)


# ---------------------------------------------------------------- 55 single-phase homes at one common cap
class Homes:
    """Unity power factor, 0 to the cap at every home independently, balanced head source at 1.05 pu, every bus."""

    def __init__(self, Zc, ph):
        self.Z, self.ph = Zc, ph
        self.v0 = 1.05 * E.VBASE * np.tile(U, 906)

    def setup(self, busrows):
        self.rows = busrows
        self.Zl = self.Z[busrows]
        self.S = np.einsum("p,kpj->kj", U, self.Z.reshape(906, 3, 55)) / 3      # V2 per ampere
        return self

    def v2(self, x):                             # x: (m,55) W, export positive
        V = np.broadcast_to(self.v0[self.rows], x.shape).copy()
        for _ in range(300):
            new = self.v0[self.rows] + (x / V.conj()) @ self.Zl.T
            d = np.abs(new - V).max()
            V = new
            if d < 1e-10:
                return np.abs((x / V.conj()) @ self.S.T)
        raise RuntimeError("no convergence")

    def patterns(self, sgn):
        """Homes on the worst side of each direction in the complex plane, at each load bus: the first-order maximisers."""
        c = self.S / self.v0[self.rows].conj()
        k = np.unique(self.rows // 3)
        th = np.exp(-1j * np.linspace(0, 2 * np.pi, 72, endpoint=False))
        pat = ((sgn * c[k][None] * th[:, None, None]).real > 0).reshape(-1, 55)
        ph = np.array([[p[q] for q in self.ph] for p in CORNERS]) > 0
        return np.unique(np.vstack([pat, ph]), axis=0).astype(float)

    def cap(self, sgn):
        pat = self.patterns(sgn)
        w = 1000.
        for _ in range(4):                       # keep the worst patterns near the limit, then solve for them
            v = self.v2(sgn * w * pat).max(1)
            keep = np.argsort(-v)[:40]
            w /= v.max()
        pat = pat[keep]
        lo, hi = .8 * w, 1.2 * w
        for _ in range(34):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if self.v2(sgn * m * pat).max() < 1 else (lo, m)
        x = pat[int(np.argmax(self.v2(sgn * lo * pat).max(1)))]
        near = np.repeat(x[None], 110, 0)        # each home switched to the other end, or to one half
        near[range(55), range(55)] = 1 - x
        near[range(55, 110), range(55)] = .5
        self.near = max(getattr(self, "near", 0), self.v2(sgn * lo * near).max())
        return lo, x

    def phase_cap(self, sgn):
        """The same cap when only whole-phase on/off patterns are tried."""
        ph = np.array([[p[q] for q in self.ph] for p in CORNERS])
        lo, hi = 0., 4000.
        for _ in range(40):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if self.v2(sgn * m * ph).max() < 1 else (lo, m)
        return lo


def r12(F, Zc):
    g = E.Grid(dict(F.f, Z=Zc))
    return E.bisect(g, .95, .8, 2.5), E.bisect(g, .90, .8, 2.9)


def main():
    F = Feeder(sys.argv[1])
    lb = [l[0] for l in F.loads]
    li = [F.index[b] for b in lb]
    rows = np.array([3 * F.index[b] + p for b, p, _ in F.loads])

    print("Part A: which cables the homes are fed through (m)")
    tot, mean, n = {}, {}, {}
    for b, (a, c, km) in F.par.items():
        tot[c] = tot.get(c, 0) + 1000 * km
    for b in lb:
        seen = set()
        while b != 1:
            a, c, km = F.par[b]
            mean[c] = mean.get(c, 0) + 1000 * km / 55
            seen.add(c)
            b = a
        for c in seen:
            n[c] = n.get(c, 0) + 1
    for c in sorted(tot, key=tot.get, reverse=True):
        print("  %-13s total %6.1f; mean on a home's path %5.1f; homes fed through it %d" % (c, tot[c], mean.get(c, 0), n.get(c, 0)))
    print("  %d cable runs" % F.nrun)

    print("\nPart B: mapping (ohm/km)")
    for c, m in LITERAL.items():
        z1, z0 = F.codes[c]
        print("  %-13s feeder             Z1 %.4f%+.4fj  Z0 %.4f%+.4fj" % (c, z1.real, z1.imag, z0.real, z0.imag))
        for r in RETS:
            y1, y0 = seqparts(cable(m, r))
            print("    %-10s %-15s Z1 %.4f%+.4fj  Z0 %.4f%+.4fj  R1 %+.0f%% X1 %+.0f%% R0 %+.0f%% X0 %+.0f%%" % (
                m, r, y1.real, y1.imag, y0.real, y0.imag, 100 * (y1.real / z1.real - 1), 100 * (y1.imag / z1.imag - 1),
                100 * (y0.real / z0.real - 1), 100 * (y0.imag / z0.imag - 1)))

    print("\nPart C: reproduction of the published transposed numbers")
    base = F.paths()
    Zc = F.common(base)
    e0 = np.abs(Zc - F.f["Z"]).max()
    ex, im = one_limits(base[li], 1), one_limits(base[li], -1)
    ok = e0 < 1e-12
    for b, (pe, pi) in PUBLISHED.items():
        j = lb.index(b)
        print("  bus %d: export %.1f W (published %d), import %.1f W (published %d)" % (b, ex[0][j], pe, im[0][j], pi))
        ok &= round(ex[0][j]) == pe and round(im[0][j]) == pi
    t = r12(F, Zc)
    print("  R12 multipliers %.6f and %.6f (published brackets 1.5266-1.5269, 2.1800-2.1810)" % t)
    ok &= 1.5266 <= t[0] <= 1.5269 and 2.18 <= t[1] <= 2.181
    CM.L.check("C1 published transposed limits and brackets reproduced; path matrices equal eu_replay's", ok, "largest difference %.1e ohm" % e0)
    if not ok:
        sys.exit("STOP: reproduction failed, no untransposed result reported")

    # Scenarios. "own sequence values" keeps the feeder's Z1 and Z0 and adds only the cable's uneven part.
    def own(c, m, r):
        return seq(*F.codes[c]) + asym(m, r)
    scen = {}
    for r in RETS:
        scen["1 matched sizes, whole matrix", r] = {c: cable(m, r) for c, m in LITERAL.items()}
        scen["1t same, transposed", r] = {c: seq(*seqparts(cable(m, r))) for c, m in LITERAL.items()}
        scen["2 matched sizes, uneven part only", r] = {c: own(c, m, r) for c, m in LITERAL.items()}
        scen["3 all four-core, uneven part only", r] = {**scen["2 matched sizes, uneven part only", r], **{c: own(c, "4-core 95", r) for c in SMALL}}
        scen["3b as 3, 185 mm2 part in small codes", r] = {**scen["2 matched sizes, uneven part only", r], **{c: own(c, "4-core 185", r) for c in SMALL}}

    print("\nPart D: one three-phase prosumer, lines only, 230 V, 1 V (floating point, seven corners; core assignment 1-2-3)")
    names = ["A", "B", "C"]
    for key, rep in scen.items():
        Z = F.paths(rep)[li]
        out = []
        for sgn, ref in ((1, ex), (-1, im)):
            L, k = one_limits(Z, sgn)
            over = 100 * (ref[0] / L - 1)
            sets = sorted({"".join(names[i] for i in range(3) if CORNERS[q][i]) for q in k})
            out.append("transposed/this-1 %.2f%% to %.2f%%, median %.2f%%, 899: %.0f W (%.2f%%), sets %s" % (
                over.min(), over.max(), np.median(over), L[lb.index(899)], over[lb.index(899)], ",".join(sets)))
        print("  %s; return %s\n    export %s\n    import %s" % (key[0], key[1], out[0], out[1]), flush=True)

    print("\nPart E: certified brackets (W), scenario 3 against the feeder's own values, both rotation senses")
    good = True
    for r in RETS:
        Z = F.paths(scen["3 all four-core, uneven part only", r])
        for b in PUBLISHED:
            for sname, o in CM.L.SEQ.items():
                M = Z[F.index[b]][np.ix_(o, o)].tolist()
                for sgn, dn in ((1, "export"), (-1, "import")):
                    c = CM.certify(M, sgn)
                    good &= bool(c['ok'] and c['A'])
                    if c['ok']:
                        print("  %-15s bus %3d %s %s: [%.1f, %.1f], cores %s; transposed [%.1f, %.1f]; overstatement %.2f%% to %.2f%%" % (
                            r, b, sname, dn, 1000 * c['lo'], 1000 * c['up'], CM.L.corename(c['S'], o), 1000 * c['tlo'], 1000 * c['tup'],
                            100 * (c['rlo'] - 1), 100 * (c['rup'] - 1)), flush=True)
                    else:
                        print("  %-15s bus %3d %s %s: NOT CERTIFIED" % (r, b, sname, dn))
    CM.L.check("E1 every bracket certified and Theorem A holds", good)

    print("\nPart F: random core assignment in every cable run, scenario 3, one prosumer (floating point)")
    rng = np.random.default_rng(20261224)
    for r in RETS:
        rep = scen["3 all four-core, uneven part only", r]
        acc = {1: [], -1: []}
        for _ in range(60):
            pick = rng.integers(0, 6, F.nrun)
            Z = F.paths(rep, lambda k: pick[k])[li]
            for sgn, ref in ((1, ex), (-1, im)):
                acc[sgn].append(100 * (ref[0] / one_limits(Z, sgn)[0] - 1))
        for sgn, dn in ((1, "export"), (-1, "import")):
            a = np.array(acc[sgn])
            print("  %-15s %s: mean over draws and homes %.2f%%; per-home 5th-95th percentile %.2f%% to %.2f%%; largest %.2f%%" % (
                r, dn, a.mean(), *np.percentile(a, (5, 95)), a.max()), flush=True)

    print("\nPart G: 55 single-phase homes at one cap, 1 V at every bus, with transformer and source (floating point, searched)")
    near = [0]

    def caps(Zc):
        h = Homes(Zc, F.ph).setup(rows)
        e, i = h.cap(1), h.cap(-1)
        near[0] = max(near[0], h.near)
        return e[0], i[0], h.phase_cap(1), h.phase_cap(-1), e[1], i[1]
    ref = caps(Zc)
    print("  feeder's own (transposed): export %.1f W, import %.1f W; whole-phase patterns only %.1f, %.1f; homes on by phase %s, %s" % (
        ref[:4] + tuple([int(x[F.ph == p].sum()) for p in range(3)] for x in ref[4:])))
    for key, rep in scen.items():
        R = np.array([caps(F.common(F.paths(rep, lambda k: q)))[:2] for q in range(1 if key[0][:2] == "1t" else 6)])
        print("  %s; return %s\n    export W by assignment %s; overstatement %.2f%% to %.2f%%\n    import W by assignment %s; overstatement %.2f%% to %.2f%%" % (
            key[0], key[1], " ".join("%.1f" % x for x in R[:, 0]), 100 * (ref[0] / R[:, 0].max() - 1), 100 * (ref[0] / R[:, 0].min() - 1),
            " ".join("%.1f" % x for x in R[:, 1]), 100 * (ref[1] / R[:, 1].max() - 1), 100 * (ref[1] / R[:, 1].min() - 1)), flush=True)
    print("  assignments (cores of A, B, C):", " ".join("".join(str(x + 1) for x in p) for p in PERMS))
    for r in RETS:
        rep = scen["3 all four-core, uneven part only", r]
        a = []
        for _ in range(40):
            pick = rng.integers(0, 6, F.nrun)
            c = caps(F.common(F.paths(rep, lambda k: pick[k])))
            a.append((100 * (ref[0] / c[0] - 1), 100 * (ref[1] / c[1] - 1)))
        a = np.array(a)
        print("  random runs, %s: export mean %.2f%%, range %.2f%% to %.2f%%; import mean %.2f%%, range %.2f%% to %.2f%%" % (
            r, a[:, 0].mean(), a[:, 0].min(), a[:, 0].max(), a[:, 1].mean(), a[:, 1].min(), a[:, 1].max()), flush=True)

    CM.L.check("G1 changing any one home in a worst pattern to the other end or to one half never exceeds 1 V at the cap",
               near[0] <= 1 + 1e-6, "largest %.7f V" % near[0])

    print("\nPart H: can mixed core assignments beat one common assignment? One prosumer, first order")
    for r in RETS:
        rep = scen["3 all four-core, uneven part only", r]
        def sens(M):                             # first-order V2 of the seven corners
            return CORNERS @ ((U @ M) * U)
        Z = F.paths(rep)
        worst = []
        for b in lb:
            bound, k = np.zeros(7), b
            while k != 1:
                a, c, km = F.par[k]
                ms = [rep[c][np.ix_(o, o)] for o in PERMS] if c in rep else [seq(*F.codes[c])]
                bound += km * np.max([np.abs(sens(m)) for m in ms], axis=0)
                k = a
            worst.append(bound.max() / np.abs(sens(Z[F.index[b]])).max())
        print("  %-15s sum of each segment's own worst case / common assignment: at most %.4f over the homes" % (r, max(worst)))

    print("\nPart I: R12 voltage-band multipliers, seven phase patterns only (floating point)")
    for key, rep in scen.items():
        if key[0][:2] in ("1 ", "3 "):
            R = np.array([r12(F, F.common(F.paths(rep, lambda k: q))) for q in range(6)])
            print("  %s; return %s: 0.95 floor %.4f to %.4f (own %.4f); 0.90 floor %.4f to %.4f (own %.4f)" % (
                key[0], key[1], R[:, 0].min(), R[:, 0].max(), t[0], R[:, 1].min(), R[:, 1].max(), t[1]), flush=True)
    print("\n%.0f s" % (time.time() - T0))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main()
