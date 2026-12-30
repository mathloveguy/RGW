"""Three industrial 'free rides' priced per net tonne of CO2 from ambient air.
Standard library only. Run from this folder: python3 -B attempt.py
Tags: [S] source opened, [D] derived, [N] sibling note, [A] assumed.
Cases are ordered documented-worst, central, best-defensible."""
import csv
import math

CASES = ("worst", "central", "best")
# In-place monitoring + registry, $/t at 100 kt/y, and its fixed share [N replication/ancillary]
MRV100 = dict(worst=31.0, central=14.4, best=8.3)
MRV1000 = dict(worst=6.0, central=6.0, best=2.4)               # same note, at 1 Mt/y; its high end used for worst and central
MRVFIX = dict(worst=0.32, central=0.42, best=0.36)
OVERHEAD = dict(worst=0.20, central=0.15, best=0.10)          # [A]
FUEL_PASS = 40.0      # kg CO2 per hectare-pass, about 15 L diesel [A]
FUEL_WATER = 1.0      # kg CO2 per m3 pumped and spread [A]


def mrv(case, kt):
    """Fixed share spread below 100 kt/y; log-log interpolation between 100 kt/y and 1 Mt/y above it."""
    if kt > 100:
        return MRV100[case] * (kt / 100) ** math.log10(MRV1000[case] / MRV100[case])
    f = MRVFIX[case]
    return MRV100[case] * ((1 - f) + f * 100.0 / kt)


def field(case, uptake_kg, t_per_ha, passes, usd_pass, water_m3, usd_m3, flow_mt):
    """Material worked where it lies, lift by lift."""
    gross = uptake_kg / 1000 * t_per_ha                       # t CO2 per ha-lift
    ops = passes * usd_pass + water_m3 * usd_m3
    fuel = (passes * FUEL_PASS + water_m3 * FUEL_WATER) / 1000
    nf = (gross - fuel) / gross
    kt = flow_mt * uptake_kg * nf
    if nf <= 0:
        return dict(net_factor=nf, kt=0, cost=None, ops=None, ovh=None, mrv=None)
    o = ops / (gross * nf)
    h, m = o * OVERHEAD[case], mrv(case, kt)
    return dict(net_factor=nf, kt=kt, ops=o, ovh=h, mrv=m, cost=o + h + m)


out = []


def add(cand, case, r, note):
    out.append(dict(candidate=cand, case=case,
                    net_factor="" if r["net_factor"] is None else f"{r['net_factor']:.3f}",
                    kt_net_per_y=f"{r['kt']:.2f}",
                    operations=f"{r['ops']:.1f}" if r["ops"] is not None else "",
                    overhead=f"{r['ovh']:.1f}" if r["ovh"] is not None else "",
                    monitoring_registry=f"{r['mrv']:.1f}" if r["mrv"] is not None else "",
                    usd_per_net_t=f"{r['cost']:.1f}" if r["cost"] is not None else "no net removal",
                    note=note))
    return r


# ---------- 1. Bauxite residue: mud farming added where it is not done ----------
# Dry solids in one 0.6 m lift of 58 % paste [S mcmahon, willan]; solids SG 3.2 [S pinjarra]; liquor 1.02 [A]
SOL = 0.58
DENS = 1 / (SOL / 3.2 + (1 - SOL) / 1.02)
MUD_T_HA = DENS * SOL * 0.6 * 1e4
# Liquor: total caustic 19, total alkalinity 24 g/L as Na2CO3 [S icsoba25]; 2 OH- + CO2 -> CO3--
TC, TA = 19.0, 24.0
LS = 0.30 / 0.70                                              # liquor kept at 70 % solids [S mcmahon]
UP_FIELD = (TC - 0.30 * TA) / 106 * 44 * LS                   # causticity 79 % to 30 % [S mcmahon end point]
UP_FULL = TC / 106 * 44 * LS                                  # all hydroxide and aluminate
UP_PLACE = UP_FIELD * (0.42 / 0.58) / LS                      # same end point on the water present at placement, 58 % solids [D, check]
UP_TCA = 11.8                                                 # calcium aluminate to calcite, kg/t [S icsoba25]
mud = dict(                                                   # uptake, passes [A], $/pass [N, A], flow Mt/y [S]
    worst=(UP_FIELD * 0.5, 20, 250, 1.37),
    central=((UP_FIELD + UP_PLACE) / 2, 10, 200, 1.37),        # [check]
    best=(UP_TCA, 5, 100, 3.6))                                # solid carbonate only [check]
MUD = {}
for c in CASES:
    u, p, d, fl = mud[c]
    MUD[c] = add("bauxite residue farming", c, field(c, u, MUD_T_HA, p, d, 0, 0, fl),
                 f"uptake {u:.1f} kg/t; {p} passes at ${d}; {fl} Mt/y; {MUD_T_HA:.0f} t/ha per lift")

# ---------- 2. Attarat (Jordan) oil-shale ash, wetted and harrowed in lifts ----------
ASH_FLOW = 10.0 * 0.60                                        # Mt shale x ash share [S power]
ASH_T_HA = 0.15 * 1.0 * 1e4                                   # 0.15 m depth [N replication/ash], 1 t/m3 [A]
ash = dict(   # uptake kg/t [N Estonian ash], passes [N], $/pass [N], water m3/ha [A], $/m3 [A], ha open [A], lifts/y [A]
    worst=(5, 12, 600, 5000, 2.0, 50, 4),
    central=(15, 9, 250, 3000, 1.0, 150, 4),
    best=(54, 9, 100, 1000, 0.5, 300, 5))
ASH = {}
for c in CASES:
    u, p, d, w, wp, ha, n = ash[c]
    fl = min(ASH_FLOW, ha * n * ASH_T_HA / 1e6)
    ASH[c] = add("Attarat oil-shale ash", c, field(c, u, ASH_T_HA, p, d, w, wp, fl),
                 f"extra uptake {u} kg/t (Estonian values); {p} passes at ${d}; {fl:.2f} of {ASH_FLOW:.1f} Mt/y ash worked")

# ---------- 3. Crushed-concrete stock held longer and lower ----------
BULK = 1.5                                                    # t/m3 [A]
G_LONG = (26 - 1.2) / BULK                                    # 1 m for 12 months against present practice [S mit, model]
G_MID = (0.35 - 0.04) / 200 * 1000                            # 2 m, 3 months, 0.5 inch, from $/t at $200/t [S mit, D]
conc = dict(  # gain kg/t, stock price $/t [S mit], years, height m, land $/m2/y [A], rehandle $/t [N, A], finer crush $/t [A], Mt/y [A]
    worst=(G_MID * 0.5, 15, 0.25, 2, 2.0, 2.62, 1.0, 0.1),
    central=(G_MID, 10, 0.25, 2, 1.0, 1.31, 0.5, 0.25),
    best=(G_LONG, 5, 1.0, 1, 0.25, 0.0, 0.0, 1.0))
CON = {}
for c in CASES:
    g, price, yr, h, land, re, cr, fl = conc[c]
    per_t = price * 0.075 * yr + land * yr / (h * BULK) + re + cr
    fuel = 0.0 if re == 0 else 0.3                            # kg CO2 per t rehandled [A]
    nf = (g - fuel) / g
    kt = fl * g * nf
    o = per_t / (g * nf / 1000)
    m = mrv(c, kt)
    CON[c] = add("crushed-concrete stock", c,
                 dict(net_factor=nf, kt=kt, ops=o, ovh=o * OVERHEAD[c], mrv=m, cost=o * (1 + OVERHEAD[c]) + m),
                 f"gain {g:.2f} kg/t; ${per_t:.2f} per t of concrete; {fl} Mt/y")

# ---------- Tests ----------
tests = []


def t(name, val, note):
    tests.append(name)
    out.append(dict(candidate="test: " + name, case="", net_factor="", kt_net_per_y="", operations="", overhead="",
                    monitoring_registry="", usd_per_net_t=val, note=note))


t("mud, all work free", f"{MUD['best']['mrv']:.1f}", "PAPER CASE: monitoring and registry only, best uptake, 3.6 Mt/y")
r = field("best", UP_FULL + UP_TCA, MUD_T_HA, 5, 100, 0, 0, 3.6)
t("mud, best also counting dissolved soda", f"{r['cost']:.1f}", f"{UP_FULL + UP_TCA:.1f} kg/t; {r['kt']:.1f} kt/y; soda not shown to be additional or lasting")
r = field("best", UP_PLACE, MUD_T_HA, 5, 100, 0, 0, 3.6)
t("mud, best prices, end point on placement water", f"{r['cost']:.1f}", f"{UP_PLACE:.1f} kg/t; {r['kt']:.1f} kt/y")
r = field("best", UP_FIELD, MUD_T_HA, 5, 100, 0, 0, 3.6)
t("mud, best but field-proven uptake", f"{r['cost']:.1f}", f"{UP_FIELD:.1f} kg/t; {r['kt']:.1f} kt/y")
r = field("best", 54, ASH_T_HA, 9, 100, 1000, 0.5, ASH_FLOW)
t("ash, best on the whole ash flow", f"{r['cost']:.1f}", f"{r['kt']:.0f} kt/y; needs 800 ha open at once")
t("ash, whole flow, all work free", f"{r['mrv']:.1f}", "PAPER CASE: monitoring and registry only")
r = field("best", 15, ASH_T_HA, 9, 100, 1000, 0.5, 2.25)
r2 = field("best", 54, ASH_T_HA, 9, 100, 4000, 1.0, 2.25)
t("ash, best with desert evaporation", f"{r2['cost']:.1f}", "4,000 m3/ha per lift at $1 [A, check]")
t("ash, best but measured laboratory gain", f"{r['cost']:.1f}", f"15 kg/t; {r['kt']:.0f} kt/y")
r = field("best", 54, ASH_T_HA, 9, 200, 1000, 0.5, 2.25)
t("ash, best with a hired dozer", f"{r['cost']:.1f}", "$200 per pass")
r = field("best", 54, ASH_T_HA, 9, 100, 0, 0, 2.25)
t("ash, best with no added water", f"{r['cost']:.1f}", "dry ash barely reacts, so not a real case")
t("world bauxite residue, kt CO2/y low", f"{150 * UP_FIELD:.0f}", "150 Mt/y at the field end point; not a cost")
t("world bauxite residue, kt CO2/y high", f"{150 * (UP_FULL + UP_TCA):.0f}", "150 Mt/y, full reaction; not a cost")

with open("results.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(out)

HEAD = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,"
        "lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,"
        "binding_constraint,source_keys,tag").split(",")
INC = "field or yard work; water; overhead; monitoring and registry"
rows = []
for name, R, cls, miss, bind, keys in (
        ("Farm bauxite residue where it is not farmed now", MUD, "A if the carbonate stays in place; not shown",
         "loss of soda and lime to the refinery; delay to the operator; higher fee per tonne at small scale; no unfarmed site identified",
         "uptake per tonne of residue; farming already standard; monitoring at small scale", "mcmahon;willan;icsoba25;pinjarra;iai_guide"),
        ("Wet and harrow Attarat oil-shale ash in thin lifts", ASH, "A",
         "ash that sets hard; dust; delay to the operator; free lime, stacking method and natural uptake at this site unknown",
         "extra uptake never measured on this ash; depth; water", "power;lajjun;n_ash"),
        ("Hold crushed concrete longer in lower stock", CON, "A",
         "later uptake in road base; land purchase; double handling in the best case",
         "gain per tonne; stock finance; land; small yards", "mit;jact;nilim")):
    for c in CASES:
        r = R[c]
        rows.append(["redteam2/industrial", f"{name}: {c}", "AI calculation", "2025, mixed inputs not restated",
                     f"{r['cost'] * r['net_factor']:.1f}", f"{r['net_factor']:.3f}", f"{r['cost']:.1f}",
                     f"{R['best']['cost']:.1f}", cls, f"{r['kt'] / 1000:.5f}", INC, miss, bind, keys, "D on S, N and A"])
with open("ledger.csv", "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(HEAD)
    w.writerows(rows)

for o in out:
    print(o["candidate"], o["case"], o["kt_net_per_y"], o["operations"], o["overhead"], o["monitoring_registry"], o["usd_per_net_t"], "|", o["note"], o["net_factor"])
