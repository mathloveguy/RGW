#!/usr/bin/env python3
"""3 % design test on the coast. Standard library, deterministic. Design: see README.

All money 2025 USD per net tonne CO2. Capital charged at 7.5 % a year."""
import csv, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
SEED, N = 20261231, 200000
CRF, GBP, CPI18 = 0.075, 1.30, 1.28
TMIN = 0.56  # MWh/t: 0.83 V water splitting at 1 M, 1.1 mol H+ per mol CO2; SeaCURE table 4 theoretical case: 0.24 stack, 0.58 with pumps and vacuum


def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def tri(r, t):
    return r.triangular(t[0], t[2], t[1])


def pct(x):
    return round(100 * x, 1)


def s(x):
    return float("%.3g" % x)


# ---------------------------------------------------------------- current cost C0
def c0_singapore(capex=20e6, t=3650.0, mwh=2.2, price=180.0, grid=0.04, staff=10, wage=80e3,
                 upkeep=0.03, mon=3e5, rock=66.0, storage_life=0.03):
    lines = {"capital": CRF * capex / t, "upkeep and membranes": upkeep * capex / t, "electricity": mwh * price,
             "acid neutralizing rock": rock, "labour": staff * wage / t, "monitoring": mon / t}
    lines["overhead"] = 0.2 * (lines["labour"] + lines["monitoring"])
    net = 1 - mwh * grid - storage_life
    return lines, net


def c0_weymouth(capex_gbp=1256908.0, t=100.0, mwh=440 / 45.0, price=59.0, staff=2, wage=80e3,
                upkeep=0.03, storage=20.0, mon=5e4, grid=0.02):
    capex = capex_gbp * GBP
    lines = {"capital": CRF * capex / t, "upkeep and membranes": upkeep * capex / t, "electricity": mwh * price,
             "labour": staff * wage / t, "monitoring": mon / t, "CO2 storage": storage}
    lines["overhead"] = 0.2 * (lines["labour"] + lines["monitoring"])
    net = 1 - mwh * grid - 0.05
    return lines, net


def total(c):
    return sum(c[0].values()) / c[1]


# Halifax: figures and line split from routes/calib_e20 (lines.csv, rebuild.csv, README)
H_LINES = {"alkali": 347, "labour": 37, "upkeep and site": 16, "overhead": 14.5,
           "monitoring, registry, verifier": 52.2, "capital": 10.2, "studies and permits": 7.38}
H_C0, H_LOW, H_DELIVERED = 484.0, 390.0, 1300.0

# de Lannoy/Eisaman 2018 desalination co-located model, quoted by Captura (2018 USD)
D_PAPER = 436 * CPI18   # cross-check only: a "best-case" model of the same technology, boundary not read
# checker: no plant at Taweelah, so C0 is the study's first capture machine at the Gulf coast (routes/desert_t3, c0_tree.csv)
D_C0, D_LOW = 549.0, 291.0
S50 = 850 * GBP         # SeaCURE's own estimate for a 50,000 t plant, GBP 800-900 per t removed and stored

sing = c0_singapore()
weym = c0_weymouth()
PLACES = [
    # key, place, C0, low, high, basis
    ("halifax", "Halifax, Canada, power-station outfall", H_C0, H_LOW, 578.0,
     "rebuild of operating project at contract size (calib_e20)"),
    ("taweelah", "Taweelah desalination plant, Abu Dhabi", D_C0, D_LOW, 916.0,
     "model: study first capture machine at design, Gulf coast (desert_t3); no removal plant there"),
    ("singapore", "Equatic-1, Tuas desalination works, Singapore", total(sing),
     total(c0_singapore(capex=14e6, mwh=2.0, price=150, staff=6, mon=1e5, rock=30)),
     total(c0_singapore(mwh=2.2, price=180, grid=0.40)),
     "documented capex and capacity; running lines assumed"),
    ("weymouth", "SeaCURE pilot, Weymouth, England", total(weym),
     total(c0_weymouth(staff=1, mwh=3.5, mon=2e4)), total(c0_weymouth(staff=4, mwh=10.0, mon=1e5)),
     "documented pilot cost and modeled pilot energy; 100 t design size"),
]

# ---------------------------------------------------------------- design E inputs
# price USD/MWh: (flex cheap hours, firm); n = net t/y the site water supports
SITE = {
    "halifax": dict(cheap=(35, 45, 70), firm=(65, 80, 110), n=10000),
    "taweelah": dict(cheap=(13, 22, 40), firm=(40, 55, 85), n=50000),
    "singapore": dict(cheap=(100, 150, 200), firm=(140, 180, 250), n=30000),
    "weymouth": dict(cheap=(35, 59, 90), firm=(70, 100, 150), n=50000),
}
E = dict(
    mwh_w=(1.0, 1.8, 3.0),          # MWh per gross t; 1.8 is the company claim (first version 1.4, below every whole-plant figure read)
    mwh_e=(1.4, 2.5, 7.2),          # with shortfalls (SeaCURE stack 3-6 in laboratory, 7.2 modeled second-generation plant)
    flex=(1.6, 2.0, 2.6),           # capex multiplier to run on cheap hours only
    upkeep=(0.02, 0.035, 0.05), membrane=(8, 20, 60), people=(12, 20, 30), wage=80e3,
    storage=(10, 20, 45), mon=(5, 12, 40), uptake=(0.65, 0.85, 0.95), grid=(0.01, 0.04, 0.10),
)
SITE_UPTAKE = {"taweelah": (0.5, 0.75, 0.95)}  # dense brine sinks away from the air


def capex_mode(n):
    """Checker: Equatic-1's USD 20 million for 3,650 t a year scaled with exponent 0.7 [D on S, A]."""
    return 20e6 / 3650 * (3650 / n) ** 0.3


def capex_draw(key):
    return (1200, capex_mode(SITE[key]["n"]), 8400)   # high end: SeaCURE 50 kt projection


SMALL_STAFF = 0.4  # a 10,000 t plant needs 8, not 20, people (SeaCURE: 6-10 for a small works)


def design_e(key, d, flex):
    """d: dict of drawn values. Returns lines per gross t and net factor."""
    price = d["cheap"] if flex else d["firm"]
    capex = d["capex"] * (d["flex"] if flex else 1.0)
    lab = d["people"] * E["wage"] / SITE[key]["n"]
    if SITE[key]["n"] <= 10000:
        lab *= SMALL_STAFF
    lines = {"electricity": d["mwh"] * price, "capital": CRF * capex,
             "upkeep and membranes": d["upkeep"] * capex + d["membrane"],
             "labour": lab, "CO2 storage": d["storage"], "monitoring": d["mon"]}
    lines["overhead"] = 0.2 * (lab + d["mon"])
    net = d["uptake"] * (1 - d["mwh"] * d["grid"] - 0.03)
    return lines, net


def mode_e(key, kind):
    d = {k: E[k][1] for k in ("flex", "upkeep", "membrane", "people", "storage", "mon", "grid")}
    d["uptake"] = SITE_UPTAKE.get(key, E["uptake"])[1]
    d["mwh"], d["capex"] = E["mwh_" + kind][1], capex_mode(SITE[key]["n"])
    d["cheap"], d["firm"] = SITE[key]["cheap"][1], SITE[key]["firm"][1]
    return min((design_e(key, d, f) for f in (False, True)), key=total)


def floor_e(key):
    lo = SITE[key]["cheap"][0]
    up = SITE_UPTAKE.get(key, E["uptake"])[2]
    lines = {"electricity": TMIN * lo, "CO2 storage": E["storage"][0]}
    return lines, up * (1 - TMIN * E["grid"][0])


def expected_e(key):
    r = random.Random(SEED)
    cost = tonnes = 0.0
    names = ("flex", "upkeep", "membrane", "people", "storage", "mon", "grid")
    for _ in range(N):
        d = {k: tri(r, E[k]) for k in names}
        d["uptake"] = tri(r, SITE_UPTAKE.get(key, E["uptake"]))
        d["mwh"], d["capex"] = tri(r, E["mwh_e"]), tri(r, capex_draw(key))
        d["cheap"], d["firm"] = tri(r, SITE[key]["cheap"]), tri(r, SITE[key]["firm"])
        opts = [design_e(key, d, f) for f in (False, True)]
        lines, net = min(opts, key=total)
        u = r.random()
        if u < 0.20:          # permit refused: 2 % of capital-charge-equivalent study spend
            cost += 0.5 * CRF * d["capex"]
            continue
        if u < 0.35:          # built, technology abandoned after about 2 of 20 years
            cost += CRF * d["capex"] * 10 + 2 * (sum(lines.values()) - lines["capital"])
            tonnes += 2 * 0.5 * net
            continue
        life = 13.0           # discounted years that match a 7.5 % capital recovery factor
        cost += life * sum(lines.values())
        tonnes += life * net
    return cost / tonnes


# ---------------------------------------------------------------- design M (Halifax)
M = dict(tpt_w=1.13, works=(50, 200, 320), freight=(25, 50, 90), people=3, wage=80e3,
         plant=1.5e6, site=1e5, mon=5e5, studies=7.4, tonnes=23000.0)


def design_m(tpt, price, people, plant, mon, site, tonnes):
    lab = people * M["wage"] / tonnes
    lines = {"alkali": tpt * price, "labour": lab, "upkeep and site": (0.03 * plant + site) / tonnes,
             "capital": CRF * plant / tonnes, "monitoring, registry, verifier": mon / tonnes,
             "studies and permits": M["studies"]}
    lines["overhead"] = 0.2 * (lab + mon / tonnes)
    return lines, 1.0     # net factor is inside tonnes of alkali per net tonne


def expected_m():
    r = random.Random(SEED + 1)
    cost = tonnes = 0.0
    for _ in range(N):
        price = tri(r, M["works"]) + tri(r, (30, 60, 150))  # bulk, with some bagged outcomes
        tpt = tri(r, (1.05, 1.15, 1.40))
        c = total(design_m(tpt, price, tri(r, (3, 5, 9)), tri(r, (1e6, 2e6, 5e6)),
                           tri(r, (3e5, 8e5, 2e6)), tri(r, (5e4, 1e5, 3e5)), M["tonnes"]))
        u = r.random()
        if u < 0.08:          # uptake not accepted: a year of operation, no credit
            cost += c * M["tonnes"]
            continue
        if u < 0.20:          # early stop after 3 of 13 discounted years
            cost += 3.3 * c * M["tonnes"]
            tonnes += 3 * M["tonnes"]
            continue
        cost += 13 * c * M["tonnes"]
        tonnes += 13 * M["tonnes"]
    return cost / tonnes


m_works = design_m(M["tpt_w"], M["works"][1] + M["freight"][1], M["people"], M["plant"], M["mon"],
                   M["site"], M["tonnes"])
m_floor = ({"alkali": 1.0 * (50 + 20)}, 1.0)
m_exp = expected_m()

# ---------------------------------------------------------------- results
ratios, tree, ledger = [], [], []
TARGET_TREE = {  # what each line may cost inside the 3 % target, as a share of the target
    "M": {"alkali": 0.55, "labour": 0.1, "upkeep and site": 0.08, "capital": 0.08,
          "monitoring, registry, verifier": 0.12, "studies and permits": 0.03, "overhead": 0.04},
    "E": {"electricity": 0.45, "capital": 0.2, "upkeep and membranes": 0.1, "labour": 0.05,
          "CO2 storage": 0.12, "monitoring": 0.06, "overhead": 0.02},
}


def per_net(c):
    return {k: v / c[1] for k, v in c[0].items()}


BASE_LINES = {"halifax": {k: float(v) for k, v in H_LINES.items()},
              "singapore": per_net(sing), "weymouth": per_net(weym)}


def row(key, place, c0, low, basis, design, maturity, fl, wk, ex, limit):
    t = 0.03 * c0
    ratios.append([key, place, "A", s(c0), s(low), basis, s(t), design, maturity, s(fl), s(wk),
                   s(ex), pct(fl / c0), pct(wk / c0), pct(ex / c0),
                   "yes" if wk <= t else "no", "yes" if ex <= t else "no", limit])


for key, place, c0, low, high, basis in PLACES:
    designs = [("E", "E: electrodialysis on pumped water, CO2 stored", "floor and if it works: later (n-th) plant, n not estimated; expected: first plant",
                total(floor_e(key)), total(mode_e(key, "w")), expected_e(key), mode_e(key, "w"),
                "electricity price times at least 0.56 MWh/t; stack and water-handling capital")]
    if key == "halifax":
        designs.insert(0, ("M", "M: bulk by-product magnesia at the outfall", "second project, permit held",
                           total(m_floor), total(m_works), m_exp, m_works,
                           "bought alkali, about 1 t per net t"))
    for code, name, mat, fl, wk, ex, lines, limit in designs:
        row(key, place, c0, low, basis, name, mat, fl, wk, ex, limit)
        ach = per_net(lines)
        base = BASE_LINES.get(key, {})
        for k in TARGET_TREE[code]:
            tree.append([key, code, k, s(base[k]) if k in base else "",
                         s(TARGET_TREE[code][k] * 0.03 * c0), s(ach.get(k, 0)),
                         pct(ach.get(k, 0) / c0)])
        for k in base:
            if k not in TARGET_TREE[code] and not (key == "halifax"):
                tree.append([key, code, k, s(base[k]), "", "", ""])
        if code == "M":
            bound = "a commodity price (alkali and freight) at about 1 t per net t"
            route = "magnesia at an existing outfall, " + place
        else:
            bound = "electricity (physical minimum times price) and equipment"
            route = "electrochemical CO2 removal from seawater, " + place
        for var, val in (("current cost (T3)", c0), ("floor (T3) design " + code, fl),
                         ("if it works (T3) design " + code, wk), ("expected (E20) design " + code, ex)):
            if var.startswith("current") and (code == "E" and key == "halifax"):
                continue
            paper = "PAPER CASE: no operation of this design. " if val <= 100 else ""
            if code == "E" and not var.startswith("current"):
                var += ", first plant" if var.startswith("expected") else ", later plant, n not estimated"
            ledger.append([route, var, "AI desk calculation", 2025, "", "", s(val),
                           s(val) if var.startswith("floor") else "", "A",
                           s(SITE[key]["n"] / 1e6 if code == "E" else 0.023),
                           "capital; energy or alkali; labour; upkeep; monitoring; storage; overhead",
                           paper + "site land; company head office", bound,
                           "seacure;captura;ucla;ieee;calib_e20", "D on S and A"])

fw, ww, xw = total(floor_e("weymouth")), total(mode_e("weymouth", "w")), expected_e("weymouth")
row("weymouth_50kt", "England, 50,000 t a year (equal scale)", S50, 800 * GBP, "SeaCURE's own estimate for a 50,000 t plant (model, not built)",
    "E: electrodialysis on pumped water, CO2 stored", "floor and if it works: later (n-th) plant, n not estimated; expected: first plant", fw, ww, xw,
    "electricity price times at least 0.56 MWh/t; stack and water-handling capital")
write("ratios.csv", ["situation", "place", "class", "current_cost_usd_per_net_t", "current_cost_low",
                     "current_cost_basis", "target_usd_per_net_t", "design", "maturity", "floor",
                     "if_it_works", "expected", "ratio_floor_pct", "ratio_works_pct",
                     "ratio_expected_pct", "meets_if_it_works", "meets_expected", "main_limit"], ratios)
write("tree.csv", ["situation", "design", "line", "current_usd_per_net_t", "allowed_at_3pct",
                   "design_if_it_works", "design_line_pct_of_c0"], tree)
write("ledger.csv", ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t",
                     "net_factor", "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t",
                     "durability_class", "scale_mt_per_yr_at_that_cost", "items_included",
                     "items_missing", "binding_constraint", "source_keys", "tag"], ledger)

# current-cost ranges and decisive checks
checks = [[k, "C0 central / low / high", s(c), s(l), s(h)] for k, _, c, l, h, _ in PLACES]
checks.append(["halifax", "as delivered 2024 (calib_e20) / target from it", H_DELIVERED, s(0.03 * H_DELIVERED), ""])
checks.append(["singapore", "C0 on grid power 0.40 t/MWh, net factor", s(total(c0_singapore(grid=0.40))),
               s(c0_singapore(grid=0.40)[1]), ""])
for k, place, c0, low, high, _ in PLACES:
    t = 0.03 * c0
    el = TMIN * SITE[k]["cheap"][1]
    checks.append([k, "target / target from low C0", s(t), s(0.03 * low), ""])
    checks.append([k, "physical minimum electricity at typical cheap price, USD/t and % of target", s(el), pct(el / t), ""])
    checks.append([k, "highest power price at which minimum electricity alone fits target, USD/MWh", s(t / TMIN), "", ""])
checks.append(["halifax", "delivered price at which 1.13 t alkali equals the target, USD/t", s(0.03 * H_C0 / 1.13), "", ""])
cap = 1.25e6 * 365 * 3.8 * 0.9 * 44.01e-6
checks.append(["taweelah", "brine Mm3/d; removable CO2 t/y from brine at 3.8 mol/m3 and 90 %", 1.25, s(cap), ""])

# changes that would reach 3 % at Taweelah (the most favorable electrochemical site)
want = dict(mwh=0.75, price=13.0, capex=60.0, upkeep=0.03, membrane=1.0, people=8, storage=5.0,
            mon=2.0, uptake=0.95, grid=0.01)
d = dict(want, cheap=13.0, firm=13.0, flex=1.0)
wl = design_e("taweelah", d, False)
checks.append(["taweelah", "wish list (not a design): 0.75 MWh/t at 13 USD, capital 60 per t-y, storage 5, total and % of C0",
               s(total(wl)), pct(total(wl) / D_C0), ""])
for k, place, c0, low, high, _ in PLACES:
    m = {x: E[x][1] for x in ("flex", "upkeep", "membrane", "people", "storage", "mon", "grid")}
    m["uptake"] = SITE_UPTAKE.get(k, E["uptake"])[1]
    m["cheap"], m["firm"] = SITE[k]["cheap"][1], SITE[k]["firm"][1]
    for label, mwh, capex in (("capital at SeaCURE 50 kt projection, 8,400 USD per t-y", 1.8, 8400.0),
                              ("capital 1,200 USD per t-y and 1.4 MWh/t (first version, no source)", 1.4, 1200.0),
                              ("energy 3 MWh/t, low end of SeaCURE laboratory range", 3.0, capex_mode(SITE[k]["n"]))):
        m["mwh"], m["capex"] = mwh, capex
        v = min(total(design_e(k, m, f)) for f in (False, True))
        checks.append([k, "E if it works with " + label + ": USD/t, % of C0", s(v), pct(v / c0), ""])
wk = total(mode_e("weymouth", "w"))
checks.append(["weymouth", "C0 at equal scale: SeaCURE's own 50,000 t estimate; 3 % of it; E floor and if-it-works as % of it", s(S50), s(0.03 * S50),
               "%s / %s" % (pct(total(floor_e("weymouth")) / S50), pct(wk / S50))])
for k, n, cx in (("singapore", 3650.0, 20e6 / 3650), ("weymouth", 100.0, 1256908 * GBP / 100)):
    d = {x: E[x][1] for x in ("flex", "upkeep", "membrane", "people", "storage", "mon", "grid", "uptake")}
    d["mwh"], d["capex"], d["cheap"], d["firm"] = 1.8, cx, SITE[k]["cheap"][1], SITE[k]["firm"][1]
    lines, net = design_e(k, d, False)
    crew, mon = ((10, 3e5) if k == "singapore" else (2, 5e4))
    lines["labour"], lines["monitoring"] = crew * 80e3 / n, mon / n
    lines["overhead"] = 0.2 * (lines["labour"] + lines["monitoring"])
    v = sum(lines.values()) / net
    c_ = [p[2] for p in PLACES if p[0] == k][0]
    checks.append([k, "E at the existing plant's own size, capital, crew and monitoring: USD/t, % of C0", s(v), pct(v / c_), ""])
checks.append(["taweelah", "published 2018 model (cross-check): USD/t", s(D_PAPER), "", ""])
checks.append(["halifax", "CO2 from burning 1.13 t of magnesia if it were a product, not a waste (1.09 process + about 0.3 fuel per t): t per net t", s(1.13 * 1.39), "", ""])
m2 = dict(want, mwh=TMIN, capex=50.0, membrane=0.5, people=2, storage=3.0, mon=0.5,
          cheap=13.0, firm=13.0, flex=1.0)
wl2 = design_e("taweelah", m2, False)
checks.append(["taweelah", "impossible case: minimum energy, capital 50, 2 people, storage 3, monitoring 0.5: total, % of C0",
               s(total(wl2)), pct(total(wl2) / D_C0), ""])
write("checks.csv", ["situation", "what", "value", "value2", "value3"], checks)
for r_ in ratios:
    print(r_[0], r_[7][:2], "C0", r_[3], "low", r_[4], "T", r_[6], "fl/wk/ex", r_[9], r_[10], r_[11], r_[12], r_[13], r_[14])
for c in checks:
    print(c)
for t_ in tree:
    if t_[0] in ("halifax", "taweelah"):
        print(t_)
