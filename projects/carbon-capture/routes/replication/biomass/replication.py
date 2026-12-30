#!/usr/bin/env python3
"""Blind rebuild: buried biomass and field-kiln biochar, 2025 USD per net tonne CO2.
Run from this folder: python3 -B replication.py. Standard library only, no network.
Tags: [S] read in an opened source, [D] derived, [A] assumed, [U] unverified/search snippet.
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CO2_C = 44 / 12
CPI_2011 = 1.43      # [U] US CPI 2011->2025, recalled
CPI_2009 = 1.50      # [U] US CPI 2009->2025, recalled
SHORT = 1.1023       # short tons per tonne
YD3 = 0.76455        # m3 per cubic yard
EUR = 1.13           # [U] USD per EUR, 2025 average, recalled
GWP = 27.0           # [U] IPCC AR6 GWP100 of non-fossil methane, recalled
CRF3 = 0.075 / (1 - 1.075 ** -3)
INL = CPI_2011 * SHORT                    # [D] 2011$/short ton -> 2025$/tonne
CASES = ("documented", "central", "best")
SCALES = ("small_10kt", "programme_1Mt")

# ---- variant 1: wood in a clay-capped vault ----
V = {  # documented, central, best
 "carbon_frac": (0.479, 0.50, 0.50),      # [S] purotsb (mean 47.9 %), zeng24 (~50 %)
 "loss100": (0.088, 0.05, 0.014),         # [S] purotsb default 8.8 %; [A] mid, = zeng24 upper bound; [U] nswdpi 1.4 %
 "ch4_oxidised": (0.36, 0.36, 0.36),      # [S] purotsb quoting Chanton 2009 mean
 "baseline_left": (0.10, 0.05, 0.02),     # [A] carbon still on the forest floor after 100 y
 "buffer": (0.10, 0.05, 0.02),            # [A] reversal reserve
 "ops_t_per_dry_t": (0.060, 0.040, 0.025),# [S] inl: 0.059 full logistics per short ton; [A] rest
 "collect": (32.98 * CPI_2009 * SHORT, 23.62 * CPI_2009 * SHORT, 12.0),  # [U] usfs snippets; [A] loading only
 "owner_payment": (10.0, 5.0, 0.0),       # [A]
 "haul": (14.84 * INL, 14.84 * INL * 0.7, 14.84 * INL * 0.3),            # [S] inl 50-mile truck; [A] shorter hauls
 "density": (200.0, 250.0, 350.0),        # [A] dry kg per m3 placed; inl bale 192
 "dig_factor": (1.5, 1.3, 0.7),           # [A] side slopes; best is half above ground
 "cap_usd_m2": (33.6, 7.85, 5.0),         # [S] iowa composite cap; [D] 1.5 m clay at $4/yd3; [A]
 "thickness": (8.0, 10.0, 15.0),          # [A] m of biomass
 "place": (8.0, 5.0, 3.0),                # [A]
 "land_usd_t": (1.5, 0.6, 0.2),           # [A]
 "overhead": (0.25, 0.15, 0.10),          # [A]
}
DIG = {"small_10kt": (8.74 / YD3,) * 3, "programme_1Mt": (3.61 / YD3,) * 3}   # [S] sddot
MONITOR = {"small_10kt": (12.0, 8.0, 4.0), "programme_1Mt": (6.0, 3.0, 1.0)}  # [A] 100-y endowment, $/net t
AUDIT = {"small_10kt": (8.0, 5.0, 3.0), "programme_1Mt": (2.0, 1.0, 0.5)}     # [A]
def registry(scale, premium):                                                  # [S] puro_fees
    base = 7.75 if scale == "small_10kt" else 0.75
    return (base * (1 + premium) + 0.25) * EUR

def decay_net(loss, ox):
    """Share of buried CO2 left after decay, half of it as methane (IPCC split)."""
    return 1 - loss - loss * 0.5 * (1 - ox) * 16 / 44 * GWP

def vault(i, scale, **over):
    p = {k: v[i] for k, v in V.items()}
    p.update(over)
    vol = 1000 / p["density"]
    feed = p["collect"] + p["owner_payment"]
    bury = vol * (DIG[scale][i] * p["dig_factor"] + p["cap_usd_m2"] / p["thickness"]) + p["place"] + p["land_usd_t"]
    gross = p["carbon_frac"] * CO2_C
    net = gross * (decay_net(p["loss100"], p["ch4_oxidised"]) - p["baseline_left"]) * (1 - p["buffer"]) - p["ops_t_per_dry_t"]
    per_t = MONITOR[scale][i] + AUDIT[scale][i] + registry(scale, 0.12)
    oh = p["overhead"]
    lines = {"feedstock": feed / net, "haul": p["haul"] / net, "burial": bury / net,
             "overhead": oh * (feed + p["haul"] + bury) / net, "monitoring_registry": per_t}
    return sum(lines.values()), net / gross, lines

def straw_dry(scale="programme_1Mt"):
    """Central case only: baled stover in a salted, lined dry cell."""
    feed = (27.20 + 19.20 + 6.50 + 1.80) * INL            # [S] inl Table 8 multi-pass, no preprocessing
    haul = 8.30 * INL                                      # [S]
    vol = 1000 / 192.2                                     # [S] inl 12 lb/ft3
    bury = vol * (DIG[scale][1] * 1.3 + 2 * 33.6 / 10) + 3 + 5   # [S] cap price twice; salt <$3 yab; [A]
    gross = 0.42 * CO2_C                                   # [A]; iastate uses 0.40
    net = gross * (0.98 - 0.04) * 0.95 - 0.06              # [A] 2 % loss, 4 % would have stayed in soil
    cost = 1.15 * (feed + haul + bury) / net + MONITOR[scale][1] + AUDIT[scale][1] + registry(scale, 0.12)
    return cost, net / gross

# ---- variant 2: flame-curtain kiln or pit biochar, per tonne of dry char ----
B = {
 "carbon": (0.755, 0.755, 0.755),         # [S] plos
 "fperm100": (0.74, 0.76, 1.01 - 0.65 * 0.25),  # [S] csink; [S] woolf >=600 C at 25 C; [D] woolf eq 5 at 20 C, H/C 0.25
 "ch4_kg_t": (30.0, 15.0, 5.0),           # [S] plos mean; [A] middle; [U] dry-wood tests
 "other_co2e": (0.16, 0.16, 0.08),        # [A] CO, fuel, water; soot not counted
 "soil_baseline": (0.05, 0.03, 0.0),      # [A] residue carbon that would be in soil at 100 y
 "yield": (0.22, 0.22, 0.26),             # [S] plos
 "margin": (0.03, 0.03, 0.03),            # [S] csink 3 % margin
 "kiln_days": (51934 / 20773 / 0.180, (51934 / 20773 / 0.180 + 0.75) / 2, 1.5),  # [D] giz; [D] mean with plos; [A] 2 workers
 "other_days": (12.0, 8.0, 6.0),          # [A] collect, quench, crush, spread
 "wage": (6.0, 4.6, 3.45),                # [U] Rs 400 and Rs 300 a day at Rs 87 (snippets); [A] high
 "residue_usd_t": (15.0, 8.0, 0.0),       # [A] fodder/fuel value and lost N (17 lb/t, unl)
 "kiln_price": (1000.0, 200.0, 30.0),     # [A]; [S] giz $200; [S] plos EUR 30 shield
 "move": (10.0, 5.0, 1.0),                # [A]
 "overhead": (0.25, 0.15, 0.10),          # [A]
}
FIELD_MRV = {"small_10kt": (20.0, 15.0, 8.0), "programme_1Mt": (12.0, 8.0, 4.0)}  # [A] supervisors, phones, lab

def char(i, scale, **over):
    p = {k: v[i] for k, v in B.items()}
    p.update(over)
    labour = (p["kiln_days"] + p["other_days"]) * p["wage"]
    residue = p["residue_usd_t"] / p["yield"]
    kiln = p["kiln_price"] * CRF3 / (0.180 * 90)           # [S] 180 kg/day giz; [A] 90 days, 3 years
    gross = p["carbon"] * CO2_C
    net = (gross * p["fperm100"] - p["ch4_kg_t"] / 1000 * GWP - p["other_co2e"]
           - p["soil_baseline"] * 0.42 * CO2_C / p["yield"]) * (1 - p["margin"])
    direct = labour + residue + kiln + p["move"]
    lines = {"labour": labour / net, "feedstock": residue / net, "kiln_transport": (kiln + p["move"]) / net,
             "overhead": p["overhead"] * direct / net,
             "monitoring_registry": FIELD_MRV[scale][i] + AUDIT[scale][i] + registry(scale, 0.0)}
    return sum(lines.values()), net / gross, lines

def figures():
    rows = []
    for s in SCALES:
        for i, c in enumerate(CASES):
            for name, f in (("wood_vault", vault), ("field_biochar", char)):
                cost, nf, lines = f(i, s)
                rows.append((name, s, c, round(cost, 1), round(nf, 3), {k: round(v, 1) for k, v in lines.items()}))
    cost, nf = straw_dry()
    rows.append(("straw_dry_cell", "programme_1Mt", "central", round(cost, 1), round(nf, 3), {}))
    return rows

# ---- after the freeze: comparison with the study (its figures are typed from its notes) ----
MT = "programme_1Mt"
STUDY = {"vault": 19.9, "vault_low": 13.3, "residue": 26.1}   # ancillary: Zeng vault, $40/dry short ton residue

def reconciled():
    """Study's gross lines with this note's net factor, monitoring and registry; its labour in this note's kiln model."""
    v = [vault(i, MT) for i in range(3)]
    pm = [x[2]["monitoring_registry"] for x in v]
    low_central = (STUDY["vault"] + STUDY["residue"]) / v[1][1] + pm[1]
    best_bought = (STUDY["vault_low"] + STUDY["residue"]) / v[2][1] + pm[2]
    char_c = char(1, MT, kiln_days=10.5, other_days=0.0, wage=6.5)[0]
    char_b = char(2, MT, kiln_days=4.5, other_days=0.0, wage=6.5)[0]
    return low_central, v[1][0], best_bought, char_c, char_b

def sensitivity():
    c = lambda **k: vault(1, MT, **k)[0]
    b = lambda **k: char(1, MT, **k)[0]
    return [
        ("wood_vault central", c()),
        ("wood_vault central, registry default decay 8.8 %, no methane oxidation", c(loss100=0.088, ch4_oxidised=0.0)),
        ("wood_vault central, decay 1.4 %", c(loss100=0.014)),
        ("wood_vault central, residue and collection free", c(collect=0.0, owner_payment=0.0)),
        ("wood_vault central, double haul", c(haul=V["haul"][1] * 2)),
        ("wood_vault central, double digging cost", c(dig_factor=2.6)),
        ("wood_vault PAPER: best case, no collection, haul or digging", vault(2, MT, collect=0.0, haul=0.0, dig_factor=0.0)[0]),
        ("field_biochar central", b()),
        ("field_biochar central, free residue", b(residue_usd_t=0.0)),
        ("field_biochar central, methane 30 kg/t", b(ch4_kg_t=30.0)),
        ("field_biochar central, methane 5 kg/t", b(ch4_kg_t=5.0)),
        ("field_biochar central, wage 6.5", b(wage=6.5)),
        ("field_biochar PAPER: best, 0.75 kiln days, wage 3", char(2, MT, kiln_days=0.75, wage=3.0)[0]),
    ]

def checks():
    """Independent check (second session), after the freeze: branch-wood decay, loose slash, soot, small scale."""
    out = []
    for s in SCALES:
        add = lambda n, r: out.append([f"check: {n}", s, "", round(r[0], 1), round(r[1], 3)])
        add("wood central, decay 13.9 % (lab-landfill branches, Wang and Barlaz 2016)", vault(1, s, loss100=0.139))
        add("wood central, registry defaults 8.8 %, no oxidation", vault(1, s, loss100=0.088, ch4_oxidised=0.0))
        add("wood free slash, loose (250 kg/m3, decay 5 %)", vault(2, s, loss100=0.05, density=250.0))
        add("straw dry lined cell, central", straw_dry(s))
        for soot in (0.033, 0.4):     # t CO2e per t char: Isometric default; study's low case
            for label, i, days in (("best", 2, 4.5), ("central", 1, 10.5)):
                for ch4 in (B["ch4_kg_t"][i], 30.0):
                    add(f"biochar {label}, study wage, methane {ch4:g} kg/t, soot {soot} t/t",
                        char(i, s, kiln_days=days, other_days=0.0, wage=6.5, ch4_kg_t=ch4, other_co2e=B["other_co2e"][i] + soot))
    out.append(["check: net factor, hardwood branches 28.5 % decay, 36 % oxidised, before other deductions", MT, "", "no net removal",
                round(decay_net(0.285, 0.36), 3)])
    return out

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)

def main():
    figs = figures()
    with open(os.path.join(HERE, "frozen.csv"), encoding="utf-8") as f:          # read only
        frozen = {(r["variant"], r["scale"], r["case"]): r["usd_per_net_t"] for r in csv.DictReader(f)}
    for n, s, c, cost, nf, _ in figs:
        assert float(frozen[(n, s, c)]) == cost, (n, s, c)
    keys = ["feedstock", "labour", "haul", "burial", "kiln_transport", "overhead", "monitoring_registry"]
    rows = [[n, s, c, cost, nf] + [l.get(k, "") for k in keys] for n, s, c, cost, nf, l in figs]
    rows += [["sensitivity: " + n, MT, "", round(x, 1), ""] + [""] * len(keys) for n, x in sensitivity()]
    rows += [r + [""] * len(keys) for r in checks()]
    write("results.csv", ["variant", "scale", "case", "usd_per_net_t", "net_factor"] + keys, rows)

    lo, hi, bought, cc, cb = reconciled()
    F = {k: float(v) for k, v in frozen.items() if v.replace(".", "").isdigit()}
    g = lambda n, c: F[(n, MT, c)]
    comp = [
        ("buried wood or residue", "documented", g("wood_vault", "documented"), 200, "200-254",
         "study: top of a review range, no monitoring; mine: cautious inputs, registry default decay"),
        ("buried wood or residue", "central", g("wood_vault", "central"), 55, f"{lo:.0f}-{hi:.0f}",
         "residue and vault lines agree per gross tonne; study's assumed net factor is 0.85, mine 0.68; study omits monitoring"),
        ("buried residue, bought", "best", "", 39, f"{bought:.0f}", "study's $39 has no net factor, monitoring or fee; its lines with mine added"),
        ("buried waste wood, free at landing", "best", g("wood_vault", "best"), "11.5-22", f"{g('wood_vault', 'best'):.0f}-{vault(2, MT, loss100=0.05, density=250.0)[0]:.0f}",
         "study floor omits handling, monitoring and losses; upper value is loose slash with 5 % decay"),
        ("buried crop straw, dry lined cell", "central", g("straw_dry_cell", "central"), 55, f"{g('straw_dry_cell', 'central'):.0f}",
         "study applies a wood vault and $40 residue to crop residue; straw needs dry storage"),
        ("field biochar", "documented", g("field_biochar", "documented"), 1071, "470-1071",
         "study net 0.40 t/t char and an assumed $10 wage; neither is a documented cost"),
        ("field biochar", "central", g("field_biochar", "central"), 100, f"{cc:.0f}", "study's wage and days; residue at $8/t kept (study: free)"),
        ("field biochar", "best", g("field_biochar", "best"), 23, f"{cb:.0f}", "study's wage and days"),
    ]
    out = []
    for v, c, mine, st, rec, why in comp:
        d = round(mine / st - 1, 2) if isinstance(mine, float) and isinstance(st, int) else ""
        out.append([v, c, mine, st, d, rec, why])
    write("comparison.csv", ["variant", "case", "frozen_usd", "study_usd", "frozen_vs_study", "reconciled_usd", "reason"], out)

    H = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,"
         "lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,"
         "binding_constraint,source_keys,tag").split(",")
    nf = {(n, c): x for n, s, c, _, x, _ in figs if s == MT}
    def led(name, key, inc, miss, bind, src):
        mid = g(key, "central")
        low = {"wood_vault": round(vault(2, MT, loss100=0.05, density=250.0)[0], 1),
               "field_biochar": round(char(2, MT, kiln_days=4.5, other_days=0.0, wage=6.5, other_co2e=B["other_co2e"][2] + 0.033)[0], 1)}.get(key, "")
        return ["replication/biomass", name, "AI model on published inputs", 2025, round(mid * nf[(key, "central")], 1),
                nf[(key, "central")], mid, low, "B", 1, inc, miss, bind, src, "D on S, A and U"]
    write("ledger.csv", H, [
        led("wood in a clay-capped vault", "wood_vault", "collection; haul; pit; cap; land; overhead; 100-y monitoring; registry; decay methane; baseline; buffer",
            "liability beyond 100 years; measured vault decay", "wood handling cost and buried-wood methane", "usfs_snip;inl;sddot;iowa;purotsb;puro_fees;zeng24;wang2016;ximenes"),
        led("baled straw in a salted, lined dry cell", "straw_dry_cell", "farm payment; baling; storage; haul; lined cell; overhead; monitoring; registry",
            "liner life beyond 100 years; best case not built", "price of baled straw", "inl;yab;sddot;iowa"),
        led("field-kiln biochar", "field_biochar", "labour; residue; kiln; field checks; audit; registry; methane; soil baseline",
            "soot (0.033-0.4 t CO2e per t char, tested in results.csv); health; seller margin", "labour days and kiln methane", "plos;giz;csink;woolf;puro_fees;isom_biochar"),
    ])
    for r in rows:
        print(*r[:5])
    for r in out:
        print(*r[:6])
    print("grass / branch methane if fully digested, t CO2e per dry t:", round(144.4 * 0.000716 * GWP, 2), round(62.6 * 0.000716 * GWP, 2))

if __name__ == "__main__":
    main()
