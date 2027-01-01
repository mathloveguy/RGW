#!/usr/bin/env python3
"""Red team on the 3 % verdict. Desk model, standard library only, deterministic. Every figure is provisional until checked.
Imports the mineral note's own functions and the checked figures of other notes; run from its folder beside the other notes."""
import csv, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROUTES = os.environ.get("RGW_ROUTES", os.path.dirname(HERE))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ROUTES, "mineral_t3"))
import mineral_t3 as M
SEED, N = 20261231, 200000
rows = []
def s3(x): return "" if x is None else (f"{x:.3g}" if abs(x) < 1000 else f"{float(f'{x:.3g}'):.0f}")
def add(attack, case, place, c0, c0_basis, floor, works, exp, tpy, extra_t, verdict, note):
    r = lambda v: "" if v is None else s3(100 * v / c0)
    p = lambda v: "" if v is None else ("yes" if v <= .03 * c0 and extra_t != 0 else "no")   # check: no extra tonnes, no pass
    rows.append([attack, case, place, s3(c0), c0_basis, s3(.03 * c0), s3(floor), s3(works), s3(exp), r(floor), r(works), r(exp),
                 s3(tpy), s3(extra_t), p(works), p(exp), verdict, note])
def cell(path, **kw):
    for r in csv.DictReader(open(os.path.join(ROUTES, path))):
        if all(r[k] == v for k, v in kw.items()): return r
    raise SystemExit(f"row not found {path} {kw}")
def km(a, b):
    la, lo, lb, lp = map(math.radians, (*a, *b))
    return 6371 * 2 * math.asin(math.sqrt(math.sin((lb-la)/2)**2 + math.cos(la)*math.cos(lb)*math.sin((lp-lo)/2)**2))

# ---------- 4/1. Mount Keith: the machine there ----------
with open(os.path.join(ROUTES, "desert_t3/c0_tree.csv")) as fh:
    tree = {r[2]: float(r[3]) for r in csv.reader(fh) if r[0] == "australia"}
C607 = tree["TOTAL (C0 as designed)"]
building = tree["capital"] + tree["upkeep, labour, tax, chemicals"]
MK, MOOMBA, DONGARA = (-27.213, 120.552), (-28.11, 140.20), (-29.25, 114.93)   # mine [S]; others recalled [U]
d_moomba, d_dongara = km(MK, MOOMBA), km(MK, DONGARA)
CRF30 = 0.075 / (1 - 1.075 ** -30)
def pipe(kms, mt, usd_inch_km=50000, inch=8):    # small line: 8 inch, $50,000 per inch-km, 2 % upkeep [A]
    return kms * usd_inch_km * inch * (CRF30 + .02) / (mt * 1e6)
haul_mid = pipe(1.1 * d_dongara, 0.5)
haul_lo, haul_hi = 0.5 * haul_mid, 175.0 - 35.1  # low: nearer, untested basin [A]; high: the baseline note's 361-mile charge
c_same, c_mid, c_hi = C607, C607 + haul_mid, C607 + haul_mid + .25 * building   # remote building +25 % [A]
tl, tn, _ = M.tail(**M.T_FLOOR); wl, wn, _ = M.tail(**M.T_WORKS)
tf, tw, te = sum(tl.values()) / tn, sum(wl.values()) / wn, M.expected(M.tail_draw, 1)
c_low = tree["TOTAL, every input at low end"] + haul_mid      # check: the machine model's own low end, same pipe
for c0, b in ((415, "CARRY: present practice there (common table, mount_keith_tailings; study model)"), (350, "low end of the carried figure"), (c_low, "machine AT Mount Keith at its own low end, same pipe"), (C607, "machine, store assumed at hand (the common table)"),
              (c_mid, "machine AT Mount Keith, CO2 piped to the coast basin"), (c_hi, "same, building 25 % dearer at a remote mine [A]")):
    add("1, 4", "turned tailings as in mineral_t3", "Mount Keith, Western Australia", c0, b, tf, tw, te, wn, wn, "carried figure; no pass" if c0 == 415 else "context only; no pass", "needs the idle mine to restart (expected $135-141 then)")

r9 = random.Random(SEED + 9); cc = xx = 0.0              # mine restarts one time in four, as in mineral_t3
for _ in range(N):
    c, x = M.tail_draw(r9) if r9.random() < .25 else (0.5e6, 0.0)
    cc += c; xx += x
add("1, 4", "turned tailings, mine restarts one time in four", "Mount Keith, Western Australia", c_mid, "machine AT Mount Keith", tf, tw, cc / xx, wn, wn, "closer; no pass", "")
add("4", "basalt fines on farmland, as in mineral_t3", "Brazil", 604, "machine, Bahia (the rule used for Oman rock and the Quebec heap)", 18.2, 150, 218, None, None, "closer; no pass", "summary: 36 and 52 % of its own modeled cost")

# ---------- 5. "Mature" is given to machines but not to field work ----------
DOUBL, LR = 4, 0.10
f = (1 - LR) ** DOUBL
mw = (tw - 4) * f + 4; me = (te - 4 * 1.0) * f + 4
add("5", f"turned tailings, mature ({DOUBL} doublings at 10 %, uptake unchanged)", "Mount Keith, Western Australia", c_mid, "machine AT Mount Keith", tf, mw, me, wn, wn, "sensitivity only, not a study figure; no pass",
    f"{DOUBL} doublings means about {wn*2**DOUBL/1e6:.2g} Mt a year at about {2**DOUBL} such mines; only one is named")
# ---------- symmetric failure counting ----------
ASYM = 916 / 617
add("4, 5", "mature turned tailings, today's cost also counting failures (x1.48)", "Mount Keith, Western Australia", c_hi * ASYM, "remote machine, EXPECTED first plant", tf, mw, me, wn, wn, "WITHDRAWN: a stack of favorable ends, not a design",
    "multiplies learning, a judged pipe, dearer building and a baseline rule the study does not use")
for nm, place, w, e, c0 in (("best combined machine", "Ector County, Texas", 146, 203, 617), ("wet nets", "Hellisheidi, Iceland", 212, 351, 919), ("heated tower", "Hellisheidi, Iceland", 236, 333, 919)):
    add("4, 5", nm + ", today's cost also counting failures", place, c0 * ASYM, "as designed x 1.48", None, w, e, None, None, "closer; no pass", "expected against expected")

# ---------- 5. charging the wait ----------
nw = cell("rock_sea_t3/no_waiting.csv", place="Norway", design="fine rock spread thin on an open shelf", maturity="mature")
add("5", "fine rock in the sea, wait not charged", "Stad coast, Norway", 799, "common table", 9.22, float(nw["works"]), float(nw["expected"]), 570000, 570000, "closer; no pass; research only", "tank rate would undo it")
pw = sum(M.rock({k: v / M.W[1] for k, v in M.P_WORKS[0].items()}, *M.P_WORKS[1:]).values())
bw = sum(M.rock({k: v * M.W[1] for k, v in M.B_WORKS[0].items()}, *M.B_WORKS[1:]).values())
add("5", "peridotite on land, wait not charged", "Hajar, Oman", 573, "common table", 27.2, pw, None, None, None, "no pass", "the note charges it")
add("5", "basalt on farmland, wait CHARGED on the design only", "Sao Paulo, Brazil", 420, "own route, wait NOT charged", None, bw, None, None, None, "withdrawn: not like for like", "420 carries no wait charge either")
add("5", "basalt on farmland, wait CHARGED on both sides", "Sao Paulo, Brazil", 840, "replication/croprock central with the wait charged", None, bw, None, None, None, "no pass", "ratio falls when both sides are charged")

# ---------- 2. removal that already happens; only paperwork is paid ----------
pf = (0.2e6 + 62 * M.HA) / (M.PASSIVE * .95) + 1; pw2 = (0.5e6 + 62 * M.HA) / (M.PASSIVE * .85) + 4
pe = (0.8e6 + 100 * M.HA) / (M.PASSIVE * .7) + 8
add("2", "tailings already taking up CO2, measured only", "Mount Keith, Western Australia", c_mid, "machine AT Mount Keith", pf, pw2, pe, M.PASSIVE, 0, "VOID: nothing extra", "happens anyway; 39,800 t a year while fresh tailings were laid")
bt = 2.0e6
add("2", "tailings already taking up CO2, measured only", "Mount Keith, Western Australia", 415, "carried: present practice there", pf, pw2, pe, M.PASSIVE, 0, "VOID: nothing extra", "above 3 % even so")
add("2", "rock dust farmers already buy, measured only", "Brazil", 420, "carried: own route", 5.3, 17, 25 / .7, bt * .12, 0, "VOID: nothing extra", "above 3 % even so")
add("2", "rock dust farmers already buy, measured only", "Brazil", 604, "machine, Bahia", 5.3, 17, 25 / .7, bt * .12, 0, "VOID: nothing extra", "about 2 Mt a year sold [U]; 0.12 t per t assumed; class A only if it reaches the sea")

# ---------- 3. road swap ----------
EA = 79000.0; slow = math.exp(-EA / 8.314 * (1 / 283.15 - 1 / 298.15))      # 10 C against 25 C, recalled [U]
def dissolved(years, rough, top, field=0.4): return M.taken_up(years * slow * field, rough, top) / 0.55
# field: share of the rate law reached. 1.0 floor, 0.4 if it works (as rock_sea_t3), 0.08 what sea-bed tanks showed [N]
HOLD = 0.85 * 1.15 * 0.90 * 0.85 * 0.90          # olivine share x t/t x other acids x new minerals x river and sea
def yld(ground, years, rough, top, field=0.4): return ground * dissolved(years, rough, top, field) * HOLD
KM, TPK = 2959.0, 60.0                           # district unsealed km [U]; t gravel per km a year [A] (Timaru about 80 [U])
ROCK = KM * TPK * 0.7
def road(extra, haul, ovh, y, mon, fee): 
    net = ROCK * y - ROCK * 50 * 0.1 / 1000
    return (ROCK * (extra + haul) * (1 + ovh) + mon) / net + fee, net
y_f, y_w = yld(.7, 30, 10, 40, 1.0), yld(.4, 30, 10, 75)
y_first, y_tank = yld(.4, 30, 10, 75, 1.0), yld(.4, 30, 10, 75, 0.08)
rf, nf = road(0, 3, .05, y_f, .2e6, 1); rw, nr = road(2, 7.5, .10, y_w, .3e6, 4)
def road_draw(r, w=1.0):
    t = lambda a, m, b: r.triangular(a, b, m)
    if r.random() < .35: return .3e6, 0.0        # council, dust, nickel or fibre concern refuses [A]
    y = t(.3, 1, 1.8) * y_w
    ann = ROCK * w * (t(0, 2, 12) + t(4, 7.5, 12)) * (1 + t(.05, .1, .2)) + t(.2e6, .3e6, .6e6)
    if r.random() < .40: return .2 * ann + .5e6, 0.0     # no extra uptake shown [A]
    net = ROCK * y - ROCK * .005
    return 15 * (ann + 4 * net), 15 * net
re_ = M.expected(road_draw, 77)
W15 = M.W[1]                                     # check: the wait charge mineral_t3 puts on peridotite
re15 = M.expected(lambda r: road_draw(r, W15), 77)
rw15 = road(2 * W15, 7.5 * W15, .10, y_w, .3e6, 4)[0]; rf15 = road(0, 3 * M.W[0], .05, y_f, .2e6, 1)[0]
add("3", "crushed dunite instead of ordinary gravel on unsealed roads", "Southland, New Zealand", 689, "borrowed from Patagonia [A]", rf, rw, re_, nr, nr, "wait not charged: not the carried figure", f"t CO2 per t rock: {y_w:.3f} if it works, {y_f:.3f} floor")
add("3", "same, wait charged as for rock on land", "Southland, New Zealand", 689, "borrowed from Patagonia [A]", rf15, rw15, re15, nr, nr, "carried for this idea; paper; no pass", "measurement of uptake on a road not demonstrated")
rt = road(2 * W15, 7.5 * W15, .10, y_tank, .3e6, 4)[0]; rold = road(2, 7.5, .10, y_first, .3e6, 4)[0]
add("3", "same, at the speed seen in sea-bed tanks", "Southland, New Zealand", 689, "borrowed from Patagonia [A]", None, rt, None, None, None, "no pass", "")
add("3", "same, FIRST VERSION at the full rate law (withdrawn)", "Southland, New Zealand", 689, "borrowed from Patagonia [A]", None, rold, None, None, None, "withdrawn", "kept as the record of the change")

# ---------- 1. very dear places ----------
def remote(loc, gas, power, chain): return building * loc + gas + power + 24.7 + chain + 3.5
isl = remote(1.4, 165, 80, 60); arc = remote(2.0, 320, 140, 250)
bl = {k: v * 1.5 for k, v in M.B_WORKS[0].items()}; ie_w = sum(M.rock(bl, .12, 17, .10).values()); ie_f = sum(M.rock({k: v * 1.3 for k, v in M.B_FLOOR[0].items()}, .22, 5.3, .05).values())
add("1", "basalt fines on cane fields", "Reunion island", isl, "machine, all lines judged [A]", ie_f, ie_w, ie_w * 218 / 150, 22000 * 40 * .12, 22000 * 40 * .12, "no pass", "labour and haul are dear there too")
ld = dict(M.T_WORKS); ld.update(pass_usd=50.0, gain_till=5.0, gain_lift=6000.0, passes=7, mrv=.8e6)
al, an, _ = M.tail(**ld)
add("1", "turned tailings at an Arctic mine (diesel power, no road)", "no named mine with a brucite grade; paper", arc, "machine, all lines judged [A]", tf * 2, sum(al.values()) / an, None, an, an, "no pass", "cold cuts uptake about threefold, sites cost twice")
rows_need = [[n, s3(v), s3(v / .03)] for n, v in (("turned tailings, if it works", tw), ("turned tailings, expected", te), ("mature turned tailings, expected", me), ("rock in the sea, mature, expected", 113), ("combined machine, Texas, mature, expected", 203), ("heated tower, Iceland, mature, expected", 333))]

# ---------- 1/4. East Mesa: dearest machine place in the common table, no design examined there ----------
def sit(design):
    for r in csv.DictReader(open(os.path.join(ROUTES, "target3/situations.csv"))):
        if r["situation"] == "permian" and r["best_design"].startswith(design): return r
    raise SystemExit("no design " + design)
PH = sit("PH"); EM_KM = 361 * 1.609; GAS_CA = 15.0      # dearer California gas [A]
big, small = pipe(EM_KM, 5.0, inch=24), pipe(EM_KM, 0.5)
mw_, me_ = float(PH["works_mature"]) + big + GAS_CA, float(PH["expected_mature"]) + 1.2 * big + GAS_CA
fw_, fe_ = float(PH["works_first"]) + small + GAS_CA, float(PH["expected_first"]) + 1.6 * small + 1.6 * GAS_CA
em_rule = 617 + small + GAS_CA + .15 * (368 + 132)       # STRATOS copy there, California building +15 % [A]
for c0, b in ((1470, "common table: 100,000 t a year plant, trucked or small pipe"), (em_rule, "red team's own construction (the baseline note lists no such plant there)")):
    add("1, 4", "5 Mt hydroxide complex, 361-mile shared pipe, MATURE", "East Mesa, California", c0, b, None, mw_, me_, 5e6, 5e6, "context only: not a design; no pass", "moves the checked Texas design; water, permits and land not examined")
    add("1, 4", "same, FIRST plant", "East Mesa, California", c0, b, None, fw_, fe_, 5e5, 5e5, "no pass", "")
add("4", "three-invention machine over tailings", "Mount Keith, Western Australia", c_mid, "machine AT Mount Keith", 13.9, 234, 304, None, None, "closer; no pass", "invent_t3 figures")

# ---------- context: fermentation where a machine is dear ----------
add("5", "fermentation CO2 underground (not air capture)", "Lucas do Rio Verde, Brazil", 604, "machine, Bahia", 54.2, None, 63.6, 283000, 283000, "context; no pass", "the study's own expected figure, from routes/ledger.csv")

# ---------- 6. inputs that move a ratio most ----------
inp = []
def move(name, now, fav, why, c0, a, b): inp.append([name, now, fav, why, s3(a), s3(b), s3(100 * a / c0), s3(100 * b / c0)])
for p in (10.0, 5.0):
    d = dict(M.T_WORKS); d["pass_usd"] = p; l, n, _ = M.tail(**d)
    move("tailings: price of one pass", "$25/ha", f"${p:g}/ha", "judged; no operator quoted it", 415, tw, sum(l.values()) / n)
d = dict(M.T_WORKS); d.update(gain_till=28.0); l, n, _ = M.tail(**d)
move("tailings: extra uptake from turning", "15 t/ha a year", "28 t/ha a year", "a company's 83-day test in 37 kg cells", 415, tw, sum(l.values()) / n)
d.update(pass_usd=5.0); l, n, _ = M.tail(**d); move("tailings: both", "as above", "28 t/ha and $5", "", 415, tw, sum(l.values()) / n)
a, b = 101.0, float(nw["works"]); move("sea rock: wait charged", "yes", "no", "a convention, not evidence", 799, a, b)
net_cap = float(778); lines = {r[2]: float(r[3]) for r in csv.reader(open(os.path.join(ROUTES, "spec_t3/cost_tree.csv"))) if r[0] == "C" and r[1] == "if it works"}
caps = sum(lines[k] for k in ("wet net, m2", "basins, pumps, pipe", "heat exchangers, m2", "release vessels, vacuum, controls", "compressor to 25 bar"))
move("wet nets: installed plant", "$778 per yearly t", "half", "judged; no supplier price", 919, sum(lines.values()), sum(lines.values()) - caps / 2)
a = sum(lines.values())
p9 = cell("spec_t3/sensitivity.csv", **{list(csv.DictReader(open(os.path.join(ROUTES, "spec_t3/sensitivity.csv"))).fieldnames)[1]: "permeability 1.0e-08 m2"})
v = list(p9.values()); move("Quebec heap: air permeability", "3e-10 m2", "1e-8 m2 (33 times)", "inferred; no measurement found", 1010, 332, float(v[2]))

def w(name, head, data):
    with open(os.path.join(HERE, name), "w", newline="") as fh:
        c = csv.writer(fh, lineterminator="\n"); c.writerow(head); c.writerows(data)
H = ["attack", "case", "place", "current_cost_usd_per_net_t", "current_cost_basis", "target_usd_per_net_t", "floor", "if_it_works", "expected", "ratio_floor_pct", "ratio_works_pct", "ratio_expected_pct", "t_per_yr", "additional_t_per_yr", "meets_if_it_works", "meets_expected", "verdict", "note"]
w("attacks.csv", H, rows); w("inputs_that_matter.csv", ["input", "used", "favorable", "evidence", "usd_before", "usd_after", "pct_before", "pct_after"], inp)
w("needed_current_cost.csv", ["design", "usd_per_net_t", "current_cost_needed_for_3_pct"], rows_need)
w("details.csv", ["quantity", "value"], [["Mount Keith to Moomba, km", s3(d_moomba)], ["Mount Keith to Dongara (north Perth Basin), km", s3(d_dongara)], ["pipeline, $/t at 0.5 Mt", s3(haul_mid)], ["pipeline low", s3(haul_lo)], ["pipeline high, the 361-mile figure net of the 35 already charged", s3(haul_hi)],
  ["current cost range at Mount Keith, low", s3(C607 + haul_lo)], ["current cost range, high", s3(c_hi - haul_mid + haul_hi)], ["learning factor", s3(f)], ["road rock, t/y", s3(ROCK)], ["road floor net t/y", s3(nf)], ["share dissolved in 30 years, 0-75 um", s3(dissolved(30, 10, 75))], ["slowing 25 to 10 C", s3(slow)],
  ["first plant expected over as designed", s3(ASYM)], ["inland Australia storage chain in the common table", s3(tree["compression, transport, storage"])], ["current cost at Mount Keith with the Kalgoorlie index 1.55 on all building", s3(C607 + haul_mid + .55 * building)], ["East Mesa, hydroxide copy there (red team construction, not a baseline rule)", s3(em_rule)], ["pipe 361 miles at 5 Mt, $/t", s3(big)], ["Oman storage chain in the common table", "35.1"]])
L = ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor", "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class", "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint", "source_keys", "tag"]
led = []
for name, x in (("current cost (T3)", 689), ("floor (T3)", rf15), ("if it works (T3)", rw15), ("expected (E20)", re15)):
    led.append(["dunite as road gravel", f"{name}: Southland, New Zealand", "AI model, red team, provisional", 2025, "", "", s3(x), s3(rf15), "A (bicarbonate, if it reaches the sea)", "" if "cost" in name else s3((nf if "floor" in name else nr) / 1e6), "price difference; extra haul; monitoring; overhead; wait charged", "PAPER CASE: no quotation, no council asked, dust and fibre risk unpriced", "share ground fine and dissolved at 10 C", "figurenz;trnews;mineral_t3", "D on A, U"])
w("ledger.csv", L, led)
for r in rows: print(r[1][:60], "|", r[2][:22], "| C0", r[3], "| F/W/E", r[6:9], "|", r[9:12], "|", r[12:14], r[16])
for r in inp: print(r)
for r in rows_need: print(r)
print(open(os.path.join(HERE, "details.csv")).read())
