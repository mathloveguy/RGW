#!/usr/bin/env python3
"""Humid tropics: how far below today's cost can air capture with 1,000-year storage go? (test T3)
Standard library, deterministic (seed 20261231), 200,000 draws, no network. 2025 USD per NET tonne, class A,
capital at 7.5 % a year, no credits or revenue. AI desk model; nothing measured.
Method and capital rule follow routes/desert_t3. Tags: S source, N sibling note, D derived, A judged, U unverified."""
import csv, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
ROUTES = os.environ.get("RGW_ROUTES", os.path.join(HERE, ".."))
SEED, N = 20261231, 200_000
CRF, IDC = 0.075, 1.0556 ** 1.5 - 1
SFF = 0.0556 / (1.0556 ** 25 - 1)
ANN = (1 + IDC) * (CRF + 0.10 * SFF)          # as desert_t3's current-cost rule
FOAK = 1.4                                   # first plant that works: capital x1.4 (STRATOS growth since 2023) [N limits_t3]
T = lambda a, b, c: (a, b, c)                # (best, middle, worst)

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

def s3(x):
    return float("%.3g" % x)

def fmt(x):
    v = s3(x); return str(int(v)) if v == int(v) else str(v)

# gas $/GJ, firm power $/MWh, water $/m3, storage chain $/t (compress, move, inject)
PLACES = {
 "singapore": ("Singapore (storage shipped to Malaysian or Indonesian fields)", dict(gas=T(12,14,20), power=T(140,180,240), wp=T(1.0,2.0,3.0), chain=T(35,60,110))),
 "johor":     ("Johor, Malaysia (offshore depleted fields)",                    dict(gas=T(6,9,11),   power=T(80,110,140),  wp=T(0.5,1.0,2.0), chain=T(20,35,60))),
 "nigeria":   ("Niger Delta coast, Nigeria (depleted fields)",                  dict(gas=T(2.07,2.5,5), power=T(60,90,140), wp=T(0.5,1.0,2.0), chain=T(15,35,60))),
 "ghana":     ("Takoradi, Ghana (offshore fields)",                             dict(gas=T(6,7.3,9),  power=T(90,120,160),  wp=T(0.5,1.2,2.5), chain=T(20,40,70))),
 "bahia":     ("Reconcavo, Bahia, Brazil (depleted onshore fields)",            dict(gas=T(8,11,15),  power=T(50,80,110),   wp=T(0.4,0.8,2.0), chain=T(15,28,50))),
 "java":      ("Java / Sumatra, Indonesia (depleted fields, saline rock)",      dict(gas=T(6.2,9.5,12.3), power=T(55,75,100), wp=T(0.4,0.8,2.0), chain=T(15,30,55))),
}
K = (1700, 3200, 4500)                        # installed $ per yearly t gross [N machines_e20]
OM, CARBON, MRV0, U0 = 0.04, 0.10, 3.5, 0.9
GJ, MWH = 5.25, 0.194 * 1.05
WT = (2, 4, 8)                                # water t per t CO2 in humid tropics [A, D from vapour pressure deficit]
DRY_WT = (6, 9, 14)

def c0(s, i=1, wt=None):
    p = PLACES[s][1]
    gas, power, wp, chain = (p[k][i] for k in ("gas", "power", "wp", "chain"))
    wt = WT[i] if wt is None else wt
    net = U0 * (1 - 0.06 - (MWH + 0.10) * CARBON)
    y = {"capital": K[i] * ANN, "upkeep, labour, tax, chemicals": OM * K[i], "gas": U0 * GJ * gas,
         "power": U0 * MWH * power, "water": U0 * wt * wp, "compression, transport, storage": chain * (0.6 + 0.4 * U0),
         "monitoring, registry": MRV0 * net}
    return {k: v / net for k, v in y.items()}

WORKS_U = 0.90   # checker: "if it works" runs at design output, as C0 does

def middle(inp):
    d = {k: v[1] for k, v in inp.items()}
    d["u"] = WORKS_U
    return d

total = lambda y: sum(y.values())

def d1_in(s, dry=False):
    p = PLACES[s][1]
    return dict(
        gj=T(4.2, 5.5, 7.5),      # kiln heat per t CO2; CaCO3 reaction alone 4.05 [D]
        kiln=T(500, 1000, 2000),  # oxy kiln, oxygen, gas cleanup, drying, compression, slaker, $ per yearly t [A]
        upt=T(100, 30, 10) if not dry else T(60, 15, 5),  # kg CO2 per m2 tray a year; 30 = covered outdoor trays at 81 % humidity, 2 mm, 75 % in 6 days, no time lost [D on S]; dry half [A]
        tray=T(8, 25, 70),        # tray, rack and roof $ per m2 of tray [A]
        hand=T(4, 12, 30),        # filling, emptying, moving lime $/t [A]
        loss=T(0.02, 0.06, 0.15), stone=T(10, 20, 40),   # lime lost per cycle; limestone $/t [A]
        wat=T(0.0, 0.3, 1.0) if not dry else T(0.8, 1.5, 3.0),
        mwh=T(0.20, 0.30, 0.50), crew=T(3, 8, 20), up=T(0.02, 0.035, 0.05), mrv=T(2, 4, 8),
        nf=T(0.95, 0.88, 0.80),   # uncaptured fuel CO2, gas leaks, power [A]
        u=T(0.90, 0.80, 0.50), own=T(1.1, 1.25, 1.4), **{k: p[k] for k in ("gas", "power", "wp", "chain")})

def d1(d, capx=1.0):
    tray_m2 = 1000 / d["upt"]
    own = d["own"] * capx
    kiln, racks = d["kiln"] * own, tray_m2 * d["tray"] * own
    cap = kiln + racks
    y = {"kiln island": kiln * ANN / d["u"], "trays, racks, roofs": racks * ANN / d["u"], "gas": d["gj"] * d["gas"],
         "lime make-up": 2.27 * d["loss"] * d["stone"], "handling": d["hand"], "labour, upkeep": d["crew"] + d["up"] * cap / d["u"],
         "power": d["mwh"] * d["power"], "water": d["wat"] * d["wp"],
         "compression, transport, storage": d["chain"] * (1 + 0.95 * 0.0561 * d["gj"]), "monitoring, registry": d["mrv"]}
    return {k: v / d["nf"] for k, v in y.items()}, cap * ANN / d["u"] / d["nf"]

def d2_in(s):
    p = PLACES[s][1]
    return dict(
        area=T(100, 450, 1200),   # wetted surface m2 per yearly t (slow carbonate film, with catalyst) [A, D]
        fill=T(0.7, 2.0, 5.0),    # fill, basin, frame $ per m2 of surface [A]
        plant=T(300, 700, 1500),  # stripper, boiler, compression $ per yearly t [A]
        gj=T(3.5, 6.0, 9.0),      # stripping heat per t [A; reaction part about 2-3]
        res=T(2, 5, 9),           # crop-residue fuel $/GJ [A]; operator takes the cheaper of this and gas
        mwh=T(0.25, 0.6, 1.3), chem=T(5, 20, 60), wat=T(2, 4, 8), crew=T(3, 8, 20), up=T(0.02, 0.035, 0.05),
        mrv=T(2, 4, 8), nf=T(0.95, 0.88, 0.75), u=T(0.90, 0.80, 0.50), own=T(1.1, 1.25, 1.4),
        **{k: p[k] for k in ("gas", "power", "wp", "chain")})

def d2(d, capx=1.0):
    own = d["own"] * capx
    fill, plant = d["area"] * d["fill"] * own, d["plant"] * own
    cap = fill + plant
    y = {"fill and basins": fill * ANN / d["u"], "stripper, boiler, compressor": plant * ANN / d["u"],
         "heat fuel": d["gj"] * min(d["res"], d["gas"]), "power": d["mwh"] * d["power"], "chemicals, catalyst": d["chem"],
         "water": d["wat"] * d["wp"], "labour, upkeep": d["crew"] + d["up"] * cap / d["u"],
         "compression, transport, storage": d["chain"], "monitoring, registry": d["mrv"]}
    return {k: v / d["nf"] for k, v in y.items()}, cap * ANN / d["u"] / d["nf"]

# name: inputs, model, chance core step fails in a first plant
DESIGNS = {"D1 humid-air lime racks": (d1_in, d1, 0.45), "D2 carbonate fill, low-grade steam": (d2_in, d2, 0.70)}

def expected(inp, model, pfail):
    rng = random.Random(SEED)
    rows = [(k, min(v[0], v[2]), v[1], max(v[0], v[2])) for k, v in inp.items()]
    cost = tonnes = 0.0
    for _ in range(N):
        d = {k: (lo if lo == hi else rng.triangular(lo, hi, m)) for k, lo, m, hi in rows}
        y, cap = model(d)
        over = rng.triangular(1.0, 2.5, 1.5)
        dead = rng.random() < pfail
        spent = rng.uniform(0.5, 1.0)
        if dead:
            cost += cap * d["nf"] * over * spent
        else:
            cost += (total(y) + cap * (over - 1)) * d["nf"]
            tonnes += d["nf"]
    return cost / tonnes

def sibling_erw():
    with open(os.path.join(ROUTES, "mineral_t3", "ratios.csv")) as f:
        for r in csv.DictReader(f):
            if r["situation"].startswith("Crushed basalt"):
                return float(r["floor"]), float(r["if_it_works"]), float(r["expected"]), float(r["current_cost_usd_per_net_t"])
    raise SystemExit("basalt row not found")

def main():
    tree, ratios, results, ledger, inputs, steps, clim = [], [], [], [], [], [], []
    erw = sibling_erw()
    C, hyd_notes = {}, []
    for s, (place, p) in PLACES.items():
        mid, low = c0(s, 1), total(c0(s, 0))
        C[s] = total(mid)
        for k, v in mid.items():
            tree.append([s, "C0 (today as designed)", k, fmt(v), fmt(0.03 * v)])
        tree.append([s, "C0 (today as designed)", "TOTAL", fmt(C[s]), fmt(0.03 * C[s])])
        dry = total(c0(s, 1, wt=DRY_WT[1]))
        clim.append([s, "C0: same prices with dry-place water use", fmt(C[s]), fmt(dry)])
        y_h, _ = d1(middle(d1_in(s)))
        y_d, _ = d1(middle(d1_in(s, True)))
        clim.append([s, "D1 middle case: same prices with dry-air uptake and spraying", fmt(total(y_h)), fmt(total(y_d))])

        def row(design, fl, first, mature, ex, maturity, limit, basis="model: study first hydroxide plant at design, adapted",
                c=None, clow=None):
            c = C[s] if c is None else c
            clow = low if clow is None else clow
            ratios.append([s, place, "A", fmt(c), fmt(clow), basis, fmt(0.03 * c), design, maturity, fmt(fl), fmt(mature),
                           fmt(ex), fmt(fl / c), fmt(mature / c), fmt(ex / c), "yes" if mature <= 0.03 * c else "no",
                           "yes" if ex <= 0.03 * c else "no", limit])
            results.append([s, design, fmt(fl), fmt(first), fmt(mature), fmt(ex), fmt(100 * fl / c), fmt(100 * first / c),
                            fmt(100 * mature / c), fmt(100 * ex / c), fmt(0.03 * c)])
            for var, val in (("current cost (T3)", c), ("floor (T3)", fl), ("if it works (T3)", mature), ("expected (E20)", ex)):
                missing = "nothing measured; permits; land"
                if var != "current cost (T3)" and val <= 100:
                    missing = "PAPER CASE: no such plant; " + missing
                ledger.append(["humid tropics air capture (T3), %s" % place.split(" (")[0], "%s: %s" % (var, design),
                               "AI simulation", 2025, "", "", fmt(val), fmt(fl), "A", "",
                               "capital at 7.5 %, energy, materials, water, labour, upkeep, storage, monitoring, net factor",
                               missing, limit, "humid_tropics_t3", "A,D,N,S"])

        # reference: the hydroxide plant, mature: reconciled central nth plant (249 at gas 3.5, chain 29.6) [N]
        p_ = p
        mature = 249.2 + 5.83 * (p_["gas"][1] - 3.5) + 1.11 * (p_["chain"][1] - 29.6)
        best_h = 184 + 5.6 * (p_["gas"][0] - 3.5) + 1.11 * (p_["chain"][0] - 24)   # best reconciled plant, all equipment paid for
        # checker: floor by the T3 rule: energy, water, storage and monitoring only, at best prices, no equipment, no labour
        floor_h = ((GJ * p_["gas"][0] + MWH * p_["power"][0] + WT[0] * p_["wp"][0] + p_["chain"][0] + 2.0)
                   / (1 - 0.06 - (MWH + 0.10) * 0.02))
        hyd_notes.append([s, best_h, 289 + mature - 249.2])
        # the reference's first plant, if it works as designed, is C0 by definition
        first = C[s]
        # first plant expected: the study's 916 [N] over the as-designed 573 of desert_t3's Oman, applied as a scale [D, A]
        ex_h = C[s] * 916 / 573.0
        row("H hydroxide and gas kiln (reference)", floor_h, first, mature, ex_h,
            "mature after about 11 doublings, some 2,900 large plants (buydown_e20)", "plant capital; gas")
        for name, (fin, model, pfail) in DESIGNS.items():
            inp = fin(s)
            yf, _ = model({k: v[0] for k, v in inp.items()})
            ym, _ = model(middle(inp))
            y1, _ = model(middle(inp), FOAK)
            ex = expected(inp, model, pfail)
            top = sorted(ym.items(), key=lambda kv: -kv[1])[:2]
            for k in ym:
                tree.append([s, name + " (floor / mature)", k, fmt(yf[k]), fmt(ym[k])])
            row(name, total(yf), total(y1), total(ym), ex, "mature; number of plants before it not established",
                "; ".join(k for k, _ in top))
            for k, v in inp.items():
                inputs.append([s, name, k, v[0], v[1], v[2]])
        if s != "singapore":
            row("D3 basalt fines on farmland (mineral_t3)", erw[0], erw[1], erw[1], erw[2],
                "sibling figures for Sao Paulo, transferred unchanged [A]", "share of rock that reacts; haul and spreading")
            if s in ("bahia", "java"):
                row("D3 against its own route baseline", erw[0], erw[1], erw[1], erw[2], "sibling figures",
                    "share of rock that reacts", basis="model: croprock rebuild of the same route (mineral_t3)",
                    c=erw[3], clow=350.0)
    # D1 in Nigeria: best-end values added one group at a time
    inp = d1_in("nigeria")
    d = middle(inp)
    y, _ = d1(d)
    steps.append(["middle case", fmt(total(y)), fmt(total(y) / C["nigeria"])])
    for label, keys in [("racks: 100 kg/m2 a year on $8/m2", ("upt", "tray")), ("kiln island $500, owner's costs 10 %, output 90 %", ("kiln", "own", "u")),
                        ("handling $4, crew $3, upkeep 2 %, lime loss 2 % at $10", ("hand", "crew", "up", "loss", "stone")),
                        ("gas $2.07, heat 4.2 GJ", ("gas", "gj")), ("storage $15, monitoring $2", ("chain", "mrv")),
                        ("power, water, net factor at best", ("power", "mwh", "wp", "wat", "nf"))]:
        for k in keys:
            d[k] = inp[k][0]
        y, _ = d1(d)
        steps.append([label, fmt(total(y)), fmt(total(y) / C["nigeria"])])
    checks = []
    for s, best_h, mexp in hyd_notes:
        checks.append(["hydroxide, best reconciled mature plant with equipment (the first version's floor), %s" % s, fmt(best_h)])
        checks.append(["same, %% of C0, %s" % s, fmt(100 * best_h / C[s])])
        checks.append(["hydroxide, mature plant, expected (289 in buydown_e20, local gas and storage), %s" % s, fmt(mexp)])
        checks.append(["same, %% of C0, %s" % s, fmt(100 * mexp / C[s])])
        for name, (fin, model, _) in DESIGNS.items():
            y, _c = model({k: v[0] for k, v in fin(s).items()})
            bare = sum(v for k, v in y.items() if k not in ("kiln island", "trays, racks, roofs", "fill and basins",
                       "stripper, boiler, compressor", "labour, upkeep", "handling"))
            checks.append(["floor on bought-in lines only, %s, %s" % (name, s), fmt(bare)])
            checks.append(["same, %% of C0, %s, %s" % (name, s), fmt(100 * bare / C[s])])
    erw_wait = 5.3 + (erw[0] - 5.3) * 1.1   # the waiting charge mineral_t3 puts on its peridotite floor, absent from its basalt floor
    checks.append(["basalt floor with a 1.1 waiting charge on rock costs, USD per net t", fmt(erw_wait)])
    for s in PLACES:
        if s != "singapore":   # no farmland there
            checks.append(["basalt floor with waiting charge, %% of C0, %s" % s, fmt(100 * erw_wait / C[s])])
        checks.append(["kiln fuel at the reaction heat 4.05 GJ and best gas price, USD, %s" % s, fmt(4.05 * PLACES[s][1]["gas"][0])])
    puc = 60e6 / 5.4 / 300            # R$60 million for 300 t/y, R$5.4 per dollar [U]
    checks.append(["Porto Alegre research plant, capital USD per yearly t", fmt(puc)])
    checks.append(["Porto Alegre research plant, capital charge alone USD per t at 90 % output", fmt(puc * ANN / U0)])
    write("checks.csv", ["quantity", "value"], checks)
    for r in checks: print(*r)
    write("cost_tree.csv", ["situation", "tree", "line", "col1_current_or_floor", "col2_target3pct_or_mature"], tree)
    write("ratios.csv", "situation,place,class,current_cost_usd_per_net_t,current_cost_low,current_cost_basis,target_usd_per_net_t,design,maturity,floor,if_it_works,expected,ratio_floor,ratio_works,ratio_expected,meets_if_it_works,meets_expected,main_limit".split(","), ratios)
    write("results.csv", "situation,design,floor,first_plant_if_works,mature_if_works,expected_first_plant,floor_pct,first_pct,mature_pct,expected_pct,target".split(","), results)
    write("climate.csv", ["situation", "comparison", "humid", "dry"], clim)
    write("steps.csv", ["change_added_nigeria_D1", "usd_per_net_t", "ratio_to_C0"], steps)
    write("inputs.csv", ["situation", "design", "input", "best", "middle", "worst"], inputs)
    write("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), ledger)
    for r in results: print(*r)
    for r in clim + steps: print(*r)
    for r in tree:
        if r[0] in ("nigeria",): print(*r)

if __name__ == "__main__":
    main()
