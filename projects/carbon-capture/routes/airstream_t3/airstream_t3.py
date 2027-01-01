#!/usr/bin/env python3
"""Air capture inside somebody else's airstream: cost against the 3 % target (T3).
Standard library, deterministic (seed 20261231), 200,000 draws. 2025 USD per net tonne, class A,
capital 7.5 % a year, no credits or revenue. Plant model restated from routes/machines_e20 [N].
Tags: S source opened, N sibling note, D derived, A assumed, U unverified.
AI desk model; nothing measured; no expert review."""
import csv, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
SEED, N, CRF = 20261231, 200_000, 0.075
IDC = 1.0556 ** 1.5 - 1
SFF = 0.0556 / (1.0556 ** 25 - 1)
OP19 = 128.893 / 103.979

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)

def r3(x):
    if x == 0:
        return 0
    v = round(x, 2 - int(math.floor(math.log10(abs(x)))))
    return int(v) if v == int(v) else v

def inv_tri(p, lo, mo, hi):
    if hi == lo:
        return lo
    f = (mo - lo) / (hi - lo)
    if p < f:
        return lo + math.sqrt(p * (hi - lo) * (mo - lo))
    return hi - math.sqrt((1 - p) * (hi - lo) * (hi - mo))

def Phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))

# ---------------------------------------------------------------- air and CO2
CO2_MASS = 425e-6 * 44.01 / 28.96                     # kg CO2 per kg air [D]
KT_PER_TS = CO2_MASS * 3.156e7 / 1000                 # kt CO2 a year per t/s of air [D]
# host: (air t/s, basis, capturable share low, high, why the share is limited, tag)
HOSTS = [
 ("cooling tower, working natural draft", "one wet tower rejecting 2 GW (1 GWe class; e.g. Niederaussem, Germany)", 2.0e6 / 60 / 1000, 0.05, 0.10,
  "about 100 Pa of draft in all; any bed or caustic loop cuts draft or fouls the cooling water", "D on A (60 kJ/kg air), S (Sager)"),
 ("cooling tower after closure, own fans", "3 towers, Niederaussem (2,356 MWe listed)", 81, 0.10, 0.20,
  "no host left to harm; Sager's model gives about 50 kt/y a tower at up to 27 t/s", "S (Sager model),D"),
 ("data centre dry coolers", "Crusoe-Tallgrass campus, Cheyenne, 1.8 GW", 1.4e6 * 1 / (1.005 * 12) / 1000, 0.20, 0.50,
  "warm exhaust (35-45 C) lowers uptake; bed pressure drop adds fan load on the host", "D on S (1.8 GW), A (1.4 GW heat, 12 K rise)"),
 ("deep mine ventilation", "Kidd Mine, Timmins (Ontario), 930 m3/s", 930 * 1.2 / 1000, 0.30, 0.60,
  "dust, diesel soot and wet air; safety rules on any added resistance; mine listed to close end 2026", "U (search summary), D"),
 ("air-cooled condenser", "Matimba, Lephalale (South Africa), 3,990 MW, 288 fans", 200, 0.05, 0.20,
  "fans already short of air on hot days; any added resistance costs power output", "S (size, fans), D, A (200 t/s)"),
 ("large building ventilation", "one 3.3 m3/s unit, Vaasa (Finland); same unit in a hot city", 3.3 * 1.2 / 1000, 0.10, 0.50,
  "occupant safety, filters; amine emissions into supply air", "S (vendor figures, search summary)"),
]
rows = []
for kind, place, ts, lo, hi, why, tag in HOSTS:
    kt = ts * KT_PER_TS
    rows.append([kind, place, r3(ts), r3(kt), lo, hi, r3(kt * lo), r3(kt * hi), why, tag])
write("hosts.csv", ["host", "named_place", "air_t_per_s", "co2_passing_kt_per_yr", "share_low", "share_high",
                    "capturable_kt_low", "capturable_kt_high", "limit", "tag"], rows)

# ---------------------------------------------------------------- world supply (order of magnitude) [D on A]
def kt_per_twh_heat(air_kj_per_kg):
    return 3.6e15 / (air_kj_per_kg * 1000) * CO2_MASS / 1e6      # kt CO2 per TWh of heat
sup = []
for name, twh, kj, share, note in [
  ("wet cooling towers, working", 10000, 60, 0.10, "A: 10,000 TWh heat a year to wet towers; 60 kJ/kg air"),
  ("wet cooling towers, if all were closed stations refitted", 10000, 60, 0.50, "upper bound; a closed station is no longer a host"),
  ("data centres, 2024 (415 TWh)", 415, 1.005 * 12, 0.35, "S: IEA; all heat assumed to leave in air, 12 K rise (A)"),
  ("data centres, 2030 (945 TWh)", 945, 1.005 * 12, 0.35, "S: IEA base case"),
]:
    p = twh * kt_per_twh_heat(kj) / 1000
    sup.append([name, twh, r3(p), share, r3(p * share), note])
write("supply.csv", ["host_family", "heat_TWh_per_yr", "co2_passing_Mt", "share", "capturable_Mt_per_yr", "basis"], sup)

# ---------------------------------------------------------------- plant models
def capital_yr(K, delay=0.0):
    cap = K * (1 + IDC) * (1 + 0.0556 * delay)
    return cap * CRF + cap * 0.10 * SFF

def hyd_lines(d):
    """first hydroxide-and-kiln plant; d['host'] = dict of host changes or None."""
    K = d["K"]
    if "s_struct" in d:
        K = K * (1 - d["s_struct"] + d["retro"]) * (500.0 / 150.0) ** d["scale_x"]
    u, m = d["u"], d["emult"]
    nf = max(1 - 0.06 * m - (0.194 * m + 0.10) * d["carbon"], 0.0)
    L = {"capital": capital_yr(K, d["delay"]), "upkeep, labour, tax": d["om"] * K,
         "heat or gas": u * m * 5.25 * d["gas"], "electricity": u * m * 0.194 * d["power"],
         "sorbent and chemicals": u * d["extra"], "compression, transport, storage": d["chain"] * (0.6 + 0.4 * u),
         "host charge": u * d.get("fee", 0.0)}
    net = u * nf
    L["monitoring and registry"] = d["mrv"] * net
    return L, net, capital_yr(K, d["delay"])

def sor_lines(d):
    K = d["K"]
    if "s_struct" in d:
        K = K * (1 - d["s_struct"]) * d["warm_k"]
    u = d["u"]
    if "hp" in d:
        mwh = d["emult"] * (d["hp"] + d["fan"] + 0.10)
        kg = d["kg"] * d["warm_kg"]
    else:
        mwh, kg = 0.878 * d["emult"], d["kg"]
    price = d["price"] * OP19
    stock = 1000 / (1.2 * 0.0440095 * 8000) * price * CRF
    nf = max(0.95 - mwh * d["carbon"], 0.0)
    L = {"capital": capital_yr(K, d["delay"]), "upkeep, labour, tax": d["om"] * K, "heat or gas": 0.0,
         "electricity": u * mwh * d["power"], "sorbent and chemicals": u * kg * price + stock,
         "compression, transport, storage": d["chain"] * (0.6 + 0.4 * u), "host charge": u * d.get("fee", 0.0)}
    net = u * nf
    L["monitoring and registry"] = d["mrv"] * net
    return L, net, capital_yr(K, d["delay"])

HYD = {"K": (1700, 3200, 4500), "delay": (0, 1, 2.5), "u": (0.35, 0.70, 0.90), "om": (0.025, 0.04, 0.055),
       "emult": (1.0, 1.3, 2.0), "gas": (3.0, 3.5, 6.0), "power": (35, 67, 90), "carbon": (0.02, 0.10, 0.37),
       "chain": (12, 24, 35), "mrv": (2.0, 3.5, 7.0), "extra": (0, 8, 32)}
SOR = {"K": (1500, 3500, 8300), "delay": (0, 1, 2.5), "u": (0.20, 0.50, 0.85), "om": (0.025, 0.04, 0.055),
       "emult": (1.0, 1.5, 3.0), "power": (35, 67, 90), "carbon": (0.02, 0.05, 0.37), "kg": (3.0, 7.5, 14.0),
       "price": (15, 27, 50), "chain": (25, 60, 100), "mrv": (3.0, 6.0, 12.0)}
# local prices. Germany: power and gas bracket Sager's 52-135 EUR/MWh and 18-59 EUR/MWh; storage under the North Sea [A]
LOC_DE = {"gas": (5.5, 9.0, 18.0), "power": (60, 90, 150), "chain": (50, 80, 130)}
# Wyoming: gas and power cheap, storage hub next door [A]
LOC_WY = {"gas": (2.5, 3.5, 6.0), "power": (45, 65, 95), "chain": (15, 25, 45)}
CT = dict(HYD, **LOC_DE, s_struct=(0.05, 0.12, 0.20), retro=(0.0, 0.05, 0.12), scale_x=(0.0, 0.15, 0.30),
          fee=(0, 5, 20))
DC = dict(SOR, power=LOC_WY["power"], chain=LOC_WY["chain"], carbon=(0.02, 0.10, 0.45),
          s_struct=(0.05, 0.15, 0.30), warm_k=(1.0, 1.2, 1.6), warm_kg=(1.0, 1.3, 2.0),
          hp=(0.20, 0.35, 0.60), fan=(0.08, 0.15, 0.30), fee=(0, 10, 30))
# checker: the C0 technology (hydroxide and gas kiln) in the data centre's warm exhaust, 500,000 t/y, so that like meets like.
# Structure saved, refit cost and host charge as in CT; no small-site penalty: the campus air could carry 474-1,185 kt/y (hosts.csv)
DCH = dict(HYD, **LOC_WY, s_struct=(0.05, 0.12, 0.20), retro=(0.0, 0.05, 0.12), scale_x=(0.0, 0.0, 0.0), fee=(0, 10, 30))
DES = dict(u=0.90, emult=1.0, delay=0.0)      # "if it works" is the design run as designed, as C0 is
LOAD = {"K": 1, "delay": 1, "u": -1, "emult": 1}

def point(model, spec, **over):
    d = {k: v[1] for k, v in spec.items()}
    d.update(over)
    L, net, _ = model(d)
    return sum(L.values()) / net, L, net

def designed(model, spec, **over):
    return point(model, spec, **dict(DES, **over))

def expected(model, spec, p_never, p_refuse):
    rng = random.Random(SEED)
    a = b = math.sqrt(0.5)
    C = T = 0.0
    pc = []
    for _ in range(N):
        z = rng.gauss(0, 1)
        d = {}
        for k, v in spec.items():
            p = Phi(a * LOAD[k] * z + b * rng.gauss(0, 1)) if k in LOAD else rng.random()
            d[k] = inv_tri(p, *v)
        dead, refused = rng.random() < p_never, rng.random() < p_refuse
        spent = inv_tri(rng.random(), 0.5, 1.0, 1.0)
        L, net, cy = model(d)
        if refused:                      # host or permit says no after 5 % of the capital is spent [A]
            cost, net = 0.05 * cy, 0.0
        elif dead:
            cost, net = cy * spent, 0.0
        else:
            cost = sum(L.values())
        C += cost
        T += net
        pc.append(cost / net if net > 0 else math.inf)
    pc.sort()
    return C / T, pc[int(0.1 * N)], pc[N // 2], sum(1 for x in pc if x == math.inf) / N

# ---------------------------------------------------------------- current cost C0 as designed, per situation
def c0(loc):
    spec = dict(HYD, **loc)
    as_des = dict(u=0.90, emult=1.0, delay=0.0)
    mid, L, net = point(hyd_lines, spec, **as_des)
    low = point(hyd_lines, spec, K=1700, **as_des)[0]
    return spec, mid, low, L, net

SIT = {"CT": ("closed coal station tower", "Niederaussem, Germany", LOC_DE, hyd_lines, CT, 0.15),
       "DC": ("data centre campus", "Cheyenne, Wyoming", LOC_WY, sor_lines, DC, 0.20),
       "DCH": ("data centre campus, hydroxide (checker)", "Cheyenne, Wyoming", LOC_WY, hyd_lines, DCH, 0.20)}
TARGET_LINES = {"capital": 0.30, "upkeep, labour, tax": 0.10, "heat or gas": 0.10, "electricity": 0.10,
                "sorbent and chemicals": 0.08, "compression, transport, storage": 0.25, "host charge": 0.02,
                "monitoring and registry": 0.05}
# floor lines, $ per net tonne, paper case [A]: residual plant x 0.0766 a year, upkeep 2 %, commodity inputs
FLOOR = {"CT": {"capital": 300 * 0.0834, "upkeep, labour, tax": 300 * 0.02, "heat or gas": 5.25 * 5.5,
                "electricity": 0.10 * 60, "sorbent and chemicals": 1.0, "compression, transport, storage": 40.0,
                "host charge": 0.0, "monitoring and registry": 2.0},
         "DC": {"capital": 150 * 0.0834, "upkeep, labour, tax": 150 * 0.02, "heat or gas": 0.0,
                "electricity": 0.25 * 45, "sorbent and chemicals": 2 * 5.0, "compression, transport, storage": 15.0,
                "host charge": 0.0, "monitoring and registry": 2.0}}
FLOOR["DCH"] = {"capital": 300 * 0.0834, "upkeep, labour, tax": 300 * 0.02, "heat or gas": 5.25 * 2.5, "electricity": 0.10 * 45,
                "sorbent and chemicals": 1.0, "compression, transport, storage": 15.0, "host charge": 0.0, "monitoring and registry": 2.0}
FLOOR_NF = {"CT": 0.92, "DC": 0.95, "DCH": 0.92}
tree, ratios, ledger, ctx = [], [], [], []
for key, (name, place, loc, model, spec, pref) in SIT.items():
    base_spec, mid, low, L0, net0 = c0(loc)
    floor = sum(FLOOR[key].values()) / FLOOR_NF[key]
    works, L1, net1 = designed(model, spec)
    exp, p10, p50, none = expected(model, spec, 0.15, pref)
    base_exp = expected(hyd_lines, base_spec, 0.15, 0.0)[0]
    target = 0.03 * mid
    for line in TARGET_LINES:
        tree.append([key, line, r3(L0[line] / net0), r3(target * TARGET_LINES[line]), r3(L1[line] / net1),
                     r3(FLOOR[key][line] / FLOOR_NF[key])])
    tree.append([key, "TOTAL", r3(mid), r3(target), r3(works), r3(floor)])
    limit = ("storage distance and the regeneration plant; shell reuse removes a small share" if key == "CT"
             else "regeneration plant capital and its upkeep" if key == "DCH" else "sorbent plant capital and sorbent wear; the host gives air but the bed resistance is still paid")
    ratios.append([name, place, "A", r3(mid), r3(low), "model: study first hydroxide plant as designed, local prices",
                   r3(target), key, "first plant", r3(floor), r3(works), r3(exp), r3(floor / mid), r3(works / mid),
                   r3(exp / mid), works / mid <= 0.03, exp / mid <= 0.03, limit])
    ctx.append([key, r3(base_exp), r3(exp / base_exp), r3(p10), r3(p50), r3(none),
                r3(floor / low), r3(works / low), r3(exp / low), r3(0.03 * low)])
    for variant, val, note in (("current cost (T3)", mid, "stand-alone plant as designed"),
                               ("floor (T3)", floor, "paper floor"), ("if it works (T3)", works, "first plant, central"),
                               ("expected (E20)", exp, "first plant, failures and host refusal counted")):
        ledger.append(["air capture in a host airstream: " + name, variant + ": " + place,
                       "AI simulation" if variant.startswith("expected") else "AI desk estimate", 2025, "",
                       "", r3(val), r3(floor), "A", 0.15 if key == "CT" else 0.5 if key == "DCH" or variant.startswith("floor") else 0.036,
                       "capital at 7.5 %, upkeep, energy, sorbent, compression, transport, storage, monitoring, host charge",
                       ("PAPER CASE: " if val <= 100 else "") + "no real host has agreed; nothing measured; " + note,
                       limit, "sager2026;machines_e20;semafor_orbital", "D,A"])
write("cost_tree.csv", ["situation", "line", "c0_as_designed", "allowed_at_3pct", "design_if_it_works", "floor"], tree)
write("ratios.csv", ["situation", "place", "class", "current_cost_usd_per_net_t", "current_cost_low",
                     "current_cost_basis", "target_usd_per_net_t", "design", "maturity", "floor", "if_it_works",
                     "expected", "ratio_floor", "ratio_works", "ratio_expected", "meets_if_it_works",
                     "meets_expected", "main_limit"], ratios)
write("context.csv", ["situation", "standalone_expected_same_place", "design_over_standalone_expected", "p10",
                      "median", "share_no_removal", "ratio_floor_on_low_c0", "ratio_works_on_low_c0",
                      "ratio_expected_on_low_c0", "target_on_low_c0"], ctx)
write("ledger.csv", ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor",
                     "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class",
                     "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint",
                     "source_keys", "tag"], ledger)

# ---------------------------------------------------------------- what the host removes, and changes toward 3 %
rem = []
for key, (name, place, loc, model, spec, pref) in SIT.items():
    w = designed(model, spec)[0]
    zero = {"CT": [("no small-site scale penalty", dict(scale_x=0.0)), ("no shell saving, no retrofit cost, no scale penalty (= stand-alone, 500 kt)", dict(s_struct=0.0, retro=0.0, scale_x=0.0)),
                   ("no host charge", dict(fee=0))],
            "DCH": [("no shell saving, no retrofit cost (= stand-alone)", dict(s_struct=0.0, retro=0.0, fee=0)), ("no host charge", dict(fee=0))],
            "DC": [("no warm-air penalty", dict(warm_k=1.0, warm_kg=1.0)), ("no host charge", dict(fee=0)), ("free heat and fan power", dict(hp=0.0, fan=0.0)),
                   ("free sorbent", dict(kg=0.0, price=0.001))]}[key]
    for lab, ov in zero:
        rem.append([key, lab, r3(w), r3(designed(model, spec, **ov)[0])])
    # cumulative changes
    steps = ({"DCH": [("plant capital $400 per t-year", dict(K=400)), ("free regeneration heat", dict(gas=0.0)), ("storage $12/t", dict(chain=12))], "CT": [("storage at the gate, $12/t", dict(chain=12)), ("plant capital $400 per t-year", dict(K=400, scale_x=0.0)),
                     ("free regeneration heat", dict(gas=0.0)), ("upkeep 2 % of capital", dict(om=0.02)),
                     ("no extra chemicals, run 90 %, energy as designed", dict(extra=0, u=0.9, emult=1.0, delay=0))],
              "DC": [("plant capital $400 per t-year", dict(K=400)), ("sorbent 0.5 kg/t", dict(kg=0.5, warm_kg=1.0, price=10)),
                     ("runs 85 %, energy as designed, no delay", dict(u=0.85, emult=1.0, delay=0, warm_k=1.0)),
                     ("compression and storage $10/t", dict(chain=10, mrv=1.0)),
                     ("capital $100 per t-year, power $20, no host charge", dict(K=100, power=20, fee=0, om=0.02))]})[key]
    acc = {}
    for lab, ov in steps:
        acc.update(ov)
        v = designed(model, spec, **acc)[0]
        rem.append([key, "cumulative: " + lab, r3(w), r3(v)])
    rem.append([key, "ratio after all changes", r3(w), r3(designed(model, spec, **acc)[0] / c0(loc)[1])])
write("levers.csv", ["situation", "change", "if_it_works_before", "after"], rem)
for f in ("ratios.csv", "context.csv", "cost_tree.csv", "levers.csv", "hosts.csv", "supply.csv"):
    print("==", f)
    print(open(os.path.join(HERE, f)).read())

# ---------------------------------------------------------------- added after the first result: same technology, same assumptions
same = []
for key, (name, place, loc, model, spec, pref) in SIT.items():
    alone = dict(HYD, **loc) if key != "DC" else dict(SOR, power=LOC_WY["power"], chain=LOC_WY["chain"], carbon=DC["carbon"])
    a_des, h_des = designed(model, alone)[0], designed(model, spec)[0]
    a_w, h_w = point(model, alone)[0], point(model, spec)[0]
    a_e, h_e = expected(model, alone, 0.15, 0.0)[0], expected(model, spec, 0.15, pref)[0]
    same.append([key, r3(a_des), r3(h_des), r3(h_des / a_des - 1), r3(a_w), r3(h_w), r3(h_w / a_w - 1), r3(a_e), r3(h_e), r3(h_e / a_e - 1)])
write("same_technology.csv", ["situation", "standalone_as_designed", "in_host_as_designed", "host_change_as_designed",
                              "standalone_likely_performance", "in_host_likely_performance", "host_change_likely_performance", "standalone_expected", "in_host_expected",
                              "host_change_expected"], same)
# what would meet 3 %: one set of line values, none of them in hand [A]
need = [("capture plant installed, $40 per t-year, at 7.7 % a year", 40 * 0.0834), ("upkeep and labour, 2 % of that", 40 * 0.02),
        ("power, 0.25 MWh/t at $15 (no heat bought)", 0.25 * 15), ("sorbent, 0.2 kg/t at $10", 0.2 * 10),
        ("compression, transport, storage at the gate", 5.0), ("monitoring and registry", 1.0)]
need.append(("TOTAL at net factor 0.97", sum(v for _, v in need) / 0.97))
write("need3.csv", ["line", "usd_per_net_t"], [[a, r3(b)] for a, b in need])
for f in ("same_technology.csv", "need3.csv", "levers.csv", "hosts.csv"):
    print("==", f)
    print(open(os.path.join(HERE, f)).read())

# what a host could remove at most: contactor and fan lines of the study's reconciled mature plants [N]
# central cells restated from replication/reconcile_machine/quote.csv and reconcile_amine/quote.csv [N]
got = [["reconcile_machine: contactor capital 28.6 + air-side power 2.7", r3(28.6 + 2.7), 249.2, r3((28.6 + 2.7) / 249.2)],
       ["reconcile_amine: contactor 33.5 + fans etc. 14.8 + power 13.3", r3(33.5 + 14.8 + 13.3), 370.6,
        r3((33.5 + 14.8 + 13.3) / 370.6)]]
# checker: first plant. Contactor is 114 of 368 of STRATOS's capital and carries the same share of its upkeep, tax and insurance
# (132 of the 192 that C0 calls upkeep, labour, tax and chemicals) [baseline_t3 trees.csv, N]; fans 2.7 [N]
got.append(["baseline_t3 STRATOS: contactor capital 114, its upkeep 41, air-side power 2.7", r3(114 + 132 * 114 / 368 + 2.7), 617,
            r3((114 + 132 * 114 / 368 + 2.7) / 617)])
for key in ("CT", "DCH"):
    loc = SIT[key][2]
    _, mid, _, L0, net0 = c0(loc)
    cut = (L0["capital"] + L0["upkeep, labour, tax"] * 132 / 192) / net0 * 114 / 368 + 2.7
    got.append(["C0 %s with contactor, its upkeep and fans all free: left %s (%s %% of C0)" % (SIT[key][1], r3(mid - cut), r3(100 * (1 - cut / mid))),
                r3(cut), r3(mid), r3(cut / mid)])
for key in ("DC", "DCH"):
    w_, e_ = designed(SIT[key][3], SIT[key][4])[0], [float(r[11]) for r in ratios if r[7] == key][0]
    got.append(["%s against the cold-climate C0 for Wyoming, 872 (cold_wind_t3): if it works %s %%, expected %s %%" % (key, r3(100 * w_ / 872), r3(100 * e_ / 872)), "", 872, ""])
write("removable.csv", ["source_note", "contactor_and_fan_lines", "all_in", "share"], got)
print(open(os.path.join(HERE, "removable.csv")).read())
