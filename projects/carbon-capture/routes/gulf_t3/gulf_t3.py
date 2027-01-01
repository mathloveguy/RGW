#!/usr/bin/env python3
"""Air-capture designs for the Permian Basin and the Texas-Louisiana coast against a 3 % target.
AI desk model; nothing measured; no expert review. Standard library, deterministic (seed 20261231).
2025 USD per net tonne, capital at 7.5 % a year, no credits or revenue.
Tags: S source opened, D derived, A assumed or judged, N sibling note, U unverified."""
import csv, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
SEED, N = 20261231, 200_000
IDC = 1.0556 ** 1.5 - 1
SFF = 0.0556 / (1.0556 ** 25 - 1)
CAPF = (1 + IDC) * (0.075 + 0.10 * SFF)   # yearly charge per $ installed (machines_e20, passive_e20)
RATIO = 0.03

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)

def sig(x, n=3):
    if x is None:
        return ""
    if x == math.inf:
        return "no removal"
    if x == 0:
        return "0"
    v = round(x, n - 1 - int(math.floor(math.log10(abs(x)))))
    return str(int(v)) if v == int(v) else repr(v)

# ---------------------------------------------------------------- 1. current cost: STRATOS as designed
CAP, GROSS, NET = 1.8e9, 450_000, 405_000        # $ (S energyintel), t/y at 0.9 use and 0.9 net (N machines_e20)
def c0_tree(om, gas_p, mwh, power_p, chain, mrv):
    return {"capital charge": CAP * CAPF / NET, "upkeep, labor, tax": CAP * om / NET,
            "natural gas": 5.25 * 1.3 * gas_p * GROSS / NET, "electricity": mwh * power_p * GROSS / NET,
            "transport and storage": chain * GROSS / NET, "monitoring and registry": mrv}
TREE_LO = c0_tree(0.025, 3.0, 0.194, 35, 12, 2)
TREE_HI = c0_tree(0.055, 4.0, 0.40, 90, 35, 4)
C0_LO, C0_HI = sum(TREE_LO.values()), sum(TREE_HI.values())
C0_PERM_MID = (C0_LO + C0_HI) / 2
C0_GULF_MID = C0_PERM_MID                         # check: as designed, like the Permian (was 753, a first plant at 70 % use)
T = RATIO * C0_LO
# what each line may cost at 3 % (allocation, A)
ALLOC = {"capital charge": 0.22, "upkeep, labor, tax": 0.09, "natural gas": 0.18, "electricity": 0.09,
         "transport and storage": 0.35, "monitoring and registry": 0.07}
assert abs(sum(ALLOC.values()) - 1) < 1e-9

# ---------------------------------------------------------------- 2. designs (low, mode, high)
pt = lambda x: (x, x, x)
def tri(p, v):
    lo, m, hi = v
    if hi <= lo:
        return lo
    f = (m - lo) / (hi - lo)
    return lo + math.sqrt(p * (hi - lo) * (m - lo)) if p < f else hi - math.sqrt((1 - p) * (hi - lo) * (hi - m))

# Kc contactor/spreading, Kr other plant, Kx compressor: installed $ per t/y. el kWh/t, gas GJ/t, heat GJ/t.
# cons, wat $ per gross t. put $ per t STORED (compression power and upkeep, pipeline, wells). mrv $ per net t.
SCALE = (0.62, 0.75, 0.90)                        # Kr, Kx multiplier, 5 Mt site against 1 Mt (A)
HUB = (5, 10, 17)                                 # N replication/ancillary, hub_e20; A
MRVH = (1.0, 2.0, 4.4)                            # N ancillary, shared 5 Mt site (A)
KX = (90, 153, 199)                               # N passive_e20 / reconcile_machine; low A
WAHA = (1.0, 2.7, 4.0)                            # $/GJ. U: 2025 Waha $1.15, 2021-25 $2.88 per MMBtu (search summary of Reuters reports)
HH = (2.5, 3.5, 5.0)                              # $/GJ Gulf coast (N machines_e20 3.5; ends A)

def D(name, sit, mt, Kc, Kr, Kx, el, gas, heat, heat_p, cons, wat, put, mrv, gas_p, sc, f0, dead1, basis):
    return dict(name=name, sit=sit, mt=mt, Kc=Kc, Kr=Kr, Kx=Kx, el=el, gas=gas, heat=heat, heat_p=heat_p, cons=cons,
                wat=wat, put=put, mrv=mrv, gas_p=gas_p, sc=sc, f0=f0, dead1=dead1, basis=basis)

Z = pt(0)
DES = {
 "PH": D("5 Mt hydroxide and gas-kiln complex, shared wells", "Permian", 5, pt(375), pt(838), KX, pt(190), pt(5.25), Z, Z, Z, pt(0), HUB, MRVH, WAHA, SCALE, 0.06, 0.15,
         "reference lines of passive_e20 (N); water from treated produced water inside upkeep (A)"),
 "PL": D("5 Mt open-ground lime layers, one kiln, shared wells", "Permian", 5, (250, 800, 1700), (560, 1020, 1500), KX, (150, 330, 500), (6.1, 7.1, 9.0), Z, Z, (18, 33, 60), (3, 8, 20), HUB, MRVH, WAHA, SCALE, 0.08, 0.50,
         "passive_e20 lime (N); water doubled for dry air (A)"),
 "PM": D("5 Mt passive moisture swing, dry air, shared wells", "Permian", 5, (80, 800, 1660), (150, 300, 600), KX, (350, 420, 490), (0.5, 1.5, 4.0), Z, Z, (5.5, 40, 119), (1, 8, 26), HUB, MRVH, WAHA, SCALE, 0.06, 0.65,
         "passive_e20 msw (N)"),
 "GH": D("5 Mt hydroxide and gas-kiln complex, coastal hub", "Gulf Coast", 5, pt(375), pt(838), KX, pt(190), pt(5.25), Z, Z, Z, pt(0), HUB, MRVH, HH, SCALE, 0.06, 0.15,
         "as PH; humid air needs little water"),
 "GL": D("5 Mt lime in roofed racks, humid air, one kiln", "Gulf Coast", 5, (300, 850, 1800), (560, 1020, 1500), KX, (150, 330, 500), (6.1, 7.1, 9.0), Z, Z, (18, 33, 60), (0, 1, 3), HUB, MRVH, HH, SCALE, 0.08, 0.50,
         "passive_e20 lime (N); roof added to capital, humidity saves water (A)"),
 "GA": D("1 Mt solid amine on refinery waste heat, shared hub", "Gulf Coast", 1, (330, 600, 1100), (160, 290, 600), KX, (200, 350, 700), Z, (7, 10, 15), (0.5, 2.0, 4.0), (20, 60, 120), pt(0), HUB, (1.9, 2.7, 4.4), HH, pt(1), 0.05, 0.50,
         "reconcile_amine capital about 490-890 and sorbent (N), recast; heat price includes recovery exchangers and piping (A)"),
 "GT": D("hydroxide in existing cooling towers, small kiln", "Gulf Coast", 0.2, (80, 200, 450), (838, 1300, 1900), (199, 300, 450), (115, 140, 190), pt(5.25), Z, Z, (5, 25, 80), (0, 3, 10), (11.6, 30, 60), (2, 4, 9), HH, pt(1), 0.06, 0.60,
         "passive_e20 tower (N)"),
}
MATURE = dict(mc=(0.748, 1.0, 1.66), om=(0.028, 0.0365, 0.050), em=(0.95, 1.0, 1.2), p=(20, 35, 60), c=(0.01, 0.04, 0.12), delay=pt(0), u=(0.80, 0.90, 0.92))
FIRST = dict(mc=(1700 / 1412, 3200 / 1412, 4500 / 1412), om=(0.025, 0.04, 0.055), em=(1.0, 1.3, 2.0), p=(35, 67, 90), c=(0.02, 0.05, 0.15), delay=(0, 1, 2.5), u=(0.35, 0.70, 0.90))
TECH = ("Kc", "Kr", "Kx", "el", "gas", "heat", "heat_p", "cons", "wat", "put", "mrv", "gas_p", "sc")
LINES = ("capital charge", "failed plants' capital", "upkeep, labor, tax", "natural gas", "waste heat", "electricity",
         "sorbent and chemicals", "water", "transport and storage", "monitoring and registry")

def plant(a, d, dead=False, spent=1.0):
    """Yearly cost by line and net t, per t/y of nameplate."""
    K = d["Kc"] + (d["Kr"] + d["Kx"]) * d["sc"]
    capital = CAPF * d["mc"] * (1 + 0.0556 * d["delay"]) * K
    if dead:
        return [0, spent * capital, 0, 0, 0, 0, 0, 0, 0, 0], 0.0
    u, em = d["u"], d["em"]
    mwh = d["el"] * em / 1000
    stored = 1 + d["gas"] * em * 0.056 * 0.95     # air CO2 plus captured kiln CO2, per gross t
    net = max(u * (1 - a["f0"] * em - (mwh + (0.10 if d["gas"] else 0.0)) * d["c"]), 0.0)
    return [capital, 0, d["om"] * d["mc"] * K, u * d["gas"] * em * d["gas_p"], u * d["heat"] * em * d["heat_p"],
            u * mwh * d["p"], u * d["cons"], u * d["wat"], u * d["put"] * stored, net * d["mrv"]], net

def fixed(a, which):
    i = 0 if which == "floor" else 1
    d = {k: a[k][i] for k in TECH}
    d.update({k: v[i] for k, v in MATURE.items()})
    d["u"] = MATURE["u"][2] if which == "floor" else MATURE["u"][1]
    return d

def point(a, d):
    L, n = plant(a, d)
    return sum(L) / n, [x / n for x in L]

def simulate(key, first, over=None):
    a = dict(DES[key], **(over or {}))
    rng = random.Random(SEED)
    base = FIRST if first else MATURE
    pdead = a["dead1"] if first else 0.02
    A1, tot, nets, cs = math.sqrt(0.5), [0.0] * len(LINES), 0.0, []
    Phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
    for _ in range(N):
        z = rng.gauss(0, 1)
        corr = lambda s=1: Phi(s * A1 * z + A1 * rng.gauss(0, 1))
        d = {k: tri(corr(), base[k]) for k in ("mc", "em", "delay")}
        d["u"] = tri(corr(-1), base["u"])
        for k in ("om", "p", "c"):
            d[k] = tri(rng.random(), base[k])
        for k in TECH:
            d[k] = tri(rng.random(), a[k])
        dead = rng.random() < pdead
        L, n = plant(a, d, dead, tri(rng.random(), (0.5, 1.0, 1.0001)))
        for j, v in enumerate(L):
            tot[j] += v
        nets += n
        cs.append(sum(L) / n if n > 0 else math.inf)
    cs.sort()
    return dict(e=sum(tot) / nets, lines=[x / nets for x in tot], p10=cs[N // 10], med=cs[N // 2], p90=cs[9 * N // 10],
                hit=sum(1 for c in cs if c <= T) / N)

RES = {}
for k, a in DES.items():
    fl, fll = point(a, fixed(a, "floor"))
    wk, wkl = point(a, fixed(a, "central"))
    RES[k] = dict(floor=fl, floor_l=fll, works=wk, works_l=wkl, nth=simulate(k, False), first=simulate(k, True))

def c0(sit):
    return (C0_LO, C0_PERM_MID if sit == "Permian" else C0_GULF_MID)

BASIS = {"Permian": "documented plant: STRATOS as designed", "Gulf Coast": "study model: STRATOS design moved to the coast; no built large plant"}
PLACE = {"Permian": "Ector County, Texas", "Gulf Coast": "Texas-Louisiana coast (e.g. Calcasieu Parish)"}
LIMIT = {"PH": "plant and compressor capital; kiln gas", "PL": "kiln and ground capital; upkeep", "PM": "sorbent frames and release plant; resin",
         "GH": "plant and compressor capital; kiln gas", "GL": "racks and kiln capital; upkeep", "GA": "sorbent and box capital; sorbent life",
         "GT": "small kiln and compressor capital"}

# second-session check: how many doublings the mature capital needs, and the first plants
BUILT = CAP / 500_000
K_PH = DES["PH"]["Kc"][1] + (DES["PH"]["Kr"][1] + DES["PH"]["Kx"][1]) * DES["PH"]["sc"][1]
doubl = lambda k, lr, start: math.log(k / start) / math.log(1 - lr)
MAT = "paper case, mature, if learning succeeds (PH/GH capital: %.0f-%.0f doublings from STRATOS at 8 %% each)" % (doubl(1366, 0.08, BUILT), doubl(K_PH, 0.08, BUILT))
MT0 = 0.55                                        # Mt/y nameplate at the start (N buydown_e20)
mat = [[what, k_, lr, sig(doubl(k_, lr, st)), sig(MT0 * 2 ** doubl(k_, lr, st)), sig(MT0 * (2 ** doubl(k_, lr, st) - 1) / 0.5)]
       for what, k_, st in (("PH capital, from STRATOS as built (3,600)", round(K_PH), BUILT), ("PH capital, from the first-plant mode (3,200)", round(K_PH), 3200.0),
                            ("PH capital without the 5 Mt site discount, from STRATOS", 375 + 838 + 153, BUILT))
       for lr in (0.05, 0.08, 0.10, 0.15)]
write("maturity.csv", ["case", "capital_usd_per_t_y", "learning_per_doubling", "doublings", "capacity_mt_per_yr", "plants_of_500kt"], mat)
ONE = dict(sc=pt(1.0), put=(8, 12, 20), mrv=(1.9, 2.7, 4.4))      # one plant of ordinary size, no site discount (A)
FIRSTS = {}
for k in ("PH", "GH"):
    a = DES[k]
    b = dict(fixed(a, "central"), sc=1.0, put=12, mrv=2.7, p=FIRST["p"][1], c=FIRST["c"][1], om=FIRST["om"][1])
    fl1 = dict(fixed(a, "floor"), sc=1.0, put=8, mrv=1.9, **{t: FIRST[t][0] for t in ("mc", "om", "em", "p", "c")})
    FIRSTS[k] = dict(floor=point(a, fl1)[0], works=point(a, dict(b, mc=FIRST["mc"][1]))[0],
                     works_built=point(a, dict(b, mc=BUILT / (375 + 838 + 153)))[0], exp=simulate(k, True, ONE)["e"])
# the baseline read three ways (Ector County)
gas_l = lambda price, em: 5.25 * em * price * GROSS / NET
base = [["this note, low to high", sig(C0_LO), sig(C0_PERM_MID), sig(C0_HI)],
        ["machines_e20 (same tonnes and capital, no dismantling charge; its high end also has gas $4.2 and monitoring $6)",
         sig(C0_LO - CAP * (CAPF - 0.075 * (1 + IDC)) / NET), "", sig(C0_HI - CAP * (CAPF - 0.075 * (1 + IDC)) / NET)],
        ["design energy (no 30 % overrun), Waha gas 1.0 / 2.7 / 4.0", sig(C0_LO - TREE_LO["natural gas"] + gas_l(1.0, 1)),
         sig(C0_PERM_MID - (TREE_LO["natural gas"] + TREE_HI["natural gas"]) / 2 + gas_l(2.7, 1)), sig(C0_HI - TREE_HI["natural gas"] + gas_l(4.0, 1))],
        ["this note at 100 % of nameplate instead of 90 %", sig(C0_LO - 0.1 * (TREE_LO["capital charge"] + TREE_LO["upkeep, labor, tax"])),
         "", sig(C0_HI - 0.1 * (TREE_HI["capital charge"] + TREE_HI["upkeep, labor, tax"]))],
        ["capital 20 % lower / higher", sig(C0_LO - 0.2 * (TREE_LO["capital charge"] + TREE_LO["upkeep, labor, tax"])), "",
         sig(C0_HI + 0.2 * (TREE_HI["capital charge"] + TREE_HI["upkeep, labor, tax"]))],
        ["design inputs of PH with STRATOS capital, one plant", "", sig(FIRSTS["PH"]["works_built"]), ""]]
write("baseline_check.csv", ["reading", "low", "middle", "high"], base)

rows = []
for k, a in DES.items():
    r = RES[k]
    lo, mid = c0(a["sit"])
    e = r["nth"]["e"]
    rows.append([a["sit"], PLACE[a["sit"]], "A", sig(mid), sig(lo), BASIS[a["sit"]], sig(RATIO * lo), k + ": " + a["name"],
                 MAT, sig(r["floor"]), sig(r["works"]), sig(e), sig(r["floor"] / lo), sig(r["works"] / lo),
                 sig(e / lo), "yes" if r["works"] <= RATIO * lo else "no", "yes" if e <= RATIO * lo else "no", LIMIT[k]])
for k, f in FIRSTS.items():
    lo, mid = c0(DES[k]["sit"])
    rows.append([DES[k]["sit"], PLACE[DES[k]["sit"]], "A", sig(mid), sig(lo), BASIS[DES[k]["sit"]], sig(RATIO * lo), k + ": hydroxide and gas-kiln plant, single plant without site discount",
                 "paper case, first plant", sig(f["floor"]), sig(f["works"]), sig(f["exp"]), sig(f["floor"] / lo), sig(f["works"] / lo), sig(f["exp"] / lo), "no", "no", LIMIT[k]])
write("ratios.csv", "situation,place,class,current_cost_usd_per_net_t,current_cost_low,current_cost_basis,target_usd_per_net_t,design,maturity,floor,if_it_works,expected,ratio_floor,ratio_works,ratio_expected,meets_if_it_works,meets_expected,main_limit".split(","), rows)

write("results.csv", ["design", "situation", "floor", "if_it_works", "expected_nth", "nth_p10", "nth_median", "nth_p90", "expected_first_plant",
                      "first_p10", "first_p90", "share_of_draws_at_target_nth"],
      [[k, DES[k]["sit"], sig(r["floor"]), sig(r["works"]), sig(r["nth"]["e"]), sig(r["nth"]["p10"]), sig(r["nth"]["med"]), sig(r["nth"]["p90"]),
        sig(r["first"]["e"]), sig(r["first"]["p10"]), sig(r["first"]["p90"]), sig(r["nth"]["hit"])] for k, r in RES.items()])

write("lines.csv", ["design", "case"] + list(LINES),
      [[k, case] + [sig(x) for x in v] for k, r in RES.items()
       for case, v in (("floor", r["floor_l"]), ("if it works", r["works_l"]), ("expected nth", r["nth"]["lines"]), ("expected first", r["first"]["lines"]))])

# ---------------------------------------------------------------- 3. cost tree, current and target
def grouped(line):
    g = dict(zip(LINES, line))
    return {"capital charge": g["capital charge"] + g["failed plants' capital"], "upkeep, labor, tax": g["upkeep, labor, tax"],
            "natural gas": g["natural gas"] + g["waste heat"], "electricity": g["electricity"],
            "transport and storage": g["transport and storage"],
            "monitoring and registry": g["monitoring and registry"]}
WHY = {"capital charge": "engineering (equipment price)", "upkeep, labor, tax": "engineering (scales with capital)",
       "natural gas": "physics (4.05 GJ/t to calcine) times a commodity price", "electricity": "physics (compression, fans) times a price",
       "transport and storage": "commodity service; today's engineering", "monitoring and registry": "rules and today's practice"}
gp, gg = grouped(RES["PH"]["works_l"]), grouped(RES["GH"]["works_l"])
fp = grouped(RES["PH"]["floor_l"])
write("cost_tree.csv", ["line", "C0_as_designed_low", "C0_high", "may_cost_at_3pct", "PH_floor", "PH_if_it_works", "GH_if_it_works", "why_not_lower"],
      [[l, sig(TREE_LO[l]), sig(TREE_HI[l]), sig(ALLOC[l] * T), sig(fp[l]), sig(gp[l]), sig(gg[l]), WHY[l]] for l in ALLOC]
      + [["total", sig(C0_LO), sig(C0_HI), sig(T), sig(RES["PH"]["floor"]), sig(RES["PH"]["works"]), sig(RES["GH"]["works"]), ""]])

# ---------------------------------------------------------------- 4. what 3 % would need
budget = []
for k, a in DES.items():
    d = fixed(a, "floor")
    zero = dict(d, Kc=0, Kr=0, Kx=0)
    c_zero, _ = point(a, zero)
    _, n = plant(a, d)
    # installed capital per t/y that still meets the target, every other input at floor, central upkeep
    room = (T - c_zero) * n / (CAPF + 0.0365)
    have = d["mc"] * (d["Kc"] + (d["Kr"] + d["Kx"]) * d["sc"])
    budget.append([k, sig(c_zero), sig(max(room, 0)), sig(have), sig(a["Kc"][1] + (a["Kr"][1] + a["Kx"][1]) * a["sc"][1]),
                   sig(max((T - point(a, dict(zero, gas_p=0.0))[0]) * n / (CAPF + 0.0365), 0))])
write("budget.csv", ["design", "floor_with_zero_capital_and_upkeep", "capital_allowed_at_3pct_usd_per_t_y", "capital_in_floor_case", "capital_if_it_works", "capital_allowed_if_kiln_gas_free"], budget)

# cumulative changes to the central Permian hydroxide complex
steps, d = [], fixed(DES["PH"], "central")
steps.append(["0. if it works, as designed", sig(point(DES["PH"], d)[0])])
for label, change in (
        ("1. installed capital at a tenth (all blocks)", dict(Kc=37.5, Kr=83.8, Kx=15.3)),
        ("2. upkeep 2 % of that capital a year", dict(om=0.02)),
        ("3. gas at $1/GJ and kiln at 4.5 GJ/t", dict(gas_p=1.0, gas=4.5)),
        ("4. power $20/MWh, transport and storage $5/t stored, monitoring $1", dict(p=20, put=5, mrv=1.0))):
    d.update(change)
    steps.append([label, sig(point(DES["PH"], d)[0])])
write("changes.csv", ["cumulative change", "usd_per_net_t"], steps)

# sensitivities on the best design of each situation, if it works
sens = []
for k in ("PH", "GH"):
    a = DES[k]
    one = dict(fixed(a, "central"), sc=1.0, put=12, mrv=2.7)
    sens.append([k, "one 1 Mt plant instead of a 5 Mt site", sig(point(a, one)[0])])
    for inp, val in (("gas_p", 0.0), ("p", 0.0), ("put", 0.0), ("mc", 0.748)):
        sens.append([k, inp + " = " + str(val), sig(point(a, dict(fixed(a, "central"), **{inp: val}))[0])])
sens.append(["GA", "waste heat free", sig(point(DES["GA"], dict(fixed(DES["GA"], "central"), heat_p=0.0))[0])])
sens.append(["GA", "waste heat needed, MW thermal, continuous", sig(1e6 * 0.9 * 10 / 3.15576e7 * 1000)])
for k in ("PH", "GH"):
    a, d = DES[k], fixed(DES[k], "central")
    built = d["Kc"] + (d["Kr"] + d["Kx"]) * d["sc"]
    sens.append([k, "installed capital $ per t/y, if it works", sig(built)])
    sens.append([k, "capital as STRATOS ($3,600 per t/y of nameplate)", sig(point(a, dict(d, mc=CAP / 500_000 / built))[0])])
write("sensitivity.csv", ["design", "test", "value"], sens)

inputs = []
for k, a in DES.items():
    for t in TECH:
        inputs.append([k, t, a[t][0], a[t][1], a[t][2], a["basis"]])
for nm, s in (("nth", MATURE), ("first", FIRST)):
    for t, v in s.items():
        inputs.append([nm, t, sig(v[0]), sig(v[1]), sig(v[2]), "as passive_e20 shared inputs (N); first-plant carbon 0.02/0.05/0.15: clean power contract"])
write("inputs.csv", ["design", "input", "low", "mode", "high", "basis"], inputs)

# ---------------------------------------------------------------- 5. ledger
cols = ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor", "net_cost_usd_per_net_t",
        "lowest_credible_usd_per_net_t", "durability_class", "scale_mt_per_yr_at_that_cost", "items_included", "items_missing",
        "binding_constraint", "source_keys", "tag"]
INC = "capital, upkeep, energy, sorbent, water, compression, transport, storage, monitoring, net factor"
led = []
def row(route, var, val, best, mt, missing, limit, keys, tag):
    led.append([route, var, "model", 2025, "", "", sig(val), best, "A", sig(mt), INC,
                ("PAPER CASE: " if val <= 100 else "") + missing, limit, keys, tag])
for k, a in DES.items():
    r = RES[k]
    route = "dac_" + a["sit"].lower().replace(" ", "_")
    for var, val in (("expected (E20), nth plant", r["nth"]["e"]), ("expected (E20), first plant", r["first"]["e"]),
                     ("floor (T3)", r["floor"]), ("if it works (T3)", r["works"])):
        row(route, var + ": " + a["name"], val, sig(r["floor"]), a["mt"], "site, permits, engineering design, any operation", LIMIT[k],
            "passive_e20;reconcile_amine;ancillary", "D,N,A")
row("dac_permian", "current cost (T3): STRATOS as designed", C0_LO, "", 0.405, "audited capital scope; no tonne reported stored",
    "installed capital", "stratos_capex;ogj_stratos;machines_e20", "S,D,A")
write("ledger.csv", cols, led)

print(mat); print(FIRSTS); print(base)
print("C0", C0_LO, C0_HI, "T", T)
for k, r in RES.items():
    print(k, sig(r["floor"]), sig(r["works"]), sig(r["nth"]["e"]), sig(r["first"]["e"]))
for b in budget:
    print(b)
print(steps)
print(sens)
for l in ALLOC:
    print(l, sig(TREE_LO[l]), sig(ALLOC[l] * T), sig(fp[l]), sig(gp[l]), sig(gg[l]))
