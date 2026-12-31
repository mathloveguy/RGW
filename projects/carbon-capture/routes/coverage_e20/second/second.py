#!/usr/bin/env python3
"""Blind second list of air-removal methods; floors for those the study never priced.
Stdlib only, deterministic. Writes methods.csv and unexamined.csv next to itself."""
import csv, math, random, pathlib
HERE = pathlib.Path(__file__).resolve().parent

# status: costed | screened (rejected with a reason or partial figure) | named_no_cost | absent
# sweeps: which earlier sweep had it: C = coverage/, S = sweep_e20/, - = neither
# cost = study figure, US$ per net t, central / best unless said [N]
M = """id|method|takes_up|carbon_ends|class|main_input|status|note|study_cost|sweeps
M01|Aqueous hydroxide with kiln|KOH or NaOH|geologic store|A|heat, capital|costed|replication/reconcile_machine|249 / 184|C
M02|Solid amine, temperature or vacuum swing|amine solid|geologic store|A|heat, sorbent|costed|replication/reconcile_amine|371 / 165|C
M03|Moisture-swing resin|ion-exchange resin|mineral sink or store|A|water, resin|costed|replication/reconcile_lowest|365 / 56|C
M04|Passive lime or magnesia looping|Ca or Mg hydroxide|geologic store|A|kiln energy, land|costed|replication/looping|421 / 186|C
M05|Electrochemically regenerated air capture|hydroxide, redox carriers|geologic store|A|electricity|screened|levers/regeneration|23-310 / 20 (regeneration only)|C
M06|Ambient physisorbents (zeolite, MOF)|porous solid|geologic store|A|heat, drying|costed|levers/sorbent|13+ regeneration|-
M07|Near-cryogenic sorbent on LNG regasification cold|zeolite, MOF|geologic store|A|LNG cold|absent|||-
M08|Freezing CO2 out of air (incl. Antarctic snow)|refrigeration|snow or geologic store|A|power|screened|redteam3/engineered; hybrids|about 300 (exchangers alone)|C
M09|Membrane separation from air|gas membrane|geologic store|A|power, membrane|absent|||-
M10|CO2 removed by air-separation-unit purifiers, stored|molecular sieve|geologic store|A|concentration step|absent|||-
M11|Capture on free airflow (ventilation, wind, vehicles)|any sorbent or base|store|A|base, sorbent|costed|levers/contactor; sweep|24-76 (towers)|-
M12|Light-swing sorbents|photo-switching solid or solvent|geologic store|A|sunlight, sorbent|absent|||-
N01|Mine tailings weathered in place|Mg silicate, brucite|solid carbonate, bicarbonate|A|tilling|costed|replication/tailings|350 / 33|C
N02|Slag and other solid waste on land|Ca silicate waste|solid carbonate|A|handling|costed|inplace|220 / 24|CS
N03|Waste lime spread thinly or pooled|Ca(OH)2 waste|solid carbonate|A|spreading|costed|replication/reconcile_lime|79-117 / 13-20|C
N04|Demolished concrete carbonation|cement paste|solid carbonate|A|stock, land|costed|redteam2/industrial|3900 / 59|C
N05|Ash carbonation|free lime in ash|solid carbonate|A|passes, water|costed|replication/ash|370 / 36|-
N06|Red mud farming, with or without gypsum|soda, gypsum|calcite|A|gypsum, tilling|costed|redteam2/industrial|310 / 20|-
N07|Alkaline leachate recirculation|slag leachate|bicarbonate, carbonate|A|pumping|costed|replication/leachate|232 / 13|CS
N08|Silicate rock on cropland|basalt, olivine|bicarbonate to sea|A|rock, haul|costed|replication/croprock|417 / 127|C
N09|Rock or limestone dosed into rivers|quarry fines|bicarbonate|A|rock|costed|replication/riverfines|470-810 / 25|C
N10|Olivine or basalt on coasts|olivine sand|bicarbonate|A|quarrying, grinding|screened|waters|above 20 (stone alone)|C
N11|Slag to the sea|slag|bicarbonate|A|grinding|costed|replication/reconcile_slag|130 / 33|C
N12|Ocean liming|calcined limestone|bicarbonate|A|kiln, ship|costed|waters|99-219|C
N13|Mined brucite or natural sodium carbonate to sea|natural base|bicarbonate|A|mining|screened|sweep; waters|14-521 (base alone)|C
N14|Limestone dissolution reactors on ambient air|limestone, water|bicarbonate|A|water, reactor|screened|waters|448 (CREW price)|C
N15|Enclosed or heaped silicate weathering|crushed silicate|solid carbonate|A|rock, water|screened|minerals|none|-
N16|Surface water or seawater injected into basalt or peridotite|rock at depth|solid carbonate|A|wells, pumping|costed|hybrids|381-2472|C
N17|Natural soda brine to sea|brine alkalinity|bicarbonate|A|pipeline|costed|hybrids|34 / 8 (no site)|C
N18|Alkaline effluent no longer neutralised|dissolved base|bicarbonate|A|discharge consent|costed|replication/effluent|68-6 by size|CS
N19|Alkali added to wastewater plants|added mineral|bicarbonate|A|mineral|screened|waters|448 (price)|C
N20|Electrochemical base released to sea|NaOH from brine|bicarbonate|A|power, membranes|costed|redteam3/engineered|576 / 185|C
N21|Electrochemical acid to weather mine waste|acid and base|carbonate|A|power|screened|redteam3/engineered|110 power alone|-
N22|Alkaline springs or groundwater exposed to air|natural Ca(OH)2 water|calcite|A|flow|screened|sweep_e20|300|S
N23|Air-curing lime or magnesia building materials|binder|solid carbonate|A|binder calcination|screened|replication/looping|looping case|C
N24|Heat-activated serpentine left in air|dehydroxylated serpentine|solid carbonate|A|heat, handling|absent|||-
N25|Electrolytic seawater mineralisation|electrode base|carbonate solids, bicarbonate|A|power|screened|waters|30 (ideal energy only)|C
O01|CO2 stripped from seawater, stored|acid swing|geologic store|A|power|costed|redteam3/engineered|994 / 544|C
O02|Light-driven seawater capture|photoacid|geologic store|A|sunlight, pumping|absent|||-
O03|Artificial downwelling|seawater|deep ocean DIC|C|pumping|named_no_cost|iron/macronutrient||C
O04|Artificial upwelling|plankton|deep ocean|C|pumps|screened|coverage|fails as documented|C
O05|Air-captured CO2 to deep ocean water or sediment|any air capture|deep ocean, sediment|B|capture, ship|absent|||-
B01|Ocean iron fertilisation|plankton|deep ocean|B|iron, monitoring|costed|replication/ocean|161 / 16|C
B02|Macronutrient fertilisation|plankton|deep ocean|B|phosphate, urea|costed|replication/ocean|107 / 34|C
B03|Seaweed farmed and sunk|seaweed|deep ocean|B|farm cost|costed|bio; redteam|1518 / 25 (Sargassum)|C
B04|Bloom sinking by clay or harvest|natural plankton|deep ocean|B|clay, monitoring|named_no_cost|coverage||C
B05|Mangrove and salt marsh restoration|plants, sulfate reducers|sediment, bicarbonate|C|restoration|costed|redteam2/natural|1150 / 49|C
B06|Seagrass restoration|seagrass|sediment|C|planting|screened|redteam2/natural|0.07 t/ha/y|C
B07|Shellfish and coral calcifiers|calcifiers|shell (releases CO2)|none|farming|screened|redteam2/natural|not removal|C
B08|Whale, fish, mesopelagic restoration|animals|deep ocean|B|protection|screened|catalytic|scale 0.6 Mt|C
L01|Forest regrowth and planting|trees|standing wood|C|land|costed|standing_e20|58 expected|C
L02|Dryland forest on desalinated water|trees|standing wood|C|water|absent|||-
L03|Trees on working farmland|trees|wood, soil|C|land, labour|costed|classc_e20|79-133 expected|C
L04|Soil organic carbon management|plants|soil|C|practice, sampling|costed|classc_e20|about 90+|C
L05|Biochar|pyrolysed biomass|soil|B|residue, labour|costed|replication/biomass|112 / 22|C
L06|Buried wood and vaults|residue|burial|B|residue, lining|costed|replication/biomass|72-91 / 25|CS
L07|Salt-dried biomass in dry landfill|crops|dry burial|B|biomass, salt, liner|absent|||-
L08|Land biomass sunk in anoxic basins|residue|anoxic seabed|unproven|haul, ship|named_no_cost|coverage; target20||C
L09|Organic slurry deep injection|wet organics|wells, caverns|unproven|wells|costed|slurry_e20|291-664|CS
L10|Bio-oil injection|fast pyrolysis|wells|A|residue, pyrolyser|costed|bio|473 (price)|C
L11|Hydrochar or torrefied biomass stored|residue|burial|B|processing|absent|||-
L12|Bioenergy with capture and storage|biomass plant|geologic store|A|capture, fuel|costed|biogenic|above 124 (capital)|C
L13|Biogenic process CO2 stored|fermentation gas|geologic store|A|compression|costed|hub_e20|75 expected|CS
L14|Wood in buildings|trees|buildings|C|timber|costed|coverage|170|C
L15|Peat regrowth|peat plants|peat|C|water table|screened|bio; coverage|none at 10|C
L16|Pond, lake and wetland sediment burial|algae, plants|sediment|C|nutrients|screened|sweep_e20|1200-2800 (pit lakes)|S
L17|Dryland soil inorganic carbon by irrigation|soil water|carbonate, groundwater|unproven|water|screened|redteam2/natural|2270 m3 extra water per t|-
L18|Soil microbial inoculants|microbes|bicarbonate|unproven|inoculant, sampling|costed|microbial/fieldcheck|about 1030 expected|C
L19|Oxalate-carbonate trees|iroko and bacteria|soil CaCO3|B|calcium|costed|redteam2/natural|220000 / 19000|C
L20|Engineered crops with persistent roots|crops|soil|C|seed|screened|catalytic|no per-t cost|C
L21|Phytolith carbon|grasses|soil silica|C|variety|screened|catalytic|no per-t cost|C
L22|Desert pond microalgae buried|microalgae|burial|B|pond capital|costed|coverage|661 / 181|C
L23|Algae engineered to make durable biopolymer|algae|stored polymer|B|pond capital|absent|||-
L24|Large-herbivore rewilding (grassland, permafrost)|plants|soil, frozen soil|C|animals, land|absent|||-
L25|Halophytes on seawater, buried or kept in soil|halophytes|soil, burial|unproven|land, pumping|absent|||-
X01|Molten-salt electrolysis to solid carbon|molten carbonate|stored carbon|A|power|screened|hybrids; coverage|2487 kWh/t floor|C
X02|Other reduction to solid carbon (liquid metal, plasma)|catalyst|stored carbon|A|power|screened|hybrids; coverage|same floor|C
X03|Solar artificial photosynthesis to storable solid|catalyst|stored solid|A|sunlight, device|screened|hybrids|same floor|C
X04|Reduction to oxalate or formate salt, stored|electrode|salt burial|unproven|power, cation|absent|||-
X05|Air CO2 in polymers or carbon fibre|capture then synthesis|products|C|power|screened|coverage|none|C
X06|Air CO2 in concrete or aggregates|capture or direct cure|mineral product|A|capture|costed|minerals|115-500|C
X07|Synthetic oil or bitumen from air CO2, stored|capture and hydrogen|reservoir, asphalt|B|hydrogen|absent|||-
X08|Hydrogen- or power-fed microbes, biomass stored|chemoautotrophs|burial|B|hydrogen|absent|||-
Z01|Iron-salt aerosol|plankton, aerosol|deep ocean|B|iron, monitoring|absent|||-
Z02|Export of CO2 to space|any capture|space|A|launch energy|absent|||-
P01|Fire-regime change for charcoal (added after reading)|fire|soil charcoal|B|management|screened|catalytic|no per-t cost|-
P02|Cable bacteria or burrowers in sediments (added after reading)|sediment biology|bicarbonate|unproven|inoculum|screened|catalytic|no per-t cost|-
P03|Iron added to sulfidic sediments, pyrite burial (added after reading)|sulfate reducers|bicarbonate|unproven|iron|screened|catalytic; sweep|3.9-113|-
P04|Drainage and leaching of saline or sodic soils (added after reading)|soil water|bicarbonate|unproven|water|screened|sweep|113-555|-
"""
# one source per method (study note unless an outside source is the only one)
EXT = {"M07":"gatech","M09":"pmc_mdac","M10":"knowledge_U","M12":"cornell_search_U","N24":"frontier_pf","O02":"frontier_pf",
 "O05":"nap_search_U","L02":"knowledge_U","L07":"yab","L11":"knowledge_U","L23":"frontier_pf","L24":"ox_search_U",
 "L25":"osti_halo","X04":"oxalate_search_U","X07":"knowledge_U","X08":"knowledge_U","Z01":"knowledge_U","Z02":"knowledge_U",
 "L08":"theconversation","O03":"zhouflynn_search_U","B04":"dartmouth"}

# ---- floors -------------------------------------------------------------
PWR = 30.0        # $/MWh, favourable [A]
CS = 17.31        # compress, pipe, inject, $/t at 1 Mt/y, study's lowest chain [N replication/ancillary frozen.csv]
CS100 = 59.0      # same at 100,000 t/y [N sweep_e20 figures]
COMP = 12.00      # compression part alone [N frozen.csv a_compression_total low]
CRF = lambda n, r=0.075: r/(1-(1+r)**-n)
NF = 0.95         # net factor for machine floors [A]
air_m3 = (1e6/44.01)/(420e-6*0.5)*0.024465          # m3 of air per t CO2, half captured [D]
fan_kwh = air_m3*100/0.65/3.6e6                      # 100 Pa, 65 % fan [A]
fan = fan_kwh*PWR/1000
wmin_kwh = 8.314*298.15*math.log(1/420e-6)*(1e6/44.01)/3.6e6   # ideal separation [D]
mol = 1e6/44.01
def elec(volt, ne):  return mol*ne*96485*volt/3.6e9*PWR      # $/t
def h2(n):           return mol*n*2.016e-3*39.4/1000*PWR     # $/t, ideal HHV electrolysis

flux = 10000*3.35e-10*(101325*420e-6)*3.156e7*44.01e-6       # t/m2/y, 10,000 GPU [U]
mem = 10*CRF(5)/flux                                          # $10/m2, 5 y [A]
asu_co2 = 3000*365*(1e6/32)*(420e-6/0.2095)*44.01e-6          # t CO2/y from a 3,000 t O2/d unit [D]
light_mwh = mol*266e3/3.6e9/0.25                              # sunlight per t, yield 1, 25 % usable [A]
light = light_mwh/2.0*20*CRF(10)                              # 2 MWh/m2/y, $20/m2 [A]
pump2 = 1e4*1000*9.81*2/0.75/3.6e9*PWR                        # 10,000 m3/t, 2 m head
down = 2e5*1000*9.81*0.5/0.75/3.6e9*PWR                       # 5 g/m3 gained, 0.5 m head [A]
OCEAN = 7.9+3.7+1.9+1.0+0.8     # iron best case less iron: monitoring, ship, overhead, registry, permit [N replication/ocean]
desal = 100*0.50                                              # m3/t x $/m3 [A; price N reconcile_lowest]
halo = 850/(10.1*44/12*0.9)                                   # $850/ha farm cost [S yab], 10.1 t C/ha [S osti_halo]
BURY = 22.0                                                   # study's lowest defensible burial [N replication/biomass]
salt = 3/1.75                                                 # $3 per t biomass [S yab]
# sunk residue: per dry tonne
s_load, s_haul, s_sink = 12.0, 2*200*0.02, 3.0                # [N biomass; A; A]
s_net = 0.47*44/12*0.85                                       # t CO2 per dry t [A]
sunk = (s_load+s_haul+s_sink)/s_net + 2.11 + 1.0
def serp(conv):
    rock = 1/(3*44.01/277.11*conv)                            # t serpentine per t CO2
    heat_gj = rock*0.541                                      # [U search summary of a thesis]
    nf = 1-heat_gj*56/1000                                    # gas heat
    return (heat_gj*3.0 + rock*2*1.31 + 2.11)/nf, rock, nf
pond = 32000*2.471*CRF(20)/(30*3.65*1.8)/0.9                  # $32k/acre [N inplace], 30 g/m2/d all buried [A]
herb = 114e6/10/(72000*44/12)                                 # [U]

# id: (floor or None, lines, published claim and who, documented site or project, class, tag)
U = {
"M07":((CS+fan)/NF, f"store {CS} + fans {fan:.1f}; capital, sorbent, vacuum left out", "70 capture only (Georgia Tech authors, model)", "none; needs an LNG terminal", "A", "D on N,A"),
"M09":((CS+fan+mem)/NF, f"store {CS} + fans {fan:.1f} + membrane {mem:.1f}; vacuum power left out", "91-95 (model quoted in a review, search summary)", "none", "A", "D on A,U"),
"M10":(CS100, f"storage at 100,000 t/y; a 3,000 t O2/d unit gives only {asu_co2:.0f} t CO2/y; concentrating left out", "none found", "air-separation units exist; no storage project", "A", "D on N"),
"M12":((CS+fan)/NF, f"store {CS} + fans {fan:.1f}; capital left out", "none opened", "none", "A", "D on N,A"),
"N24":(serp(0.5)[0], f"{serp(0.5)[1]:.1f} t rock at 50 % conversion: heat, two handlings, in-place checking; calciner capital left out; 100 % conversion gives {serp(1.0)[0]:.0f}", "80-120 for surface mineralisation at scale (Frontier, per search summary); Arca deal implies about 492, a price", "Bell Mine, Thetford Mines, Quebec: Arca plant designed for 24,000 t/y, deliveries 2031-39 (announcement; heat step not stated there)", "A", "D on N,A,U"),
"O02":((CS+pump2+light)/NF, f"store {CS} + pumping {pump2:.1f} + sunlight area {light:.1f}", "none found", "company (Banyu) listed by a buyer; no site found", "A", "D on N,A"),
"O03":(down+7.9+1.0, f"pumping {down:.1f} + monitoring 7.9 + registry 1; rests on two assumed numbers", "called unlikely ever competitive (Zhou and Flynn 2005, search summary)", "none", "C", "D on A,U"),
"O05":(COMP+fan+5.0, f"compression {COMP} + fans {fan:.1f} + ship or pipe 5; capture hardware left out", "none found", "none; disposal in the water column is restricted [U]", "B", "D on N,A"),
"B04":(OCEAN, f"iron note's best case without iron {OCEAN:.1f}; clay left out", "as low as 10 (Dartmouth researcher, target)", "laboratory work; no site", "B", "D on N"),
"L02":(desal, "100 m3 of water per t at 0.50 per m3; land, planting, checking left out", "none found", "none", "C", "D on A"),
"L07":(BURY+salt, f"study's burial floor {BURY} + salt {salt:.1f}", "60 (Yablonovitch and Deckman, authors with patent filings, desk estimate)", "none", "B (authors claim thousands of years)", "D on N,S"),
"L08":(sunk, f"per dry t: load {s_load}, barge {s_haul:.0f}, sink {s_sink}; {s_net:.2f} t CO2; checking 3.1; residue taken as free", "20 (unclear remark); 10-80 (Ocean Visions); both from search summaries", "Orca Basin, Gulf of Mexico: EPA research permit March 2026 for 20 sacks (press account); Black Sea trial applied for [U]", "unproven", "D on N,A"),
"L11":(BURY, "not below plain burial, which it adds processing to", "none opened", "none found", "B", "N"),
"L23":(pond, "pond capital alone, even if all biomass were the durable polymer", "none found", "company (Living Carbon) listed by a buyer; laboratory", "B", "D on N,A"),
"L24":(None, f"no floor can be built for removal; the one cost found works out to {herb:.0f} and is mostly avoided thaw", "Oxford Arctic study, search summary only", "proposed experimental areas", "C", "U"),
"L25":(halo, "farm cost at the top measured carbon yield; burial and checking left out", "none found", "seawater field trial in coastal Mexico (yield only)", "unproven", "D on S"),
"X04":((elec(1.5,1)+fan)/NF, f"1 electron per CO2 at 1.5 V {elec(1.5,1):.1f} + fans; cation, cell capital left out; 1.5 V assumed", "none found", "none", "unproven", "D on A"),
"X07":(h2(3), "hydrogen alone, 3 H2 per CO2, ideal electrolysis; capture left out", "none found", "none", "B", "D"),
"X08":(h2(2), "hydrogen alone, 2 H2 per CO2, ideal; microbes need more; capture left out", "none found", "none", "B", "D"),
"Z01":(OCEAN, f"same ocean checking as iron, {OCEAN:.1f}; delivery left out", "none opened", "none", "B", "D on N"),
"Z02":(0.5*11200**2*1000/3.6e9*PWR, "escape kinetic energy at 100 % efficiency; capture and rocket left out", "none", "none", "A", "D"),
}

# ---- sunk residue: a rough expected case (judged inputs, all [A]) --------
def expected_sunk(n=200000):
    rng = random.Random(20261231); C = N = 0.0; cs = []
    for _ in range(n):
        tri = lambda lo, mode, hi: rng.triangular(lo, hi, mode)
        cost = tri(0,30,80) + tri(10,20,40) + tri(5,20,50) + tri(3,10,30)   # residue, load, haul, sink $/dry t
        net = tri(0.5,1.3,1.55)                                              # t CO2 per dry t
        mrv = tri(3,10,30)*net
        if rng.random() < 0.2: net_i = 0.0                                   # storage not durable or not credited
        else: net_i = net
        cost += mrv
        C += cost; N += net_i
        cs.append(cost/net_i if net_i > 0 else math.inf)
    cs.sort()
    return C/N, cs[n//10], cs[n//2], sum(c <= 20 for c in cs)/n

rows = [r.split("|") for r in M.strip().split("\n")]
head, rows = rows[0], rows[1:]
assert all(len(r) == len(head) for r in rows)
with open(HERE/"methods.csv","w",newline="") as f:
    w = csv.writer(f); w.writerow(head+["source"])
    for r in rows:
        w.writerow(r+[EXT.get(r[0], "routes/"+r[7].split(";")[0] if r[7] else "knowledge_U")])
missing = [r for r in rows if r[6] in ("absent","named_no_cost")]
assert {r[0] for r in missing} == set(U)
def f3(x): return "" if x is None else f"{x:.3g}"
e = expected_sunk()
with open(HERE/"unexamined.csv","w",newline="") as f:
    w = csv.writer(f)
    w.writerow(["id","method","status","floor_usd_per_net_t","floor_lines","published_claim","documented_site_or_project","durability_class","tag","source"])
    for r in sorted(missing, key=lambda r: (U[r[0]][0] is None, U[r[0]][0] or 0)):
        u = U[r[0]]
        w.writerow([r[0], r[1], r[6], f3(u[0]), u[1], u[2], u[3], u[4], u[5], EXT[r[0]]])
from collections import Counter
print(len(rows), Counter(r[6] for r in rows))
print("absent/named:", len(missing), "swept by C or S:", sum(r[9] != "-" for r in rows))
print("fan", fan_kwh, fan, "wmin", wmin_kwh, "mem flux", flux, mem, "asu", asu_co2)
for k,v in sorted(U.items(), key=lambda kv: kv[1][0] or 1e9): print(k, f3(v[0]))
print("sunk expected, p10, median, share<=20:", [f"{x:.3g}" for x in e])
