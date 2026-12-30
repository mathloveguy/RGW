"""First-pass screen of routes absent from the other notes. AI desk work, not a cost estimate.
Standard library only. Writes candidates.csv, ledger.csv, sources.csv next to this file.
Tags: S opened source, D derived here, A assumed, U search excerpt only, N from a sibling note."""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CO2 = 44.01
KEQ = 26.7            # N  keq of base per t CO2 held in seawater
ETA = 1000 / KEQ / CO2  # mol CO2 per eq implied by KEQ (0.85)
TARGET = 5.0
OH = 1.10             # A  overhead, contingency
STONE = 18.5          # S  US crushed stone, 2025, $/t (USGS)
MRV_CROP = 2.71       # N  mrv note: cropland, 1 Mt/y, 2 t/ha/y, $0.23 fee
MRV_CROP_SAMPLING = 1.35  # N  sampling part of that
MRV_SEA = 2.42        # N  mrv note: metered ocean outfall, 1 Mt/y
FEE_LOW, FEE_ISO = 0.23, 3.0  # N
HAUL = 1.31           # N  load and haul, $/t moved
SPREAD = 7.0          # N  spreading rock on farmland, $/t
GRIND = 6.0           # N  grinding slag, $/t


def total(material_per_t, mrv, nf):
    return (material_per_t + mrv) * OH / nf


print("== 1. silicate in place of agricultural lime")
# Per 2 eq neutralised, f = share of acid that is carbonic. Limestone: air CO2 change
# = +f taken up (as extra bicarbonate), (1-f) rock carbon emitted. Silicate: 2f taken up, 0 emitted.
for f in (0.0, 0.3, 0.5, 0.7, 1.0):
    lime, sil = f - (1 - f), 2 * f
    print(f"f={f:.1f}: limestone {lime:+.1f}, silicate {sil:+.1f}, swap {sil-lime:.1f} mol CO2 per 2 eq;"
          f" extra uptake {f:.1f}, avoided rock-carbon release {1-f:.1f}")
SWAP = CO2 / 100.09   # t CO2 per t CaCO3 equivalent
RATE = 1.0            # A  t CCE per ha per year


def crop_mrv(sig, fee, years=5):
    # sampling cost scales as signal^(-2/3) (mrv note formula); $0.65 delay cost for 5-yearly rounds [N]
    return MRV_CROP - MRV_CROP_SAMPLING - FEE_LOW + fee + MRV_CROP_SAMPLING * (2 / (sig * years)) ** (2 / 3) + 0.65


def aglime(premium, f, react, fee, nf, base):
    # base: CO2 the slag would have taken up anyway, t per t slag [N, 9-107 kg/t outdoors]; slag CCE 0.7 [A]
    y = SWAP * f * react - base / 0.7
    return total(premium / y, crop_mrv(y * RATE, fee), nf), y


ag_fav, y_fav = aglime(0, 0.7, 1.0, FEE_LOW, 0.97, 0.009)
ag_iso, _ = aglime(0, 0.7, 1.0, FEE_ISO, 0.97, 0.009)
ag_cen, y_cen = aglime(GRIND / 0.7, 0.5, 0.8, FEE_ISO, 0.95, 0.05)  # A slag CCE 0.7
ag_par, _ = aglime(0, 0.5, 0.8, FEE_LOW, 0.95, 0.05)
room = (TARGET * 0.97 / OH - crop_mrv(y_fav * RATE, FEE_LOW)) * y_fav
print("FIRST-PASS monitoring shortcut below is superseded by the CHECK lines (it omits area records per hectare)")
print(f"swap {SWAP:.2f} t CO2/t CCE; removal part {y_fav:.2f} favourable, {y_cen:.2f} central")
print(f"price parity: ${ag_fav:.1f} favourable, ${ag_par:.1f} at central chemistry, ${ag_iso:.1f} with $3 registry fee;"
      f" central with grinding ${ag_cen:.0f}")
print(f"largest price premium at $5, favourable: ${room:.2f} per t CCE")
us = (10, 25)  # S  Mt/y US lime applied, past two decades
scale1 = [u * SWAP * 0.5 for u in us]
print(f"US ceiling, f=0.5, all lime swapped: {scale1[0]:.1f}-{scale1[1]:.1f} Mt/y")

print("== 2. cooling tower as contactor, waste-lime machine")
d_best, d_cen = 39.0, 104.0          # N levers (d)
tower_best = d_best - 11 - 8.1 / 2   # contactor+fan line gone; half of O&M gone [A]
tower_cen = d_cen - 15 - 26 / 2
evap_m3_h = 2000                     # A  1000 MWe tower
blow = evap_m3_h / (5 - 1) * 8766    # 5 cycles of concentration [A], m3/y
co2_y = 0.5e6 * 0.5                  # N 0.5 Mt/y passing; A half captured
loss = blow * 0.2 / co2_y            # 0.2 eq/L alkali held in the loop [A]
SODA = 150 / 18.87                   # S price; $/keq
print(f"best ${tower_best:.0f}, central ${tower_cen:.0f}; blowdown loses {loss:.1f} keq/t = ${loss*SODA:.0f}/t as soda ash")

print("== 3. bought natural bases")
LIM = TARGET / KEQ
print(f"limit ${LIM:.3f}/keq")
bases = {}
for n, price, keq_t, y in (
        ("brucite if priced as crushed stone", STONE, 34.29, 34.29 / KEQ),
        ("brucite at $150/t [A]", 150, 34.29, 34.29 / KEQ),
        ("soda ash", 150, 18.87, 0.288),            # y: hybrids note
        ("trona if priced as crushed stone", STONE, 13.27, 0.119),
        ("lime mud, free, one haul", HAUL, 19.98, 0.30)):
    bases[n] = price / y
    print(f"{n}: ${price/keq_t:.2f}/keq, ${price/y:.0f}/t CO2 before anything else; $5 allows ${TARGET*y:.1f}/t")

print("== 4. waste iron oxide buries sulfide")
FEY = 4 * ETA * CO2 / 55.85          # t CO2 per t Fe, 2Fe(OH)3+4SO4 -> 2FeS2+8 eq


def mud(fe2o3, dry, conv, handling, mrv, nf):
    y = fe2o3 * 0.699 * dry * FEY * conv
    return total(handling / y, mrv, nf), y


m_fav = mud(0.45, 0.75, 0.8, 3, MRV_SEA, 0.95)
m_cen = mud(0.35, 0.70, 0.3, 12, 5.1, 0.90)
lab = 5.2 / 32.06 * 2 * ETA * CO2    # kg CO2 per t mud, 5.2 g S/kg, FeS (2 eq per S)
m_lab = total(12 / (lab / 1000), 5.1, 0.9)
need = 3 / ((TARGET * 0.95 / OH) - MRV_SEA) / (0.45 * 0.699 * 0.75 * FEY)
need_y = 3 / ((TARGET * 0.95 / OH) - MRV_SEA)
full = 0.45 * 0.699 * FEY
print(f"{FEY:.2f} t CO2/t Fe; {full:.2f} t per dry t mud at full pyritisation (45% Fe2O3)")
print(f"favourable ${m_fav[0]:.1f} at {m_fav[1]*1000:.0f} kg/wet t; central ${m_cen[0]:.0f} at {m_cen[1]*1000:.0f}; "
      f"lab short-contact {lab:.0f} kg/t -> ${m_lab:.0f}")
print(f"$5 with $3 handling needs {need_y:.2f} t/wet t = {need*100:.0f}% of Fe as pyrite (above 100% is impossible)")
h = 1.31
need_h = h / ((TARGET * 0.95 / OH) - MRV_SEA)
print(f"$5 with $1.31 handling needs {need_h:.2f} t/wet t = {need_h/(0.45*0.699*0.75*FEY)*100:.0f}% of Fe")
pipe = 0.5  # A  $/wet t, refinery slurry pipeline already in place
print(f"pipeline at ${pipe}/wet t: $5 needs {pipe/((TARGET*0.95/OH)-MRV_SEA)/(0.45*0.699*0.75*FEY)*100:.0f}% of Fe;"
      f" cost at 80% ${mud(0.45, 0.75, 0.8, pipe, MRV_SEA, 0.95)[0]:.1f}, at 30% ${mud(0.45, 0.75, 0.3, pipe, MRV_SEA, 0.95)[0]:.1f}")
print(f"bought ore $99.07/t, 62% Fe: ${99.07/(0.62*FEY):.0f}/t CO2; sea floor for 1 Mt/y at 2-10 t/ha/y: 100,000-500,000 ha")
scale4 = 170 * 0.35 * 0.699 * FEY * 0.3
print(f"all 170 Mt/y of mud at central conversion: {scale4:.0f} Mt/y")

print("== 5. more slag on rice paddies")
ypad = 0.7 * 2 * SWAP * ETA * 0.5 * 0.8
pad = total((HAUL + GRIND + SPREAD) / ypad, crop_mrv(ypad, FEE_ISO), 0.93)
pad_fav = total((HAUL + SPREAD) / (0.8 * 2 * SWAP * ETA * 0.8), crop_mrv(0.48, FEE_LOW), 0.95)
print(f"central ${pad:.0f}, favourable ${pad_fav:.0f}")

print("== 6. slag or ultramafic aggregate on unpaved roads")
yr = 0.06                            # N/A  mid of 9-107 kg/t outdoors
prem6 = (TARGET / OH - 2.71) * yr
road = total(HAUL / yr, 2.71, 0.9)
print(f"allowed premium ${prem6:.2f}/t stone; one extra 1.31 haul makes ${road:.0f}; 50 Mt/y [U] -> {50*yr:.0f} Mt/y")

print("== 7. nitrogen fertiliser form")
kgN = CO2 / 14.007                   # kg CO2 per kg N if each N yields one H+ and each H+ loses one CO2
nh3 = 450 / 0.9072 / 822             # S price per short ton; $/kg N
print(f"upper bound {kgN:.2f} kg CO2/kg N; $5 allows ${TARGET*kgN/1000:.4f}/kg N = {TARGET*kgN/1000/nh3*100:.1f}% of ammonia N at ${nh3:.2f}/kg")
n10 = 0.10 / (kgN / 1000)
print(f"a $0.10/kg N premium [A] costs ${n10:.0f}/t")

print("== 8. crystal-growth inhibitor in hard water")
inh = {}
for lab8, dose, price, mol in (("favourable", 0.2, 3, 0.5), ("central", 0.2, 4, 0.2)):
    inh[lab8] = total(dose / 1000 * price / (mol * CO2 / 1e6), MRV_SEA, 1)
    print(f"{lab8}: {dose} g/m3 at ${price}/kg, {mol} mol/m3 kept -> ${inh[lab8]:.0f}/t")

print("== 9. olivine as beach sand")
beach = {}
for l9, prem, y in (("favourable", STONE - 10, 0.8), ("central", 30, 0.2)):
    beach[l9] = total(prem / y, MRV_SEA, 0.9)
    print(f"{l9}: premium ${prem}/t, {y} t/t in the crediting period -> ${beach[l9]:.0f}")

print("== 10. carbonate fines into respiring mud")
print(f"bought stone ${STONE/0.30:.0f}/t; free fines, $1.31 haul ${HAUL/0.30:.1f} before spreading and monitoring")
benth = total(HAUL / 0.30, MRV_SEA, 0.95)
benth_c = total(STONE / 0.30 + 10 / 0.3, 5.1, 0.9)

print("== 11. leaching alkali soils to the sea")
keq_ha = 0.02 * 1.4 * 10000          # 20 meq/kg over 1 m [A]
soil = keq_ha / KEQ * 0.5            # half already carries CO2 [A]
s11 = [total(c / soil, MRV_SEA, 0.95) for c in (500, 2500)]
print(f"{soil:.1f} t/ha once; $5 allows ${TARGET*soil:.0f}/ha; at $500-2,500/ha ${s11[0]:.0f}-{s11[1]:.0f}/t")

print("== 12-13. silicate in bedding or manure; rock powder in place of potash")
yb = 0.3 * 0.2                       # N basalt ceiling as solid carbonate..bicarbonate; A 20% reacts in ten years
sub = (TARGET * 0.95 / OH - MRV_CROP) * yb
bed = total((STONE + HAUL) / yb, MRV_CROP, 0.9)
print(f"allowed project subsidy ${sub:.2f}/t rock; buying the rock costs ${bed:.0f}/t CO2")

# ---- check: monitoring of the lime swap with the mrv note's cropland model (mrv.py), 1 Mt/y, 5-yearly ----
SIG = 0.45*0.3 * 0.2*1300*1e4 * 2*0.044/1000 / 2   # N paired per-sample noise, t CO2/ha
CORE = 2*(15 + 400/20 + 30 + 43.75)                # N $ per before-and-after sample
PROG = 600*173.47 + 2*2080*93.65                   # N programme $/y
ZU, U = 0.5244, 0.20                               # N 30th percentile, 20% systematic error
DELAY5 = 5*(1 - sum(1.075**-k for k in range(5))/5)


def mrv_field(d, fee, area=1.0, T=5):
    """$ per t for a signal of d t CO2/ha/y; area = records $/ha/y."""
    s = 2*((SIG**2 + (d*T)**2)**0.5)/(d*T)
    Q = 1e6*T
    best = min(n*CORE/Q + 5*min(1.0, ZU*(U*U + s*s/n)**0.5) for n in range(30, 60001, 10))
    return PROG/1e6 + area/d + best + fee + DELAY5


MRV_INPUT = PROG/1e6 + FEE_LOW + 5*ZU*U          # A input-metered crediting, no field sampling


def swap(y, premium, mrv_usd, nf):
    return total(premium/y, mrv_usd, nf)


y_f = SWAP*0.7*1.0 - 0.009/0.7
fav_field = swap(y_f, 0, mrv_field(y_f, FEE_LOW), 0.97)
fav_norec = swap(y_f, 0, mrv_field(y_f, FEE_LOW, area=0), 0.97)
fav_input = swap(y_f, 0, MRV_INPUT, 0.97)
y_c = SWAP*0.5*0.8 - 0.05/0.7
cen_field = swap(y_c, GRIND/0.7, mrv_field(y_c, FEE_ISO), 0.95)
RNV = 22/77                                       # S steel slag against ag lime, effective value (2003 study)
y_d = SWAP*0.62*1.0 - 0.009/RNV                   # f=0.62: West and McBride 38% dissolved by nitric acid
prem_d = STONE/RNV - STONE + (1/RNV - 1)*HAUL     # price parity per tonne, more tonnes needed
doc_field = swap(y_d, prem_d, mrv_field(y_d, FEE_ISO), 0.95)
room_in = (TARGET*0.97/OH - MRV_INPUT)*y_f
print(f"CHECK lime swap, air removal only: documented ${doc_field:.0f}, central ${cen_field:.0f}, favourable ${fav_field:.1f};"
      f" no area records ${fav_norec:.1f}; input-metered ${fav_input:.1f} (premium room ${room_in:.2f}/t CCE)")
print(f"CHECK removal y: favourable {y_f:.3f}, central {y_c:.3f}, documented {y_d:.3f} t CO2 per t CCE;"
      f" central at the 22/77 slag value {SWAP*0.5*0.8-0.05/RNV:.3f}")
pipe_iso = [total(0.5/(0.45*0.699*0.75*FEY*c), MRV_SEA - FEE_LOW + FEE_ISO, 0.95) for c in (0.8, 0.3)]
print(f"CHECK red mud pipeline with $3 fee: ${pipe_iso[0]:.1f}-{pipe_iso[1]:.1f}")
print(f"CHECK nitrogen, ammonium salts up to 2 H+ per N: {2*kgN:.1f} kg CO2/kg N; $0.10 premium ${n10/2:.0f}/t")
print(f"CHECK Mg(OH)2 at $490-796/t: ${490/(34.29/KEQ):.0f}-{796/(34.29/KEQ):.0f}/t CO2")


def r(a, b):
    return f"{a:.1f}-{b:.0f}" if a < 10 else f"{a:.0f}-{b:.0f}"


# id, candidate, covered where, project pays, cost, limit, additional, class, scale, verdict
C = [
 (1, "Silicate in place of agricultural lime", "one line in catalytic (liming practice); not analysed", "price difference; monitoring; overhead", r(fav_field, doc_field),
  "F7 additionality, monitoring of a weak signal", "air removal only; the avoided rock-carbon release is excluded", "A", f"{scale1[0]:.1f}-{scale1[1]:.1f} (US ceiling)", "cannot reach $5 under the mrv note's field monitoring; $%.1f paper corner needs input-metered crediting"%fav_input),
 (2, "Cooling towers or building ventilation as contactor", "covered: hybrids concepts 8, 9", "alkali loop; lime sink; water; monitoring", r(tower_best, tower_cen),
  "F4 base, F3 handling", "yes, if the lime is idle", "A", "0.25 per large tower, capped by lime", "cannot reach $5"),
 (3, "Bought brucite, soda ash, trona, lime mud", "covered: challenge F4, hybrids and waters (trona), wastelime (lime mud: no sink)", "the base", r(bases['brucite if priced as crushed stone'], bases['soda ash']),
  "F4 base", "yes", "A", "", "cannot reach $5"),
 (4, "Waste iron oxide (red mud) into sulfidic sea mud", "red mud air carbonation in minerals, enrich/sink, korea; iron-sulfide idea in catalytic (bought iron)", "loading, barge, placing, monitoring", r(m_fav[0], m_cen[0]),
  "F3 handling; London Protocol bars barge dumping", "yes if natural iron is limiting", "A if pyrite stays buried (unproven)", f"{scale4:.0f} (all mud, assumed yield)", "cannot reach $5 by barge (sea dumping barred); no operating solids pipeline found"),
 (5, "More slag fertiliser on rice paddies", "not in notes", "grinding, haul, spreading, monitoring", r(pad_fav, pad),
  "F3 handling", "existing programme is baseline", "A", "", "cannot reach $5"),
 (6, "Reactive aggregate on unpaved roads", "not in notes", "price difference, monitoring", f"{road:.0f}",
  "F3, F7", "slag already goes to roads", "A", f"{50*yr:.0f} (US, dated tonnage)", "cannot reach $5"),
 (7, "Less acid-forming nitrogen fertiliser", "not in notes", "price premium", f"{n10/2:.0f}-{n10:.0f} at $0.10/kg N",
  "F4 base (as avoided acid)", "avoided release, not removal", "A", "", "cannot reach $5"),
 (8, "Scale inhibitor to keep hard water from precipitating", "not in notes", "chemical, dosing, monitoring", r(inh['favourable'], inh['central']),
  "F5 water", "avoided release, not removal", "A only once in the sea", "", "cannot reach $5"),
 (9, "Olivine as beach-nourishment sand", "covered: waters (coastal olivine)", "price difference over sand", r(beach['favourable'], beach['central']),
  "F4 base, kinetics", "yes", "A", "", "cannot reach $5"),
 (10, "Carbonate fines into respiring sea mud", "partly covered: waters (limestone fines)", "stone or haul, placing", r(benth, benth_c),
  "F3, F4", "part re-precipitates", "A", "", "cannot reach $5"),
 (11, "Leach natural soda out of alkali soils to the sea", "not in notes; cf. soda brine", "drainage, leaching water", r(s11[0], s11[1]),
  "F5 water", "yes where the base would stay put", "A", "", "cannot reach $5"),
 (12, "Silicate in livestock bedding or manure", "not in notes", "rock, haul, monitoring", f"{bed:.0f}",
  "F3 handling", "yes", "A", "", "cannot reach $5"),
 (13, "Silicate rock powder in place of potash", "not in notes", "subsidy, monitoring", f"{bed:.0f} if rock is bought",
  "F3 handling, F7", "existing sales are baseline", "A", "", "cannot reach $5"),
]
with open(os.path.join(HERE, "candidates.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow("id,candidate,in_notes,project_pays,first_pass_usd_per_net_t,binding_limit,additional,durability_class,scale_mt_per_yr,verdict,tag".split(","))
    for c in C:
        w.writerow(c + ("D on A, first-pass screen",))

HEAD = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,"
        "lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,"
        "binding_constraint,source_keys,tag").split(",")
KEYS = {1: "tsao;kukla;usgs_slag;msu_slag;west;n_mrv;n_challenge", 2: "trellis;techcrunch;usgs_soda;n_levers;n_hybrids", 3: "usgs_stone;usgs_soda;n_challenge;n_hybrids",
        4: "rm_sulfide;gustafsson;poulton;gsa;wiki_rm;usgs_iron;n_mrv;london;cr_geo;alteo", 5: "n_minerals;n_challenge", 6: "trnews;n_slag", 7: "usgs_n",
        8: "zavarin", 9: "usgs_stone;n_waters", 10: "usgs_stone;n_hybrids", 11: "n_hybrids", 12: "usgs_stone;n_minerals", 13: "usgs_stone;n_minerals"}
NF = {1: "0.95-0.97", 2: "0.77-0.92", 4: "0.90-0.95", 5: "0.93-0.95", 6: "0.90", 8: "1", 9: "0.90", 10: "0.90-0.95", 11: "0.95", 12: "0.90", 13: "0.90"}
# no value is offered as "lowest credible": these are screens
with open(os.path.join(HERE, "ledger.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(HEAD)
    for c in C:
        cost = c[4].split(" ")[0]
        w.writerow(["sweep", c[1], "AI calculation, first-pass screen", "mixed", "", NF.get(c[0], ""), cost, "", c[7].split(" ")[0], "",
                    c[3], "permits; land; toxicity control; closure; capital charge not varied", c[5], KEYS[c[0]], "D on A, first-pass screen"])
    w.writerow(["sweep", "Lime swap, input-metered crediting at price parity (paper corner, not a pass)", "AI calculation, first-pass screen",
                "mixed", "", "0.97", f"{fav_input:.1f}", "", "A", "", "programme staff; $0.23 levy; 20% systematic-error discount; overhead",
                "field sampling; area records; verifier; any registry method that allows this; permits; metals testing; price premium above zero",
                "needs price parity, carbonic share 0.7, full reaction and crediting from tonnage alone", KEYS[1], "D on A, first-pass screen"])
    lo, hi = (mud(0.45, 0.75, c, pipe, MRV_SEA, 0.95)[0] for c in (0.8, 0.3))
    w.writerow(["sweep", "Red mud by a refinery slurry pipeline, none found operating (paper corner, not a pass)", "AI calculation, first-pass screen",
                "mixed", "", "0.95", f"{lo:.1f}-{hi:.1f}", "", "A", "", "placing at assumed $0.50/wet t; monitoring at metered-outfall cost",
                "registry fee above $0.23; seafloor monitoring; marine dumping permit; toxicity control; closure",
                "share of iron that becomes lasting pyrite (42% needed)", KEYS[4], "D on A, first-pass screen"])

D = "2026-12-31"
S = [
 ("tsao", "https://essd.copernicus.org/articles/18/8801/2026/", "US agricultural lime 10-25 Mt/y over the past two decades (section 4.5); 15-25 Mt/y 1954-1987 (abstract); read through a page-summary tool", "opened"),
 ("kukla", "https://groups.google.com/g/carbondioxideremoval/c/j-SjCa3sD-k", "Repost of the preprint abstract: liming can remove more than basalt projects, especially in less acid soil. Paper itself not opened", "opened"),
 ("usgs_slag", "https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-iron-steel-slag.pdf", "US sales 16 Mt; prices from a few cents to about $140/t; average $40; some slags used as soil conditioner", "opened"),
 ("usgs_stone", "https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-stone-crushed.pdf", "Average $18.50/t, 2025 estimate; 1% for agricultural uses", "opened"),
 ("usgs_soda", "https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-soda-ash.pdf", "Average $150/t f.o.b., 2025 estimate", "opened"),
 ("usgs_iron", "https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-iron-ore.pdf", "62% fines $99.07/t delivered Tianjin, first nine months of 2025", "opened"),
 ("usgs_n", "https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-nitrogen.pdf", "Ammonia $450 per short ton, 2025 estimate", "opened"),
 ("usgs_mg", "https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-magnesium-compounds.pdf", "No brucite price given; magnesite and brucite resources 13 billion t", "opened"),
 ("usgs_wo", "https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-wollastonite.pdf", "Price data unavailable", "opened"),
 ("techcrunch", "https://techcrunch.com/2021/02/24/noya-labs-turns-cooling-towers-into-direct-air-capture-devices-for-co2-emissions/amp", "Company claims, Feb 2021: under $100/t, 0.5-1 t/day per device; no measured result", "opened"),
 ("trellis", "https://trellis.net/article/capturing-carbon-one-cooling-tower-time/", "One creamery pilot; 0.55-1.1 t/day expected; permanent storage not disclosed", "opened"),
 ("noya_blog", "https://www.noya.co/news/raising-our-sail-to-leverage-dac-tailwinds", "TLS error; search excerpt says the company committed to standalone projects", "could_not_open"),
 ("yespress", "https://yespress.io/noya", "403; search excerpt says the company wound down in 2025", "could_not_open"),
 ("rm_sulfide", "https://eprints.whiterose.ac.uk/99779/", "Accepted manuscript PDF: raw red mud took up 5.2 mg S/g from 4.66 mg/L sulfide water, laboratory", "opened"),
 ("poulton", "https://eprints.whiterose.ac.uk/466/1/raiswellr7.pdf", "Goethite, magnetite and hematite react with sulfide on a time-scale of tens of days; ferrihydrite in minutes to hours", "opened"),
 ("gustafsson", "https://bg.copernicus.org/articles/16/437/2019/", "Abstract: iron-sulfide burial up to 26% of missing Baltic Proper alkalinity source; Fe is the ultimate limiting factor. Model", "opened"),
 ("gsa", "https://www.globalseafood.org/advocate/can-burying-sulfide-with-reactive-iron-capture-millions-of-tons-of-carbon/", "Fish-farm model 2-10 t CO2/ha/y; $110-300 with iron ore, unit not stated", "opened"),
 ("wiki_rm", "https://en.wikipedia.org/wiki/Red_mud", "170 Mt red mud in 2023; Fe2O3 5-60%; sea disposal stopped from 2016 (secondary source)", "opened"),
 ("zavarin", "https://agris.fao.org/search/ru/records/65df05b40f3e94b9e5d42dd1", "Abstract: about 0.2 mg/L inorganic phosphate stopped calcite precipitation in simple solutions", "opened"),
 ("trnews", "https://onlinepubs.trb.org/Onlinepubs/trnews/tr-news-60-02.pdf", "Search excerpt only: 50 Mt/y of stone added to US unpaved roads; age of article unclear", "not_opened_excerpt"),
 ("west", "https://www.canadianwollastonite.com/wp-content/uploads/2021/11/The-contribution-of-agricultural-lime-to-carbon-dioxide-emissions-in-the-United-States.pdf", "West and McBride 2005 text: net 0.059 t C per t limestone; about 38% dissolved by nitric acid", "opened"),
 ("msu_slag", "https://archive.lib.msu.edu/tic/golfd/article/2003nov47.pdf", "Table: ECCE 22 steel furnace slag, 27 blast furnace slag, 77 agricultural lime (one study, one sample each)", "opened"),
 ("london", "https://www.epa.gov/sites/default/files/2015-10/documents/lpamended2006.pdf", "Art. 1.4 dumping = disposal from vessels, aircraft, platforms; Annex 1 closed list without industrial waste", "opened"),
 ("cr_geo", "https://comptes-rendus.academie-sciences.fr/geoscience/articles/10.5802/crgeos.341/", "2026: Gardanne solid red mud discharge ended January 2016, residual liquid effluent since; no sulfide or pyrite data; page-summary tool", "opened"),
 ("alteo", "https://icsoba.org/assets/files/publications/2021/Shorts/BR16S%20-%20Improvement%20of%20Discharged%20Water%20Quality%20by%20Alteo%20Gardanne.pdf", "Suspended solids 75,000 to 35 mg/L; company moving from bauxite to hydroxide feed", "opened"),
 ("imarc", "https://www.imarcgroup.com/news/magnesium-hydroxide-price-index", "Mg(OH)2 $490-796/t by country, price-index vendor; no natural brucite price", "opened"),
 ("calanques", "https://calanques-parcnational.fr/en/waste-discharge-sea-gardanne-factory", "403; not retried", "could_not_open"),
 ("effluent_ii", "https://www.sciencedirect.com/science/article/pii/S2666765721000582", "403; not retried", "could_not_open"),
 ("seawater_v", "https://www.sciencedirect.com/science/article/abs/pii/S0025326X26000482", "403; search excerpt only on porewater Fe and Mn reduction", "could_not_open"),
 ("n_*", "../challenge ../mrv ../levers ../hybrids ../minerals ../waters ../evidence/slag ../catalytic", "Sibling notes: limits, monitoring costs, line items, prices", "opened"),
]
with open(os.path.join(HERE, "sources.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["key", "url", "what_was_read", "date_opened", "status"])
    for k, u, t, s in S:
        w.writerow([k, u, t, D if s == "opened" else "", s])
