#!/usr/bin/env python3
"""Hot dry desert: how far below today's cost can an air-capture design go? (test T3, 3 % of current cost)
Standard library, deterministic (seed 20261231), 200,000 draws, no network. 2025 USD per NET tonne, class A,
capital charged at 7.5 % a year (house rule), no credits or revenue. AI desk model; nothing measured.
Tags: S source opened, N sibling note, D derived, A assumed or judged, U unverified."""
import csv, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
SEED, N = 20261231, 200_000
CRF = 0.075
IDC = 1.0556 ** 1.5 - 1
SFF = 0.0556 / (1.0556 ** 25 - 1)
CAPF = (1 + IDC) * (CRF + 0.10 * SFF)  # checker: same interest-during-construction and closure charge as C0
WORKS_U = 0.90      # checker: 'if it works' runs at design output, as C0 does
FULL = 1 / (0.90 * 44.01 / 40.30)  # t MgO on the ground per yearly t CO2 if 90 % reacts each year

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)

def sig(x, n=3):
    if x == math.inf:
        return "no removal"
    if x == 0:
        return "0"
    d = n - 1 - int(math.floor(math.log10(abs(x))))
    v = round(x, d)
    return str(int(v)) if v == int(v) else str(v)

def tri(rng, t):
    lo, mode, hi = t
    if hi == lo:
        return lo
    return rng.triangular(lo, hi, mode)

PLACES = {
 "oman": ("Oman, Hajar peridotite", "inland mountains, dry, peridotite under foot, gas available"),
 "gulf": ("Arabian Gulf coast (Saudi Arabia, Emirates)", "hot, humid in summer at the coast, cheap gas and sun, saline rock"),
 "atacama": ("Atacama, Chile", "driest, strongest sun, imported gas, no developed store"),
 "australia": ("Inland Australia (Moomba; Mount Keith tailings)", "dry, strong sun, one operating CO2 store (Moomba)"),
}

# ------------------------------------------------------------- C0: study's first hydroxide plant, adapted
# As in routes/machines_e20 (first_hyd): K installed $/(t/yr gross), om share, energy 5.25 GJ gas + 0.194 MWh
BASE_K = (1700, 3200, 4500)
SITE0 = {  # gas $/GJ, firm power $/MWh, water t/t, water $/m3, storage chain $/t, capacity factor u at design   [A]
 "oman":      dict(gas=(2.0, 3.5, 6.0),  power=(40, 60, 90), wt=(6, 9, 14),  wp=(1.0, 2.0, 4.0), chain=(15, 30, 60)),
 "gulf":      dict(gas=(1.25, 2.5, 5.0), power=(30, 50, 80), wt=(5, 8, 13),  wp=(0.6, 1.2, 2.5), chain=(12, 24, 35)),
 "atacama":   dict(gas=(8.0, 11.0, 15.0),power=(45, 65, 95), wt=(7, 10, 15), wp=(1.5, 3.0, 6.0), chain=(20, 45, 90)),
 "australia": dict(gas=(5.0, 8.0, 11.0), power=(50, 75, 110),wt=(6, 9, 14),  wp=(1.0, 2.5, 5.0), chain=(20, 30, 45)),
}
OM, CARBON, MRV0 = 0.04, 0.10, 3.5

def c0_lines(s, K, gas, power, wt, wp, chain, u=0.9):
    cap = K * (1 + IDC) * (CRF + 0.10 * SFF)
    nf = 1 - 0.06 - (0.194 + 0.10) * CARBON
    net = u * nf
    y = {"capital": cap, "upkeep, labour, tax, chemicals": OM * K, "gas": u * 5.25 * gas, "power": u * 0.194 * power,
         "water": u * wt * wp, "compression, transport, storage": chain * (0.6 + 0.4 * u), "monitoring, registry": MRV0 * net}
    return {k: v / net for k, v in y.items()}, nf

def c0(s):
    p = SITE0[s]
    mid = c0_lines(s, BASE_K[1], *(p[k][1] for k in ("gas", "power", "wt", "wp", "chain")))
    low = c0_lines(s, BASE_K[0], *(p[k][0] for k in ("gas", "power", "wt", "wp", "chain")))
    return mid, sum(low[0].values())

# check: the study's own first plant, E20 (failures counted) is $916 in routes/machines_e20
STUDY_FIRST_E20, STUDY_FIRST_SORBENT = 916, 2420

# ------------------------------------------------------------- designs. value: (best, mode, worst) per input
def T(a, b, c):
    return (a, b, c)

DNI = {"oman": 8.0, "gulf": 7.5, "atacama": 12.0, "australia": 9.5}  # GJ of direct sun per m2 mirror a year [A]
STORE = {"oman": T(12, 30, 60), "gulf": T(12, 24, 35), "atacama": T(20, 45, 90), "australia": T(20, 30, 45)}  # $/t [A; Moomba S]
WATERP = {"oman": T(0.8, 2.0, 4.0), "gulf": T(0.6, 1.2, 2.5), "atacama": T(1.5, 3.0, 6.0), "australia": T(1.0, 2.5, 5.0)}

def d1_inputs(s):
    uptake_mode = 15 if s == "gulf" else 10  # lab MgO beds, tilled daily: 2.2 dry to 12.5 at best moisture [S via serpentine_e20]; first run used 40 / 30
    return dict(
        gj=T(2.8, 5.0, 7.0),          # heat into the stone per t CO2; magnesite 2.67; hydrated carbonates, the product seen in the laboratory, about 4.1 [D]
        rec=T(0.70, 0.50, 0.35),      # share of mirror sunlight that reaches the stone [A]
        mir=T(80, 150, 250),          # mirror field, tower, receiver $/m2 [A]
        calc=T(60, 200, 500),         # day-only calciner, gas handling, $ per yearly t [A]
        upt=T(160, uptake_mode, 2),   # kg CO2 per m2 of bed a year; 160 is McQueen's assumption [S]
        mass=T(25, 76, 163),          # kg MgO lying on each m2; 76 is the 10 cm laboratory bed [S], 163 fits 160 kg/m2/y [D]
        first=T(10, 30, 60),          # first burning of the stone, $ per t MgO [A]
        bed=T(2, 8, 25),              # graded lined ground with water lines $/m2 [A]
        hand=T(3, 10, 25),            # spread, stir, collect, haul $/t CO2 [A]
        loss=T(0.03, 0.08, 0.20),     # stone lost per cycle; McQueen 5-10 % [S]
        stone=T(20, 80, 200),         # magnesite delivered $/t [A]
        wat=T(0.5, 3.0, 10.0),        # water t per t CO2 for wetting [A]
        wp=WATERP[s],
        crew=T(2, 8, 20), up=T(0.02, 0.035, 0.05),
        mwh=T(0.12, 0.25, 0.40),      # conveyors, day-only compression [D, A]
        pw=T(10, 20, 35),             # day-time solar power $/MWh; Gulf tariffs 10-16 [S]
        store=STORE[s], mrv=T(2, 4, 10),
        nf=T(0.96, 0.92, 0.82), own=T(1.1, 1.25, 1.4),
        u=T(0.92, 0.80, 0.45),        # delivered share of design output [A]
    )

def d1(s, d):
    mirror_m2 = d["gj"] / (d["rec"] * DNI[s])
    cap_mir = mirror_m2 * d["mir"] * d["own"] * CAPF / d["u"]
    cap_calc = d["calc"] * d["own"] * CAPF / d["u"]
    bed_m2 = 1000 / d["upt"]
    cap_bed = bed_m2 * d["bed"] * d["own"] * CAPF / d["u"]
    # checker: the magnesia lying in the beds has to be bought and burned once before the first tonne
    stock = max(d["mass"] / d["upt"], FULL)
    first = stock * (2.09 * d["stone"] + d["first"]) * CRF / d["u"]
    capital = (mirror_m2 * d["mir"] + d["calc"] + bed_m2 * d["bed"]) * d["own"]
    y = {"solar heat (mirror field)": cap_mir, "calciner": cap_calc, "carbonation beds": cap_bed, "first charge of magnesia": first,
         "handling the stone": d["hand"], "replacement stone": 1.92 * d["loss"] * d["stone"], "water": d["wat"] * d["wp"],
         "labour, upkeep": d["crew"] + d["up"] * capital / d["u"], "power": d["mwh"] * d["pw"],
         "transport, storage": d["store"], "monitoring, registry": d["mrv"]}
    return y, d["nf"], capital

def d2_inputs(s):
    humid = T(1.2, 1.8, 2.5) if s == "gulf" else T(1.0, 1.0, 1.4)   # penalty on sheet area where air is humid, dusty [A]
    return dict(
        sheet=T(80, 800, 1660),       # frames and sheets $ per yearly t; as routes/passive_e20 (first version used 500 without a reason); 325 aspirational, 2,950 practical [N]
        rel=T(100, 300, 600),         # wetting troughs, low-pressure suction, compressor to injection [N, A]
        humid=humid,
        resin=T(5.5, 40, 119),        # resin replacement $/t [N]
        wat=T(2, 10, 40),             # water t per t CO2 lost by evaporation [N 1.4-40]
        wp=WATERP[s],
        mwh=T(0.35, 0.55, 0.90),      # suction and compression [N, A]
        pw=T(10, 20, 35), crew=T(3, 10, 25), up=T(0.02, 0.04, 0.055),
        store=STORE[s], mrv=T(2, 4, 10), nf=T(0.95, 0.90, 0.80), own=T(1.1, 1.25, 1.4), u=T(0.90, 0.70, 0.35),
    )

def d2(s, d):
    sheet = d["sheet"] * d["humid"] * d["own"]
    rel = d["rel"] * d["own"]
    capital = sheet + rel
    y = {"sheets and frames": sheet * CAPF / d["u"], "release, suction, compressor": rel * CAPF / d["u"],
         "replacement resin": d["resin"], "water": d["wat"] * d["wp"], "labour, upkeep": d["crew"] + d["up"] * capital / d["u"],
         "power": d["mwh"] * d["pw"], "transport, storage": d["store"], "monitoring, registry": d["mrv"]}
    return y, d["nf"], capital

def d3o_inputs(s):
    return dict(
        quarry=T(4, 8, 15),           # quarry, crush, haul $/t rock [A]
        kwh=T(15, 30, 60),            # grinding kWh per t rock [A]
        pw=T(10, 20, 35),
        mill=T(1, 4, 10),             # mill capital and wear $/t rock [A]
        tend=T(1, 3, 8),              # spreading, wetting, turning over the years $/t rock [A]
        upt=T(0.40, 0.08, 0.01),      # t CO2 taken up per t rock within 15 years; full carbonation about 0.5 [D, A]
        wait=T(1.1, 1.5, 2.1),        # cost of paying now for tonnes that arrive over years at 7.5 % [D]
        mrv=T(3, 15, 60),             # proving uptake in open piles $/t CO2 [A]
        nf=T(0.95, 0.88, 0.70), own=T(1.1, 1.25, 1.4),
    )

def d3o(s, d):
    rock = {"quarry, crush, haul": d["quarry"], "grinding": d["kwh"] * d["pw"] / 1000 + d["mill"], "spread and tend": d["tend"]}
    y = {k: v * d["wait"] * d["own"] / d["upt"] for k, v in rock.items()}
    y["monitoring, registry"] = d["mrv"]
    return y, d["nf"], 0.0

# name, situation list, inputs, model, chance the core step fails (first plant), overrun (best, mode, worst), n
DESIGNS = {
 "D1 sun-fired stone loop": (("oman", "gulf", "atacama", "australia"), d1_inputs, d1, 0.50, T(1.0, 1.5, 2.5)),
 "D2 wet-release sheets into rock": (("oman", "gulf", "atacama", "australia"), d2_inputs, d2, 0.65, T(1.0, 1.6, 2.6)),
 "D3 one-way ground peridotite": (("oman",), d3o_inputs, d3o, 0.60, T(1.0, 1.0, 1.0)),
}
# D3 at Mount Keith: figures of routes/replication/tailings and routes/pruned_e20 [N], not recomputed here
MK = dict(floor=33, works=420, expected=706)

LATER = "floor and if it works: later (n-th) plant, n not estimated; expected: first plant"
VARIANT = {"if it works (T3)": "if it works (T3), later plant, n not estimated", "expected (E20)": "expected (E20), first plant"}

DRAW_LOW = {d1_inputs: 3.9, d3o_inputs: 0.03}   # 3.9 is the laboratory bed kept wet [S]; 0.03 [A]

def evaluate(s, fin, model, pfail, over):
    inp = fin(s)
    best = {k: v[0] for k, v in inp.items()}
    mode = {k: v[1] for k, v in inp.items()}
    if "u" in mode:
        mode["u"] = WORKS_U
    out = {}
    for tag, d in (("floor", best), ("works", mode)):
        y, nf, cap = model(s, d)
        out[tag] = ({k: v / nf for k, v in y.items()}, nf, cap)
    rng = random.Random(SEED)
    cost = tonnes = cost_m = tonnes_m = 0.0
    low = 0
    target = out["target"] = 0.03 * sum(c0(s)[0][0].values())
    for _ in range(N):
        d = {k: tri(rng, (min(v[0], v[2]), v[1], max(v[0], v[2]))) for k, v in inp.items()}
        if "upt" in inp:   # checker: uptake spans a factor of 40-80, so it is drawn on a log scale
            lo, mo, hi = sorted(inp["upt"])
            lo = max(lo, DRAW_LOW[fin])   # lower uptakes are the failures already counted by pfail
            d["upt"] = math.exp(tri(rng, (math.log(lo), math.log(mo), math.log(hi))))
        y, nf, cap = model(s, d)
        c = sum(y.values())
        o = tri(rng, over)
        dead = rng.random() < pfail
        spent = rng.uniform(0.5, 1.0)
        # first plant: overrun on capital lines; if the core step fails the sunk capital is lost
        cap_y = cap * CAPF / d["u"] if cap else 0.0
        cost_m += c
        tonnes_m += nf
        if c / nf <= target:
            low += 1
        if dead:
            cost += ((cap_y * o + y.get("first charge of magnesia", 0.0)) * spent) if cap else c * 0.5 * spent
        else:
            cost += c + cap_y * (o - 1)
            tonnes += nf
    out["expected"] = cost / tonnes
    out["mature"] = cost_m / tonnes_m
    out["p_target"] = low / N
    return out

def main():
    base_rows, tree_rows, ratios, results, ledger, inputs = [], [], [], [], [], []
    for s, (place, _) in PLACES.items():
        (mid, nf), lowc = c0(s)
        C = sum(mid.values())
        for k, v in mid.items():
            base_rows.append([s, place, k, sig(v), sig(0.03 * v)])
        base_rows.append([s, place, "TOTAL (C0 as designed)", sig(C), sig(0.03 * C)])
        base_rows.append([s, place, "TOTAL, every input at low end", sig(lowc), sig(0.03 * lowc)])
    for name, (places, fin, model, pfail, over) in DESIGNS.items():
        for s in places:
            place = PLACES[s][0]
            (mid, _), lowc = c0(s)
            C = sum(mid.values())
            o = evaluate(s, fin, model, pfail, over)
            fl, wk = sum(o["floor"][0].values()), sum(o["works"][0].values())
            ex = o["expected"]
            top = sorted(o["works"][0].items(), key=lambda kv: -kv[1])[:2]
            ratios.append([s, place, "A", sig(C), sig(lowc), "model: study first hydroxide plant at design, adapted", sig(0.03 * C),
                           name, LATER, sig(fl), sig(wk), sig(ex), sig(fl / C), sig(wk / C), sig(ex / C),
                           "yes" if wk <= 0.03 * C else "no", "yes" if ex <= 0.03 * C else "no", "; ".join(k for k, _ in top)])
            results.append([s, name, sig(fl), sig(wk), sig(o["mature"]), sig(ex), sig(o["p_target"], 2), pfail])
            for k, v in o["works"][0].items():
                tree_rows.append([s, name, k, sig(o["floor"][0][k]), sig(v)])
            for k, v in fin(s).items():
                inputs.append([name, s, k, v[0], v[1], v[2]])
            for var, val in (("current cost (T3)", C), ("floor (T3)", fl), ("if it works (T3)", wk), ("expected (E20)", ex)):
                items = "capital at 7.5 %, energy, materials, water, labour, upkeep, transport, storage, monitoring, net factor"
                missing = ("PAPER CASE: no such plant; " if var != "current cost (T3)" and val <= 100 else "") + "nothing measured; permits; land-use consent"
                ledger.append(["desert capture from air (T3), %s" % place, "%s: %s" % (VARIANT.get(var, var), name), "AI simulation", 2025, "", "",
                               sig(val), sig(fl), "A", "", items, missing, "; ".join(k for k, _ in top), "desert_t3", "A,D,N,S"])
        # Mount Keith, from sibling notes
    (mid, _), lowc = c0("australia")
    C = sum(mid.values())
    ratios.append(["australia", "Mount Keith tailings, Western Australia", "A", sig(C), sig(lowc), "model, as above", sig(0.03 * C),
                   "PRESENT PRACTICE, not a design: tailings tilled 50 times a year at $80 a pass (floor: thinner lifts); superseded as a design by mineral_t3", "baseline method; idle mine", MK["floor"], MK["works"], MK["expected"],
                   sig(MK["floor"] / C), sig(MK["works"] / C), sig(MK["expected"] / C), "no", "no", "uptake gain unmeasured; mine idle"])
    write("c0_tree.csv", ["situation", "place", "line", "current_usd_per_net_t", "target_3pct_line"], base_rows)
    write("design_tree.csv", ["situation", "design", "line", "floor", "if_it_works"], tree_rows)
    write("ratios.csv", "situation,place,class,current_cost_usd_per_net_t,current_cost_low,current_cost_basis,target_usd_per_net_t,design,maturity,floor,if_it_works,expected,ratio_floor,ratio_works,ratio_expected,meets_if_it_works,meets_expected,main_limit".split(","), ratios)
    write("results.csv", ["situation", "design", "floor", "if_it_works", "mature_draws_no_failure", "expected_first_plant", "share_of_working_draws_at_target", "chance_core_step_fails"], results)
    write("inputs.csv", ["design", "situation", "input", "best", "mode", "worst"], inputs)
    write("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), ledger)

    # what would reach 3 %: apply named changes one after another to D1 (if it works)
    steps = [("beds take up 160 kg/m2/y on $2/m2 ground", dict(upt=160, bed=2)),
             ("calciner $60 per yearly t, mirrors $80/m2, 70 % to stone, 2.8 GJ", dict(calc=60, mir=80, rec=0.70, gj=2.8)),
             ("stone loss 3 % at $20 a tonne, water 0.5 t", dict(loss=0.03, stone=20, first=10, wat=0.5)),
             ("handling $3, crew $2, upkeep 2 %", dict(hand=3, crew=2, up=0.02)),
             ("power $10, full output, 10 % owner's costs, net 0.96", dict(pw=10, mwh=0.12, u=0.92, own=1.1, nf=0.96)),
             ("storage $7 and monitoring $1 (no source for either at these places)", dict(store=7, mrv=1))]
    rows = []
    for s in PLACES:
        d = {k: v[1] for k, v in d1_inputs(s).items()}
        d["u"] = WORKS_U
        C = sum(c0(s)[0][0].values())
        y, nf, _ = d1(s, d)
        rows.append([s, "central design", sig(sum(y.values()) / nf), sig(sum(y.values()) / nf / C), sig(0.03 * C)])
        for label, ch in steps:
            d.update(ch)
            y, nf, _ = d1(s, d)
            rows.append([s, label, sig(sum(y.values()) / nf), sig(sum(y.values()) / nf / C), sig(0.03 * C)])
    write("steps.csv", ["situation", "change_added", "cost_usd_per_net_t", "ratio_to_C0", "target"], rows)

    # physics and the one-way rock condition
    phys = [["heat to split MgCO3, GJ per t CO2", sig(117.6 / 44.01)], ["heat to split CaCO3, GJ per t CO2", sig(178 / 44.01)]]
    for s in PLACES:
        C = sum(c0(s)[0][0].values())
        b = {k: v[0] for k, v in d3o_inputs("oman").items()}
        per_rock = (b["quarry"] + b["kwh"] * b["pw"] / 1000 + b["mill"] + b["tend"]) * b["wait"] * b["own"]
        room = 0.03 * C * b["nf"] - b["mrv"]
        phys.append(["uptake t CO2 per t rock needed for one-way rock at 3 %%, best costs, %s" % s, sig(per_rock / room) if room > 0 else "none"])
        phys.append(["study first plant at design, $ per net t, %s" % s, sig(C)])
    phys.append(["study first plant, expected with failures (machines_e20) [N]", STUDY_FIRST_E20])
    phys.append(["ratio of D1 Atacama floor to the study's expected first plant", sig(evaluate_floor("atacama") / STUDY_FIRST_E20)])
    for s in PLACES:          # checker's rows
        C = sum(c0(s)[0][0].values())
        y, nf, _ = d1(s, {k: v[0] for k, v in d1_inputs(s).items()})
        bare = sum(y[k] for k in ("first charge of magnesia", "replacement stone", "water", "power", "transport, storage")) / nf
        phys.append(["D1 floor, bought-in lines only (stone, water, power, storage), %s" % s, sig(bare)])
        phys.append(["same, share of C0, %s" % s, sig(bare / C)])
        for label, ch in (("layer of 23 kg/m2 (3 cm) with unchanged uptake, never measured", dict(mass=23)),
                          ("uptake at the best laboratory figure, 12.5", dict(upt=12.5)),
                          ("uptake at the wet laboratory figure, 3.9", dict(upt=3.9)),
                          ("calciner $600 per yearly t", dict(calc=600)),
                          ("first charge of magnesia left out, as in the first version", dict(stone=0, first=0))):
            d = {k: v[1] for k, v in d1_inputs(s).items()}
            d["u"] = WORKS_U
            d.update(ch)
            y, nf, _ = d1(s, d)
            v = sum(y.values()) / nf + (1.92 * d["loss"] * 80 / nf if d["stone"] == 0 else 0)
            phys.append(["D1 if it works, %s, %s" % (label, s), sig(v)])
    b = {k: v[0] for k, v in d3o_inputs("oman").items()}
    for label, ch in (("uptake arriving evenly over 15 years", dict(wait=1.70)), ("uptake 0.08 t per t rock", dict(upt=0.08))):
        y, nf, _ = d3o("oman", dict(b, **ch))
        phys.append(["D3 floor, oman, %s" % label, sig(sum(y.values()) / nf)])
    write("checks.csv", ["quantity", "value"], phys)

def evaluate_floor(s):
    y, nf, _ = d1(s, {k: v[0] for k, v in d1_inputs(s).items()})
    return sum(y.values()) / nf

if __name__ == "__main__":
    main()
