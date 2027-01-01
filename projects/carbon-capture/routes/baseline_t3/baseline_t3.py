#!/usr/bin/env python3
"""Current cost C0 of capturing CO2 from ordinary air and storing it 1,000 years or more, by situation.
Baseline only: no new design. Standard library, deterministic (seed 20261231), no network.
Writes plants.csv, situations.csv, trees.csv, inputs.csv, orderable.csv, uncertainty.csv, reconcile.csv,
sources.csv and ledger.csv in this folder. Reads one sibling file: ../calib_e20/rebuild.csv.
2025 USD per NET tonne, capital charged at 7.5 % a year, no credits or revenue.
RULES FIXED BEFORE THE FIRST RUN
 1. AS DESIGNED everywhere: the plant reaches its designed output; no failures, no shortfall (the lower, harder baseline).
 2. Where a finished or largely built plant has a documented cost and size, C0 is that plant.
 3. Elsewhere C0 is the cheaper of two plants that could be ordered today, adapted to the place:
    H = STRATOS copy (hydroxide, gas kiln, 500,000 t/y), S = Orca/Mammoth-type solid sorbent (36,000 t/y unless stated).
    H is offered only where pipeline gas is the natural fuel.
 4. low / middle / high = 10th percentile / median / 90th percentile of 200,000 draws of triangular inputs.
Tags: S source opened, N sibling note, D derived, A assumed or judged, U search excerpt or recalled."""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
SEED, N = 20261231, 200_000
M = 20_000                              # draws for the what-if rows (medians steady to about 0.5 %)
SFF = 0.0556 / (1.0556 ** 25 - 1)
IDC = 1.0556 ** 1.5 - 1                 # three-year build [N machines_e20]
DEFL21 = 128.893 / 110.159              # 2021 -> 2025 [N basis/indices.csv]
DEFL19 = 128.893 / 103.979              # 2019 -> 2025 [N]
GBP, CAD, KRW = 1.32, 0.715, 1421.0     # USD per GBP, USD per CAD, KRW per USD, 2025 averages [A, A, N korea]

def charge(crf=0.075):
    return (1 + IDC) * (crf + 0.10 * SFF)   # yearly charge per $ of built cost, with construction interest and dismantling

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

def sig(x, n=3):
    if x is None or x == "": return ""
    if isinstance(x, str): return x
    if x == 0: return "0"
    d = n - 1 - int(math.floor(math.log10(abs(x))))
    v = round(x, d)
    return str(int(v)) if v == int(v) else repr(v)

def tri(p, lo, mode, hi):
    if hi == lo: return lo
    f = (mode - lo) / (hi - lo)
    return lo + math.sqrt(p * (hi - lo) * (mode - lo)) if p < f else hi - math.sqrt((1 - p) * (hi - lo) * (hi - mode))

# ---------------------------------------------------------------- common inputs (low, mode, high, tag, basis)
H0 = {
 "K": (2900, 3600, 4300, "S,A", "STRATOS estimated construction cost $1.8bn / 500,000 t/y (S energyintel) +/-20 %; wells in or out not stated"),
 "loc": (1.0, 1.0, 1.0, "A", "building-cost factor of the place"),
 "u": (0.85, 0.90, 1.00, "S,A", "designed yearly output / nameplate; 'up to' 500,000 t (S ogj)"),
 "cf": (1.0, 1.0, 1.0, "S,A", "capture relative to the Permian: solvent plants lose output in the cold (S Brooks 2024: Wyoming-latitude site 0.28 Mt, US mean 0.76, Florida 1.07 from one 1 Mt design)"),
 "om": (0.02, 0.03, 0.04, "N,A", "upkeep, tax, insurance, share of built cost a year; with staff this matches the study's 4 %"),
 "staff": (60, 90, 140, "A", "people on site; no headcount published"),
 "wage": (100e3, 130e3, 160e3, "A", "loaded $ per person-year"),
 "gas": (3.0, 3.8, 5.5, "N,A", "$/GJ"), "power": (45, 65, 85, "N,A", "$/MWh delivered"),
 "carbon": (0.02, 0.10, 0.37, "N", "t CO2/MWh of bought power"),
 "chem": (0, 8, 32, "N", "make-up chemicals $/t"),
 "store": (12, 24, 35, "N", "compression, pipe, wells $/t, on-site saline rock at 500,000 t/y"),
 "mrv": (2.0, 3.5, 7.0, "N", "monitoring and registry $/net t"),
 "water": (1, 4, 10, "A", "$/t: dry air evaporates several t of water per t CO2"),
 "size": 500_000}
S0 = {
 "K": (2800, 3300, 5500, "S,D,A", "Orca $10-15m in 2021 dollars for 4,000 t/y = 2,900-4,400 in 2025 dollars (S bloomberglinea); Mammoth 10-20 % less per tonne (S canary, excerpt), 'low triple-digit millions' / 36,000 t"),
 "loc": (1.0, 1.0, 1.0, "A", "building-cost factor of the place"),
 "u": (0.70, 0.85, 0.95, "S,A", "designed yearly output / nameplate: availability alone 5-15 % below nameplate (S Climeworks waterfall); Mammoth's full-build net implies less"),
 "cf": (1.0, 1.0, 1.0, "S,A", "capture relative to three-site mean of one design: California 0.94, Louisiana 1.01, Wyoming 1.06 (D on S NETL/Climeworks 2023)"),
 "nf": (0.78, 0.86, 0.92, "S,A", "net / gross before energy carbon: losses 1-10 %, grey emissions 10-15 % (S waterfall); Orca measured 0.66 in winter 2023-24 (S Puro audit)"),
 "om": (0.02, 0.03, 0.04, "N,A", "upkeep, tax, insurance, share of built cost a year"),
 "staff": (15, 25, 45, "A", "people on site; Heirloom promised 81 jobs for 17,000 t/y (S)"),
 "wage": (80e3, 100e3, 130e3, "A", "loaded $ per person-year"),
 "el": (0.40, 0.65, 0.90, "U,A", "MWh electricity per gross t, design (0.65 excerpt; 0.40 company projection)"),
 "heat": (1.6, 2.0, 3.0, "U,A", "MWh heat near 100 C per gross t, design; Mammoth's reported total is 5-6 MWh (S heimildin)"),
 "power": (45, 65, 85, "N,A", "$/MWh delivered"), "ph": (15, 25, 35, "A", "$/MWh heat; a heat pump makes heat at power price / 2.5"),
 "carbon": (0.02, 0.05, 0.15, "A", "t CO2/MWh of bought power, low-carbon supply chosen"),
 "kg": (3, 5, 10, "N,A", "sorbent use kg/t: 3-7.5 developer data, up to 14 published (N reconcile_amine)"),
 "price": (15, 27, 50, "N", "sorbent $/kg, 2019 dollars"),
 "store": (25, 60, 100, "N", "compression to storage $/t at 36,000-100,000 t/y"),
 "mrv": (3, 6, 12, "N", "monitoring and registry $/net t"),
 "size": 36_000}

def mk(base, **k):
    d = dict(base)
    for a, v in k.items():
        d[a] = v
    return d

LINES = ["capital: air contactor", "capital: regeneration", "capital: rest of plant", "upkeep, tax, insurance", "labour", "overhead",
         "gas", "electricity", "heat", "sorbent, chemicals, rock", "water", "transport and storage", "monitoring and registry"]
SPLIT_H = (0.31, 0.53, 0.16)   # contactor 28.6, kiln loop 49.5, other 14.4 [N reconcile_machine bridge]
SPLIT_S = (0.74, 0.0, 0.26)    # contactor, chamber, fans, vacuum 48.3; balance of plant 17.0 [N reconcile_amine bridge]

def hyd(d, crf=0.075):
    cap = d["K"] * d["loc"]
    g = d["u"] * d["cf"]
    lab = d["staff"] * d["wage"] / d["size"]
    nf = 1 - 0.06 - 0.294 * d["carbon"]                 # 0.06 gas supply leakage and materials [N machines_e20]
    net = g * nf
    c = cap * charge(crf)
    return dict(zip(LINES, [c * SPLIT_H[0], c * SPLIT_H[1], c * SPLIT_H[2], d["om"] * cap, lab, 0.25 * lab,
                            g * 5.25 * d["gas"], g * 0.194 * d["power"], 0.0, g * d["chem"], g * d["water"], g * d["store"], net * d["mrv"]])), net

def sor(d, crf=0.075):
    cap = d["K"] * d["loc"]
    g = d["u"] * d["cf"]
    lab = d["staff"] * d["wage"] / d["size"]
    nf = d["nf"] - (d["el"]) * d["carbon"]
    net = g * nf if "net_share" not in d else d["net_share"]
    if "net_share" in d: g = net / nf
    c = cap * charge(crf)
    pr = d["price"] * DEFL19
    stock = 2.37 * pr * crf                              # interest on the sorbent charge [N machines_e20]
    return dict(zip(LINES, [c * SPLIT_S[0], c * SPLIT_S[1], c * SPLIT_S[2], d["om"] * cap, lab, 0.25 * lab,
                            0.0, g * d["el"] * d["power"], g * d["heat"] * d["ph"], g * d["kg"] * pr + stock, 0.0, g * d["store"], net * d["mrv"]])), net

def sea(d, crf=0.075):       # seawater electrolysis, lines per t nameplate
    lab = d["staff"] * d["wage"] / d["size"]
    nf = 0.95 - d["el"] * d["carbon"]
    net = d["u"] * nf
    c = d["K"] * (charge(crf))
    return dict(zip(LINES, [0.0, c * 0.6, c * 0.4, d["om"] * d["K"], lab, 0.25 * lab, 0.0, d["u"] * d["el"] * d["power"], 0.0,
                            d["u"] * (d["cells"] + d["rock"]), 0.0, 0.0, net * d["mrv"]])), net

def erw(d, crf=0.075):       # crushed rock on fields; lines per net t
    t = d["rock_per_net"]
    return dict(zip(LINES, [0.0, 0.0, 0.0, 0.0, d["people"], 0.2 * (t * (d["mine"] + d["haul"] + d["spread"]) + d["people"] + d["mrv"]), 0.0, 0.0, 0.0,
                            t * d["mine"], 0.0, t * (d["haul"] + d["spread"]), d["mrv"]])), 1.0

_MEMO = {}
def simulate(model, spec, n=N, crf=0.075, seed=SEED):
    key = (model.__name__, id(spec), n, crf)
    if n == N and key in _MEMO: return _MEMO[key]
    out = _simulate(model, spec, n, crf, seed)
    if n == N: _MEMO[key] = out   # specs live for the whole run, so id() is unique
    return out

def _simulate(model, spec, n, crf, seed):
    rng = random.Random(seed)
    keys = [k for k, v in spec.items() if isinstance(v, tuple)]
    fixed = {k: v for k, v in spec.items() if not isinstance(v, tuple)}
    tot, out, tn = [], dict.fromkeys(LINES, 0.0), 0.0
    for _ in range(n):
        d = dict(fixed)
        for k in keys:
            d[k] = tri(rng.random(), *spec[k][:3])
        li, net = model(d, crf)
        for k in LINES: out[k] += li[k]
        tn += net
        tot.append(sum(li.values()) / net)
    tot.sort()
    return dict(low=tot[int(.1 * n)], mid=tot[n // 2], high=tot[int(.9 * n)], lines={k: v / tn for k, v in out.items()}, mean=sum(out.values()) / tn)

# ---------------------------------------------------------------- the places
t = lambda a, b, c, tag, why: (a, b, c, tag, why)
GULF_H = mk(H0, cf=t(.95, 1.0, 1.1, "A", "warm humid air helps, but the kiln caps the output"), loc=t(.95, 1, 1.1, "A", ""), gas=t(3, 3.8, 5.5, "A", "Gulf coast gas"), power=t(50, 65, 85, "A", ""), water=t(0, 2, 5, "A", "humid air, rain"))
GULF_S = mk(S0, cf=t(.97, 1.01, 1.05, "D on S", "Louisiana 149,050 t against mean 147,800"), loc=t(.95, .98, 1.05, "S,A", "Louisiana capital 2 % below California (S)"), power=t(50, 65, 85, "A", ""), ph=t(20, 27, 35, "D", "heat pump"))
PERM_H = mk(H0, gas=t(1.0, 2.0, 3.5, "S,A", "Waha averaged $1.15/MMBtu in 2025, 2.88 over 2021-25, negative in early 2026 (U excerpt of Reuters); plus delivery"), power=t(45, 60, 80, "A", ""), water=t(2, 6, 12, "A", "dry air"))
PERM_S = mk(S0, cf=t(.90, .94, 1.0, "D on S", "as hot dry California"), power=t(45, 60, 80, "A", ""))
ORCA = mk(S0, K=t(10e6 * DEFL21 / 4000, 12.5e6 * DEFL21 / 4000, 15e6 * DEFL21 / 4000, "S", "Orca $10-15m with site and storage set-up, operator 2021; 4,000 t/y"), net_share=t(.62, .72, .75, "S,A", "design net 'up to 3,000 t' of 4,000 (S waterfall)"),
          power=t(30, 45, 60, "U,A", "large-user contract price about 30-43 before transmission (U Landsvirkjun)"), ph=t(5, 12, 20, "A", "geothermal heat beside the station"), carbon=t(.01, .02, .03, "A", "geothermal"),
          staff=t(4, 7, 12, "A", "a small plant beside a manned station"), wage=t(90e3, 115e3, 140e3, "A", ""), store=t(12, 22, 35, "S,A", "Carbfix chain about EUR 20/t at Hellisheidi (U excerpt of CORDIS), plus its share of pumping"), mrv=t(5, 12, 25, "N,A", "3,000 t/y"), size=4000)
MAMM = mk(ORCA, K=t(100e6 / 36000, 120e6 / 36000, 300e6 / 36000, "S,A", "'low triple-digit millions' (S canary); may cover only the 12 of 72 units built"), net_share=t(20 / 36, 21 / 36, 22 / 36, "S", "20,000-22,000 t net at full build"),
          staff=t(12, 20, 35, "A", ""), mrv=t(3, 6, 12, "N", ""), size=36_000)
ICE_S = mk(S0, power=ORCA["power"], ph=ORCA["ph"], carbon=ORCA["carbon"], wage=ORCA["wage"], store=ORCA["store"])
ALPHA = mk(S0, K=t(34.4e6 * CAD / 3000, 34.4e6 * CAD / 2250, 39.2e6 * CAD / 1500, "S,A", "provincial page: project value 34.4 m (S; 39.2 m in another copy, U), taken as CAD; 1,500 t/y in phase 1 (S), 3,000 t/y whole site (S)"),
           u=t(.75, .85, .95, "A", ""), staff=t(6, 9, 15, "A", ""), wage=t(75e3, 90e3, 110e3, "A", ""), el=t(1.0, 1.8, 3.0, "S,A", "partners' target 1 MWh/t 'at scale' (S); today more"), heat=0.0, ph=0.0,
           power=t(50, 75, 110, "U,A", "site solar and grid; 2025 pool price CAD 43.7 before wires (U)"), store=t(60, 100, 180, "S,A", "liquefied, trucked, injected 2 km deep (S); price judged"), mrv=t(10, 25, 50, "N,A", "1,000-3,000 t/y"), size=2250)
ALB_H = mk(H0, cf=t(.45, .6, .8, "D on S", "cold: solvent freezes near -2 C; see note on cf"), loc=t(1, 1.1, 1.25, "A", "winterizing"), gas=t(1.5, 2.2, 3.5, "A", ""), power=t(50, 70, 95, "A", ""), carbon=t(.02, .1, .4, "A", ""))
ALB_S = mk(S0, cf=t(1, 1.05, 1.1, "D on S", "as Wyoming"), loc=t(1, 1.1, 1.25, "A", ""), power=t(50, 70, 95, "A", ""), ph=t(20, 28, 38, "D", "heat pump"), store=t(40, 70, 110, "A", "own well or short haul at 36,000 t/y"))
WYO_H = mk(ALB_H, gas=t(2.0, 2.8, 4.0, "A", ""), loc=t(1, 1.05, 1.15, "A", ""), power=t(50, 65, 85, "A", ""))
WYO_S = mk(S0, size=100_000, cf=t(1, 1.06, 1.1, "D on S", "Wyoming 155,952 t against mean 147,800"), loc=t(1, 1.07, 1.15, "S", "Wyoming capital 5 % above California"), power=t(50, 65, 85, "A", ""), ph=t(2, 6, 12, "S,A", "gas-plant waste heat: developer puts energy and heat cost 72 % below California"), staff=t(30, 45, 75, "A", ""), store=t(18, 35, 60, "S,A", "depleted field under the site, under 5 miles (S)"))
KEN_S = mk(S0, cf=t(.85, .95, 1.05, "A", "mild all year, but thin air at 2,000 m"), loc=t(1, 1.1, 1.3, "A", "imported equipment"), power=t(60, 90, 150, "U,A", "industrial grid 100-200 (U); geothermal at source about 70 (U)"), ph=t(4, 10, 22, "A", "geothermal heat"), carbon=t(.04, .07, .12, "S,A", "grid 90-93 % renewable (S)"), staff=t(30, 60, 100, "A", "60 people today build and run it (S)"), wage=t(15e3, 25e3, 40e3, "A", ""), store=t(20, 50, 100, "A", "basalt, new wells; only test injection so far"))
OMA_H = mk(H0, cf=t(.95, 1.0, 1.1, "A", "hot"), loc=t(1, 1.05, 1.2, "A", ""), gas=t(2.5, 4, 7, "A", ""), power=t(35, 60, 100, "U,A", "solar with battery below 25 (U); firm supply more; business tariff 174 (U)"), carbon=t(.02, .1, .4, "A", ""), water=t(6, 15, 30, "A", "desalinated water in dry air"), store=t(20, 38, 70, "A", "peridotite: tests only, no commercial well"))
OMA_S = mk(S0, cf=t(.88, .94, 1.0, "D on S", "as hot dry California"), loc=t(1, 1.05, 1.2, "A", ""), power=t(35, 60, 100, "U,A", "as left"), ph=t(10, 22, 40, "A", "solar heat or heat pump"), wage=t(30e3, 50e3, 80e3, "A", ""), store=t(30, 65, 120, "A", "peridotite, small wells"))
MESA_S = mk(S0, size=100_000, cf=t(.9, .94, 1.0, "D on S", "California 138,391 t against mean 147,800"), power=t(65, 85, 120, "A", ""), ph=t(5, 15, 30, "S,A", "East Mesa geothermal station"), staff=t(30, 45, 75, "A", ""), wage=t(90e3, 120e3, 150e3, "A", "highest labour cost of the three sites (S)"),
            store=t(140, 175, 290, "S,A", "361 miles to Buttonwillow: truck 126-247, rail 154, small pipeline 275 $/net t (S) plus 15-25 for the well (N)"))
KOR_H = mk(H0, cf=t(.7, .85, 1, "D on S", "cold winter"), loc=t(.9, 1, 1.15, "A", ""), gas=t(10, 12, 16, "A", "liquefied gas"), power=t(110, 128, 140, "D on U", "industrial average 181-186 won/kWh in 2025-26"), carbon=t(.05, .15, .42, "A", ""), store=t(100, 150, 250, "N,A", "Donghae plan: capital alone about 130, range 87-216 (N korea), plus operation; not past its review"))
KOR_S = mk(S0, loc=t(.9, 1, 1.15, "A", ""), power=t(110, 128, 140, "D on U", ""), ph=t(40, 51, 60, "D", "heat pump"), carbon=t(.05, .15, .42, "A", ""), wage=t(60e3, 75e3, 95e3, "A", ""), store=t(120, 180, 290, "N,A", "share of Donghae plus liquefying and haulage"))
ORD_S = mk(S0, size=50_000, cf=t(1, 1.04, 1.1, "A", "cold and dry, as Wyoming"), loc=t(.45, .65, .9, "A", "Chinese building cost; no plant cost published"), power=t(25, 40, 60, "S,A", "power and heat from a green-hydrogen site (S digest); price judged"), ph=t(5, 15, 25, "A", ""), wage=t(20e3, 30e3, 45e3, "A", ""), price=t(8, 20, 40, "A", "Chinese sorbent"), store=t(15, 35, 70, "A", "saline rock nearby"))
TUAS = dict(K=t(4400, 5480, 6600, "S,A", "US$20m for 3,650 t/y (S) +/-20 %"), u=t(.8, .9, 1, "A", ""), om=t(.02, .03, .045, "A", ""), staff=t(6, 10, 18, "A", ""), wage=t(55e3, 75e3, 95e3, "A", ""), el=t(2.0, 2.3, 2.5, "U", "gross MWh/t without hydrogen credit (2.2 IEEE; 2.5 DOE target)"),
            power=t(120, 150, 190, "A", "no tariff read"), carbon=t(.03, .05, .1, "A", "clean power contract assumed; the real plant uses grid power"), cells=t(40, 80, 150, "A", "electrodes and membranes"), rock=t(25, 50, 100, "A", "rock to neutralize the acid stream"), mrv=t(10, 25, 50, "N,A", ""), size=3650)
MIDW = dict(rock_per_net=t(4.2, 15676.06 / 2362, 10, "S,A", "15,676 t basalt for 2,362 net certificates = 6.6 (S CarbonPlan); low = all of the rock's 0.3 t/t less deductions; the claimed rate is disputed"),
            mine=t(6, 12, 25, "A", "fine basalt at the quarry"), haul=t(12, 25, 40, "S,A", "35 $/t for 250 miles (U excerpt of NETL)"), spread=t(6, 9, 14, "S,A", "6 $/t spreading (U NETL) plus $50 an acre to farmers = 2.8 $/t (S trellis, D)"),
            people=t(20, 40, 80, "A", ""), mrv=t(35, 85, 160, "N", "sellers' median 75 at about 1,000 t/y (N calib_e20) plus registry"))
MATI = dict(rock_per_net=t(5, 9, 18, "D on U", "first year 4.0 t CO2/ha on about 60 t/ha = 15 t/t gross (U excerpt); later years assumed to add"), mine=t(2, 4, 8, "A", "quarry fines"), haul=t(4, 8, 15, "A", "short truck haul"), spread=t(1.5, 3, 6, "A", ""),
            people=t(10, 25, 60, "A", ""), mrv=t(35, 85, 160, "N", "as above"))

with open(os.path.join(HERE, "..", "calib_e20", "rebuild.csv"), newline="") as f:
    HAL = {(r["size"], r["reading"]): r for r in csv.DictReader(f) if r["project"] == "Halifax"}
hc = HAL[("contract size", "credited")]
fl = lambda r, k: float(r[k])
hal_lines = dict.fromkeys(LINES, 0.0)
hal_lines.update({"sorbent, chemicals, rock": fl(hc, "alkali"), "labour": fl(hc, "crew"), "upkeep, tax, insurance": fl(hc, "upkeep and site"), "overhead": fl(hc, "overhead") + fl(hc, "studies and permits"),
                  "monitoring and registry": fl(hc, "monitoring") + fl(hc, "registry and verifier"), "capital: rest of plant": fl(hc, "capital")})
HALRES = dict(low=fl(hc, "p10"), mid=fl(hc, "usd_per_net_t"), high=fl(hc, "p90"), lines=hal_lines, mean=sum(hal_lines.values()))

# key, name, place, climate, energy, storage, scale t/y, documented (model, spec) or None, H spec, S spec, basis
SIT = [
 ("permian", "Dry subtropics, cheap gas, saline rock on site", "Ector County, Texas", "warm, dry", "pipeline gas, often nearly free; grid, wind and solar", "three permitted saline wells on site", 500_000, (hyd, PERM_H), PERM_H, PERM_S, "documented plant: STRATOS (built, starting up), cost estimate of Nov 2026"),
 ("gulf", "Hot humid coast, gas and grid, saline rock", "Shreveport and Calcasieu, Louisiana", "hot, humid", "pipeline gas; grid", "coastal saline rock, no operating air-capture well", 500_000, None, GULF_H, GULF_S, "model: STRATOS copy moved; Heirloom's $475m plan not built"),
 ("iceland", "Cold humid, geothermal, basalt on site", "Hellisheidi, Iceland", "cold, humid, windy", "geothermal heat and power beside the station", "basalt on site, permitted", 4_000, (sor, ORCA), None, ICE_S, "documented plant: Orca (finished 2021), operator's cost"),
 ("alberta", "Cold dry plain, small multi-vendor site", "Innisfail, Alberta", "cold, dry", "site solar, grid", "truck to a saline well", 2_250, (sor, ALPHA), ALB_H, ALB_S, "documented site: Deep Sky Alpha (built 2025), provincial project value"),
 ("wyoming", "Cold dry plateau, waste heat, depleted field on site", "Painter gas plant, Wyoming", "cold, dry", "gas-plant waste heat; grid, wind", "depleted field under the site", 100_000, None, WYO_H, WYO_S, "model; climate and capital factors from a US engineering study of this site"),
 ("kenya", "Tropical highland, geothermal, basalt", "Gilgil and Naivasha, Kenya", "mild, thin air", "geothermal heat; 90 % renewable grid", "basalt, test injection only", 36_000, None, None, KEN_S, "model; the real pilot is about 1,000 t/y, no cost published"),
 ("oman", "Hot dry desert, solar, peridotite", "Mahdha and the Hajar, Oman", "hot, dry, dusty", "solar; gas", "peridotite, tests only", 500_000, None, OMA_H, OMA_S, "model; the only air-capture unit there (300 t/y) is reported paused"),
 ("east_mesa", "Hot dry, geothermal heat, storage far away", "East Mesa, California", "hot, dry", "geothermal heat and power", "saline rock 361 miles away", 100_000, None, None, MESA_S, "model; climate and transport figures from a US engineering study of this site"),
 ("korea", "Temperate, costly imported energy, offshore storage", "Ulsan and the Donghae field, Korea", "cold winter, humid summer", "industrial grid, liquefied gas", "offshore gas field, plan not approved", 500_000, None, KOR_H, KOR_S, "model; nothing exists and the store may never open"),
 ("ordos", "Cold dry, Chinese building cost, green-hydrogen site", "Ordos Basin, Inner Mongolia", "cold, dry", "low-carbon heat and power from a hydrogen site", "deep saline rock", 50_000, None, None, ORD_S, "model at the size of the plant reported running since May 2026; no cost or tonnes published"),
 ("tuas", "Tropical coast, electrolysis of desalination seawater", "Tuas, Singapore", "hot, humid", "grid (gas-fired); clean contract assumed", "dissolved and solid carbonate", 3_650, (sea, TUAS), None, None, "documented project: Equatic-1, US$20m and 3,650 t/y; no start-up report found"),
 ("halifax", "Cool coast, bought magnesia in an existing outfall", "Tufts Cove, Halifax, Nova Scotia", "cool, humid", "almost none", "bicarbonate in the sea", 23_000, "HAL", None, None, "documented project rebuilt at contract size (calib_e20)"),
 ("midwest", "Temperate cropland, basalt by truck, high wages", "Wisconsin and Michigan, USA", "cold winter, humid", "diesel", "bicarbonate to the sea, soil carbonate", 2_362, (erw, MIDW), None, None, "documented rock and certificates (Lithos); unit prices judged"),
 ("chhattisgarh", "Tropical rice land, basalt nearby, low wages", "Chhattisgarh, India", "hot, monsoon", "diesel", "bicarbonate to the sea", 5_000, (erw, MATI), None, None, "documented rock and area (Mati), excerpts; unit prices judged"),
]
DOC = {"permian", "iceland", "alberta", "tuas", "halifax", "midwest", "chhattisgarh"}
res, order = {}, []
for key, name, place, *_x, doc, hs, ss, basis in SIT:
    rh = simulate(hyd, hs) if hs else None
    rs = simulate(sor, ss) if ss else None
    opts = [(r["mid"], n, r) for r, n in ((rh, "H hydroxide, 500,000 t/y"), (rs, "S solid sorbent, %s t/y" % (format(ss["size"], ",") if ss else ""))) if r]
    best = min(opts, key=lambda o: o[0]) if opts else None
    d = HALRES if doc == "HAL" else simulate(*doc) if doc else best[2]
    res[key] = dict(r=d, best=best)
    order.append([key, place, sig(rh["low"]) if rh else "", sig(rh["mid"]) if rh else "", sig(rh["high"]) if rh else "", sig(rs["low"]) if rs else "", sig(rs["mid"]) if rs else "", sig(rs["high"]) if rs else "",
                  best[1] if best else "none: not a machine situation", sig(0.03 * best[0]) if best else ""])
write("orderable.csv", ["situation", "place", "H_low", "H_mid", "H_high", "S_low", "S_mid", "S_high", "cheaper_plant_orderable_today", "target_3pct_of_its_middle"], order)

def use(r, b):            # the lower of the documented plant and the cheapest plant orderable today
    x = b[2] if b and b[0] < r["mid"] else r
    return [sig(x["mid"]), sig(.03 * x["mid"]), sig(.03 * x["low"])]
EVID = {"permian": "built cost and size documented", "iceland": "built cost and size documented (operator)", "alberta": "site value documented; test site", "tuas": "budget and size documented; no start-up found",
        "halifax": "quantities documented, prices judged", "midwest": "quantities documented but disputed, prices judged", "chhattisgarh": "excerpts and judged prices"}
rows = []
for key, name, place, clim, en, st, scale, doc, hs, ss, basis in SIT:
    r, b = res[key]["r"], res[key]["best"]
    rows.append([key, name, place, clim, en, st, scale, "A", sig(r["low"]), sig(r["mid"]), sig(r["high"]), basis, EVID.get(key, "MODEL: no plant cost there"),
                 sig(.03 * r["mid"]), sig(.03 * r["low"]), sig(b[0]) if b else "", sig(.03 * b[0]) if b else ""] + use(r, b))
write("situations.csv", ["situation", "name", "named_place", "climate", "energy", "storage", "scale_t_per_y", "durability_class", "C0_low_p10", "C0_middle_median", "C0_high_p90", "C0_basis", "evidence",
                         "target_from_middle", "target_from_low", "cheapest_plant_orderable_there_usd_per_net_t", "strict_target_from_it", "C0_to_use", "target_to_use", "target_to_use_from_low_end"], rows)

# ---------------------------------------------------------------- cost trees
TR = [("STRATOS, Ector County, as designed", res["permian"]["r"]), ("Orca, Hellisheidi, as designed", res["iceland"]["r"]), ("Halifax outfall, contract size", HALRES), ("Gulf coast model, STRATOS copy", res["gulf"]["r"])]
rows = []
for nm, r in TR:
    for k in LINES:
        v = r["lines"][k]
        if v > 0: rows.append([nm, k, sig(v), "%.1f" % (100 * v / r["mean"]), sig(.03 * v, 2)])
    rows.append([nm, "TOTAL (mean cost over mean net tonnes)", sig(r["mean"]), "100.0", sig(.03 * r["mean"])])
def netf(model, spec):
    rng = random.Random(SEED); a = b = 0.0
    for _ in range(M):
        d = {k: (tri(rng.random(), *v[:3]) if isinstance(v, tuple) else v) for k, v in spec.items()}
        _l, net = model(d); a += net
        b += d["u"] * d["cf"] if "net_share" not in d else net / (d["nf"] - d["el"] * d["carbon"])
    return a / b
rows += [["STRATOS, Ector County, as designed", "net factor (net t per gross t from air)", "%.2f" % netf(hyd, PERM_H), "", ""], ["Orca, Hellisheidi, as designed", "net factor (net t per gross t from air)", "%.2f" % netf(sor, ORCA), "", ""],
         ["Orca, Hellisheidi, measured Dec 2023-Feb 2024", "net factor (net t per gross t stored)", "%.2f" % (158.55 / 241.47), "", ""]]
write("trees.csv", ["plant", "line", "usd_per_net_t", "share_pct", "line_at_3pct"], rows)

# ---------------------------------------------------------------- plants
mam = simulate(sor, MAMM)
def fixed_cost(capital, om, staff, wage):         # $ a year that does not depend on tonnes
    return capital * charge() + om * capital + 1.25 * staff * wage
orca_y = 158.55 * 365 / 91
var_ice = 130.0                                   # sorbent and energy $ per gross t, floor of the sorbent and heat lines [A]
orca_del = [(fixed_cost(c * 1e6 * DEFL21, .03, 7, 115e3) + var_ice * orca_y / .66) / orca_y for c in (10, 15)]
mam_del = [(fixed_cost(c * 1e6, .03, 20, 115e3) + var_ice * 1350 / .66) / 1350 for c in (100, 300)]
alpha_y = 2.96 * 365 / 24
alpha_del = fixed_cost(34.4e6 * CAD, .03, 9, 90e3) / alpha_y
heir = [475e6 / 17000 * charge() * m + 475e6 / 17000 * .03 * m + 1.25 * j * 56e3 * 1.35 / 17000 + 150 for m, j in ((.8, 60), (1, 81))]
hin = [(c * 1e6 * 1.25 * (charge() + .03) + 1.25 * 3 * 100e3) / 900 + 250 for c in (3, 4)]
seac_cap, seac_kwh = 1256907.58 * GBP, (12 + 3 + 352 + 28) / 45
seac = (seac_cap * (charge() + .03) + 2 * 50e3 * GBP * 1.25) / 100 + (12 + 3 + 352 + 28) * GBP
kv = [x / (76.69 / 1480) for x in (187, 290)]
tuas_grid = simulate(sea, mk(TUAS, carbon=(.402, .402, .402)), M)
hal24 = HAL[("2024 as run, 1,103 t feed", "credited")]
mid3 = simulate(erw, mk(MIDW, rock_per_net=(3 * 6.637, 3 * 6.637, 3 * 6.637)), M)
R = res
rg = lambda a, b: "%s-%s" % (sig(a, 2), sig(b, 2))
PH = ["plant", "place", "climate", "technology", "status", "nameplate_t_per_y", "design_net_t_per_y", "built_cost_documented", "energy_use_and_source", "staff", "storage", "tonnes_documented_removed",
      "cost_as_designed_usd_per_net_t", "cost_as_delivered_usd_per_net_t", "price_claim_or_target_NOT_A_COST", "source_keys", "tag"]
P = [
 ["STRATOS (1PointFive)", "Ector County, Texas", "warm, dry", "hydroxide, pellets, gas kiln", "built; starting up at end of 2026 (operator)", "500,000", "about 450,000 (D)", "$1.8bn estimated construction cost, scope of wells not stated", "gas kiln; use not published; permit basis 722,000 t/y stored, so about 1.4 t stored per t from air", "not published", "three Class VI saline wells on site", "over 2,000 t captured; none reported stored", "%s (%s-%s)" % tuple(sig(R["permian"]["r"][k]) for k in ("mid", "low", "high")), "none: nothing stored", "none published", "stratos_capex;ogj_stratos;oxy_q3;eenews_aug", "S,D"],
 ["Mammoth (Climeworks)", "Hellisheidi, Iceland", "cold, humid", "solid sorbent, heat and vacuum", "operating, 12 of 72 containers", "36,000", "20,000-22,000 at full build", "'low triple-digit millions'", "geothermal; 5,000-6,000 kWh/t reported", "not published", "basalt on site (Carbfix)", "119 t net first half 2025; 675 t net first half 2026", "%s (%s-%s) if the full build cost no more; 60 units unbuilt" % tuple(sig(mam[k]) for k in ("mid", "low", "high")), rg(*mam_del), "about $1,000/t", "canary_mammoth;cleanthinking;heimildin", "S,D"],
 ["Orca (Climeworks)", "Hellisheidi, Iceland", "cold, humid", "solid sorbent, heat and vacuum", "operating since 2021; written down $1.4m in 2023", "4,000", "up to 3,000", "$10-15m with site and storage set-up (2021)", "geothermal; not published", "not published", "basalt on site (Carbfix)", "158.55 t net audited, Dec 2023-Feb 2024 (241.64 t captured); Iceland total about 2,400 t by early 2025", "%s (%s-%s)" % tuple(sig(R["iceland"]["r"][k]) for k in ("mid", "low", "high")), rg(*orca_del), "$1,000-1,300/t (press)", "orca_bloomberg;waterfall;puro_orca;heimildin", "S,D"],
 ["Deep Sky Alpha", "Innisfail, Alberta", "cold, dry", "up to ten vendors' units on one site", "operating since Aug 2025, commissioning", "about 1,500 (phase 1); 3,000 (site)", "about 1,300-2,600 (D)", "34.4m project value, currency not stated (taken as CAD)", "site solar, up to 4 MW; partners' target 1,000 kWh/t", "not published", "liquefied, trucked, saline rock 2 km deep", "2.96 t certified, 18 Apr-11 May 2026", "%s (%s-%s)" % tuple(sig(R["alberta"]["r"][k]) for k in ("mid", "low", "high")), "over %s in commissioning; not meaningful" % sig(alpha_del, 1), "none read", "era;deepsky_alpha;deepsky_registry", "S,D"],
 ["Heirloom Shreveport", "Shreveport, Louisiana", "hot, humid", "lime trays, electric kiln", "planned for 2026; no construction or start report found", "17,000", "about 17,000", "$475m planned, phase one", "renewable power; use not published", "81 jobs promised, average pay over $56,000", "saline rock planned", "none", "%s as planned (not built; scope unclear)" % rg(*heir), "none", "$100/t target", "heirloom_release;cypress", "S,D"],
 ["Heirloom Tracy", "Tracy, California", "warm, dry summer", "lime trays, electric kiln", "operating since 2023", "about 1,000", "", "not disclosed", "renewable power", "", "into concrete", "not published", "cannot be rebuilt", "", "'high hundreds of dollars' (press); $100 target", "heirloom_press", "U"],
 ["Hinwil (Climeworks)", "Hinwil, Switzerland", "cool, humid", "solid sorbent", "closed 2022", "900", "", "$3-4m (press)", "waste-incinerator heat", "", "none: sold as product", "not a removal", rg(*hin) + " capture only", "", "", "machines_e20", "N,D"],
 ["Ordos Basin plant", "Inner Mongolia, China", "cold, dry", "solid sorbent (reported)", "reported operating, May 2026", "50,000", "", "not published", "heat and power of a green-hydrogen site", "", "deep underground", "not published", "model only: %s" % sig(R["ordos"]["r"]["mid"]), "", "", "ita_digest;china_gobi", "S (digest)"],
 ["Octavia Hummingbird", "Gilgil, Kenya", "mild highland", "solid sorbent", "first units; full size was due end-2026", "about 1,500", "about 1,000", "not published", "geothermal, 80 % heat 20 % power", "about 60 (company)", "basalt (Cella); test injection", "not published", "model only: %s at 36,000 t/y" % sig(R["kenya"]["r"]["mid"]), "", "under $200/t (claim)", "octavia", "S,U"],
 ["Atmosfair unit, Elementaita", "Lake Elementaita, Kenya", "mild highland", "sorbent modules", "pilot", "about 100 by 2026", "", "not published", "", "", "basalt", "not published", "cannot be rebuilt", "", "", "octavia", "S (press)"],
 ["Sirona Moringa", "Mahdha, Oman", "hot, dry", "solid sorbent", "first unit Oct 2025; reported paused", "300", "", "not published", "solar", "", "peridotite planned", "none found", "cannot be rebuilt", "", "", "moringa", "U"],
 ["Avnos Bridgewater", "New Jersey, USA", "temperate, humid", "moisture and heat swing", "operating 2026", "450", "", "not published", "", "", "none stated", "none found", "cannot be rebuilt", "", "", "avnos", "U"],
 ["Avnos Cedar", "USA, site not named", "", "moisture and heat swing", "was due end-2026", "3,000", "", "up to $17m financing (not a cost)", "no outside heat (claim)", "", "not stated", "none", "cannot be rebuilt", "", "", "avnos", "U"],
 ["Skytree Stratus", "Netherlands", "cool, humid", "solid sorbent", "operating 2026", "900", "", "not published", "up to 900 kWh/t with low heat (claim)", "", "none: greenhouse use", "not a removal", "cannot be rebuilt", "", "", "skytree", "U"],
 ["CarbonBox; Aramco unit", "China; Saudi Arabia", "", "solid sorbent", "tested 2024; launched 2025", "600; 12", "", "not published", "", "", "not stated", "none found", "cannot be rebuilt", "", "", "machines_e20", "N"],
 ["Equatic-1", "Tuas, Singapore", "hot, humid", "seawater electrolysis, alkali plus rock", "start planned for early 2026; no report found", "3,650", "", "US$20m (S$26.9m)", "about 2.3 MWh/t gross; grid power", "not published", "bicarbonate and solid carbonate", "none found", "%s (%s-%s) on clean power; %s on today's grid" % tuple([sig(R["tuas"]["r"][k]) for k in ("mid", "low", "high")] + ["about " + sig(tuas_grid["mid"], 2)]), "none", "$100/t target", "equatic;equatic_energy;sg_grid", "S,U,D"],
 ["Halifax (Planetary)", "Tufts Cove, Nova Scotia", "cool, humid", "magnesia in a power-station outfall", "operating since 2023", "contract about 23,000 a year", "23,000", "not published", "almost none", "five operators and a manager", "bicarbonate in the sea", "9,005 credits issued (uptake modeled)", "%s (%s-%s)" % (hc["usd_per_net_t"], hc["p10"], hc["p90"]), "%s (2024, 975 t a year)" % hal24["usd_per_net_t"], "$272/t contract", "calib_e20", "N"],
 ["Project Macoma (Ebb)", "Port Angeles, Washington", "cool, humid", "electrodialysis alkali from seawater", "operating since Oct 2025, two-year permit", "500", "", "not published", "hydropower grid", "", "bicarbonate in the sea", "none found", "cannot be rebuilt", "", "under $100/t projected", "ebb", "U"],
 ["Captura Kona", "Kona, Hawaii", "hot, humid", "electrodialysis, CO2 drawn from seawater", "operating since 2025", "1,000", "", "not published", "about 2,000 kWh/t (claim)", "", "none: vented or used", "none stored", "cannot be rebuilt", "", "$400/t (press)", "captura", "U"],
 ["SeaCURE pilot", "Weymouth, England", "cool, humid", "electrodialysis, CO2 drawn from seawater", "ended June 2025", "100 (design scope)", "", "GBP 1.26m plant; project just under GBP 3m", "%s MWh/t modeled at the pilot's supplier estimate" % sig(seac_kwh, 2), "", "none", "none stored", "about %s without storage, two staff (A)" % sig(seac, 2), "none", "GBP 800-900/t for 50,000 t/y (own estimate)", "seacure", "S,D"],
 ["Lithos", "Wisconsin and Michigan", "temperate", "basalt on cropland", "credited 2025-26", "", "2,362 certified", "none needed", "diesel", "", "bicarbonate, soil", "2,362 t for 15,676 t of basalt (rate disputed); company total 5,160", "%s (%s-%s)" % tuple(sig(R["midwest"]["r"][k]) for k in ("mid", "low", "high")), "%s if the certificates hold; %s if the true rate is a third" % (sig(R["midwest"]["r"]["mid"]), sig(mid3["mid"])), "$370/t contract", "carbonplan;lithos_press", "S,U,D"],
 ["Mati", "Chhattisgarh, India", "hot, monsoon", "basalt on rice land", "credited 2025-26", "", "", "none needed", "diesel", "", "bicarbonate", "492 and 717 credits issued; 49,880 t basalt spread in 2024", "%s (%s-%s)" % tuple(sig(R["chhattisgarh"]["r"][k]) for k in ("mid", "low", "high")), "not computed: credits cannot be matched to rock", "", "mati", "U,D"],
 ["Alt Carbon", "Darjeeling and Terai, India", "humid", "basalt on tea and rice land", "credited 2025-26", "", "", "none needed", "diesel", "", "bicarbonate", "9,566 credits by June 2026", "cannot be rebuilt: rock tonnage not published", "", "about $270/t (company)", "alt_carbon", "S,U"],
 ["InPlanet", "Serra da Mantiqueira, Brazil", "humid", "basalt on cropland", "credited 2025", "", "", "none needed", "diesel", "", "bicarbonate", "235.5 credits", "cannot be rebuilt", "", "", "inplanet", "U"],
 ["CarbonRun Kvina", "Kvina river, Norway", "cold, humid", "limestone in a river", "credited 2025", "", "", "existing doser", "", "", "bicarbonate in the sea", "76.69 t from 1,480 t extra limestone", "no design yield published", "%s at $187-290/t of stone" % rg(*kv), "$458/t contract (Nova Scotia)", "operating_e20;calib_e20", "N,D"],
]
write("plants.csv", PH, P)

# ---------------------------------------------------------------- what the baseline is most sensitive to
rows = []
def swing(label, model, spec, groups):
    base = simulate(model, spec, M)["mid"]
    for g, ks in groups:
        v = []
        for p in (.1, .9):
            s2 = dict(spec)
            for k in ks:
                s2[k] = (lambda x: (x, x, x))(tri(p if k not in ("u", "nf", "net_share", "cf") else 1 - p, *spec[k][:3]))
            v.append(simulate(model, s2, M)["mid"])
        rows.append([label, g, sig(base), sig(v[0]), sig(v[1]), sig(.03 * v[0]), sig(.03 * v[1])])
def alt(label, test, base, v):
    rows.append([label, test, sig(base), sig(v), "", sig(.03 * v), ""])
swing("STRATOS", hyd, PERM_H, [("built cost", ["K"]), ("upkeep share", ["om"]), ("designed output", ["u"]), ("gas and power price", ["gas", "power"]), ("storage", ["store"]), ("staff and wages", ["staff", "wage"])])
swing("Orca", sor, ORCA, [("built cost", ["K"]), ("sorbent use and price", ["kg", "price"]), ("staff and wages", ["staff", "wage"]), ("energy price", ["power", "ph"]), ("energy use", ["el", "heat"]), ("net output", ["net_share"])])
swing("Gulf model", hyd, GULF_H, [("built cost", ["K"]), ("gas and power price", ["gas", "power"]), ("weather (capture factor)", ["cf"])])
swing("Sorbent plant, Louisiana", sor, GULF_S, [("weather (capture factor)", ["cf"]), ("storage", ["store"]), ("built cost", ["K"]), ("sorbent use and price", ["kg", "price"])])
pm, om_ = R["permian"]["r"]["mid"], R["iceland"]["r"]["mid"]
for crf in (.05, .125):
    alt("STRATOS", "capital charge %g %% a year" % (100 * crf), pm, simulate(hyd, PERM_H, M, crf)["mid"])
    alt("Orca", "capital charge %g %% a year" % (100 * crf), om_, simulate(sor, ORCA, M, crf)["mid"])
alt("STRATOS", "it reaches only half its nameplate", pm, simulate(hyd, mk(PERM_H, u=(.5, .5, .5)), M)["mid"])
alt("STRATOS", "wells outside the $1.8bn", pm, simulate(hyd, mk(PERM_H, store=(25, 35, 50)), M)["mid"])
alt("Orca", "measured energy use of Mammoth (5-6 MWh/t)", om_, simulate(sor, mk(ORCA, el=(1.2, 1.4, 1.6), heat=(3.8, 4.1, 4.4)), M)["mid"])
alt("Orca", "sorbent use 7.5-14 kg/t (early plants)", om_, simulate(sor, mk(ORCA, kg=(7.5, 10, 14)), M)["mid"])
alt("Orca", "no site staff at all (they are judged, not documented)", om_, simulate(sor, mk(ORCA, staff=(0, 0, 0)), M)["mid"])
alt("Halifax", "study's first model at the same size", HALRES["mid"], float(HAL[("contract size", "study's model, permit held, works")]["usd_per_net_t"]))
alt("Midwest basalt", "true uptake one third of the certified", R["midwest"]["r"]["mid"], mid3["mid"])
alt("Tuas", "grid power instead of clean power", R["tuas"]["r"]["mid"], tuas_grid["mid"])
write("uncertainty.csv", ["case", "what_changes", "C0_now", "C0_if_low_end_or_alternative", "C0_if_high_end", "target_then_low", "target_then_high"], rows)

# ---------------------------------------------------------------- other T3 notes' local baselines, as they stood when this was written
REC = [("gulf_t3", "Ector County", "permian", 528, 628), ("gulf_t3", "Gulf coast", "gulf", 528, 753), ("geo_basalt_t3", "Orca", "iceland", 627, 919), ("geo_basalt_t3", "Kenya 36,000 t/y", "kenya", 428, 898),
       ("cold_wind_t3", "Alberta", "alberta", 863, 1480), ("cold_wind_t3", "Wyoming", "wyoming", "", 861), ("desert_t3", "Oman", "oman", 304, 573), ("ocean_t3", "Tuas", "tuas", 1040, 1590), ("ocean_t3", "Halifax", "halifax", 390, 484)]
rows = []
for note, pl, key, lo, mi in REC:
    r = R[key]["r"]
    rows.append([note, pl, key, sig(lo), sig(mi), sig(r["low"]), sig(r["mid"]), "%+.0f %%" % (100 * (r["mid"] / mi - 1)), "inside" if r["low"] <= mi <= r["high"] else "OUTSIDE"])
write("reconcile.csv", ["note_interim_file", "its_place", "situation_here", "its_low", "its_middle", "here_low", "here_middle", "difference_of_middles", "its_middle_against_our_range"], rows)

rows = []
for lab, s in [("H common", H0), ("S common", S0), ("STRATOS", PERM_H), ("Gulf H", GULF_H), ("Gulf S", GULF_S), ("Permian S", PERM_S), ("Orca", ORCA), ("Mammoth full build", MAMM), ("Iceland S 36,000", ICE_S), ("Deep Sky Alpha", ALPHA), ("Alberta H", ALB_H), ("Alberta S", ALB_S), ("Wyoming H", WYO_H),
               ("Wyoming S", WYO_S), ("Kenya S", KEN_S), ("Oman H", OMA_H), ("Oman S", OMA_S), ("East Mesa S", MESA_S), ("Korea H", KOR_H), ("Korea S", KOR_S), ("Ordos S", ORD_S), ("Tuas", TUAS), ("Midwest basalt", MIDW), ("Chhattisgarh basalt", MATI)]:
    b = H0 if lab.endswith(" H") or lab in ("STRATOS",) else S0
    for k, v in s.items():
        if isinstance(v, tuple) and (lab.endswith("common") or v is not b.get(k)):
            rows.append([lab, k, sig(v[0]), sig(v[1]), sig(v[2]), v[3], v[4] or "judged for the place"])
write("inputs.csv", ["case", "input", "low", "mode", "high", "tag", "basis"], rows)

LC = ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor", "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class", "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint", "source_keys", "tag"]
rows = []
for key, name, place, clim, en, st, scale, doc, hs, ss, basis in SIT:
    r = R[key]["r"]
    top = max(LINES, key=lambda k: r["lines"][k])
    miss = "failures, shortfalls and refusals (as designed by rule)" + ("" if doc and doc != "HAL" or doc == "HAL" else "; no plant cost documented at this place")
    rows.append([name, "current cost (T3), as designed, " + place, "documented plant or project, rebuilt" if key in DOC else "AI model of a first plant", 2025, "", "", sig(r["mid"]), sig(r["low"]), "A", sig(scale / 1e6), "capital, upkeep, labour, overhead, energy, sorbent or rock, transport, storage, monitoring, registry", miss, top, "see situations.csv, inputs.csv", "D on S and A" if key in DOC else "D on A"])
write("ledger.csv", LC, rows)

D = "2027-01-01"
SR = [
 ("stratos_capex", "https://www.energyintel.com/000001a1-c75d-dd9b-adff-ef7d920f0000", "$1.8bn estimated construction cost", "sibling read (machines_e20)"),
 ("ogj_stratos", "https://www.ogj.com/energy-transition/news/55361290/oxys-1pointfive-expects-stratos-dac-plant-online-in-second-quarter-2026", "up to 500,000 t/y; three wells, about 722,000 t/y of storage in the permit basis", "sibling read; the 722,000 figure from a search excerpt (U)"),
 ("oxy_q3", "https://www.fool.com/earnings/call-transcripts/2026/11/10/occidental-petroleum-oxy-q3-2026-earnings-call-transcript/", "over 2,000 t captured", "sibling read (machines_e20)"),
 ("eenews_aug", "https://www.eenews.net/articles/worlds-largest-carbon-removal-plant-to-open-at-the-end-of-2026/", "start at the end of 2026; article of 7 August 2026", "opened"),
 ("puro_orca", "https://my.puro.earth/website/listing/audit_pdf/100", "Orca Dec 2023-Feb 2024: 241.64 t captured, 241.47 stored, 82.90 project emissions, 158.55 net", "opened (PDF text)"),
 ("waterfall", "https://climeworks.com/uploads/documents/20231129_publication_climeworks-releases-carbon-removal-production-waterfall-1701074164.pdf", "Orca nameplate up to 4,000, net up to 3,000; availability 5-15 %, losses 1-10 %, grey emissions 10-15 %", "opened (PDF text)"),
 ("cleanthinking", "https://www.cleanthinking.de/climeworks-mammoth-durchsatz-kosten-2026/", "675 and 119 t net; 12 of 72 containers; 20,000-22,000 net at full build", "opened"),
 ("orca_bloomberg", "https://www.bloomberglinea.com/2021/09/12/worlds-largest-carbon-sucking-plant-starts-making-tiny-dent-in-emissions/", "Orca $10-15m", "sibling read (machines_e20)"),
 ("canary_mammoth", "https://www.canarymedia.com/articles/carbon-capture/worlds-largest-direct-air-capture-plant-starts-sucking-co2-from-the-sky", "low triple-digit millions; capital per tonne 10-20 % below Orca's (excerpt)", "sibling read; second figure U"),
 ("heimildin", "https://heimildin.is/FGY3", "Iceland totals; 5,000-6,000 kWh/t; $1.4m write-down", "sibling read; write-down from excerpt"),
 ("nrg_sites", "https://netl.doe.gov/sites/default/files/netl-file/23CM_CDR31_Dietsch.pdf", "one Climeworks design at three sites: net 138,391 / 149,050 / 155,952 t/y; relative costs; truck 126-247, rail 154, pipeline 275 $/net t for 361 miles; no absolute plant cost given", "opened (PDF text)"),
 ("brooks", "https://frontiersin.org/articles/10.3389/fclim.2024.1394728/full", "solvent plant: 0.28 to 1.07 Mt/y across US sites, mean 0.76; temperature weighs three times humidity", "opened (page tool)"),
 ("sendi_news", "https://www.imperial.ac.uk/news/242575/imperial-researchers-move-closer-net-zero-modelling/", "amine plants do best in cold dry places; modeled $320-540/t at $50/MWh (a model, not used)", "opened (page tool)"),
 ("sendi_paper", "https://spiral.imperial.ac.uk/bitstream/10044/1/100177/9/1-s2.0-S259033222200481X-main.pdf", "", "could_not_open (404)"),
 ("iscience_climate", "https://pmc.ncbi.nlm.nih.gov/articles/PMC9720019", "", "could_not_open (bot check)"),
 ("era", "https://www.eralberta.ca/?p=28413", "project value 34.4 m, 1,500 t/y, four units; another copy says 39.2 m (excerpt)", "opened (page tool)"),
 ("deepsky_alpha", "https://www.deepskyclimate.com/alpha", "30,000 t over ten years; 4 MW solar; 1,000 kWh/t target; truck; 2 km deep", "opened (page tool)"),
 ("deepsky_registry", "https://registry.isometric.com/issuance/iss_1KW8ZDHGB1S0HPKN", "2.96 certificates", "sibling read (machines_e20)"),
 ("heirloom_release", "https://www.opportunitylouisiana.gov/news/heirloom-carbon-technologies-announces-475-million-investment-to-establish-north-americas-second-direct-air-capture-facility-in-louisiana", "$475m phase one, 17,000 t/y, 81 jobs, average pay over $56,000", "opened"),
 ("heirloom_press", "https://www.marketplace.org/episode/2026/07/13/the-high-cost-of-vacuuming-carbon-from-the-sky", "high hundreds of dollars a tonne; 1,000 t/y", "search excerpt (U)"),
 ("cypress", "https://www.eenews.net/articles/carbon-removal-hubs-languish-as-doe-audits-drag-on/", "Louisiana hub work stalled", "search excerpt (U)"),
 ("ita_digest", "https://www.ice.it/it/sites/default/files/inline-files/ENERGY%20%26%20ENVIRONMENT.docx_6.pdf", "Ordos Basin plant begun, 50,000 t/y, heat and power of a green-hydrogen site (Italian trade office digest citing the environment ministry)", "opened (PDF text)"),
 ("china_gobi", "https://china-environment-news.net/2026/06/22/chinas-largest-direct-air-capture-plant-is-under-construction-in-the-gobi-desert/", "a June 2026 repost says still under construction: conflicts with the digest", "sibling read (machines_e20)"),
 ("octavia", "https://www.thinkgeoenergy.com/octavia-carbon-direct-air-capture-as-an-enabler-of-geothermal-growth-in-kenya/", "1,500 gross, 1,000 net; 80 % heat; 60 people; atmosfair unit", "opened (page tool)"),
 ("moringa", "https://carbonherald.com/sirona-technologies-shifts-focus-to-daccs-in-norway-pausing-middle-east-project/", "300 t/y unit Oct 2025; project paused", "search excerpt (U)"),
 ("avnos", "https://www.gasworld.com/story/avnos-commissions-450-tonne-hybrid-dac-plant-in-new-jersey/2258752.article/", "450 t/y; Cedar 3,000 t/y, up to $17m financing", "search excerpt (U)"),
 ("skytree", "https://www.cleanthinking.de/skytree-dac-anlage-niederlande/", "900 t/y for greenhouses", "search excerpt (U)"),
 ("equatic", "https://www.eco-business.com/ms/news/explainer-how-the-worlds-largest-ocean-decarbonisation-plant-will-work/", "US$20m; 3,650 t/y", "search excerpt (U); same figures in PUB release, which would not open"),
 ("equatic_energy", "https://spectrum.ieee.org/direct-ocean-carbon-capture", "2.2 MWh/t, half offset by hydrogen", "search excerpt (U)"),
 ("sg_grid", "https://www.ema.gov.sg/singapore-energy-statistics/Ch02/index2", "0.402 kg CO2/kWh in 2024", "search excerpt (U)"),
 ("calib_e20", "../calib_e20/README.md and rebuild.csv", "Halifax rebuild; cost per tonne of river stone; monitoring quotes", "read"),
 ("operating_e20", "../operating_e20/README.md", "Kvina tonnes and stone", "read"),
 ("machines_e20", "../machines_e20/README.md", "plants, first-plant model", "read"),
 ("korea", "../korea/README.md", "Donghae capital", "read"),
 ("ebb", "https://www.businesswire.com/news/home/20251002894702/en/Ebb-Carbons-Project-Macoma-Begins-Operations-in-Port-Angeles", "500 t/y; running since Oct 2025", "search excerpt (U)"),
 ("captura", "https://carbon-pulse.com/530652/", "1,000 t/y; CO2 vented or used; $400 in E&E News headline text", "search excerpt (U)"),
 ("seacure", "https://assets.publishing.service.gov.uk/media/695cf4ccb5c46330350ed991/SeaCURE-final-report.pdf", "Tables 4 and 5: pilot GBP 1,256,908; 100 t/y design; energy GBP 395/t at GBP 45/MWh; GBP 800-900/t at 50,000 t/y", "opened (PDF text)"),
 ("carbonplan", "https://carbonplan.org/blog/lithos-first-issuance", "15,676.06 t basalt, 361.38 ha, 2,362 certificates; doubts on the rate", "opened (page tool)"),
 ("lithos_press", "https://trellis.net/article/why-jpmorgan-hm-and-others-will-pay-571-million-spread-crushed-rock-farmland", "$370/t price; $50 an acre to farmers", "search excerpt (U)"),
 ("netl_ew", "https://netl.doe.gov/sites/default/files/netl-file/24CM/24CM_Posters_Leptinsky.pdf", "transport 35 $/t for 250 miles, spreading 6 $/t", "search excerpt (U)"),
 ("mati", "https://groups.google.com/g/CarbonDioxideRemoval/c/KX3uwDvdXnc", "810 ha, 1.6 t CO2 an acre in year one; 49,880 t basalt in 2024", "search excerpt (U)"),
 ("alt_carbon", "https://carbonherald.com/alt-carbon-makes-the-worlds-largest-erw-issuance-with-nearly-10000t-of-removed-co2/", "9,566 credits, 4 June 2026; no rock tonnage", "opened (page tool)"),
 ("inplanet", "https://cleantechnica.com/2025/01/07/inplanet-climefi-deliver-worlds-first-verified-erw-carbon-removal-credits/", "235.5 credits", "search excerpt (U)"),
 ("waha", "https://boereport.com/2026/03/12/us-natgas-prices-at-waha-hub-in-texas-remain-negative-for-record-25th-day/", "$1.15/MMBtu in 2025; 2.88 over 2021-25", "search excerpt (U)"),
 ("kepco", "https://en.sedaily.com/opinion/2026/06/23/industrial-power-rates-frozen-for-7th-quarter-raising", "industrial average 181-186 won/kWh", "search excerpt (U)"),
 ("landsvirkjun", "https://www.landsvirkjun.com/arsskyrslur/2025/operations", "no price on the page; 30-43 $/MWh from an excerpt of the accounts, year not matched", "opened, no figure; excerpt (U)"),
 ("carbfix", "https://cordis.europa.eu/article/id/430309-co2-turned-into-stone-for-zero-carbon-emissions", "about EUR 20/t for the Hellisheidi chain", "search excerpt (U)"),
 ("kenya_power", "https://www.standardmedia.co.ke/sports/amp/business/2001537360/how-high-power-tariffs-keep-manufacturers-uncompetitive", "industry pays $0.10-0.20/kWh", "search excerpt (U)"),
 ("oman_solar", "https://www.mordorintelligence.com/industry-reports/oman-power-market", "Ibri III below 2.5 cents/kWh; business tariff 17.4 cents from another page", "search excerpt (U)"),
 ("alberta_pool", "https://www.aeso.ca/assets/Annual-Market-Stats-2025.pdf", "CAD 43.68/MWh in 2025", "search excerpt (U)"),
 ("cdrfyi", "https://www.cdr.fyi/blog/direct-air-capture-market-snapshot-2025", "1,186 t delivered by six air-capture sellers since 2023", "opened (page tool)"),
 ("sibling_t3", "interim files of cold_wind_t3, desert_t3, geo_basalt_t3, gulf_t3, ocean_t3", "their local baselines, before they were finished", "read (N, provisional)"),
]
write("sources.csv", ["key", "url", "what_was_read", "date_opened", "status"], [[a, b, c, D, d] for a, b, c, d in SR])

if __name__ == "__main__":
    for k in res:
        r = res[k]["r"]; print(k, sig(r["low"]), sig(r["mid"]), sig(r["high"]), "mean", sig(r["mean"]), res[k]["best"][1:2] if res[k]["best"] else "", "strict", sig(res[k]["best"][0]) if res[k]["best"] else "")
    print("mammoth", sig(mam["low"]), sig(mam["mid"]), sig(mam["high"]), "delivered", orca_del, mam_del, "tuas grid", tuas_grid["mid"])

# ---------------------------------------------------------------- checker (second AI, 2027-01-01): the common current cost, situation by situation
# Other T3 notes' values as read 2027-01-01 about 21:40. Rule, in order: (1) as designed only: no expected value, no seller's forecast;
# (2) where two as-designed values exist for one place, the lower middle (harder target); (3) route classes are marked and never pooled.
def own(key):
    r = res[key]["r"]; return r["low"], r["mid"], r["high"]
def best_of(key):
    b = res[key]["best"][2]; return b["low"], b["mid"], b["high"]
MD, MM = "machine: built plant", "machine: model, no plant cost at the place"
EC, RK, AO = "electrochemical, seawater", "rock on land (not a machine)", "alkali into an outfall (not a machine)"
def c(sit, place, cls, v, note, basis): return [sit, place, cls, v[0], v[1], v[2], note, basis]
C = [
 c("permian", "Ector County, Texas", MD, own("permian"), "baseline_t3", "STRATOS capital and nameplate documented; energy and staff judged. limits_t3 615 and gulf_t3 628 agree within 2 %"),
 c("gulf_us", "Shreveport and Calcasieu, Louisiana", MM, own("gulf"), "baseline_t3", "STRATOS copy at design. gulf_t3 753 is at 70 % output and limits_t3 916 is an expected value: neither is as designed"),
 c("iceland", "Hellisheidi, Iceland", MD, (627, 919, own("iceland")[1]), "geo_basalt_t3", "Orca as designed; high is this note's Orca (1,370), which differs on judged staff and sorbent"),
 c("alberta", "Innisfail, Alberta", MM, (552, 873, best_of("alberta")[1]), "cold_wind_t3", "large first plant at the place; Deep Sky Alpha as built is %s on %s t a year and is not like for like with a large design" % (sig(own("alberta")[1]), "2,250")),
 c("wyoming", "Southwest Wyoming", MM, (550, 872, own("wyoming")[1]), "cold_wind_t3", "first plant at design; high is this note's 1,010"),
 c("kenya", "Olkaria, Naivasha and Gilgil, Kenya", MM, (428, 898, own("kenya")[1]), "geo_basalt_t3", "hydroxide first plant (needs bought fuel); low takes a laboratory capital figure; high is this note's sorbent plant"),
 c("oman", "Hajar mountains, Oman", MM, (304, 573, own("oman")[1]), "desert_t3 (checked)", "first plant at design; its checker calls 304 a bound, not a case"),
 c("east_mesa", "East Mesa, California", MM, own("east_mesa"), "baseline_t3", "only source"),
 c("korea", "Ulsan and Donghae, Korea", MM, own("korea"), "baseline_t3", "only source"),
 c("ordos", "Ordos Basin, Inner Mongolia", MM, own("ordos"), "baseline_t3", "only source; a plant is reported there with no cost published"),
 c("arabian_gulf", "Gulf coast of Saudi Arabia and Emirates (and Taweelah)", MM, (291, 549, ""), "desert_t3 (checked), ocean_t3 (checked)", "first plant at design; 291 is a bound"),
 c("atacama", "Atacama, Chile", MM, (350, 648, ""), "desert_t3 (checked)", "first plant at design; low is a bound"),
 c("australia", "Moomba and Mount Keith, Australia", MM, (329, 607, ""), "desert_t3 (checked)", "first plant at design; low is a bound"),
 c("patagonia", "Punta Arenas and Santa Cruz, Patagonia", MM, (568, 689, ""), "cold_wind_t3", "first plant at design; replaces limits_t3 916 (expected) for Cabo Negro"),
 c("norway", "West coast of Norway", MM, (679, 799, ""), "cold_wind_t3", "first plant at design"),
 c("quebec", "Becancour, Quebec", MM, (616, 1010, ""), "cold_wind_t3", "first plant at design"),
 c("niederaussem", "Niederaussem, Germany", MM, (433, 659, ""), "airstream_t3", "first plant at design, local prices"),
 c("cheyenne", "Cheyenne, Wyoming", MM, (332, 558, ""), "airstream_t3", "first plant at design, local prices"),
 c("tuas", "Tuas, Singapore", EC, (1040, 1590, own("tuas")[1]), "ocean_t3 (checked)", "Equatic-1 documented capital and size, running lines assumed, clean power assumed; high is this note's 1,890"),
 c("england", "England, 50,000 t a year", EC, (1040, 1100, ""), "ocean_t3 (checked)", "a developer's own estimate: not a valid current cost under part 3; context only"),
 c("halifax", "Tufts Cove, Nova Scotia", AO, own("halifax"), "baseline_t3 and ocean_t3", "operating project rebuilt at contract size"),
 c("midwest", "Wisconsin and Michigan, USA", RK, own("midwest"), "baseline_t3", "credited uptake, disputed; no measured capture cost"),
 c("chhattisgarh", "Chhattisgarh, India", RK, own("chhattisgarh"), "baseline_t3", "quantities from search excerpts"),
 c("brazil", "Sao Paulo state, Brazil", RK, (350, 420, ""), "mineral_t3", "study's crop-rock model"),
 c("mount_keith_tailings", "Mount Keith tailings, Western Australia", RK, (350, 415, ""), "mineral_t3", "study's tailings model"),
 c("oman_rock", "Hajar mountains, Oman, rock spread", RK, (433, 433, ""), "mineral_t3", "a paper design's if-it-works figure, not a current cost; context only"),
 c("tracy_looping", "Tracy, California, looping in open beds", RK, (395, 395, ""), "mineral_t3", "a paper design's central figure, not a current cost; context only"),
]
write("common_c0.csv", ["situation", "place", "route_class", "C0_low", "C0_middle", "C0_high", "target_3pct_of_middle", "target_3pct_of_low", "note_kept", "basis", "use_as_target"],
      [[s, p, k, sig(float(lo)), sig(float(mi)), sig(float(hi)) if hi != "" else "", sig(.03 * mi), sig(.03 * lo), n, b, "no: context" if "context only" in b else "yes"] for s, p, k, lo, mi, hi, n, b in C])
for cls in ("machine", "other"):
    m = [x[4] for x in C if x[2].startswith("machine") == (cls == "machine") and "context only" not in x[7]]
    print(cls, sig(min(m)), sig(max(m)), sig(.03 * min(m)), sig(.03 * max(m)))
