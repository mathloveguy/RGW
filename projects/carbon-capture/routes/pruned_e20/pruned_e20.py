#!/usr/bin/env python3
"""Audit of routes never priced in expectation, with a coarse expected (E20) cost for those at a real place.
Standard library, no network, deterministic (seed 20261231). AI desk model; nothing measured by us. 2025 USD per net t CO2.
Reads sibling notes' CSVs and imports ../magadi_e20/magadi_e20.py. Writes list.csv, coarse.csv, results.csv, ledger.csv.
sources.csv is by hand. ROUTES_DIR may point to the routes folder; default is the parent folder."""
import csv, importlib.util, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROUTES = os.environ.get("ROUTES_DIR") or os.path.join(HERE, "..")
sys.dont_write_bytecode = True
_s = importlib.util.spec_from_file_location("magadi_e20", os.path.join(ROUTES, "magadi_e20", "magadi_e20.py"))
MG = importlib.util.module_from_spec(_s); _s.loader.exec_module(MG)
SEED, N, NL, INF = 20261231, 200_000, 40_000, math.inf       # NL: draws for the slow lake model (coarse rows only)
CRF, FTE, EARLY, CO2 = MG.CRF, MG.FTE, MG.EARLY, 44.01e-6
fee, sig = MG.fee, MG.sig
EXP = math.log10(1 / .55)                                    # monitoring grows with tonnes^0.26 (consent_e20)

def read(rel):
    with open(os.path.join(ROUTES, rel), newline="", encoding="utf-8") as f: return list(csv.DictReader(f))
def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)
def mrv(rng, net, new_method):
    """study convention: consent_e20 monitoring (USD 0.3/0.55/1.0 M a year at 100 kt), registry fee, method development"""
    return rng.triangular(.3, 1., .55) * 1e6 * (max(net, 5000.) / 1e5) ** EXP + (rng.triangular(.3, 3., 1.) * 1e6 * CRF if new_method else 0.)

# ---------------------------------------------------------------- coarse rows built on a note's three cases
# T planned net t/y at the note's central yield; c note's central USD per planned t; cl, yl: yearly cost and yield relative to central
# (low, mode, high); p0 chance of no additional uptake; odds (granted, with conditions); dev study and permit spend, M USD;
# add: add the study's monitoring and registry because the note's figure lacks them at this size; stop: chance of a halt after building
G = [
 ("tail_lift", "Mine tailings, thinner lifts", "A", "Mount Keith nickel mine, Australia (idle since October 2024)", "mine, tailings and baseline uptake measured; gain not", 8536, 350, (.39, 1, 4.7), (.09, 1, 4.1), .35, (.25, .10), (.5, 1.5, 4), False, .15, "replication/tailings", "the mine must restart; gain never measured"),
 ("tail_till", "Mine tailings, tilled", "A", "Mount Keith nickel mine, Australia (idle since October 2024)", "as above; company test of 37 kg outdoors", 12643, 417, (.24, 1, 2.), (.10, 1, 2.3), .35, (.25, .10), (.5, 1.5, 4), False, .15, "replication/tailings", "the mine must restart; passes; gain never measured"),
 ("attarat", "Oil-shale ash, wetted and harrowed", "A", "Attarat power plant, Jordan", "plant and ash flow documented; free lime, ash handling and uptake not", 11000, 560, (.5, 1, 2.), (.23, 1, 4.5), .50, (.30, .30), (.3, 1., 3), False, .10, "redteam2/industrial", "free lime unknown; desert water"),
 ("ebase", "Electrochemical base from sea water or brine", "A", "Port Angeles, USA (pilot, 500 t/y, two-year permit)", "pilot and permit documented; running costs not", 50000, 576, (.45, 1.25, 3.), (.5, 1, 1.3), .05, (.10, .20), (2, 6, 15), False, .10, "redteam3/engineered", "membranes, power, acid"),
 ("tower", "Retired cooling tower as air contactor", "A", "20 German coal stations priced by a published study", "stations and modeled cost documented; no plant", 115000, 678, (.75, 1.05, 2.), (.5, 1, 1.05), .10, (.35, .25), (3, 10, 25), False, .05, "redteam3/engineered", "kiln and energy; tower saves only 9-12 %"),
 ("rock", "Crushed basalt on cropland", "A", "Illinois trial field, USA (four yearly doses)", "trial measured loss of 16 +/- 6 % of calcium and magnesium; others found nothing", 1e6, 417, (.5, 1, 1.6), (.05, 1, 1.75), .30, (.80, .10), (.5, 2, 5), False, .05, "replication/croprock", "share weathered; several trials show none (tonnes not discounted: about double if they are)"),
 ("csg", "Coal-seam-gas brine piped to the sea", "A", "Queensland gas fields, Australia", "about 5 Mt of salt documented; 40 % soda assumed", 18800, 1030, (.6, 1, 2.), (.5, 1, 1.5), .10, (.03, .07), (1, 4, 12), True, .10, "challenge", "400 km of pipe for a small flow, priced with the Magadi note's pipe rule"),
 ("baie", "Chrysotile tailings into sea water", "A", "Baie Verte asbestos tailings, Canada", "tailings exist; 10 % brucite was assumed; measured useful capacity of similar tailings 8 kg/t", 8000, 750, (.4, 1, 2.5), (.5, 1, 7.5), .20, (.003, .007), (1, 4, 10), True, .30, "challenge", "asbestos to sea: consent near zero"),
 ("canal", "Basalt fines at an irrigation canal head", "A", "Deccan canals, India (region, no canal named)", "rock and canals exist; nothing measured", 50000, 300, (.45, 1, 2.2), (.15, 1, 3.3), .30, (.10, .20), (.5, 2, 5), True, .10, "challenge", "6 % reacts in ten years; silting"),
 ("sludge", "Lime-softening sludge to the river", "A", "Des Moines water works, USA", "sludge tonnage [U]; hard river water", 2500, 240, (.5, 1, 2.), (.1, 1, 2.5), .60, (.10, .20), (.2, .7, 2), True, .05, "challenge", "river probably already saturated; tiny"),
 ("van", "Lake Van drained to the Tigris", "A", "Lake Van, Turkey", "lake chemistry and water balance documented", 1e6, 310, (.6, 1, 2.5), (.3, 1, 1.2), .40, (.0003, .0007), (5, 20, 60), False, .20, "challenge", "salts the Tigris headwater; consent near zero"),
 ("oman", "Pumped hyperalkaline groundwater to ponds", "A", "Oman springs and wells", "spring chemistry measured; wells not costed on site", 20000, 441, (.5, 1.2, 3.), (.4, 1, 1.6), .15, (.30, .30), (.5, 2, 5), True, .05, "hybrids", "44-110 g CO2 per m3 pumped"),
 ("yeongam", "Red mud hauled and spread", "A", "KC alumina works, Yeongam, Korea", "about 200 kt/y of residue documented", 2400, 250, (.55, 1, 1.6), (.2, 1, 1.5), .15, (.15, .30), (.2, .7, 2), True, .05, "korea", "2,400 t/y at most carries all monitoring"),
 ("heap", "Steel slag tilled during ageing", "A", "Korean slag yards (Gwangyang, Pohang, Dangjin)", "slag tonnage and ageing rule documented; uptake gain not", 7000, 291, (.5, 1, 2.), (.1, 1, 2.5), .30, (.35, .30), (.2, .7, 2), True, .05, "korea", "small yearly gain; monitoring on few tonnes"),
 ("biooil", "Bio-oil down deep wells (Charm)", "A by the note; storage proof as for slurry", "Charm Industrial, USA (operating)", "contract of USD 52.9 M for 112,003 t; cost not published", 16000, 473, (.8, 1.2, 3.), (.5, .95, 1.05), .03, (.85, .05), (.5, 1, 3), False, .05, "bio", "anchored on a price, not a cost: processing plant"),
 ("crew", "Limestone in sewage-works tanks (CREW)", "A; CO2 from sewage microbes, not ambient air", "sewage works under contract, USA", "contract price USD 448; cost not published", 12000, 448, (.8, 1.2, 3.), (.4, .9, 1.), .10, (.70, .10), (.5, 1, 3), False, .05, "waters", "anchored on a price, not a cost"),
 ("serapium", "Desert trees on treated sewage, kept dry", "B; A not shown", "Serapium plantation, Egypt (200 ha)", "plantation documented; burial not", 5000, 110, (.5, 1, 2.), (.5, 1, 1.2), .10, (.30, .30), (.2, .7, 2), True, .05, "coverage_e20", "5,000 t/y carries all monitoring; central cost assumed at 2.5 times the bound"),
 ("bush", "Encroaching bush cut and kept dry", "B", "Namibia (bush documented, burial not)", "chip price [U]; no burial", 50000, 130, (.6, 1, 2.), (.2, 1, 1.4), .20, (.40, .30), (.3, 1, 3), True, .05, "coverage_e20", "harvest price; carbon lost with the living bush; central assumed at twice the bound"),
 ("sargassum", "Floating Sargassum sunk", "B (assumed)", "tropical Atlantic belt (no licensed site)", "seaweed documented; sinking trials only", 50000, 210, (.4, 1, 2.5), (.2, 1, 1.6), .30, (.05, .10), (1, 3, 8), False, .10, "redteam", "cost per wet tonne; sea-dumping law"),
 ("manure", "Manure slurry down an existing well", "unproven", "Hutchinson wells, Kansas (mixed feed)", "operating site; manure share not", 30000, 130, (.6, 1, 2.5), (.4, 1, 1.3), .25, (.40, .20), (.3, 1, 3), False, .10, "sweep_e20", "dilute feed; the slurry note's real site is USD 840"),
]
# lines the note's figure lacks (the kind added to the two flagged rows): t mud handled a year, kg CO2 own fuel per t, USD/t spreading, crew M USD
LACKING = {"yeongam": (200e3, (1, 6, 3), (1, 4, 2), (.1, .6, .3))}          # note figure is load and haul only [A]
def generic(row):
    key = row[0]
    _, _, _, _, _, T, c, cl, yl, p0, _, _, add, stop, _, _ = row
    def f(rng):
        L, y = rng.triangular(cl[0], cl[2], cl[1]), rng.triangular(yl[0], yl[2], yl[1])
        if rng.random() < p0: y = 0.
        life = 1 - (.2 + .8 * rng.random()) if rng.random() < stop else 1.
        net = T * y * life
        cost = c * T * L * (.3 + .7 * life); extra = .25 * cost            # 30 % of yearly cost is capital and still paid [A]
        if key in LACKING:
            A, fuel, spread, crew = LACKING[key]
            net -= A * rng.triangular(fuel[0], fuel[1], fuel[2]) / 1000 * life
            cost += (A * rng.triangular(spread[0], spread[1], spread[2]) + rng.triangular(crew[0], crew[1], crew[2]) * 1e6) * life
        if add: cost += mrv(rng, max(net, 0.) if key in LACKING else T * y, True) * life + (fee(net) if net > 0 else 0.)
        return cost, net, cost + extra
    return f

# ---------------------------------------------------------------- calibration: the same coarse method where a full estimate exists
# key, route, place, inputs used, full estimate USD/net t, then as in G
CAL = [
 ("cal_magadi_note", "Soda brine piped to the sea", "Lake Magadi (inputs as before the full estimate)", "soda_lakes: 30 floor, 54 low pipe price, 102 high", 559,
  1e6, 54, (.56, 1, 1.9), (.5, 1, 1.3), .05, (.03, .07), (8, 20, 50), False, .15, "evidence/soda_lakes", "the note's figure lacks lift, treatment, payments, overrun"),
 ("cal_rosignano_note", "Alkaline wastewater left un-neutralized", "Rosignano (inputs as before the full estimate)", "effluent rebuild: 15-24 kt/y at 27-87, 400 t possible", 605,
  19500, 50, (.54, 1, 1.74), (.02, 1, 1.2), .05, (.02, .10), (.5, 2, 5), False, .10, "replication/effluent", "the note assumes consent and a large acid flow"),
 ("cal_magadi_cost", "Soda brine piped to the sea", "Lake Magadi (machinery only: full model's cost with consent)", "470 with consent certain", 559,
  78000 / .10, 470, (.8, 1, 1.2), (.9, 1, 1.1), .05, (.03, .07), (8, 20, 50), False, .15, "magadi_e20", "tests only the permission and halt machinery"),
 ("cal_rosignano_cost", "Alkaline wastewater left un-neutralized", "Rosignano (machinery only: full model's cost for sites that proceed)", "476 where consent is given", 605,
  4100, 476, (.8, 1, 1.2), (.9, 1, 1.1), .05, (.02, .10), (.5, 2, 5), False, .10, "consent_e20", "tests only the permission and halt machinery"),
]

# ---------------------------------------------------------------- physical models for the routes looked at more fully
def slag(A=182e3, runaway=.15, zero=.10):
    """Ground slag in one Dangjin-size cooling-water outfall. Lines from replication/reconcile_slag (cooling-water variant)."""
    def f(rng):
        t = rng.triangular                                                  # A: t slag/y, 182,000 at +250 umol/kg [N]
        per = t(0, 12, 5) + t(3.5, 14, 5.6) + t(2, 13, 7.5) + t(.5, 4, 1.5) # slag price, grinding, load and haul, other handling [N/A]
        share = t(.15, 1., .65); real = t(.5, .8, .70)                      # dissolved (bottle tests only); uptake per equivalent [N]
        u = rng.random(); good = 0. if u < zero else .5 if u < zero + runaway else 1.  # no effect / runaway carbonate [A]
        gross = .297 * share * (real / .70) * .90 * good
        net1 = gross - t(.02, .06, .039)                                    # 193 gross, 154 net in the note: baseline and own emissions [N]
        life = 1 - (.2 + .8 * rng.random()) if rng.random() < .20 else 1.   # coal units are being closed
        net = A * net1 * life
        cap = t(3, 12, 5) * 1e6 * t(.9, 2., 1.2) * 1.12 * (A / 182e3) ** .6
        crew = t(.3, 1., .5) * 1e6 + t(1, 4, 2) * FTE
        m = mrv(rng, max(net, 0.), True) * 1.5                              # metals and pH sampling
        k = cap * (CRF * 1.1 + .04 * life); o = (1 + t(.1, .3, .2)) * life
        cost = A * per * life + k + (crew + m) * o + (fee(net) if net > 0 else 0.)
        return cost, net, cost + .25 * k + .5 * m * o
    return f
def ash(passes):
    """Estonian oil-shale ash. Lines from replication/ash: USD 4.47 per t of ash central (9 passes), 1.82 best. Gain 5/15/54 kg/t."""
    def f(rng):
        t = rng.triangular; A = t(.45, .65, .50) * 1e6
        gain = 0. if rng.random() < .40 else t(5, 54, 15) * (passes / 9) ** .5     # laboratory gain or its extrapolation; never seen in the field
        ha = A / 1650                                                              # 0.15 m layer, 303 ha for 0.5 Mt [N]
        till = ha * passes * t(100, 600, 250)
        rest = A * t(.6, 5.5, 2.6)                                                 # water, dust, land, capital, overhead [N]
        life = 1 - (.2 + .8 * rng.random()) if rng.random() < .35 else 1.          # oil-shale power ends, 2030-35
        net = A * (gain * .93 - t(1., 3., 1.8)) / 1000 * life
        m = mrv(rng, max(net, 0.), True) * 1.2 * life; w = till + rest * (.25 + .75 * life)
        cost = w + m + (fee(net) if net > 0 else 0.)
        return cost, net, cost + .15 * w + .5 * m
    return f
def magnesia(feed, kind=False):
    """By-product magnesia dosed into the Tufts Cove outfall, Halifax. feed: t/y, operator's choice."""
    def f(rng):
        t = rng.triangular
        price = t(150, 350, 250) if kind else t(200, 800, 400)                                            # delivered [A]; vendor index for Mg(OH)2 USD 490-796/t [N, sweep]
        eq = 49.6e3 * t(.75, .95, .88) * t(.80, 1., .95)                    # eq per t, purity, dissolved
        u = rng.random(); good = 0. if u < .05 else .5 if u < .15 else 1.   # as in magadi_e20, a little kinder: a registry has verified tonnes
        up = eq * CO2 * t(.83, .89, .86) * t(.55, .94, .80) * good
        life = 1 - (.2 + .8 * rng.random()) if rng.random() < .15 else 1.   # fossil station whose flow may stop
        net = feed * (up * t(.80, .95, .88) - (t(.02, .2, .08) if kind else t(.05, .6, .15))) * life       # registry discount; emissions of feed and freight
        cap = t(1, 8, 3) * 1e6 * (feed / 1e4) ** .6 * t(.9, 2., 1.2)
        crew = t(1, 4, 2) * 1e6 * (feed / 1e4) ** .5
        m = mrv(rng, max(net, 0.), False) * 1.5; o = (1 + t(.1, .3, .2)) * life
        cost = feed * price * life + cap * (CRF * 1.1 + .04 * life) + (crew + m) * o + (fee(net) if net > 0 else 0.)
        return cost, net, cost + .5 * m * o
    return f
def river(lime, kind=False):
    """Ground limestone dosed into acidified rivers, above existing liming. lime: t/y over the programme."""
    def f(rng):
        t = rng.triangular
        if kind: y = t(.10, .25, .17)                                      # what the contract price would need, not evidence
        elif rng.random() < .5: y = t(.02, .12, .052)                         # 76.69 credits for 1,480 t of extra stone, Kvina 2025 [S, D]
        else: y = .4397 * t(.85, .97, .92) * t(.3, .9, .55) * t(.3, .95, .7) * t(.7, .98, .9) * .68 * t(.7, .95, .85) - t(.01, .06, .025)
        net = lime * y
        stone = lime * (t(20, 50, 30) if kind else t(30, 90, 50))                                        # ground, hauled [N: redteam_e20 uses 50; A spread]
        dos = lime / 5000 * (t(100, 300, 200) * 1e3 * (CRF + .04) + t(20, 60, 40) * 1e3)
        m = mrv(rng, max(net, 0.), False); o = 1 + t(.1, .25, .15)
        cost = (stone + dos + t(.5, 2.5, 1.2) * 1e6 * (lime / 2e4) ** .5 + m) * o + (fee(net) if net > 0 else 0.)
        return cost, net, cost + .5 * m * o
    return f
def canal(A):
    """Basalt fines at a canal head, lines the challenge note left out. A: t of rock a year."""
    def f(rng):
        t = rng.triangular; good = 0. if rng.random() < .30 else 1.         # no extra uptake found in several field trials of rock [N, croprock]
        up = 300 * t(.01, .20, .06) * t(.6, .95, .80) * good                # kg/t; 6 % in ten years [N]; losses in soil, river and sea [N, croprock 0.69-0.86]
        net = A * (up - t(3, 12, 6)) / 1000                                 # fuel for loading and 20-100 km of haul
        rock = A * (t(2, 10, 5) + t(.3, 3, 1))                              # free fines loaded and hauled; desilting the canals
        crew = t(.3, 1.5, .6) * 1e6 * (A / 1e6) ** .5; m = mrv(rng, max(net, 0.), True) * 1.5
        cost = (rock + crew + m) * (1 + t(.1, .2, .12)) + (fee(net) if net > 0 else 0.)
        return cost, net, cost + .1 * rock + .5 * m
    return f
def heap(ha):
    """Steel slag turned during ageing at Korean works. The korea note found only ageing piles, no old heap, so the yard area is small."""
    def f(rng):
        t = rng.triangular; good = 0. if rng.random() < .30 else 1.
        net = ha * (t(1, 30, 10) * good - t(.3, 2., .8))                    # t/ha/y: about 6 t/ha goes into a fresh surface in three months [N, korea]
        till = ha * t(12, 52, 26) * t(50, 230, 120); site = t(.1, .5, .2) * 1e6
        m = mrv(rng, max(net, 0.), True)
        cost = (till + site + m) * (1 + t(.1, .3, .2)) + (fee(net) if net > 0 else 0.)
        return cost, net, cost + .5 * m
    return f

P = [  # key, route, class, place, documented, designs, odds sets (granted, with conditions), desk+dev, link, driver
 ("slag", "Ground slag in cooling water", "A", "Dangjin coal station and steelworks, Korea", "mill slag tonnage documented; outfall flow computed from an unverified station capacity; idle slag, outfall yield and consent not",
  [("182,000 t slag/y (+250 umol/kg)", slag()), ("91,000 t (half dose)", slag(91e3, .08)), ("364,000 t (double dose: above the pH limit, not available)", slag(364e3, .40)), ("182,000 t, 30 % chance of no uptake as for the canals (sensitivity: not available as a choice)", slag(zero=.30))], {"central": (.01, .06), "unfavourable": (.003, .02), "favourable": (.03, .15)}, (.5, 2, 5), "replication/reconcile_slag", "consent; share that dissolves in an outfall (never measured); slag already in use"),
 ("ash", "Oil-shale ash worked in place", "A", "Auvere and Eesti ash fields, Narva, Estonia", "ash flow, free lime, fields and baseline documented; field gain not",
  [("9 passes a year", ash(9)), ("6 passes", ash(6)), ("3 passes", ash(3))], {"central": (.30, .30), "unfavourable": (.10, .20), "favourable": (.50, .30)}, (.3, 1, 3), "replication/ash", "whether working the ash adds uptake in the field; plants closing 2030-35"),
 ("magnesia", "Bought magnesia in a cooling-water outfall", "A", "Tufts Cove power station, Halifax, Canada (operating pilot)", "625.6 net t verified for 2024; two-year trial approvals; cost not published",
  [("10,000 t feed/y", magnesia(1e4)), ("5,000 t", magnesia(5e3)), ("2,000 t", magnesia(2e3)), ("20,000 t, cheap low-carbon feed (sensitivity: not available, not an expected case)", magnesia(2e4, True))], {"central": (.25, .30), "unfavourable": (.10, .20), "favourable": (.55, .25)}, (.5, 1.5, 4), "waters", "price of magnesia; staff on few tonnes; lasting permit"),
 ("river", "Ground limestone dosed into acidified rivers", "A", "Kvina (Norway) and Nova Scotia rivers (operating)", "76.69 net t verified for 1,480 t of extra stone, 2025; cost not published",
  [("50,000 t stone/y", river(5e4)), ("20,000 t", river(2e4)), ("5,000 t", river(5e3)), ("50,000 t, three times the Kvina yield and cheap stone (sensitivity: not available, not an expected case)", river(5e4, True))], {"central": (.60, .25), "unfavourable": (.40, .25), "favourable": (.80, .15)}, (.3, 1, 3), "replication/riverfines", "few net tonnes per tonne of stone"),
]
Q = [  # rows flagged by the coarse pass and worked out again with the lines their notes left out (results.csv only)
 ("canal", "Basalt fines at an irrigation canal head", "A", "Deccan canals, India (region, no canal named)", "", [("3 Mt rock/y", canal(3e6)), ("1 Mt", canal(1e6)), ("0.3 Mt", canal(3e5))],
  {"central": (.10, .20), "unfavourable": (.03, .10), "favourable": (.30, .30)}, (.5, 2, 5), "challenge", "share of rock that reacts; own fuel takes a third of it"),
 ("heap", "Steel slag tilled during ageing", "A", "Korean slag yards (Gwangyang, Pohang, Dangjin)", "", [("100 ha of yards", heap(100)), ("30 ha", heap(30))],
  {"central": (.35, .30), "unfavourable": (.15, .25), "favourable": (.60, .25)}, (.2, .7, 2), "korea", "small yard area carries all monitoring"),
]
def simulate(f, n, desk, dev, odds, seed=SEED):
    """ratio of expectations by odds set (exact mixing over states), and the spread at the first set"""
    rng = random.Random(seed); s = [0.] * 5; per = []; first = next(iter(odds.values()))
    for _ in range(n):
        d, v, e, u = rng.triangular(*desk), rng.triangular(*dev), rng.random() < EARLY, rng.random()
        a, x, b = f(rng); y = x
        a += (d + v) * 1e6 * CRF; b += (d + v) * 1e6 * CRF; no = (d + (0. if e else v)) * 1e6 * CRF
        for i, z in enumerate((a, x, b, y, no)): s[i] += z
        c, t = (a, x) if u < first[0] else (b, y) if u < sum(first) else (no, 0.)
        per.append(c / t if t > 0 else INF)
    s = [z / n for z in s]; per.sort(); out = {}
    for k, (pf, pp) in odds.items():
        t = pf * s[1] + pp * s[3]; c = pf * s[0] + pp * s[2] + (1 - pf - pp) * s[4]
        out[k] = (c / t if t > 0 else INF, t)
    le = lambda z: sum(1 for p in per if p <= z) / n
    return out, [le(20), le(50), le(100)], [per[int(q * (n - 1))] for q in (.1, .5, .9)], sum(1 for p in per if p == INF) / n, (s[0] / s[1] if s[1] > 0 else INF)
DESK = (.1, .5, .2)                                                         # low, high, mode M USD

# ---------------------------------------------------------------- other soda lakes, run through the Magadi note's own model
LK = {  # overrides of its inputs; documented strength, distance and protection from evidence/soda_lakes/lakes.csv
 "Lake Natron, Tanzania": (dict(target=1e6, r=(.54, .61, .66), alk=(1.6, 2.1, 2.45), km=(500, 568, 680), res=(5, 20, 60), water=(.02, .08, .25), dev=(8, 20, 50)), (.003, .007), "flamingo breeding site, two projects stopped; brine half as strong as Magadi's"),
 "Searles Lake brine, USA": (dict(target=3e5, r=(.55, .62, .67), alk=(.7, .9, 1.1), km=(240, 282, 340), res=(3, 10, 30), water=(0, .02, .1), dev=(8, 20, 50), treatcost=(.5, 1., 3.)), (.01, .04), "290 mg/L arsenic; brine owned by a mining company"),
 "Lake Abhe, Djibouti": (dict(target=1e5, r=(.60, .65, .70), alk=(.2, .4, .58), km=(100, 118, 150), lift=(50, 200, 500), res=(1, 4, 12), water=(0, .01, .05), dev=(4, 10, 25)), (.03, .07), "weak brine (the strength used is an upper bound); treatment per tonne"),
 "Texcoco brine, Mexico": (dict(target=1e5, r=(.58, .64, .68), alk=(.7, 1., 1.3), km=(280, 325, 400), res=(1, 5, 15), water=(0, .02, .1), dev=(4, 10, 25)), (.02, .06), "small flow over 325 km; drained urban lake, now a reserve"),
 "Mono Lake, USA": (dict(target=1e5, r=(.60, .65, .70), alk=(.28, .33, .38), km=(240, 286, 340), res=(1, 5, 15), water=(0, .01, .05), dev=(8, 20, 50)), (.0005, .0015), "lake level protected by order; weak brine; arsenic"),
}

# ---------------------------------------------------------------- the list
PRICED = {  # prune.csv rows that a later note, or the first simulation itself, has priced in expectation
 "Lime heaps tilled": ("331", "expected"), "Forest slash piles": ("85", "expected"), "Ocean iron": ("140", "expected"), "Buried wood": ("157", "expected"), "Field biochar": ("150", "expected"),
 "Hydroxide and kiln machine": ("916 first plant; 289 mature paper", "machines_e20"), "Solid-amine machine": ("2,420 first plant; 460 mature paper", "machines_e20"),
 "Soda brine to the sea (Magadi; central is the low pipe price)": ("about 560 (420-590)", "magadi_e20"),
 "Waste-lime film, no levers": ("244 with every lever", "expected")}
PL = {"Ground slag in cooling water": "slag", "Oil-shale ash, Estonia": "ash", "Oil-shale ash, Attarat": "attarat", "Mine tailings, thin lifts": "tail_lift", "Mine tailings, tilled": "tail_till",
      "Crushed rock on cropland": "rock", "River limestone fines (middle of 470-810)": "river", "Electro-base from desalination": "ebase", "Cooling-tower retrofit": "tower", "Floating Sargassum sunk": "sargassum"}
NOTE = {  # prune.csv says only "redteam3" for these
 "Oil-shale ash, Attarat": "redteam2/industrial", "Crushed concrete": "redteam2/industrial", "Electro-base from desalination": "redteam3/engineered", "CO2 stripped from seawater": "redteam3/engineered",
 "Cooling-tower retrofit": "redteam3/engineered", "Mangroves, alkalinity export": "redteam2/natural", "Salt marsh, alkalinity export": "redteam2/saltmarsh"}
NOPLACE = {"Slag on a tidal shore": "no shore named (the Korea screen names only its west coast)", "Red mud farming": "no unfarmed site found", "Gypsum on red mud": "no site offers additional tonnes", "Crushed concrete": "no site named",
           "Humidity-swing resin": "no site", "Lime looping": "no site", "Magnesia looping": "no site", "CO2 stripped from seawater": "no plant named", "Mangroves, alkalinity export": "no site", "Salt marsh, alkalinity export": "no site",
           "Ocean phosphate": "no licensed site", "Ocean urea": "no licensed site"}
# rows of INDEX.md's table, or named attempts in the notes, that are not in prune.csv: route, class, place key or reason, central, best, link, why
X = [
 ("Steel slag heaps tilled", "A", "heap", "about 220; 291 in Korea", "24", "inplace", "best case above 20"),
 ("Mine tailings, enzyme or microbes", "-", "Mount Keith; gain never shown in the field, so no tonnes", "none shown", "33", "replication/tailings", "best case above 20"),
 ("Magnesia or lime looping, electric kiln", "A", "no site", "740", "197", "replication/looping", "best case above 20"),
 ("Bought magnesia in a cooling-water outfall", "A", "magnesia", "272 (price, not cost)", "272 (price)", "waters", "listed only as a price"),
 ("Bio-oil down deep wells", "A by the note", "biooil", "473 (price, not cost)", "473 (price)", "bio", "listed only as a price"),
 ("Limestone in sewage-works tanks", "A; not ambient air", "crew", "448 (price, not cost)", "under 100 (buyer's hope)", "waters", "listed only as a price"),
 ("Coal-seam-gas brine piped to the sea", "A", "csg", "146, breaking lines only", "146", "challenge", "best case above 20"),
 ("Chrysotile tailings into sea water", "A", "baie", "16; 193 at measured capacity", "16", "challenge", "screened for the USD 5 test and dropped"),
 ("Basaltic reservoir silt sluiced to fields", "A", "Blue Nile; the note calls the removal not measurable, so no tonne can be counted", "19, breaking lines only", "19", "challenge", "screened for the USD 5 test and dropped"),
 ("Lime-softening sludge to the river", "A", "sludge", "79, monitoring only", "79", "challenge", "best case above 20"),
 ("Basalt fines at a canal head", "A", "canal", "86", "86", "challenge", "best case above 20"),
 ("Acid soil reflooded", "-", "East Trinity, Australia; an avoided release, not removal", "over 100", "over 100", "challenge", "not removal"),
 ("Lake Van drained to the Tigris", "A", "van", "310", "3.9 if the river has no value", "challenge", "ruled out as harmful and unsustainable"),
 ("Soda brine, Lake Natron", "A", "lake:Lake Natron, Tanzania", "51, floor only", "51", "evidence/soda_lakes", "floor above 20"),
 ("Soda brine, Searles Lake", "A", "lake:Searles Lake brine, USA", "74, floor only", "74", "evidence/soda_lakes", "floor above 20"),
 ("Soda brine, Lake Abhe", "A", "lake:Lake Abhe, Djibouti", "61, floor only", "61", "evidence/soda_lakes", "floor above 20"),
 ("Soda brine, Texcoco", "A", "lake:Texcoco brine, Mexico", "75, floor only", "75", "evidence/soda_lakes", "floor above 20"),
 ("Soda brine, Mono Lake", "A", "lake:Mono Lake, USA", "201, floor only", "201", "evidence/soda_lakes", "floor above 20"),
 ("Soda brine, 15 other lakes", "A", "real lakes: two hold under 0.002 Mt in all, one is drained, the rest have floors of 96 or more", "26-10,600, floors", "26", "evidence/soda_lakes", "floor above 20"),
 ("Pumped hyperalkaline groundwater", "A", "oman", "441 (120-1,620)", "120", "hybrids", "best case above 20"),
 ("Sea-water wells in peridotite", "A", "no site", "381-2,472", "381", "hybrids", "best case above 20"),
 ("Air blown through geothermal reinjection water", "A", "no suitable plant known", "17-165 if an unshown uptake holds", "17", "hybrids", "uptake not shown"),
 ("Solution-mined soda to the sea", "A", "no site", "233-499", "233", "hybrids", "best case above 20"),
 ("Red mud hauled and spread", "A", "yeongam", "137-400, haul only", "137", "korea", "best case above 20"),
 ("Kiln dusts tilled", "A", "no site", "243-443", "45", "inplace", "best case above 20"),
 ("Kimberlite or chrysotile tailings tilled", "A", "no site", "1,919", "379", "inplace", "best case above 20"),
 ("Ocean liming with new kilns", "A", "no site", "99-219", "99", "waters", "best case above 20"),
 ("Oxalate-forming iroko trees", "unproven", "no site", "220,000", "19,000", "redteam2/natural", "best case above 20"),
 ("Buried straw, lined dry cell", "B", "no site; the desert version is priced", "158", "not given", "replication/biomass", "no best case built"),
 ("Farmed seaweed or microalgae, buried", "B", "no site", "480-661", "181", "coverage", "best case above 20"),
]
COV_PL = {"U03": "serapium", "U10": "bush"}
COV_PRICED = {"U01": 126, "U04": 160, "U06": 82.2, "U07": 122, "U08": 331}
SWE_PL = {"4": "manure"}
SWE_PRICED = {"1": "118", "2": "142", "3": "1,120 (slurry_e20)", "7": "118"}

REGION = ("canal", "sargassum")                                              # a region, not a named or documented site
FIRST = [("Fresh waste lime in thin lifts", "A", "109 humid; 162 dry (paper cases)", "expected"), ("Lime slurry in shallow pools", "A", "154 / 332 (paper)", "expected"),
         ("Recirculated leachate", "A", "280", "expected"), ("Microbes in farm soil", "A", "1,030", "expected"), ("Alkaline effluent no longer neutralized", "A", "605 at Rosignano", "consent_e20")]
def main():
    place, coarse, fuller, led, cost = {}, [], [], [], {}
    def ledrow(route, variant, e, p10, cls, t, miss, drv, link):
        if e <= 100: miss = "PAPER CASE: " + miss
        led.append([route, variant, "AI model on desk inputs; judged chances", 2025, "", "", sig(e), sig(p10) if p10 < INF else "", cls, f"{t / 1e6:.3g}",
                    "route's own lines; studies and permits, also when refused; failure; monitoring; registry", miss, drv, link, "D on A, N"])
    base = {"A": 605, "B": 85}
    def add(key, route, cls, where, doc, e, le, q, no, held, t, pf, pp, p0, link, drv, n):
        k = cls[0]; bar = base.get(k, 85); flag = "FLAG" if e < bar else ""
        cost[key] = (e, cls, where, route, t); place[key] = where
        coarse.append([key, route, cls, where, doc, sig(e), sig(le[0], 2), sig(le[1], 2), sig(le[2], 2), sig(q[0]), sig(no), sig(held), sig(t), pf, pp, p0, flag, bar, drv,
                       "cost, yield and size: the note; capital 7.5 %, monitoring, registry, early refusals: study conventions; permission, failure, halt and spreads: my judgment", f"../{link}/README.md", n])
        ledrow(route, f"expected (E20), coarse: {where}", e, q[0], cls, t, "site survey; quotations; measured yield; permission odds are judged", drv, link)
    for g in G:
        out, le, q, no, held = simulate(generic(g), N, DESK, (g[11][0], g[11][2], g[11][1]), {"central": g[10]})
        add(g[0], g[1], g[2], g[3], g[4], out["central"][0], le, q, no, held, out["central"][1], *g[10], g[9], g[14], g[15], N)
    full, fdes = {}, {}
    for key, route, cls, where, doc, designs, odds, dev, link, drv in P + Q:
        best = None
        for i, (name, f) in enumerate(designs):
            r = simulate(f, N if i == 0 else NL, DESK, (dev[0], dev[2], dev[1]), odds)
            for o in odds: fuller.append([key, route, where, name, o, *odds[o], sig(r[0][o][0]), sig(r[0][o][1]), *([sig(x, 2) for x in r[1]] + [sig(x) for x in r[2]] + [sig(r[3])] if o == "central" else [""] * 7), sig(r[4])])
            if "not available" not in name and (best is None or r[0]["central"][0] < best[1][0]["central"][0]): best = (name, r)
        assert best[0] == designs[0][0], (key, best[0])                     # the first design listed is the cheapest, and gets the full draws
        name, r = best; e, t = r[0]["central"]; fdes[key] = name
        full[key] = e
        if (key, route, cls, where, doc, designs, odds, dev, link, drv) not in Q: add(key, route, cls, where, doc, e, r[1], r[2], r[3], r[4], t, *odds["central"], "in model", link, drv, N)
        for o in odds: ledrow(route, f"expected (E20) {where}, {name}, {o} odds", r[0][o][0], r[2][0] if o == "central" else INF, cls, r[0][o][1], "site survey; quotations; measured outfall or field yield; permission odds are judged", drv, link)
    for lake, (ov, (pf, pp), drv) in LK.items():
        MG.D[lake] = ov; X0 = MG.draws(lake, NL); qf = MG.flow(lake); m = MG.means(X0, qf); e, t = MG.mix(m, pf, pp)
        c, b = MG.case(X0, qf, pf, pp); per = sorted(a / y if y > 0 else INF for a, y in zip(c, b)); le = [sum(1 for p in per if p <= z) / NL for z in (20, 50, 100)]
        add("lake:" + lake, "Soda brine piped to the sea", "A", lake, "chemistry and distance documented; no project", e if t > 0 else INF, le, [per[int(.1 * (NL - 1))]], sum(1 for p in per if p == INF) / NL,
            m[0][0] / m[0][1], t, pf, pp, .05, "evidence/soda_lakes", drv, NL)
    def order(r): k = r[2][0]; return ({"A": 0, "B": 1}.get(k, 2), 0 if r[5] != "no removal" else 1, float(r[5]) if r[5] != "no removal" else 0)
    coarse.sort(key=order)
    for z in coarse: z.insert(6, sig(full[z[0]]) if z[0] in full else "")
    for key, route, where, doc, est, T, c, cl, yl, p0, odds, dev, add_, stop, link, what in CAL:
        g = (key, route, "A", where, doc, T, c, cl, yl, p0, odds, dev, add_, stop, link, what)
        out, le, q, no, held = simulate(generic(g), N, DESK, (dev[0], dev[2], dev[1]), {"central": odds})
        e, t = out["central"]
        coarse.append([key, route, "calibration", where, doc, sig(e), est, sig(le[0], 2), sig(le[1], 2), sig(le[2], 2), sig(q[0]), sig(no), sig(held), sig(t), *odds, p0, "CALIBRATION", "", what,
                       "coarse method on a place whose full estimate is known; coarse / full = " + sig(e / est, 2), f"../{link}/README.md", N])
    # figure kind, and what each figure would be if it erred as the screen-fed calibration rows did (stress range, not an estimate)
    ratio = sorted(float(z[5]) / float(z[6]) for z in coarse if z[0].endswith("_note"))
    stress = lambda v: [sig(float(v) / ratio[1], 2), sig(float(v) / ratio[0], 2)]
    FULLER = ("slag", "ash", "magnesia", "river")
    for z in coarse:
        cal = z[0].startswith("cal_")
        kind = "calibration" if cal else "fuller: cost lines, not independently built; no host payments" if z[0] in FULLER else "coarse only"
        z += [kind, *(["", ""] if cal else stress(z[5]))]
    for z in fuller:
        z += stress(z[7]) if z[0] in FULLER and z[4] == "central" and "sensitivity" not in z[3] else ["", ""]
    write("coarse.csv", ["key", "route", "class", "place", "what_is_documented", "expected_usd_per_net_t", "fuller_estimate_usd_per_net_t", "share_le_20", "share_le_50", "share_le_100", "p10", "share_no_removal", "cost_if_granted_usd_per_net_t", "expected_net_t_per_y",
                         "chance_granted", "chance_with_conditions", "chance_no_uptake", "flag", "flag_below_usd", "driver", "whose_inputs", "note", "draws", "figure_kind", "stress_low_if_screen_like", "stress_high_if_screen_like"], coarse)
    write("results.csv", ["key", "route", "place", "design", "odds", "chance_granted", "chance_with_conditions", "expected_usd_per_net_t", "expected_net_t_per_y", "share_le_20", "share_le_50", "share_le_100", "p10", "median", "p90", "share_no_removal", "cost_if_granted_usd_per_net_t", "stress_low_if_screen_like", "stress_high_if_screen_like"], fuller)
    write("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), led)

    L = []
    def row(src, route, cls, key, central, best, link, why, priced="", plink=""):
        real = key in place and key not in REGION; where = place.get(key, key)
        st = "priced since or elsewhere" if priced else "coarse here" if real else "not priced"
        L.append([src, route, cls, "real place" if real else ("see note" if priced else "region only" if key in REGION else "no usable place"), where, central, best, f"../{link}/README.md", why, "yes" if priced else "no", priced, f"../{plink}/README.md" if plink else "",
                  st, sig(cost[key][0]) if key in place else "", sig(full[key]) if key in full else ""])
    for p in read("expected/prune.csv"):
        r = p["route"]; pr = PRICED.get(r)
        why = "priced in the first simulation" if p["verdict"] == "simulated" else "pruned: best case above USD 20"
        row("expected/prune.csv", r, p["durability"], PL.get(r) or NOPLACE.get(r, "priced: see link"), p["central"], p["best"], NOTE.get(r, p["note"]), why, pr[0] if pr else "", pr[1] if pr else "")
    for r, cls, key, cen, best, link, why in X: row("INDEX.md or its notes", r, cls, key, cen, best, link, why)
    for s in read("sweep_e20/candidates.csv"):
        pr = SWE_PRICED.get(s["id"]); nr = s["verdict"].startswith("NOT")
        row("sweep_e20", s["candidate"], s["class"], SWE_PL.get(s["id"], "no site documented with a cost"), s["rough_central_usd_per_net_t"], "not given", "sweep_e20", "not removal" if nr else "screened: " + s["verdict"][7:], pr or "", ("slurry_e20" if s["id"] == "3" else "sweep_e20") if pr else "")
    for s in read("coverage_e20/candidates.csv"):
        pr = COV_PRICED.get(s["id"])
        row("coverage_e20", s["cell"], s["class"], COV_PL.get(s["id"], "no site documented"), "not given", s["lowest_defensible_usd_per_net_t"], "coverage_e20", "bound only", str(pr) if pr else "", "coverage_e20" if pr else "")
    for r, cls, e, link in FIRST: row("expected (first simulation)", r, cls, "see link", "", "", "expected", "priced in the first simulation", e, link)
    write("list.csv", ["source", "route", "class", "place_status", "place_or_reason", "central", "best", "note", "why_not_priced_in_expectation", "priced_by_another_note", "expected_there", "priced_link", "status_after_this_note", "coarse_expected_here", "fuller_estimate_here"], L)
    st = lambda f: sum(1 for x in L if f(x))
    print("rows", len(L), "| priced elsewhere", st(lambda x: x[9] == "yes"), "| never", st(lambda x: x[9] == "no"), "| of these at a real place", st(lambda x: x[9] == "no" and x[3] == "real place"))
    for s in ("expected/prune.csv", "INDEX.md or its notes", "sweep_e20", "coverage_e20"): print(" ", s, st(lambda x: x[0] == s), st(lambda x: x[0] == s and x[9] == "no"))
    for r in coarse: print(r[0][:26].ljust(27), r[2][:3], r[5].rjust(8), "fuller", r[6], "le20/50/100", *r[7:10], "| none", r[11], "| granted", r[12], "| t/y", r[13], r[17])
    print()
    for r in fuller: print(r[0], r[3], r[4], r[7], r[8], r[9:16], r[16])
if __name__ == "__main__": main()
