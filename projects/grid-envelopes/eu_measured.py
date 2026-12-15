"""Test R12 and R15 on the IEEE European LV feeder with measured residential ZIP and PF models.

Uses published residential ZIP coefficients and power factors from NREL OCHRE
(NatLabRockies/OCHRE, ochre/defaults/ZIP Parameters.csv) and Bokhari et al. (2014):
  * A. Bokhari et al., IEEE Trans. Power Deliv. 29(3), 1372-1381 (2014)
    (Air Conditioner, Refrigerator, Lighting, Electric Baseboard, Summer Strata A-F);
  * L. M. Hajagos & B. Danai, IEEE Trans. Power Syst. 13(2), 584-592 (1998)
    (ASHP Heater, default residential heat pump in NREL OCHRE);
  * A. Arif et al., IEEE Trans. Smart Grid 9(6), 5986-5999 (2018; 2013 review table in OCHRE)
    (Clothes Washer);
  * NREL OCHRE HPWH (50% resistive + 50% pump, lab-measured PF 0.97).

Three checks (all rated at 1.0 pu = 416/sqrt(3) V, with 40-digit mpmath witness verification):
  1. R15 reactive-choice test (0.95 lagging to unity / 0.95 leading) with uniform measured ZIP
     models on all 55 customers. On Hajagos ASHP Heater, turning on only LOAD1 (bus 34) and
     LOAD3 (bus 70) on phase A alongside phase B beats all 26 R15 phase patterns on 0.95-1.10 pu.
  2. Uniform measured residential PF (+ measured ZIP or constant power) vs the 7 R12 phase
     patterns: even with every customer identical, Bokhari Summer Stratum A (PF 0.868),
     Hajagos ASHP (PF 0.84, ZIP and constant power), and Bokhari Refrigerator (PF 0.80) break
     the 7 phase patterns by 0.24-1.64%.
  3. Heterogeneous customer-specific measured PFs & ZIPs (Bokhari Summer strata A-F assigned by
     customer peak size, plus three deterministic draws from NREL OCHRE's residential equipment
     pool, both ZIP and constant power): all 16 tested cases break the 7 phase patterns (and 15
     of 16 pass common phase fractions at the midpoint while failing individual choices), by up
     to 1.84% on 0.95-1.10 pu (low at 639B/899B) and up to 4.99% on 0.90-1.10 pu (high at 604C).

Run from the repository root (takes ~5 minutes; needs numpy and mpmath):
    python3 projects/grid-envelopes/eu_measured.py European_LV_Test_Feeder_v2.zip
"""
import argparse
import math
import sys
from pathlib import Path

import mpmath as mp
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eu_replay import PATTERNS, VBASE, Grid, feeder  # noqa: E402
import eu_reactive as Q  # noqa: E402


def pf_to_t(pf):
    return math.sqrt(1.0 - pf * pf) / pf


class MeasuredGrid(Grid):
    """Per-customer ZIP coefficients (Zp, Ip, Pp), (Zq, Iq, Pq) and base Q/P ratios."""

    def __init__(self, f, zip_p, zip_q, base_t=None):
        super().__init__(f)
        self.zp = np.broadcast_to(np.asarray(zip_p, float), (55, 3)).copy()
        self.zq = np.broadcast_to(np.asarray(zip_q, float), (55, 3)).copy()
        if base_t is not None:
            self.t = np.broadcast_to(np.asarray(base_t, float), (55,)).copy()
        self.base_t = self.t.copy()

    def power(self, lam, frac, v):
        p = lam * self.p * np.asarray(frac, float)
        m = np.abs(v) / VBASE
        fp = self.zp[:, 0] * m * m + self.zp[:, 1] * m + self.zp[:, 2]
        fq = self.zq[:, 0] * m * m + self.zq[:, 1] * m + self.zq[:, 2]
        return p * fp + 1j * p * self.t * fq

    def solve(self, lam, frac):
        v = self.v0[self.bus].copy()
        for _ in range(400):
            nv = self.v0[self.bus] - self.Zl @ np.conj(self.power(lam, frac, v) / v)
            if np.max(np.abs(nv - v)) < 1e-12:
                v = nv
                break
            v = nv
        else:
            raise RuntimeError("no convergence")
        i = np.conj(self.power(lam, frac, v) / v)
        return np.abs(self.v0 - self.f["Z"] @ i) / VBASE


def mp_check(fd, g, lam_str, f_vec, q_vec, lo, hi=1.10):
    """40-digit fixed-point verification; returns (vmin, vmax, margin, residual_V)."""
    mp.mp.dps = 40
    Z = fd["Z"]
    vb = mp.mpf(416) / mp.sqrt(3)
    u = [mp.mpc(1), mp.expjpi(mp.mpf(-2) / 3), mp.expjpi(mp.mpf(2) / 3)]
    act = [j for j in range(55) if f_vec[j] > 0]
    lam = mp.mpf(lam_str)
    pj = {j: lam * mp.mpf(repr(float(g.p[j]))) * mp.mpf(repr(float(f_vec[j]))) for j in act}
    qj = {j: mp.mpf(repr(float(q_vec[j]))) for j in act}
    zp = {j: [mp.mpf(repr(float(x))) for x in g.zp[j]] for j in act}
    zq = {j: [mp.mpf(repr(float(x))) for x in g.zq[j]] for j in act}
    v0 = lambda row: mp.mpf("1.05") * vb * u[row % 3]
    z = {(row, k): mp.mpc(Z[row, k].real, Z[row, k].imag) for row in set(g.bus[act]) for k in act}

    def cur(v):
        out = {}
        for j in act:
            m = abs(v[j]) / vb
            fp = zp[j][0] * m * m + zp[j][1] * m + zp[j][2]
            fq = zq[j][0] * m * m + zq[j][1] * m + zq[j][2]
            out[j] = mp.conj(pj[j] * (fp + 1j * qj[j] * fq) / v[j])
        return out

    v = {j: v0(g.bus[j]) for j in act}
    for _ in range(100):
        c = cur(v)
        v = {j: v0(g.bus[j]) - sum(z[(g.bus[j], k)] * c[k] for k in act) for j in act}
    c = cur(v)
    resid = max(abs(v0(g.bus[j]) - sum(z[(g.bus[j], k)] * c[k] for k in act) - v[j]) for j in act)
    mags = [abs(v0(row) - sum(mp.mpc(Z[row, k].real, Z[row, k].imag) * c[k] for k in act)) / vb
            for row in range(2718)]
    vmin, vmax = min(mags), max(mags)
    return vmin, vmax, min(vmin - mp.mpf(str(lo)), mp.mpf(str(hi)) - vmax), resid


def bisect_fixed7(g, lo):
    g.t[:] = g.base_t
    pats = [np.array([1.0 if on[p] else 0.0 for p in g.ph]) for on in PATTERNS]
    a, b = 0.2, 3.5
    for _ in range(42):
        mid = 0.5 * (a + b)
        if all((v := g.solve(mid, f)).min() >= lo and v.max() <= 1.10 for f in pats):
            a = mid
        else:
            b = mid
    worst = min(((min(float(g.solve(b, f).min()) - lo, 1.10 - float(g.solve(b, f).max())), idx)
                 for idx, f in enumerate(pats)), key=lambda x: x[0])
    return a, "".join("ABC"[k] for k in range(3) if PATTERNS[worst[1]][k])


def fixed_search(g, lam, lo, rng, n=4000):
    g.t[:] = g.base_t
    best_m, best_f, best_v = 1e9, None, None
    starts = [np.array([1.0 if on[p] else 0.0 for p in g.ph]) for on in PATTERNS]
    for k in range(n):
        f = rng.integers(0, 2, size=55).astype(float) if k < n * 3 // 4 else rng.uniform(0, 1, size=55)
        v = g.solve(lam, f)
        m = min(float(v.min()) - lo, 1.10 - float(v.max()))
        if m < best_m:
            best_m, best_f, best_v = m, f.copy(), v
    for f0 in starts + [best_f]:
        f = f0.copy()
        v = g.solve(lam, f)
        m = min(float(v.min()) - lo, 1.10 - float(v.max()))
        for _ in range(6):
            improved = False
            for j in range(55):
                cur = f[j]
                best_val = cur
                for cand in (0.0, 0.5, 1.0):
                    if cand == cur:
                        continue
                    f[j] = cand
                    vt = g.solve(lam, f)
                    mt = min(float(vt.min()) - lo, 1.10 - float(vt.max()))
                    if mt < m - 1e-12:
                        m, best_val, v = mt, cand, vt
                        improved = True
                f[j] = best_val
            if not improved:
                break
        if m < best_m:
            best_m, best_f, best_v = m, f.copy(), v
    return best_m, best_f, best_v


def common_frac_margin(g, lam, lo):
    """Worst margin over common phase fractions (s_A, s_B, s_C) on an 11-point grid."""
    g.t[:] = g.base_t
    best_m = 1e9
    for sa in np.linspace(0.0, 1.0, 11):
        for sb in (0.0, 0.5, 1.0):
            for sc in (0.0, 1.0):
                if sa == sb == sc == 0:
                    continue
                f = np.where(g.ph == 0, sa, np.where(g.ph == 1, sb, sc))
                v = g.solve(lam, f)
                m = min(float(v.min()) - lo, 1.10 - float(v.max()))
                if m < best_m:
                    best_m = m
    return best_m


def bisect_witness(g, f_vec, hi_lam, lo):
    g.t[:] = g.base_t
    a, b = 0.2, hi_lam
    for _ in range(38):
        mid = 0.5 * (a + b)
        v = g.solve(mid, f_vec)
        if v.min() >= lo and v.max() <= 1.10:
            a = mid
        else:
            b = mid
    return b


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("zip", help="Path to European_LV_Test_Feeder_v2.zip")
    ap.add_argument("--n", type=int, default=4000, help="random starts per search")
    a = ap.parse_args()
    fd = feeder(a.zip)
    base_g = Grid(fd)
    rng = np.random.default_rng(20261215)
    tan95 = math.sqrt(39.0) / 19.0

    # --- Part 1: R15 reactive-choice check with Hajagos ASHP & Bokhari measured ZIPs ---
    print("=== 1. R15 (0.95 lagging to unity / 0.95 leading) with measured residential ZIPs ===")
    zips = [
        ("Constant P (ref)",     (0.0, 0.0, 1.0),         (0.0, 0.0, 1.0)),
        ("Bokhari AC",           (1.60, -2.69, 2.09),     (12.53, -21.11, 9.58)),
        ("Hajagos ASHP Heater",  (0.72, -0.98, 1.26),     (14.78, -23.71, 9.93)),
        ("Bokhari Refrigerator", (5.03, -8.48, 4.45),     (17.44, -28.62, 12.18)),
        ("Arif Clothes Washer",  (0.05, 0.31, 0.64),      (-0.56, 2.20, -0.64)),
        ("Bokhari Lighting",     (0.54, 0.50, -0.04),     (0.46, 0.51, 0.03)),
        ("Bokhari Baseboard",    (0.92, 0.10, -0.02),     (0.15, 0.86, -0.01)),
        ("Bokhari Summer Str A", (1.011, -1.456, 1.445),  (4.759, -7.374, 3.615)),
        ("Bokhari Summer Str D", (0.895, -1.184, 1.289),  (8.680, -14.837, 7.158)),
    ]
    for name, zp, zq in zips:
        g = MeasuredGrid(fd, zp, zq)
        vals = []
        for lo in (0.95, 0.90):
            for rr in ((0, 1), (-1, 1)):
                pats = Q.patterns(g, sorted(set(rr)))
                lamp = Q.bisect(lambda x: Q.margin_patterns(g, x, pats, lo) >= 0, 0.5, 3.5)[0]
                sm, sf, sr = Q.search(g, lamp, lo, rr, rng, a.n)
                vals.append((lamp, sm, sf, sr))
        print(f"  {name:21s} | 95u {vals[0][0]:.6f} (m={vals[0][1]:+.1e}) | 95l {vals[1][0]:.6f} (m={vals[1][1]:+.1e}) "
              f"| 90u {vals[2][0]:.6f} (m={vals[2][1]:+.1e}) | 90l {vals[3][0]:.6f} (m={vals[3][1]:+.1e})")
        if name == "Hajagos ASHP Heater":
            # 40-digit verification at lam = 1.573928 (all 26 patterns pass, LOAD1+LOAD3+B fails!)
            f_B = np.array([1.0 if p == 1 else 0.0 for p in g.ph])
            f_w = f_B.copy()
            f_w[0] = 1.0  # LOAD1 (bus 34)
            f_w[2] = 1.0  # LOAD3 (bus 70)
            q_lag = np.full(55, tan95)
            vB, _, mB, resB = mp_check(fd, g, "1.573928", f_B, q_lag, 0.95)
            vW, _, mW, resW = mp_check(fd, g, "1.573928", f_w, q_lag, 0.95)
            assert mB > 0 and mW < 0 and max(resB, resW) < mp.mpf("1e-35")
            print(f"    40-digit witness at 1.573928: B-only min={mp.nstr(vB, 12)} (PASS), "
                  f"B+LOAD1+LOAD3 min={mp.nstr(vW, 12)} (FAIL), resid={mp.nstr(max(resB, resW), 2)} V")

    # --- Part 2: Uniform measured residential PF (+ ZIP / const P) vs 7 phase patterns ---
    print("\n=== 2. Uniform measured residential PF + ZIP vs 7 phase patterns ===")
    uniform_cases = [
        ("IEEE PF 0.95 (const P)",      (0, 0, 1),             (0, 0, 1),              tan95),
        ("Bokhari Summer D (PF 0.937)", (0.895, -1.184, 1.289),(8.680, -14.837, 7.158), 0.3738),
        ("Bokhari Summer A (PF 0.868)", (1.011, -1.456, 1.445),(4.759, -7.374, 3.615),  0.5722),
        ("Hajagos ASHP (PF 0.84, ZIP)", (0.72, -0.98, 1.26),   (14.78, -23.71, 9.93),   pf_to_t(0.84)),
        ("Hajagos ASHP (PF 0.84, P)",   (0, 0, 1),             (0, 0, 1),              pf_to_t(0.84)),
        ("Bokhari Refrig (PF 0.80)",    (5.03, -8.48, 4.45),   (17.44, -28.62, 12.18),  pf_to_t(0.80)),
        ("PF 0.80 (const P)",           (0, 0, 1),             (0, 0, 1),              pf_to_t(0.80)),
        ("Arif Washer (PF 0.65, ZIP)",  (0.05, 0.31, 0.64),    (-0.56, 2.20, -0.64),    pf_to_t(0.65)),
    ]
    for name, zp, zq, tv in uniform_cases:
        g = MeasuredGrid(fd, zp, zq, base_t=tv)
        for lo in (0.95, 0.90):
            lam7, p7 = bisect_fixed7(g, lo)
            sm, sf, sv = fixed_search(g, lam7, lo, rng, a.n)
            if sm < -1e-7:
                lam_w = bisect_witness(g, sf, lam7, lo)
                lam_mid = round(0.5 * (lam_w + lam7), 5)
                cm = common_frac_margin(g, lam_mid, lo)
                vmin, vmax, mw, res = mp_check(fd, g, f"{lam_mid:.5f}", sf, g.base_t, lo)
                assert mw < 0 and res < mp.mpf("1e-35")
                print(f"  {name:28s} {lo:.2f}: 7-pat={lam7:.6f} ({p7}), witness={lam_w:.6f} (-{(1-lam_w/lam7)*100:.2f}%) "
                      f"| at {lam_mid:.5f}: common_m={cm:+.2e}, 40-digit m={mp.nstr(mw, 4)} ({Q.binding(g, sv, lo)})")
            else:
                print(f"  {name:28s} {lo:.2f}: 7-pat={lam7:.6f} ({p7}), search margin={sm:+.2e}")

    # --- Part 3: Heterogeneous customer-specific measured PFs & ZIPs ---
    print("\n=== 3. Heterogeneous customer-specific measured PFs & ZIPs vs 7 patterns & common fractions ===")
    strata = [
        ((1.011, -1.456, 1.445), (4.759, -7.374, 3.615),  0.5722),
        ((0.901, -1.262, 1.361), (6.966, -11.593, 5.627), 0.3869),
        ((0.985, -1.427, 1.442), (7.763, -13.029, 6.266), 0.3928),
        ((0.895, -1.184, 1.289), (8.680, -14.837, 7.158), 0.3738),
        ((0.632, -0.633, 1.001), (6.066, -10.209, 5.143), 0.4179),
        ((0.801, -0.986, 1.185), (7.996, -13.616, 6.620), 0.3757),
    ]
    order_p = np.argsort(base_g.p)
    zp_s = np.zeros((55, 3))
    zq_s = np.zeros((55, 3))
    t_s = np.zeros(55)
    for rank, j in enumerate(order_p):
        zp_s[j], zq_s[j], t_s[j] = strata[min(5, rank * 6 // 55)]

    equip = [
        ((0.92, 0.10, -0.02),  (0.15, 0.86, -0.01),    0.0),            # Baseboard pf=1.00
        ((1.60, -2.69, 2.09),  (12.53, -21.11, 9.58),  pf_to_t(0.96)),  # AC pf=0.96
        ((0.825, -0.44, 0.615),(7.465, -11.425, 4.96), pf_to_t(0.97)),  # HPWH pf=0.97
        ((0.72, -0.98, 1.26),  (14.78, -23.71, 9.93),  pf_to_t(0.84)),  # ASHP pf=0.84
        ((5.03, -8.48, 4.45),  (17.44, -28.62, 12.18), pf_to_t(0.80)),  # Refrig pf=0.80
        ((0.05, 0.31, 0.64),   (-0.56, 2.20, -0.64),   pf_to_t(0.65)),  # Washer pf=0.65
    ]
    het = [
        ("Bokhari Summer A-F (ZIP)", zp_s, zq_s, t_s),
        ("Bokhari Summer A-F (constP)", np.tile([0, 0, 1], (55, 1)), np.tile([0, 0, 1], (55, 1)), t_s),
    ]
    for sd in (101, 102, 103):
        r2 = np.random.default_rng(sd)
        ch = r2.choice(len(equip), size=55, p=[0.20, 0.25, 0.15, 0.20, 0.15, 0.05])
        zp_e = np.array([equip[c][0] for c in ch])
        zq_e = np.array([equip[c][1] for c in ch])
        t_e = np.array([equip[c][2] for c in ch])
        het.append((f"OCHRE mix seed {sd} (ZIP)", zp_e, zq_e, t_e))
        het.append((f"OCHRE mix seed {sd} (constP)", np.tile([0, 0, 1], (55, 1)), np.tile([0, 0, 1], (55, 1)), t_e))

    for name, zp_a, zq_a, t_a in het:
        g = MeasuredGrid(fd, zp_a, zq_a, base_t=t_a)
        for lo in (0.95, 0.90):
            lam7, p7 = bisect_fixed7(g, lo)
            sm, sf, sv = fixed_search(g, lam7, lo, rng, a.n)
            lam_w = bisect_witness(g, sf, lam7, lo)
            lam_mid = round(0.5 * (lam_w + lam7), 5)
            if lam_mid <= lam_w:
                lam_mid = round(lam7 - 1e-6, 6)
            cm = common_frac_margin(g, lam_mid, lo)
            vmin, vmax, mw, res = mp_check(fd, g, f"{lam_mid:.6f}", sf, g.base_t, lo)
            assert mw < 0 and res < mp.mpf("1e-35"), f"40-digit witness failed for {name} {lo}"
            on_ph = [int(np.sum((sf > 0.5) & (g.ph == p))) for p in range(3)]
            print(f"  {name:28s} {lo:.2f}: 7-pat={lam7:.6f} ({p7}), indiv={lam_w:.6f} (-{(1-lam_w/lam7)*100:.2f}%) "
                  f"| on/ph={on_ph} ({Q.binding(g, sv, lo)}), common_m={cm:+.2e}, 40d m={mp.nstr(mw, 3)}")


if __name__ == "__main__":
    main()
