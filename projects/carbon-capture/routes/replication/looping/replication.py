"""Blind rebuild: oxide looping with ambient weathering. 2025 USD per net tonne CO2.
Evidence tags: [S] source opened (see sources.csv), [D] derived here, [A] assumed, [U] unverified."""
import csv, math, os

CASES = ("documented", "central", "best")
def P(d, c, b):
    return dict(zip(CASES, (d, c, b)))

CRF = 0.075                      # [S] CONVENTIONS.md
UTIL = 0.90                      # [S] McQueen 2020 table 1; Keith 2018
NET_T = 1.0e6                    # net t CO2 per year
# --- kiln island: Keith 2018 table 3, direct field cost, M$2016 [S]
# calciner-slaker, air separation, compressor, fines filter, other equipment, buildings, transformer
EARLY = (77.7, 54.3, 19.9, 30.9, 102.9, 6.7, 19.8)
NTH = (63.6, 46.7, 15.5, 24.8, 77.0, 5.8, 16.7)
TPC_EARLY = 1126.8 / 697.7       # [S] total project cost / direct field cost
TPC_NTH = 779.5 / 510.1          # [S]
KEITH_KILN_CO2 = 0.98e6 * 1.48   # [S][D] t CO2/yr through the calciner (air + gas, ratio 0.48)
ESC = 1.40                       # [U] plant cost index 2016 to 2025, recalled, not opened
def kiln_capex_per_t(block, ratio, drop_asu=False):
    s = sum(block) - (block[1] if drop_asu else 0.0)
    return s * ratio * ESC * 1e6 / KEITH_KILN_CO2   # $ per (t CO2/yr)

# --- Ca(OH)2 layer diffusion, Abanades group 2022 (Fick law) [S]
D_CO2, TAU, EPS = 1.6e-5, 1.29, 0.71          # m2/s, -, porosity
RHO = 29900.0                                 # mol Ca(OH)2 per m3 solid
C_CO2 = 420e-6 * 101325 / (8.314 * 293.15)    # mol/m3 [D]
def layer(h, X, derate):
    """days to carbonate a still layer of thickness h, and kg CO2/m2/yr [D]."""
    load = RHO * (1 - EPS)                    # mol Ca per m3 of layer
    eps_c = 1 - (1 - EPS) * (1 + X * (36.9 / 33.4 - 1))   # [U] molar volumes
    k = 2 * D_CO2 * (eps_c / TAU) * C_CO2 / (load * X)    # m2/s
    days = derate * h * h / k / 86400
    flux = h * load * X * 0.044 * 365 / days
    return days, flux

TRAY_X = 0.30                    # [S] Paulsen 2025: 10 mm tray barely reaches 30% after seven days, ~81% humidity, covered
# [D from S] Keith plant A: calciner gas per t of CO2 leaving the plant. x = pellet CO2 per air t, including captured turbine CO2
_x = (1 + 0.9 * 0.0561 * 8.81) / (1 + 0.9 * 0.0561 * 5.25)
KEITH_HEAT = 5.25 * _x / 1.48

def CA(**o):
    d = dict(
        chem="Ca",
        X=P(0.60, 0.75, 0.90),          # [S] 0.6 at 52% RH, 0.85-0.9 high grade; ~0.75 in 2 mm layers (Paulsen 2025)
        h=P(0.01, 0.01, 0.02), derate=P(3.0, 2.0, 1.5),   # [A] weather and scale-up slowdown on the lab law
        flux=None,
        dH=P(4.05, 4.05, 4.05),         # [S] 178 kJ/mol CaCO3
        dHh=P(2.36, 2.36, 2.36),        # [U] Ca(OH)2 dehydration 104 kJ/mol, per t CO2
        sens=P(1.7, 1.7, 1.7),          # [S] GJ/t CO2 to heat CaCO3 20-850 C (Paulsen)
        rec=P(0.3, 0.5, 0.7), eff=P(0.80, 0.85, 0.90),    # [A] heat recovery, kiln efficiency
        L=P(0.05, 0.03, 0.01),          # [A] solid lost or spent per cycle (McQueen uses 5-10% per annual cycle)
        rock=P(30.0, 20.0, 12.0),       # $/t stone; USGS 2024 average 17.50 [S]
        rockM=100.09, solidM=74.09, carbM=100.09)
    d.update(o); return d

def MGO(**o):
    d = CA(chem="Mg",
        X=P(0.18, 0.50, 0.90),          # [S] Rausis 2022: 3-18%/yr at 10 cm; 0.9 is McQueen's assumption
        flux=P(2.2, 5.0, 12.5),         # [S] kg CO2/m2/yr measured range, five months; central [A]
        dH=P(2.68, 2.68, 2.68),         # [S][D] 118 kJ/mol MgCO3
        dHh=P(1.84, 1.84, 1.84),        # [U] brucite dehydration 81 kJ/mol
        sens=P(1.3, 1.3, 1.3),          # [A] lower calcination temperature
        L=P(0.10, 0.07, 0.05),          # [S] McQueen 5-10% per cycle
        rock=P(70.0, 50.0, 30.0),       # $/t magnesite; McQueen capex implies 50 [D]
        rockM=84.31, solidM=58.32, carbM=84.31)
    d.update(o); return d

COMMON = dict(
    cf=P(0.90, 0.95, 0.98),            # [A] kiln CO2 capture
    gas=P(6.0, 4.5, 3.0),              # $/GJ; McQueen and Keith 3.5 [S]
    upg=P(0.013, 0.008, 0.004),        # [A] t CO2e/GJ upstream gas
    pw=P(90.0, 70.0, 40.0),            # $/MWh [A] (McQueen 60 [S])
    ci=P(0.35, 0.20, 0.02),            # t CO2e/MWh [A]
    pad=P(15.0, 8.0, 2.0),             # $/m2 lined or compacted weathering ground incl. drainage [A]
    land=P(1.6, 0.8, 0.34),            # $/m2 [S] McQueen farm land 1390-6430 $/acre
    hand=P(6.0, 4.0, 2.0),             # $/t solid per cycle: spread, stir, collect, haul [A]
    dust=P(10.0, 5.0, 1.0),            # $/t air CO2: wind, rain, dust control [A]
    solids_plant=P(200e6, 120e6, 60e6),  # hydrator, conveyors, silos, screens [A]
    store=P(25.0, 18.0, 12.0),         # $/t stored, transport + injection; McQueen cites 9-20 [S]
    mrv=P(8.0, 4.0, 2.0),              # $/net t [A]
    constr=P(0.03, 0.02, 0.01),        # t CO2e per net t, construction and diesel [A]
    owner=P(0.10, 0.07, 0.05), idc=P(0.10, 0.07, 0.05),   # [A]
    taxins=P(0.02, 0.015, 0.01),       # per year of capital [A]
    closure=P(0.004, 0.003, 0.002),    # per year of capital [A]
    water=P(2.0, 1.0, 0.5))            # $/t air CO2 [A]; 0.7 t water/t (Paulsen) [S]
KILN = P((EARLY, TPC_EARLY), (tuple((a + b) / 2 for a, b in zip(EARLY, NTH)), (TPC_EARLY + TPC_NTH) / 2), (NTH, TPC_NTH))

def run(spec, case, electric=False, crf=CRF, **ov):
    v = {k: (x[case] if isinstance(x, dict) else x) for k, x in {**COMMON, **spec}.items()}
    v.update(ov)
    X = v["X"]
    if v["chem"] == "Ca":
        days, flux = layer(v["h"], X, v["derate"])
        if v.get("tray_moist"):    # independent check: anchor to the 1 cm covered tray, stretched by moist share of the year
            days = 7 * (X / TRAY_X) ** 2 / v["tray_moist"]
            flux = v["h"] * RHO * (1 - EPS) * X * 0.04401 * 365 / days
    else:
        flux, days = v["flux"], 365.0
    cycles = 365.0 / days
    # all quantities below are per tonne CO2 taken up from air by the spread solid
    rock = v["L"] * v["rockM"] / (44.01 * X)                 # t make-up stone
    mk_co2 = rock * 44.01 / v["rockM"]
    q = (v["dH"] + (1 - X) / X * v["dHh"] + v["sens"] * (1 - v["rec"]) / X ** 0.5
         + mk_co2 * (v["dH"] + v["sens"] * (1 - v["rec"]))) / v["eff"]   # GJ
    fuel = 0.0 if electric else q
    flow = 1 + mk_co2 + fuel * 0.0561                       # [D] t CO2 leaving the kiln
    stored = v["cf"] * flow
    mwh = 0.132 * stored + 0.02 + (q / 3.6 if electric else fuel * 0.08 * 0.238)  # [S] 132 kWh/t, 238 kWh/t O2
    net = 1 - (1 - v["cf"]) * flow - fuel * v["upg"] - mwh * v["ci"] - v["constr"]
    feasible = net > 0.2       # below this the plant barely removes anything: no cost is quoted
    air = NET_T / max(net, 0.2)
    solids = (v["solidM"] + X * v["carbM"] + (1 - X) * v["solidM"]) / (44.01 * X)  # t spread + t collected
    area = air * 1000 / flux                                 # m2
    block, ratio = KILN[case]
    kcap = kiln_capex_per_t(block, ratio, electric) * flow * air / UTIL * v.get("esc", ESC) / ESC
    if v.get("heat_scaled"):   # independent check: calciner and oxygen plant follow heat duty, not CO2 flow
        hot = (block[0] + (0 if electric else block[1])) * ratio * v.get("esc", ESC) * 1e6 / KEITH_KILN_CO2 * flow * air / UTIL
        kcap += hot * max(0.0, q / flow / KEITH_HEAT - 1)
    cap = {"kiln_island": kcap, "solids_plant": v["solids_plant"],
           "weathering_ground": area * v["pad"], "land": area * v["land"],
           "first_charge": air / cycles * v["rockM"] / (44.01 * X) * v["rock"]}
    gross_cap = sum(cap.values()) * (1 + v["owner"]) * (1 + v["idc"])
    plant = (cap["kiln_island"] + cap["solids_plant"]) * (1 + v["owner"]) * (1 + v["idc"])
    ground = cap["weathering_ground"] * (1 + v["owner"]) * (1 + v["idc"])
    a = {}
    for k, x in cap.items():
        a["capital_" + k] = x * (1 + v["owner"]) * (1 + v["idc"]) * crf
    # [S] McQueen: upkeep 3% of capital, labour 0.3 of upkeep
    a["upkeep_labour"] = plant * v.get("om_plant", 0.039) + ground * 0.013 + 3e6
    a["tax_insurance_closure"] = gross_cap * (v["taxins"] + v["closure"])
    a["fuel_gas"] = fuel * air * v["gas"]
    a["electricity"] = mwh * air * v["pw"]
    a["solids_handling"] = solids * air * v["hand"]
    a["makeup_stone"] = rock * air * v["rock"]
    a["dust_water_control"] = (v["dust"] + v["water"]) * air
    a["transport_storage"] = stored * air * v["store"]
    a["mrv"] = v["mrv"] * NET_T
    per = {k: x / NET_T for k, x in a.items()}
    total = sum(per.values())
    return dict(cost=total if feasible else float("nan"), gross=total * net if feasible else float("nan"), net=net, days=days, flux=flux, cycles=cycles, fuel=fuel,
                mwh=mwh, flow=flow, area_km2=area / 1e6, solids_t=solids, rock_t=rock,
                capex_musd=gross_cap / 1e6, lines=per)

VARIANTS = [("caoh2_oxyfuel", CA(), False), ("mgo_oxyfuel", MGO(), False), ("caoh2_electric", CA(), True)]

def published_bridge():
    """McQueen 2020 lower bound, then add what it leaves out. [S] inputs, [D] arithmetic."""
    air, capex_a, opex = 64e6, 794e6, 2117e6
    base = (capex_a + opex) / air
    rows = [("published_lower_bound_reproduced", base)]
    # Independent check: was 120/64 = 1.88 from table 2 (rounded, inconsistent). Supplementary figure 1 gives 67.5% from air.
    s = 1 / 0.675
    rows.append(("add_compression_0.132MWh_at_60", s * 0.132 * 60))
    rows.append(("add_compression_capital", s * 15.5e6 * TPC_NTH * ESC / (0.98e6 * 1.48 * UTIL) * CRF))
    rows.append(("add_transport_storage_14.5", s * 14.5))
    rows.append(("makeup_at_its_own_tonnage_and_price", (8.7e6 * 50 - 9e6) / air))
    area_cost = 129e6 * 0.074 + 28e6 * 0.074 + 50e6
    rows.append(("ground_scaled_to_12.5kg_per_m2_yr", area_cost * (160 / 12.5 - 1) / air))
    rows.append(("ground_scaled_further_to_5kg", area_cost * (160 / 5 - 160 / 12.5) / air))
    out, cum = [], 0.0
    for k, x in rows:
        cum += x
        out.append((k, round(x, 1), round(cum, 1)))
    return out

def write(name, rows):
    with open(name, "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)

# After the freeze: inputs taken from the study where its support is better
REC = dict(documented=dict(esc=1.49, store=14.0, mrv=4.0, om_plant=0.034),
           central=dict(esc=1.49, gas=3.5, store=10.0, mrv=3.0, om_plant=0.034),
           best=dict(esc=1.49, store=5.0, mrv=2.0, om_plant=0.034, h=0.01))
# Independent check: machine-note conventions (20% owner's cost, 8.45% construction interest), measured tray rate, heat-scaled kiln
_c = dict(esc=1.49, om_plant=0.034, owner=0.20, idc=0.0845, heat_scaled=True)
CHK = dict(documented=dict(_c, store=14.0, mrv=4.0),
           central=dict(_c, gas=3.5, store=10.0, mrv=3.0, taxins=0.017, tray_moist=0.6),
           best=dict(_c, store=5.0, mrv=2.0, taxins=0.005, hand=3.0, X=0.75, h=0.01, tray_moist=1.0))
CHK_MG_BEST = dict(X=0.50, dHh=1.84)   # [A] half converted in a year; the measured bed reached a few per cent in five months
AFTER = dict(documented=33.0, central=29.6, best=17.3)   # [N] ancillary/README.md, compress and inject, $ per t stored

def checked(spec, case, el=False, **more):
    o = dict(CHK[case])
    if spec["chem"] == "Mg":
        for k in ("h", "tray_moist", "X"):
            o.pop(k, None)
        if case == "best":
            o.update(CHK_MG_BEST)
    o.update(more)
    return run(spec, case, el, **o)

def heat_check(X, rec, wall, hot=875.0):
    """GJ per t CO2 released, CaCO3 with unreacted Ca(OH)2, from heats of reaction and mean heat capacities [U, textbook]."""
    u = (1 - X) / X
    sens = ((1 + u) * 52 + 50 + u * 38) * hot / 1000     # CaO, CO2, steam, kJ per mol CO2
    return (178.3 + 109.0 * u + sens * (1 - rec)) / 44.01 / wall

STUDY_ROW = dict(documented=540.0, central=232.4, best=100.0)   # frontier/routes.csv row A28 (MgO looping)

def reconciled(spec, case, el=False, **more):
    o = dict(REC[case]); o.update(more)
    if spec["chem"] == "Mg":
        o.pop("h", None)
    return run(spec, case, el, **o)["cost"]

def study_rows(rows):
    out = []
    for name, spec, el in VARIANTS:
        for c in CASES:
            x = reconciled(spec, c, el)
            x = "" if math.isnan(x) else round(x, 1)
            s = "" if el else STUDY_ROW[c]
            note = "study carries published MgO range 100-540; no calcium or electric stack"
            out.append((name, c, s, x, note))
    for c in CASES:
        out.append(("mgo_published_plus_omissions", c, {"documented": 159, "central": "", "best": 54}[c], "",
                    "study quotes McQueen 46-159 and 46+8=54; rebuild bridge gives %s per t air CO2" % published_bridge()[-1][2]))
    # central calcium line groups against the reconciled hydroxide-and-kiln machine
    l = run(CA(), "central", **REC["central"])["lines"]
    f = run(CA(), "central")["lines"]
    groups = [("kiln_and_plant_capital", 63.9, ("capital_kiln_island", "capital_solids_plant"), "within a quarter except solids plant"),
              ("contactor_vs_weathering_ground_and_handling", 28.6, ("capital_weathering_ground", "capital_land", "capital_first_charge", "solids_handling", "dust_water_control", "makeup_stone"), "different hardware: spreading costs more than the fan contactor"),
              ("gas_and_power", 26.9, ("fuel_gas", "electricity"), "study gas price better; rebuild power price better (ancillary note); solid loop heats unconverted feed"),
              ("labour_upkeep", 39.0, ("upkeep_labour",), "study better supported (paper plant estimate)"),
              ("tax_insurance", 24.7, ("tax_insurance_closure",), "similar rule; rebuild has more capital and includes closure"),
              ("transport_storage_monitoring", 15.0, ("transport_storage", "mrv"), "study better supported (NETL fits)")]
    for name, sv, keys, note in groups:
        out.append(("line_central_" + name, round(sum(f[k] for k in keys), 1), sv, round(sum(l[k] for k in keys), 1), note))
    # sensitivities on the reconciled central calcium case
    for label, o in (("flux_half", dict(derate=4.0)), ("flux_quarter", dict(derate=8.0)), ("free_ground_and_handling", dict(pad=0.0, land=0.0, hand=0.0, dust=0.0))):
        rows.append(["caoh2_oxyfuel", "reconciled_central_" + label, "cost_usd_per_net_t", round(reconciled(CA(), "central", **o), 1)])
    rows.append(["caoh2_oxyfuel", "reconciled_best_free_ground_and_handling", "cost_usd_per_net_t",
                 round(reconciled(CA(), "best", pad=0.0, land=0.0, hand=0.0, dust=0.0), 1)])
    for name, spec, el in VARIANTS:
        for c in CASES:
            k = checked(spec, c, el)
            for q in ("cost", "net", "days", "flux", "fuel", "flow", "area_km2", "solids_t"):
                rows.append([name, "checked_" + c, q, round(k[q], 3)])
            for q, x in k["lines"].items():
                rows.append([name, "checked_" + c, "line_" + q, round(x, 2)])
    sens = [("rebuild_reconciled_owner_and_interest_only", dict(hand=2.0, X=0.90, tray_moist=None, heat_scaled=False, taxins=0.01)),
            ("layer_90pct_converted", dict(X=0.90)), ("handling_2", dict(hand=2.0)), ("pad_5", dict(pad=5.0)), ("loss_3pct", dict(L=0.03)),
            ("owner_5pct", dict(owner=0.05, idc=0.05)), ("free_ground_and_handling", dict(pad=0.0, land=0.0, hand=0.0, dust=0.0)),
            ("everything_rebuild_favourable_but_owner", dict(X=0.90, hand=2.0))]
    for label, o in sens:
        rows.append(["caoh2_oxyfuel", "checked_best_" + label, "cost_usd_per_net_t", round(checked(CA(), "best", **o)["cost"], 1)])
    for label, o in (("power_30", dict(pw=30.0)), ("half_rate", dict(tray_moist=0.3))):
        rows.append(["caoh2_oxyfuel", "checked_central_" + label, "cost_usd_per_net_t", round(checked(CA(), "central", **o)["cost"], 1)])
    # after-capture lines against the ancillary note, per t stored
    for c in CASES:
        o = CHK[c]; v = {k: x[c] for k, x in COMMON.items()}; v.update({k: o[k] for k in o if k in v})
        k = checked(CA(), c); blk, ratio = KILN[c]
        ccap = blk[2] * ratio * 1.49e6 / KEITH_KILN_CO2 / UTIL * (1 + v["owner"]) * (1 + v["idc"])
        mine = ccap * (CRF + v["taxins"] + v["closure"] + 0.034 / 1.0) + 0.132 * v["pw"] + v["store"]
        stored = v["cf"] * k["flow"] / k["net"]
        rows.append(["after_capture", c, "modelled_usd_per_t_stored", round(mine, 1)])
        rows.append(["after_capture", c, "added_per_net_t_if_ancillary_note_used", round((AFTER[c] - mine) * stored, 1)])
    for X, rec, wall in ((1.0, 1.0, 1.0), (0.9, 0.7, 0.9), (0.75, 0.7, 0.9), (0.75, 0.5, 0.85), (0.3, 0.5, 0.85)):
        rows.append(["heat_check_calcium", "X%g_rec%g_eff%g" % (X, rec, wall), "gj_per_t_co2_released", round(heat_check(X, rec, wall), 2)])
    rows.append(["heat_check_magnesium", "dypingite_extra_water", "gj_per_t_co2_released", round((0.25 * 81 + 1.25 * 55) / 44.01, 2)])
    # kiln-side blocks against the same blocks of the published plant, best case, 2025 $ per net t, no owner's cost or interest
    k = checked(CA(), "best")
    rows.append(["kiln_blocks", "loop_best", "usd_per_net_t", round(k["lines"]["capital_kiln_island"] / 1.2 / 1.0845, 1)])
    rows.append(["kiln_blocks", "published_plant_mature_without_contactor_pellet_power_island", "usd_per_net_t",
                 round(sum(NTH) * TPC_NTH * 1.49 / 0.98 * CRF / UTIL / 0.94 * 1.30 / 1.48, 1)])
    write("results.csv", rows)
    return out

def main():
    rows = [["variant", "case", "quantity", "value"]]
    res = {}
    for name, spec, el in VARIANTS:
        for c in CASES:
            r = res[name, c] = run(spec, c, el)
            rows.append([name, c, "cost_usd_per_net_t", round(r["cost"], 1)])
            for k in ("net", "days", "flux", "cycles", "fuel", "mwh", "flow", "area_km2", "solids_t", "rock_t", "capex_musd"):
                rows.append([name, c, k, round(r[k], 3)])
            for k, x in r["lines"].items():
                rows.append([name, c, "line_" + k, round(x, 2)])
            for cr in (0.05, 0.125):
                rows.append([name, c, "cost_at_crf_%g" % cr, round(run(spec, c, el, crf=cr)["cost"], 1)])
    # one input at a time, central calcium, moved to documented and best
    spec = CA()
    for k in list(COMMON) + ["X", "h", "derate", "rec", "eff", "L", "rock"]:
        x = {**COMMON, **spec}[k]
        for c in ("documented", "best"):
            r = run(spec, "central", **{k: x[c]})
            rows.append(["caoh2_oxyfuel", "central_with_%s_%s" % (c, k), "cost_usd_per_net_t", round(r["cost"], 1)])
    for k, x, cum in published_bridge():
        rows.append(["mcqueen_bridge", k, "added_usd_per_t_air", x])
        rows.append(["mcqueen_bridge", k, "running_usd_per_t_air", cum])
    write("results.csv", rows)

    head = "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(",")
    led = [head]
    for name, spec, el in VARIANTS:
        for c in CASES:
            r = checked(spec, c, el)     # independent check: ledger carries the checked figures, not the frozen ones
            led.append([x if x == x else "" for x in ["replication/looping", name + "_" + c, "AI desk calculation on lab rates and paper plant costs", 2025,
                        round(r["gross"], 1), round(r["net"], 3), round(r["cost"], 1), round(checked(spec, "best", el)["cost"], 1),
                        "A", 1.0, "kiln island; ground; land; handling; make-up; energy; storage; MRV; upkeep; tax; closure",
                        "field rates; full-scale dust and washout losses; permitting; site selection; kiln test on recycled fines",
                        "ambient uptake rate and losses; kiln heat and capital", "mcqueen2020;mcqueen2020_supplement;keith2018;abanades2022;paulsen2025;rausis2022;usgs2025", "D"]])
    write("ledger.csv", led)

    # comparison with the study: filled after the blind figures were frozen
    frozen = {}
    if os.path.exists("frozen.csv"):
        with open("frozen.csv") as f:
            for r in csv.DictReader(f):
                frozen[r["variant"], r["case"]] = float(r["usd_per_net_t"])
    study = study_rows(rows)
    comp = [["variant", "case", "frozen_blind", "study", "reconciled", "checked", "note"]]
    for name, c, s, rec, note in study:
        if name.startswith("line_"):
            comp.append([name, "central", c, s, rec, "", note])
        else:
            hit = [x for x in VARIANTS if x[0] == name]
            k = checked(hit[0][1], c, hit[0][2])["cost"] if hit else float("nan")
            comp.append([name, c, frozen.get((name, c), ""), s, rec, "" if math.isnan(k) else round(k, 1), note])
    write("comparison.csv", comp)
    for name, spec, el in VARIANTS:
        print(name, [round(res[name, c]["cost"], 1) for c in CASES])
    for c in CASES:
        r = res["caoh2_oxyfuel", c]
        print(c, {k: round(x, 1) for k, x in r["lines"].items()}, round(r["net"], 2), round(r["days"]), round(r["flux"], 1), round(r["fuel"], 1), round(r["area_km2"]))
    for b in published_bridge():
        print(b)


if __name__ == "__main__":
    main()
