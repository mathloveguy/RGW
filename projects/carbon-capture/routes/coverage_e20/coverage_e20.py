#!/usr/bin/env python3
"""Third completeness check: matrix of ways to take CO2 out of air, bounds for unexamined cells, five priced cases.
Standard library, no network, deterministic (seed 20261231, 200,000 draws a case). AI desk calculation.
Tags: [S] read in an opened source, [N] sibling note, [D] derived, [A] assumed, [U] search summary or recall only.
Writes matrix.csv, excluded.csv, overlap.csv (comparison with the blind list in second/), candidates.csv, inputs.csv, results.csv, ledger.csv. sources.csv is by hand."""
import csv, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
SEED, N, INF = 20261231, 200_000, math.inf
CRF, OH, CO2C = .075, 1.10, 44.01 / 12.011        # A (study), A (study), D
FEE = 1.08      # N: lowest registry fee per tonne, class C cases and class C bounds
MRV1 = 2.11      # N: lowest in-place monitoring + registry at 1 Mt/y, replication/ancillary
INJ1 = 17.31     # N: lowest compress + inject at 1 Mt/y
V = 1 / 1.075
PV20 = sum(V ** y for y in range(1, 21)) / 20     # D: discount factor on a gain spread evenly over 20 years
PV10 = sum(V ** y for y in range(1, 11)) / 10

def sig(x, n=3):
    if isinstance(x, str): return x
    if x == INF: return "no removal"
    if x == 0: return "0"
    d = n - 1 - int(math.floor(math.log10(abs(x)))); v = round(x, d)
    return str(int(v)) if d <= 0 else f"{v:.{d}f}"
def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)

# ------------------------------------------------------------------ B. bounds for unexamined cells
def bnd(per_t, net, mrv=MRV1): return (per_t + mrv) * OH / net
STRAW = .3901 * CO2C                               # D on S: 39.01 % carbon in Egyptian rice straw
WOOD = .5 * CO2C                                   # A: half of dry wood is carbon
U = {}   # id: (bound, class, arithmetic with tags, what stops it, site needed, documented site?, verdict)
def u(k, *a): U[k] = a
u("U01", bnd((15.51 + 1 + 50 * .05 + 5 * 1 + 1) / STRAW, .90), "B; A not shown",
  "per t straw: baling 15.51 [S, Philippines], farmer 1 [S], haul 50 km x 0.05 [A], pit 5 m3 x 1 [A], closure 1 [A]; 1.43 t CO2/t [D on S]; net 0.90 [A]",
  "straw price, haul, whether the cell stays dry for centuries", "crop land with surplus straw beside rainless desert", "supply yes (Nile Delta); burial cell no", "priced")
u("U02", bnd((15.51 + 1 + 50 * .05 + 3) / STRAW, .85), "unproven",
  "as U01 with placing 3 per t instead of a pit [A]; net 0.85 [A]", "no decay test in saturated brine found; salt-loving microbes still make gas; lake protection law",
  "salt lake or salt-works pond that never freshens, beside crop land", "no", "bound only: saves the pit, about $2 a tonne against U01, and adds an unproven store")
u("U03", bnd((4000 * CRF + 400) / (350 / 13 * .55 * WOOD) + (8 + 1.7) / (.55 * WOOD), .92), "B; A not shown",
  "350 m3/ha in 11-15 y [S, magazine]; 0.55 t/m3 [A]; planting and drip 4,000/ha x 7.5% [A]; running 400/ha/y [A]; felling 8 and pit 1.7 per m3 [A]; net 0.92 [A]",
  "irrigation cost per hectare not found; Serapium is 200 ha, about 5,000 t/y, too small to carry monitoring; the water has other users", "desert town with treated sewage and no farm use for it",
  "plantation yes (Serapium, Egypt, 200 ha [S]); burial no", "bound only: no cost read for any plantation")
u("U04", bnd((2 + 3 + 5) / (.5 * WOOD) + 1.5, .90), "unproven (registry module asks for 1,000 y)",
  "per wet t of free sawdust: load 2, haul 3, lower and place 5 [A]; half water [A]; seals 1.5 [A]; net 0.90 [A]",
  "gas watch and mine upkeep on few tonnes; sawdust is also fuel", "disused deep mine kept open and dry, near sawmills", "yes (Tkibuli, Georgia: 400 t stored, 50,000 t/y planned [S, company via press])", "priced")
u("U05", bnd((25 + 5) / (.45 * WOOD), .70), "unproven",
  "felling to river 25 and rafting 5 per m3 [A]; 0.45 t/m3 [A]; net 0.70 for the standing forest given up [A]", "a comment article, called a thought experiment by its authors [S]; no cost given; dumping law; logs may float for a year or more",
  "boreal river basin plus consent to sink timber at sea", "no", "bound only")
fit_best = ((60 + 20) * OH + 40) / (16 * CO2C * PV20 * .95) + FEE
u("U06", fit_best, "C", "extra ploughing 60, programme 20, soil sampling 40 per ha [A; deep ploughing GBP 96.57/ha in all, about $127, S]; gain 16 t C/ha [U: 14 in one trial after 4 y]; half counted by discounting [D]",
  "full-depth gain is measured on few fields; soil sampling; storage for decades", "old pasture or sandy crop land with carbon-poor subsoil", "trials yes; no programme", "priced")
flip_best = (1900 * OH + 60) / (179 * CO2C * PV20 * .95) + FEE
u("U07", flip_best, "C", "1,900 per ha [D on S: NZ$2,500 quoted 2016, x 0.6 x 1.27 A]; gain 179 t C/ha as reported [S; only 72 of it is new topsoil carbon, D on S]; discounted [D]",
  "wet podzols are few; livestock gases rise; wetland rules", "waterlogged sandy podzol under high rain", "yes (West Coast, New Zealand, 2,000 ha done [S])", "priced")
fert_best = (440 * OH + 15) / (34 * PV10 * .5 - 1.1)
u("U08", fert_best, "C", "440 per ha [D on S: NOK 4,160 in 2020]; 34 t/ha over 10 y [A; 28 is the official figure, S] less 1.1 emitted [A on S]; half still standing at year 30 [A]",
  "stands are felled about ten years after feeding", "nitrogen-short conifer forest", "yes (Norway, 6,200 ha a year [S])", "priced")
u("U09", (1 * OH + .5) / .15 + FEE, "C", "programme 1 and monitoring 0.5 per ha a year [A]; 0.15 t CO2/ha/y [A]; registry 1.08 [N]", "most of the benefit is avoided methane and nitrous oxide, not removal; no carbon gain was read in a source",
  "tropical savanna with late dry-season fires", "not looked up", "bound only, every input assumed; decades")
u("U10", bnd((34 + 300 * .05 + 4) / (.9 * WOOD), .60), "B", "chips N$450/t at a plant gate [U], about 34 [D, A]; haul 300 km x 0.05 [A]; pit 4 [A]; net 0.60 as the living bush is lost [A]",
  "harvest price, distance to dry desert, carbon in the bush", "bush-thinning area beside rainless desert", "bush yes, burial no (Namibia)", "bound only")
u("U11", 60.0, "B; A not shown", "published estimate 60, after fees and farm income [N, S press release]; no lower figure built", "growing the crop is most of the cost", "coastal desert with sea water irrigation", "no", "bound only")
h2 = 1000 / CO2C / .49 / 3.01
u("U12", bnd(h2 * 1.5, .95), "B", f"3.01 g cells per g hydrogen [S]; 49% carbon [D on S]; {h2:.0f} kg hydrogen per t CO2 x 1.5 [A]; plant free", "hydrogen alone", "free hydrogen", "no", "bound only")
u("U13", bnd(1 / (.05 * .42 * CO2C) * 3, .70), "unproven", "5% dry matter, 42% carbon [A]; lifting and placing 3 per wet t [A]; net 0.70 for methane [A]", "water carried with the plant", "nutrient-rich ponds beside a dry pit", "no", "bound only")
u("U14", bnd(800 / (5 * .47 * CO2C), .80), "B", "5 t dry moss/ha/y [A]; 800 per ha a year [A]; net 0.80 for methane [A]", "slow growth", "rewetted bog", "no", "bound only")
u("U15", bnd(3 / (2750 / 50000), .95), "B to A, unproven", "2,750 t CO2 per 50,000 t ash [U, authors' estimate; about 55 a tonne]; ash dug, loaded and dropped at 3 per t [A]", "0.055 t CO2 per t of ash; burial gain never tested by adding ash; sea-dumping law", "ash quarry on a quay beside a productive shelf", "no", "bound only")
u("U16", bnd(20 / .1, .90), "C to B, unproven", "0.1 t CO2 per t clay [A; laboratory only, U]; clay spread at 20 per t [A]", "no field result", "bloom-rich shelf", "no", "bound only")
u("U17", bnd(1e6 / (.08 * 44.01) * .0005, .95), "B", "water cooled 10 degrees more holds about 80 mmol/m3 more carbon [A]; 284,000 m3 per t [D] x 0.0005 [A]", "water volume; a 2005 cost study says it is unlikely to compete [U]", "polar pumping fleet", "no", "bound only")
u("U18", 165 - INJ1 + 5, "B to A", "best machine 165 [N] less injection 17.3 [N] plus ocean disposal 5 [U, 2005 range 5-30]", "capture; sea-dumping law", "deep water near a capture plant", "no", "bound only")
u("U19", bnd(1.31 / .02, .95), "A", "one handling pass 1.31 [N]; 20 kg CO2 more per t [A; ash note: 25-100 when accelerated, N]", "already aged outdoors as standard [N], so little is extra", "ash not aged today", "no", "bound only")
u("U20", bnd(1.31 / .02, .95), "A", "as U19 for phosphorus-furnace, manganese and nickel slags [A]", "slow, glassy silicates", "idle fine slag", "not looked up", "bound only; tilled steel slag, a more reactive case, is $24 best and about $220 central [N]")
u("U21", bnd(10 / .1, .95), "A", "crushing 10 per t [A]; 0.1 t CO2 per t reacts [A]", "dead-burned magnesia hardly reacts; tiny flow", "spent furnace brick yard", "not looked up", "bound only")
u("U22", bnd(5 / .04, .95), "A", "digging and crushing 5 per t [A]; 5% free lime takes 0.04 t/t [A]", "little free lime left near the surface", "burnt-marl hills (Jordan, Israel) [U]", "not looked up", "bound only")
u("U23", bnd(172.17 / 44.01 * 2 + 32.06 / 44.01 * 100 + 10, .90), "A", "3.91 t gypsum per t [D] moved at 2 [A]; 0.73 t sulfur captured at 100 per t [A]; digestion 10 [A]", "every tonne makes 0.77 t of toxic hydrogen sulfide [D]", "gypsum stack beside a sewage works", "not looked up", "bound only")
u("U24", bnd(500 / (.857 * CO2C), .95), "B", "extra price 500 per t of plant-based polyethylene [A]; 85.7% carbon [D]", "price of the plastic", "none", "no", "bound only")
u("U25", bnd(150 / (.36 * CO2C), .90), "unproven", "molasses at 150 per t, 36% carbon [A]", "food-grade price", "well near a sugar mill", "no", "bound only")
u("U26", bnd((1.31 + 20 * .132 + 6) / (.70 * 44.01 / 100.09 * .81), .97), "A if it reaches the sea", "free fines loaded 1.31 [N], hauled 20 km x 0.132 [N], spread 6 per t [A; UK contractors charge GBP 9.53, S]; 0.31 t CO2 per t stone at sea [D on N] x 0.81 [A]",
  "soils acid enough to dissolve it are already limed; elsewhere water is already full of lime; strong acids release the stone's own CO2", "quarry fines beside unlimed, mildly acid land draining to the sea", "no", "bound only; same chemistry as river fines, $25-43 best [N]")
u("U27", bnd(5000 * CRF / 20 + 20 + INJ1 - MRV1, .90), "A", "drains 5,000/ha x 7.5% over 20 t/ha/y [A]; separation 20 [A]; lowest injection 17.3 [N]", "dilute (1-2%), slow, then ordinary compression", "deep warm soil over a storage formation", "no", "bound only")
u("U28", 19.6 - 1.44 * .8 / .97, "A", "waste-lime film with every untested lever 19.6 [N], less four fifths of the contactor left in it, 1.44 per gross t at net 0.97 [D on N, reconcile.py]; with a lined lagoon the film is 32.2 [N, replication/reconcile_lowest/quote.csv], so about 31 here [D]", "needs idle reactive waste lime; three searches found none [N]. Richer air speeds uptake but adds no sink", "barn, mushroom house or sewer vent beside an idle lime heap", "no", "bound only; untested levers; the 19.6 already assumes the cheapest contactor")
u("U29", bnd(1e6 / 44.01 * .02405 / 420e-6 * 2 * 1e4 / .7 / 3.6e6 * .03, .95), "A", "all air for a tonne, half stripped, pushed at 10 kPa, fan 70%, 0.03 per kWh [A, D]", "air volume", "open-pored reactive rock", "no", "bound only")
u("U30", 25 - 3 * OH, "B, unproven", "buried free slash 25 [N] less the pit, 3 [A]", "slash collection and the chance it would not have burned; lake chemistry and law", "airless flooded pit beside logging", "no", "bound only; same feedstock limits as buried slash ($85 expected [N])")
u("U31", bnd(30 / (.42 * CO2C * .9), .45), "B", "tip cost 30 per t of paper and cotton [A]; net 0.45 for methane [A]", "methane and the lost heat", "dry landfill", "not looked up", "bound only")
u("U32", (100 * OH + 20) / (2 * CO2C * PV20 * .95) + FEE, "C", "registry 1.08 [N]; 20 t/ha of iron- or alumina-rich residue at 5 per t [A]; 2 t C/ha gained [A]; discounted", "no field gain read; metals", "sandy soils beside a water works or refinery", "not looked up", "bound only, every input assumed; decades")
# Cells below were missing here and came from the blind second list; bounds are our own
u("V01", 15.3 + 2 * 1.1, "B", "best ocean-iron case 15.3 [N]; iron line 1.1 [N] taken three times because much of a drifting plume lands where iron is not short [A]; aircraft or stacks free",
  "the same uncertain sinking and refill as ocean iron, with less control of where it lands; methane removal is not counted", "iron-poor ocean downwind of an allowed source", "no", "bound only: ocean iron is expected at $140 [N], and this shares its weak links")
FAN = 1e6 / 44.01 * .02405 / 420e-6 / .7 * 100 / .6 / 3.6e6 * .03
u("V02", (INJ1 + (FAN + 6.9 + 6) * OH) / .95, "A", f"lowest injection 17.3 [N]; fans {FAN:.1f} at 100 Pa and 0.03 per kWh [A, D]; study's central passive contactor 6.9 [N]; vacuum 200 kWh x 0.03 [A]; cold and sorbent free",
  "capture alone modelled at 70 by its authors [N, second list]; cold is tied to gas import terminals", "gas import terminal beside a storage formation", "no", "bound only: injection and fans alone pass $20")
u("V03", bnd((10 + 9 + 2) / (WOOD * .70), .90), "B", "free residue gathered and hauled 10, reactor 9, pit 2 per dry t [A]; 70% of carbon kept [A]",
  "adds a reactor to plain burial and loses carbon in it", "wet residue beside a landfill", "not looked up", "bound only: plain burial of free slash is $25 best and $85 expected [N]")
u("V04", (INJ1 + (2.6 + 30 * (CRF + .03) / (8 * 365 * .5 * 44.01e-6)) * OH) / .95, "A", "lowest injection 17.3 [N]; pumping 2 m head 2.6 [D on A]; covered dye panel 30 per m2, 10.5% a year [A]; 8 mol usable light per m2 a day, half effective [A]",
  "panel area and dye life; then ordinary compression", "sunny coast over a storage formation", "no", "bound only: injection and pumping alone reach about $20")
u("V05", bnd(1e6 / 44.01 * 96485 * 2.5 / 3.6e6 * .03 + 19 + 6.9, .90), "unproven", "one electron per CO2 at 2.5 V, 0.03 per kWh [A, D]; cell stack 19 [A]; study's central passive contactor 6.9 [N]",
  "each CO2 also needs one unit of sodium or calcium base, which would hold the CO2 by itself", "salt cavern beside cheap power", "no", "bound only: beaten by using the base directly")
u("V06", bnd((100000 * CRF + 5000) / (82 * .5 * CO2C * .5), .95), "B", "pond 100,000 per ha x 7.5%, running 5,000 a year, 82 t/ha/y [A]; half the cell is durable polymer [A]",
  "ponds; the strain exists only in laboratories", "desert ponds with salt water", "no", "bound only")
u("V07", bnd((3650 * .40 + 4000 * CRF + 400) / (350 / 13 * .55 * WOOD), .90), "C", "3,650 m3 water/ha/y and 350 m3 wood/ha in 11-15 y [D on S, Serapium]; water 0.40 per m3 [A]; planting 4,000/ha x 7.5% and running 400 [A]; net 0.90 [A]",
  "about 135 m3 of water a tonne, and watering must go on to keep the carbon", "desert coast with very cheap power", "no", "bound only")
u("V08", (59 + 20) * OH / .95, "A", "storage at 0.1 Mt/y 59 [N, second list]; separating CO2 from purge gas 20 [A]", "about 3,000 t of CO2 a year at a very large oxygen plant [N, second list]", "cluster of oxygen plants over a storage formation", "no", "bound only")
u("V09", bnd(3 * 2.016 / 44.01 * 1000 * 1.5 + 50 + 165 - INJ1, .95), "B", "137 kg hydrogen per t CO2 [D] x 1.5 [A]; plant 50 [A]; captured CO2 at the best machine cost less injection, 148 [N]", "hydrogen", "none", "no", "bound only")
u("V10", bnd(((math.exp(12.5 / 4.4) - 1) / 7) * 1500 + 165 - INJ1, .90), "A", "ideal hydrogen rocket, 12.5 km/s at 4.4 km/s exhaust, no vehicle mass: 2.3 t hydrogen per t [D on A] at 1,500 per t [A]; captured CO2 148 [N]", "rocket fuel", "none", "no", "bound only")
u("V11", (8 * OH + .5) / (.5 - .14) + FEE, "C", "herd cost 8 and monitoring 0.5 per ha a year [A]; soil gain 0.5 less herd methane 0.14 t CO2/ha/y [A]; registry 1.08 [N]", "no measured gain read; most of the claim is avoided thaw", "cold grassland", "not looked up", "bound only, every input assumed; decades")
CELL = {"V01":"iron-salt aerosol over the ocean","V02":"sorbent cooled by liquefied-gas import terminals","V03":"hydrochar or torrefied residue, buried","V04":"light-driven CO2 release from sea water","V05":"CO2 reduced to oxalate or formate salt, stored",
 "V06":"algae engineered to make durable polymer","V07":"desert forest on desalinated water","V08":"CO2 caught by oxygen-plant purifiers, stored","V09":"synthetic oil from air CO2, stored","V10":"CO2 sent to space","V11":"large grazing herds restored on cold grassland",
 "U01":"crop straw kept dry in rainless desert","U02":"crop residue in saturated brine","U03":"trees on treated sewage in desert, cut and kept dry","U04":"wood waste in disused deep mines",
 "U05":"boreal logs rafted and sunk in the Arctic Ocean","U06":"one-off full inversion ploughing (30-90 cm)","U07":"deep soil flipping by excavator (1-3 m)","U08":"nitrogen fed to conifer forest","U09":"earlier, cooler savanna fires",
 "U10":"encroaching bush cut and kept dry in desert","U11":"salt-tolerant crops on sea water, salted and buried","U12":"hydrogen-fed bacteria, buried","U13":"floating water plants from rich ponds, buried","U14":"farmed bog moss, buried",
 "U15":"volcanic ash on the sea bed to bury plankton carbon","U16":"clay on plankton blooms","U17":"cooling or sinking surface sea water, thicker sea ice","U18":"machine CO2 put in the deep sea","U19":"incinerator bottom ash aged in thinner layers",
 "U20":"phosphorus, manganese and nickel slags","U21":"spent magnesia furnace brick","U22":"natural burnt-lime rock","U23":"gypsum and organic waste turned to carbonate by bacteria","U24":"plant-based plastic landfilled","U25":"sugar syrup or plant oil down wells",
 "U26":"free limestone fines on farm land","U27":"CO2-rich soil gas drawn off and injected","U28":"stale barn or sewer air over waste lime","U29":"whole air blown through reactive rock","U30":"wood sunk in airless pit lakes","U31":"paper and textiles to landfill, not burned","U32":"iron or alumina residues that hold soil carbon"}
ORIG = lambda k: "second list" if k[0] == "V" else "this matrix"
order = sorted(U, key=lambda k: U[k][0])
write("candidates.csv", ["id","cell","lowest_defensible_usd_per_net_t","class","arithmetic_and_tags","what_stops_it","site_needed","documented_site","treatment","origin"],
      [[k, CELL[k], sig(U[k][0], 2), *U[k][1:], ORIG(k)] for k in order])

# ------------------------------------------------------------------ A. matrix
S = dict(carb="solid carbonate", bic="dissolved bicarbonate", gas="CO2 underground (or deep sea)", org="buried or sunk organic matter", live="standing biomass and soil")
I = dict(e="bought energy", h="waste heat or curtailed power", w="waste stream", s="sunlight and rain", f="existing industrial flow")
F = dict(solid="engineered solid sorbents", liquid="engineered liquid solvents", loop="manufactured alkaline solids and looping", electro="electrochemical, membrane, cryogenic", rock="natural rock and soil minerals",
 swaste="alkaline solid wastes", lwaste="alkaline liquid wastes", sea="sea water and brines", inland="lakes, springs, groundwater", trees="trees and wood", crops="crops, grass and residues", soil="soils and peat", algae="fresh-water and marine biology", bio="biogenic gas and organic waste", other="bulk air and exotic physics")
X, D = "examined", {}
M = []   # family, mechanism, sink, inputs, class, status, detail, note, evidence
def m(fam, mech, sink, inp, cl, st, det, note="", ev="N"): M.append((fam, mech, sink, inp, cl, st, det, note, ev))
def ex(fam, mech, sink, inp, cl, cost, note): m(fam, mech, sink, inp, cl, X, cost, note, "N")
def un(fam, k, sink, inp): m(fam, CELL[k], sink, inp, U[k][1], "not examined", f"bound ${sig(U[k][0], 2)} ({k})", "this note", "D on S, A, N or U; see candidates.csv")
def same(fam, mech, sink, inp, cl, why): m(fam, mech, sink, inp, cl, "same as", why, "", "D")
def no(fam, mech, sink, inp, why, ev="D"): m(fam, mech, sink, inp, "", "no net removal", why, "", ev)
ex("solid","solid amine","gas","e","A","expected 460 mature paper plant; central 371","replication/reconcile_amine; machines_e20")
ex("solid","humidity-swing resin into mineral wastes","carb","sw","A","central 365, best 56","replication/reconcile_lowest")
ex("solid","day-night sorbent swing, shallow reactive rock","carb","s","A","best 25-411, inputs assumed","hybrids")
ex("solid","sorbent on free or solar heat","gas","hs","A","free energy is not enough; hardware sets cost","cycle")
same("solid","zeolites, metal-organic frameworks, printed or fluidised sorbents","gas","eh","A","solid amine: changes the sorbent line only (levers/sorbent)")
same("solid","sorbent on building, train or tower air flow","gas","f","A","solid amine: saves only the fan line, at most about 5.5 a tonne (hybrids)")
ex("liquid","hydroxide and lime kiln","gas","e","A","expected about 920 first plant, 289 mature paper plant","machines_e20")
ex("liquid","hydroxide in retired cooling tower","gas","f","A","central 288, best 220","redteam3/engineered")
ex("liquid","hydroxide film fed by waste lime","carb","w","A","expected 244 with every untested lever; central 219","expected; replication/reconcile_lowest")
same("liquid","amino acids, ionic liquids, deep eutectics, ammonia","gas","eh","A","hydroxide: solvent is a small line; release of CO2 costs 13 or more (levers/regeneration)")
un("liquid","U28","carb","wf")
ex("loop","lime spread thinly, re-fired","gas","e","A","central 421, best 186","replication/looping")
ex("loop","magnesia spread thinly, re-fired","gas","e","A","central 681, best 222","replication/looping")
same("loop","solar, curtailed-power or waste-heat kiln","gas","hs","A","lime looping: removes fuel only; kiln and ground remain")
ex("loop","bought or fired lime to the sea","bic","e","A","99-219 (first pass)","waters")
ex("loop","bought brucite, soda ash, sodium hydroxide","bic","e","A","14-521 for the base alone","sweep")
no("loop","fresh lime plaster, lime-treated soils and roads","carb","ef","uptake only returns the kiln's own CO2 (hybrids)")
no("loop","iron or other metals rusted to carbonate","carb","e","smelting emits more than the metal can take up","A")
ex("electro","electro-swing and membrane-stack air capture","gas","eh","A","20-310 for release of CO2 alone","coverage; levers/regeneration")
ex("electro","base from desalination brine","bic","ef","A","central 576, best 185","redteam3/engineered")
ex("electro","sea water electrolysis to carbonate","carb","e","A","ideal energy alone about 30","coverage; waters")
ex("electro","freezing CO2 out of air","gas","es","A","heat exchangers alone about 300","hybrids; redteam3/engineered")
same("electro","polymer membranes on air","gas","e","A","not costed in a note; compress-and-inject and fans alone pass $20, and about $35 with membrane area (second list, assumed permeance)")
same("electro","light-driven acid or sorbent swing","gas","s","A","free energy: hardware sets cost (cycle); compress-and-inject and fans alone about $22 (second list)")
ex("electro","CO2 to solid carbon","org","es","A","at least 2,487 kWh a tonne","hybrids")
ex("rock","crushed rock on cropland","bic","sw","A if it reaches the sea","central 417, best 127","replication/croprock")
ex("rock","limestone fines in rivers","bic","w","A","best 25-43, no honest central","replication/riverfines")
un("rock","U26","bic","w")
ex("rock","olivine on beaches and in sea mud","bic","es","A","16-186","sweep; waters")
ex("rock","slag or silicate instead of farm lime","bic","wf","A","central 113","sweep")
ex("rock","sea water or air-fed water circulated through peridotite","carb","s","A","381-2,472","hybrids")
ex("rock","solution-mined or natural soda to the sea","bic","e","A","233-499 mined","hybrids")
un("rock","U22","carb","s")
un("rock","U29","carb","eh")
same("rock","volcanic ash or glacial flour on land","bic","sw","A","crushed rock on cropland with free grinding (redteam2/natural)")
same("rock","air chimneys and boreholes in rock heaps","carb","s","A","mine tailings, thinner lifts: air is not what limits brucite")
ex("rock","microbes that weather farm soil","bic","s","unproven","expected about 1,030","microbial/fieldcheck")
no("rock","acid used to dissolve silicate","bic","we","neutralising acid makes a salt, not alkalinity")
ex("swaste","waste lime spread thinly","carb","w","A","expected 109 humid, 162 dry","expected")
ex("swaste","waste-lime slurry pools","carb","w","A","expected 154 humid, 332 dry","expected; pools")
ex("swaste","idle waste-lime heap, Qingzhen","carb","w","A","expected 352-707","idle_lime_e20")
ex("swaste","old lime yards tilled","carb","w","A","expected 331","expected")
ex("swaste","steel slag tilled in place","carb","w","A","central 220, best 24","inplace")
ex("swaste","slag on shores and in cooling water","bic","wf","A","central 130 and 168","replication/reconcile_slag")
ex("swaste","mine tailings tilled, layered or dosed with enzymes","carb","w","A","central 350-420, best 33","replication/tailings")
ex("swaste","oil-shale, lignite and wood ash","carb","w","A","central 370-380, best 27-36","replication/ash; redteam2/industrial")
ex("swaste","red mud farmed, or with gypsum","carb","w","A","central 310 and 2,980","redteam2/industrial; redteam2/gypsum")
ex("swaste","crushed concrete held longer","carb","wf","A","central 3,900, best 59","redteam2/industrial")
ex("swaste","red mud iron in airless sea mud","bic","w","A","9.7-113 by barge","sweep")
for k in ("U19","U20","U21"): un("swaste", k, "carb", "w")
same("swaste","kiln dust, paper-mill grits, sugar lime, water-softening sludge","carb","w","A","small, reused, or already carbonate (redteam2/industrial)")
ex("lwaste","alkaline waste water no longer dosed with acid","bic","wf","A","expected about 605 at Rosignano; 56 at a paper works of 300,000 t","consent_e20")
ex("lwaste","slag or lime leachate recirculated","carb","w","A","expected 280","expected; replication/leachate")
same("lwaste","tunnel drains, concrete wash water, spent caustic","bic","wf","A","waste water: flows far below the size needed (alkali_bound)")
ex("lwaste","sewage works alkalinity by denitrification","bic","wf","A","about 320","sweep_e20")
no("lwaste","ending acid dosing of cooling or desalination water","bic","f","avoids a release (sweep_e20)","N")
no("lwaste","neutralising acid mine or industrial acid","bic","w","avoids a release from water that already holds the bicarbonate")
ex("sea","CO2 stripped from desalination intake","gas","ef","A","central 994, best 544","redteam3/engineered")
un("sea","U17","bic","es")
un("sea","U18","gas","eh")
no("sea","flooding desert basins; evaporating sea water","carb","s","carbonate forms and releases CO2 (hybrids)","N")
no("sea","magnesium or calcium chloride brines","carb","wf","balanced by chloride: no alkalinity (hybrids)","N")
ex("inland","soda-lake brine to the sea","bic","s","A","central 54, best 30 (Magadi)","evidence/soda_lakes")
ex("inland","pumped hyperalkaline groundwater","carb","es","A","120-1,620","hybrids")
ex("inland","flood recharge into reactive aquifers","bic","s","A","about 1,000","hybrids")
ex("inland","soda washed from alkali soils","bic","s","A","113-555","sweep")
ex("inland","more flow from hyperalkaline springs","carb","s","A","about 300","sweep_e20")
no("inland","bicarbonate groundwater, oilfield or coal-bed water brought up","bic","f","water already holds about one carbon per unit of alkali and loses CO2 in air")
no("inland","terminal lakes refilled; hard springs aerated","carb","s","carbonate forms and releases CO2")
ex("trees","forest regrowth","live","s","C","expected 58 Acre, best design","standing_e20")
ex("trees","trees on farms and pasture; mangroves; fire-free grassland","live","s","C","expected 79-147","classc_e20")
ex("trees","wood in buildings","live","f","C","about 170","coverage")
ex("trees","less logging; other forest management","live","s","C","mostly avoided loss","coverage")
un("trees","U08","live","e")
un("trees","U09","live","s")
ex("trees","forest slash buried, not burned","org","w","B","expected 85","expected")
ex("trees","bought or thinned wood buried","org","s","B","expected 157","expected")
ex("trees","storm and city wood in landfills","org","w","B","expected 118","sweep_e20")
for k, i in (("U04","w"),("U05","s"),("U30","w"),("U03","w"),("U10","s")): un("trees", k, "org", i)
ex("trees","trees that make calcium oxalate","carb","s","unproven","19,000 or more","redteam2/natural")
ex("trees","mangrove alkalinity export","bic","s","unproven","central 1,150, best 49","redteam2/natural")
ex("trees","wood burned for power, CO2 stored","gas","f","A","capital alone about 124","biogenic; coverage")
ex("crops","straw in a dry, lined cell","org","ws","B","central 158","replication/biomass")
ex("crops","residue sunk in airless sea basins","org","w","unproven","expected 256 on a class B reading, 344 on class A; floor 34; research permit only","anoxic_e20")
ex("rock","heat-activated serpentine left in air","carb","we","A","expected about 1,650 to 2,030 at Bell Mine, Quebec (judged; anchored by no measurement); floor 96; contract price 492; no published uptake in ordinary air found","serpentine_e20")
ADDED = {"heat-activated serpentine left in air"} | {CELL[k] for k in U if k[0] == "V"}
for k, i in (("U01","w"),("U02","w"),("U11","s"),("U13","w"),("U31","w"),("U24","e"),("U25","e")): un("crops", k, "org", i)
ex("crops","field-kiln biochar","org","w","B","expected 150","expected")
ex("crops","char from sugar-mill bagasse","org","f","B","expected 134","boiler_char_e20")
ex("crops","bio-oil down wells","org","w","A","473, a price","bio")
ex("crops","ethanol-plant CO2 injected (not air capture)","gas","f","A","expected 75 at Decatur","hub_e20")
ex("crops","deep-rooted crops, plant silica","live","s","C","tiny per hectare","catalytic; coverage")
same("crops","bamboo, energy grass or fast trees planted, cut and buried","org","s","B","bought wood or straw buried: growing cost is the purchase price")
no("crops","shell, coral and other calcifiers grown","carb","s","making carbonate from bicarbonate releases CO2 (redteam2/natural)","N")
ex("soil","soil carbon by cover crops, manure, less tillage","live","s","C","expected 350","classc_e20")
ex("soil","grazing management","live","s","C","expected 54, gain never measured","classc_e20")
un("soil","U06","live","es"); un("soil","U07","live","es"); un("soil","U32","live","w")
ex("soil","salt marsh reopened to the tide","bic","s","unproven","best 690","redteam2/saltmarsh")
ex("soil","desert soil crusts seeded with microbes","live","s","C","screened out: carbon source unproven, no field rate","catalytic")
ex("soil","dryland and pedogenic carbonate","carb","s","A","baseline, or releases CO2","hybrids")
un("soil","U14","org","s"); un("soil","U27","gas","e")
ex("soil","peat rewetted","live","s","C","screened only: mostly an avoided loss; methane offsets early uptake","coverage")
ex("algae","ocean iron","org","s","B-C","expected 140","expected")
ex("algae","ocean phosphate, urea, upwelling","org","s","B-C","central 107 phosphate, 270 urea","replication/ocean")
ex("algae","seaweed grown or caught and sunk","org","s","B","central 210 Sargassum; farmed 480 or more","redteam; bio")
ex("algae","microalgae grown and buried","org","s","B","181-661 published","coverage")
ex("algae","pit lakes fertilised","org","w","unproven","about 2,800","sweep_e20")
ex("algae","whales, fish, seagrass, kelp beds","live","s","C","no removal cost; tiny or unmeasured","catalytic; coverage")
ex("algae","carbonate-forming microbes in tailings ponds","carb","w","A","about 160, no field gain","sweep_e20")
ex("algae","burrowing animals or cable bacteria that raise sea-bed alkalinity","bic","s","A","no rate without added rock","catalytic")
un("algae","U15","org","w"); un("algae","U16","org","w"); un("algae","U12","org","eh")
ex("bio","organic slurry down deep wells","org","w","unproven","expected 840 and 1,120","slurry_e20")
ex("bio","stillage, manure, mill effluent down wells","org","w","A or unproven","expected 142 stillage; others above 90","sweep_e20")
ex("bio","biogas and fermentation CO2 dissolved in disposal water","bic","f","A","expected 118","sweep_e20")
ex("bio","biogas-plant CO2 injected","gas","f","A","about 140","sweep_e20")
un("bio","U23","carb","w")
same("bio","breweries, compost halls, landfill gas","gas","wf","A","biogas CO2, at smaller size")
ex("other","tall towers, updraft chimneys, mine shafts, building exhaust","gas","fs","A","saves draft only; chimney draft about 120","hybrids; redteam3/engineered")
ex("other","altitude separation, night-sky cooling","gas","s","A","saves at most about 6 a tonne, or cannot run","hybrids")
ex("other","air dissolved in deep water shafts","bic","s","A","hundreds","hybrids")
ex("other","alkaline dust spread from aircraft","bic","e","A","rock alone above 5; worse than spreading","hybrids")

for f, k, sk, i in (("algae","V01","org","es"),("solid","V02","gas","f"),("crops","V03","org","w"),("sea","V04","gas","s"),("electro","V05","org","e"),("algae","V06","org","s"),
                    ("trees","V07","live","e"),("electro","V08","gas","f"),("electro","V09","org","e"),("other","V10","gas","e"),("soil","V11","live","s")): un(f, k, sk, i)

# completeness: every family x sink pair and every family x input pair has a row or a stated reason
XS = {("solid","bic"):"a sorbent releases gas; bicarbonate needs added alkali (other families)",("solid","org"):"makes no organic matter",("solid","live"):"makes no organic matter",
 ("liquid","bic"):"spent alkali sent to the sea is bought base: see looping family",("liquid","org"):"makes no organic matter",("liquid","live"):"makes no organic matter",
 ("loop","org"):"makes no organic matter",("loop","live"):"makes no organic matter",("electro","live"):"makes no living matter",
 ("rock","gas"):"rock binds CO2; it does not deliver gas",("rock","org"):"makes no organic matter",("rock","live"):"side effect on crops only; soil family",
 ("swaste","gas"):"re-firing a waste is the looping family",("swaste","org"):"makes no organic matter",("swaste","live"):"soil family (iron and alumina residues)",
 ("lwaste","gas"):"alkali binds CO2; releasing it needs acid",("lwaste","org"):"see algae and biogenic families",("lwaste","live"):"see sewage-watered trees",
 ("sea","org"):"see algae family",("sea","live"):"see algae and trees (mangroves)",("inland","gas"):"holds too little gas; stripping is the sea-water case at smaller size",("inland","org"):"see algae family",("inland","live"):"see algae family",
("crops","bic"):"weathering by roots and microbes is in the rock family",("algae","gas"):"digested or burned algae is the biogenic family",("bio","live"):"spread on land: soil family (manure)",("other","carb"):"a sink is still needed: rock and waste families",
 ("other","org"):"makes no organic matter",("other","live"):"makes no living matter"}
XI = {("liquid","s"):"free energy: hardware sets the cost (cycle)",("loop","w"):"a waste base is the solid-waste family",("electro","w"):"no waste stream supplies the voltage",
 ("swaste","e"):"energy is a small line (moving solids)",("swaste","h"):"heat does not limit ambient carbonation",("swaste","s"):"already uses rain and wind in every row",
 ("lwaste","e"):"energy is a small line",("lwaste","h"):"heat does not limit uptake",("lwaste","s"):"mixing by wind and waves is already free",("inland","h"):"pumping power is a small line against wells and pipes",("inland","w"):"alkaline waste water has its own family",
 ("trees","h"):"growth is not limited by heat supply at field scale",("crops","h"):"greenhouse heat does not pay for bulk carbon",("soil","h"):"heating soil releases carbon",("soil","f"):"no industrial flow moves farm soil",
 ("algae","f"):"piggyback nutrients are the waste-stream rows",("bio","e"):"handling, not energy, sets the cost",("bio","h"):"handling, not energy, sets the cost",("bio","s"):"sunlight entered upstream, in the crop",
 ("other","w"):"no waste stream moves bulk air",("other","h"):"waste-heat draft is the retired-tower and chimney row"}
exc = []
for f in F:
    for s in S:
        if not any(r[0] == f and r[2] == s for r in M):
            assert XS.get((f, s)), ("sink", f, s); exc.append([F[f], "sink", S[s], XS[(f, s)]])
    for i in I:
        if not any(r[0] == f and i in r[3] for r in M):
            why = XI.get((f, i)); assert why, ("input", f, i); exc.append([F[f], "input", I[i], why])
assert {k for k in U} == {k for k in U if any(r[1] == CELL[k] for r in M)}
write("matrix.csv", ["cell","family","mechanism","carbon_ends_as","unavoidable_input","storage_class","status","cost_usd_per_net_t_or_reason","note","evidence_class","origin"],
      [[n, F[r[0]], r[1], S[r[2]], "; ".join(I[c] for c in r[3]), r[4], r[5], r[6], r[7], r[8], "second list" if r[1] in ADDED else "this matrix"] for n, r in enumerate(M, 1)])
write("excluded.csv", ["family","dimension","value_without_a_row","reason"], exc)

# ------------------------------------------------------------------ comparison with the blind second list
# its 21 uncosted items: (id, name, its floor, our mechanism, why our bound differs by more than 1.5 times)
SECOND = [("B04","bloom sinking by clay or harvest",15.3,CELL["U16"],"we charge for the clay, from an unverified laboratory yield (a researcher targets $10); it left the clay out"),("Z01","iron-salt aerosol",15.3,CELL["V01"],""),
 ("L08","land biomass sunk in anoxic basins",18.8,"residue sunk in airless sea basins","the note finds a floor of 34: 18.8 left out drying, truck haul, fixed monitoring and overhead"),("O03","artificial downwelling",19.8,CELL["U17"],"we charge for moving 284,000 m3 of water a tonne; its pumping line is an assumed 10.9"),
 ("O05","air CO2 to deep ocean",20.4,CELL["U18"],"we include capture; it left the capture plant out"),("M07","sorbent on liquefied-gas cold",21.8,CELL["V02"],"we add a contactor (the study central, not a floor) and vacuum power"),
 ("M12","light-swing sorbents",21.8,"light-driven acid or sorbent swing",""),("L11","hydrochar or torrefied biomass",22,CELL["V03"],""),("N24","heat-activated serpentine in air",22.8,"heat-activated serpentine left in air","the note finds a floor of 96: 22.8 left out the kiln, ground, turning and most monitoring"),
 ("L07","salt-dried biomass in dry landfill",23.7,"straw in a dry, lined cell",""),("L25","halophytes on sea water",25.5,CELL["U11"],"ours is the published full estimate; its floor is farm cost only"),
 ("O02","light-driven sea water capture",30.8,CELL["V04"],"we assume less usable light and yearly panel cost; its 25% of all sunlight usable by a blue dye was too generous"),("X04","oxalate or formate salt",32.4,CELL["V05"],"we use a real cell voltage and charge for the cell stack"),
 ("M09","membrane separation from air",34.9,"polymer membranes on air",""),("L23","algae engineered for durable polymer",43.7,CELL["V06"],"we count half the cell as durable and add running cost"),
 ("L02","dryland forest on desalinated water",50,CELL["V07"],"we add planting and running cost, and water use read from an Egyptian plantation"),("M10","CO2 from oxygen-plant purifiers",59,CELL["V08"],"we add separation from the purge gas and overhead"),
 ("X08","hydrogen- or power-fed microbes",108,CELL["U12"],"we use a measured cell yield; it used the ideal hydrogen need"),("X07","synthetic oil from air CO2",162,CELL["V09"],"we add the captured CO2 and the plant"),
 ("Z02","export to space",523,CELL["V10"],"we lift the fuel too; it counted escape energy only"),("L24","large-herbivore rewilding","none",CELL["V11"],"it built no floor; ours is all assumed")]
PART = {"U02":"L08","U30":"L08","U09":"P01 (added after reading the study)","U14":"L15","U19":"N05","U20":"N02","U28":"M11"}   # A: judged, its broader method covers our cell
ov, cnt = [], {"already a cell": 0, "added": 0}
for i, nm, fl, mech, why in SECOND:
    hit = [(n, x) for n, x in enumerate(M, 1) if x[1] == mech]; assert len(hit) == 1, (i, mech)
    n, x = hit[0]; k = next((k for k in U if CELL[k] == mech), None); b = U[k][0] if k else None
    if b and fl != "none" and max(b / fl, fl / b) > 1.5: assert why, (i, b, fl)
    how = "added" if mech in ADDED else "already a cell"; cnt[how] += 1
    ov.append(["second list to matrix", i, nm, how, n, mech, x[5], sig(b, 2) if b else "", fl, why])
direct = {next(k for k in U if CELL[k] == x[3]): x[0] for x in SECOND if x[3] in {CELL[k] for k in U if k[0] == "U"}}
for k in sorted(k for k in U if k[0] == "U"):
    n = next(n for n, x in enumerate(M, 1) if x[1] == CELL[k])
    how, i = ("same item", direct[k]) if k in direct else ("inside a broader method", PART[k]) if k in PART else ("not in its 89", "")
    cnt[how] = cnt.get(how, 0) + 1; ov.append(["matrix to second list", i, "", how, n, CELL[k], "not examined", sig(U[k][0], 2), "", ""])
write("overlap.csv", ["direction","second_list_id","second_list_name","match","matrix_cell","matrix_mechanism","matrix_status","our_bound","its_floor","why_bounds_differ_over_1.5x"], ov)

# ------------------------------------------------------------------ C. priced cases
# (low, mode, high, favorable end: -1 low / +1 high, tag)
CASES = {}
CASES["straw"] = dict(name="Nile Delta rice straw kept dry in desert cells, 500,000 t of straw a year", cl="B; A not shown", fail=.10, refuse=.25, study=.5e6, doc=False,
 site="straw supply documented (2.6-2.7 Mt collected in 2025); no burial cell or consent exists",
 p=dict(bale=(15.5,22,40,-1,"S range, Philippines and Vietnam; Egypt not found"), buy=(1,3,10,-1,"S low end (EGP 50-100); rise with demand A"), store=(2,5,10,-1,"A"), km=(60,100,160,-1,"A, delta to desert"),
  tkm=(.05,.08,.14,-1,"A"), pit=(5,6,8,-1,"A, m3 per t of bales"), dig=(1,2,4,-1,"A"), cell=(1,4,10,-1,"A, cap, salt, drainage"), oh=(1.08,1.12,1.2,-1,"A"), mrv=(6,11,22,-1,"N, expected in-place cost at 0.1-1 Mt"),
  carbon=(.36,.39,.41,1,"S mode"), lost=(.02,.05,.12,-1,"A, before burial"), displaced=(.05,.2,.5,-1,"A, feed, compost and board that must be replaced"), decay=(0,.05,.35,-1,"A, 100 years, methane counted"), own=(.03,.05,.08,-1,"A")))
CASES["mine"] = dict(name="Sawmill waste in a disused deep mine, Tkibuli, Georgia", cl="unproven", fail=.10, refuse=.10, study=.5e6, doc=True,
 site="site documented (400 t stored, 50,000 t/y planned, company via press); costs and gas losses not published",
 p=dict(wet=(8e3,3e4,6.5e4,1,"A below the plan"), buy=(0,5,20,-1,"A"), haul=(4,8,16,-1,"A"), place=(5,10,25,-1,"A"), fixed=(.4e6,.8e6,2e6,-1,"A, staff, ventilation, gas watch, rehabilitation capital at 7.5%"), oh=(1.08,1.12,1.2,-1,"A"),
  mrv=(12,20,40,-1,"N, expected in-place cost at 0.1 Mt and below"), water=(.3,.45,.55,-1,"A"), fuel=(0,.15,.4,-1,"A, heat that must be replaced"), decay=(0,.08,.35,-1,"A, methane counted"), own=(.03,.05,.08,-1,"A")))
CASES["fit"] = dict(name="Full inversion ploughing of old pasture, New Zealand type, 10,000 ha a year", cl="C", fail=.30, refuse=.05, study=.2e6, doc=False,
 site="trials and mapped land only; no programme",
 p=dict(plough=(60,130,400,-1,"A around S: deep ploughing GBP 96.57/ha in all"), fert=(0,80,250,-1,"A, lime and nutrients for poorer topsoil"), prog=(20,50,120,-1,"A"), mrv=(40,80,200,-1,"A, soil cores to 1 m, three rounds, present value"), oh=(1.08,1.12,1.2,-1,"A"),
  gain=(2,10,16,1,"13 in Germany after 36-48 y S; about 14 in one trial after 4 y U"), n2o=(0,.08,.3,-1,"A"), base=(0,.05,.2,-1,"A"), loss=(.002,.01,.03,-1,"A, yearly, re-ploughing and decay")))
CASES["flip"] = dict(name="Deep soil flipping, West Coast, New Zealand, 1,000 ha a year of the land left", cl="C", fail=.10, refuse=.50, study=.2e6, doc=True,
 site="practice and gain documented on 2,000 ha already flipped; no programme on the remaining land",
 p=dict(flip=(1900,3500,7800,-1,"D on S and U: NZ$2,500 quoted 2016, NZ$10,000 with fences and grass"), prog=(20,50,120,-1,"A"), mrv=(60,120,250,-1,"A"), oh=(1.08,1.12,1.2,-1,"A"),
  gain=(40,80,179,1,"S: 72 new topsoil carbon, 179 total difference; low end A"), stock=(5,25,60,-1,"A on S, t C-eq/ha from more cattle; 78.5 in all"), base=(.05,.3,.7,-1,"A, farmers flip unaided"), loss=(.002,.008,.02,-1,"A")))
CASES["fert"] = dict(name="Nitrogen fed to conifer forest, Norway's subsidy scheme, 6,200 ha a year", cl="C", fail=.03, refuse=0, study=0, doc=True,
 site="real programme with reported area and cost; carbon counted at year 30 as in the forest notes",
 p=dict(cost=(440,550,680,-1,"D on S: NOK 4,160/ha in 2020; exchange 9.4 and inflation 1.24 A"), prog=(15,30,80,-1,"A"), oh=(1.05,1.10,1.15,-1,"A"), grow=(14,28,34,1,"S mode, t CO2/ha over 10 y"), emit=(1.1,1.25,2.5,-1,"S mode"),
  stand=(.05,.2,.5,1,"A, share still held at year 30 after felling at about year 10"), extra=(.6,.8,.9,1,"D on S: 7,000-10,000 decare before the subsidy, 62,000 after")))
def year(k, q, failed, refused, hold10=False):
    """yearly cost and net tonnes"""
    if refused: return CASES[k]["study"], 0.0
    if k == "straw":
        T = 5e5; g = q["carbon"] * CO2C
        c = T * (q["bale"] + q["buy"] + q["store"] + q["km"] * q["tkm"] + q["pit"] * q["dig"] + q["cell"]) * q["oh"]
        gross = T * (1 - q["lost"]) * g; t = gross * ((1 - q["displaced"]) * (1 - q["decay"]) - q["own"])
        if failed: t *= .2
        return c + q["mrv"] * gross, t
    if k == "mine":
        gross = q["wet"] * (1 - q["water"]) * WOOD; c = (q["wet"] * (q["buy"] + q["haul"] + q["place"]) + q["fixed"]) * q["oh"] + q["mrv"] * gross
        return c, 0.0 if failed else gross * ((1 - q["fuel"]) * (1 - q["decay"]) - q["own"])
    if k in ("fit", "flip"):
        A = 1e4 if k == "fit" else 1e3
        c = ((q["plough"] + q["fert"] if k == "fit" else q["flip"]) + q["prog"]) * q["oh"] + q["mrv"]
        kept = (1 - q["loss"]) ** 30
        g = 0 if failed and k == "fit" else -q["stock"] if failed else (q["gain"] * (1 - q["n2o"]) * kept if k == "fit" else q["gain"] * kept - q["stock"])
        t = g * CO2C * PV20 * (1 - q["base"]); return A * (c + FEE * max(t, 0)), A * t
    A = 6200
    c = (q["cost"] + q["prog"]) * q["oh"]; g = q["grow"] * (0 if failed else 1) * PV10 * (1 if hold10 else q["stand"])
    t = (g - q["emit"]) * q["extra"]; return A * (c + FEE * max(t, 0)), A * t
def point(k, how):
    q = {n: v[1] if how == "c" else (v[2] if (v[3] > 0) == (how == "b") else v[0]) for n, v in CASES[k]["p"].items()}
    c, t = year(k, q, False, False); return c / t if t > 0 else INF
def sim(k, hold10=False):
    rng = random.Random(SEED); C = T = Cb = Tb = 0.0; cs = []; K = CASES[k]
    for _ in range(N):
        q = {n: rng.triangular(v[0], v[2], v[1]) for n, v in K["p"].items()}
        f, r = rng.random() < K["fail"], rng.random() < K["refuse"]
        c, t = year(k, q, f, r, hold10); C += c; T += t
        if not r and not f: Cb += c; Tb += t
        cs.append(c / t if t > 0 else INF)
    cs.sort(); le = lambda x: sum(v <= x for v in cs) / N
    return dict(e=C / T if T > 0 else INF, ok=Cb / Tb if Tb > 0 else INF, p10=cs[N // 10], med=cs[N // 2], p90=cs[9 * N // 10], none=sum(v == INF for v in cs) / N, l20=le(20), l50=le(50), l100=le(100), t=T / N)
pct = lambda x: f"{100 * x:.1f}%"
R, led, res = {}, [], []
INC = "every line in inputs.csv: material, moving, placing or ploughing, overhead, monitoring and registry fee, own emissions, refusals and failures"
SRC = {"straw":"said2020;enterprise2026;dne2025;mdpi2020;amarna","mine":"carbonherald2025;isometric_mines","fit":"alcantara2017;fwi2025;schiedung2019","flip":"schiedung2019;nzffa2016","fert":"landbruksdir2021"}
BIND = {"straw":"moving and storing bulky straw; feed and compost it would have made","mine":"few tonnes to carry mine upkeep and monitoring","fit":"uncertain full-depth gain; soil sampling","flip":"earthmoving; livestock gases; farmers already do it","fert":"trees are felled about ten years later"}
for k, K in CASES.items():
    r = R[k] = sim(k); w, c, b = (point(k, h) for h in "wcb")
    res.append([k, K["name"], K["cl"], K["site"], sig(w), sig(c), sig(b), sig(r["e"]), sig(r["ok"]), sig(r["p10"]), sig(r["med"]), sig(r["p90"]), pct(r["none"]), pct(r["l20"]), pct(r["l50"]), pct(r["l100"]), sig(r["t"])])
    miss = ("" if K["doc"] or r["e"] > 100 else "PAPER CASE: ") + K["site"] + "; most cost lines and all chances of failure and refusal are assumed; permits, land rent and liability only roughly covered"
    led.append(["coverage_e20", "expected (E20): " + K["name"], "AI calculation on published inputs", 2025, "", "", sig(r["e"]), sig(r["p10"]), K["cl"].split(";")[0], sig(r["t"] / 1e6, 2), INC, miss, BIND[k], SRC[k], "D on S, U, N and A"])
r = sim("fert", hold10=True)
res.append(["fert_10y", "As above, counting carbon only until felling (about 10 years, not comparable)", "under 30 years", CASES["fert"]["site"], "", "", "", sig(r["e"]), sig(r["ok"]), sig(r["p10"]), sig(r["med"]), sig(r["p90"]), pct(r["none"]), pct(r["l20"]), pct(r["l50"]), pct(r["l100"]), sig(r["t"])])
write("results.csv", ["case","deployment","class","site_status","worst","central","best","expected","expected_if_allowed_and_working","p10","median","p90","no_removal","le20","le50","le100","expected_net_t_per_y"], res)
write("inputs.csv", ["case","input","low","mode","high","favorable_end","tag_and_reason"], [[k, n, v[0], v[1], v[2], "high" if v[3] > 0 else "low", v[4]] for k, K in CASES.items() for n, v in K["p"].items()]
      + [[k, z, "", K[z], "", "low", "A"] for k, K in CASES.items() for z in ("fail", "refuse", "study")])
write("ledger.csv", ["route","variant","evidence_class","basis_year","gross_cost_usd_per_t","net_factor","net_cost_usd_per_net_t","lowest_credible_usd_per_net_t","durability_class","scale_mt_per_yr_at_that_cost","items_included","items_missing","binding_constraint","source_keys","tag"], led)

if __name__ == "__main__":
    st = {}
    for x in M: st[x[5]] = st.get(x[5], 0) + 1
    print(len(M), "cells", st, "| exclusions", len(exc), "| overlap", cnt)
    for k in order: print(k, sig(U[k][0], 2), U[k][1], CELL[k])
    for x in res: print(x[0], x[4:])
