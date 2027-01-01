#!/usr/bin/env python3
"""fire_e20: early dry season savanna burning, REMOVAL only, priced under E20 (class C).
AI desk model. Standard library only, deterministic. Writes inputs.csv, results.csv,
sensitivity.csv and ledger.csv beside itself.

Design, stated before the first run: rangers burn new (not yet enrolled) savanna early in the
dry season for 30 years, 1 Mha per project. Counted: extra carbon in dead wood, litter and live
trees still standing at year 30, discounted by the year it is gained (standing_e20 rule).
Not counted: avoided methane and nitrous oxide (avoidance), soil and charcoal carbon.
Costs: all burning for 30 years, setup, consent payment, checking, registry, refusals, failures."""
import csv, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
N, SEED, R, HA, REG, YEARS, STUDY = 200_000, 20261231, 0.075, 1_000_000, 1.08, 30, 500e3
ANN = sum((1 + R) ** -y for y in range(1, YEARS + 1))
FX = 0.66 * 1.05        # USD per A$ [A] times inflation from A$2022-23 to 2025 [A]

def I(lo, mode, hi, fav, why): return dict(lo=lo, mode=mode, hi=hi, fav=fav, why=why)
OPS_HI = I(.48*FX, .75*FX, 1.12*FX, .48*FX, "D on S: ALFA accounts, subcontracting + wages + other + depreciation, over 8.6 Mha: A$0.48/ha (year to June 2022) and A$1.12 (2023)")
EXTRA = I(1.0, 1.5, 2.0, 1.0, "D/A: ALFA says 32% of its grants pay day-to-day ranger operations (x1.4-1.5 in 2022-23); also wages paid by other programmes")
PAY = I(0, .2, .6, 0, "A: payment to landholders beyond running cost, USD/ha/y")
KEPT = I(.5, .9, 1, 1, "A: share still standing at year 30 after bad fire years, cyclones, lapses")
OH = I(1.05, 1.15, 1.3, 1.05, "A: overhead and insurance")
DRIFT = I(.1, .3, .4, .1, "D on S (check): 2015-2024 late-season burnt area fell to 0.285 of baseline on 41 projects, and 0.37 relative to other land, so other land fell to 0.77: about 32% of the change came anyway; range A")
OWN = I(.95, .98, .99, .99, "A: net of helicopter, vehicle and base emissions")

REGIONS = {
 "AU-wet": dict(
  name="North Australia, unenrolled high-rainfall savanna (over 1,000 mm)",
  site="land class documented, no named new project: PAPER CASE",
  area_mha=15.7, area_why="S (check): 157,146 km2 of the zone's 472,000 is in no project: Queensland 9.2, Northern Territory 5.5, Western Australia 1.0 Mha",
  inp=dict(ops=OPS_HI, extra=EXTRA, pay=PAY,
   setup=I(.3, 1, 3, .3, "A: consent, mapping, baseline, equipment, USD/ha once"),
   mrv=I(150e3, 300e3, 1e6, 150e3, "A: dead-wood and tree plots, satellite, audit, USD/y per project"),
   dom=I(.7, 2.0, 5.2, 5.2, "D on S/A (check): t CO2/ha final gain in dead wood and litter. Middle: response ratios of Ng 2026 give 0.56 t C (2.05 t CO2) between all-early and all-late burning; low: a third of that; high: model of Cook 2016, 85 times 0.061"),
   tau=I(8, 15, 24, 8, "A on S: years for the dead-matter gain to build (Cook 2016 ratios imply up to 24)"),
   live=I(-.02, .16, .37, .37, "S: Murphy 2023, live trees incl. roots, woodland 5.4 t C a century (95% -0.6 to 10.2) = 0.20 t CO2/ha/y; open woodland 1.2 t C"),
   kept=KEPT, drift=DRIFT, oh=OH, own=OWN),
  p=dict(consent=(.8, "A: traditional owners, leaseholders, other interest holders agree"),
         additional=(.5, "A: most of the zone enrolled within about 13 years and the 2026 method pays more; would not have been enrolled anyway; avoidance credits alone earn about A$1.74/ha against A$0.5-1.1 cost"),
         real=(.75, "A: fire regime really shifts and the gain is real (Bowman 2024 critique; tree gain interval includes zero)"))),
 "AU-dry": dict(
  name="North Australia, unenrolled lower-rainfall savanna (600-1,000 mm)",
  site="land class documented, no named new project: PAPER CASE",
  area_mha=70, area_why="D on S, rough: about 120 Mha of savanna less the wet zone and projects there",
  inp=dict(ops=I(.15, .3, .55, .15, "A: six tenths of the wet-zone cost, less burning per hectare"), extra=EXTRA, pay=PAY,
   setup=I(.2, .7, 2, .2, "A"),
   mrv=I(150e3, 300e3, 1e6, 150e3, "A"),
   dom=I(.2, .7, 1.7, 1.7, "A: about a third of the wet zone"),
   tau=I(8, 15, 24, 8, "A"),
   live=I(-.02, .044, .15, .15, "S for the mode: Murphy 2023 open woodland 1.2 t C a century (95% -1.8 to 6.6); ends A"),
   kept=KEPT, drift=DRIFT, oh=OH, own=OWN),
  p=dict(consent=(.7, "A: pastoral leases and state consent"),
         additional=(.75, "A: weaker avoidance revenue, so less would happen anyway"),
         real=(.6, "A: weaker evidence in drier country"))),
 "AF-miombo": dict(
  name="Southern African savanna and miombo (Mozambique, Zambia protected areas)",
  site="no site, no operating cost documented: PAPER CASE",
  area_mha=None, area_why="not established: no eligible area read",
  inp=dict(ops=I(.3, 1.0, 2.5, .3, "A: no fire-project cost read; protected-area management about $12.7/ha is not a fire cost"), extra=I(1, 1, 1, 1, "inside ops"), pay=PAY,
   setup=I(1, 3, 8, 1, "A"),
   mrv=I(300e3, 600e3, 2e6, 300e3, "A: no national fire and biomass model"),
   dom=I(.5, 2.0, 5.2, 5.2, "A: Australian values transferred"),
   tau=I(8, 15, 24, 8, "A"),
   live=I(0, .2, .6, .6, "A: wetter woodland can gain more trees; not measured"),
   kept=I(.3, .7, 1, 1, "A"), drift=I(0, .1, .3, 0, "A: no comparison read"), oh=OH, own=OWN),
  p=dict(consent=(.6, "A: government and community agreement"),
         additional=(.85, "A: little paid early burning exists there"),
         real=(.45, "A: transfer: people already burn early in places; methane may rise (Laris 2021); no paired stock trial read"))),
}

def hectare(x):
    """Discounted t CO2 per ha standing at year 30, and the undiscounted standing stock."""
    pv = und = 0.0; prev = 0.0
    for y in range(1, YEARS + 1):
        stock = x["dom"] * (1 - math.exp(-y / x["tau"])) + x["live"] * y
        pv += (stock - prev) * (1 + R) ** -y; und = stock; prev = stock
    k = x["kept"] * x["own"] * (1 - x["drift"])
    return pv * k, und * k

def project(x, burn_factor=1.0):
    ha_cost = x["setup"] + (x["ops"] * x["extra"] + x["pay"]) * burn_factor * ANN
    cost = (HA * ha_cost + x["mrv"] * ANN) * x["oh"]
    t = HA * hectare(x)[0]
    return cost + REG * t, t

def point(reg, which):
    x = {k: v[{"floor": "fav", "central": "mode"}[which]] for k, v in reg["inp"].items()}
    c, t = project(x)
    return c / t if t > 0 else math.inf

def draws(reg):
    rng = random.Random(SEED)
    for _ in range(N):
        x = {k: (v["lo"] if v["lo"] == v["hi"] else rng.triangular(v["lo"], v["hi"], v["mode"])) for k, v in reg["inp"].items()}
        u = {k: rng.random() for k in ("consent", "additional", "real")}
        yield x, u

def simulate(key, prob=None, mult=None, test_first=False):
    reg = REGIONS[key]; prob = prob or {}; mult = mult or {}
    p = {k: prob.get(k, v[0]) for k, v in reg["p"].items()}
    C = T = 0.0; per = []
    for x, u in draws(reg):
        for k, m in mult.items(): x[k] = x[k] * m
        study = STUDY + (1e6 if test_first else 0)
        if u["consent"] >= p["consent"] or (test_first and u["real"] >= p["real"]):
            c, t = study, 0.0
        else:
            c, t = project(x); c += study
            if u["additional"] >= p["additional"] or u["real"] >= p["real"]: t = 0.0
        C += c; T += t; per.append(c / t if t > 0 else math.inf)
    per.sort()
    return dict(e=C / T if T > 0 else math.inf, p10=per[N // 10], med=per[N // 2], p90=per[9 * N // 10],
                none=sum(v == math.inf for v in per) / N, le20=sum(v <= 20 for v in per) / N,
                le50=sum(v <= 50 for v in per) / N, le100=sum(v <= 100 for v in per) / N, t=T / N)

def f(v):
    if v == math.inf: return "no removal"
    if v == 0: return "0"
    return format(float(f"{v:.3g}"), "g") if abs(v) < 1000 else str(int(float(f"{v:.3g}")))

def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n"); w.writerow(head); w.writerows(rows)

def reversal(x):
    """Burning stops after year 30: dead matter falls back over about 10 y, extra trees over about 50 y [A]."""
    d = x["dom"] * (1 - math.exp(-YEARS / x["tau"])); l = x["live"] * YEARS
    return {h: (d * math.exp(-(h - 30) / 10) + l * math.exp(-(h - 30) / 50)) / (d + l) for h in (40, 50, 100)}

def main():
    inputs, results, sens, ledger = [], [], [], []
    for key, reg in REGIONS.items():
        for k, v in reg["inp"].items():
            inputs.append([key, k, f(v["lo"]), f(v["mode"]), f(v["hi"]), f(v["fav"]), v["why"]])
        for k, (p, why) in reg["p"].items():
            inputs.append([key, "chance: " + k, "", f(p), "", "", why])
        inputs.append([key, "unenrolled area, Mha", "", "" if reg["area_mha"] is None else f(reg["area_mha"]), "", "", reg["area_why"]])
        fl, ce = point(reg, "floor"), point(reg, "central")
        m = simulate(key)
        ok = simulate(key, prob=dict(consent=1, additional=1, real=1))
        x = {k: v["mode"] for k, v in reg["inp"].items()}
        disc, und = hectare(x)
        tpy = HA * disc / ANN            # yearly-equivalent tonnes per project if it works
        results.append([key, reg["name"], f(fl), f(ce), f(ok["e"]), f(m["e"]), f(m["p10"]), f(m["med"]), f(m["p90"]),
                        f(m["none"]), f(m["le20"]), f(m["le50"]), f(m["le100"]), f(und), f(tpy), reg["site"]])
        ledger.append(["savanna early burning, removal only (class C)", "expected (E20) " + reg["name"], "AI desk model", 2025, "", f(x["own"]),
                       f(m["e"]), f(m["p10"]), "C", f(tpy / 1e6),
                       "burning 30 years; setup; consent payment; checking; registry; overhead; refusals; non-additional and failed projects; reversal inside 30 years",
                       "PAPER CASE: no removal measured on any project; chances judged; soil carbon and avoided gases excluded; reversal after burning stops",
                       "is the gain real and additional", "alfa2023;murphy2023;cook2016;ng2026;decade2026;capeyork;cer2026;leg431", "D on S and A"])
    x = {k: v["mode"] for k, v in REGIONS["AU-wet"]["inp"].items()}
    base = simulate("AU-wet")
    def row(label, key="AU-wet", **k):
        m = simulate(key, **k)
        sens.append([key, label, f(m["e"]), f(m["none"]), f(m["le20"])])
    for key in REGIONS:
        row("as modeled", key)
    row("gain shown real (chance 1)", prob=dict(real=1))
    row("land shown to need this money (additional 1)", prob=dict(additional=1))
    row("both shown", prob=dict(real=1, additional=1))
    row("gain real 0.5", prob=dict(real=.5))
    row("gain real 0.9", prob=dict(real=.9))
    row("additional 0.3", prob=dict(additional=.3))
    row("additional 0.6, as in cells_e20", prob=dict(additional=.6))
    row("no live tree gain", mult=dict(live=0))
    row("no dead matter gain", mult=dict(dom=0))
    row("running cost and payment doubled", mult=dict(ops=2, pay=2))
    saved = REGIONS["AU-wet"]["inp"]
    allg = (9.60 + 14.15) / 8.6 * FX            # every 2023 grant dollar counted as cost, USD/ha
    REGIONS["AU-wet"]["inp"] = dict(saved, ops=I(allg, allg, allg, allg, ""), extra=I(1, 1, 1, 1, ""), pay=I(0, 0, 0, 0, ""))
    row("every ALFA dollar of 2023, all grants included, counted as cost (A$2.76/ha)")
    REGIONS["AU-wet"]["inp"] = saved
    REGIONS["AU-wet"]["inp"] = dict(saved, dom=I(1, 3, 5.2, 5.2, ""), live=I(0, .16, .37, .37, ""), drift=I(0, 0, 0, 0, ""))
    row("inputs as first written, before the check")
    REGIONS["AU-wet"]["inp"] = dict(saved, dom=I(1, 3, 5.2, 5.2, ""))
    row("only the dead-matter change undone")
    REGIONS["AU-wet"]["inp"] = dict(saved, drift=I(0, 0, 0, 0, ""))
    row("nothing of the fire change would come anyway")
    REGIONS["AU-wet"]["inp"] = dict(saved, live=I(0, .1, .24, .24, ""))
    row("tree gain as in cells_e20")
    cy = 28.85 / 15 * 0.66                      # Central Cape York project budget, A$28.85M, 15 y, about 1 Mha, USD/ha/y
    REGIONS["AU-wet"]["inp"] = dict(saved, ops=I(cy, cy, cy, cy, ""), extra=I(1, 1, 1, 1, ""), pay=I(0, 0, 0, 0, ""))
    row("Central Cape York budget (A$1.92/ha/y) as the running cost")
    REGIONS["AU-wet"]["inp"] = saved
    row("both gains halved", mult=dict(dom=.5, live=.5))
    row("no consent payment and no hidden ranger cost (factor divided by 1.5)", mult=dict(pay=0, extra=1/1.5))
    row("paired-plot test first, build only if the gain is real (perfect test)", test_first=True)
    for h, s in reversal(x).items():
        sens.append(["AU-wet", f"burning stops at year 30: share of the gain still held at year {h} (central)", f(s), "", ""])
        sens.append(["AU-wet", f"burning stops at year 30: expected cost per t still standing at year {h}", f(base["e"] / s), "", ""])
    # decades after 30: burning continued 70 more years, dead matter full, trees still growing
    d100 = x["dom"] + x["live"] * 100
    pvc = x["setup"] + (x["ops"] * x["extra"] + x["pay"]) * sum((1 + R) ** -y for y in range(1, 101)) + x["mrv"] / HA * sum((1 + R) ** -y for y in range(1, 101))
    pvt = (1 - x["drift"]) * sum((x["dom"] * (math.exp(-(y - 1) / x["tau"]) - math.exp(-y / x["tau"])) + x["live"]) * (1 + R) ** -y for y in range(1, 101)) * x["kept"] * x["own"]
    sens.append(["AU-wet", "central, allowed and working, burning kept up 100 years, live rate held", f((pvc * x["oh"] + REG * pvt) / pvt), "", ""])
    sens.append(["AU-wet", "central standing gain t CO2/ha: year 30; year 100 (before losses)", f((x["dom"] * (1 - math.exp(-30 / x["tau"])) + 30 * x["live"]) * (1 - x["drift"])) + "; " + f(d100 * (1 - x["drift"])), "", ""])
    wet = REGIONS["AU-wet"]; full = wet["area_mha"] * float(results[0][14]) / 1e6
    share = math.prod(v[0] for v in wet["p"].values())
    sens.append(["AU-wet", "supply at the expected cost if every unenrolled wet-zone hectare were tried: Mt a year (yearly equivalent), with failures", f(full * share), "", ""])
    sens.append(["AU-wet", "supply if all of it worked: Mt a year", f(full), "", ""])
    write("inputs.csv", ["region", "input", "low", "mode", "high", "favorable_end", "tag_and_reason"], inputs)
    write("results.csv", ["region", "name", "floor", "central", "expected_if_allowed_and_works", "expected_E20", "p10", "median", "p90",
                          "share_no_removal", "share_le_20", "share_le_50", "share_le_100", "standing_gain_t_co2_per_ha_y30_central", "yearly_equiv_net_t_per_project", "site"], results)
    write("sensitivity.csv", ["region", "case", "value", "share_no_removal", "share_le_20"], sens)
    write("ledger.csv", ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor", "net_cost_usd_per_net_t",
                         "lowest_credible_usd_per_net_t", "durability_class", "scale_mt_per_yr_at_that_cost", "items_included", "items_missing",
                         "binding_constraint", "source_keys", "tag"], ledger)
    for r in results: print(r[:15])
    for r in sens: print(r)

if __name__ == "__main__":
    main()
