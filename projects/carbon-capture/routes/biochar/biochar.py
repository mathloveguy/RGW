#!/usr/bin/env python3
"""Cost per net tonne CO2 of field-kiln ("artisan") biochar. Stdlib only; writes CSVs.
Tags as in README: S read in source, D derived, A assumed, U unverified."""
import csv, os

HERE = os.path.dirname(os.path.abspath(__file__))
CO2_PER_C = 44 / 12
GWP100 = 27.0           # U: IPCC AR6 non-fossil CH4, not reopened (the CSI standard uses 25, S)
GWP_BC, GWP_OM = 740.0, -46.0   # S: Bond et al. 2011, 100-year, black carbon (+-370) and organic matter
GWP20 = 81.0            # U: AR6 order of magnitude (CSI v1.0 quotes 86, S)
EUR = 1.15              # A: US$ per euro
INR = 14509 / 169       # D: from the Anker page's two figures, S
WORKDAYS = 26           # A: paid days per month

living_india = 14509 / WORKDAYS / INR                 # D from S
reported_india = 500 / INR                            # D from S (Rs 500/day)
living_malawi = 304212 / 24 / 1750                    # U wage (search text), A days and rate

fee_small = (3.00 + 0.20 + 0.30) * EUR                # S: CSI 2025 list, label+verify+retire
fee_large = (2.40 + 0.20 + 0.30) * EUR

# person-days per tonne of dry biochar: gather+prepare, tend, quench water, crush+move+apply (A)
LABOUR = {"worst": (15.0, 3.0, 1.0, 3.0), "central": (6.0, 2.0, 0.5, 2.0),
          "best": (3.0, 0.75, 0.25, 0.5), "stack": (0.75, 0.75, 0.0, 0.0)}

# C: carbon fraction; f: share counted; ch4: kg/t biochar; soc: t CO2 the residue would have
# left in soil anyway (A); buf: reversal share; other costs in US$/t biochar
BASE = {
 "documented-worst": dict(C=.62, f=.64, ch4=30, soc=.18, buf=.10, lab="worst", wage=10.0,
     kiln=100, water=12, transport=20, overhead=60, lab_test=5, audit=5, fee=fee_small),
 "central": dict(C=.65, f=.76, ch4=15, soc=.18, buf=.03, lab="central", wage=living_india,
     kiln=12, water=2, transport=5, overhead=20, lab_test=1, audit=2, fee=fee_small),
 "best-defensible": dict(C=.76, f=.82, ch4=5, soc=0, buf=0, lab="best", wage=living_india,
     kiln=4, water=.5, transport=0, overhead=8, lab_test=.3, audit=.5, fee=fee_large),
 "favorable-stack": dict(C=.80, f=.88, ch4=0, soc=0, buf=0, lab="stack", wage=4.0,
     kiln=0, water=0, transport=0, overhead=2, lab_test=.1, audit=0, fee=fee_large),
}
# share of biochar carbon counted, by reading of durability
F_A_PAC = {"documented-worst": .75, "central": .75, "best-defensible": .75, "favorable-stack": .88}
F_A_DECAY = {"documented-worst": .06, "central": .10, "best-defensible": .17, "favorable-stack": .34}

def net_per_t(p, f=None, gwp=GWP100):
    f = p["f"] if f is None else f
    stored = p["C"] * CO2_PER_C * f
    return (stored - 0.02 - p["ch4"] * gwp / 1000 - p["soc"]) * (1 - p["buf"])   # 0.02: CSI margin, S

def registry_t(p):
    """Tonnes the registry bills per t biochar: 75 % of carbon less margin, methane not deducted."""
    return p["C"] * CO2_PER_C * .75 - 0.02

def fee_net(p, net):
    """Fees are billed on registry tonnes, so they weigh more per net tonne when net is smaller."""
    return p["fee"] * registry_t(p) / net

def cost_per_t_biochar(p, wage=None, days=None):
    wage = p["wage"] if wage is None else wage
    days = sum(LABOUR[p["lab"]]) if days is None else days
    other = sum(p[k] for k in ("kiln", "water", "transport", "overhead", "lab_test", "audit"))
    return days * wage + other

def cost_per_net(p, net=None, **kw):
    net = net_per_t(p) if net is None else net
    if net <= 0:
        return None
    return cost_per_t_biochar(p, **kw) / net + fee_net(p, net)

def fmt(x, d=1):
    return "no removal" if x is None else round(x, d)

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(header); w.writerows(rows)
    print("\n== " + name); print(",".join(header))
    for r in rows: print(",".join(str(v) for v in r))

rows = []
for case, p in BASE.items():
    days = sum(LABOUR[p["lab"]])
    b = net_per_t(p); a = net_per_t(p, F_A_PAC[case]); d = net_per_t(p, F_A_DECAY[case])
    std = registry_t(p)
    rows.append([case, days, round(p["wage"], 2), round(cost_per_t_biochar(p)),
                 round(b, 2), fmt(cost_per_net(p, b)), round(a, 2), fmt(cost_per_net(p, a)),
                 round(d, 2), fmt(cost_per_net(p, d)), round(std, 2), fmt(cost_per_net(p, std)),
                 fmt(cost_per_net(p, net_per_t(p, gwp=GWP20))),
                 fmt(cost_per_net(p, wage=reported_india))])
write("results.csv", ["case", "person_days_per_t_biochar", "wage_usd_day", "cost_usd_per_t_biochar",
      "net_B", "usd_per_net_t_B", "net_A_standard_claim", "usd_A_standard_claim",
      "net_A_decay_model", "usd_A_decay_model", "net_registry_style", "usd_registry_style",
      "usd_B_gwp20", "usd_B_reported_pay"], rows)

c = BASE["central"]
sens = []
def s(name, **kw):
    p = dict(c, **kw); sens.append([name, round(net_per_t(p), 2), fmt(cost_per_net(p))])
s("central")
s("methane 5 (wood or straw, very dry)", ch4=5)
s("methane 20 (straw at 18 % water)", ch4=20)
s("methane 30 (registry default)", ch4=30)
s("methane 35 (over 25 % water)", ch4=35)
s("methane mean+1sd 90", ch4=90)
s("methane 500 (over 40 % water, 2023)", ch4=500)
s("wage reported Rs500", wage=reported_india)
s("wage Malawi living", wage=living_malawi)
s("wage US$10", wage=10.0)
s("person-days best", lab="best")
s("person-days worst", lab="worst")
s("no overhead, lab, audit", overhead=0, lab_test=0, audit=0)
write("sensitivity.csv", ["case", "net_t_per_t_biochar", "usd_per_net_t"], sens)

# What $5 requires: days allowed if every other cost except published fees were zero
need = []
for case in ("central", "best-defensible", "favorable-stack"):
    p = BASE[case]; n = net_per_t(p); room = max(0, 5 - fee_net(p, n)) * n
    need.append([case, round(fee_net(p, n), 2), round(room, 2), round(room / p["wage"], 2),
                 round(room / p["wage"] / n, 2), sum(LABOUR[p["lab"]])])
write("five_dollar.csv", ["case", "registry_fee_usd_per_net_t", "usd_left_per_t_biochar",
      "person_days_allowed_per_t_biochar", "person_days_allowed_per_t_co2", "person_days_in_case"], need)

# Cross-checks from observed money
n_c, n_std = net_per_t(c), registry_t(c)
chk = []
for name, per_t_char in (("Gujarat piece rate Rs7/kg", 7000 / INR), ("Gujarat piece rate Rs10/kg", 10000 / INR),
                         ("Nepal Pandit 2018 cost", 144.0)):
    chk.append([name, round(per_t_char), round(per_t_char / reported_india, 1),
                round(per_t_char / n_c), round(per_t_char / n_std)])
write("crosscheck.csv", ["observation", "usd_per_t_biochar", "equivalent_days_at_Rs500",
      "usd_per_net_t_central", "usd_per_registry_t"], chk)

# Scale
res_per_t = 1 / .22                                   # S: 22 % dry mass yield
days = sum(LABOUR["central"])
sc = []
for mt in (1, 100, 1000):
    char = mt / n_c
    sc.append([mt, round(char, 1), round(char * res_per_t), round(char * days),
               round(char * days / 260 * 1000)])
write("scale.csv", ["Mt_net_CO2_per_yr", "Mt_biochar", "Mt_dry_residue", "million_person_days",
      "thousand_full_time_workers"], sc)
india_burned = 93                                     # U: search text of an ICAR figure
print("\nIndia burned residue -> Mt net CO2/y:", round(india_burned / res_per_t * n_c))
print("avoided burning CH4 credit (avoided emission, not counted), t CO2e/t biochar:",
      round(res_per_t * 2.7 * GWP100 / 1000, 2), "(2.7 g/kg: U)")
print("wages: reported %.2f living India %.2f living Malawi %.2f" % (reported_india, living_india, living_malawi))
print("fees", round(fee_small, 2), round(fee_large, 2))

# Accounting bases (US$ per t on each basis), central and best-defensible
OPEN_BURN_CHAR = 0.026 / 0.31     # S: char carbon left by pile burning over kiln char carbon (Amonette summary)
BC_SHARE = 0.10                   # U: black carbon share of kiln particulates (PNNL assumption, search text)
def soot_t(pm_g_per_kg):          # t CO2e per t biochar; the rest of the particulate taken as organic matter (A)
    return pm_g_per_kg * (BC_SHARE * GWP_BC + (1 - BC_SHARE) * GWP_OM) / 1000
bases = []
for case in ("central", "best-defensible"):
    p = BASE[case]; keep = 1 - p["buf"]
    stored = p["C"] * CO2_PER_C * p["f"]
    opts = [("strict: kiln methane charged in full, residue would decay (headline)", net_per_t(p)),
            ("residue would be burned: methane not above baseline, char left by fire deducted",
             (stored * (1 - OPEN_BURN_CHAR) - .02) * keep),
            ("registry: 75 % of carbon, methane and soot not deducted", registry_t(p))]
    for pm in (11, 27, 62):       # S: mean 2016; maize cobs 2024; twigs and leaves 2023 (medians)
        opts.append(("strict, less soot at %d g/kg particulates" % pm, net_per_t(p) - soot_t(pm) * keep))
    for name, n in opts:
        bases.append([case, name, round(n, 2), fmt(cost_per_net(p, n))])
write("bases.csv", ["case", "basis", "t_per_t_biochar", "usd_per_t"], bases)

# Like-for-like with burial: residue needed and what buying it would add
RESIDUE_USD = 40 / 0.90718        # U: $40 per dry short ton, the price behind the frontier note's $39
cmp_rows = []
for case in ("central", "best-defensible"):
    p = BASE[case]; n = net_per_t(p); v = cost_per_net(p)
    cmp_rows.append([case, round(res_per_t / n, 1), round(v), round(res_per_t / n * RESIDUE_USD),
                     round(v + res_per_t / n * RESIDUE_USD)])
write("burial_comparison.csv", ["case", "t_dry_residue_per_net_t", "usd_free_residue",
      "purchase_usd_per_net_t", "usd_purchased_residue"], cmp_rows)

# Labour anchors, person-days per t biochar
purdue_h = 3060 * .97 * .95 / 16.5            # D: abstract's price, capital <3 %, labour >95 % of operating, wage
anchors = [["US Corn Belt trial, 50 kg batches", round(purdue_h / 8, 1)],
           ["same study, best kiln (80 % more output per hour)", round(purdue_h / 8 / 1.8, 1)],
           ["seller: 462 jobs, 47,862 t, if earned in 1 year", round(462 * 260 / 47862, 1)],
           ["seller: same, if over 2.5 years", round(462 * 260 * 2.5 / 47862, 1)],
           ["air-curtain burner, 400 lb/h, 2 workers (A)", round(2 / (400 / 2204.6 * 8), 1)]]
write("labour_anchors.csv", ["anchor", "person_days_per_t_biochar"], anchors)
n_b = net_per_t(BASE["best-defensible"]); tph = 400 / 2204.6
print("air-curtain burner per t CO2: person-days %.2f; fuel $%.0f at $3.7/gal (A); machine+excavator $%.0f at 2000 h, $%.0f at 800 h (U costs)"
      % (2 / (tph * 8) / n_b, 1.1 * 3.7 / tph / n_b, 86987 / (tph * 2000) / n_b, 86987 / (tph * 800) / n_b))

# Ledger
head = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,"
        "lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,"
        "items_missing,binding_constraint,source_keys,tag").split(",")
inc = "labour; kiln; water; transport; training and supervision; lab; audit; CSI fees; CH4; reversal"
miss = "soot (could remove most or all of the net); N2O; CO; NMVOC; residue price; annual registry fees; health; land; programme finance"
led = []
SRC = "corn2016,corn2023,lotz2026,csi21a,csifees,woolf2021,anker,nl2026"
for var, key, f in (("artisan kiln, class B", "B", None), ("artisan kiln, class A (standard's PAC claim)", "A", "pac"),
                    ("artisan kiln, class A (decay model)", "A", "decay")):
    def val(case):
        p = BASE[case]
        ff = None if f is None else (F_A_PAC if f == "pac" else F_A_DECAY)[case]
        n = net_per_t(p, ff); return n, cost_per_net(p, n)
    n, v = val("central"); _, low = val("best-defensible")
    gross = BASE["central"]["C"] * CO2_PER_C * (BASE["central"]["f"] if f is None else
             (F_A_PAC if f == "pac" else F_A_DECAY)["central"])
    led.append(["biochar", var, "AI model on field emission data, published fees, assumed labour", 2025,
                "" if v is None else round((cost_per_t_biochar(c) + c["fee"] * registry_t(c)) / gross), round(max(n, 0) / gross, 2),
                "no removal" if v is None else round(v), "" if low is None else round(low), key,
                "0.2 (largest programme delivery rate, not at this cost)", inc, miss,
                "labour; methane; soot", SRC, "D"])
for var, case, low in (("artisan kiln, class B, documented-worst", "documented-worst", ""),
                       ("artisan kiln, class B, favorable stack: PAPER CASE, not a cost anyone has shown", "favorable-stack", "")):
    p = BASE[case]; n = net_per_t(p); gross = p["C"] * CO2_PER_C * p["f"]
    extra = "" if case == "documented-worst" else ("PAPER CASE: priced at zero: kiln; water; transport; audit; methane; gathering beyond "
            "0.75 person-days/t; crushing and spreading; reversal; foregone soil carbon. Wage $4/day is below a living wage. Also missing: ")
    led.append(["biochar", var, "AI model; paper case" if extra else "AI model, assumed labour", 2025,
                round((cost_per_t_biochar(p) + p["fee"] * registry_t(p)) / gross, 1), round(n / gross, 2),
                round(cost_per_net(p), 1), low, "B", "none" if extra else "", inc if not extra else
                "1.5 person-days/t; $2/t overhead; lab; CSI fees", extra + miss, "labour; methane; soot", SRC, "A" if extra else "D"])
write("ledger.csv", head, led)

print("soot t CO2e/t biochar at 11, 27, 62 g/kg:", [round(soot_t(x), 2) for x in (11, 27, 62)])
print("US field study, net warming t CO2e per t biochar at 65 % carbon:", round(2.72 / .31 * .65, 1))
print("CO at GWP 2 (S: uganda2024), 54 g/kg:", round(54 * 2 / 1000, 2), " N2O at 10 % of 0.4 g/kg NOx:", round(.04 * 273 / 1000, 3))
print("person-days per t: forestry sheet %.1f; living wage over 22 days $%.1f" % (1 / .313, 169 / 22))
