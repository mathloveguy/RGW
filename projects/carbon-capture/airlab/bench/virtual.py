"""Synthetic bench challenges. Writes to a new directory. No laboratory observations."""
import csv
import math
import sys
from pathlib import Path

import screen as s

M, DM, ZERO, GAIN, FIXED, CLOCK, TRANS = ERR = (50., .05, .10, .005, .2, 2., 3.60)
DG, DC, DW, EC, EW = .020, .25, 1., .5, .5
PW, P, RT, FLOW = .8 * 3169.929339, 100000., 8.314462618 * 298.15, 8.
DRY = FLOW * (P - PW) / (1000 * RT)
SYN = "SYNTHETIC"
C, W, T = s.C0, s.W0, s.T
HALF, END = 8.2, 90


def table(path, header, rows):
    with open(path, "x", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def challenge(records, traces, name, carbon=2.52, water=1.35, half=HALF,
              early=False, timing=True, offset=0., mismatch_s=0.):
    key = [SYN, name]
    k = math.log(2) / half
    lost = mismatch_s * 420 * DRY / 60  # umol of excess integral assigned to blank
    for sec in range(0, (10 if early else END) * 60 + 1, 30):
        t = sec / 60
        blank = .40 * math.exp(-t / .60) + .012
        loaded = blank + M * carbon * k * math.exp(-k * t)
        blank += lost * max(1. - t/2., 0.)  # triangle area = 1 minute
        traces.append([*key, sec, round(DRY, 10), round(loaded, 9), round(blank, 9)])
    data = [*key, "EARLY" if early else "FULL", "YES", "YES" if timing else "NO",
            "" if early else "YES", *ERR]
    data[len(s.KEY) + s.BASE.index("fixed_umol")] += lost
    if not timing:
        data[-2:] = ["", ""]
    if early:
        records.append(data + [""] * len(s.END))
        return
    c = M * carbon * (1 - math.exp(-k * END))
    w = M * water
    assert M * carbon - c < EC
    mass = (s.MC * c + s.MW * w) / 1000 + offset
    # Report carbon actually released before stop and remaining inventory separately.
    channels = [mass, DG, .72*c, .06*c, .22*c, .4*M, w-.4*M, DC, DW, EC, EW]
    records.append(data + [round(x, 10) for x in channels])


def transport():
    # Bounds at the intrinsic half-time, conditional on the model in TRANSFER.md.
    b, k = 420e-6 * (P - PW) / RT, math.log(2) / (T * 60)
    alpha = 9.707865665 / (9.707865665 + b * RT)
    for rho, wall, h, D in [(220, 100, .05, 2e-6), (220, 200, .05, 2e-6),
                            (220, 200, .05, 1e-6), (220, 200, .01, 2e-6),
                            (550, 200, .05, 2e-6)]:
        L = wall * .5e-6
        S, peak = L/h + L*L/(3*D), L/h + L*L/(2*D)
        R = rho*C/b
        film = k*alpha*R*L/h
        floor = M*C*(2**(-1/(1+film)) - .5)
        for dep in (0., .10):
            z = dep + k*R*peak
            assert z < 1.
            upper = M*C*(.5*alpha*(dep+k*R*S)/(1-(1-alpha)*z) + k*S/alpha)
            yield [SYN, rho, wall, h, D, dep, round(floor, 6), round(upper, 6)]


def main(folder):
    folder.mkdir()
    table(folder/"transfer.csv",
          "source kg_m3 wall_um h_m_s D_m2_s depletion_cap loss_min_umol loss_max_umol".split(),
          transport())
    rec, tr = [], []
    challenge(rec, tr, "fast")
    challenge(rec, tr, "trapped_water", water=2.05)
    challenge(rec, tr, "low_carbon", carbon=2.15)
    challenge(rec, tr, "slow_10", half=12.25, early=True)
    challenge(rec, tr, "unverified", half=12.25, early=True, timing=False)
    challenge(rec, tr, "blank_mismatch", C, W, T, early=True, mismatch_s=3.)
    challenge(rec, tr, "slow_full", half=11.0)
    challenge(rec, tr, "edge", C, W, T)
    challenge(rec, tr, "incompatible", offset=.35)
    # Marginal C accepts only m <= 49.98 mg. Marginal W requires m >= 50.02 mg.
    c = (49.98*C - 3*DC - EC) / (M * (1 - 2**(-END/HALF)))
    w = (50.02*W + 2*DW + EW) / M
    challenge(rec, tr, "mass_conflict", c, w)
    table(folder/"records.csv", s.KEY+s.BASE+s.END, rec)
    table(folder/"trace.csv", s.TRACE, tr)
    with open(folder/"results.csv", "x", newline="") as out:
        s.run(folder/"records.csv", folder/"trace.csv", out)

    # Independent exact integrals for threshold exponential. Errors are allowances.
    budget = []
    for ppm, clock in [(ZERO, CLOCK), (.50, CLOCK), (ZERO, 15.)]:
        for t in [T, END]:
            n = M * C * (1 - 2**(-t/T))
            bias = DRY * ppm * t
            err = bias + GAIN*n + FIXED
            blank = .24 * (1 - math.exp(-t/.60)) + .012*t
            row = [ppm, clock, t, n, blank, bias, n*GAIN, err]
            if t == T:
                # Max absolute local slope over the timing bracket for this example.
                shift = clock/60 * M*C * math.log(2)/T * 2**(-(T-clock/60)/T)
                worst = err + (DRY * ppm * clock/60) + GAIN*shift + shift + TRANS
                row += [shift, worst, (M-DM)*C/2 - worst]
            budget.append([SYN] + [round(x, 7) for x in row] + [""] * (11-len(row)))
    table(folder/"budget.csv",
          "source zero_ppm clock_s min true_C blank zero_error gain_error gas_error "
          "clock_error A_error early_cutoff".split(), budget)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 -B virtual.py new_directory")
    main(Path(sys.argv[1]))
