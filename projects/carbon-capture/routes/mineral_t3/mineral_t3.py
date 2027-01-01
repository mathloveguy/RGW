#!/usr/bin/env python3
"""Mineral air capture (rock or lime is sorbent and store): design against 3 % of current cost.
Desk model. Standard library only, deterministic. Writes the CSV files beside this script."""
import csv, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
SEED, N = 20261231, 200000
CRF = 0.075 / (1 - 1.075 ** -20)
T = lambda lo, mid, hi: (lo, mid, hi)

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

def g(x, n=1): return f"{x:.{n}f}"

# ---------------- T: ultramafic tailings (Mount Keith type) ----------------
HA, MT, PASSIVE = 1660.0, 11e6, 39800.0            # [S Power 2014, 2020]
FULL = MT * 0.025 * 4 * 44.01 / (5 * 58.32)        # t CO2/y, all brucite as hydromagnesite [D]

def tail(gain_till, gain_lift, passes, pass_usd, dep_t, dep_fix, share, mrv, ovh, fee, credit, oneoff):
    gross = min(gain_till * HA * share + gain_lift, max(0.0, FULL - PASSIVE))
    ha = HA * share
    lines = {"rover or dozer passes": ha * passes * pass_usd, "thinner or rotated lifts": dep_t * MT + dep_fix,
             "monitoring": mrv + 62.0 * HA, "permits, one-off": CRF * oneoff}
    lines["overhead"] = ovh * (lines["rover or dozer passes"] + lines["thinner or rotated lifts"])
    emis = ha * passes * 6 * 3.2 / 1000 + 0.02 * gain_lift
    net = max(0.0, gross - emis) * credit
    lines["registry fee"] = fee * net
    return lines, net, gross

def tail_c0():
    """Rebuild of the tailings replication's central tilling case (20 t/ha, 50 passes at $80)."""
    ha = HA * 0.5
    work = ha * 50 * 80.0
    net = (20 * ha - ha * 50 * 6 * 3.2 / 1000) * 0.8
    lines = {"rover or dozer passes": work, "overhead": 0.2 * work, "monitoring": 0.8e6 + 100 * HA,
             "permits, one-off": CRF * 2e6, "registry fee": 8.0 * net}
    return {k: v / net for k, v in lines.items()}, net

# check: 53 t/ha needs about daily churning, not ten passes; 33,000 t/y from lifts exists only if 55 % of the brucite reacts today,
# and then nothing is left for tilling. Best measured-type gain 28 t/ha at 20 passes and 18,100 t/y (N replication/tailings).
T_FLOOR_FIRST = dict(gain_till=53.0, gain_lift=33000.0, passes=10, pass_usd=10.0, dep_t=0.0245, dep_fix=0.2e6,
               share=0.7, mrv=0.2e6, ovh=0.10, fee=1.0, credit=0.95, oneoff=0.5e6)
T_FLOOR = dict(gain_till=28.0, gain_lift=18100.0, passes=20, pass_usd=10.0, dep_t=0.0245, dep_fix=0.2e6,
               share=0.7, mrv=0.2e6, ovh=0.10, fee=1.0, credit=0.95, oneoff=0.5e6)
# check: the modes of this note's own draws (was gain 20, lifts $0.0245/t, monitoring $0.4M: better than its own likely values)
T_WORKS = dict(gain_till=15.0, gain_lift=18100.0, passes=20, pass_usd=25.0, dep_t=0.04, dep_fix=0.2e6,
               share=0.5, mrv=0.5e6, ovh=0.15, fee=4.0, credit=0.85, oneoff=2e6)

def tail_draw(r):
    t = lambda a, m, b: r.triangular(a, b, m)
    if r.random() < 0.30:                          # permission or mine refuses [A]
        return 0.5e6, 0.0
    works = r.random() >= 0.35                     # measured gain absent [A]
    lines, net, _ = tail(t(0, 15, 30), t(0, 18100, 33000), t(10, 20, 50), t(10, 25, 80), t(.0245, .04, .09),
                         0.2e6, 0.5, t(.3e6, .5e6, .9e6), t(.1, .15, .3), 4.0, t(.7, .85, .9), 2e6)
    annual = sum(lines.values())
    if not works:
        return 2 * (annual - lines["registry fee"]), 0.0   # two years, then stop
    return 15 * annual, 15 * net

# ---------------- per-tonne-of-rock routes (P peridotite, B basalt) ----------------
def rock(per_t_rock, y, mrv, ovh):
    """per_t_rock: cost lines $/t rock; y: net t CO2 per t rock; mrv: $/net t."""
    lines = {k: v / y for k, v in per_t_rock.items()}
    lines["overhead"] = ovh * sum(lines.values())
    lines["monitoring, registry"] = mrv
    return lines

W = (1.1, 1.5, 2.1)          # paying now for tonnes that arrive over years, as in the desert_t3 figure used as C0 [N]
late = lambda d, w: {k: v * w for k, v in d.items()}

def taken_up(years, rough, top_um, n=20000):
    """t CO2 per t of peridotite fines, sizes 0 to top_um (half-power curve), shrinking grains always wet, no crust. Rate recalled [U]."""
    s_um = 10 ** -10.64 * 4.37e-5 * 3.156e7 * 1e6 * rough * years      # um lost per side
    return 0.55 * sum(1 - max(0.0, 1 - 2 * s_um / (top_um * ((i + .5) / n) ** 2)) ** 3 for i in range(n)) / n

# check: unground 0-4 mm fines cannot take up 0.40 t/t in decades (taken_up); 0.11 is the favorable 30-year figure
P_FLOOR_FIRST = ({"load": 0.7, "haul 10 km": 0.9, "spread and turn": 0.6}, 0.40, 3.0, 0.10)
P_FLOOR = (late(P_FLOOR_FIRST[0], W[0]), 0.11, 3.0, 0.10)
P_WORKS = (late({"load": 1.0, "haul 10 km": 2.0, "spread and turn": 2.5, "fines price and site": 1.5}, W[1]), 0.08, 8.0, 0.15)
B_FLOOR = ({"rock at gate": 0.0, "haul 20 km": 1.7, "spread with liming pass": 1.0}, 0.22, 5.3, 0.05)
B_WORKS = ({"rock at gate": 3.0, "haul 40 km": 3.5, "spread": 6.0, "farmer, sampling visits": 2.0}, 0.12, 17.0, 0.10)   # check: yield as the sibling central (was 0.15)

def p_draw(r):
    t = lambda a, m, b: r.triangular(a, b, m)
    if r.random() < 0.30:                          # no permit or no fines found: studies spent [A]
        return 0.3e6, 0.0
    q = 500000.0                                   # t rock placed in one programme [A]
    y = 0.0 if r.random() < 0.40 else t(.01, .04, .19)
    usd = t(4, 7, 14) * (1 + t(.1, .15, .3)) * t(*W)
    if y == 0.0:
        return 0.1 * q * usd + 0.5e6, 0.0          # a tenth placed as a trial, then stop
    return q * usd + q * y * t(5, 8, 20), q * y

def b_draw(r):
    t = lambda a, m, b: r.triangular(a, b, m)
    if r.random() < 0.10:
        return 0.3e6, 0.0
    q = 500000.0
    y = 0.0 if r.random() < 0.30 else t(.03, .12, .22)
    usd = t(8, 14.5, 35) * (1 + t(.05, .1, .2))
    if y == 0.0:
        return 0.1 * q * usd + 1.0e6, 0.0
    return q * usd + q * y * t(8, 25, 55), q * y

# ---------------- L: magnesia / lime looping, $ per net t ----------------
L_FLOOR = {"beds or trays": 1.2, "calciner": 5.6, "other plant, handling": 3.0, "upkeep, labour": 4.9,
           "heat": 5.4, "power": 2.3, "rock make-up, water": 2.0, "storage with compression": 12.5, "monitoring": 1.5}
L_WORKS = {"beds or trays": 70.0, "calciner": 40.0, "other plant, handling": 35.0, "upkeep, labour": 55.0,
           "heat": 18.0, "power": 12.0, "rock make-up, water": 15.0, "storage with compression": 25.0, "monitoring": 3.0}
CAPITAL = ("beds or trays", "calciner", "other plant, handling")

def l_draw(r):
    t = lambda a, m, b: r.triangular(a, b, m)
    if r.random() < 0.15:                          # refused, spending $15/annual t [A]
        return 15.0, 0.0
    over = t(1.0, 1.3, 2.2)
    bed = t(0.5, 1.0, 2.5)
    cost = 0.0
    for k, v in L_WORKS.items():
        v *= t(.7, 1.0, 1.6)
        if k in CAPITAL: v *= over
        if k in ("beds or trays", "upkeep, labour"): v *= bed
        cost += v
    out = 1.0 if r.random() >= 0.50 else 0.2       # core step (bed uptake, kiln) fails [A]
    return cost, out

def expected(draw, salt):
    r = random.Random(SEED + salt)
    C = X = 0.0
    for _ in range(N):
        c, x = draw(r); C += c; X += x
    return C / X

# ---------------- assemble ----------------
def main():
    c0t, _ = tail_c0()
    tf_lines, tf_net, tf_gross = tail(**T_FLOOR); tw_lines, tw_net, tw_gross = tail(**T_WORKS)
    S = []
    S.append(dict(key="T", sit="Ultramafic tailings", place="Mount Keith, Western Australia (idle; taken as working)",
        c0=sum(c0t.values()), low=350.0, basis="model: study tailings replication, central tilling; low = its thinner-lift case",
        tree=c0t, floor={k: v / tf_net for k, v in tf_lines.items()}, works={k: v / tw_net for k, v in tw_lines.items()},
        exp=expected(tail_draw, 1), design="T rover plus rotated thin lifts", maturity="first programme on a paper design",
        limit="CO2 supply to the surface and brucite content; monitoring"))
    S.append(dict(key="P", sit="Peridotite, ground or crushed, spread", place="Hajar mountains, Oman",
        c0=433.0, low=433.0, basis="model: desert_t3 D3, quarried and ground peridotite, if it works",
        tree={"quarry, crush, haul": 213.0, "grinding": 123.0, "spread and tend": 80.0, "monitoring, registry": 17.0},
        floor=rock(*P_FLOOR), works=rock(*P_WORKS), exp=expected(p_draw, 2), design="P existing quarry fines, spread",
        maturity="first programme on a paper design", limit="share of the rock that reacts; tonnes of rock per tonne CO2"))
    S.append(dict(key="L", sit="Magnesia or lime looping in open beds", place="Tracy, California",
        c0=628.0, low=528.0, basis="STRATOS as designed (gulf_t3), the cheapest plant of this kind orderable today; Tracy publishes no cost; 395 is a MATURE lime model",
        tree={"capital": 371.0, "upkeep, labour, tax": 177.5, "gas": 26.6, "power": 23.8, "storage": 26.1, "monitoring": 3.0},
        floor={k: v / 0.93 for k, v in L_FLOOR.items()}, works={k: v / 0.90 for k, v in L_WORKS.items()},
        exp=expected(lambda r: (lambda c, x: (c / 0.90, x))(*l_draw(r)), 3), design="L fanless magnesia beds",
        maturity="first plant", limit="heat per tonne; bed area and its upkeep"))
    S.append(dict(key="B", sit="Crushed basalt on farmland", place="Sao Paulo state, Brazil (InPlanet fields)",
        c0=420.0, low=350.0, basis="model: croprock replication, central; low = at the 0.15 t/t credited to Lithos",
        tree={k: v / (48.0 / 390.0) for k, v in {"rock at gate": 14.0, "grinding": 5.0, "transport 100 km": 10.0,
              "spreading": 12.0, "farmer, overhead": 7.0}.items()} | {"monitoring, registry": 30.0},
        floor=rock(*B_FLOOR), works=rock(*B_WORKS), exp=expected(b_draw, 4), design="B quarry fines with the liming pass",
        maturity="programme of an operating kind", limit="share of the rock that reacts; haul and spreading per tonne of rock"))

    ratios, trees, results, ledger = [], [], [], []
    for i, s in enumerate(S, 1):
        f, w, e = sum(s["floor"].values()), sum(s["works"].values()), s["exp"]
        c0, tgt = s["c0"], 0.03 * s["c0"]
        ratios.append([s["sit"], s["place"], "A" if s["key"] != "B" else "A (bicarbonate, if it reaches the sea)", g(c0, 0), g(s["low"], 0), s["basis"], g(tgt), s["design"], s["maturity"],
                       g(f), g(w, 0), g(e, 0), g(f / c0, 3), g(w / c0, 3), g(e / c0, 3),
                       "yes" if w <= tgt else "no", "yes" if e <= tgt else "no", s["limit"]])
        for tier, lines in (("current cost", s["tree"]), ("3 % line (same shares)", {k: v * 0.03 for k, v in s["tree"].items()}),
                            ("floor", s["floor"]), ("if it works", s["works"])):
            for k, v in lines.items():
                trees.append([s["key"], tier, k, g(v, 2)])
        for variant, val, cls in (("current cost (T3)", c0, "study estimate"), ("floor (T3)", f, "floor"), ("if it works (T3)", w, "design"), ("expected (E20)", e, "design")):
            miss = ("PAPER CASE: " if val <= 100 else "") + "no built operation with this design; no site survey or quotation"
            ledger.append([s["design"], f"{variant}: {s['place']}", "AI model " + cls, 2025, "", "", g(val), g(f), "A", "",
                           "design lines in cost_tree.csv; monitoring; overhead", miss, s["limit"], s["key"], "D on A, N"])

    # what each needs to reach 3 %
    tgtT = 0.03 * S[0]["c0"]
    ann = sum(tw_lines.values()) - tw_lines["registry fee"]
    results.append(["T", "net t/y needed at works annual cost", g(ann / (tgtT - 4.0), 0), "t/y"])
    results.append(["T", "net t/y in works design", g(tw_net, 0), "t/y"])
    results.append(["T", "net t/y in floor design", g(tf_net, 0), "t/y"])
    results.append(["T", "gross extra gain in floor design", g(tf_gross, 0), "t/y"])
    results.append(["T", "all brucite laid down each year", g(FULL, 0), "t CO2/y"])
    results.append(["T", "untouched uptake today", g(PASSIVE, 0), "t CO2/y"])
    results.append(["T", "annual spend allowed per hectare at 10 extra t/ha, target less 4 fee", g(10 * (tgtT - 4.0), 0), "USD/ha/y"])
    for s, (lines, y, mrv, ovh) in ((S[1], P_WORKS), (S[3], B_WORKS), (S[1], P_FLOOR), (S[3], B_FLOOR)):
        tgt = 0.03 * s["c0"]; kind = "works" if (lines, y, mrv, ovh) in (P_WORKS, B_WORKS) else "floor"
        room = tgt - mrv
        need = sum(lines.values()) * (1 + ovh) / room if room > 0 else None
        results.append([s["key"], f"net t per t rock needed for 3 % with {kind} costs", g(need, 2) if need else "monitoring alone exceeds the target", "t CO2/t"])
        results.append([s["key"], f"rock cost allowed per t at {kind} yield and monitoring", g(max(0, room) * y / (1 + ovh), 2), "USD/t rock"])
    for price in (2.0, 4.5):
        for name, gj in (("MgCO3", 118 / 44.01), ("CaCO3", 178 / 44.01)):
            results.append(["L", f"reaction heat alone, {name}, gas-or-power at USD {price}/GJ", g(gj * price, 1), "USD/t CO2"])
    results.append(["L", "3 % of today's C0 (STRATOS as designed)", g(0.03 * 628), "USD/t"])
    results.append(["L", "3 % of the planned-capital basis at Shreveport (3400, not built)", g(0.03 * 3400, 0), "USD/t"])
    results.append(["P", "natural uptake of untouched Samail outcrop (4e4 t/y on about 350 x 40 km)", g(4e4 * 1000 / (350e3 * 40e3), 4), "kg CO2/m2/y"])
    results.append(["B", "Illinois trial: rock per t CO2 within four years (200 t/ha, 10.5 t/ha)", g(200 / 10.5), "t rock/t CO2"])

    keep = FULL
    for b in (0.015, 0.025):
        globals()["FULL"] = keep * b / 0.025
        lines, net, _ = tail(**T_FLOOR)
        results.append(["T", f"floor cost at {b*100:.1f} % brucite", g(sum(lines.values()) / net), "USD/net t"])
    globals()["FULL"] = keep
    for y in (0.08, 0.2, 0.4):
        results.append(["P", f"floor cost at {y} t net CO2 per t rock", g(sum(rock(P_FLOOR[0], y, P_FLOOR[2], P_FLOOR[3]).values())), "USD/net t"])
    results.append(["T", "target at the low current cost (350)", g(0.03 * 350), "USD/net t"])
    for label, d in (("first version: 53 t/ha at 10 passes plus 33,000 t/y", T_FLOOR_FIRST), ("28 t/ha at 20 passes plus 18,100 t/y", T_FLOOR)):
        lines, net, _ = tail(**d)
        results.append(["T", "floor cost, " + label, g(sum(lines.values()) / net), "USD/net t"])
    globals()["FULL"] = PASSIVE / 0.55
    lines, net, _ = tail(**T_FLOOR)
    results.append(["T", "floor cost if 55 % of the brucite already reacts (only 32,600 t/y left)", g(sum(lines.values()) / net), "USD/net t"])
    globals()["FULL"] = keep
    results.append(["P", "floor cost, first version: 0.40 t per t rock, no charge for waiting", g(sum(rock(*P_FLOOR_FIRST).values())), "USD/net t"])
    for top in (4000, 1000, 100):
        for rough in (1, 10):
            for yr in (15, 30):
                results.append(["P", f"uptake of fines under {top/1000:g} mm after {yr} years, surface {rough} x smooth", g(taken_up(yr, rough, top), 3), "t CO2/t rock"])
    # the same designs against a capture machine as designed in the same place
    MACH = {"T": (607, "desert_t3, inland Australia"), "P": (573, "desert_t3 and baseline_t3, Oman"), "L": (628, "gulf_t3, STRATOS as designed"), "B": (628, "gulf_t3, STRATOS as designed; no Brazilian figure [A]")}
    base = []
    for s in S:
        f, w, e, m = sum(s["floor"].values()), sum(s["works"].values()), s["exp"], MACH[s["key"]]
        base.append([s["key"], g(s["c0"], 0), g(f / s["c0"], 3), g(w / s["c0"], 3), g(e / s["c0"], 3), m[0], m[1], g(f / m[0], 3), g(w / m[0], 3), g(e / m[0], 3)])
        print(base[-1])
    write("baseline_check.csv", ["situation", "C0_used", "floor", "works", "expected", "machine_as_designed_there", "machine_source", "floor_vs_machine", "works_vs_machine", "expected_vs_machine"], base)
    # from this design to the present cost used by desert_t3 (420) and as C0 (415)
    bridge, d = [], dict(T_WORKS)
    for label, ch in (("T if it works", {}), ("no thinner lifts", dict(gain_lift=0.0, dep_t=0.0, dep_fix=0.0)), ("50 passes a year, gain 20 t/ha", dict(passes=50, gain_till=20.0)),
                      ("$80 a pass instead of $25", dict(pass_usd=80.0)), ("monitoring $0.8M, overhead 20 %, fee $8, 80 % credited", dict(mrv=0.8e6, ovh=0.2, fee=8.0, credit=0.8))):
        d.update(ch); lines, net, _ = tail(**d)
        bridge.append([label, g(sum(lines.values()) / net, 0), g(net, 0)])
    for p_restart in (0.5, 0.25):
        r = random.Random(SEED + 9); C = X = 0.0
        for _ in range(N):
            c, x = tail_draw(r) if r.random() < p_restart else (0.5e6, 0.0)
            C += c; X += x
        bridge.append([f"expected if the idle mine restarts with chance {p_restart:g} (0.5 M spent if not)", g(C / X, 0), ""])
    write("bridge_tailings.csv", ["cumulative change, then expected with restart risk", "usd_per_net_t", "net_t_per_yr"], bridge)
    for b in bridge: print(b)
    bought = ("heat", "power", "rock make-up, water", "storage with compression", "monitoring")
    results.append(["L", "floor on bought-in lines only (no equipment, upkeep or labour)", g(sum(L_FLOOR[k] for k in bought) / 0.93), "USD/net t"])
    steps = []
    def step_t(label, d):
        lines, net, _ = tail(**d)
        steps.append(["T", label, g(sum(lines.values()) / net), g(100 * sum(lines.values()) / net / S[0]["c0"])])
    d = dict(T_WORKS); step_t("if it works", d)
    for label, keys in (("extra uptake 28 t/ha on 70% of the area, lifts at 0.0245 per t of tailings", ("gain_till", "gain_lift", "share", "dep_t")),
                        ("monitoring 0.2 M/y fixed and fee 1/t", ("mrv", "fee")), ("passes at 10/ha", ("passes", "pass_usd")),
                        ("overhead 10%, credit 0.95, small permit cost", ("ovh", "credit", "oneoff"))):
        d.update({k: T_FLOOR[k] for k in keys}); step_t("+ " + label, d)
    for key, works, floor, s in (("P", P_WORKS, P_FLOOR, S[1]), ("B", B_WORKS, B_FLOOR, S[3])):
        cost, y, mrv, ovh = dict(works[0]), works[1], works[2], works[3]
        def step(label):
            v = sum(rock(cost, y, mrv, ovh).values())
            steps.append([key, label, g(v), g(100 * v / s["c0"])])
        step("if it works")
        y = floor[1]; step(f"+ {floor[1]} t net CO2 per t rock")
        cost = dict(floor[0]); ovh = floor[3]; step("+ floor handling costs and overhead")
        mrv = floor[2]; step(f"+ monitoring {floor[2]} per t")
    write("steps.csv", ["situation", "change (cumulative)", "usd_per_net_t", "percent_of_c0"], steps)
    for row in steps: print(row)
    write("ratios.csv", ["situation", "place", "class", "current_cost_usd_per_net_t", "current_cost_low", "current_cost_basis",
          "target_usd_per_net_t", "design", "maturity", "floor", "if_it_works", "expected", "ratio_floor", "ratio_works",
          "ratio_expected", "meets_if_it_works", "meets_expected", "main_limit"], ratios)
    write("cost_tree.csv", ["situation", "tier", "line", "usd_per_net_t"], trees)
    write("results.csv", ["situation", "quantity", "value", "unit"], results)
    write("ledger.csv", ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor",
          "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class", "scale_mt_per_yr_at_that_cost",
          "items_included", "items_missing", "binding_constraint", "source_keys", "tag"], ledger)
    for row in ratios: print(row[0], "C0", row[3], "T", row[6], "F", row[9], "W", row[10], "E", row[11], row[12:15])
    for row in results: print(row)

if __name__ == "__main__":
    main()
