#!/usr/bin/env python3
"""What would three inventions have to do for air capture at 3 % of today's cost? Standard library only; writes every CSV.
Tags: [S] source opened, [N] sibling note, [D] computed here, [A] judged, [U] search summary or recalled. Dollars of 2025."""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
YR, RT, M = 3.156e7, 8.314 * 298.15, 0.04401
def g(x, n=3):
    if x == "" or isinstance(x, str): return x
    if x == 0: return "0"
    s = float(f"%.{n}g" % x); return ("%d" % s) if abs(s) >= 100 else ("%g" % s)
def out(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head)
        for r in rows: w.writerow([g(c) if isinstance(c, float) else c for c in r])
AIR = 756.0                       # g CO2 per 1,000 m3 of air, 420 ppm, 25 C [N passive_e20]
VAIR = 2.65e6                     # m3 of air per t at half capture [N]
def work(p): return RT * math.log(p / 4.2e-4) / M / 3600.0      # kWh per t, reversible, from 420 ppm to p atm  (J/mol / kg/mol = J/kg = kJ/t; /3600 = kWh/t)

# ------------------------------------------------------------------ 1. specifications
C0 = dict(iceland=(919, 627), texas=(617, 552), oman=(573, 304), korea=(969, 859), mount_keith=(607, 329))   # common_c0.csv [N]
PW = dict(iceland=35., texas=35., oman=45., korea=128., mount_keith=45.)               # firm power $/MWh [N limits_t3, korea_t3; Mount Keith A]
GJ = dict(iceland=1.9, texas=3.5, oman=3.0, korea=10., mount_keith=4.)                 # heat $/GJ: brine, gas, gas, imported gas [N, A]
SITE = 4.5          # staff, water, overhead $3 (limits_t3) + monitoring and fees $1.5 [N, A]
SPLIT = dict(air=.35, release=.45, store=.20)   # [A]
NF, CF = .95, .095  # net factor; 7.5 % + 2 % upkeep [N limits_t3]
SP = {}; rows = []
for p, (c, lo) in C0.items():
    T = .03 * c; rem = T - SITE; a, b, s = (SPLIT[k] * rem * NF for k in ("air", "release", "store"))
    d = dict(T=T, rem=rem, a=a, b=b, s=s, a_cap=.9 * a / CF, a_Pa=.1 * a / PW[p] * 1000 * 3.6e6 * .65 / VAIR,
             b_kwh=.4 * b / PW[p] * 1000, b_gj=.4 * b / GJ[p], b_cap=.4 * b / CF, b_sorb=.2 * b, s_cap=.67 * s / CF, s_kwh=.33 * s / PW[p] * 1000)
    d["cyc5"] = 22722. / (d["b_sorb"] / 5.); d["cyc225"] = 22722. / (d["b_sorb"] / 2.25)         # kg-cycles at 1 mol/kg per cycle, over kg of sorbent allowed
    SP[p] = d
    L = [("budget", "3 % of today's cost", T, "$/net t"), ("budget", "left after staff, water, overhead, monitoring ($4.5)", rem, "$/net t"),
         ("a. meeting the air", "may cost", a, "$/gross t"), ("a. meeting the air", "installed, all structure and surface", d["a_cap"], "$ per yearly t"),
         ("a. meeting the air", "the same per m2, hydroxide film (45 m2 per yearly t)", d["a_cap"] / 45, "$/m2 erected"), ("a. meeting the air", "the same per m2, perfect wall (4.8 m2)", d["a_cap"] / 4.8, "$/m2 erected"),
         ("a. meeting the air", "fan pressure, if fans at all", d["a_Pa"], "Pa"), ("a. meeting the air", "life of a $1/m2 surface, 45 m2, a third of the line for replacement", 45 / (a / 3), "years"),
         ("b. letting go and renewing", "may cost", b, "$/gross t"), ("b. letting go and renewing", "energy, if bought as electricity", d["b_kwh"], "kWh/t"), ("b. letting go and renewing", "energy, if bought as heat", d["b_gj"], "GJ/t"),
         ("b. letting go and renewing", "equipment", d["b_cap"], "$ per yearly t"), ("b. letting go and renewing", "sorbent used up, at $5/kg", d["b_sorb"] / 5, "kg/t"),
         ("b. letting go and renewing", "sorbent loss per cycle at $5/kg, 1 mol CO2 per kg", 1e6 / d["cyc5"], "parts per million"), ("b. letting go and renewing", "cycles a sorbent must last, $5/kg", d["cyc5"], "cycles"),
         ("b. letting go and renewing", "cycles a sorbent must last, $2.25/kg and 3.4 mol/kg", d["cyc225"] / 3.4, "cycles"),
         ("c. putting away", "may cost", s, "$/gross t"), ("c. putting away", "wells, pipes, rock work", d["s_cap"], "$ per yearly t"), ("c. putting away", "pumping or blowing", d["s_kwh"], "kWh/t"),
         ("c. putting away", "all work per t of rock, if 250 kg/t is taken up", s * .25, "$/t rock"), ("c. putting away", "all work per t of rock, if 10 kg/t is taken up", s * .010, "$/t rock"),
         ("ceiling", "one function if the other two were free", rem * NF, "$/gross t"), ("low end", "left after the $4.5 if today's low cost is used", .03 * lo - SITE, "$/net t")]
    rows += [(p,) + x for x in L]
out("spec.csv", ["place", "function", "quantity", "value", "unit"], rows)

# the roadmap note's three factors, re-derived. Blocks of the mature Texas design, $ per yearly t [N gulf_t3]; allowed plant $43.1 at $12.9 power [N limits_t3]
BL = dict(release=628., air=375., store=115.); RS = dict(release=.30, air=.25, store=.20); W = 43.1; fr = []
for k, v in BL.items():
    fr.append((k, v, RS[k] * W, v / (RS[k] * W), v / (.45 * W), v / (.15 * W), SP["texas"][{"air": "a_cap", "release": "b_cap", "store": "s_cap"}[k]], v / SP["texas"][{"air": "a_cap", "release": "b_cap", "store": "s_cap"}[k]]))
fr.append(("three together (needs no split)", sum(BL.values()), .75 * W, sum(BL.values()) / (.75 * W), sum(BL.values()) / W, "", sum(SP["texas"][k] for k in ("a_cap", "b_cap", "s_cap")), sum(BL.values()) / sum(SP["texas"][k] for k in ("a_cap", "b_cap", "s_cap"))))
# as-built tree, upkeep and labour shared by capital; "rest of plant" given half to the store (compressor) [A]
t = dict(air=114., release=195., rest=58.8); up = (132 + 30.7 + 7.69) / sum(t.values())
today = dict(air=t["air"] * (1 + up) + 6.0, release=t["release"] * (1 + up) + 12.7 + 15 + 3.7, store=.5 * t["rest"] * (1 + up) + 26.5 + 3.7)  # power 13.4 split 6.0/3.7/3.7 [A]
for k, a_ in (("air", "a"), ("release", "b"), ("store", "s")): fr.append((k + ", today's built plant, $/net t", today[k], SP["texas"][a_] / NF, today[k] / (SP["texas"][a_] / NF), "", "", "", ""))
out("factors.csv", ["function_Texas", "costs_now", "allowed_roadmap_split", "factor", "factor_if_given_45pct_of_plant", "factor_if_given_15pct", "allowed_here_capital", "factor_here"], fr)

MU = 1.85e-5; RW = .04
def store(k, usd_m, cap, pc, L=10., rho=1.5, price=45., pmax=10e3, eff=.6, av=.85):
    """push-in perforated pipes, half in, half out; cheapest spacing and time. returns ($/t, kWh/t, spacing, years, Pa)"""
    V1 = 1e6 / (pc * 1799); best = None
    for s_ in (3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40):
        for T_ in (1, 2, 3, 5, 8, 12):
            co2 = 2 * s_ * s_ * L * rho * cap / 1000; Q = co2 * V1 / (T_ * YR * av)
            dP = MU * Q / (math.pi * k * L) * math.log(s_ / RW) + 300
            if dP > pmax: continue
            kwh = V1 * dP / eff / 3.6e6
            c = 2 * (usd_m * L + 100) / co2 * (T_ * .075 / (1 - 1.075 ** -T_)) + 1500 * kwh / (8766 * av) * .115 + kwh * price / 1000
            if best is None or c < best[0]: best = (c, kwh, s_, T_, dP)
    return best or (999., 0, 0, 0, 0)
PIPE_F = 2 * 200 / (2 * 25 * 25 * 15.)                       # $ per t of tailings: $10/m pipes, 25 m apart, 10 m deep
PIPE_W = 2 * 350 / (2 * 8 * 8 * 15.)                         # $25/m, 8 m apart

# ------------------------------------------------------------------ 2. mechanisms
V = []   # function, mechanism, best demonstrated, unit, limit, need (Texas or named place), demonstrated/need, limit/need, verdict, source
def mech(f, n, unit, demo, lim, need, place, bigger_is_better, verdict, basis):
    need = float(need); r1 = (need / demo if bigger_is_better else demo / need) if demo else ""
    r2 = (need / lim if bigger_is_better else lim / need) if lim else ""
    V.append((f, n, unit, float(demo) if demo else "none found", float(lim) if lim else "none known", place, float(need), float(r1) if r1 else "", float(r2) if r2 else "", verdict, basis))
o, x, i = SP["oman"], SP["texas"], SP["iceland"]
mech("a", "open wind through a thin bank", "Pa available (8 m/s)", 38, 38, x["a_Pa"], "Texas", True, "allowed; engineering", "wind head [N limits_t3]; need is what fans could pay for")
mech("a", "chimney or thermal draught", "GJ of heat per t", 31, 31, x["b_gj"], "Texas", False, "excluded by physics plus any heat price, unless the heat is waste", "[N limits_t3]")
mech("a", "hydroxide film on cooling-tower fill", "$ per yearly t, fill only", 45 * .45, 4.8 * .45, x["a_cap"], "Texas", False, "fill fits; what holds and wets it does not yet", "45 m2, $0.4-0.5 per m2 [N]; whole contactor $375 mature [N]")
mech("a", "resin sheets in the wind", "$ per yearly t, resin only", 22722 / (1.0 * 4 * 365 * .85) * 7, 22722 / (3.4 * 8 * 365 * .85) * 2.25, o["a_cap"], "Oman", False, "allowed by physics; not shown", "computed, not demonstrated: 1 mol/kg in an hour, 3.4 in all, another sorbent [S pond, citing others]; 4 cycles a day [A]; $7 [S assumption], $2.25/kg [U]; the commercial sheet holds about 0.6 and loads 3-4 times slower [S pond]")
SUN = 250.; algae_lim = SUN * YR * .05 / 480e3 * .04401
mech("a", "biological film (cyanobacteria)", "$ per yearly t at pond price $5.4/m2", 1000 / (15.2 * .5 * 44 / 12 * 365 / 1000) * 5.4, 1000 / algae_lim * 5.4, o["a_cap"], "Oman", False, "excluded at any pond price above about $1.5/m2 (physics of light plus a price); product not class A", "15.2 g/m2/day [U]; 5 % of sunlight, 480 kJ per mol [A]")
mech("a+c", "rock bare to the air (sorbent is the store)", "kg CO2 per m2 a year", 4.9, 238, 254, "Oman, lined pad", True, "excluded on a lined pad; allowed only on ground near $1/m2", "[N limits_t3]")
loss_demo = math.log(1 / .35) / 1800
mech("b", "moisture swing: resin life", "cycles to lose 1/e", 1 / loss_demo, 0, o["cyc5"], "Oman", True, "open: no law forbids it, no resin is near it", "35 % left after 302 days and washing [S]; about 1,800 cycles [A]; $5/kg, 1 mol/kg; at $2.25/kg and 3.4 mol/kg the need is 13,900")
mech("b", "moisture swing: water", "t water per t", 100, RT * math.log(.015 / 4.2e-4) / (RT * math.log(1 / .4)) * 18 / 44, o["b"] * .4 / .8, "Oman", False, "allowed", "100 practical, 5.7 hoped [S]; limit: dryness at 40 % humidity does all the work [D]; need: the energy share spent on $0.8 water")
mech("b", "electrochemical pH swing (phenazine cell)", "kWh/t", 104 / .04401 / 3.6, work(1.), x["b_kwh"], "Texas", False, "excluded at Texas power with this split; needs power near $%s/MWh at the limit" % g(.4 * x["b"] / work(1.) * 1000, 2), "104 kJ/mol [S abstract]")
mech("b", "electrochemical, released at 5 % instead of pure", "kWh/t", 0, work(.05), x["b_kwh"], "Texas", False, "limit still above what power may cost", "[D]")
mech("b", "salt split into acid and alkali", "kWh/t", 1300, 632, o["b_kwh"], "Oman", False, "excluded by physics plus price at any power price above $%s/MWh" % g(.4 * o["b"] / 632 * 1000, 2) + "", "[N passive_e20, spec_t3]")
phot = SUN * .14 / 3.0e5 * YR * .04401
mech("b", "light-driven release (photoacid)", "$ per m2 of collector", 0, 0, o["b_cap"] * phot / 1000, "Oman", False, "allowed on paper if the collector costs under the need; nothing shown in sunlight", "one photon below 450 nm per CO2 gives %s kg/m2 a year [D on A]; laboratory: 55-78 %% of the carbon released under lamp light [S abstract]" % g(phot, 2))
mech("b", "sun by day, cold by night (one cycle a day)", "$ of sorbent per yearly t at $5/kg", 1000 / (365 * .035) * 5, 1000 / (365 * .09) * 5, o["b_cap"], "Oman", False, "excluded by sorbent price (one cycle a day)", "0.035-0.09 kg/kg a day [N spec_t3]")
mech("b", "waste heat and amino acid", "$ of plant per yearly t", 778, 97, i["b_cap"] + i["a_cap"], "Iceland", False, "allowed; engineering; only where heat is free", "[N spec_t3]; 'demonstrated' is a paper figure")
mech("b", "lime or limestone kiln", "GJ/t", 5.25, 4.0, x["b_gj"], "Texas", False, "excluded by physics plus price unless heat is under $%s/GJ" % g(.4 * x["b"] / 4.0, 2), "[N limits_t3]; design use recalled")
mech("b", "magnesia kiln", "GJ/t", 4.1, 2.7, o["b_gj"], "Oman", False, "excluded with this split unless heat is under $%s/GJ" % g(.4 * o["b"] / 2.7, 2), "[N mineral_t3, desert_t3]")
mech("b", "rock renews the alkali (soda loop in basalt)", "$ per yearly t, fill only", 0, 4.2 * 45 * .45, x["a_cap"], "Texas", False, "allowed by energy; its slow film alone needs twice the contactor money; laboratory: pH barely rose", "film 4-13 times slower than hydroxide [N passive_e20]")
cap_tail = 1000 * .025 * 4 * 44.01 / (5 * 58.32)
mech("c", "damp 1-5 % gas into brucite tailings", "kg CO2 per t", 1.4, cap_tail, PIPE_F / SP["mount_keith"]["s"] * 1000, "Mount Keith, pipes at their floor price", True, "open: not measured for brucite tailings at depth from 1-3 %% gas; at middle pipe prices it needs %s kg/t" % g(PIPE_W / SP["mount_keith"]["s"] * 1000, 2), "1.4 is diamond-mine rock, not brucite, fed flue gas in a 550 kg bed [S]; brucite-rich tailings at centimetre scale 1-10 [U]; water and crusts limit brucite even at 10 % CO2 [U]; 2.5 % brucite [N]")
WELL = lambda d: 1e6 / (50 * 3.156e4 * d["s_cap"]) * 1000           # one $1M well taking 50 kg/s all year
def gpm3_w(p, H=.034): return p * H * 44.01
mech("c", "water at the gas's own 1.5 % CO2, new wells", "kg CO2 per m3", 0, gpm3_w(.015), WELL(o), "Oman, $1M well taking 50 kg/s", True, "excluded by physics: water holds too little", "Henry's law [D]; well [A]")
mech("c", "pure CO2 in water at 25 bar, new wells", "kg CO2 per m3", 40, 40, WELL(i), "Iceland, same well", True, "the well fits; pure gas at 25 bar does not (at least 51 kWh, %s allowed)" % g(i["s_kwh"], 2), "25 t of water per t [U]; 51 kWh [N geo_basalt_t3]")
mech("c", "air-made water into rock", "kWh/t at 10 m of head", 1e6 / .6 * 9.81e4 / .7 / 3.6e6, 1e6 / .6 * 9.81e4 / 3.6e6, o["s_kwh"], "Oman", False, "excluded by physics", "0.6 g per m3 [N]")
mech("c", "sea water through shore rock", "kWh/t at 1 m of head", 1e6 / 100 * 9.81e3 / .7 / 3.6e6, 1e6 / 100 * 9.81e3 / 3.6e6, o["s_kwh"], "Oman", False, "allowed only at about 1 m of head; rock must return the alkali", "100 g of dissolved carbon as CO2 per m3 [U]")
# would it still be excluded if the function got all the money left after the $4.5? factor by which the need then grows, from SPLIT
GROW = {"Pa available (8 m/s)": 1 / .035, "GJ of heat per t": 1 / .18, "kWh/t": 1 / .18, "GJ/t": 1 / .18, "t water per t": 1 / .18, "$ of sorbent per yearly t at $5/kg": 1 / .18, "$ per yearly t, fill only": 1 / .315, "$ per yearly t, resin only": 1 / .315,
        "$ per yearly t at pond price $5.4/m2": 1 / .315, "kWh/t at 10 m of head": 1 / .066, "kWh/t at 1 m of head": 1 / .066, "kg CO2 per m3": 1 / .134, "kg CO2 per t": 5., "$ of plant per yearly t": 1 / (.18 + .315)}
V = [v + (("yes" if v[8] / GROW[v[2]] > 1 else "no") if isinstance(v[8], float) and v[2] in GROW else "not computed",) for v in V]
out("mechanisms.csv", ["function", "mechanism", "unit", "best_demonstrated", "limit_of_physics", "place", "needed", "demonstrated_short_by", "limit_over_need", "verdict", "basis", "limit_still_fails_if_this_function_gets_all_the_money"], V)

# ------------------------------------------------------------------ 3. carriers and floors
q = []
for p, lab in ((1., "pure"), (.05, "5 %"), (.015, "1.5 %")): q.append(("reversible work to let go at " + lab, work(p), "kWh/t"))
for p in (.015, .05): q += [("gas at %g %%: CO2 carried" % (100 * p), p * 1799, "g/m3"), ("water in balance with it, 25 C", gpm3_w(p) * 1000, "g/m3")]
q.append(("energy to push CO2 through the same rock in the same time, water over gas at 1.5 %", (.89e-3 / 1.85e-5) * (.015 * 1799 / (gpm3_w(.015) * 1000)) ** 2, "times"))
q.append(("existing reinjection of 500 kg/s at 1.5 % CO2, 5 C", 500 * 3.156e4 * gpm3_w(.015, .064) / 1000, "t CO2 a year"))
q.append(("all tailings at Mount Keith, about 300 Mt, if half the brucite in them still reacts", 300e6 * cap_tail / 1000 * .5 / 1e6, "Mt CO2, once"))
for H in (2.2, 3.1, 5.0, 14.8):
    for u in (.25, .55): q.append(("rock handled at $%g/t taking %g t/t" % (H, u), H / u, "$/t CO2"))

# ------------------------------------------------------------------ 4. the design
def design(q_, n_, price_kg, life, frame, cover, water, wp, k, usd_m, cap, pc, pipe_m2, crew, mrv, own, upk, nf, av, mwh, pw, over=1., rock=0., crf=.075, parts=False):
    kg = max(22722. / (q_ * n_ * 365 * av), 4.8 * .6); m2 = kg / .6                    # 0.6 kg of sheet per m2 [A]
    st = store(k, usd_m, cap, pc, price=pw)
    K = (kg * price_kg + m2 * (frame + cover)) * over * own
    L = {"resin sheets, first fill and frames": (kg * price_kg + m2 * frame) * over * own * crf, "covers and sprays (release)": m2 * cover * over * own * crf,
         "upkeep": K * upk, "sheets replaced": kg * price_kg / life, "water": water * wp, "pipes, blowers and their power (store)": st[0] * (over if over > 1 else 1) + pipe_m2 / (10 * 1.5 * cap / 1000) + rock,
         "other power": mwh * pw, "staff": crew, "monitoring, fees": mrv}
    tot = sum(L.values()) / nf
    return (tot, {a_: b_ / nf for a_, b_ in L.items()}, kg, m2, st, K) if parts else tot
#            q    n  $/kg life frm cov wat wp  k      $/m  cap  pc   pipe crew mrv own  upk  nf  av  mwh  pw
FL = dict(q_=3.4, n_=8, price_kg=2.25, life=10, frame=.5, cover=.5, water=2.1, wp=1.0, k=3e-12, usd_m=10, cap=cap_tail * .75, pc=.05, pipe_m2=.1, crew=2, mrv=1.9, own=1.05, upk=.02, nf=.97, av=.92, mwh=.005, pw=20)
WM = dict(q_=1.0, n_=4, price_kg=8, life=5, frame=3, cover=3, water=6, wp=2.5, k=5e-13, usd_m=25, cap=6.0, pc=.015, pipe_m2=.5, crew=15, mrv=4, own=1.15, upk=.04, nf=.93, av=.85, mwh=.03, pw=45)
WF = dict(q_=.8, n_=3, price_kg=14, life=5, frame=7, cover=8, water=12, wp=3.5, k=5e-13, usd_m=40, cap=5.0, pc=.015, pipe_m2=1.0, crew=30, mrv=12, own=1.25, upk=.05, nf=.88, av=.70, mwh=.06, pw=60)
COM = dict(FL, crew=0, upk=0, own=1, mrv=0)
AU = (607., 329.)
cases = [("physics and bought goods only", COM), ("floor, every line at its best price", FL), ("all three exist and work, mature", WM), ("all three exist and work, first plant", WF)]
tree, res = [], []
for n, c in cases:
    r = design(parts=True, **c); res.append((n, r[0], 100 * r[0] / AU[0], r[2], r[3], r[5], r[4][2], r[4][3], r[4][4], r[4][1]))
    tree += [(n, a_, b_) for a_, b_ in r[1].items()] + [(n, "TOTAL", r[0])]
val = {n: r for (n, *_), r in zip(cases, [x_[1] for x_ in res])}
# what each invention is worth: central design with one function free, and with all three at Oman/Australia specification
base = design(**WM); alt = [("mature design as it stands", base)]
alt.append(("sheets that never wear out", design(**dict(WM, life=1e9)))); alt.append(("sheets free and everlasting", design(**dict(WM, price_kg=0, frame=0))))
alt.append(("release free (covers, water)", design(**dict(WM, cover=0, water=0)))); alt.append(("store free", design(**dict(WM, usd_m=0, k=1e-9, pipe_m2=0)) - 2 * 100 * 0))
alt.append(("sheets at today's outdoor life (0.8 year)", design(**dict(WM, life=.8)))); alt.append(("tailings take 1.4 kg/t, as measured in diamond-mine rock", design(**dict(WM, cap=1.4))))
alt.append(("tailings that let gas through six times more easily", design(**dict(WM, k=3e-12)))); alt.append(("tailings take 11 kg/t instead of 6", design(**dict(WM, cap=cap_tail * .75)))); alt.append(("gas at 5 % instead of 1.5 %", design(**dict(WM, pc=.05))))
cum = dict(WM)
for lab, ch in (("sheets: 3.4 mol/kg, 8 cycles a day, $2.25/kg, 10 years", dict(q_=3.4, n_=8, price_kg=2.25, life=10)), ("frames and covers at $0.5 per m2 each", dict(frame=.5, cover=.5)), ("store: 11 kg/t, easy rock, 5 % gas, cheap pipes", dict(k=3e-12, usd_m=10, cap=cap_tail * .75, pc=.05, pipe_m2=.1)),
                ("water 2.1 t at $1", dict(water=2.1, wp=1.)), ("staff $2, monitoring $1.9", dict(crew=2, mrv=1.9)), ("power, upkeep, owner's cost, output at their best", dict(own=1.05, upk=.02, nf=.97, av=.92, mwh=.005, pw=20))):
    cum.update(ch); alt.append(("then: " + lab, design(**cum)))
out("worth.csv", ["case", "usd_per_net_t", "pct_of_607"], [(a_, b_, 100 * b_ / AU[0]) for a_, b_ in alt])
# added by the checker: judged inputs that carry the result, one at a time on the mature design
sen = [("tailings five times tighter to gas (1e-13 m2)", design(**dict(WM, k=1e-13)), AU[0]), ("tailings ten times tighter to gas (5e-14 m2)", design(**dict(WM, k=5e-14)), AU[0]),
       ("sheet holds 0.6 mol/kg, as the commercial sheet at best", design(**dict(WM, q_=.6)), AU[0]), ("water at the measured 100 t per t", design(**dict(WM, water=100)), AU[0]),
       ("capital recovered over the 12 years the site lasts", design(**dict(WM, crf=.129)), AU[0])]
for lab, c_, H_, pp_ in (("mature", WM, 5., .8), ("first plant", WF, 8., 1.5)):
    sen.append(("Oman, rock takes 0.08 t per t (mineral_t3 unground fines), " + lab, design(**dict(c_, cap=80., k=1e-10, usd_m=0, pipe_m2=0, rock=(H_ + pp_) / .08)), 573.))
out("sensitivity.csv", ["case", "usd_per_net_t", "pct_of_todays_cost"], [(a_, b_, 100 * b_ / c_) for a_, b_, c_ in sen])
# the same machine where the rock must be broken and stacked (Oman)
om = {}
for n, c, H, u, pp in (("floor", FL, 2.2, .25, .3), ("mature", WM, 5., .14, .8), ("first plant", WF, 8., .10, 1.5)):
    d = dict(c, cap=1000 * u, k=1e-10, usd_m=0, pipe_m2=0, rock=(H + pp) / u); om[n] = design(**d)
    q.append(("the same design in Oman, rock broken and stacked, " + n, om[n], "$/net t")); q.append(("as percent of 573", 100 * om[n] / 573, "%"))
q += [("rock in the open air, Oman, floor [N desert_t3]", 23.0, "$/net t"), ("tilled tailings, floor / if it works [N mineral_t3], floor", 24.7, "$/net t"), ("tilled tailings, if it works", 83.0, "$/net t")]
out("paths.csv", ["quantity", "value", "unit"], q)

# ------------------------------------------------------------------ expected cost (E20)
rng = random.Random(20261231); N = 200000
tri = lambda lo, mo, hi: rng.triangular(lo, hi, mo)
def draw(first):
    f = first
    d = dict(q_=tri(.6, 1.0, 2.2), n_=tri(2, 4 if not f else 3, 7), price_kg=tri(4, 8, 16) if not f else tri(8, 14, 25), life=tri(2, 5, 8) if not f else tri(1.5, 4, 7), frame=tri(1, 3, 8) if not f else tri(3, 7, 15), cover=tri(1, 3, 9) if not f else tri(3, 8, 18),
             water=tri(2.5, 6, 20), wp=tri(1, 2.5, 5), cap=tri(2, 6, 10), pipe_m2=tri(.15, .5, 1.5), crew=tri(6, 15, 30) if not f else tri(15, 30, 60), mrv=tri(2, 4, 10) if not f else tri(6, 12, 25), own=1.15 if not f else 1.25, upk=.04 if not f else .05,
             nf=tri(.85, .93, .96) if not f else tri(.78, .88, .94), av=tri(.65, .85, .92) if not f else tri(.4, .70, .9), mwh=tri(.01, .03, .1), pw=tri(25, 45, 70))
    d.update(k=10 ** tri(-13.3, -12.3, -11.3), usd_m=tri(12, 25, 50), pc=tri(.01, .015, .04)); return d
# store() is slow in a loop: tabulate on a grid of permeability and use scaling in cap, price of holes and concentration
KG = [10 ** (-13.4 + .1 * j) for j in range(23)]; CG = [1.5, 2, 3, 4, 6, 8, 10.5]; PG = [.01, .015, .02, .03, .04]
TAB = {(a_, b_, c_): store(KG[a_], 25., CG[b_], PG[c_])[0] for a_ in range(len(KG)) for b_ in range(len(CG)) for c_ in range(len(PG))}
_real = store
def quick(k, usd_m, cap, pc, **kw):
    a_ = min(range(len(KG)), key=lambda j: abs(KG[j] / k - 1)); b_ = min(range(len(CG)), key=lambda j: abs(math.log(CG[j] / cap))); c_ = min(range(len(PG)), key=lambda j: abs(math.log(PG[j] / pc)))
    return (TAB[a_, b_, c_] * (CG[b_] / cap) * (usd_m * 10 + 100) / 350., 0, 0, 0, 0)
E = {}
OMV = dict(mature=((3, 5, 9), (.04, .14, .25), (.3, .8, 2)), first=((5, 8, 14), (.03, .10, .2), (.8, 1.5, 3)))
def simulate(first, oman):
    global store
    store = quick; C = Tn = 0.; per = []
    for _ in range(N):
        d = draw(first); w = d["av"] * d["nf"]
        if oman:
            h, u_, pp = (tri(*z) for z in OMV["first" if first else "mature"]); d.update(cap=1000 * u_, k=1e-10, usd_m=0, pipe_m2=0, rock=(h + pp) / u_)
        c, _, _, _, _, K = design(parts=True, **d)
        if first:
            over = math.exp(rng.gauss(math.log(1.4), .35)); K *= over; c += K * (.075 + d["upk"]) * (1 - 1 / over) / d["nf"]
            u = rng.random()
            if u < .25: C += .05 * K * .115 * w; per.append(1e9); continue      # refused: 5 % of the capital spent [A]
            if u < .45: C += K * .115 * w; per.append(1e9); continue            # built, never runs (0.20 of all) although each invention works [A]
        C += c * w; Tn += w; per.append(c)
    store = _real; per.sort(); return (C / Tn, per[N // 10], per[N // 2], per[9 * N // 10])
E["mature"], E["first plant"] = simulate(False, False), simulate(True, False)
E["om"], E["of"] = simulate(False, True), simulate(True, True)
# (ii) the chance each can be made at all
PA, PB, PC = .25, .50, .35; P = PA * PB * PC
TESTS = [("c", "deep tailings take 5 kg/t", PC, .6), ("b", "release at 1 % without vacuum", PB, .5), ("a", "sheet that lasts", PA, 1.5)]        # $ million, middle of the ranges in tests.csv
reach, spend = 1., 0.
for _, _, p_, m_ in TESTS: spend += reach * m_; reach *= p_
PILOT, PP = 20., .5; spend += reach * PILOT; reach *= PP                       # 1,000 t a year pilot, works half the time even if each part does [A]
TON = 300e6 * 6.0 / 1000 * .5 / 1e6                                            # Mt the site could hold at 6 kg/t on half of it
ii_m = E["mature"][0] + spend / (reach * TON); ii_f = E["first plant"][0] + spend / (reach * .02 * 10)
blind = E["first plant"][0] / P
avg = P * E["mature"][0] + (1 - P) * AU[0]
om_m = E["om"][0] + spend / (reach * 12.5); om_f = E["of"][0] + spend / (reach * .02 * 10)     # 0.5 Mt a year for 25 years
ex = [("(i) all three exist, mature", *E["mature"]), ("(i) all three exist, first plant", *E["first plant"]), ("(ii) tests first, build only if all pass, mature", ii_m, "", "", ""), ("(ii) tests first, build only if all pass, one first plant of 0.02 Mt a year for 10 years", ii_f, "", "", ""),
      ("(ii) first plant built without testing", blind, "", "", ""), ("(ii) what the place would pay on average: this design if it can be made, today's machine if not", avg, "", "", "")]
ex2 = [("Oman (i) all three exist, mature", *E["om"]), ("Oman (i) all three exist, first plant", *E["of"]), ("Oman (ii) tests first, mature, 0.5 Mt a year for 25 years", om_m, "", "", ""), ("Oman (ii) tests first, one first plant", om_f, "", "", "")]
out("expected.csv", ["case", "usd_per_net_t", "p10", "median", "p90", "pct_of_todays_cost"], [(a_, b_, *["none" if isinstance(z, float) and z > 1e8 else z for z in r_], 100 * b_ / (573. if a_[:4] == "Oman" else AU[0])) for a_, b_, *r_ in ex + ex2])
out("chances.csv", ["item", "value", "tag"], [("sheet can be made", PA, "A"), ("dilute release can be made", PB, "A"), ("deep tailings uptake exists", PC, "A"), ("all three", P, "D on A"), ("all three and a working pilot", reach, "D on A"),
     ("expected spending on tests and pilot, $ million", spend, "D on A"), ("tonnes the site could hold, Mt", TON, "D on A"), ("first to mature cost, works", val[cases[3][0]] / val[cases[2][0]], "D"), ("doublings at 10 % each", math.log(val[cases[3][0]] / val[cases[2][0]]) / -math.log(.9), "D on A"), ("yearly Mt built by then, from 0.02", .02 * 2 ** (math.log(val[cases[3][0]] / val[cases[2][0]]) / -math.log(.9)), "D on A")])
out("results.csv", ["case", "usd_per_net_t", "pct_of_607", "kg_sheet_per_yearly_t", "m2_sheet_per_yearly_t", "capital_usd_per_yearly_t", "pipe_spacing_m", "years_per_patch", "pressure_Pa", "kwh_per_t_blowing"], [tuple(float(z) if isinstance(z, (int, float)) else z for z in r) for r in res])
out("tree.csv", ["case", "line", "usd_per_net_t"], tree)
out("tests.csv", ["invention", "first bench test", "must_show", "cost_musd", "months"], [
 ("a. sheet", "Six resin chemistries cast as 0.5 mm sheets; 5,000 wet-dry cycles in a chamber with desert sunlight, dust and ozone, with outdoor twins", "under 1 part in 10,000 of capacity lost per cycle, 1 mol CO2 per kg within 2 h at 30 % humidity, a route to $8/kg", "1-2.5", "18-24"),
 ("b. release", "One 10 m2 covered frame over a closed gas loop, sprayed, in desert day and night", "1.5 % CO2 or more in the loop for two thirds of the charge, under 6 t of water lost per t of CO2, no vacuum, 4 cycles a day", "0.3-0.8", "9-12"),
 ("c. store", "Undisturbed 2 m cores of old brucite tailings fed damp 1.5 % CO2, then two pipes in the ground", "5 kg/t or more within a year beyond what was there, flow still above half its start, 1 kPa per 5 m or less", "0.4-1.0", "12-15")])
H = ["situation", "place", "class", "current_cost_usd_per_net_t", "current_cost_low", "current_cost_basis", "target_usd_per_net_t", "design", "maturity", "floor", "if_it_works", "expected", "ratio_floor", "ratio_works", "ratio_expected", "meets_if_it_works", "meets_expected", "main_limit"]
rr = []
for mat, w_, e_ in (("mature, all three inventions exist", cases[2][0], E["mature"][0]), ("first plant, all three inventions exist", cases[3][0], E["first plant"][0]), ("mature, chance that they can be made counted", cases[2][0], ii_m), ("first plant, chance that they can be made counted", cases[3][0], ii_f)):
    f_ = val[cases[1][0]]; rr.append(("australia", "Mount Keith, Western Australia", "A", AU[0], AU[1], "common baseline: machine at design, inland Australia [N]", .03 * AU[0], "resin sheets over tailings (three inventions)", mat, f_, val[w_], e_, f_ / AU[0], val[w_] / AU[0], e_ / AU[0], "no" if val[w_] > .03 * AU[0] else "yes", "no" if e_ > .03 * AU[0] else "yes", "pipes: how easily tailings let gas through and how much they take; then sheets"))
for mat, w_, e_ in (("mature, all three inventions exist", om["mature"], E["om"][0]), ("first plant, all three inventions exist", om["first plant"], E["of"][0]), ("mature, chance that they can be made counted", om["mature"], om_m), ("first plant, chance that they can be made counted", om["first plant"], om_f)):
    f_ = om["floor"]; rr.append(("oman", "Hajar mountains, Oman", "A", 573., 304., "common baseline: machine at design [N]", 17.19, "the same sheets over peridotite broken and stacked for them", mat, f_, w_, e_, f_ / 573, w_ / 573, e_ / 573, "no", "no", "rock work and sheets"))
out("ratios.csv", H, rr)
LH = "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(",")
led = []
for v_, x_, lo_, sc in (("current cost (T3)", AU[0], AU[1], ""), ("floor (T3), physics and bought goods only", val[cases[0][0]], val[cases[0][0]], .075), ("floor (T3), every line at its best price", val[cases[1][0]], val[cases[1][0]], .075), ("if it works (T3), mature", val[cases[2][0]], val[cases[1][0]], .075), ("if it works (T3), first plant", val[cases[3][0]], val[cases[1][0]], .02),
                    ("expected (E20), mature, inventions exist", E["mature"][0], E["mature"][1], .075), ("expected (E20), first plant, inventions exist", E["first plant"][0], E["first plant"][1], .02), ("expected (E20), mature, chance of inventing counted", ii_m, "", .075), ("expected (E20), first plant, chance of inventing counted", ii_f, "", .02)):
    led.append(("invent (T3), resin sheets over tailings, Mount Keith", v_, "AI calculation", 2025, "", "", float(x_), float(lo_) if lo_ else "", "A", sc, "capital 7.5 %, upkeep, sheets, water, power, pipes, staff, monitoring, net factor", ("no site, owner or permit" if v_[:3] == "cur" or x_ > 100 else "PAPER CASE: none of the three inventions exists; no site agreement or permit") + "; nothing measured", "pipes: how easily tailings let gas through and how much they take; then sheets", "sources.csv", "A,D,N,S,U"))
for v_, x_, lo_ in (("current cost (T3)", 573., 304.), ("floor (T3), every line at its best price", om["floor"], om["floor"]), ("if it works (T3), mature", om["mature"], om["floor"]), ("if it works (T3), first plant", om["first plant"], om["floor"]), ("expected (E20), mature, inventions exist", *E["om"][:2]), ("expected (E20), first plant, inventions exist", *E["of"][:2]), ("expected (E20), mature, chance of inventing counted", om_m, ""), ("expected (E20), first plant, chance of inventing counted", om_f, "")):
    led.append(("invent (T3), resin sheets over broken peridotite, Oman", v_, "AI calculation", 2025, "", "", float(x_), float(lo_) if lo_ else "", "A", "" if v_[:3] == "cur" else .5 if "first" not in v_ else .02, "capital 7.5 %, upkeep, sheets, water, power, rock, staff, monitoring, net factor", ("no site, owner or permit" if v_[:3] == "cur" or x_ > 100 else "PAPER CASE: none of the three inventions exists; no site agreement or permit") + "; nothing measured", "rock work and sheets", "sources.csv", "A,D,N,S,U"))
out("ledger.csv", LH, led)
if __name__ == "__main__":
    for r in res: print([g(z) if not isinstance(z, str) else z for z in r])
    for r in alt: print(r[0], g(r[1]))
    for r in ex + ex2: print([g(z) if not isinstance(z, str) else z for z in r])
