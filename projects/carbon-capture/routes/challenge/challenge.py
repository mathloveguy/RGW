#!/usr/bin/env python3
"""Challenge study: attempts to build a <= $5 per net tonne air-removal route.
Stdlib only. Prints every number used in README.md and writes attempts.csv, ledger.csv, sources.csv.
Tags: S read in an opened source, D derived here, A assumed, U unverified (search excerpt only),
N taken from a sibling note in ../ (its own tag applies there)."""
import csv, math, os
HERE = os.path.dirname(os.path.abspath(__file__))

M = 44.01e-6                    # t CO2 per mol
YR = 3.156e7                    # s
C_AIR = 420e-6 * 101325 / (8.314 * 298.15)      # mol/m3
CRF = 0.075
EFF = 0.85                      # N mol CO2 per eq in seawater (../waters, equilibrium)
LOAD_HAUL = 0.22 + 1.09         # N $/t, Baptiste loading + hauling (../minerals)
HAUL_ALL = 1.64                 # N with auxiliary/road and supervision (no dozing)
TRUCK = 0.336                   # N $/t-km (../waters)
PASS = 18.82 * 2.4711           # N $/ha per field pass (../minerals)
# ../mrv cost structure, $/y: programme, per metered or surveyed site, fee $/t, uncertainty discount $/t
MRVP = {"solid": (493666, 25000, .23, .42), "solid_lean": (246833, 15000, .05, .16),
        "ocean": (893666, 226339, .23, .39), "ocean_lean": (446833, 226339, .05, .04)}


def puro(q):
    """N Puro schedule in ../mrv: EUR 4.00 at 100 kt/y, 0.90 at 1 Mt/y; log interpolation (A), 1.13 USD/EUR."""
    x = min(1, max(0, math.log10(q / 1e5)))
    return 1.13 * 4.0 * (0.90 / 4.0) ** x


def isometric(q):
    """N Isometric list price in ../mrv: $3 at 500 kt/y and above, $6 at 100 kt/y; includes the verifier."""
    return 3.0 if q >= 5e5 else 6.0 - 3.0 * min(1, max(0, math.log(q / 1e5) / math.log(5)))


def mrv(kind, q, sites):
    """Central kinds pay the Puro fee; lean kinds pay a $0.05 fee that no registry offers."""
    p, s, fee, disc = MRVP[kind]
    if not kind.endswith("lean"):
        fee = puro(q)
    return p / q + s * sites / q + fee + disc


def show(k, v, unit="", tag="D"):
    print(f"  {k:<76} {v if isinstance(v, str) else format(v, ',.4g')} {unit} [{tag}]")


def head(t):
    print("\n" + t)


LINES = []                      # line-by-line ledger


def total(name, case, lines, overhead, net):
    """lines: list of (label, $/gross t, tag)"""
    sub = sum(v for _, v, _ in lines)
    lines = lines + [(f"overhead, insurance, closure at {overhead:.0%}", sub * overhead, "A")]
    tot = sub * (1 + overhead) / net
    print(f"  -- {name} / {case}")
    for l, v, t in lines:
        print(f"       {l:<66} {v:8.2f} [{t}]")
        LINES.append([name, case, l, round(v, 2), t])
    print(f"       {'TOTAL per net t (net factor %.2f)' % net:<66} {tot:8.2f}")
    LINES.append([name, case, f"TOTAL per net t at net factor {net}", round(tot, 2), "D"])
    return tot


R = {}
# ---------------------------------------------------------------- 1 carbide-lime yards
head("1. Acetylene (carbide) lime: till the storage yards where they lie")
PURITY, RHO = 0.75, 700.0       # S zkg 70-80 wt% Ca(OH)2; A dry bulk density, kg/m3
N = RHO * PURITY / 0.07409      # mol Ca(OH)2 per m3


def uptake(de, n=N, t=1.0):     # t CO2/ha after t years
    return math.sqrt(2 * de * C_AIR * n * YR * t) * M * 1e4


# two independent ways to an effective diffusivity
n_mortar = 240 / 0.07409        # A 240 kg Ca(OH)2 per m3 of mortar
x_mortar = 1.0e-3 * math.sqrt(365)              # U 1 mm per sqrt(day), air-lime mortar
de_mortar = x_mortar ** 2 * n_mortar / (2 * C_AIR * YR)
n_plate = 0.5 * 2240 / 0.07409
de_plate = 0.015 ** 2 * n_plate / (2 * C_AIR * 0.5 * YR)        # U 3 cm plate, both faces, 6 months
U_LO, U_HI = uptake(de_mortar), uptake(de_plate)
show("Deff from air-lime mortar carbonation / Abanades plate example", f"{de_mortar:.1e} / {de_plate:.1e}", "m2/s", "D on U")
show("first-year uptake of freshly turned carbide lime, low / high", f"{U_LO:.0f} / {U_HI:.0f}", "t CO2/ha", "D on U")
show("solid-carbonate capacity of the dry slag", PURITY * 44.01 / 74.09, "t CO2/t")
hauled = LOAD_HAUL / (1 - .35) / (PURITY * 44.01 / 74.09 * .88)
show("same slag loaded and hauled once instead (35% moisture, 88% conversion)", hauled, "$/t for haul alone", "D on S,U,N")
show("  if converted 100%", LOAD_HAUL / (1 - .35) / (PURITY * 44.01 / 74.09), "$/t")


TILL, LIFE = 0.2, 20          # A tilled depth, m; A project life, years


def yard(area, sites, u, n, mult, kind, r_use, fixed, over, net=.97, base=.15, say=None, strip=None):
    """r_use: share of the material that would otherwise replace limestone in cement (net benefit zero)."""
    extra = (u * math.sqrt(n) - base * u) * (1 - r_use)
    q = extra * area
    ln = [("field passes", n * PASS * mult / extra, "N/A"),
          ("site supervision, access, dust control (fixed)", fixed / q, "A"),
          ("MRV (../mrv cost structure)", mrv(kind, q, sites), "N/A")]
    stock = TILL * RHO * PURITY * 44.01 / 74.09 * .88 * 1e4 / 1000       # t CO2/ha held by the tilled depth
    share = max(0, 1 - stock / (extra * LIFE))                          # share of CO2 needing fresh material exposed
    wet = 1 / (PURITY * 44.01 / 74.09 * .88) / (1 - .35)                 # t wet material moved per t CO2
    ln.append(("strip the carbonated layer once tilled depth is used up", (strip if strip is not None else .22 if kind.endswith("lean") else LOAD_HAUL) * wet * share, "A/N"))
    if say:
        return total("carbide-lime yards", f"{say}; {area:,.0f} ha, {q/1e3:,.0f} kt/y", ln, over, net), q
    return sum(v for _, v, _ in ln) * (1 + over) / net, q


def best_n(*a, **k):
    return min((yard(a[0], a[1], a[2], n / 4, *a[3:], **k)[0], n / 4) for n in range(2, 17))[1]     # at most 4 passes/y: the restart law is untested


for key, a in {
    "one yard": (50, 1, U_LO, 2.0, "solid", .30, 50e3, .15),
    "28 yards pooled, central": (1400, 28, U_LO, 2.0, "solid", .30, 28 * 15e3, .15),
    "28 yards pooled, favorable": (1400, 28, U_HI, 1.0, "solid_lean", 0.0, 100e3, .10)}.items():
    n = best_n(*a)
    c, q = yard(a[0], a[1], a[2], n, *a[3:], say=f"{key}, {n:.2f} passes/y")
    R["yard " + key] = (c, q)
YARD_HAUL = yard(a[0], a[1], a[2], n, *a[3:], strip=LOAD_HAUL)[0]      # last case is the favorable one
show("favorable yards, spent layer hauled ($1.31/t) and not only loaded ($0.22/t)", YARD_HAUL, "$/net t", "D on N")


def area_for_5(u, mult, kind, r, over, per_site=50, fx=15e3):
    lo, hi = 50, 1e6
    def f(ar):
        a = (ar, ar / per_site, u, mult, kind, r, fx * ar / per_site, over)
        return yard(a[0], a[1], a[2], best_n(*a), *a[3:])
    if f(hi)[0] > 5:
        return None, f(hi)[0]
    while hi / lo > 1.01:
        m = math.sqrt(lo * hi)
        lo, hi = (lo, m) if f(m)[0] <= 5 else (m, hi)
    return hi, f(hi)[1]


print("  area of trafficable 50 ha yards needed to average $5:")
for lab, a in {"central inputs": (U_LO, 2.0, "solid", .30, .15), "central, but high uptake": (U_HI, 2.0, "solid", .30, .15),
               "central, but none has another use": (U_LO, 2.0, "solid", 0., .15),
               "favorable inputs": (U_HI, 1.0, "solid_lean", 0., .10)}.items():
    ar, q = area_for_5(*a)
    show("   " + lab, "never; limit $%.1f" % q if ar is None else f"{ar:,.0f} ha, {q/1e3:,.0f} kt/y")
show("cement credit lost per mol Ca / CO2 bound per mol Ca as carbonate", "1 / 1", "so net 0 if the lime would have gone to cement")
show("  as dissolved bicarbonate in the sea instead: 2 x 0.85 - 1", 2 * EFF - 1, "mol per mol")

# ---------------------------------------------------------------- 2 slurry-fed pools
head("2. Acetylene-lime slurry spread into shallow carbonation pools")
OH, KRX, DL, H = 0.04, 8.5, 1.9e-9, 0.83        # mol/L sat. Ca(OH)2; m3/mol/s; m2/s; Henry (dimensionless) [A]
v = H * math.sqrt(KRX * OH * 1000 * DL)
U_POOL = v * C_AIR * M * YR * 1e4
show("film uptake of a clean, crust-free saturated Ca(OH)2 surface", U_POOL, "t CO2/ha/y", "D on A")
for lab, m2 in (("greenhouse film, material only", .51), ("algae pond, minimally lined", 7.91), ("heap-leach pad", 28.9)):
    show(f"capital charge alone at that uptake: {lab} ${m2}/m2", m2 * CRF / (U_POOL / 1e4), "$/t", "D on N")
show("same with air-side resistance, bulk transfer 4 mm/s [A]", 1 / (1 / v + 1 / 4e-3) * C_AIR * M * YR * 1e4, "t CO2/ha/y", "D on A")
BASE_POOL = 0.15               # A share of the slurry's uptake that would happen in the stockpile anyway, as for yards
R["pool lined"] = (total("acetylene-lime pools", "minimal liner", [
    ("pond capital $7.91/m2", 7.91 * CRF / (U_POOL / 1e4), "N"), ("labor, pumping, crust breaking", 1.0, "A"),
    ("MRV at 1 Mt/y, 10 sites", mrv("solid", 1e6, 10), "N/A")], .15, .95 * (1 - BASE_POOL)), 1e6)
R["pool unlined"] = (total("acetylene-lime pools", "unlined earth dikes at $0.25/m2, crust-free, 1 Mt/y", [
    ("pond capital $0.25/m2", .25 * CRF / (U_POOL / 1e4), "A"), ("labor, pumping, crust breaking", .3, "A"),
    ("MRV lean at 1 Mt/y, 4 sites", mrv("solid_lean", 1e6, 4), "N/A")], .10, .97 * (1 - BASE_POOL)), 1e6)
for lab, base in (("stockpile would carbonate 69% anyway (preprint, carbide slag)", .69),):
    show("unlined pool if the " + lab, R["pool unlined"][0] * (1 - BASE_POOL) / (1 - base), "$/net t", "D on S")
water = (1.5 * 1e6 / U_POOL * 1e4 - 2.101e6 * 9) / 1e6     # m3 make-up per t CO2: A 1.5 m/y net evaporation less slurry water
show("make-up water in a dry climate (1.5 m/y net evaporation)", water, "m3/t", "D on A,U")
show("unlined pool plus that water at $0.05/m3", R["pool unlined"][0] + water * .05 * 1.1 / (.97 * .85), "$/net t", "D on A")
show("area for 1 Mt/y at that uptake", 1e6 / U_POOL / 100, "km2")
show("dry slag for 1 Mt/y at 0.476 t/t", 1 / .476, "Mt/y", "D on U")
show("PVC output that makes it, at 1.5-1.9 t slag per t PVC", f"{1/.476/1.9:.1f}-{1/.476/1.5:.1f}", "Mt/y", "D on U")

# ---------------------------------------------------------------- 3 slag into cooling water
head("3. Self-dusting ladle slag fed to a coastal power plant's cooling-water outfall")
DALK = 500e-6                   # A eq per kg allowed rise, below runaway precipitation (../waters)
G_M3 = DALK * 1025 * EFF * 44.01                # g CO2 per m3
show("CO2 carried by dilution water at +500 umol/kg", G_M3, "g/m3")
show("water per tonne CO2", 1e6 / G_M3, "m3")
flows = {"Hanul nuclear, 5.625 bn t in Jan-Aug 2020 [S]": 5.625e9 * 12 / 8 / 1.025,
         "Hanbit nuclear, 354.6 m3/s [U, abstract excerpt]": 354.6 * YR,
         "Dangjin coal, 6.04 GW at 60% load [U/A] x 0.156 km3/TWh [S]": 6.04 * 8.76 * .6 * .156e9,
         "all South Korean plants, 58.5 km3/y [S]": 58.5e9,
         "all coastal plants, 300 km3/y (satellite estimate) [S]": 300e9,
         "all coastal plants, 1,066 km3/y (upper estimate) [S]": 1066e9}
CAP = {}
for k, f in flows.items():
    CAP[k] = f * G_M3 / 1e6
    show("ceiling, " + k, CAP[k] / 1e3, "kt CO2/y")
q_fav = CAP["Dangjin coal, 6.04 GW at 60% load [U/A] x 0.156 km3/TWh [S]"]
DALK_PH, REAL, GRIND = 400e-6, 0.70, 30      # D pH 8.6 cap (below); A inside 0.6-0.8 (../waters); A kWh/t (../waters 15-40)
q = q_fav * DALK_PH / DALK                    # gross t CO2 at equilibrium uptake
grind = ("grinding to 50-200 um, 30 kWh/t at $0.08 (mill capital not priced)", GRIND * .08 / .4, "A/N")
NET_C = (.95 - GRIND * .4 / 1000 / .4) * REAL / EFF
def ph(dta, dic=2060e-6, ta0=2300e-6):        # seawater near 18 C, approximate constants [A]
    K1, K2, KB, KW = 10**-5.93, 10**-9.05, 10**-9.24, 10**-13.4
    lo, hi = 6.0, 11.0
    for _ in range(60):
        m = (lo + hi) / 2; h = 10**-m
        ta = dic * (K1 * h + 2 * K1 * K2) / (h * h + K1 * h + K1 * K2) + 4.16e-4 * KB / (KB + h) + KW / h - h
        lo, hi = (m, hi) if ta < ta0 + dta else (lo, m)
    return lo
show("pH before CO2 uptake at +400 / +500 umol/kg (Korean effluent limit 8.6)", f"{ph(400e-6):.2f} / {ph(500e-6):.2f}", "", "D on A")
show("slag needed there at 0.4 t/t (milled-slag lab yield)", q_fav / .4 / 1e3, "kt/y")
R["outfall one"] = (total("slag to cooling water", f"one plant alone, {q/1e3:.0f} kt/y", [
    ("slag handling to the feeder: extra $1.31/t", LOAD_HAUL / .4, "N"), ("silos, feeders, screens $5M", 5e6 * CRF / q, "A"),
    ("4 operators and upkeep $0.5M/y", .5e6 / q, "A"), grind, ("MRV", mrv("ocean", q, 1), "N/A")], .15, NET_C), q)
R["outfall pooled"] = (total("slag to cooling water", "ten such plants, one programme", [
    ("slag handling to the feeder: extra $1.31/t", LOAD_HAUL / .4, "N"), ("silos, feeders, screens $5M each", 5e6 * CRF / q, "A"),
    ("4 operators and upkeep $0.5M/y each", .5e6 / q, "A"), grind, ("MRV", mrv("ocean", 10 * q, 10), "N/A")], .15, NET_C), 10 * q)
R["outfall fav"] = (total("slag to cooling water", "ten plants; disposal haul already paid, no grinding, $2M, one operator, lean MRV", [
    ("extra slag handling", 0., "A"), ("silos, feeders $2M each", 2e6 * CRF / q_fav, "A"),
    ("1 operator and upkeep $0.15M/y each", .15e6 / q_fav, "A"), ("MRV lean", mrv("ocean_lean", 10 * q_fav, 10), "N/A")], .10, .95), 10 * q_fav)
show("steel output needed to supply ten plants with ladle slag alone, at 15 kg/t [U]", q_fav * 10 / .4 / .015 / 1e6, "Mt/y", "D on U")
fav0 = (2e6 * CRF / q_fav + .15e6 / q_fav) * 1.1 / .95
show("same favorable case with realized uptake 0.65 instead of 0.85", R["outfall fav"][0] * .85 / .65, "$/net t")
show("truck haul of slag to the plant, per 10 km, per t CO2", TRUCK * 10 / .4, "$/t", "D on N")
show("same favorable case if regulator data made MRV free", fav0, "$/net t")
show("pumping that water 2 m if it did not already flow, $0.065/kWh, 70%", 1e6 / G_M3 * 1025 * 9.81 * 2 / .7 / 3.6e6 * .065, "$/t")

head("Favorable cases if a registry's published fee replaces the $0.05 fee (Puro / Isometric)")
for k, ov, net in (("yard 28 yards pooled, favorable", .10, .97), ("pool unlined", .10, .97), ("outfall fav", .10, .95)):
    c, qq = R[k]
    F = [c + (f(qq) - .05) * (1 + ov) / net for f in (puro, isometric)]
    show(k, f"{c:.2f} -> {F[0]:.2f} / {F[1]:.2f}", "$/net t", "D on N")

# ---------------------------------------------------------------- 4 tidal flat
head("4. Unground slag fines on a macro-tidal shore")
for x in (.036, .3, 1.0):
    R[f"tidal {x}"] = ((LOAD_HAUL / (.4 * x) + mrv("ocean", 1e6, 4)) * 1.1 / .95, 1e6)
    show(f"handling + MRV at reaction extent {x:.1%}", R[f"tidal {x}"][0], "$/net t", "D on N,A")

# ---------------------------------------------------------------- haul audit (added 31 Dec 2026)
head("13. Haul credit applied evenly: tidal shore and cooling water")
NETS, OVS, YLD = .95, .10, .4            # as in attempt 4; 0.4 t/t is a milled-slag lab yield
P0, S0, _, D0 = MRVP["ocean"]
FEES = {"Puro": puro, "Isometric": isometric}
HAULS = {"haul already paid, no loading": 0.0, "haul already paid, loading charged": .22, "loading and haul charged": LOAD_HAUL}


def shore(h, x=1.0, fee=puro, q=1e6, sites=4, extra=0.0):
    """$/net t; h and extra are $/t slag."""
    return ((h + extra) / (YLD * x) + P0 / q + S0 * sites / q + fee(q) + D0) * (1 + OVS) / NETS


SHORE, WATER = {}, {}
for fl, f in FEES.items():
    for hl, h in HAULS.items():
        for x in (1.0, .3, .036):
            SHORE[fl, hl, x] = shore(h, x, f)
        show(f"shore, {hl}, {fl} fee, at 100 / 30 / 3.6 %", " / ".join(f"{SHORE[fl, hl, x]:.2f}" for x in (1.0, .3, .036)), "$/net t")
        total("tidal shore", f"{hl}; {fl} fee; 100% reaction; 1 Mt/y, 4 sites", [("slag handling", h / YLD, "N/A"), ("MRV", P0 / 1e6 + S0 * 4 / 1e6 + f(1e6) + D0, "N")], OVS, NETS)
c_of, q_of = R["outfall fav"]
for fl, f in {"note's $0.05": lambda q: .05, **FEES}.items():
    for hl, h in HAULS.items():
        WATER[fl, hl] = c_of + (h / YLD + f(q_of) - .05) * 1.1 / .95
        show(f"cooling water favorable, {hl}, {fl} fee", WATER[fl, hl], "$/net t")
lean = MRVP["ocean_lean"]
for hl, h in HAULS.items():
    show(f"shore at 100 % with the unoffered lean MRV (as cooling water favorable), {hl}", (h / YLD + lean[0] / 1e6 + lean[1] * 4 / 1e6 + .05 + lean[3]) * 1.1 / .95, "$/net t")
for x in (1.0, .3, .036):
    show(f"slag for 1 Mt CO2/y at {x:.1%} reaction, gross / net", f"{1/(YLD*x):.1f} / {1/(YLD*x*NETS):.1f}", "Mt/y")

head("Haul by truck distance instead of the mine haul price")
show("distance that $1.09 of hauling buys at $0.336/t-km", 1.09 / TRUCK, "km")
show("shore, 100 %, Puro, 10 km truck plus loading", shore(.22 + TRUCK * 10), "$/net t", "D on N")

head("Free haul: how much baseline uptake can the placement carry (additional removal only)")
BASE_KG = (9, 29, 107)          # N ../evidence/slag: 9-29 kg/t after about 30 y in lumps; 18-107 outdoor storage
for hl in ("haul already paid, no loading", "haul already paid, loading charged"):
    show(f"largest baseline share of the activity's uptake for <= $5, {hl}", 1 - SHORE["Puro", hl, 1.0] / 5, "")
BASE = {}
for x in (1.0, .3, .036):
    for kg in BASE_KG:
        b = kg / (YLD * 1000 * x)
        BASE[x, kg] = SHORE["Puro", "haul already paid, no loading", x] / (1 - b) if b < 1 else None
    show(f"shore free haul, Puro, {x:.1%} reaction, baseline {BASE_KG} kg/t", " / ".join("none additional" if BASE[x, k] is None else f"{BASE[x, k]:.1f}" for k in BASE_KG), "$/net t", "D on N,A")
q_lf = .11e6 * YLD * NETS            # S ../korea: 112,939 t of all slags landfilled in 2024
LANDFILL = shore(0, 1.0, puro, q_lf, 1)
show("Korea: net CO2 if all landfilled slag (0.11 Mt/y) were redirected", q_lf / 1e3, "kt/y", "D on N")
show("shore free haul at that scale, one site, Puro (fee held at its 100 kt value)", LANDFILL, "$/net t", "D on N")

head("Unpriced shore lines that a sibling note or an opened source can bound")
DEPTH, DENS = .1, 1.8                  # A layer m, t slag per m3
T_HA = DEPTH * 1e4 * DENS
SPREADS = {"one dozer pass $185/ha": 185 / T_HA, "one dozer pass $230/ha": 230 / T_HA, "farm lime spreading $7/t": 7.0}
for lab, v in SPREADS.items():
    show(f"spreading, {lab}: $/t slag; shore free haul at 100 % / 30 %; with loading at 100 %", f"{v:.2f}; {shore(0, extra=v):.2f} / {shore(0, .3, extra=v):.2f}; {shore(.22, extra=v):.2f}", "$/net t", "D on N,A")
show("new tidal flat covered each year by 2.5 Mt at 0.1 m", 2.5e6 / YLD / 2.5 / T_HA / 100 * 1.0, "km2/y", "D on A")
SALES, TONS = 600e6, 16e6              # S USGS MCS 2025 iron and steel slag
rest = SALES * .2 / (TONS * .97)
show("US slag average value, f.o.b. plant, all types (2024e)", 38, "$/t", "S")
show("upper average for the non-granulated slags (20 % of value, at least 97 % of tonnage)", rest, "$/t", "D on S")
show("shore free haul at 100 % if the slag's present sale is compensated at that average", shore(0, extra=rest), "$/net t", "D on S")
for lab, h in (("no loading", 0.), ("loading charged", .22)):
    show(f"largest slag value compatible with $5, {lab}", (5 - shore(h)) * NETS / (1 + OVS) * YLD, "$/t slag")

# ---------------------------------------------------------------- 14 published seawater evidence applied to attempts 3 and 4
head("14. Slag to sea with the checked seawater evidence (../evidence/slag_seawater), haul charged")
EQ = 10.7                                   # N eq/kg, the "100 % reaction" yardstick (0.4 t/t at 0.85)
UP = {"documented": .7, "central": .7, "favorable": .8}      # N mol CO2 per eq, applied once
MILL = 45 * .08 + 2.0                       # N 45 kWh/t (basalt work index) at $0.08 plus $2/t mill (A), $/t slag
CO2_MILL = 45 * .4 / 1000                   # t CO2 per t slag, 0.4 kg/kWh as in attempt 3


def yld(share, up):                          # gross t CO2 per t slag
    return EQ * 1000 * share * up * M


def profile(r):                              # A: cumulative share of the ten-year total, log in time, r in year one
    F = [0] + [r + (1 - r) * math.log10(t) for t in range(1, 11)]
    return [F[t] - F[t - 1] for t in range(1, 11)]


def dfac(w, lag=0):
    return sum(v / (1 + CRF) ** (t + lag) for t, v in enumerate(w, 1))


# ten-year share, first-year share / ten-year share. Documented has no first-year value: central shape borrowed (A)
SH = {"documented": (.036, 1 / 3), "central": (.15, 1 / 3), "favorable": (.50, .4)}
EV = {}
show("checker's rough shore figures (0.4 t/t, Puro, no delay) at 3.6 / 5 / 15 / 20 / 50 %", " / ".join(f"{shore(LOAD_HAUL, x):.1f}" for x in (.036, .05, .15, .2, .5)), "$/net t")
for case, (s10, r) in SH.items():
    y, w = yld(s10, UP[case]), profile(r)
    D = dfac(w)
    for fl, f in FEES.items():
        h, mon = LOAD_HAUL / y, (P0 + S0 * 4) / 1e6 + f(1e6) + D0      # steady programme, one cohort a year
        und = (h + mon) * (1 + OVS) / NETS
        dis = (h / D + mon) * (1 + OVS) / NETS
        lagged = (LOAD_HAUL / y / dfac(w, 3) + mon) * (1 + OVS) / NETS
        fixed = sum((P0 + S0 * 4) / 1e6 / (1 + CRF) ** t for t in range(1, 11))     # one cohort of 1 Mt, flat yearly monitoring
        one = (h + fixed + (f(1e6) + D0) * D) / D * (1 + OVS) / NETS
        EV["shore", case, fl] = (dis, und, y, 1.0)
        total("tidal shore, evidence", f"{case}: {s10:.1%} in ten years; {fl}; undiscounted (basis for comparing notes)", [("load and haul", h, "N/A"), ("MRV", mon, "N")], OVS, NETS)
        total("tidal shore, evidence", f"{case}: {s10:.1%} in ten years; {fl}; discounted", [("load and haul, divided by discount factor %.3f" % D, h / D, "N/A"), ("MRV", mon, "N")], OVS, NETS)
        show(f"shore {case} ({s10:.1%}), {fl}: discounted / undiscounted / 3-y uptake lag / lone cohort", f"{dis:.1f} / {und:.1f} / {lagged:.1f} / {one:.1f}", "$/net t", "D on N,A")
    doz = 230 / T_HA / y * (1 + OVS) / NETS
    show(f"shore {case}: add for one dozer pass, undiscounted; slag for 1 Mt/y gross; discount factor", f"{doz:.2f} $/t; {1/y:.0f} Mt/y; {D:.3f}", "", "D on N,A")

W_D = dfac([1 / 3] * 3)                      # A: CO2 uptake of dissolved alkalinity spread over years 1-3
flow = 6.04 * 8.76 * .6 * .156e9             # m3/y, Dangjin, as above
CASE3 = {"central": (.65, 250e-6, 5e6, .5e6, .15, "ocean"), "favorable": (1.0, 500e-6, 2e6, .15e6, .10, "ocean_lean")}
for case, (share, cap, capex, opex, ov, kind) in CASE3.items():
    y = yld(share, UP[case])
    q = flow * 1025 * cap * UP[case] * M     # gross t CO2/y per plant at the dose cap
    net = .95 - CO2_MILL / y
    P_, S_, _, D_ = MRVP[kind]
    for fl, f in FEES.items():
        place = [("load and haul $1.31/t slag", LOAD_HAUL / y, "N"), ("grinding to about 40 um, $5.6/t slag", MILL / y, "N/A"),
                 ("silos and feeders", capex * CRF / q, "A"), ("operators and upkeep", opex / q, "A")]
        mon = P_ / (10 * q) + S_ / q + f(10 * q) + D_
        pl = sum(v for _, v, _ in place)
        if case == "central":
            WC, WQ, WN = place, q, net
        und, dis = (pl + mon) * (1 + ov) / net, (pl / W_D + mon) * (1 + ov) / net
        EV["water", case, fl] = (dis, und, y, q)
        total("slag to cooling water, evidence", f"{case}; {fl}; undiscounted (basis for comparing notes)", place + [("MRV", mon, "N")], ov, net)
        total("slag to cooling water, evidence", f"{case}; {fl}; discounted", [(l, v / W_D, t) for l, v, t in place] + [("MRV", mon, "N")], ov, net)
        show(f"cooling water {case}, {fl}: discounted / undiscounted", f"{dis:.1f} / {und:.1f}", "$/net t", "D on N,A")
    show(f"cooling water {case}: gross CO2 per outfall at +{cap*1e6:.0f} (Dangjin flow), slag, water per t CO2", f"{q/1e3:.0f} kt/y; {q/y/1e3:.0f} kt/y; {1/(cap*UP[case]*M*1025):,.0f} m3", "", "D on N,A")
    show(f"cooling water {case}: Hanul outfall; all Korea 58.5 km3/y; world 300 km3/y", f"{8.23e9*1025*cap*UP[case]*M/1e3:.0f} kt; {58.5e9*1025*cap*UP[case]*M/1e6:.2f} Mt; {300e9*1025*cap*UP[case]*M/1e6:.1f} Mt", "gross CO2/y", "D on N")
LONE = (sum(v for _, v, _ in WC) + mrv("ocean", WQ, 1)) * 1.15 / WN
show("cooling water central, one plant alone, Puro, undiscounted", LONE, "$/net t", "D on N,A")


def step(share, cap, kwh, mill):             # superseded central -> evidence central, one change at a time, undiscounted, Puro
    y = yld(share, .7); q = flow * 1025 * cap * .7 * M
    return ((LOAD_HAUL + kwh * .08 + mill) / y + (5e6 * CRF + .5e6) / q + mrv("ocean", 10 * q, 10)) * 1.15 / (.95 - kwh * .4 / 1000 / y)


for l, v in [("superseded inputs (100%, +400, 30 kWh/t, no mill)", step(1, 400e-6, 30, 0)), ("share 65%", step(.65, 400e-6, 30, 0)),
             ("grinding 45 kWh/t", step(.65, 400e-6, 45, 0)), ("mill $2/t", step(.65, 400e-6, 45, 2)), ("dose cap +250", step(.65, 250e-6, 45, 2)),
             ("tonnes discounted", EV["water", "central", "Puro"][0])]:
    show("cooling water central, cumulative: " + l, v, "$/net t")
show("Dangjin outfall flow", flow / YR, "m3/s", "D on A,U")
show("seawater for 1 Mt CO2/y at +250, 0.7", 1e6 / (250e-6 * .7 * M * 1025) / YR, "m3/s")

head("Ten-year share a shore would need, haul charged, Puro fee, uptake 0.8, favorable time profile")
for target in (10, 5):
    for lab, D in (("undiscounted", 1.0), ("discounted", dfac(profile(.4)))):
        m_ = ((P0 + S0 * 4) / 1e6 + puro(1e6) + D0) * (1 + OVS) / NETS
        sh = LOAD_HAUL / yld(1, .8) / D * (1 + OVS) / NETS / (target - m_)
        show(f"share needed for ${target}, {lab}", f"{sh:.0%} ({sh*EQ:.1f} eq/kg)" if sh <= 1 else f"{sh:.0%}: not reachable", "")
show("S1 kill mark 1.75 eq/kg as a share; shore cost there if it were the ten-year share (Puro, 0.7, no delay)", f"{1.75/EQ:.0%}; {shore(LOAD_HAUL * .4 / yld(1.75/EQ, .7)):.1f}", "$/net t")

# ---------------------------------------------------------------- 5 Lake Van
head("5. Lake Van overflow tunnel: soda water to the Tigris headwaters")
KG = 1.6                        # N kg CO2 per t of brine at 155 meq/kg (../waters)
KM, MEUR = 10, 27.5 * 1.13      # A length; S 25-30 M EUR/km rail tunnels, N FX
for f in (20, 100, 133, 300):
    qv = f * YR * KG / 1000
    cap = KM * MEUR * 1e6
    R[f"van {f}"] = (total("Lake Van tunnel", f"{f} m3/s, {qv/1e6:.1f} Mt/y, no value put on the river", [
        (f"{KM} km tunnel, ${cap/1e6:.0f}M", cap * CRF / qv, "S/A"), ("O&M 1% of capital", cap * .01 / qv, "A"),
        ("MRV", mrv("ocean", qv, 1), "N/A")], .15, .95), qv)
c300, q300 = R["van 300"]
show("300 m3/s case with the Isometric price instead of Puro", c300 + (isometric(q300) - puro(q300)) * 1.15 / .95, "$/net t")
SAL, LIM = 22.0, 0.45           # U kg/m3 lake salinity; U/A 0.45 kg/m3 irrigation limit
dil = SAL / LIM / KG * 1000
show("river water pushed past 0.45 g/L salt per tonne CO2", dil, "m3/t", "D on U")
show("water value at which that alone reaches $5/t", 5 / dil, "$/m3")
show("damage at an assumed $0.01/m3", dil * .01, "$/t", "D on A")
show("private pipe to the sea instead, $0.11/m3 per 100 km", .11 / KG * 1000, "$/t per 100 km", "D on N")
show("runoff plus rain into the lake, 2.5 + 1.7 km3/y", 4.2e9 / YR, "m3/s", "D on U")
show("years to pass half of a 570 km3 lake at 300 m3/s", 285e9 / (300 * YR), "y", "D on U")
R["van water"] = (R["van 300"][0] + dil * .01, R["van 300"][1])
show("largest case with that water damage", R["van water"][0], "$/net t")
show("lake level fall at 300 m3/s over 3,570 km2 (U)", 300 * YR / 3.57e9, "m/y", "D on U")

# ---------------------------------------------------------------- 6 acid sulfate soil
head("6. East Trinity: reflood drained acid sulfate soil")
acid = 3000e6 / 98.08 * 2       # S 3,000 t H2SO4/y -> eq
qa = acid * EFF * M
show("CO2 kept in solution by stopping 3,000 t/y of sulfuric acid", qa, "t/y", "D on S")
show("lean programme and site MRV alone", mrv("solid_lean", qa, 1), "$/t")
show("sites this size for 1 Mt/y", 1e6 / qa, "")

# ---------------------------------------------------------------- 7 CSG brine
head("7. Queensland coal-seam-gas brine to the ocean")
gain = 2 / 105.99 * 1e6 * (EFF - .5) * M        # t CO2 per t Na2CO3 beyond burial as solid soda
qc = 5e6 * .4 * gain / 30
show("extra CO2 per t soda against burying it as solid carbonate", gain, "t/t")
show("yearly removal: 5 Mt salt [S], 40% soda [A], 30 years [A]", qc, "t/y")
kgm3 = 60 * .4 * gain
pipe = .11 * 4 / kgm3 * 1000
show("400 km pipe at $0.11/m3 per 100 km, 60 g/L brine", pipe, "$/t", "D on N,A")
R["csg"] = ((pipe + mrv("ocean", qc, 1)) * 1.1 / .95, qc)
show("pipe + MRV, with overhead", R["csg"][0], "$/net t")

# ---------------------------------------------------------------- 8 Mount Keith spigots
head("8. Mount Keith: rotate tailings spigots twice as often")
qk = 39800 * (math.sqrt(2) - 1)
show("extra uptake if fresh-surface law holds", qk, "t/y", "D on N")
show("whole $5 budget", 5 * qk, "$/y")
R["spigot"] = ((5 * 120e3 / qk + mrv("solid_lean", qk, 1)) * 1.1 / .97, qk)
show("one extra round-the-clock operator (5 x $120k [A]) + lean MRV", R["spigot"][0], "$/net t")

# ---------------------------------------------------------------- 9 Baie Verte
head("9. Baie Verte chrysotile tailings into seawater")
yb = .10 * 2 * EFF * 44.01 / 58.32
R["baie"] = ((LOAD_HAUL / yb + mrv("ocean", 1e6, 4)) * 1.1 / .95, 1e6)
show("yield if 10% brucite [A] all dissolves", yb, "t/t")
show("load, haul, MRV", R["baie"][0], "$/net t")

show("  same at the 8 kg/t measured for brucite tailings (../enrich/sink, 10% CO2)", (LOAD_HAUL / .008 + mrv("ocean", 1e6, 4)) * 1.1 / .95, "$/net t", "D on N")

# ---------------------------------------------------------------- 10 Blue Nile
head("10. Sluice basaltic reservoir silt to irrigated fields")
sed = 1 / (.30 * .06)
show("sediment per t CO2 at 0.30 t/t and 6% reacted in ten years (../minerals)", sed, "t")
show("allowance per t sediment", 5 / sed, "$/t")
R["silt"] = (.3 * sed * 1.1 / .95, 1e6)
show("at $0.30/t for flushing water (about Rp 4,575/m3 in one Indonesian case, U)", R["silt"][0], "$/net t")

# ---------------------------------------------------------------- 11 softening sludge
head("11. City lime-softening sludge to the river instead of landfill")
ys = (2 * EFF - 1) * 44.01 / 100.09
ql = 32000 * ys
show("yield if fully dissolved", ys, "t/t")
show("Des Moines, 32,000 dry tons/y [U]", ql, "t CO2/y")
R["sludge"] = (mrv("ocean_lean", ql, 1) * 1.1 / .95, ql)
show("lean MRV alone", R["sludge"][0], "$/net t")
show("separate column: avoided disposal at $54/dry ton [S]", -54 / .907 / ys, "$/t")

# ---------------------------------------------------------------- 12 canal dosing
head("12. Basalt quarry fines dosed at an irrigation canal head")
R["canal"] = ((LOAD_HAUL / (.30 * .06) + mrv("solid", 1e6, 1)) * 1.1 / .95, 1e6)
show("free stone, free water spreading, 6% reacted in ten years", R["canal"][0], "$/net t")
show("reaction extent at which handling alone is $5", LOAD_HAUL / .30 / 5 * 100, "%")

# ---------------------------------------------------------------- floors
head("Floors")
show("F1 lowest current storage + bare compressor", 2.06 + 7.89, "$/t", "D on N")
show("F1 best US site storage alone", 6.29, "$/t", "N")
for lab, kg in (("Mount Keith tailings 2.4", 2.4), ("KOH film 31", 31), ("ideal sink 123", 123)):
    show(f"F2 capital allowed per m2 at $5/t, {lab} kg/m2/y", 5 * kg / 1000 / CRF, "$/m2")
show("F3 uptake needed for loading and hauling alone to cost $5", LOAD_HAUL / 5 * 1000, "kg/t")
show("F3 with $1.8 MRV and 10% overhead also paid", LOAD_HAUL / (5 / 1.1 - 1.8) * 1000, "kg/t")
show("F4 alkalinity per tonne CO2 at 0.85", 1 / (EFF * M) / 1000, "keq")
show("F4 power price at which the reversible acid/base split alone is $5", 5 / .581, "$/MWh", "D on N")
show("F4 price per keq allowed", 5 * EFF * M * 1000, "$/keq")
for volt in (0.83, 0.3):
    kwh = 96485 * volt / (EFF * M) / 3.6e6
    show(f"F4 energy at {volt} V per charge: kWh/t, and power price giving $5", f"{kwh:.0f} kWh/t, ${5 / kwh * 1000:.1f}/MWh", "", "D on A")
show("F5 allowance for dilution water", 5 / (1e6 / G_M3), "$/m3")
show("F6 programme staff alone under $5 needs", 493666 / 5, "t/y", "D on N")
show("F6 same, lean", 246833 / 5, "t/y", "D on N")
show("F6 same, leaving $4 for everything else (lean programme and one site)", (246833 + 15000) / 1, "t/y", "D on N")


head("Capital charge at 5% / 12.5% (20-year annuity scaling of the capital lines)")
for k, cap_line, ov, net in (("pool unlined", .25 * CRF / (U_POOL / 1e4), .10, .97 * .85), ("outfall fav", 2e6 * CRF / q_fav, .10, .95)):
    show(k, " / ".join(f"{R[k][0] + cap_line * (r / CRF - 1) * (1 + ov) / net:.2f}" for r in (.05, .125)), "$/net t")

# ---------------------------------------------------------------- files
def w(name, hdr, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        c = csv.writer(f); c.writerow(hdr); c.writerows(rows)


def d(k):
    return f"{R[k][0]:.1f}"


AT = [
 ["1", "Till acetylene-lime yards in place", "yes", "Ca(OH)2 + CO2 -> CaCO3; diffusion through the carbonated layer", d("yard 28 yards pooled, central"), d("yard 28 yards pooled, favorable"), f"{R['yard 28 yards pooled, central'][1]/1e6:.3f}", "fail", "yard area; stripping the spent layer; natural carbonation and cement use; uptake unverified"],
 ["2", "Acetylene-lime slurry into shallow pools", "yes (chemistry published 2011)", "same; liquid film, crust", d("pool lined"), d("pool unlined"), "1 (assumed)", "conditional", "liner; crust; water; natural carbonation; uptake unverified; no site with 2 Mt/y of unused slag"],
 ["3", "Self-dusting ladle slag into power-plant cooling water", "combination", "CaO + 2CO2 + H2O -> Ca(HCO3)2; dilution flow", f"{EV['water', 'central', 'Puro'][1]:.1f}", f"{EV['water', 'favorable', 'Puro'][1]:.1f}", f"{EV['water', 'central', 'Puro'][3]/1e6:.3f} per plant", "fail", "dose cap per outfall; grinding; haul; no outfall yield measured"],
 ["4", "Unground slag on a macro-tidal shore", "combination", "same; grain dissolution", f"{EV['shore', 'central', 'Puro'][1]:.1f}", f"{EV['shore', 'favorable', 'Puro'][1]:.1f}", "1 (assumed)", "fail", "reaction share over ten years (15% central, 50% favorable, both assumed); haul"],
 ["5", "Lake Van overflow tunnel to the Tigris", "yes", "carbonate water takes up CO2 on dilution; gravity flow", d("van water"), d("van 300"), f"{R['van 300'][1]/1e6:.0f}", "fail", "favorable figure drains the lake faster than it is refilled and puts no value on salting about 31,000 m3 of river water per tonne"],
 ["6", "Reflood acid sulfate soil, East Trinity", "yes", "stops H2SO4 destroying bicarbonate", ">100", ">100", f"{qa/1e6:.4f}", "fail", "avoided release, not removal; tiny sites"],
 ["7", "Coal-seam-gas brine to the ocean, Queensland", "yes", "Na2CO3 + CO2 + H2O -> 2NaHCO3", d("csg"), d("csg"), f"{qc/1e6:.3f}", "fail", "pipeline and MRV on about 19 kt/y"],
 ["8", "Faster spigot rotation, Mount Keith", "combination", "Mg(OH)2 + CO2; fresh surface", d("spigot"), d("spigot"), f"{qk/1e6:.3f}", "fail", "budget of about $82,000/y is below one shift post; operations suspended since October 2024"],
 ["9", "Chrysotile tailings into seawater, Baie Verte", "combination", "Mg(OH)2 + 2CO2 -> Mg(HCO3)2", d("baie"), d("baie"), "1 (assumed)", "fail", "haul; asbestos discharge"],
 ["10", "Sluice basaltic reservoir silt to fields, Blue Nile", "yes", "silicate weathering; grain dissolution", d("silt"), d("silt"), "unknown", "fail", "about 56 t of silt per tonne; no measurable signal; baseline weathering"],
 ["11", "Lime-softening sludge to river, Des Moines", "combination", "CaCO3 + CO2 + H2O -> Ca(HCO3)2", d("sludge"), d("sludge"), f"{ql/1e6:.3f}", "fail", "hard rivers are already near calcite saturation; small sites"],
 ["12", "Basalt fines dosed at a canal head, Deccan", "combination", "silicate weathering; grain dissolution", d("canal"), d("canal"), "1 (assumed)", "fail", "reaction extent"],
]
ORDER = sorted(AT, key=lambda a: float(a[5].lstrip(">")))
for a in AT:
    a.append(str(ORDER.index(a) + 1))
show("ranking by favorable figure, attempt:cost", " ".join(f"{a[0]}:{a[5]}" for a in ORDER), "", "D")
w("attempts.csv", ["id", "attempt", "own_idea", "chemistry_and_rate_limit", "central_usd_per_net_t", "favorable_usd_per_net_t",
                   "scale_mt_per_y", "verdict", "breaking_line", "rank_by_favorable"], AT)
w("lines.csv", ["attempt", "case", "line", "usd_per_gross_t", "tag"], LINES)
HA = [  # id, attempt, material cost, then transport to the place of reaction: worst case built / central / favorable
 ["1", "acetylene-lime yards", "free, in place; central 30% of uptake assumed lost to cement use, favorable 0%", "one yard: none (in place); spent layer moved at $1.31/t", "none; spent layer $1.31/t", "none; spent layer $0.22/t", "in place: no haul to credit; 15% baseline assumed"],
 ["2", "acetylene-lime pools", "free (unused waste)", "no worst case; lined: slurry transport not priced", "not priced (assumed delivered)", "not priced (assumed delivered)", "admissible only if pools sit on the existing disposal route and replace the stockpile"],
 ["3", "slag to cooling water", "free; purchase not priced", "one plant: extra $1.31/t; truck haul from mill not priced", "extra $1.31/t; truck haul from mill not priced", "0: disposal haul already paid", "favorable credit needs a displaced disposal trip of equal length; fails anyway when charged"],
 ["4", "slag on tidal shore", "free; purchase not priced", "$1.31/t (3.6% reaction)", "$1.31/t (30%)", "$1.31/t (100%)", "was charged; credit now shown both ways"],
 ["5", "Lake Van tunnel", "free natural water; river damage 0 in favorable", "tunnel capital charged (20 m3/s)", "tunnel charged, with $0.01/m3 damage", "tunnel charged (300 m3/s)", "charged"],
 ["6", "East Trinity reflooding", "no material bought; tide brings water", "not costed", "works not priced", "works not priced", "no haul"],
 ["7", "coal-seam-gas brine", "free waste brine", "no worst case", "400 km pipe charged", "400 km pipe charged", "charged"],
 ["8", "Mount Keith spigots", "free; already placed by the mine", "no worst case", "none (existing tailings pumping)", "none (existing tailings pumping)", "operator's haul; baseline uptake subtracted through the gain only"],
 ["9", "Baie Verte tailings", "free", "8 kg/t case: $1.31/t", "$1.31/t", "$1.31/t", "charged"],
 ["10", "Blue Nile silt", "free", "no worst case", "flushing water $0.30/t silt", "flushing water $0.30/t silt", "charged as water"],
 ["11", "softening sludge", "free; avoided disposal shown apart", "no worst case", "transport to river not priced", "transport to river not priced", "free haul not shown to be admissible; fails anyway"],
 ["12", "basalt fines at canal head", "free", "no worst case", "$1.31/t; canal spreading free", "$1.31/t; canal spreading free", "charged"],
]
HONEST = {"1": f"{YARD_HAUL:.1f} (spent layer hauled, not only loaded)", "3": f"{EV['water', 'favorable', 'Puro'][1]:.1f} (Puro fee, haul charged, seawater evidence, undiscounted)", "4": f"{EV['shore', 'favorable', 'Puro'][1]:.1f} (Puro fee, haul charged, seawater evidence, undiscounted)", "2": d("pool unlined") + " (only on the existing disposal route)"}
fav = {a[0]: a[5] for a in AT}
w("haul_audit.csv", ["id", "attempt", "material_cost", "transport_worst_case_built", "transport_central", "transport_favorable", "reading", "favorable_under_haul_ruling_usd_per_net_t"],
  [r + [HONEST.get(r[0], fav[r[0]])] for r in HA])
LH = "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(",")
MISS = {"1": "land; water; caustic dust and leachate control; bearing strength", "2": "land; make-up water; slurry transport; product removal; monitoring of leachate; closure beyond overhead; freezing; liner; published registry fee ($3.8-6.0 with it); uptake rate unmeasured; no site", "3": "slag purchase; truck haul beyond about 3 km; land; metals and fluoride control; permit; loss of slag that settles before dissolving; any outfall measurement",
        "4": "slag present-use value; spreading; V, Cr and Mn control; permit; land or seabed; baseline uptake", "5": "treaty and ecological damage; route survey; value of the river water salted; lake drawdown; deep intake", "6": "bund and gate works", "7": "outfall; permit",
        "8": "pipework; dam safety", "9": "asbestos control; permit", "10": "lost hydropower; MRV", "11": "permit; dosing", "12": "canal desilting; MRV of downstream loss"}
KEYS = {"1": "zkg;mortar;abanades;natcarb_preprint;n_minerals;n_mrv", "2": "morales;natcarb_preprint;n_cycle;n_mrv", "3": "ko_kim;n_slag_sea;n_minerals;n_mrv", "4": "n_slag_sea;n_minerals;n_mrv",
        "5": "eu_tunnel;van_table;lake_budget;n_waters", "6": "qld_trinity;n_mrv", "7": "gisera;n_hybrids", "8": "n_minerals;n_mrv;n_enrich_sink", "9": "e360;n_minerals", "10": "gezira;n_minerals", "11": "fwrj;iowa;n_waters", "12": "n_minerals"}
BASE_ROWS = [["challenge", a[1], "AI calculation" + ("; PAPER CASE at the low end" if float(a[5].lstrip(">")) <= 5 else ""), "mixed 2014-2025", "", {"1": "0.97", "2": "0.81-0.82", "3": "0.90-0.92", "4": "0.95"}.get(a[0], "0.95-0.97"), f"{a[5]}-{a[4]}" if a[4] != a[5] else a[4], a[5], "A",
                      a[6], "see lines.csv", MISS[a[0]], a[8], KEYS[a[0]], "D on A"] for a in AT]
MS = "slag purchase or present-use value; spreading and grading; metals control and monitoring (V, Cr); permit; land or seabed; 100% reaction not measured"
NEW = []
UNS = "assumed share, not supported by published seawater evidence"


def row(variant, cost, net, missing, constraint, keys="n_minerals;n_mrv;n_evidence_slag", scale="1 (assumed)"):
    NEW.append(["challenge", variant, "AI calculation", "mixed 2014-2025", "", net, f"{cost:.1f}", f"{cost:.1f}", "A", scale, "see lines.csv and README haul audit", missing, constraint, keys, "D on A"])


for fl in FEES:
    for hl, tag in (("haul already paid, no loading", "free haul"), ("haul already paid, loading charged", "free haul, loading charged")):
        row(f"PAPER CASE: slag on tidal shore, {tag}, {fl} fee, 100% reaction (assumed share, not supported by published seawater evidence)", SHORE[fl, hl, 1.0], "0.95", MS + "; baseline uptake set to zero although a free haul implies the slag may react there anyway", "paper case: haul credit and additionality conflict")
    row(f"slag to cooling water, favorable inputs, haul charged $1.31/t, {fl} fee, no grinding (assumed share, not supported by published seawater evidence)", WATER[fl, "loading and haul charged"], "0.95", "slag purchase; land; metals; permit; settling loss", "outfall cap; haul beyond about 3 km not included", "n_minerals;n_mrv;ko_kim", "0.095 per plant")
for h, tag in ((0.0, "free haul"), (.22, "free haul, loading charged")):
    row(f"PAPER CASE: slag on tidal shore, {tag}, one dozer pass $230/ha, Puro fee, 100% reaction (assumed share, not supported by published seawater evidence)", shore(h, extra=230 / T_HA), "0.95", "slag purchase or present-use value; metals control and monitoring (V, Cr); permit; land or seabed; 100% reaction not measured; tidal-flat dozer rate and layer depth assumed; baseline uptake set to zero", "paper case: 100% reaction and free haul")
for fl in FEES:
    row(f"slag on tidal shore, haul charged, 30% share, {fl} fee ({UNS})", SHORE[fl, "loading and haul charged", .3], "0.95", MS, "share not supported")
    row(f"slag on tidal shore, haul charged, 100% share, {fl} fee ({UNS})", SHORE[fl, "loading and haul charged", 1.0], "0.95", MS, "share not supported")
for (att, case, fl), (dis, und, y, q) in EV.items():
    shore_ = att == "shore"
    row(f"{'slag on tidal shore' if shore_ else 'slag to cooling water'}, evidence {case} case, haul charged, {fl} fee, undiscounted", und, "0.95" if shore_ else f"{.95 - CO2_MILL / y:.2f}",
        (MS.replace("100% reaction not measured", "ten-year share not measured in the sea; baseline uptake") if shore_ else "slag purchase; settling loss; no outfall yield measurement; land; metals; permit") + f"; with tonnes discounted at 7.5%: {dis:.1f}",
        "reaction share over ten years" if shore_ else "dose cap per outfall; grinding", "n_minerals;n_mrv;n_slag_sea", "1 (assumed)" if shore_ else f"{q/1e6:.3f} per plant")
w("ledger.csv", LH, BASE_ROWS + NEW)
O, X, NOTE = "opened", "could_not_open", "sibling note, read in full"
DT = "2026-12-31"
SRC = [
 ["usgs_slag", "https://pubs.usgs.gov/periodicals/mcs2025/mcs2025-iron-steel-slag.pdf", "p. 98: 2024 slag sales 16 Mt, about $600M; average f.o.b. plant $38/t; granulated slag under 3% of tonnage, about 80% of value", O],
 ["n_evidence_slag", "../evidence/slag/README.md", "uptake by slag left outdoors, 9-107 kg/t", "sibling note, read in full"],
 ["n_korea", "../korea/README.md", "112,939 t of slag landfilled in 2024; present uses", "sibling note, read in full"],
 ["n_tailings", "../evidence/tailings/README.md", "dozer pass $185-230/ha (value taken from the later-findings lines of sibling notes)", "sibling note, search lines only"],
 ["n_slag_sea", "../evidence/slag_seawater/README.md", "shares, time, grinding, dose caps, uptake per equivalent, law; with its independent check", "sibling note, read in full"],
 ["n_tests", "../tests/README.md", "S1 kill and pass marks (lines found by search)", "sibling note, search lines only"],
 ["ko_kim", "https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2024.1338832/pdf", "Section 3.1: Korea 58.5 km3/y for 375 TWh, 0.156 km3/TWh; world 1,066 km3/y, against 300 km3/y from satellite study", O],
 ["asiae", "https://www.asiae.co.kr/en/article/2020102211090875281", "News: Hanul 5.625 bn t Jan-Aug 2020; 39.925 bn t for all reporting plants", O],
 ["hanbit", "https://bioone.org/journals/journal-of-coastal-research/volume-70/issue-sp1/SI70-061.1/Massive-cooling-water-dispersion-behavior-in-a-shallow-macro-tidal/10.2112/SI70-061.1.full", "354.6 m3/s, seen in search excerpt only", "search_excerpt"],
 ["zkg", "https://www.zkg.de/en/artikel/zkg_Application_technology_of_calcium_carbide_slag_a_case_study_concerning-3535204.html", "Sec. 2.1: 70-80 wt% Ca(OH)2; 30-40 wt% water after filter press; cement lines on 100% carbide slag at Shaanxi Beiyuan and other plants (read through a page extractor)", O],
 ["morales", "https://core.ac.uk/download/187420844.pdf", "Morales-Florez et al. 2011, weathering pools of acetylene waste: up to 88% conversion, 476 kg CO2/t; HTTP 403, abstract excerpt from search only", X],
 ["abanades", "https://pubs.rsc.org/en/content/articlehtml/2020/se/d0se00094a", "Passive Ca(OH)2 plates, 3 cm, about 6 months, $140-340/t; HTTP 403, search excerpt only", X],
 ["mortar", "https://re.public.polimi.it/retrieve/65ff30f0-4466-463c-9893-6de0117cd4ee/KEM.922.139.pdf", "About 1 mm per sqrt(day) for air-lime mortar; search excerpt only", X],
 ["wang", "https://link.springer.com/article/10.1007/s42768-021-00090-z", "Nearly 33 Mt/y carbide slag in China, under 30% used; search excerpt only", X],
 ["ttbz", "https://www.ttbz.org.cn/upload/file/20220609/6379036812409911492693391.pdf", "1.5-1.9 t slag per t PVC; slurry about 90% water; search excerpt only", X],
 ["gb18599", "https://www.chinesestandard.net/PDF.aspx/GB18599-2020", "Class II defined by leachate pH outside 6-9 (search excerpt); liner clause not verified", X],
 ["ladle", "https://link.springer.com/article/10.1007/s40831-023-00743-9", "Self-dusting of ladle slag; search excerpt only", X],
 ["mapelli", "https://www.mattech-journal.org/articles/mattech/full_html/2026/04/mt20250072/mt20250072.html", "Natural uptake of ladle and EAF slag over 30-180 days; HTTP 403, values not seen", X],
 ["eu_tunnel", "https://ec.europa.eu/regional_policy/sources/studies/assess_unit_cost_rail/annex_13_case_study_tunneling.pdf", "Rail tunnels average 25-30 M EUR/km, can exceed 80", O],
 ["van_table", "https://rd.springer.com/referenceworkentry/10.1007/978-1-4020-9212-1_191/tables/2", "Lake Van alkalinity 151-156 meq/L, pH 9.74-9.88; salinity 22 g/kg from a second paper; search excerpts only", X],
 ["qld_trinity", "https://www.qld.gov.au/environment/land/management/soil/acid-sulfate/east-trinity", "About 3,000 t sulfuric acid a year; 774 ha; A$78M estimate for lime alone", O],
 ["gisera", "https://gisera.csiro.au/wp-content/uploads/2024/12/24-00478_GISERA_FACTSHEET_W37-QldBrineReuse_WEB_241218.pdf", "Brine will contain about 5 Mt of salt over the life of the industry", O],
 ["e360", "https://e360.yale.edu/features/asbestos-mine-tailings-carbon-removal-baie-verte", "Baie Verte site; Arca: about 50 t of ultramafic tailings per t CO2", O],
 ["gezira", "https://core.ac.uk/works/126778406", "8.5 Mt/y of silt into Gezira canals; HTTP 403, search excerpt only", X],
 ["fwrj", "https://fwrj.com/techarticles/1112%20tech%203.pdf", "Gainesville lime residuals about 30 dry tons a day, $54 per dry ton for wet disposal", O],
 ["iowa", "https://dr.lib.iastate.edu/entities/publication/a4cd9d76-3831-44c3-8ad8-b12bad9d3d4b/full", "Des Moines 32,000 dry tons/y of lime sludge; HTTP 403, search excerpt only", X],
 ["kr_table13", "https://www.law.go.kr/LSW/flDownload.do?flSeq=156733297", "Enforcement Rule Table 13 (amended 2025-10-01), rows from 2021: pH 5.8-8.6 in all four zones; applicability to once-through cooling water not checked (checker)", O],
 ["moras24", "https://www.frontiersin.org/journals/climate/articles/10.3389/fclim.2024.1396487/full", "BOF/EAF slag ground to 50-200 um: dissolution on the order of days; about 420 kg CO2/t upper bound (checker, via page extractor)", O],
 ["natcarb_preprint", "https://assets-eu.researchsquare.com/files/rs-5763182/v1/8de3a2256eb3bdff734d52bf.docx", "Preprint table, not peer reviewed: stockpiled carbide slag natural carbonation ratio 68.66% (49.94-91.85), 363 kg/t, annual (checker)", O],
 ["lake_budget", "https://link.springer.com/article/10.1007/s13201-023-02095-x", "Evaporation 4.2, rain 1.7, runoff 2.5 km3/y; search summary only, page redirected to a login (checker)", X],
 ["n_minerals", "../minerals/README.md", "handling costs, passive rates, tilling model", NOTE],
 ["n_waters", "../waters/README.md", "uptake per equivalent, slag yield, lake brine gain, alkalinity prices", NOTE],
 ["n_mrv", "../mrv/mrv_by_scale.csv", "programme, site, fee and discount structure", NOTE],
 ["n_cycle", "../cycle/README.md", "installed surface costs", NOTE],
 ["n_hybrids", "../hybrids/README.md", "pipeline cost per m3, budgets", NOTE],
 ["n_enrich_sink", "../enrich/sink/README.md", "8 kg/t brucite tailings; Mount Keith operations suspended (first 30 lines read)", "sibling note, read in part"],
 ["n_biogenic_learning", "../levers/learning/README.md", "$5.2 compression floor with free energy; registry prices (first 30 lines read)", "sibling note, read in part"],
 ["n_ancillary", "../ancillary/README.md", "compression, storage", NOTE],
 ["n_bio", "../bio/README.md", "land routes, durability", NOTE],
]
w("sources.csv", ["key", "url", "what_was_read", "date_opened", "status"], [[k, u, t, DT if s != X else "", s] for k, u, t, s in SRC])
