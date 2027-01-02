#!/usr/bin/env python3
"""Oman's two research rows of standing_s20 put through the checked functions of searock_s20.py (not changed).
Standard library only, no network, deterministic. Writes searock_oman_results.csv beside itself."""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))

def load():
    with open(os.path.join(HERE, "searock_s20.py"), encoding="utf-8") as f: src = f.read()
    src = src[:src.index("\nCASES = [")]
    a, b = "def out(name, head, rows):\n", "SEAUP = .72"
    src = src[:src.index(a)] + "def out(name, head, rows):\n    pass\n" + src[src.index(b):]
    assert src.count('R["rock_cost"]("Norway"') == 1
    src = src.replace('R["rock_cost"]("Norway"', 'R["rock_cost"](PLACE_NAME')
    ns = {"__name__": "searock", "__file__": os.path.join(HERE, "searock_s20.py"), "PLACE_NAME": "Oman"}
    exec(compile(src, "searock_s20", "exec"), ns)
    return ns

S = load(); R = S["R"]
C0 = 573.; TGT = .2 * C0
TEMP = R["P"]["Oman"][1]; OLIV = R["P"]["Oman"][2][1]          # 28 C and 40 % olivine, rock_sea_t3
def setup(temp=TEMP, ol=OLIV):
    S["T"] = temp; S["SH"] = R["shrink"](temp); S["OL"] = ol

def case(d, phi, keep, n=200000):
    b = S["steady"](d, phi, keep, "M")[0]
    c, credited, physical = S["expect"](d, phi, keep, "M", n=n)
    full = S["DR"][:]
    S["DR"][:] = [(1., .9, .1, 1., 1., 1., math.exp(-.52 * .35), .92, 1.05, 1., 1e9, 1.)]
    mid = S["expect"](d, phi, keep, "M", n=1)[0]; S["DR"][:] = full
    return b, mid, c, S["withroad"](c, credited), S["steady"](d, phi, keep, "M")[3] * 1e6, credited

rows = []
def row(case_name, rate_name, d, phi, keep, temp=TEMP, ol=OLIV, n=200000):
    setup(temp, ol); d = d or S["choose"](phi, keep, "M")
    b, mid, c, dd, tb, tc = case(d, phi, keep, n)
    floor = R["design"]("Oman", "M", d, "floor", wait=False)["cost"]
    f = S["sf"]
    rows.append((case_name, rate_name, f(phi), d, f(temp), f(ol), f(floor), f(b), f(mid), f(c), f(dd), f(100 * b / C0), f(100 * c / C0), f(100 * dd / C0), "yes" if c <= TGT else "no", "yes" if c <= .35 * C0 else "no", f(tb), f(tc)))

RATES = [("assumed, 0.4 of the rate law", .4, .8), ("longest tank trial, by alkalinity", S["PHI_AT"], 1.)]
for name, d in (("ground to 10 micrometres, warm sea", 10), ("fine rock on an open shelf, grain chosen", None)):
    for rn, phi, keep in RATES:
        row(name, rn, d, phi, keep)
for rn, phi, keep in RATES:
    row("check: 10 micrometres, no warm-water speed-up (law at 11 C)", rn, 10, phi, keep, temp=11., n=40000)
    for ol in (.25, .65):
        row("check: 10 micrometres, olivine share %s" % ol, rn, 10, phi, keep, ol=ol, n=40000)
row("check: 10 micrometres, full rate law", "rate law in full", 10, 1., .8, n=40000)

# rate share at which (c) reaches 20 % and 35 % of the machine, 10 micrometres
setup()
def cross(lim, keep):
    f = lambda p: S["expect"](10, p, keep, "M", n=20000)[0]
    if f(20.) > lim: return None
    lo, hi = .005, 20.
    for _ in range(22):
        m = math.sqrt(lo * hi); lo, hi = (m, hi) if f(m) > lim else (lo, m)
    return hi
for lim, nm in ((TGT, "20 %"), (.35 * C0, "35 %")):
    for keep, kn in ((.8, "a fifth lost in sediment"), (1., "nothing lost in sediment")):
        x = cross(lim, keep)
        rows.append(("rate share at which (c) reaches " + nm + " of $573, 10 micrometres", kn, S["sf"](x) if x else "none up to 20") + ("",) * 15)

with open(os.path.join(HERE, "searock_oman_results.csv"), "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow("case rate share_of_rate_law grain_um temp_C olivine_share a_floor b_if_works b_every_input_central c_expected d_with_road b_pct c_pct d_pct passes_20pct within_35pct net_t_per_y_if_works credited_t_per_y_c".split())
    w.writerows(rows)
for r in rows: print(",".join(str(x) for x in r))
