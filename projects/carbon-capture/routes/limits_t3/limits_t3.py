#!/usr/bin/env python3
"""What physics and commodity prices allow for air capture, line by line. Standard library, no network.
2025 USD per net tonne of CO2 unless stated. Writes every CSV of this note."""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
R, T0, M = 8.314, 298.15, 0.04401
YEAR = 365.25 * 86400
CRF, UPKEEP = 0.075, 0.020
CHARGE = CRF + UPKEEP
def sig(x, n=3):
    if x is None: return ""
    if isinstance(x, str): return x
    if x == 0: return "0"
    if math.isinf(x): return "no removal"
    v = float(f"{x:.{n}g}")
    return f"{v:.{max(0, n - 1 - math.floor(math.log10(abs(v))))}f}" if abs(v) < 1e6 else f"{v:.0f}"
def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head)
        for r in rows: w.writerow([sig(c) if isinstance(c, float) else c for c in r])

# ---------- physics ----------
def g(y): return y * math.log(y) + (1 - y) * math.log(1 - y)
def wsep(f, y=420e-6):                       # kWh per t, pure CO2 at 1 atm
    y2 = y * (1 - f) / (1 - y * f)
    return R * T0 * ((1 - y * f) * g(y2) - g(y)) / (y * f) / M / 3600
def wcomp(p): return R * T0 * math.log(p) / M / 3600
WSEP, WCOMP = wsep(0.5), wcomp(150)
RHO_CO2 = 420e-6 * 101325 / (R * T0) * M      # kg/m3
V = 1000 / RHO_CO2 / 0.5                      # m3 air per t at half capture
FLOW = V / YEAR                               # m3/s per yearly t, running all year
def fan(dp, eta=0.65): return V * dp / eta / 3.6e6
def uptake(mm_s): return mm_s / 1000 * RHO_CO2 * YEAR   # kg/m2/y at full outdoor concentration

# ---------- analogue prices ----------
CPI14 = 1.35                                  # 2014-16 to 2025 construction/wage index [A]
FAN = 8456 / (161000 * 0.000471947) * 1.8 * 1.5    # $/(m3/s): Auburn list price; age 1.8, installation 1.5 [A]
TOWER = 80 * 1.5 / (8.34 / 0.075 * 0.000471947)    # $/(m3/s): EPA $80/gpm (2009), L/G = 1
PAD = 1900 / (23040 * 0.000471947)                 # $/(m3/s): greenhouse pad equipment
FILLV, FILLP = 0.213, 100.0                   # m3 per yearly t [N]; $/m3, top of $44-100 listing
POND = 3.4 * 1.6                              # $/m2, 2009 to 2025 [A]
SHELL = 50.0                                  # $ per yearly t [A]
K_AIR = FAN * FLOW + FILLV * FILLP + SHELL
CEMENT, CEM_PER_T = 86.0, (1 / 0.44) / 1.2     # $/t cement capacity; t cement line per t CO2 from CaCO3
K_REG = CEMENT * CEM_PER_T
K_COMP = 9.1 * 0.9 / CHARGE                   # from $9.1/t at free power, 1 Mt/y [N]
GAS_GJ = 5.25; KGAS = 1 + GAS_GJ * 0.0503     # extra CO2 caught from the kiln's own gas
E_COMP, E_FAN, E_KILN = 93.0, fan(25), 0.0503 * GAS_GJ * 64 / 44 * 220 + 30
WAGE = 55.7e3 * CPI14 * 1.45
def staff(mt): return max(10.0, 65 * (mt / 0.8) ** 0.5)
E_DIS = 25 * 2.5e6 / 3.6e6 / 0.8 + wcomp(25) / 0.75   # kWh/t, 25 t of water to 25 bar plus gas to 25 bar

# ---------- places ----------
# C0 mid, low, high, basis, maturity of basis; first-plant scale Mt/y; gas $/GJ; firm, sun/wind power $/MWh; share of year; physics power; water $/t CO2; dissolved storage possible; ground storage possible
WIND = 1000 * (1041 * CRF + 30) / (0.5 * 8766)
P = {
 "dry gas basin": dict(place="Ector County, Texas (STRATOS)", c0=(615, 520, 710), basis="documented plant, as designed (machines_e20)", mt=0.5, gas=1.15/1.055, firm=35, cheap=20, cf=0.28, water=1.8, dis=False, sal=True),
 "volcanic heat, cold and wet": dict(place="Hellisheidi, Iceland (Mammoth)", c0=(919, 627, 1580), basis="Orca as designed, the completed plant (geo_basalt_t3); high = Mammoth at full build, never completed", mt=0.036, gas=None, firm=35, cheap=30, cf=0.9, water=0.5, dis=True, sal=False),
 "humid industrial coast, small plant": dict(place="Shreveport, Louisiana (Heirloom)", c0=(916, 615, 916), basis="study's first-plant model (A); announced plant (3,400-4,500) is not built and not a baseline", mt=0.5, gas=3.3, firm=50, cheap=30, cf=0.25, water=0.5, dis=False, sal=True),
 "hot desert, cheap sun": dict(place="Ibri, Oman", c0=(916, 615, 916), basis="study's first-plant model (A); low = STRATOS as designed", mt=0.5, gas=3.0, firm=45, cheap=12.9, cf=0.28, water=1.8, dis=True, sal=True),
 "cold, very windy": dict(place="Cabo Negro, Magallanes, Chile", c0=(916, 615, 916), basis="study's first-plant model (A); low = STRATOS as designed", mt=0.5, gas=4.0, firm=60, cheap=WIND, cf=0.50, water=0.5, dis=False, sal=True),
}
# current cost, as designed, from the campaign's common table (replaces the values typed above)
with open(os.path.join(HERE, "..", "baseline_t3", "common_c0.csv"), newline="") as f:
    C0 = {r["situation"]: r for r in csv.DictReader(f)}
for name, key in (("dry gas basin", "permian"), ("volcanic heat, cold and wet", "iceland"), ("humid industrial coast, small plant", "gulf_us"), ("hot desert, cheap sun", "oman"), ("cold, very windy", "patagonia")):
    r = C0[key]
    P[name]["c0"] = (float(r["C0_middle"]), float(r["C0_low"]), float(r["C0_high"] or r["C0_middle"]))
    P[name]["basis"] = "../baseline_t3/common_c0.csv, row %s (%s, as designed)" % (key, r["note_kept"])
def options(p, first):
    """All combinations; each returns capital per yearly t, energy, k, storage etc."""
    unit = p["mt"] if first else 1.0; site = p["mt"] if first else 5.0
    s = unit ** -0.4; sc = unit ** -0.45
    out = []
    for heat in ("gas kiln", "electric, 25 % efficient", "electric, own source when it runs"):
        if heat == "gas kiln" and p["gas"] is None: continue
        for st in ("compressed", "dissolved"):
            if (st == "dissolved" and not p["dis"]) or (st == "compressed" and not p["sal"]): continue
            kg = KGAS if heat == "gas kiln" else 1.0
            part = heat.startswith("electric, own")
            over = 0.9 / p["cf"] if part else 1.0
            eta = 0.15 if first else 0.25
            k_air = K_AIR; k_reg = K_REG * s * over
            k_cmp = K_COMP * sc * kg * over * (0.4 if st == "dissolved" else 1)
            if p["place"].startswith("Cabo"): k_air -= FAN * FLOW
            kwh_air = 0 if p["place"].startswith("Cabo") else E_FAN
            kwh_sep = E_KILN if heat == "gas kiln" else WSEP / eta
            kwh_st = (E_COMP if st == "compressed" else E_DIS) * kg
            pw = p["cheap"] if part else p["firm"]
            gas = GAS_GJ * p["gas"] if heat == "gas kiln" else 0
            big = site >= 0.3
            if st == "compressed":
                stor = (2.1 + 0.3 if not first else ((1.2 + 3.0) / (site * kg) + 4.6 + 0.3 if big else 25.0)) * kg
            else: stor = (15.4 if big else 30.0) * kg
            mrv = 1.9 if not first else (2.7 if big else 8.0)
            lab = staff(site) * WAGE / (site * 1e6)
            cons = 1.0 + (0 if heat == "gas kiln" else 1.0) + FILLV * FILLP / 10 + p["water"]
            out.append(dict(heat=heat, st=st, K=(k_air, k_reg, k_cmp), en=((kwh_air, kwh_sep, kwh_st), pw, gas), stor=stor, mrv=mrv, lab=lab, cons=cons))
    return out
LINES = ["air contactor capital and upkeep", "regeneration capital and upkeep", "compressor capital and upkeep", "power: air", "power: separation", "power: compression or injection", "gas", "storage", "monitoring and registry", "labour", "water, chemicals, fill"]
def cost(o, first, km=1.0, u=None, em=1.0, om=1.0):
    u = u if u is not None else (0.84 if first else 0.90)
    nf = 0.95 if first else 0.97
    km = km * (1.4 if first else 1.0) if u is None else km
    cap = [k * km * CHARGE / u for k in o["K"]]
    (a, b, c), pw, gas = o["en"]
    e = [x * pw / 1000 * em for x in (a, b, c)]
    return [x / nf for x in cap + e + [gas * em, o["stor"] * om, o["mrv"] * om, o["lab"] * om / u, o["cons"] * om]]
def best(p, first):
    km = 1.4 if first else 1.0
    return min(options(p, first), key=lambda o: sum(cost(o, first, km=km, u=0.84 if first else 0.9)))
def simulate(o, first, n=200000):
    rng = random.Random(20261231); tc = tn = 0.0; per = []
    Ksum = sum(o["K"]) * CHARGE; (a, b, c), pw, gas = o["en"]; en = (a + b + c) * pw / 1000 + gas
    oth = o["stor"] + o["mrv"] + o["cons"]; nf = 0.95 if first else 0.97
    for _ in range(n):
        if first: km, u, em, om, dead = rng.triangular(1, 3, 1.4), rng.triangular(.35, .9, .7), rng.triangular(1, 2, 1.3), rng.triangular(.9, 1.5, 1.1), rng.random() < .15
        else: km, u, em, om, dead = rng.triangular(.85, 1.66, 1), rng.triangular(.8, .92, .9), rng.triangular(.95, 1.2, 1), rng.triangular(.9, 1.3, 1), rng.random() < .02
        if dead:
            tc += km * sum(o["K"]) * CRF * rng.uniform(.5, 1); per.append(math.inf); continue
        y = km * Ksum + u * em * en + om * (u * oth + o["lab"]); tc += y; tn += u * nf; per.append(y / (u * nf))
    per.sort()
    return tc / tn, per[n // 2], per[n // 10], per[9 * n // 10]

def meet(x, c, p, first):
    if x > .03 * c: return "no"
    return "arithmetic only: %d times the size of the plant it is compared with; no design" % round(5 / p["mt"]) if not first else "yes"
res, lines, ratios, led = [], [], [], []
keep = {}
for sname, p in P.items():
    c, lo, hi = p["c0"]; phys_kwh = WSEP + (wcomp(25) if (p["dis"] and not p["sal"]) else WCOMP)
    phys = phys_kwh * p["cheap"] / 1000
    for first in (True, False):
        o = best(p, first); km, u = (1.4, .84) if first else (1.0, .90)
        ln = cost(o, first, km=km, u=u); tot = sum(ln); ex, med, p10, p90 = simulate(o, first)
        keep[sname, first] = (o, ln, tot, ex)
        mat = "first plant" if first else "mature (1 Mt/y units, 5 Mt/y site)"
        res.append([sname, p["place"], mat, p["mt"] if first else 5.0, o["heat"], o["st"], phys, tot, ex, med, p10, p90, c * .03, lo * .03, tot / c, ex / c])
        for l, x in zip(LINES, ln): lines.append([sname, p["place"], mat, l, x, 100 * x / c, 100 * x / (0.03 * c), "yes" if x > .03 * c else "no", "yes" if x > .03 * lo else "no"])
        ratios.append([sname, p["place"], "A", float(c), float(lo), p["basis"], .03 * c, "yardstick at best mature-industry prices (PAPER CASE, no design)", mat, phys, tot, ex, phys / c, tot / c, ex / c, meet(tot, c, p, first), meet(ex, c, p, first), max(zip(ln, LINES))[1]])
        for v, val, low in (("floor (T3)", phys, phys), ("if it works (T3)", tot, phys), ("expected (E20)", ex, p10)):
            led.append(["limits_t3", f"{v}: {p['place']}, {mat}", "AI calculation", 2025, "", .95 if first else .97, val, low, "A", p["mt"] if first else 5.0, "physics floor: reversible work only" if "floor" in v else "capital, upkeep, energy, storage, monitoring, labour, water, chemicals", "PAPER CASE: no design or site; " + ("equipment, labour and storage all missing" if "floor" in v else "prices borrowed from other industries; oxygen plant, pellet plant, owner's costs and permits missing"), "shape and price of equipment", "see sources.csv", "D on S, N, U, A"])
    led.append(["limits_t3", f"current cost (T3): {p['place']}", "model" if "model" in p["basis"] else "rebuilt from documents", 2025, "", "", float(c), float(lo), "A", p["mt"], p["basis"], "", "capital", "machines_e20", "N"])
write("results.csv", ["situation", "place", "maturity", "scale_mt_per_yr", "energy_choice", "storage_choice", "physics_floor", "best_analogue_floor", "expected_if_built_at_those_prices", "median", "p10", "p90", "target_mid", "target_low", "analogue_ratio", "expected_ratio"], res)
write("lines.csv", ["situation", "place", "maturity", "line", "usd_per_net_t", "percent_of_current_cost", "percent_of_the_3pct_budget", "alone_over_3pct_of_middle", "alone_over_3pct_of_low_end"], lines)
write("ratios.csv", "situation,place,class,current_cost_usd_per_net_t,current_cost_low,current_cost_basis,target_usd_per_net_t,design,maturity,floor,if_it_works,expected,ratio_floor,ratio_works,ratio_expected,meets_if_it_works,meets_expected,main_limit".split(","), ratios)
write("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), led)

# ---------- line limits ----------
def levy(k): return k * CHARGE / 0.9
AIRT = V * 1.184 / 1000                       # t of air per t CO2
L = []
def add(*a): L.append(list(a))
add("air to handle, half captured", "million m3/t", V/1e6, "", "STRATOS design about three quarters captured", "D; 420 ppm, 25 C")
add("air to handle", "t air per t CO2", AIRT, "", "", "D")
add("air flow, all year", "m3/s per t/y", FLOW, "", "", "D")
add("fan work at 5 / 25 / 100 Pa, 65 % efficient", "kWh/t", "%s / %s / %s" % tuple(sig(fan(x)) for x in (5, 25, 100)), "farm tunnel fans, 20 cfm/W at 25 Pa: %s" % sig(V / (20 * .000471947) / 3.6e6), "about 72", "D; wattagnet (U); passive_e20 (N)")
add("fans only, installed", "$ per t/y", "none", sig(FAN * FLOW) + " (farm tunnel fans)", "", "auburn (S) x 1.8 age x 1.5 installation (A)")
add("complete cooling tower moving the same air", "$ per t/y", "none", sig(TOWER * FLOW) + f" = ${sig(levy(TOWER*FLOW))}/t", "contactor about 950 (STRATOS capital at the model's split)", "epa_tower (U excerpt); L/G = 1 from doe_tip (S)")
add("greenhouse pad equipment for the same air", "$ per t/y", "none", sig(PAD * FLOW), "", "aces (S); equipment price, life 5-8 years (U)")
for v in (5, 8, 10):
    dyn = .5 * 1.184 * v * v
    add(f"wind {v} m/s: pressure available; energy flux; opening needed at 0.4 x wind speed", "Pa; W/m2; m2 per t/y", f"{sig(dyn)}; {sig(dyn*v)}; {sig(FLOW/(.4*v))}", "", "", "D; 0.4 is A")
add("natural draft, 100 m tower, air 10 C warmer", "Pa; GJ heat/t", f"{sig(1.184*9.81*100*10/308)}; {sig(V*1.184*1005*10/1e9)}", "power-station tower: heat is free, tower is not", "", "D")
add("downdraft by evaporation, 10 C cooling", "t water/t", V*1.184*1005*10/2.45e6/1000, "", "", "D")
for nm, fl, t in (("large power-station tower, 26,000 m3/s", 26000, "U, ambiguous excerpt"), ("100 MW data centre, 130 cfm/kW", 130*.000471947*1e5, "schneider (U excerpt)"), ("coal-mine fan, 118 m3/s", 118, "N, U"), ("building, 10 m3/s", 10, "A")):
    add(f"air already moved: {nm}, half captured", "t CO2/y", fl * YEAR * RHO_CO2 * .5 / 1000, "", "saves fans and part of the shell only", "D on " + t)
add("most CO2 a surface can take: 10 mm/s air-side limit", "kg/m2/y", uptake(10), "", "", "D; 10 mm/s is A, rough outdoor ground reaches a few")
add("strong hydroxide film, 1.3 mm/s", "kg/m2/y", uptake(1.3), "", "", "D on N")
add("best passive tailings measured (Woodsreef, higher of two rates)", "kg/m2/y", 1.330 * 44 / 12, "", "", "woodsreef (U excerpt)")
for nm, c, t in (("tower fill, 210 m2/m3", 100/210, "$44-100/m3 marketplace (U)"), ("crushed rock heap, 5 cm, 72 m2/m3", 18.5*1.6/72, "$18.5/t crushed stone (U excerpt of USGS)"), ("lined, graded ground (heap-leach pad, US low)", 21.53*CPI14, "leach pad study Table 1 (S)"), ("unlined stirred pond (algae farm)", POND, "nrel_algae $34,000/ha, 2009 (U excerpt)"), ("field pass, farm rate", 46.5/1e4, "minerals (N)")):
    add(f"cost of surface: {nm}", "$/m2", "", c, "", t)
for nm, c, up in (("hydroxide film on tower fill", 100/210, uptake(1.3)*.75), ("hydroxide film on lined ground", 21.53*CPI14, uptake(1.3)), ("best measured tailings rate on lined ground", 21.53*CPI14, 1.33*44/12)):
    add(f"structure: {nm}", "$ per t/y", "", sig(c*1000/up) + f" = ${sig(levy(c*1000/up))}/t", "", "D")
for nm, kg, pr, t in (("soda once through (to bicarbonate)", 2.408, 150, "cycle (N, USGS)"), ("caustic soda once through, 0.8 mol/mol", 1.136, 400, "passive_e20 (N)"), ("quicklime once through (its own kiln CO2 ignored)", 1.274, 260, "cycle (N, USGS)"), ("olivine rock to carbonate, 85 % grade, full reaction, crushed-stone price", 140.7/88.02/.85, 18.5, "D on U"), ("the same rock at large-mine haul cost", 140.7/88.02/.85, 1.64, "minerals (N)")):
    add(nm, "$/t CO2", kg * pr, "", "", t)
add("fine grinding of that rock to 10 micrometres, $35/MWh", "$/t CO2", 10*22.1*(1/math.sqrt(10)-1/math.sqrt(1000))*140.7/88.02/.85*.035, "", "", "Bond law, index 22.1 (U excerpt); power only")
inv = 1000 / (44 * 8 * 365 * .9 / 1000)
add("amine or resin in use, 1 mol/kg a cycle, 8 cycles a day", "kg per t/y", inv, "", "", "D on A")
for life, pr in ((3, 27), (3, 5), (10, 5)): add(f"its replacement, {life} years, ${pr}/kg", "$/t", inv/life*pr, "", "7.5 kg/t x $27 = 203" if pr == 27 else "", "D on N, A")
add("reversible separation; compression to 150 atm", "kWh/t", f"{sig(WSEP)}; {sig(WCOMP)}", "", "separation alone about 2,500 by the House rule (400 kJ/mol)", "D; house (S abstract)")
add("second-law efficiency of mature separations", "%", 100.0, "oxygen from air 19-23; seawater desalination 25-33; distillation 11; absorption and stripping 50", f"House rule: {sig(100*WSEP/(400/44.01*1000/3.6))}", "tse, aip (S); cussler (U excerpt); D")
for tc in (80, 100, 150, 300, 900):
    T = tc + 273.15; q = WSEP * 3.6e-3 / (1 - T0/T)
    add(f"least heat at {tc} C for separation", "GJ/t", q, "", "", "D, Carnot")
add("heat to split limestone", "GJ/t", 178/44.01, "5.25 (design)", "", "D; passive_e20 (N)")
for pr, w in ((1.09, "Waha 2025 average"), (3.5, "design price")): add(f"kiln gas at ${pr}/GJ ({w})", "$/t", 178/44.01*pr, GAS_GJ*pr, "", "waha (S); N")
for pr, w in ((10.4, "record Saudi solar"), (12.9, "2025 Saudi contracts"), (WIND, "wind, half-time running, $1,041/kW"), (35, "firm, low"), (67, "firm, middle")):
    add(f"power at ${sig(float(pr))}/MWh ({w}): reversible; at 25 % separation and real compression", "$/t", (WSEP+WCOMP)*pr/1000, (WSEP/.25+E_COMP)*pr/1000, "", "saudi (U excerpt); irena (S); N")
KB = (WSEP/.25+E_COMP)*(45-12.9)/1000/(CHARGE*(1/.28-1/.9))
add("dearest equipment worth running on sun hours only (sun $12.9, firm $45)", "$ per t/y", KB, "", "STRATOS 3,600", "D")
add("compress, pipe and inject, 1 Mt/y", "$/t stored", WCOMP*.0104, "17.3 (low end)", "17-39", "ancillary (N)")
add("compressor alone at free power, 1 Mt/y", "$/t", 0.0, 9.1, "", "ancillary (N)")
add("dissolve in water and inject into basalt", "$/t", "", "15.4 (EUR 13, promoter's figure); 25 a tonne of mixed gas at Hellisheidi", "", "coda, gunnarsson (U excerpts)")
add("store in place, registry and monitoring, 1 Mt/y; 0.1 Mt/y", "$/t", "", "2.1; 8.3 (low ends)", "6.0; 14.4", "ancillary (N)")
add("labour, 65 people at 0.8 Mt/y (Waggaman ammonia)", "$/t", "", 65*WAGE/.8e6, "", "waggaman (S); loaded wage A")
add("labour, 10 people at 17,000 t/y", "$/t", "", 10*WAGE/17000, "", "D on A")
add("water, 5 t at seawater desalination price", "$/t", "", 5*.365, "", "dewa (U excerpt); 5 t is A")
add("plant capital: ammonia, 0.8 Mt/y", "$ per t/y", "", 850/.8*CPI14, "3,600", "waggaman (S), indexed")
add("plant capital: Indian cement", "$ per t/y", "", "86-119", "3,600", "cement (U excerpts)")
add("plant capital: seawater desalination", "$ per t water/y", "", 914e6/(180e6*.004546*365.25), "", "dewa (U excerpt)")
write("limits.csv", ["line", "unit", "physical_floor", "best_mature_analogue", "todays_plant", "source_and_tag"], L)

# ---------- 3 % specification ----------
S = []
def spec(target, name):
    rev = target * .97
    store, mrv, lab, cons = 2.4, 1.9, 1.5, 1.5
    en = (WSEP / .33 + 90) * .0129
    left = rev - store - mrv - lab - cons - en; K = max(0, left) * .9 / CHARGE
    S.append([name, "gas, compressed and buried", target, "energy", f"{sig(WSEP/.33+90)} kWh at $12.9/MWh, running all year", en, "desalination's efficiency; that power price is sun hours only", "inside physics, outside industry"])
    S.append([name, "", target, "storage, pipe, registry", "5 Mt/y hub", store + mrv, "large sites in one model; registry fee at 1 Mt", "inside industry, favourable end"])
    S.append([name, "", target, "labour; water and chemicals", "about 70 people at 5 Mt/y; sorbent under $1/t", lab + cons, f"Waggaman ${sig(65*WAGE/.8e6)}/t", "outside industry at this size"])
    S.append([name, "", target, "WHOLE PLANT, compressor included", f"${sig(K)} per yearly t installed", left, f"compressor alone ${sig(K_COMP)} (stripped) ; cement $86; ammonia ${sig(850/.8*CPI14)}; STRATOS 3,600", "inside physics, outside industry"])
    for rock, nm in ((0.0, "gas-free, rock already in place"), (140.7/88.02/.85*(1.64+1.0), "gas-free, fresh rock mined, hauled, not ground")):
        l2 = rev - 2.1 - 1.5 - rock - 1.0; pad = 21.53 * CPI14; K2 = max(0, l2) * .9 / CHARGE
        S.append([name, nm, target, "ground, structure and working it", f"${sig(K2)} per yearly t; on a lined pad needs {sig(1000*pad/K2)} kg/m2/y, as an unlined pond {sig(1000*POND/K2)}, on $1/m2 ground {sig(1000/K2)}", l2, f"best measured passive tailings {sig(1.33*44/12)}; hydroxide film {sig(uptake(1.3))}; air-side limit {sig(uptake(10))} kg/m2/y", ("lined pad: outside physics; " if 1000*pad/K2 > uptake(10) else "lined pad: inside physics, beyond a hydroxide film; ") + "unlined pond: " + ("within a hydroxide film rate" if 1000*POND/K2 <= uptake(1.3) else "beyond a hydroxide film") + "; $1/m2 ground: " + ("within the best tailings rate, which is not additional" if 1000/K2 <= 1.33*44/12 else "beyond the best tailings rate")])
for s, p in P.items():
    if s in ("dry gas basin", "hot desert, cheap sun", "volcanic heat, cold and wet"): spec(.03 * p["c0"][0], p["place"])
for s, p in P.items():
    if s in ("dry gas basin", "hot desert, cheap sun", "volcanic heat, cold and wet"):
        for end, c0 in (("middle", p["c0"][0]), ("low", p["c0"][1])):
            for pw in (12.9, float(p["firm"])):
                left = .03*c0*.97 - 2.4 - 1.9 - 1.5 - 1.5 - (WSEP/.33+90)*pw/1000
                S.append([p["place"], "gas; %s end of current cost; power $%s" % (end, sig(pw)), .03*c0, "WHOLE PLANT, compressor included", ("$%s per yearly t installed" % sig(left*.9/CHARGE)) if left > 0 else "no plant at any price", left, "cement $86-119; ammonia $%s; STRATOS 3,600" % sig(850/.8*CPI14), "inside physics, outside industry" if left > 0 else "energy and fixed lines alone exceed the target"])
write("spec.csv", ["place", "storage_kind", "target_usd_per_net_t", "line", "needed", "budget_usd_per_gross_t", "best_mature_number", "verdict"], S)

# ---------- single lines against the 3 % budget ----------
ONE = [("STRATOS capital alone, as designed", 3600*.115/.81), ("caustic soda once through", 1.136*400), ("soda ash once through", 2.408*150), ("quicklime once through", 1.274*260), ("amine, today's use and price", 7.5*27), ("hydroxide film on lined ground", levy(21.53*CPI14*1000/uptake(1.3))), ("10 people at 17,000 t/y", 10*WAGE/17000), ("power, firm at $67, 25 % separation", (WSEP/.25+E_COMP)*.067), ("crushed stone at its US price, 1.9 t", 140.7/88.02/.85*18.5), ("compress and inject 1 Mt/y, kiln CO2 included", 17.3*KGAS), ("power, firm at $35, 25 % separation", (WSEP/.25+E_COMP)*.035), ("a complete cooling tower for the air", levy(TOWER*FLOW)), ("kiln gas at $3.5/GJ", GAS_GJ*3.5), ("one Indian cement line as the kiln", levy(K_REG)), ("amine lasting 3 years at $5/kg", inv/3*5), ("compressor at free power, kiln CO2 included", 9.1*KGAS), ("65 people at 0.8 Mt/y", 65*WAGE/.8e6), ("registry and monitoring, 0.1 Mt/y", 8.3), ("farm fans, fill and shell", levy(K_AIR)), ("reversible energy at $35", (WSEP+WCOMP)*.035), ("water, 5 t desalinated", 5*.365)]
write("single_lines.csv", ["line", "usd_per_t"] + [p["place"].split(",")[0] + " (target %s)" % sig(.03*p["c0"][0]) for p in P.values()], [[l, x] + ["over" if x > .03*p["c0"][0] else "under" for p in P.values()] for l, x in ONE])
# ---------- sensitivity of the mature yardstick, Ector County ----------
def tweak(**kw):
    p = dict(P["dry gas basin"]); o = [q for q in options(p, False) if q["heat"] == "gas kiln"][0]; K = list(o["K"]); en = [list(o["en"][0]), o["en"][1], o["en"][2]]; st, lab = o["stor"], o["lab"]
    if "reg" in kw: K[1] = kw["reg"]
    if "contactor" in kw: K[0] = kw["contactor"]
    if "up" in kw: K = [x*(CRF+kw["up"])/CHARGE for x in K]
    if "whole" in kw: K = [kw["whole"], 0, 0]
    if "half" in kw: K = [x/2 for x in K]
    if "air" in kw: K[0] = kw["air"]; en[0][0] = 0
    if "gas" in kw: en[2] = GAS_GJ*kw["gas"]
    if "stor" in kw: st = kw["stor"]*KGAS
    if "site" in kw: lab = staff(kw["site"])*WAGE/(kw["site"]*1e6)
    return sum(cost(dict(o, K=tuple(K), en=(tuple(en[0]), en[1], en[2]), stor=st, lab=lab), False, km=1.0, u=.9))
SE = [("as published", tweak()), ("regeneration at $119/t cement", tweak(reg=119*CEM_PER_T)), ("regeneration at a small Chinese lime works ($40M for 600 t/d)", tweak(reg=40e6/(600*365)*1.274)), ("whole plant at the ammonia plant's capital", tweak(whole=850/.8*CPI14)), ("all capital halved", tweak(half=1)), ("air contactor free, no fans", tweak(air=0)), ("gas free", tweak(gas=0)), ("gas at $3.5/GJ", tweak(gas=3.5)), ("storage at the low end of the blind rebuild ($5.2)", tweak(stor=5.2)), ("1 Mt/y site crew instead of 5", tweak(site=1.0)), ("contactor at a complete cooling tower's price", tweak(contactor=TOWER*FLOW)), ("upkeep 4 % of capital instead of 2", tweak(up=0.04))]
write("sensitivity.csv", ["change, mature yardstick in Ector County", "usd_per_net_t", "percent_of_current_cost"], [[a, b, 100*b/P["dry gas basin"]["c0"][0]] for a, b in SE])
# ---------- giving lines away, mature ----------
G = []
for s, p in P.items():
    o, ln, tot, ex = keep[s, False]; left, gone = tot, []
    G.append([s, p["place"], "nothing", tot, 100*tot/p["c0"][0]])
    for x, l in sorted(zip(ln, LINES), reverse=True):
        if left <= .03*p["c0"][0]: break
        left -= x; gone.append(l); G.append([s, p["place"], "; ".join(gone), left, 100*left/p["c0"][0]])
write("giveaway.csv", ["situation", "place", "lines_made_free", "left_usd_per_net_t", "percent_of_current_cost"], G)
if __name__ == "__main__":
    for r in res: print([sig(x) if isinstance(x, float) else x for x in r])
    for s in keep: print(s, [sig(x) for x in keep[s][1]])
    for r in SE + ONE: print(r[0], sig(r[1]))
    for r in S: print([sig(x) if isinstance(x, float) else x for x in r])
    for r in G: print([sig(x) if isinstance(x, float) else x for x in r])
