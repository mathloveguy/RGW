#!/usr/bin/env python3
"""CABLE_MATRICES checker: per-phase export and import limits for published cable impedance matrices that include
mutual resistances, and how far the transposed model overstates them (CABLE_MATRICES.md).

Standard library only, single process. Imports geis_limits.py and what it imports, unmodified, from this folder.

Data (50 Hz values transcribed below):
  Waveform cables: A. J. Urquhart and M. Thomson, "Cable impedance data", v1.2, 4 June 2015, Loughborough University,
    https://repository.lboro.ac.uk/articles/dataset/Cable_impedance_data/9513170, CC BY-NC 3.0. Finite element.
  BS 5467 cable: A. J. Urquhart, PhD thesis, Loughborough University, 2016, Tables 4-8, 5-3, 5-5 and 6-8,
    https://repository.lboro.ac.uk/articles/thesis/Accuracy_of_low_voltage_electricity_distribution_network_modelling/9517922,
    CC BY-NC-ND 4.0.
  The transcribed values are reproduced unchanged, with attribution, for non-commercial research. They remain under
  their authors' licences and are not relicensed by this repository.

"Certified" = rational interval arithmetic on the matrix in hat units rounded to six decimals, as in geis_limits.py.
Conversion to kW km, the power flows and the rounding sweep are floating point.
Optional argument: the folder of unzipped .xlsx files; the transcription is then compared with them (needs openpyxl).
"""
import itertools
import math
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geis_limits as L  # noqa: E402

T0 = time.time()
G, R, BS, SETS = L.G, L.R, L.BS, L.SETS
S0 = 230
DIRS = L.DIRS
check = L.check

# Upper triangles by rows, (r, x) in ohm/km, 50 Hz, sheet "50 Hz", block "Conductor impedances".
# Order: sector cores 1..3 (or 1..4), concentric neutral, ground.
FE = {
    "3-core 95": """0.376507 0.772324 0.054866 0.712051 0.054867 0.712074 0.054768 0.698491 0.011182 0.014193
        0.376508 0.77229 0.054867 0.712053 0.054768 0.698473 0.011182 0.014193
        0.376509 0.772323 0.054769 0.698491 0.011182 0.014193
        0.375173 0.697945 0.011182 0.014193
        0.014141 0.013545""",
    "3-core 185": """0.221729 0.748145 0.055004 0.687653 0.055001 0.687605 0.054809 0.676236 0.011183 0.014193
        0.221732 0.748141 0.055003 0.687606 0.054811 0.676235 0.011183 0.014193
        0.221726 0.748043 0.054808 0.676186 0.011183 0.014193
        0.219015 0.675541 0.011183 0.014193
        0.014142 0.013544""",
    "3-core 300": """0.159425 0.732314 0.055107 0.673899 0.055105 0.67388 0.05477 0.664079 0.011184 0.014194
        0.159436 0.732381 0.05511 0.673913 0.054775 0.664112 0.011184 0.014194
        0.159431 0.732332 0.054773 0.66409 0.011184 0.014194
        0.218979 0.663713 0.011184 0.014194
        0.014142 0.013544""",
    "4-core 95": """0.376632 0.773006 0.055395 0.711567 0.054538 0.689711 0.055397 0.711611 0.054818 0.690958 0.011184 0.014194
        0.37663 0.772889 0.055395 0.711537 0.054537 0.689669 0.054817 0.6909 0.011184 0.014194
        0.376632 0.772948 0.055397 0.711589 0.054818 0.690931 0.011184 0.014194
        0.376633 0.772966 0.054818 0.690943 0.011184 0.014194
        0.375223 0.690637 0.011184 0.014194
        0.014142 0.013545""",
    "4-core 185": """0.222563 0.751601 0.055921 0.689984 0.054304 0.668247 0.055917 0.689925 0.054834 0.668505 0.011184 0.014193
        0.222569 0.75169 0.055923 0.689993 0.054304 0.668259 0.054837 0.668548 0.011184 0.014193
        0.222567 0.751624 0.055919 0.689934 0.054835 0.668515 0.011184 0.014194
        0.222561 0.751561 0.054833 0.668486 0.011184 0.014193
        0.219041 0.668082 0.011184 0.014193
        0.014141 0.013545""",
    "4-core 300": """0.16084 0.735616 0.05658 0.67594 0.053936 0.654756 0.056594 0.676061 0.054816 0.658097 0.011184 0.014194
        0.160823 0.735443 0.056579 0.675914 0.053936 0.654745 0.054808 0.658015 0.011184 0.014195
        0.160839 0.735565 0.056593 0.676037 0.054815 0.658072 0.011184 0.014195
        0.160855 0.735713 0.054823 0.658143 0.011184 0.014195
        0.219022 0.657909 0.011184 0.014195
        0.014141 0.013545""",
}
# DC core resistance at 20 C, ohm/km: thesis Table 4-1 (0.32 also in Table 1 of the authors' IET paper).
RDC = {"95": 0.32, "185": 0.164, "300": 0.1}
# Published 3x3 phase matrix (all return paths bonded), first row, for a transcription check.
PHASE1 = {"4-core 185": (0.246529 + 0.091671j, 0.080612 + 0.040442j, 0.078269 + 0.008308j),
          "3-core 95": (0.579891 + 0.19013j, 0.258243 + 0.129871j, 0.25825 + 0.129879j)}

# BS 5467 4x95 Cu, steel wire armour: phase matrices with return in core n, cores 1, 2, 3 (core 2 opposite n).
BS5467_FE = [[.392 + .140j, .197 + .095j, .194 + .046j], [.197 + .095j, .395 + .189j, .197 + .095j],
             [.194 + .046j, .197 + .095j, .392 + .140j]]                                  # Table 4-8, ohm/km, mu_r 300
KM = 0.1267                                                                               # section 5.2, route length
FEEDER = {                                                                                # ohm for the whole feeder
    "FE, Table 5-3": [[.0504 + .0180j, .0250 + .0122j, .0246 + .0060j], [.0250 + .0122j, .0509 + .0243j, .0250 + .0123j],
                      [.0246 + .0060j, .0250 + .0123j, .0505 + .0183j]],
    "fitted, Table 5-5": [[.050 + .018j, .024 + .014j, .027 + .007j], [.024 + .014j, .051 + .028j, .025 + .014j],
                          [.027 + .007j, .025 + .014j, .052 + .023j]],
    "fitted, Table 6-8": [[.053 + .022j, .026 + .014j, .024 + .006j], [.026 + .014j, .051 + .028j, .025 + .015j],
                          [.024 + .006j, .025 + .015j, .054 + .021j]],
}


def full(name):
    rows = [[float(x) for x in ln.split()] for ln in FE[name].split("\n")]
    n = len(rows)
    Z = [[0] * n for _ in range(n)]
    for i, r in enumerate(rows):
        assert len(r) == 2 * (n - i)
        for k in range(n - i):
            Z[i][i + k] = Z[i + k][i] = complex(r[2 * k], r[2 * k + 1])
    return Z


def certify(Zp, sgn):
    """geis_limits.certify at 230 V, plus Theorem A. If no single set can be separated (near-symmetric matrix), the
    bracket is still certified and the binding set is certified only up to its cyclic class."""
    c = L.certify(Zp, sgn, S0)
    c['tie'] = False
    if not c['u']['ok']:
        u = BS.bind_cert(c['Rm'], sgn, S0, sym=True)
        if u['ok'] and c['t']['ok']:
            a, t = c['a'], c['t']
            k = lambda x: L.kwkm(x, a, S0)
            c.update(ok=True, tie=True, u=u, S=u['Sb'], lo=k(u['lo']), up=k(u['up']), tlo=k(t['lo']), tup=k(t['up']),
                     rlo=float(t['lo'] / u['up']), rup=float(t['up'] / u['lo']))
    if c['ok']:
        c['A'] = all(L.theorem_a_exact(M, x['up'])[0] for M, x in ((c['Rm'], c['u']), (c['Rt'], c['t'])))
    return c


OK = {"cert": True, "A": True, "pf": True, "over": True}
WIDTH = [0.0]


def report(lab, Zp, pf=None, quiet=False):
    """Both rotation senses and directions. Returns {(seq, sgn): cert}."""
    out = {}
    d, o, a = R.transposed(Zp)
    if not quiet:
        print("  %s: a = %.4f%+.4fj, b = %.4f%+.4fj, g = %.3f, return X/R %.3f" % (lab, a.real, a.imag, o.real, o.imag, abs(o) / abs(a), o.imag / o.real))
    for seq, order in L.SEQ.items():
        Zs = L.permuted(Zp, order)
        for sgn, dn in DIRS:
            c = out[(seq, sgn)] = certify(Zs, sgn)
            OK["cert"] &= c['ok']
            if not c['ok']:
                print("    NOT CERTIFIED", lab, seq, dn)
                continue
            OK["A"] &= c['A']
            WIDTH[0] = max(WIDTH[0], c['up'] - c['lo'])
            txt = ""
            if pf is not None:
                at, ab = (pf(order, [sgn * e / .3 * 1000 * (i in c['S']) for i in range(3)]) for e in (c['lo'], c['lo'] * 1.001))
                OK["pf"] &= .9999 < at <= 1.000001 < ab
                txt = "; power flow %.6f V at the limit, %.6f V at 1.001 times it" % (at, ab)
            print("    %-24s %s %s: [%s, %s], cores %s%s; transposed [%s, %s]; ratio [%s, %s]%s" % (
                lab, seq, dn, R.dn(c['lo'], 4), R.up(c['up'], 4), L.corename(c['S'], order), " (class only)" if c['tie'] else "",
                R.dn(c['tlo'], 4), R.up(c['tup'], 4), R.dn(c['rlo'], 4), R.up(c['rup'], 4), txt), flush=True)
    return out


def pf_general(Z, ret, order, P, km=.3):
    """Direct power flow with explicit conductors: phase currents fixed by power, return current shared between the
    bonded conductors `ret` so that their far ends are at one potential. Fixed point in volts. Returns |V2|."""
    ph = list(order)
    V = [S0 * u for u in L.U]
    for _ in range(500):
        I = {ph[i]: P[i] / V[i].conjugate() for i in range(3)}
        tot = -sum(I.values())
        if len(ret) == 1:
            I[ret[0]] = tot
        else:                                       # two bonded returns n and s: equal drops, currents add to tot
            n, s = ret
            e = {q: sum(Z[q][j] * I[j] for j in ph) for q in ret}
            I[n] = (e[s] - e[n] + (Z[s][s] - Z[n][s]) * tot) / (Z[n][n] + Z[s][s] - 2 * Z[n][s])
            I[s] = tot - I[n]
        rise = {q: km * sum(Z[q][j] * I[j] for j in I) for q in I}
        new = [S0 * L.U[i] + rise[ph[i]] - rise[ret[0]] for i in range(3)]
        done = max(abs(x - y) for x, y in zip(V, new)) < 1e-11
        V = new
        if done:
            break
    assert done
    return L.v2(V)


def flat(Z, n):
    """Counterfactual: every core-to-core mutual resistance among the first n conductors set to its smallest value."""
    m = min(Z[i][j].real for i in range(n) for j in range(n) if i != j)
    return [[complex(m, z.imag) if i != j and max(i, j) < n else z for j, z in enumerate(r)] for i, r in enumerate(Z)]


def pct(c):
    return "export %.1f%%, import %.1f%%" % (100 * ((c[("a-b-c", 1)]['rlo'] + c[("a-b-c", 1)]['rup']) / 2 - 1),
                                             100 * ((c[("a-b-c", -1)]['rlo'] + c[("a-b-c", -1)]['rup']) / 2 - 1))


def compare_files(folder):
    import openpyxl
    ok, n = True, 0
    for name in FE:
        ws = openpyxl.load_workbook(os.path.join(folder, "Waveform %s finite element.xlsx" % name), data_only=True)["50 Hz"]
        Z = full(name)
        for i, row in enumerate(ws.iter_rows(min_row=2, max_row=1 + len(Z), values_only=True)):
            for j in range(len(Z)):
                ok &= abs(complex(row[2 * j], row[2 * j + 1]) - Z[i][j]) < 1.5e-6
                n += 1
    check("T0 every transcribed entry equals the published file", ok, "%d complex entries" % n)


def main():
    print("Part A: transcription and mutual resistance")
    if len(sys.argv) > 1:
        compare_files(sys.argv[1])
    err = 0
    for name, row in PHASE1.items():
        Z = full(name)
        Zp = G.loop_matrix(Z, list(range(3, len(Z))))
        err = max(err, max(abs(x - y) for x, y in zip(Zp[0], row)))
    check("A1 bonding all return paths reproduces the published phase matrices", err < 3e-6, "largest difference %.1e ohm/km" % err)
    uneven = {}
    for name in FE:
        Z, nc = full(name), int(name[0])
        r = RDC[name.split()[1]]
        ad = [Z[i][j].real for i, j in ((0, 1), (1, 2)) + (((2, 3), (0, 3)) if nc == 4 else ((0, 2),))]
        op = [Z[0][2].real, Z[1][3].real] if nc == 4 else ad
        co = [Z[i][nc].real for i in range(nc)]
        rs = Z[0][0].real
        print("  %s: self %.6f; adjacent %.6f-%.6f; opposite %s; core-concentric %.6f-%.6f; raw shares of self R: %.1f%% / %s / %.1f%%" % (
            name, rs, min(ad), max(ad), "%.6f-%.6f" % (min(op), max(op)) if nc == 4 else "none", min(co), max(co), 100 * ad[0] / rs,
            "%.1f%%" % (100 * op[0] / rs) if nc == 4 else "-", 100 * co[0] / rs))
        dl = sum(ad) / len(ad) - (sum(op) / 2 if nc == 4 else sum(co) / 3)
        uneven[name] = dl
        print("      %s = %.6f ohm/km = %.2f%% of the DC core resistance; self minus smallest core mutual = %.4f, DC %.3f" % (
            "adjacent - opposite" if nc == 4 else "core pair - core-concentric", dl, 100 * dl / r, rs - min(ad + op), r))
    check("A2 adjacent minus opposite mutual resistance is positive and at most 2.7% of the DC core resistance",
          all(0 < uneven[n] / RDC[n.split()[1]] < .027 for n in uneven if n[0] == "4"))
    x = (BS5467_FE[0][1] - BS5467_FE[0][2]).real / 2
    print("  BS 5467 4x95 Cu (Table 4-8): adjacent - opposite = (0.197 - 0.194)/2 = %.4f +- 0.0005 ohm/km = %.1f%% of 0.193" % (x, 100 * x / .193))

    print("\nPart B: limits at 230 V, 1 V, kW km per phase")
    T = {}
    for name in FE:
        Z, nc = full(name), int(name[0])
        for ret, lab in (([3], "return in core 4"), ([3, 4], "core 4 + concentric")) if nc == 4 else (([3], "return concentric"),):
            T[(name, lab)] = report("%s, %s" % (name, lab), G.loop_matrix(Z, ret),
                                    lambda order, P, Z=Z, ret=ret: pf_general(Z, ret, order, P))
    Zb = [r + [0] for r in BS5467_FE] + [[0] * 4]
    T["bs"] = report("BS 5467 4x95 Cu", BS5467_FE, lambda order, P: pf_general(Zb, [3], order, P))

    print("\nPart C: the same cables with the uneven part of the core mutual resistance removed")
    for name in FE:
        if name[0] == "4":
            c = report(name + ", flat", G.loop_matrix(flat(full(name), 4), [3]), quiet=True)
            T[(name, "flat")] = c
            print("  %s: as published %s; with even mutual resistance %s" % (name, pct(T[(name, "return in core 4")]), pct(c)))

    print("\nPart D: the Geis-Schroer measured cable with the finite element unevenness added to adjacent pairs")
    u150 = uneven["4-core 95"] + (150 - 95) / (185 - 95) * (uneven["4-core 185"] - uneven["4-core 95"])
    for lab, dl in (("none", 0), ("150 mm2 interpolated", u150), ("300 mm2 value", uneven["4-core 300"]),
                    ("3 x interpolated", 3 * u150), ("2.7% of R", .027 * sum(G.A_R[50].values()) / 4)):
        Z4 = [[z + (dl if i != j and abs(i - j) != 2 else 0) for j, z in enumerate(row)] for i, row in enumerate(L.Z4M)]
        c = T[("geis", lab)] = report("Geis-Schroer + " + lab, L.loop(Z4), quiet=True)
        print("  +%.5f ohm/km (%s): %s" % (dl, lab, pct(c)))

    check("B1 every limit above is certified in a bracket and Theorem A holds for the matrix and its transposed equivalent",
          OK["cert"] and OK["A"], "widest bracket %.5f kW km" % WIDTH[0])
    check("B2 the direct power flow gives 1 V at every Part B limit and more just above it", OK["pf"])
    four = [v for k, v in T.items() if k == "bs" or k[1] in ("return in core 4", "core 4 + concentric")]
    check("B3 the transposed model overstates every four-core limit", all(c['rlo'] > 1.05 for v in four for c in v.values()))
    print("  range over four-core cases: %.4f-%.4f" % (min(c['rlo'] for v in four for c in v.values()), max(c['rup'] for v in four for c in v.values())))

    print("\nPart E: BS 5467 feeder, finite element against fits to field measurements (floating point; printed digits only)")
    rng = random.Random(5467)
    for lab, M, h in [("cable, Table 4-8", BS5467_FE, .0005)] + [(k, v, .00005 if "5-3" in k else .0005) for k, v in FEEDER.items()]:
        km = 1 if "4-8" in lab else KM
        ext = {}
        for t in range(2001):
            e = [[0] * 3 for _ in range(3)]
            for i in range(3):
                for j in range(i, 3):
                    e[i][j] = e[j][i] = (M[i][j] + (complex(rng.uniform(-h, h), rng.uniform(-h, h)) if t else 0)) / km
            d, o, a = R.transposed(e)
            tr = L.fast_limits([[d if i == j else o for j in range(3)] for i in range(3)], S0, 3 / S0)
            for seq, order in L.SEQ.items():
                f = L.fast_limits(L.permuted(e, order), S0, 3 / S0)
                for sgn, dn in DIRS:
                    ext.setdefault((seq, dn), []).append((tr[sgn][0] / f[sgn][0] - 1, f[sgn][0], L.corename(f[sgn][1], order)))
        for key, v in ext.items():
            rr = sorted(x[0] for x in v)
            print("  %-18s %s %-6s: limit %.3f kW km, cores %s, overstatement %.1f%%; rounding draws %.1f to %.1f%%" % (
                lab, key[0], key[1], v[0][1], v[0][2], 100 * v[0][0], 100 * rr[0], 100 * rr[-1]))

    print("\n%d/%d checks passed in %.0f s" % (sum(L.RESULTS), len(L.RESULTS), time.time() - T0))
    sys.exit(0 if all(L.RESULTS) else 1)


if __name__ == "__main__":
    main()
