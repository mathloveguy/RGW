#!/usr/bin/env python3
"""Idle waste lime: where it is, how much is left, what thin spreading would cost as an EXPECTED cost.
Stdlib only, no network, deterministic. Writes sites.csv, flows.csv, results.csv, ledger.csv, sources.csv.
Tags: S opened source, N sibling note, D derived here, A assumed, U unverified (search summary or not opened).
Physics and unit costs restate replication/reconcile_lime/reconcile.py (Mat, study_uptake, pile, haul, rec)."""
import csv, math, os, random
from statistics import NormalDist
HERE = os.path.dirname(os.path.abspath(__file__)); ND = NormalDist()
YR, C, D0, T, INF = 3.156e7, .0172, 1.6e-5, .44, float("inf")
DRAWS = 200_000
CO2_CAOH2 = 44.01 / 74.09           # t CO2 per t Ca(OH)2
YD3 = .764555
WET = 1.3 * .907185 / YD3           # t/m3 in place: Buffalo RI, 1.3 short tons per cubic yard [S nyRI]

# ---------------------------------------------------------------- 1. physics, restated
class Mat:
    def __init__(s, x, sat):
        phi = .64; s.N = 800 * x; s.De = D0 * (phi * (1 - sat)) ** (10 / 3) / phi ** 2
        s.R = 1 / .005 + 1 / math.sqrt(s.De * 6.6)
def up(m, N, h, t):
    """mol CO2/m2 into a layer h holding N mol/m3 of reactive lime after t moist seconds"""
    if N <= 0: return 0.
    y = m.De * (-m.R + math.sqrt(m.R * m.R + 2 * t * C / (N * m.De)))
    return N * min(h, y)
CEN, FAV = Mat(.75 * 13.5 * .8, .40), Mat(.80 * 13.5 * .9, .30)
def uptake(m, N, h, n, eff, t):
    """gross mol/m2 for one lift given n exposures over t moist seconds"""
    left = tot = N * h; prev = got = 0.
    for i in range(n):
        cum = up(m, N, h, t * (i + 1) / n); und = cum - prev; prev = cum
        u = min(left, und + eff * max(0., up(m, N * left / tot, h, t / n) - und)); got += u; left -= u
    return got
def wet_cake(h): return h * 800 * 10 / .65
def haul(A, load, spread, tkm): return load + spread + tkm * (1 + .7 * math.sqrt(A * 1e4 / math.pi) / 1000)
ISO = [(5e3, 30), (1e4, 25), (1.5e4, 20), (2.5e4, 15), (5e4, 10), (7.5e4, 8), (1e5, 7), (1.5e5, 6), (2e5, 5), (2.5e5, 4),
       (3e5, 3.5), (3.5e5, 3.4), (4e5, 3.3), (4.5e5, 3.2), (5e5, 3.1), (INF, 3.0)]
PURO = [(1e4, 7.75), (2e4, 7.5), (3e4, 7), (4e4, 6.66), (5e4, 6.33), (6e4, 6), (7e4, 5.5), (8e4, 5), (9e4, 4.5), (1e5, 4),
        (1.25e5, 3.5), (1.5e5, 3.25), (1.75e5, 3), (2e5, 2.75), (2.5e5, 2.5), (3e5, 2.25), (3.5e5, 2.2), (4e5, 2.1), (4.5e5, 2),
        (5e5, 1.75), (6e5, 1.5), (7e5, 1.35), (8e5, 1.2), (9e5, 1.05), (1e6, .9), (2e6, .75), (3e6, .7), (INF, .66)]
def iso(q): return next(p for l, p in ISO if q < l)
def puro(q): return 1.13 * next(p for l, p in PURO if q <= l) + 104e3 / q
def gm(a, b): return math.sqrt(a * b)

def anchor(case, clim, A):
    """rec() of the reconcile note: a large, steady, fresh flow. Used only to prove the restatement."""
    c = case != "favorable"; m = CEN if c else FAV; ef = .3 if c else .6
    w = (.6 if c else .8) if clim == "humid" else (gm(.12, .35) if c else .35)
    pas = dict(documented=66, central=93, favorable=38)[case]
    wt = 32.6 if case == "documented" else haul(A, .5, .8, .25) if c else haul(A, .3, .4, .1)
    rent = (400 if clim == "humid" else 50) if c else 40; pad, oth, fuel, bm, ov = (5000, 165, .05, 3, .15) if c else (500, 13.75, .03, 1, .10)
    st = gm(386e3 / A + 25e3 / 250 + 120 * 120 / 250, 1.5e6 / A + 270) if c else gm(195e3 / A + 15e3 / 250 + 120 * 60 / 250, .65e6 / A + 90)
    best = INF
    for h in (.03, .05, .1, .15, .2):
        for y in (1, 2, 3, 4):
            for n in (1, 2, 4, 6, 12, 26, 52):
                g = uptake(m, m.N, h, n, ef, y * YR * w) * T / y; cap = m.N * h * T / y
                net = g - bm * up(m, m.N, 10, 100 * YR * w) / (m.N * 10) * cap - (n + 2) / y * fuel - .05
                if net <= 0: continue
                sub = (n - 1) / y * pas + wt * wet_cake(h) / y + rent + .075 * pad + oth + st
                best = min(best, sub * (1 + ov) / net + (iso if c else puro)(net * A))
    return best
for (cs, cl, A), want in {("central", "humid", 5000): 79, ("central", "humid", 25000): 82, ("central", "arid", 5000): 117, ("central", "arid", 25000): 116,
                          ("favorable", "humid", 5000): 14.5, ("favorable", "humid", 25000): 12.7, ("favorable", "arid", 5000): 19.9, ("favorable", "arid", 25000): 17.5,
                          ("documented", "humid", 5000): 257, ("documented", "arid", 25000): 310}.items():
    got = anchor(cs, cl, A); assert abs(got / want - 1) < .01, (cs, cl, A, got, want)
print("anchors of replication/reconcile_lime reproduced within 1 %")

# ---------------------------------------------------------------- 2. Buffalo heap: hydroxide left, from measured calcium
CA = [476, 450, 459, 445, 436, 439, 461, 437, 421, 444]     # g Ca/kg, ten composites, 0-20 ft, two piles, Dec 1997 [S ny1997, nyRI table 6]
def hydroxide(ca, other):
    """dry solids = Ca(OH)2 + CaCO3 + other; solve for the Ca(OH)2 share"""
    return min(1 - other, max(0, (ca - .4004 * (1 - other)) / (.5409 - .4004)))
ca = sum(CA) / len(CA) / 1000
BUF_F = hydroxide(ca, .05)
print(f"Buffalo: mean calcium {ca:.3f}; Ca(OH)2 share {BUF_F:.2f} at 5 % other solids; {hydroxide(ca*.95,.05):.2f} / {hydroxide(ca/.9,.05):.2f} if the laboratory read 5 % high / 10 % low; fresh slag {hydroxide(.5409*.906+.4004*.022,.072):.2f}")

# ---------------------------------------------------------------- 3. sites
S_ = lambda y: y * YD3 * WET         # cubic yards -> wet tonnes
# place, country, climate, kind, wet tonnes (None = not found), tonnage basis, dry share, Ca(OH)2 of dry solids, free lime evidence, owner, status, last described, verdict, source, tag
SITES = [
 ("90 Hopkins Street, Buffalo NY", "USA", "humid", "carbide lime heap (1930-1964)", S_(96000), "about 96,000 yd3 left Sept 2017 x 1.3 short tons/yd3", .55, BUF_F, "pH 12.6-12.7 at every depth 0-20 ft after 33 years; hydroxide share derived here from measured calcium 421-476 g/kg", "company (LKQ); Praxair pays", "state order 2016: dig out and sell as farm lime; 27,025 yd3 gone by 2016; completion not found", 2017, "no: removal ordered, already farm lime", "nyRI;nyROD;nyRAWP;ny1997", "S"),
 ("Gamsenried old landfill (Lonza), Valais", "Switzerland", "inner Alpine valley, assumed dry", "carbide lime sludge lagoons (1918-1962) under and with chemical waste (to 1978)", 1.5e6 * WET, "about 1.5 million m3 of sludge residues (Lonza 1990, 1995) [S] x Buffalo density [A]; regulator's 3 million m3 is all contaminated material", .55, .6, "called hydrate 'of great purity', up to 15 m thick; no measured share found, 0.6 assumed", "company (Lonza)", "clean-up required since 2011, 20-40 years; mercury, aniline, benzidine, benzene; excavated lime discussed for cement works", 2026, "no: contaminated, clean-up required", "gam1990;gam1995;gambafu;gamsrf;gamsrf2;gamaefu", "S"),
 ("Yujie and Guanning landfills, Wuhai", "China", "dry: 161 mm rain, 3,025 mm evaporation", "carbide slag moved from a closed yard", 2.9994e6, "2.9994 Mt moved 2022-23; wet or dry not stated", .65, .65, "none measured; 0.65 assumed", "landfill operators", "in two solid-waste landfills, mixing, liner and cover unknown; one site now a mine-fill project; the other (Guanning) took 1.98 Mt of other waste in 2023 and 1.20 Mt in 2024, so the slag is probably buried under it; the same works sends new slag and part of the old pile to cement kilns", 2023, "unproven: buried, never cored", "carbide_sites", "N"),
 ("Montague Lime Pile (Chemours), Michigan", "USA", "humid (assumed)", "carbide lime heap", S_(1e6), "about 1 million yd3 in 1983", .55, None, "none found", "company", "lime spilled to a lake removed 2025; corrective action under state review; reuse of the pile not shown by any opened page", 2026, "unproven: size and present state not found; under corrective action", "montague;flow", "U"),
 ("Xundian yard, Kunming, Yunnan", "China", "humid", "carbide slag beside a cement plant", .68e6, "0.68 Mt", .65, None, "none", "company", "temporary yard at a cement plant", 2024, "no: cement feed", "carbide_sites", "U"),
 ("Haohua yard, Qiqihar, Heilongjiang", "China", "semi-humid, cold", "carbide slag heap and lined yard", .2e6, "0.20 Mt put into yard 2020", .65, None, "none", "company", "open heap by farmland in 2018, 'no suitable outlet'; cement works still taking it", 2020, "no: cement feed", "ifeng;carbide_sites", "S"),
 ("Jinlu Resin yard, Deyang, Sichuan", "China", "humid", "carbide slag yard", 1.2e6 * WET, "about 1.2 million m3 on 115,000 m2 (Dec 2023; the same sentence repeated July 2025) [S] x Buffalo density [A]", .65, .65, "none measured; described as mainly calcium hydroxide; 0.65 assumed", "listed company", "temporary cover and closure under a site plan after central inspections; company promised resource use by end 2024; old yard landscaped as a park and slag sold to users (2023); slag sold for wastewater treatment and building materials (July 2025); 400,000 t-a-year project announced 2023, 100,000 t-a-year first phase opened July 2025, against about 600,000 t (wet) of new slag a year", 2025, "no: covered, and the owner must use it", "jl2023;jl2025;carbide_sites", "S"),
 ("Kokdala gully, Xinjiang", "China", "dry", "carbide slag dump", .03e6, "about 30,000 t", .65, None, "none", "company", "illegal dump; removal ordered by July 2026", 2026, "no: removal ordered", "carbide_sites", "N"),
 ("Closed works, Huinong, Shizuishan, Ningxia", "China", "dry", "carbide slag dump", .02e6, "about 20,000 t", .65, None, "none", "company", "cleared 2026", 2026, "no: gone", "carbide_sites", "N"),
 ("Yinglite burial sites, Shizuishan, Ningxia", "China", "dry", "carbide slag buried by contractor", None, "about 0.30 Mt a year until about 2023; total not found", .65, None, "none", "contractor", "buried; new slag now about 94 % used", 2024, "unproven: place and state unknown", "carbide_sites", "N"),
 ("BPA site, Tacoma tideflats, Washington", "USA", "humid", "lime solvent sludge (hydroxide and chloride)", S_(18000), "about 18,000 yd3", .55, None, "none", "industrial/public", "asbestos, solvents, lead; under an engineered cap", 2008, "no: capped, contaminated", "tacoma", "S"),
 ("Pacific Carbide, Portland, Oregon", "USA", "humid", "carbide lime slurry in a slough", None, "about 3 acres of sediment", None, None, "none", "company", "land clean-up done 2008; sediment stage", 2008, "no: cleaned or under water", "pacific", "S"),
 ("Air Liquide pond, Louisiana", "USA", "humid", "carbide lime pond", S_(31000), "31,000 yd3 removed 2003", .55, None, "none", "company", "removed", 2003, "no: gone", "carbide_sites", "U"),
 ("Air Reduction pile, Louisville, Kentucky", "USA", "humid", "carbide lime pile 100 ft high", None, "", None, None, "none", "company", "collapsed 1963 (yearbook, search text only)", 1963, "unproven: 60-year-old report", "myb1963", "U"),
 ("Union Carbide, 56th St and Pine Ave, Niagara Falls NY", "USA", "humid", "hydrated lime with ferro-alloy slag", None, "", None, None, "none", "company", "named as a former disposal site only", 2013, "unproven: mixed, no tonnage", "cri1", "S"),
 ("Linde lime pond, Newark, New Jersey", "USA", "humid", "carbide lime pond", None, "", None, None, "none", "company", "state file refused", None, "unproven: file not opened", "newark", "U"),
 ("Bladensburg acetylene plant, Maryland", "USA", "humid", "acetylene works lime", None, "", None, None, "none", "company", "brownfield file, scanned images", None, "unproven: file not readable", "bladen", "U"),
 ("Banc de chaux, Shawinigan, Quebec", "Canada", "humid", "hydrated lime with mixed industrial waste", None, "listed without tonnage", None, None, "none", "public land or company", "in provincial waste inventory; cyanide, mercury, lead, chromium", 2006, "no: contaminated", "bape;hula", "S"),
 ("Smurfit-Stone lime deposit, La Tuque, Quebec", "Canada", "humid", "'hydrated lime' at a pulp mill", None, "listed without tonnage", None, None, "none", "company", "in provincial waste inventory", 2006, "unproven: pulp lime is mostly carbonate", "bape", "S"),
 ("Harpur Hill and Brook Bottom tips, Buxton", "UK", "humid", "lime-kiln waste (1835-1952)", None, "'thousands of tonnes'", None, None, "tip leachate about pH 12.5; drainage pH 9-13, still depositing carbonate; no assay", "ownership uncertain (BGS 2014)", "protected upland, visited landscape", 2020, "no: small, low grade, never assayed", "harpur;2:bgs_harpur", "S"),
 ("Hochhalde Schkopau (Buna)", "Germany", "humid", "carbide-works residues with ash and chemical waste", None, "lime share not found", None, None, "none", "state clean-up body", "landfill closure under way; mercury, chlorinated solvents", 2025, "no: contaminated, clean-up", "schkopau", "S"),
 ("Kalkhalde Espenhain, Saxony", "Germany", "humid", "lime residues of lignite chemistry", None, "", None, None, "none", "public", "listed monument (search text only)", None, "no: protected", "espenhain", "U"),
 ("Temirtau carbide works, Karaganda", "Kazakhstan", "dry steppe", "carbide works soil and waste", 196000, "196,000 t of contaminated material landfilled; lime share not given", None, None, "none", "public clean-up", "mercury clean-up finished", 2019, "no: mercury, landfilled", "istc", "S"),
 ("Hachiman pool, Minamata", "Japan", "humid", "carbide residue ponds", None, "", None, None, "none", "company (Chisso/JNC)", "closed waste site; mercury", 2023, "no: mercury waste site", "minamata", "S"),
 ("Yabusa pool, Minamata", "Japan", "humid", "carbide residue pool", None, "", None, None, "none", "private", "built over (car workshop)", 2023, "no: built over", "minamata", "S"),
 ("Onondaga wastebeds, Syracuse NY", "USA", "humid", "soda-ash distiller waste", None, "50-60 million yd3 in the whole feasibility option", None, 0., "CaCO3 20 %, Ca silicate 17 %, Mg(OH)2 10 %; Ca(OH)2 not listed as a main solid", "company (Honeywell)", "Superfund-type clean-up", 1989, "no: little hydroxide", "onondaga", "S"),
 ("Janikowo soda ponds", "Poland", "humid", "soda-ash distiller waste", None, "more than 14 Mt [U]", None, 0., "mostly carbonate [U]; high chloride", "company", "partly reclaimed, some sold as farm lime", 2020, "no: carbonate and salt", "janikowo", "S"),
 ("Kunlun and Fatou soda works, Qinghai", "China", "dry", "soda-ash distiller waste", None, "about 25,000 mu of discharge field", None, 0., "mostly carbonate and chloride by process", "companies", "illegal occupation, leaking dam (inspection 2023)", 2023, "no: brine waste, enforcement", "salt", "S"),
 ("OCI/DC Chemical lime cake, Incheon", "Korea", "humid", "soda-ash lime cake", None, "more than 3 Mt", None, 0., "pH 11.2; soda lime cake is mostly carbonate", "company", "buried on site (search text only)", None, "no: carbonate", "incheon", "U"),
 ("Oswiecim carbide lime landfill (Osadnik III)", "Poland", "humid (assumed)", "carbide lime stored separately, and ash", None, "tonnage not found; about 20,000 t a year in 2004 [U]", None, None, "none", "municipal-industrial company (MPOS)", "permitted landfill; permit lets the lime be dug out for clinker, fertiliser, construction", 2024, "unproven: offered for reuse, no tonnage", "2:empos;2:mp_ippc;oswiecim", "S"),
 ("Acetylene maker's heaps, India (court case)", "India", "not found", "carbide sludge", 3500, "3,000-4,000 t", None, None, "none", "company", "'no market' (search text only)", None, "no: too small", "kanoon", "U"),
 ("Coalplex, Sasolburg", "South Africa", "semi-dry", "carbide lime by-product", None, "", None, None, "none", "company", "sold as hydrated lime until works changed in 1996", 1996, "no: was sold", "idwala", "S"),
 ("Old Delaware Road, Mount Vernon, Ohio", "USA", "humid", "water-softening lime sludge", None, "at least 15,000 yd3 in the state order", None, 0., "softening sludge is already carbonate", "city", "city must remove it; offered free to farmers", 2023, "no: carbonate", "knox", "S"),
 # ---- found only by the second search (second/candidates.csv)
 ('Guizhou Crystal Group, three carbide slag yards, Qingzhen, Guiyang', 'China', 'humid (assumed)', 'carbide slag, three yards', 3.1e6, "'about 3.1 Mt' in May 2018 [S]", 0.65, 0.65, 'none measured; 0.65 assumed', 'chemical company', 'listed by ministry as a risk 300 m from a river tributary, May 2018; fix planned for Aug-Dec 2018, not among 11 Guizhou points released Jan 2019 [S], later release reported in search text only [U]; a 2009 cement project was started to use this slag; plant land since redeveloped', 2018, 'unproven: 2018 size known, state after the planned 2018 fix not found', '2:mee2018;qz2018;qz2009;qzpark;waizi63', 'S'),
 ('Carbide slag pit, Shenyang, Liaoning', 'China', 'humid (assumed)', 'carbide slag pit of about 70,000 m2', None, '', None, None, 'not reported', 'not named', 'dumping complaint; not found', None, 'unproven', '2:srch_cnpit', 'U'),
 ('Carbide slag heap, Ye county, Pingdingshan, Henan', 'China', 'humid (assumed)', 'carbide slag, over 10 m high', 2e5 * WET, '200,000 m3 [U] x Buffalo density [A]', 0.65, None, 'none', 'not named', 'inspection complaint upheld; not read', 2018, 'unproven: complaint upheld, later state unknown', '2:srch_inspect', 'U'),
 ('Quzhou park yard, Quzhou, Zhejiang', 'China', 'humid (assumed)', 'carbide slag and other solids', 2.3e4 * WET, '23,000 m3 [U] x Buffalo density [A]', 0.65, None, 'none', 'industrial park', 'no dust/rain/seepage protection; rectify by end 2021', 2021, 'no: ordered fixed by 2021', '2:srch_cnyards', 'U'),
 ('Cangzhou old carbide lime hills, Cangzhou, Hebei', 'China', 'moderately dry (assumed)', 'old carbide lime hills', 8e5 * WET, '800,000 m3 [U] x Buffalo density [A]', 0.65, None, 'none', 'not named', 'cleared; road fill', 2007, 'no: used as road fill', '2:srch_cnpond', 'U'),
 ('Carbide byproduct lime, Calvert City, Calvert City, Kentucky', 'USA', 'humid (assumed)', 'byproduct hydrated lime', None, '', None, None, "'high percentage of hydrated lime' (company)", 'carbide company', 'in use then; offered for soil stabilisation', 1998, 'unproven: flow offered for sale, no heap', '2:ktc356', 'S by second search, not reopened'),
 ('Air Products holding pond, Greensboro, North Carolina', 'USA', 'humid (assumed)', '10% lime slurry, 0.5 acre pond', None, '', None, None, 'not reported', 'gas company', 'closed; none', 1979, 'no: tiny', '2:srch_us_cl', 'U'),
 ("Sterlitamak soda 'white seas', Sterlitamak, Bashkortostan", 'Russia', 'moderately dry (assumed)', 'soda distiller sludge, 462 ha', None, '60 Mt of distiller LIQUID on 462 ha, not dry solids', None, 0.089, 'Ca(OH)2 8.9 %, CaCO3 50.4 % (table 2 of a 2004 paper) [S]', 'soda company', 'operating sludge store; half to be drained, sand-filled and planted by 2033', 2023, 'no: lean, mostly carbonate', '2:mk_bsk;2:shatov2004', 'S'),
 ('Berezniki soda sludge store, Berezniki, Perm', 'Russia', 'humid (assumed)', 'soda distiller sludge', None, '20000000 t', None, None, 'Ca(OH)2 4-10% (generic)', 'soda company', 'sludge store; not found', 2018, 'no: lean', '2:srch_soda', 'U'),
 ("'White Sea' sludge store, former Khimprom, Volgograd", 'Russia', 'dry (assumed)', 'chemical sludge with lime (lime only in a search summary), 28 ha', None, '4000000 t', None, None, 'not reported', 'state (accumulated harm)', 'hazard class I-IV; mercury, phenol; cap and plant (federal programme)', 2024, 'no: toxic, cap planned', '2:abnews;2:smotrim', 'S'),
 ("'White Sea' sludge store, Dzerzhinsk, Nizhny Novgorod", 'Russia', 'humid (assumed)', 'chemical waste, 71.5 ha', None, '', None, None, 'not reported', 'state', 'capped with membrane and soil; done', 2020, 'no: capped', '2:ria2020', 'S by second search, not reopened'),
 ('Kalkdeponie Brueckl I/II (K20), Brueckl, Carinthia', 'Austria', 'humid (assumed)', 'carbide lime sludge with solvent residues', .36e6, 'about 360,000 t of material, mostly lime [S 2011]', 0.65, None, 'none', 'chemical company', 'priority contaminated site; remediation; later containment in place (search summary)', 2011, 'no: contaminated; excavation stopped, sealed [U]', '2:orf2011', 'S'),
 ('Osadnik I heap, Oswiecim, Malopolska', 'Poland', 'humid (assumed)', 'carbide lime and ash heap', None, '', None, None, 'not reported', 'same operator', 'closed heap with 2025 extraction consent; extraction', 2025, 'unproven: extraction for reuse consented 2025, no tonnage', '2:empos', 'S'),
 ('Bicapa ponds, Tarnaveni, Mures', 'Romania', 'moderate (assumed)', 'chromium residues; lime not mentioned', None, '2500000 t', None, None, 'not reported', 'insolvent company', 'hazardous ponds; clean-up discussed', 2010, 'no: chromium waste, lime not mentioned', '2:financiarul', 'S by second search, not reopened'),
 ('NCHZ/Fortischem sludge ponds, Novaky', 'Slovakia', 'moderate (assumed)', 'carbide-works sludge ponds; carbide lime share not found', None, '', None, None, 'not reported', 'chemical company', 'confirmed environmental burden; not found', None, 'unproven: no lime quantity', '2:enviroportal;2:srch_novaky', 'U'),
 ("Lukavac soda 'white sea', Lukavac, Tuzla", 'Bosnia and Herzegovina', 'humid (assumed)', 'soda settling basins, 56 ha', None, '', None, None, 'not reported', 'soda company', 'operating basins; part to pit reclamation since 2021 (search summary)', 2007, 'no: mostly carbonate by process', '2:ifc_lukavac;2:srch_lukavac', 'S by second search, not reopened'),
 ('Karupampalayam lime sludge dumping, Karur, Tamil Nadu', 'India', 'moderately dry (assumed)', 'lime sludge (type not stated)', None, '', None, None, 'not reported', 'private', 'tribunal case; not read', 2015, 'no: probably paper-mill carbonate', '2:srch_karur', 'U'),
 # ---- found only by the third search (third/candidates.csv)
 ('Nangang Chemical carbide slag yard, Yining County, Ili, Xinjiang', 'China', 'dry (assumed)', 'carbide slag (tender: with some salt mud and mirabilite [U])', 1.8e5, 'about 180,000 t [S]', 0.65, None, 'not reported', 'chemical company', 'yard unlined; netted; no new slag; stock to be cleared by 2028-12-31; clearance; 70,000 m3 tendered to landfill 2025-12 [U]', 2026, 'unproven: recent, unwanted by order, but dry and unassayed; 180,000 t is the figure quoted in the complaint', '3:bachu31;3:cocodala_tender', 'S by third search, not reopened'),
 ('Yidong park landfill (Huanyu carbide slag cells), Yining County, Ili, Xinjiang', 'China', 'dry (assumed)', 'carbide slag landfilled beside silica fume', None, '', 0.65, None, 'not reported', 'landfill operator', 'operating landfill; dividing dam built 2026-02; landfilled', 2026, 'unproven: buried in an operating landfill; may receive T01 slag', '3:xjyl27', 'S by third search, not reopened'),
 ('Sanwei Group dumping ground, Xinzhuang village, Hongtong, Shanxi', 'China', 'moderately dry (assumed)', 'carbide slag mixed with fly ash', 1.68e5 * WET, '168,000 m3 [S] x Buffalo density [A]; mixed with fly ash', 0.65, None, 'not reported', 'chemical company', 'illegal dump; rectification largely complete; not stated', 2018, 'unproven: mixed with fly ash; how much was removed is not stated', '3:mee_sanwei', 'S by third search, not reopened'),
 ('Formosa Mailiao by-product lime hills, Mailiao, Yunlin', 'Taiwan', 'humid (assumed)', 'lime by-product (bottom ash) of petroleum coke boilers; not carbide lime', 1.6e6, '1.6 Mt in 2015 [S]', None, None, 'pH 12.4 (company) [S]; free lime share not found', 'petrochemical company', 'classed as industrial waste; litigated; under dust nets; gypsum board, breakwater blocks, tiles, engineering use', 2015, 'unproven: very large and humid but a lime-sulphate mix, 2015 figure, owner plans uses', '3:ltn2015', 'S by third search, not reopened'),
 ('Formosa lime dumps in Tainan, Madou and Zuozhen, Tainan', 'Taiwan', 'humid (assumed)', 'same by-product lime as T04, dumped 2013 or earlier', 5e4, 'more than 50,000 t [S]', None, None, 'not reported', "dumper liable; on others' land", 'court-ordered removal; Madou started 2024-09; removal', 2024, 'unproven: being removed; more than 50,000 t dumped', '3:cna2024', 'S by third search, not reopened'),
 ('Bando industrial estate carbide slag fill, Shibukawa, Gunma', 'Japan', 'humid (assumed)', 'carbide slag filled 1961-63; solvent in it', None, '', 0.65, None, 'not reported', 'prefecture manages; under an industrial estate', 'soil has PCE, mercury, PCB; monitoring; countermeasures under study', 2022, 'unproven: buried, contaminated, built over', '3:gunma', 'S by third search, not reopened'),
 ('Takasago west port slag layer, Takasago, Hyogo', 'Japan', 'humid (assumed)', '1.8 m carbide slag layer under a PCB-soil mound', None, '', 0.65, None, 'not reported', 'public works site', 'sealed under contaminated soil; contain', 2007, 'unproven: unreachable', '3:takasago', 'S by third search, not reopened'),
 ('LYSSODA sludge collectors, Lysychansk, Luhansk', 'Ukraine', 'moderately dry (assumed)', 'Solvay soda sludge; collector 4 solid: Ca 32 %, moisture 11 %', 11.13e6, '11.13 Mt [S]', None, None, 'not reported (liquid pH 8.5-9.2 [S])', 'liquidated company', 'unfenced; one collector recultivated; war zone; de-icing reagent proposed', 2022, 'unproven: hydroxide not reported; soda sludge is usually mostly carbonate [A]', '3:lpnu2022', 'S by third search, not reopened'),
 ('Soda Sanayi limestone mud in a quarry, Karadiken, Tarsus, Mersin', 'Turkey', 'moderately dry (assumed)', 'limestone-processing mud from a soda works, lined pit (a flow, not a heap)', None, '', None, None, 'not reported', 'soda company and quarry', 'company calls it non-hazardous; quarry fill', 2015, 'unproven: may be mostly stone and carbonate', '3:sondakika2015', 'S by third search, not reopened'),
 ('Haibei Gongwusu landfill reclamation, Hainan district, Wuhai', 'China', 'dry (assumed)', 'coal gangue and carbide slag together (both counted in the tonnage) (a flow, not a heap)', None, '2203900 t/y', 0.65, None, 'not reported', 'city investment company', 'operating mine-land fill; mine reclamation', 2024, 'no: mixed with gangue; tonnage is not slag alone', '3:wuhai2024', 'S by third search, not reopened'),
 ('Lianyungang soda works old-site residue, Lianyungang, Jiangsu', 'China', 'humid (assumed)', 'soda residue (alkali slag)', None, '', None, None, 'not reported', 'relocated soda works', 'covered with dust nets; residue treatment project from 2023', None, 'unproven: amount and unit unclear; page would not open', '3:lyg', 'U'),
 ('Rong county lime kiln residue pile, Laimu town, Zigong, Sichuan', 'China', 'humid (assumed)', 'lime kiln residue with household waste', 600., '600 t [S]', None, None, 'not reported', 'unknown', 'ministry-listed dump; removal', 2018, 'no: tiny and cleared [U]', '3:mee_batch3', 'S by third search, not reopened'),
 ('Bayuquan port carbide slag stack, Bayuquan, Yingkou, Liaoning', 'China', 'humid (assumed)', 'carbide slag in a port yard', 2000., '2,000 t [U]', 0.65, None, 'not reported', 'port operator', 'covered, hardened yard; shipment', 2026, 'no: tiny working stack', '3:ln_batch16', 'U'),
 ('Yunnan Tianye carbide slag disposal contract, Yunnan', 'China', 'humid (assumed)', 'carbide slag offered for annual disposal (a flow, not a heap)', None, '170000 t/y', 0.65, None, 'not reported', 'chemical company', 'handled as general solid waste; annual contract', 2025, 'no: a flow under contract; not confirmed', '3:dlztb2026', 'U'),
 ('ICI Khewra dried lime beds, Khewra, Punjab', 'Pakistan', 'dry (assumed)', 'dried lime beds of a soda works', None, '', None, None, 'not reported', 'soda company', 'company land; tree planting since 1992', None, 'unproven: size unknown; planted', '3:khewra', 'U'),
 ('Mithapur soda ash solid waste, Mithapur, Gujarat', 'India', 'dry (assumed)', 'soda works solid waste (a flow, not a heap)', None, '', None, None, 'not reported', 'chemical company', 'in use; cement raw material', None, 'no: feeds cement', '3:mithapur', 'U'),
 ('Leiyang open carbide slag, Leiyang, Hunan', 'China', 'humid (assumed)', 'carbide slag stored in the open', 200., '200 t [U]', 0.65, None, 'not reported', 'company', 'fined; removed; removal', 2024, 'no: tiny and removed', '3:leiyang', 'U'),
 ('Daguan lime slag dump, Tianxing town, Zhaotong, Yunnan', 'China', 'humid (assumed)', 'lime slag dumped by a river', 200., '200 t [U]', None, None, 'not reported', 'company', 'traced and removed; removal', 2018, 'no: tiny and removed', '3:mee_daguan', 'U'),
]
BOTH = ("Gamsenried", "Montague", "Yinglite", "Bladensburg", "Hochhalde", "Oswiecim carbide", "Harpur", "OCI/DC", "Hachiman", "Temirtau")
found = lambda s: "both" if s[0].startswith(BOTH) else "second search only" if s[13].startswith("2:") else "third search only" if s[13].startswith("3:") else "first search only"
def ceiling(s): return None if s[4] is None or s[6] is None or s[7] is None else s[4] * s[6] * s[7] * CO2_CAOH2
sig = lambda x, n=3: x if x in (None, "") else "no removal" if x == INF else float(f"{x:.{n}g}")
def write(name, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
write("sites.csv", [dict(site=s[0], country=s[1], climate=s[2], material=s[3], wet_tonnes=sig(s[4]), tonnage_basis=s[5], dry_share=s[6], hydroxide_share_of_dry=None if s[7] is None else round(s[7], 2),
    free_lime_or_ph_evidence=s[8], t_co2_per_t_dry=None if s[7] is None else round(s[7] * CO2_CAOH2, 2), one_off_ceiling_t_co2=sig(ceiling(s)), owner=s[9], status=s[10], last_described=s[11],
    counts=s[12], storage_class="A if carbonated", found_by=found(s), source_keys=s[13], tag=s[14]) for s in SITES])
nat = sorted({s[1] for s in SITES}); print(len(SITES), "candidates in", len(nat), "countries;", sum(s[14] != "U" for s in SITES), "from opened sources or sibling notes; one-off ceilings:", {s[0][:22]: round(ceiling(s)) for s in SITES if ceiling(s)})
known = sorted(s[4] for s in SITES if s[4] and s[4] >= 1e4 and any(k in s[3] for k in ("carbide lime", "carbide slag", "carbide sludge")))
_k = len(known) // 2; MED = known[_k] if len(known) % 2 else (known[_k - 1] + known[_k]) / 2
print("carbide-lime deposits of at least 10,000 t:", len(known), "median wet t", round(MED), "sum", round(sum(known)), "one-off ceiling at 0.55 hydroxide and each site's dry share",
      round(sum(s[4] * (s[6] or .55) * .55 * CO2_CAOH2 for s in SITES if s[4] in known and s[4])))
def overlap(rows, name):
    b, a, c = (sum(found(s) == k for s in rows) for k in ("both", "first search only", "second search only"))
    n = (a + b + 1) * (c + b + 1) / (b + 1) - 1
    print(f"overlap, {name}: both {b}, first only {a}, second only {c}, total {a+b+c}; rough Chapman estimate {n:.0f}, so about {n-a-b-c:.0f} missed; each search caught {(a+b)/n:.0%} and {(c+b)/n:.0%}")
overlap(SITES, "all candidates"); overlap([s for s in SITES if any(k in s[3] for k in ("carbide", "acetylene", "ydrated lime")) or s[0].startswith("Oswiecim")], "carbide-lime type only")

# ---------------------------------------------------------------- 4. flows
FL = [
 ("carbide lime (acetylene, PVC)", "China", "31-40 Mt dry a year", "about 75-90 % when fresh", "cement kilns, desulfurization; unused share unknown, scenario 1.9-10 Mt a year, evidence span about 0 to over 20", "flow", "carbide_sites", "N"),
 ("carbide lime", "China, Shenmu (Shaanxi)", "0.35 Mt a year wet into one plant", "up to 85 % in product", "made into desulfurizer; formerly heaped or buried", "flow", "shenmu", "S"),
 ("carbide lime", "China, Shizuishan (Yinglite)", "631,800 t generated in 2024, 593,700 t used (94 %)", "not given", "desulfurization and other uses; formerly buried", "flow", "2:chinanews_ylt", "S"),
 ("carbide lime", "China, Wuhai", "0.56 Mt a year landfilled in 2025 (slag and desulfurization ash together)", "not given", "landfill", "flow", "carbide_sites", "N"),
 ("carbide lime", "South Africa", "none since 1996 at Coalplex", "sold as hydrate", "sold", "flow (ended)", "idwala", "S"),
 ("carbide lime", "Poland", "about 20,000 t a year (2004)", "not read", "not read", "flow", "oswiecim", "U"),
 ("carbide lime", "India", "no national figure found; one PVC works feeds its own cement kiln", "not read", "cement", "flow", "ifc_dcm", "U"),
 ("carbide lime from acetylene cylinder stations", "USA", "no national figure found", "90.6 % dry (supplier's typical analysis, 1997)", "sold as slurry; ponds emptied for sale", "flow", "ny1997;carbide_sites", "S"),
 ("lime kiln dust", "USA", "1.8-3.6 Mt a year", "free lime 26.4 % (high) or 5.1 % (low) fresh; 0.0 % in stockpile", "most stockpiled or landfilled", "flow", "fhwa", "S"),
 ("lime and cement kiln dust heaps", "USA", "about 90 Mt", "free lime 0.0 % in stockpile samples", "heaps", "stock", "fhwa", "S"),
 ("cement kiln dust", "USA", "12.9 Mt a year; 4.2 Mt landfilled in 1990", "free lime 4.4 % fresh, 0.0 % stockpiled", "about 80 % of the surplus dumped", "flow", "fhwa;epa4", "S"),
 ("lime mud, dregs, slaker grits (kraft pulp)", "USA", "1.7 Mt dry a year (1995): mud 59 %, dregs 28 %, grits 14 %", "mostly carbonate already; some unreacted hydroxide in mud and grits", "81 % landfilled", "flow", "pulp", "S"),
 ("steel slag, all kinds", "EU", "16.5 Mt in 2024, 13.5 Mt used", "ladle and desulfurization share and free lime not found", "about 3 Mt unused", "flow", "euroslag", "S"),
 ("soda-ash distiller waste", "world, China above 10 Mt a year", "more than 10 Mt a year in China", "already mostly carbonate with chloride; reactive part is dissolved in fresh liquor", "ponds, sea", "flow and stock", "onondaga;janikowo", "N"),
 ("sugar-factory lime, water-softening sludge", "world", "not totalled", "ALREADY CARBONATE", "farm lime, lagoons", "flow and stock", "knox", "N"),
 ("dry flue-gas scrubber residue", "USA", "2.9 Mt unused in 2023", "some unreacted lime; share not found", "landfill", "flow", "ash_note", "N"),
 ("magnesium works, calcium chemicals, tannery lime", "-", "not searched to a figure", "-", "-", "-", "-", "not found"),
 ("off-grade quicklime", "-", "no figure found", "-", "-", "-", "-", "not found"),
]
write("flows.csv", [dict(zip("waste place tonnes free_lime what_happens_now flow_or_stock source_keys tag".split(), r)) for r in FL])

# ---------------------------------------------------------------- 6. sources
O, X = "opened", "could_not_open"
NY = "https://extapps.dec.ny.gov/data/DecDocs/"
SRC = [
 ("nyRI", NY + "E915181/Report.ERP.E915181.2014-07-01.Remedial%20Investigation%20&%20Alternative%20Analysis%20Report.pdf", "text: volumes, 1.3 short tons per cubic yard, table 6 metals and pH by depth, reuse market", O),
 ("nyROD", "https://extapps.dec.ny.gov/docs/remediation_hudson_pdf/e915181rod.pdf", "record of decision 2015: history, removal for beneficial use", O),
 ("nyRAWP", NY + "E915181/Work%20Plan.ERP.E915181.2017-09-13.RAWP_Lime_Removal-Final.pdf", "removal work plan: 27,025 yd3 gone, about 96,000 yd3 left", O),
 ("ny1997", NY + "E915181/ (Report 1997-12-02 MPI_lime_characterization)", "scanned; read by OCR: calcium 421-476 g/kg, pH, typical carbide lime analysis; copies in 1998 and 2006 reports", O),
 ("nydir", NY + "E915181/", "directory listing; last file September 2017", O),
 ("gam1990", "https://chimia.ch/chimia/article/download/1990_248/1254/11909", "text: hydrate of great purity until 1962, to 15 m, 24 ha, 1.5 million m3, reused to neutralise wastewater", O),
 ("gam1995", "https://chimia.ch/chimia/article/download/1995_495/1907/12562", "text: same facts, body mainly lime hydrate", O),
 ("gambafu", "https://www.bafu.admin.ch/de/deponie-gamsenried-gamsen-vs", "federal page: mostly calcium hydroxide, pollutants, status", O),
 ("gamsrf", "https://www.srf.ch/news/schweiz/groesste-altlast-der-schweiz-die-sanierung-der-deponie-gamsenried-verzoegert-sich-erneut", "wall delayed to 2026 or 2027; 20-40 years", O),
 ("gamsrf2", "https://www.srf.ch/news/schweiz/giftmuelldeponie-der-lonza-so-soll-die-deponie-gamsenried-im-wallis-vom-gift-befreit-werden", "about 3 million m3; read through a page-reading tool", O),
 ("gamaefu", "https://www.aefu.ch/wp-content/uploads/2025/04/20250204_Forter_Oesch_Wildi_Gamsenried_Projekt_Dichtwand_Kritische_Betrachtungen_Aenderungsantraege_und_Fragen.pdf", "critics' report: excavated hydrate, cement-works route unsettled", O),
 ("gamvs", "https://www.vs.ch/de/web/sen/gamsenried", "canton page", X), ("gam1815", "https://1815.ch/news/wallis/aktuell/gift-im-gelaende-129049", "news", X),
 ("flow", "https://flowwateradvocates.org/white-lake-mi-community-fights-to-restore-sadony-bayou-and-protect-lake-michigan/", "Montague lime in Mirror Lake, removed 2025; review 2026", O),
 ("montague", "https://www.michigan.gov/egle/0,9429,7-135-72910-241452--,00.html", "state page, 403", X),
 ("ifeng", "https://news.ifeng.com/c/7fkGJ2yo4C8", "Qiqihar slag heap 2018", O),
 ("shenmu", "https://www.bjnews.com.cn/detail/1747211050168253.html", "Shenmu desulfurizer plant", O),
 ("mee2018", "https://www.mee.gov.cn/xxgk2018/xxgk/xxgk15/201810/t20181017_662672.html", "Xinghe industrial slag; not carbide lime, excluded", O),
 ("salt", "https://www.mee.gov.cn/ywgz/zysthjbhdc/dcjl/202312/t20231201_1057812.shtml", "Qinghai soda works inspection", O),
 ("tacoma", "https://apps.ecology.wa.gov/gsp/DocViewer.ashx?did=45166", "lime solvent sludge, 18,000 yd3, cap", O),
 ("tacoma2", "https://apps.ecology.wa.gov/cleanupsearch/document/67295", "same site family", O), ("tacoma3", "https://apps.ecology.wa.gov/cleanupsearch/document/134266", "same site family", O),
 ("pacific", "https://www.oregon.gov/deq/Hazards-and-Cleanup/Documents/csSedimentUpdateFS.pdf", "Pacific Carbide", O),
 ("cri1", "https://extapps.dec.ny.gov/docs/remediation_hudson_pdf/cri1.pdf", "Praxair Niagara: hydrated lime sent to 56th St and Pine Ave", O),
 ("onondaga", NY + "734076/Report.HW.734076.1989-04-01.Hydrogeologic_Assessment_Allied_WBs_Vol.1_of_2.pdf", "waste composition; 50 to 60 million cubic yards for off-site disposal option", O),
 ("bape", "https://archives.bape.gouv.qc.ca/sections/mandats/panneaux-mt-laurier/documents/PR3-2_ann8.pdf", "Quebec inventory of industrial residue deposits, 2006", O),
 ("hula", "https://www.communitystories.ca/v2/riviere-saint-maurice_river/?p=443", "Shawinigan lime to river", O),
 ("harpur", "https://www.emgs.org.uk/uploads/1/4/9/1/149143154/mg20_1_2020_048_report_waltham_harpur_hill_tufa_3.pdf", "lime-kiln tips and tufa", O),
 ("schkopau", "https://presse.sachsen-anhalt.de/wp-content/uploads/pdf/lvwa_17_04_2025_Pressemitteilung_planfeststellungsbeschluss-liegt-ab-22-april-aus-und-online-einsehbar.pdf", "closure and clean-up of the landfill, stream moved because of mercury and solvents", O),
 ("schkopau2", "https://www.cue-chemnitz.de/ (two project sheets)", "no answer", X), ("espenhain", "https://www.kuladig.de/Objektansicht/Drucken/BKM-40000334", "no answer; search text only", X),
 ("schkopau3", "https://laf.sachsen-anhalt.de/ (annual report 2024 and expose)", "no answer", X),
 ("istc", "https://pap.co.at/fileadmin/user_upload/publications/2019_ISTC_Report_Nura_Clean_Up.pdf", "Temirtau clean-up: 196,000 t from the carbide plant to landfill", O),
 ("worldbank", "https://www.worldbank.org/en/results/2012/04/30/eliminating-mercurys-invisible-threat-in-kazakhstan", "404", X),
 ("minamata", "https://toriaez-hp.jp/assets/2-9900000135/uploader/60Zcd6o9wG.pdf", "local-history list of residue pools; companion yZqDpfXHHJ.pdf also read", O),
 ("janikowo", "https://mdpi.com/2073-4441/12/2/536", "soda ponds, chloride, reclaimed parts", O),
 ("idwala", "https://www.idwala.co.za/?p=343", "Coalplex lime by-product sold until 1996", O),
 ("knox", "https://www.knoxpages.com/2023/03/30/open-source-whats-the-status-of-the-lime-sludge-removal-on-old-delaware-road/", "Mount Vernon lime sludge order", O),
 ("fhwa", "https://www.fhwa.dot.gov/publications/research/infrastructure/pavements/97148/030.cfm", "kiln dust tonnes and free lime, fresh and stockpiled", O),
 ("epa4", "https://archive.epa.gov/epawaste/nonhaz/industrial/special/web/pdf/chap-4.pdf", "cement kiln dust 1990", O),
 ("pulp", "https://archive.epa.gov/osem/stategrants/web/pdf/2005wa-ifp-final-report-appendix-f.pdf", "causticizing residues 1995", O),
 ("euroslag", "https://gmk.center/en/news/eu-recycled-92-of-steel-slag-in-2024-euroslag/", "EU slag 2024", O),
 ("slagreview", "https://www.osti.gov/pages/servlets/purl/2328604", "steel slag review; no ladle free-lime figure used", O),
 ("sweden", "https://catalog.lansstyrelsen.se/store/21/resource/2008__9", "Stockvik carbide works; no deposit tonnage", O),
 ("airco", "https://semspub.epa.gov/src/document/04/11200772", "Calvert City; nothing on lime", O), ("nyC932172", NY + "C932172/Work%20Plan.BCP.C932172.2021-10-15.IRM_Work_Plan.pdf", "nothing on lime", O),
 ("minamata2", "https://kumanichi.com/articles/1919602", "Hachiman pool after 2016 earthquake, first lines only", O), ("minamata3", "https://www.env.go.jp/content/000207154.pdf", "nothing on residue pools", O),
 ("columbia", "https://www.oregon.gov/deq/Hazards-and-Cleanup/CleanupSites/Pages/Columbia-Slough.aspx", "background", O),
 ("newark", "https://www.nj.gov/dep/passaicdocs/docs/3rd-PartyComplaintNexusPackages/3rd-PartyComplaintB-2Nexus/PraxairSite.pdf", "403", X),
 ("bladen", "https://mde.state.md.us/ (Bladen_Acetylene.pdf)", "scanned without text; not read", X),
 ("myb1963", "https://search.library.wisc.edu/digital/A2BPGHOGHZRTOT8B/text/ADNURMJSBPWS6F8O", "no answer; search text only", X),
 ("kanoon", "https://future.indiankanoon.org/doc/979609/", "host not found; search text only", X),
 ("oswiecim", "https://yadda.icm.edu.pl/ (Jaron-Kocot 2004)", "403; search text only", X), ("incheon", "", "search text only, no page opened", X), ("ifc_dcm", "", "search text only, no page opened", X),
 ("cemnet", "https://cemnet.com/News/story/155916/sludge-dispatched-to-ariyalur-plants-for-use-as-raw-material.html", "403", X),
 ("sanjoaquin", "https://lfweb.sjgov.org/EHD/0/doc/587701/", "carbide lime pond guide; page images or cookie wall", X),
 ("stantec", "https://www.stantec.com/en/projects/united-states-projects/f/cs-long-beach-former-lubricant-processing-plant", "403", X),
 ("slovenia", "https://dlib.si/ (Ruse carbide works)", "failed", X), ("shaanxi", "https://sthjt.shaanxi.gov.cn/ (2025 .doc)", "failed", X), ("xinjiang", "https://sthjt.xinjiang.gov.cn/ (2026 .docx)", "404", X),
 ("sciengine", "https://www.sciengine.com/doi/pdfView/F613FC52C70F4FF6AF85DD3741370B4D", "no article returned", X), ("ckd2009", "https://pubmed.ncbi.nlm.nih.gov/19744781/", "stub only", X),
 ("pulp2", "https://estudogeral.sib.uc.pt/ (kraft waste review)", "no answer", X), ("usgs04", "https://webarchive.library.unt.edu/ (lime yearbook 2004)", "no text returned", X), ("uba", "https://www.umweltbundesamt.de/ (large contaminated sites)", "404 on second opening", X),
 # rows added by the independent check
 ("qz2009", "https://c.chuandong.com/3427/news_25283.html", "24 March 2009: over 3 Mt dry carbide slag piled at Guizhou Crystal; 1 Mt-a-year cement project started to use it", O),
 ("qz2018", "http://news.sina.com.cn/c/2018-07-30/doc-ihhacrcc6408541.shtml", "30 July 2018: Qingzhen yards not yet fixed; completion planned August-December 2018", O),
 ("qzpark", "https://bbs.co188.com/thread-10492340-1-1.html", "forum post 2024: plant stopped 2013, buildings demolished, land redeveloped as a park; slag yards not mentioned", O),
 ("qz_mee_sep18", "https://www.mee.gov.cn/xxgk2018/xxgk/xxgk15/201809/t20180913_661859_wh.html", "ministry follow-up of September 2018: Qingzhen not mentioned", O),
 ("qz_tender", "https://e.sinochem.com/s/1429-5098-7084.html", "403; search text only: company clinker line in 2021", X),
 ("qz_baike", "https://baike.baidu.com/ (company entry)", "403", X),
 ("gy2020", "http://sthjj.guiyang.gov.cn/sthj_500528/gfyfsaq/202109/t20210914_70381250.html", "no answer; search text only: city-wide old stored industrial waste about 1,500 t in 2020", X),
 ("wuhai2023", "http://sthjj.wuhai.gov.cn/sthjj/1115793/1115732/1115737/1115778/1551930/index.html", "notice of 15 December 2023, reopened by the check", O),
 ("wuhai_gws", "http://sthjj.wuhai.gov.cn/sthjj/1115793/1115794/2379394/2025121009463035523.pdf", "December 2025 approval of another landfill of the same company (Gongwusu): class II capping; not the two slag sites", O),
 ("2:chinanews_ylt", "http://www.nx.chinanews.com.cn/sh/2025-01-04/doc-ihemkwws4597297.shtml", "Yinglite 2024 tonnage (read by the second search)", "opened"),
 # rows taken from second/sources.csv
 ('2:abnews', 'https://abnews.ru/ug/news/volgograd/2024/10/8/v-volgograde-v-federalnyj-proekt-vklyuchili-likvidacziyu-obekta-byvshego-himproma', '28 ha, cap plan (read by the second search, not reopened)', 'opened_by_second_search'),
 ('2:bgs_harpur', 'https://nora.nerc.ac.uk/id/eprint/541574/1/CR14060N.pdf', 'pH, tips, ownership (reopened by this search)', 'opened'),
 ('2:empos', 'https://www.empos.pl/oferta/skladowanie-i-wydobycie-odpadow-wapna-i-popiolu/', 'permit and extraction (reopened by this search)', 'opened'),
 ('2:enviroportal', 'https://envirozataze.enviroportal.sk/verejnostdetailBC.aspx?Id_Zataz=626&Id_Zaradenie=626', 'no carbide lime heap mentioned (read by the second search, not reopened)', 'opened_by_second_search'),
 ('2:financiarul', 'https://financiarul.ro/actualitate/laszlo-borbely-despre-bicapa-tarnaveni-o-bomba-care-ticaie/', '2.5 Mt, 25 ha (read by the second search, not reopened)', 'opened_by_second_search'),
 ('2:ifc_lukavac', 'https://disclosures.ifc.org/project-detail/ESRS/25557/sisecam-sode-lukavac', '56 ha (read by the second search, not reopened)', 'opened_by_second_search'),
 ('2:ktc356', 'https://uknowledge.uky.edu/ktc_researchreports/356', 'report abstract page (read by the second search, not reopened)', 'opened_by_second_search'),
 ('2:mee2018', 'https://www.mee.gov.cn/xxgk2018/xxgk/xxgk15/201805/t20180512_630156.html', 'entry 3, Qingzhen yards (reopened by this search)', 'opened'),
 ('2:mk_bsk', 'https://www.mk.ru/economics/2023/08/01/rekultivaciya-i-ozelenenie-bsk-soobshhila-o-novoy-zhizni-belykh-morey-v-sterlitamake.html', '60 Mt distiller liquid, 462 ha (read by the second search, not reopened)', 'opened_by_second_search'),
 ('2:mp_ippc', 'https://bip.malopolska.pl/api/files/3789526', 'IPPC list, 2025-03-31 (reopened by this search)', 'opened'),
 ('2:orf2011', 'https://kaernten.orf.at/v2/news/stories/2509433/', '360,000 t, 2011 (reopened by this search)', 'opened'),
 ('2:ria2020', 'https://ria.ru/20200211/1564532538.html', 'Dzerzhinsk capped (read by the second search, not reopened)', 'opened_by_second_search'),
 ('2:shatov2004', 'https://www.sibran.ru/upload/iblock/525/potential_utilizations_of_soda_production_wastes.pdf', 'Tables 1-2, sludge composition (reopened by this search)', 'opened'),
 ('2:smotrim', 'https://www.smotrim.ru/journal/3032085', 'about 4 Mt (reopened by this search)', 'opened'),
 ('2:srch_cnpit', 'http://ftp.kongzhi.net/news/ndetail.php?p=69343', 'Shenyang pit (read by the second search, not reopened)', 'search_summary_only_by_second_search'),
 ('2:srch_cnpond', 'https://bbs.co188.com/thread-10495790-1-1.html', 'Cangzhou road fill (search result list) (read by the second search, not reopened)', 'search_summary_only_by_second_search'),
 ('2:srch_cnyards', 'http://epaper.hljnews.cn/hljrb/20200819/484813.html', 'search on Chinese yards; Quzhou figure from a Zhejiang rectification plan (read by the second search, not reopened)', 'search_summary_only_by_second_search'),
 ('2:srch_inspect', 'https://sthjj.pds.gov.cn/contents/14302/258543.html', 'Ye county heap (read by the second search, not reopened)', 'search_summary_only_by_second_search'),
 ('2:srch_karur', 'https://indiaenvironmentportal.org.in/in-court/judgement-of-the-national-green-tribunal-regarding-dumping-of-lime-sludge-and-industrial-wastes-karur-district-tamil-nadu-20112015', 'tribunal judgement (read by the second search, not reopened)', 'search_summary_only_by_second_search'),
 ('2:srch_lukavac', 'https://voda.ba/uimages/Nihad%20Akeljic%20i%20sar.pdf', 'reclamation use (read by the second search, not reopened)', 'search_summary_only_by_second_search'),
 ('2:srch_novaky', 'https://www.minzp.sk/files/sekcia-geologie-prirodnych-zdrojov/statny-program-sanacii-sps-ez-2022-2027.pdf', 'Novaky ponds (read by the second search, not reopened)', 'search_summary_only_by_second_search'),
 ('2:srch_soda', 'https://earchive.tpu.ru/bitstream/11683/49453/1/bulletin_tpu-2018-v329-i6-09.pdf', 'Berezniki tonnage (read by the second search, not reopened)', 'search_summary_only_by_second_search'),
 ('2:srch_us_cl', 'https://edocs.deq.nc.gov/WasteManagement/ElectronicFile.aspx?dbid=0&docid=282069', 'Greensboro; Bladen (mde.maryland.gov) (read by the second search, not reopened)', 'search_summary_only_by_second_search'),
 ('2:wiki_harpur', 'https://en.wikipedia.org/wiki/Harpur_Hill_Quarry', 'no tonnage (read by the second search, not reopened)', 'opened_by_second_search'),
 # third search and its follow-ups
 ('3:bachu31', 'https://www.bachu.gov.cn/bcx/c107015/202606/b1f1cb3dca9f454294c5f9b955989276/files/%E7%BE%A4%E4%BC%97%E4%BF%A1%E8%AE%BF%E4%B8%BE%E6%8A%A5%E6%A1%88%E4%BB%B6%E8%BD%AC%E5%8A%9E%E5%92%8C%E8%BE%B9%E7%9D%A3%E8%BE%B9%E6%94%B9%E5%85%AC%E5%BC%80%E6%83%85%E5%86%B5%E4%B8%80%E8%A7%88%E8%A1%A8%EF%BC%88%E7%AC%AC31%E6%89%B9%EF%BC%89.pdf', 'PDF text: item on the Nangang carbide slag yard (180,000 t) (read by the third search, not reopened)', 'opened_by_third_search'),
 ('3:cocodala_tender', 'http://www.cocodala.gov.cn/html/1486/2025-12-08/content-95168.html', 'search text only: 70,000 m3 transfer tender; page did not answer (read by the third search, not reopened)', 'could_not_open_by_third_search'),
 ('3:xjyl27', 'https://www.xjyl.gov.cn/xjylz/c114830/202606/68123f49ea9840c98caf4e6fa6e8f7c7.shtml', 'landfill case (read by the third search, not reopened)', 'opened_by_third_search'),
 ('3:mee_sanwei', 'https://www.mee.gov.cn/xxgk2018/xxgk/xxgk15/201805/t20180513_630157.html', 'Sanwei dumping case (read by the third search, not reopened)', 'opened_by_third_search'),
 ('3:ltn2015', 'https://news.ltn.com.tw/news/focus/paper/892704', 'Mailiao lime hills, 2015-06-26 (read by the third search, not reopened)', 'opened_by_third_search'),
 ('3:cna2024', 'https://www.cna.com.tw/news/aloc/202409090323.aspx', 'Tainan dumps and removal (read by the third search, not reopened)', 'opened_by_third_search'),
 ('3:gunma', 'https://www.pref.gunma.jp/04/e0910033.html', 'Bando estate slag fill (read by the third search, not reopened)', 'opened_by_third_search'),
 ('3:takasago', 'https://www.city.takasago.lg.jp/material/files/group/33/20080108-100507.pdf', 'PDF text: 1.8 m carbide slag layer (read by the third search, not reopened)', 'opened_by_third_search'),
 ('3:lpnu2022', 'https://science.lpnu.ua/sites/default/files/journal-paper/2022/nov/29029/1.pdf', 'PDF text: volume, mass, Table 1 and 2 (read by the third search, not reopened)', 'opened_by_third_search'),
 ('3:sondakika2015', 'https://www.sondakika.com/guncel/haber-mahallede-atik-tedirginligi-6876466/', 'Tarsus quarry, 2015-01-17 (read by the third search, not reopened)', 'opened_by_third_search'),
 ('3:lyg', 'http://hbj.lyg.gov.cn/lygshbj/bdbg/content/520fe241-b5ba-468b-a8e7-ace1d26989b3.html', 'search text only; certificate error (read by the third search, not reopened)', 'could_not_open_by_third_search'),
 ('3:mee_batch3', 'https://www.mee.gov.cn/xxgk2018/xxgk/xxgk15/201805/t20180514_630159.html', 'third batch list, entry 30 (read by the third search, not reopened)', 'opened_by_third_search'),
 ('3:mee_daguan', 'https://www.mee.gov.cn/xxgk2018/xxgk/xxgk15/201807/t20180725_630391.html', 'search text only (read by the third search, not reopened)', 'search_only_by_third_search'),
 ('3:ln_batch16', 'https://www.ln.gov.cn/web/attachDir/2026/06/2026060220391041186.pdf', 'search text only (read by the third search, not reopened)', 'search_only_by_third_search'),
 ('3:dlztb2026', 'http://www.dlztb.cn/quote/202512/29798.html', 'search text only (read by the third search, not reopened)', 'search_only_by_third_search'),
 ('3:khewra', 'https://luckycore.com/wp-content/uploads/ICI-CSR-Brochure-Khewra-Complete.pdf', 'search text only; page answered 404 (read by the third search, not reopened)', 'could_not_open_by_third_search'),
 ('3:mithapur', 'https://tatachemicals.com/Asia/Products/Chemicals/Cement/Tata-Shudh', 'search text only (read by the third search, not reopened)', 'search_only_by_third_search'),
 ('3:leiyang', 'https://www.leiyang.gov.cn/xxgk/bmxxgkml/szfgzbm/shjbhj/tzgg/20250618/i3705260.html', 'search text only (read by the third search, not reopened)', 'search_only_by_third_search'),
 ('3:cnhubei_release', 'http://news.cnhubei.com/guonei/p/10356403.html', 'search text only: ministry lifts supervision of Qingzhen point; redirect loop, then no connection (read by the third search, not reopened)', 'could_not_open_by_third_search'),
 ('jl2023', 'https://news.cnpowder.com.cn/74327.html', 'Jinlu: 1.2 million m3, cover and closure plan, use promised by end 2024 (reopened)', 'opened'),
 ('jl2025', 'https://www.cciac.org.cn/html/article/2025-7/28548.html', 'Jinlu: plant opened 19 July 2025; same stock sentence as 2023; slag now sold for wastewater treatment and building materials (reopened)', 'opened'),
 ('jl_park', 'https://jinlu-resin.com/cooperation/202308/281.html', '28 works after 2019 inspection finding, temporary cover, slag sold as building material', 'opened'),
 ('3:wuhai2024', 'http://sthjj.wuhai.gov.cn/sthjj/1116061/1116063/2238300/index.html', 'Guanning landfill 119.79 x 10^4 t in 2024, ash and gangue; Gongwusu fill (reopened)', 'opened'),
 ('wuhai_b2023', 'http://sthjj.wuhai.gov.cn/sthjj/1116061/1116063/1697729/index.html', 'Guanning landfill 198.426 x 10^4 t in 2023, class I and II waste (reopened)', 'opened'),
 ('waizi63', 'https://www.waizi.org.cn/doc/58795.html', 'copy of ministry notice of 14 January 2019: 11 Guizhou points released, Qingzhen not among them (reopened)', 'opened'),
 ("k20_talk", "https://www.bafu.admin.ch/ (2018 talk on sealing Altlast K20)", "404; search text only: digging stopped after 2014, sealing concept 2016", X),
 ("weather_api", "archive-api.open-meteo.com/v1/archive", "FETCHED BY MISTAKE at 02:15 Korean time (17:15 UTC on 31 Dec): daily rain, reference evaporation and mean humidity, 2015-2024, for 46.30 N 7.93 E (Visp/Gamsenried) and 42.95 N 78.90 W (Buffalo). Ten-year averages were computed and seen once, not used; both files deleted; no figure in this note rests on it", "data download without approval; deleted"),
 ("reconcile_lime", "../replication/reconcile_lime/reconcile.py", "sibling model", O), ("expected", "../expected/expected.py", "sibling distributions", O), ("carbide_sites", "../evidence/carbide_sites/README.md", "sibling note", O), ("ash_note", "../evidence/ash/README.md", "sibling note", O),
]
write("sources.csv", [dict(key=k, url=u, what_was_read=w, date_opened="" if st == X else "2027-01-01", status=st) for k, u, w, st in SRC])
_keys = {k for k, *_ in SRC}
for _r in [s[13] for s in SITES] + [f[6] for f in FL]:
    for _x in _r.split(";"): assert _x in _keys or _x == "-", _x

# ---------------------------------------------------------------- 5. cost model for a finite heap
"""One draw = one possible truth. Gates are settled BEFORE money for spreading is spent; a refusal costs only the inquiry.
The last gate (would the lime have stayed unused anyway?) is judged true or false after the money is spent, as in expected/expected.py."""
TRI = lambda a, m, b: ("t", a, m, b); LOG = lambda med, k: ("l", med, k)
def draw(rng, d): return rng.triangular(d[1], d[3], d[2]) if d[0] == "t" else d[1] * math.exp(rng.gauss(0, math.log(d[2]) / 1.6449))
COMMON = dict(u=(LOG(1, 2), "N", "expected.py, uptake against the note's law"), eff=(TRI(.1, .3, .6), "N", "reconcile_lime mixing gain"),
    pas=(LOG(93, 2), "N", "reconcile_lime USD/ha per pass"), mv=(LOG(1, 2.5), "N+A", "factor on moving cost, cap 32.6 USD/t"), bm=(TRI(1, 3, 5), "N+A", "natural carbonation of the heap in 100 years, factor on the still-heap law"),
    level=(TRI(0, 1, 2), "A", "rent, pad and dust: 0 best input, 1 central, 2 as far again"), lean=(TRI(.12e6, .25e6, .45e6), "N+A", "staff, sampling, verification a year at a small site; note 0.195-0.386 M plus 0.65-1.5 M"),
    setup=(TRI(.1e6, .3e6, 1e6), "A", "permit, life-cycle study, cores, drainage works"), inquiry=(TRI(.05e6, .1e6, .25e6), "A", "cores, legal work and outdoor box trial, spent in every draw; agenda box trial 0.044 M"),
    price=(TRI(0, 1, 10), "A", "owner's price, USD per wet tonne"), tkm=(TRI(.1, .15, .25), "N+A", "road haul USD per t-km; note 0.10-0.25"), idle=(("p", .85), "N", "expected.py: lime would otherwise stay unused"))
def site(name, wet_t, dry, f, moist, km, rent, gates, stock, why): return dict(name=name, wet=wet_t, dry=dry, f=f, moist=moist, km=km, rent=rent, gates=gates, stock=stock, why=why)
HUM, DRY = TRI(.35, .6, .9), TRI(.12, .205, .35)
CASES = [
 site("Qingzhen yards, China", 3.1e6, .65, TRI(.3, .65, .8), HUM, TRI(1, 10, 40), 400,
      (("still there, unsealed and not promised to a user", .05), ("thin unlined spreading allowed", .15), ("not mostly carbonate", .80)), TRI(.3, .8, 1), "listed in 2018 for correction as a river risk; fix reportedly accepted [U], method and remaining slag not found"),
 site("Gamsenried, Switzerland", 1.5e6 * WET, .55, TRI(.3, .6, .85), DRY, TRI(2, 10, 40), 1000,
      (("a clean part exists and is released from the required clean-up", .05), ("thin unlined spreading allowed", .10), ("not mostly carbonate", .80)), TRI(.1, .3, .8), "clean-up required, mercury and aniline; part laid before 1941 may be clean"),
 site("Hopkins Street, Buffalo, USA", S_(96000), .55, TRI(.25, BUF_F, .85), HUM, TRI(10, 30, 80), 400,
      (("still there and released from the 2016 order", .05), ("thin unlined spreading allowed", .25), ("not mostly carbonate", .90)), TRI(.2, .8, 1), "ordered out and sold as farm lime; last file 2017"),
 site("Wuhai landfills, China", 2.9994e6, .65, TRI(.3, .65, .8), DRY, TRI(1, 5, 20), 50,
      (("found unmixed and may be dug up again", .04), ("thin unlined spreading allowed", .15), ("not mostly carbonate", .80)), TRI(.3, .8, 1), "probably under 3.2 Mt of later waste; site of the slag not settled"),
 site("typical documented heap (hypothetical)", MED, .55, TRI(.2, .55, .8), HUM, TRI(1, 10, 40), 400,
      (("still there, unsold and not under a clean-up order", .10), ("thin unlined spreading allowed", .25), ("not mostly carbonate", .75)), TRI(.3, .8, 1.1), "median tonnage of the carbide-lime deposits found"),
 site("Jinlu yard, Sichuan, China", 1.2e6 * WET, .65, TRI(.3, .65, .8), HUM, TRI(1, 10, 40), 400,
      (("released from the owner's duty and plan to use it, cover lifted", .05), ("thin unlined spreading allowed", .15), ("not mostly carbonate", .80)), TRI(.5, .9, 1.1), "covered after inspections; owner promised to use it"),
]
def run_one(s, x, A, h, n, y, best=False):
    """x: values of the unknowns. Returns lifetime (cost, net t CO2, years) with every gate passed and lime idle."""
    m = FAV if best else CEN; N = 800 * x["f"] * 13.5 * (.9 if best else .8); fuel, ov = (.03, .10) if best else (.05, .15)
    dry_t = s["wet"] * s["dry"] * x["stock"]; per_y = h * 8000 * A / y; L = dry_t / per_y
    if L < y: A = A * L / y; L = y
    L = min(L, 25.); tm = y * YR * x["moist"] * x["u"] ** 2; cap = N * h * T / y
    g = uptake(m, N, h, n, x["eff"], tm) * T / y
    base = min(1., x["bm"] * up(m, N, 10, 100 * YR * x["moist"]) / (N * 10)) * cap
    wt = wet_cake(h) * .65 / s["dry"] / y                                            # wet t/ha/y actually moved
    net = (g - base - (n + 2) / y * fuel - .05 - wt * x["km"] * 1e-4) * A              # lorry 0.1 kg CO2 per t-km [A]
    if net <= 0: net = 0.
    lv = x["level"]; crf = .075 / (1 - 1.075 ** -L)
    move = min(32.6, haul(A, .5, .8, .25) * x["mv"]) + x["km"] * x["tkm"] + x["price"]
    ha = (n - 1) / y * x["pas"] + wt * move + max(0, 40 + (s["rent"] - 40) * lv) + crf * (500 + 4500 * lv) + 13.75 + 151.25 * lv + 100 + 57.6
    cost = (ha * A + x["lean"] + crf * x["setup"]) * (1 + ov) + (0 if best else net * iso(net))
    if best and net: cost += net * puro(net)
    return cost * L, net * L, L
LIFTS, LP = (.03, .05, .10), (.4, .3, .3)                                              # thinnest workable lift, expected.py
def sample(rng, s):
    x = {k: draw(rng, v[0]) for k, v in COMMON.items() if v[0][0] != "p"}
    x["f"], x["moist"], x["stock"], x["km"] = (draw(rng, s[k]) for k in ("f", "moist", "stock", "km"))
    x["idle"] = rng.random() < .85; r = rng.random(); x["lift"] = 0 if r < .4 else 1 if r < .7 else 2
    x["go"] = all([rng.random() < p for _, p in s["gates"]]); return x
AREAS = (10, 20, 40, 80, 160, 320, 640, 1500, 3000); NY = [(2, 1), (4, 1), (6, 1), (4, 2), (6, 2), (12, 2), (12, 4), (26, 4)]
def design(s):
    """Operator picks area first, then passes and years once the thinnest workable lift is known: least expected cost, 250 draws."""
    rng = random.Random(20261231); xs = [sample(rng, s) for _ in range(250)]; best = None
    for A in AREAS:
        if s["wet"] * s["dry"] < A * 8000 * .03: continue
        c = q = 0; pick = {}
        for i, h in enumerate(LIFTS):
            opt = None
            for n, y in NY:
                r = [run_one(s, x, A, h, n, y) for x in xs]; cc = sum(a for a, _, _ in r); qq = sum(b * x["idle"] for (_, b, _), x in zip(r, xs))
                if qq and (opt is None or cc / qq < opt[0]): opt = (cc / qq, cc, qq, n, y)
            if opt: pick[i] = opt[3:]; c += LP[i] * opt[1]; q += LP[i] * opt[2]
        if len(pick) == 3 and (best is None or c / q < best[0]): best = (c / q, A, pick)
    return best[1], best[2]
def pct(v, p): return v[min(len(v) - 1, int(p * len(v)))]
def simulate(s, A, pick, n=DRAWS, force=False, fix=lambda x: None):
    """force: every gate passed (question: is it cheap if we are allowed?); idle chance and all other unknowns stay."""
    rng = random.Random(20261231); C_, Q_, per, Ls = [], [], [], []
    for _ in range(n):
        x = sample(rng, s)
        fix(x)
        if x["go"] or force:
            c, q, L = run_one(s, x, A, LIFTS[x["lift"]], *pick[x["lift"]]); q *= x["idle"]; c += x["inquiry"]; Ls.append(L)
        else: c, q = x["inquiry"], 0.
        C_.append(c); Q_.append(q); per.append(c / q if q > 0 else INF)
    per.sort(); cs, qs = math.fsum(C_), math.fsum(Q_)
    sh = lambda t: sum(v <= t for v in per) / n
    return dict(exp=cs / qs if qs else INF, p10=pct(per, .1), p50=pct(per, .5), p90=pct(per, .9), s20=sh(20), s50=sh(50), s100=sh(100), none=sum(v == INF for v in per) / n, total=qs / n, life=sum(Ls) / len(Ls) if Ls else 0)
def point(s, case):
    """deterministic cases, all gates passed and lime idle"""
    mid = lambda d: d[2] if d[0] == "t" else d[1]
    x = {k: mid(v[0]) for k, v in COMMON.items() if v[0][0] != "p"}; x.update({k: mid(s[k]) for k in ("f", "moist", "stock", "km")})
    if case == "documented": x.update(pas=66, mv=1e9)                                   # surveyed rates: moving 32.6 USD/t, pass 66 USD/ha
    if case == "favorable":
        x.update(eff=.6, pas=38, mv=.45, bm=1, level=0, price=0, tkm=.1, lean=.12e6, setup=.1e6, inquiry=.05e6)
        x.update({k: s[k][3] for k in ("f", "moist", "stock")}, km=s["km"][1])
    b = None
    for A in AREAS:
        for h in LIFTS if case == "favorable" else LIFTS[:2]:
            for n, y in NY:
                c, q, L = run_one(s, x, A, h, n, y, case == "favorable")
                if q and (b is None or (c + x["inquiry"]) / q < b[0]): b = ((c + x["inquiry"]) / q, q, L, A)
    return b
if __name__ == "__main__":
    res, led = [], []; r3 = sig
    MISS = {"Jinlu yard, Sichuan, China": "covered under an inspection plan that requires resource use; never assayed in public files; flat land nearby not shown; dust and caustic runoff damage",
            "Qingzhen yards, China": "state since 2018 unknown; never cored; flat land nearby not shown; dust and caustic runoff damage",
            "Gamsenried, Switzerland": "contaminated site under required clean-up; hydroxide never measured in public files; carbonated residue's final home; dust and caustic runoff damage",
            "Hopkins Street, Buffalo, USA": "removal ordered and lime sold as farm lime; present tonnage unknown since 2017; dust and caustic runoff damage",
            "Wuhai landfills, China": "slag buried, never cored, location not settled; dust and caustic runoff damage",
            "typical documented heap (hypothetical)": "hypothetical site; dust and caustic runoff damage"}
    INC = "inquiry; permit and setup; moving and spreading; road haul; owner's price; passes; rent; pad; staff, sampling, verification; registry fee; overhead; fuel and lorry CO2; natural carbonation"
    def add(name, variant, usd, low, mt, why, ec):
        led.append(dict(route="waste lime spread thin at an idle stock (class A)", variant=variant, evidence_class=ec, basis_year="2025", gross_cost_usd_per_t="", net_factor="", net_cost_usd_per_net_t=r3(usd), lowest_credible_usd_per_net_t=r3(low),
            durability_class="A", scale_mt_per_yr_at_that_cost=r3(mt / 1e6), items_included=INC, items_missing=MISS[name], binding_constraint=why, source_keys="reconcile_lime;expected;" + {"J": "jl2023;jl2025", "Q": "2:mee2018", "G": "gam1990;gambafu", "H": "nyRI;nyRAWP", "W": "carbide_sites", "t": "sites.csv"}[name[0]], tag="D on A"))
    for s in CASES:
        A, pick = design(s); full = simulate(s, A, pick); held = simulate(s, A, pick, 50_000, True)
        ch = math.prod(p for _, p in s["gates"]) * .85; pts = {k: point(s, k) for k in ("documented", "central", "favorable")}
        cl = s["wet"] * s["dry"] * s["f"][2] * CO2_CAOH2
        print(f"\n{s['name']}: area {A} ha, passes/years {pick}, chance everything holds {ch:.2%}, one-off ceiling {cl:,.0f} t CO2")
        for k, v in pts.items():
            print(f"  {k}: ${v[0]:.0f}, total {v[1]:,.0f} t over {v[2]:.0f} y on {v[3]} ha")
            add(s["name"], f"{s['name']}: {k if k!='favorable' else 'best defensible'}, every permission assumed", v[0], pts["favorable"][0], v[1] / v[2], "permission is assumed, not held; " + s["why"], "AI model result")
            res.append(dict(site=s["name"], case=k, usd_per_net_t=r3(v[0]), p10="", p50="", p90="", share_le_20="", share_le_50="", share_le_100="", share_no_removal="", total_net_t=r3(v[1]), years=r3(v[2]), net_t_per_year=r3(v[1] / v[2]), area_ha=v[3], chance_all_gates=""))
        for nm, r in (("expected (E20)", full), ("expected if every permission is held (not E20)", held)):
            life = r["life"] or held["life"]
            print(f"  {nm}: ${r['exp']:,.0f}, p10/50/90 {r3(r['p10'])}/{r3(r['p50'])}/{r3(r['p90'])}, <=20/50/100 {r['s20']:.3%}/{r['s50']:.3%}/{r['s100']:.3%}, none {r['none']:.1%}, total {r['total']:,.0f} t, life {life:.0f}")
            add(s["name"], f"{nm}, {s['name']}", r["exp"], r["p10"], r["total"] / life, "chance that lime is free, spreadable and uncarbonated; " + s["why"], "AI expected cost")
            res.append(dict(site=s["name"], case=nm, usd_per_net_t=r3(r["exp"]), p10=r3(r["p10"]), p50=r3(r["p50"]), p90=r3(r["p90"]), share_le_20=round(r["s20"], 5), share_le_50=round(r["s50"], 5), share_le_100=round(r["s100"], 5), share_no_removal=round(r["none"], 4), total_net_t=r3(r["total"]), years=r3(life), net_t_per_year=r3(r["total"] / life), area_ha=A, chance_all_gates=round(ch if r is full else .85, 5)))
    # size: does a bigger permitted humid heap reach 100, 50 or 20?
    print("\nhypothetical humid heap, every permission held")
    for w in (1e5, 3e5, 1e6, 3e6, 1e7):
        s = dict(CASES[4], wet=w); A, pick = design(s); r = simulate(s, A, pick, 20_000, True)
        print(f"  {w:,.0f} wet t: ${r['exp']:.0f}, p10-90 {r3(r['p10'])}-{r3(r['p90'])}, <=20/50/100 {r['s20']:.2%}/{r['s50']:.1%}/{r['s100']:.1%}, area {A}, total {r['total']:,.0f} t")
        res.append(dict(site=f"hypothetical humid heap of {w:,.0f} wet t", case="expected if every permission is held (not E20)", usd_per_net_t=r3(r["exp"]), p10=r3(r["p10"]), p50=r3(r["p50"]), p90=r3(r["p90"]), share_le_20=round(r["s20"], 5), share_le_50=round(r["s50"], 5), share_le_100=round(r["s100"], 5), share_no_removal=round(r["none"], 4), total_net_t=r3(r["total"]), years=r3(r["life"]), net_t_per_year=r3(r["total"] / r["life"]), area_ha=A, chance_all_gates=.85))
    # what would have to be true: favorable findings switched on one after another, every permission held
    print("\nheld permissions, findings added in turn")
    FIX = [("lime beside the field and free of charge", lambda x: x.update(km=0., price=0.)),
           ("also outdoor uptake in its best 45 % (box trial succeeds)", lambda x: x.update(km=0., price=0., u=U45(x["u"]))),
           ("also certain to stay unused otherwise", lambda x: x.update(km=0., price=0., u=U45(x["u"]), idle=True))]
    U45 = lambda u: math.exp(math.log(2) / 1.6449 * ND.inv_cdf(.55 + .45 * min(1 - 1e-12, ND.cdf(math.log(u) * 1.6449 / math.log(2)))))
    for s in (CASES[0], CASES[5], CASES[3], dict(CASES[4], name="hypothetical humid heap of 1,000,000 wet t", wet=1e6), dict(CASES[4], name="hypothetical humid heap of 10,000,000 wet t", wet=1e7)):
        A, pick = design(s)
        for nm, fx in FIX:
            r = simulate(s, A, pick, 20_000, True, fx)
            print(f"  {s['name']}; {nm}: ${r['exp']:.0f}, p10-90 {r3(r['p10'])}-{r3(r['p90'])}, <=20/50/100 {r['s20']:.2%}/{r['s50']:.1%}/{r['s100']:.1%}")
            res.append(dict(site=s["name"], case="what if (not E20): " + nm, usd_per_net_t=r3(r["exp"]), p10=r3(r["p10"]), p50=r3(r["p50"]), p90=r3(r["p90"]), share_le_20=round(r["s20"], 5), share_le_50=round(r["s50"], 5), share_le_100=round(r["s100"], 5), share_no_removal=round(r["none"], 4), total_net_t=r3(r["total"]), years=r3(r["life"]), net_t_per_year=r3(r["total"] / r["life"]), area_ha=A, chance_all_gates=""))
    print("\nGamsenried variants, every permission held")
    for nm, ch in (("priced as humid", dict(moist=HUM)), ("all 3 million m3 counted as lime", dict(wet=3e6 * WET))):
        s = dict(CASES[1], **ch); A, pick = design(s); r = simulate(s, A, pick, 20_000, True); e = simulate(s, A, pick)
        print(f"  {nm}: held ${r['exp']:.0f}, expected (E20) ${e['exp']:.0f}")
        res.append(dict(res[-1], site=s["name"], case="variant, permissions held (not E20): " + nm, usd_per_net_t=r3(r["exp"]), p10=r3(r["p10"]), p50=r3(r["p50"]), p90=r3(r["p90"]), share_le_20=round(r["s20"], 5), share_le_50=round(r["s50"], 5), share_le_100=round(r["s100"], 5), share_no_removal=round(r["none"], 4), total_net_t=r3(r["total"]), years=r3(r["life"]), net_t_per_year=r3(r["total"] / r["life"]), area_ha=A))
        res.append(dict(res[-1], case="variant, expected (E20): " + nm, usd_per_net_t=r3(e["exp"]), p10=r3(e["p10"]), p50=r3(e["p50"]), p90=r3(e["p90"]), share_le_20=round(e["s20"], 5), share_le_50=round(e["s50"], 5), share_le_100=round(e["s100"], 5), share_no_removal=round(e["none"], 4), total_net_t=r3(e["total"]), years=r3(r["life"]), net_t_per_year=r3(e["total"] / r["life"]), chance_all_gates=""))
    # independent check: the second model's own chances for the three best sites, all else unchanged
    print("\nsecond model's chances")
    U2 = LOG(.8, 2)   # outdoor uptake against the laboratory-based law: median 0.8, about 30 % chance of reaching it
    for i, gp, idle in ((0, (.03, .08, .80), .75), (5, (.02, .08, .80), .35), (3, (.03, .08, .75), .70)):
        s = dict(CASES[i], gates=tuple((g, p) for (g, _), p in zip(CASES[i]["gates"], gp)))
        keep_u = COMMON["u"]; COMMON["u"] = (U2,) + keep_u[1:]
        A, pick = design(s)
        def fx(x): x["idle"] = x["go_idle"] < idle
        def smp(rng, s, _f=sample):
            x = _f(rng, s)
            x["go_idle"] = rng.random(); return x
        old = sample; globals()["sample"] = smp
        r = simulate(s, A, pick, DRAWS, False, fx); h = simulate(s, A, pick, 50_000, True, fx)
        globals()["sample"] = old
        COMMON["u"] = keep_u
        ch = math.prod(gp) * idle
        for nm, q, c in (("variant: second model's chances, expected (E20)", r, ch), ("variant: second model's chances, permissions held (not E20)", h, idle)):
            life = r["life"] or h["life"]
            print(f"  {s['name']}; {nm}: ${q['exp']:,.0f}, <=100 {q['s100']:.3%}, none {q['none']:.1%}, total {q['total']:,.0f} t, chance {c:.3%}")
            res.append(dict(site=s["name"], case=nm, usd_per_net_t=r3(q["exp"]), p10=r3(q["p10"]), p50=r3(q["p50"]), p90=r3(q["p90"]), share_le_20=round(q["s20"], 5), share_le_50=round(q["s50"], 5), share_le_100=round(q["s100"], 5), share_no_removal=round(q["none"], 4), total_net_t=r3(q["total"]), years=r3(life), net_t_per_year=r3(q["total"] / life), area_ha=A, chance_all_gates=round(c, 5)))
        add(s["name"], f"expected (E20), second model's chances, {s['name']}", r["exp"], r["p10"], r["total"] / (r["life"] or h["life"]), "second model's judged chances; " + s["why"], "AI expected cost")
    for l in led:
        l["binding_constraint"] = "finite stock, one-off tonnes; " + l["binding_constraint"]
        v = l["net_cost_usd_per_net_t"]
        if isinstance(v, float) and v <= 5: l["items_missing"] = "PAPER CASE: " + l["items_missing"]
    write("results.csv", res); write("ledger.csv", led)
    # agenda chance: agenda_e20 used 0.05 (a humid idle site exists) x 0.45 (boxes succeed) = 2 %, permission not counted
    miss = .3; post = .05 * miss / (.05 * miss + .95); one = .05 * .80; st = 1 - (1 - post) * (1 - one) ** 2
    print(f"agenda: undocumented site {post:.1%} (three searches miss a real one 30 % [A]); Qingzhen {one:.0%}, Jinlu {one:.0%}; any {st:.1%}; x 0.45 boxes = {st*.45:.1%}; x 0.15 spreading allowed = {st*.45*.15:.1%}")
    print(f"one 3 cm lift on the 25,000 ha behind the $80 needs {25000*wet_cake(.03)/1e6:.1f} Mt wet lime")
