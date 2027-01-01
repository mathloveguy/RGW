"""Burying already-gathered woody residue: three designs, expected cost (E20).
Standard library only, deterministic. Writes results.csv, lines.csv, variants.csv, inputs.csv, ledger.csv, bridge.csv."""
import csv, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
N, SEED = 200000, 20261231
CO2_PER_BDT = 0.5 * 44 / 12            # half the dry mass is carbon [A, as the slash model]
CH4_GWP = 27.9                          # [N]
DISC, LIFE_MON, CAMPAIGN = 0.03, 100, 10
CH4_AIR_MAX = .25   # checker: was .10; inventory rules count a partly aired (semi-aerobic) landfill at half the airless methane, a quarter of lost carbon [U]
def annuity(r, n): return (1 - (1 + r) ** -n) / r
CRF10 = 1 / annuity(0.075, CAMPAIGN)
PV_MON = annuity(DISC, LIFE_MON)        # 31.6 years' worth

def sig(x, n=3):
    if x is None or x == math.inf: return "no removal"
    if x == 0: return 0
    v = round(x, n - 1 - int(math.floor(math.log10(abs(x)))))
    return int(v) if abs(v) >= 100 else v

# ---- inputs: (low, mode, high) triangles; tag and basis
T = {
 "common": {
  "loss_ok":   ((.01, .05, .14), "S+A", "carbon lost in 100 y if the pit holds: excavated landfill wood 0.7-9%, Puro default 8.8%, lab softwood branches 0-9.5%; top allows slash needles"),
  "loss_wet":  ((.08, .14, .29), "S+A", "carbon lost if water gets in and the pit stays airless: top is the highest loss in optimised laboratory landfills (hardwood 29%)"),
  "loss_air":  ((.20, .50, .70), "A", "carbon lost if air gets in (cover breach, digging); mostly as CO2"),
  "ox":        ((0, .10, .36), "S+A", "share of methane oxidised in the cover; 36% is a landfill mean quoted by Puro"),
  "dens":      ((.15, .22, .30), "A", "dry tonnes of wood per m3 placed"),
  "depth":     ((4, 6, 10), "D+A", "waste depth m; Mast MT1 chamber is about 4 m"),
  "cover":     ((1.5, 2.0, 2.5), "A", "compacted clay and soil cover, m"),
  "dig":       ((3, 5, 10), "A", "dig and put back, USD per m3 of pit"),
  "capx":      ((3, 6, 12), "A", "extra to place and compact the cover, USD per m3"),
  "place":     ((3, 6, 12), "A", "spread and compact the wood, USD per dry t"),
  "land_m2":   ((.5, 2, 6), "A", "land or lost use, USD per m2 taken (1.5 x pit area)"),
  "fuel":      ((.02, .05, .08), "N", "project fuel, t CO2e per dry t"),
  "mon":       ((8000, 20000, 50000), "A", "monitoring and site care per pit per year, 100 years: gas survey, walk-over, report"),
  "setup":     ((60000, 150000, 400000), "A", "site study, permit, design, easement, project validation, per pit"),
  "audit":     ((8000, 20000, 40000), "A", "yearly verification audit per pit while filling"),
  "fee":       ((1.02, 6, 6), "N", "registry fee USD per net t"),
  "repair":    ((.5, 1.5, 4), "A", "repair and liability fund USD per net t"),
  "ohead":     ((.05, .10, .20), "A", "overhead and insurance on handling and earthworks"),
  "sunk":      ((50000, 100000, 250000), "A", "spent before a refusal"),
  "liner":     ((8, 15, 30), "A", "extra per dry t if the permit demands a liner and drainage"),
 },
 "forest": {
  "haul":      ((12, 24, 45), "D+A", "load at pile and haul to a central pit, USD per dry t, 20,000 t pit (published loader and truck rates give 16 at 10 km round trip)"),
  "base_left": ((.02, .03, .10), "N+A", "carbon that would have stayed anyway (char; slow unburned piles)"),
 },
 "county": {
  "haul":      ((0, 3, 10), "A", "move from where the wood already arrives to the cell, USD per dry t"),
  "base_left": ((.02, .05, .15), "N+A", "carbon that would have stayed (mulch, compost)"),
  "moist":     ((.20, .35, .45), "A", "water share of received weight"),
  "regas":     ((0, .5, 1.0), "A", "if the wood is burned for energy today: share of that energy replaced by gas"),
 },
 "orchard": {
  "haul":      ((12, 22, 40), "D+A", "load and haul to a clay site, USD per dry t, 20,000 t pit"),
  "grind":     ((12, 20, 35), "U", "grinding at the orchard, USD per dry t (600-1,000 USD an acre at about 30 t)"),
  "base_left": ((.04, .073, .15), "S+A", "carbon kept in soil by whole-orchard recycling (CDFA factor 7.3%)"),
  "loss_ok":   ((.03, .09, .20), "S+A", "hardwood: lab branches lost 17-29%, excavated hardwood up to 18% at 46 y"),
 },
}
P = {  # chances, all judgment [A]
 "forest":  dict(refuse=.40, fail=.15, liner=.25, burned=.85, energy=0.0),
 "county":  dict(refuse=.25, fail=.10, liner=.35, burned=1.0, energy=.50),
 "orchard": dict(refuse=.30, fail=.15, liner=.25, burned=1.0, energy=0.0),
}
NAMES = {"forest": "Western national-forest machine piles, central clay pit",
         "county": "Kootenai County, Idaho: wood-only cell at the county landfill",
         "orchard": "San Joaquin Valley orchard removals, central clay pit"}
SUPPLY = {"forest": 1151046 * .5,   # [S] 11 forests, modeled; half assumed reachable [A]
          "county": 13654,          # [S] 2024, wet tonnes
          "orchard": 26000 * 30 * .907 * .5}   # [U] acres x [S] dry short tons/acre; half assumed [A]
AVOID = {"forest": (7.3, "pile burning, 98 USD an acre over 13.5 dry t [S]"),
         "county": (26, "grinding or contractor fee, about 17 USD a wet t in 2008 to 50-70 USD (neighbouring county) [U]"),
         "orchard": (22, "grinding and spreading no longer paid [U]")}
SCALES = (5000, 20000, 50000, 150000)

def draws(place, n=N):
    rng = random.Random(SEED); tab = dict(T["common"]); tab.update(T[place])
    keys = list(tab); out = []
    for _ in range(n):
        d = {k: rng.triangular(tab[k][0][0], tab[k][0][2], tab[k][0][1]) for k in keys}
        for k in ("refuse", "fail", "liner", "burned", "energy"): d["u_" + k] = rng.random()
        d["ch4_air"] = rng.uniform(0, CH4_AIR_MAX)
        out.append(d)
    return out

def evaluate(place, d, S, p):
    """yearly cost, yearly net t, cost lines (USD per year). S = dry t a year per pit (county: fixed by the wood)."""
    if place == "county": S = SUPPLY["county"] * (1 - d["moist"])
    if d["u_refuse"] < p["refuse"]:
        return d["sunk"] * CRF10, 0.0, {"money spent before a refusal": d["sunk"] * CRF10}
    wet = d["u_fail"] < p["fail"] / 2                    # half of failures wet, half aired [A]
    air = not wet and d["u_fail"] < p["fail"]
    loss = d["loss_wet"] if wet else d["loss_air"] if air else d["loss_ok"]
    ch4_share = d["ch4_air"] if air else d.get("ch4_wet", .5) if wet else 0.5            # Puro: half of lost carbon as methane
    ch4 = loss * .5 * ch4_share * 16 / 12 * CH4_GWP * (1 - d["ox"])   # t CO2e per dry t
    if "keep" in d:                                     # variant: the study's slash inputs
        loss = 1 - d["keep"]; ch4 = d["ch4_frac"] * .5 * 16 / 12 * CH4_GWP   # 0.5 t C per dry t
    net = CO2_PER_BDT * (1 - loss - d["base_left"]) - ch4 - d["fuel"]
    if d["u_energy"] < p["energy"]:
        net -= d["regas"] * 18.5 * 0.8 * 0.056          # GJ/dry t x boiler parity x t CO2/GJ gas [A]
    if d["u_burned"] >= p["burned"]: net_counted = 0.0
    else: net_counted = net
    haul = d["haul"]
    if place != "county":
        haul *= 0.6 + 0.4 * math.sqrt(S / 20000)        # longer hauls to a larger pit [A]
    vol = 1 / d["dens"]
    L = {"gathering, loading, hauling": haul * S,
         "grinding": d.get("grind", 0) * S,
         "pit digging and backfill": vol * d["dig"] * d.get("digshare", 1) * S,
         "clay cover": vol * d["cover"] / d["depth"] * (d["dig"] + d["capx"]) * S,
         "placing and compacting": d["place"] * S,
         "liner demanded by the permit": (d["liner"] if d["u_liner"] < p["liner"] else 0) * S}
    L["overhead and insurance"] = d["ohead"] * sum(L.values())
    L["land"] = 1.5 * vol / d["depth"] * d["land_m2"] * S
    L["site study, permit, validation"] = d["setup"] * CRF10
    total = S * CAMPAIGN
    # 100 years of monitoring, funded during the filling years
    L["monitoring and site care, 100 years"] = d["mon"] * PV_MON / annuity(DISC, CAMPAIGN)
    L["verification audit"] = d["audit"]
    q = max(net_counted, 0) * S
    L["registry fee"] = d["fee"] * q
    L["repair and liability fund"] = d["repair"] * q
    return sum(L.values()), net_counted * S, L

def run(place, D, S, p, avoided=0.0):
    C = Q = 0.0; per = []
    for d in D:
        c, q, _ = evaluate(place, d, S, p)
        if avoided and d["u_refuse"] >= p["refuse"]:
            c -= avoided * (SUPPLY["county"] * (1 - d["moist"]) if place == "county" else S)
        C += c; Q += q
        per.append(c / q if q > 0 else math.inf)
    per.sort()
    return dict(exp=C / Q if Q > 0 else math.inf, q=Q / len(D), per=per)

def point(place, S, which, p):
    """which = 'mode' or 'best'. Permission granted, pit holds, no liner, wood truly burned or mulched."""
    tab = dict(T["common"]); tab.update(T[place])
    high_is_good = {"ox", "dens", "depth"}
    d = {}
    for k, v in tab.items():
        lo, m, hi = v[0]
        d[k] = m if which == "mode" else (hi if k in high_is_good else lo)
    d.update(u_refuse=1, u_fail=1, u_liner=1, u_burned=0, u_energy=1, ch4_air=.05)
    c, q, L = evaluate(place, d, S, p)
    n = q / (SUPPLY["county"] * (1 - d["moist"]) if place == "county" else S)
    return c / q, {k: v / q for k, v in L.items()}, n

def bridge(D):
    """Checker: the study's $85 model (../expected, slash) rebuilt here, with its handling and its decay swapped for this note's."""
    rng = random.Random(SEED + 3); f = lambda a, b, c, L: a + (b - a) * L if L < 1 else b + (c - b) * (L - 1)
    cells = {}
    for d in D:
        L = rng.triangular(0, 2, 1); old_h = rng.triangular(15, 54.4, 38)
        old_k, old_m = rng.triangular(.3, .95, .5), rng.triangular(.001, .044, .01)
        yes = rng.random() < .85
        wet = d["u_fail"] < .075; air = not wet and d["u_fail"] < .15
        loss = d["loss_wet"] if wet else d["loss_air"] if air else d["loss_ok"]
        new_k, new_m = 1 - loss, loss * (d["ch4_air"] if air else .5) * (1 - d["ox"])
        vol = 1 / d["dens"]
        trench = vol * d["dig"] + d["place"]                       # dug soil goes back as the cover
        pit = trench + d["haul"] + vol * d["cover"] / d["depth"] * (d["dig"] + d["capx"])
        for hn, h in (("study's handling, in place", old_h), ("in-place trench at this note's rates, no haul, dug soil as cover", trench), ("central pit at this note's rates", pit)):
            for kn, k, m in (("study's decay (30/50/95% kept)", old_k, old_m), ("this note's pit decay, failures included", new_k, new_m)):
                n = CO2_PER_BDT * (k - .03) - .5 * m * 16 / 12 * CH4_GWP - f(.02, .05, .08, L)
                a = cells.setdefault((hn, kn), [0.0, 0.0, 0.0, 0]); a[2] += h; a[3] += 1
                a[0] += h * 1.1 + max(n, 0) * (f(1.02, 6, 6, L) + f(.25, 3, 6, L) + f(.1, 1, 2, L)); a[1] += n * yes
    out = [[hn, kn, sig(h / c), sig(C / Q), sig(Q / c)] for (hn, kn), (C, Q, h, c) in cells.items()]
    C, Q, h, c = next(iter(cells.values()))
    visit = 200 * PV_MON / 10 / 50                                # USD per dry t, paid up front [A]
    out.append(["study's handling, plus a 200 USD visit to every 50 dry t trench each ten years for a century [A]", "study's decay (30/50/95% kept)", sig(h / c), sig((C + visit * c) / Q), sig(Q / c)])
    return out

def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)

def main():
    res, lines, var, led = [], [], [], []
    for place in ("forest", "county", "orchard"):
        D = draws(place); p = P[place]
        if place == "county":
            S = 20000; scale_rows = []
        else:
            sub = D[:20000]
            S = min(SCALES, key=lambda s: run(place, sub, s, p)["exp"])
            for s in SCALES:
                var.append([place, "pit size %d dry t a year (decision)" % s, sig(run(place, sub, s, p)["exp"]), "20,000 draws"])
        r = run(place, D, S, p)
        if place == "forest":
            write("bridge.csv", ["handling", "decay", "mean_handling_usd_per_dry_t", "expected_usd_per_net_t", "expected_net_t_per_dry_t"], bridge(D))
        floor, _, _ = point(place, S, "best", p)
        cen, L, netper = point(place, S, "mode", p)
        per = r["per"]; n = len(per)
        q10, q50, q90 = (per[int(f * n)] for f in (.1, .5, .9))
        share = lambda x: sum(1 for c in per if c <= x) / n
        none = sum(1 for c in per if c == math.inf) / n
        supply_dry = SUPPLY[place] * (1 - T["county"]["moist"][0][1]) if place == "county" else SUPPLY[place]
        expected_net = r["q"] * (1 if place == "county" else supply_dry / S)
        built = supply_dry * netper
        av = run(place, D, S, p, avoided=AVOID[place][0])["exp"]
        res.append([place, NAMES[place], "B assumed, not shown", sig(floor), sig(cen), sig(r["exp"]), sig(q10), sig(q50), sig(q90),
                    sig(none, 2), sig(share(20), 2), sig(share(50), 2), sig(share(100), 2), S if place != "county" else int(round(SUPPLY["county"])),
                    sig(netper), sig(expected_net), sig(built), sig(av), AVOID[place][0], AVOID[place][1]])
        for k, v in L.items():
            lines.append([place, k, sig(v)])
        lines.append([place, "total if it works and is allowed", sig(cen)])
        def v(label, dd=None, pp=None, avoided=0.0):
            x = run(place, dd or D, S, pp or p, avoided)
            var.append([place, label, sig(x["exp"]), "200,000 draws"])
        v("headline")
        v("permit certain", pp=dict(p, refuse=0))
        v("pit never fails", pp=dict(p, fail=0))
        v("pit fails half the time", pp=dict(p, fail=.5))
        v("liner always demanded", pp=dict(p, liner=1))
        keep = random.Random(SEED + 1)
        v("study's carbon kept (30/50/95%) and methane (0.1/1/4.4% of carbon) in place of the pit model", dd=[dict(d, keep=keep.triangular(.3, .95, .5), ch4_frac=keep.triangular(.001, .044, .01)) for d in D])
        v("methane oxidation 36% (Puro's quoted landfill mean)", dd=[dict(d, ox=.36) for d in D])
        v("10 m deep pit with 1.5 m cover", dd=[dict(d, depth=10, cover=1.5) for d in D])
        v("handling and earthworks half as dear", dd=[dict(d, haul=d["haul"] / 2, dig=d["dig"] / 2, capx=d["capx"] / 2, place=d["place"] / 2) for d in D])
        v("sound pit loses only 1.4% (Australian excavated-wood factor)", dd=[dict(d, loss_ok=.014) for d in D])
        v("best design choices together: 10 m pit, 1.5 m cover, only wood certainly destroyed and not used for energy", dd=[dict(d, depth=10, cover=1.5) for d in D], pp=dict(p, burned=1, energy=0))
        v("existing pit or quarry void: no bulk digging", dd=[dict(d, digshare=0) for d in D])
        v("no methane oxidised in cover", dd=[dict(d, ox=0) for d in D])
        v("aired pit gives at most 10% of lost carbon as methane (author's first input)", dd=[dict(d, ch4_air=d["ch4_air"] * .1 / CH4_AIR_MAX) for d in D])
        v("single failure kind: 20-70% lost, up to half as methane (before the split)", dd=[dict(d, loss_wet=d["loss_air"], ch4_air=.5 * d["ch4_air"] / CH4_AIR_MAX, ch4_wet=.5 * d["ch4_air"] / CH4_AIR_MAX) for d in D])
        v("loose packing: 0.15 dry t per m3", dd=[dict(d, dens=.15) for d in D])
        v("monitoring three times dearer", dd=[dict(d, mon=3 * d["mon"]) for d in D])
        v("handling and earthworks twice as dear", dd=[dict(d, haul=2 * d["haul"], dig=2 * d["dig"], capx=2 * d["capx"], place=2 * d["place"]) for d in D])
        v("no registry fee", dd=[dict(d, fee=0) for d in D])
        v("10% registry buffer on top (fee and fund unchanged)", dd=D)
        var[-1][2] = sig(r["exp"] / .9); var[-1][3] = "derived: headline / 0.9"
        if place == "forest":
            v("all piles truly burned otherwise", pp=dict(p, burned=1))
        if place == "county":
            v("wood never burned for energy today", pp=dict(p, energy=0))
            v("wood always burned for energy today", pp=dict(p, energy=1))
            v("never energy use and permit certain", pp=dict(p, energy=0, refuse=0))
        v("disposal no longer paid counted (labeled case, not headline)", avoided=AVOID[place][0])
        led.append(["wood burial: " + place, "expected (E20), " + NAMES[place], "AI calculation, paper case", 2025,
                    "", sig(netper / CO2_PER_BDT), sig(r["exp"]), sig(q10), "B (assumed, not shown)", sig(expected_net / 1e6),
                    "load and haul; pit; clay cover; placing; liner risk; overhead; land; permit and validation; 100-year monitoring; audit; registry fee; repair fund; refusal; pit failure",
                    "PAPER CASE: no burial site identified or permit sought; decay of this wood in this pit unmeasured; chances of permit, failure and baseline are judgment; registry buffer not deducted",
                    "handling and earthworks per tonne; permit; fate of the wood without the project", "frontiers_pile;puro_tsb;ximenes_thesis;kootenai_2024;cdfa_wor", "D"])
    write("results.csv", ["place", "design", "class", "floor_usd_per_net_t", "if_works_and_allowed", "expected_E20", "p10", "median", "p90",
                          "share_no_removal", "share_le_20", "share_le_50", "share_le_100", "pit_or_site_t_per_yr", "net_t_co2_per_dry_t_if_works",
                          "expected_net_t_per_yr", "net_t_per_yr_if_all_works", "expected_with_disposal_counted", "avoided_usd_per_t", "avoided_basis"], res)
    write("lines.csv", ["place", "line", "usd_per_net_t_if_works"], lines)
    write("variants.csv", ["place", "variant", "expected_usd_per_net_t", "how"], var)
    rows = [["common", "ch4_air", 0, "", CH4_AIR_MAX, "uniform", "U+A", "share of lost carbon leaving as methane if air gets in; top is half the airless share, the inventory rule for semi-aerobic landfill"]]
    for g, tab in T.items():
        for k, (v, tag, basis) in tab.items():
            rows.append([g, k, v[0], v[1], v[2], "triangular", tag, basis])
    for g, p in P.items():
        for k, v in p.items():
            rows.append([g, "chance: " + k, v, v, v, "chance", "A", "judgment"])
    write("inputs.csv", ["place", "input", "low", "mode", "high", "kind", "tag", "basis"], rows)
    write("ledger.csv", ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor", "net_cost_usd_per_net_t",
                         "lowest_credible_usd_per_net_t", "durability_class", "scale_mt_per_yr_at_that_cost", "items_included", "items_missing",
                         "binding_constraint", "source_keys", "tag"], led)
    for r in res: print(r[:18])
    for v_ in var: print(v_[:3])
    for l in lines: print(l)

if __name__ == "__main__":
    main()
