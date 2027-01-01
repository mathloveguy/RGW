#!/usr/bin/env python3
"""switch_north_e20: three cheap-management "switches" in temperate and boreal land, priced under E20.
Class C storage (decades). AI desk model, standard library only, deterministic.
Writes inputs.csv, results.csv, sensitivity.csv and ledger.csv beside itself.

Designs, stated before the first run (each runs 30 years; only extra carbon still there at year 30
counts, discounted by the year gained at 7.5 %, as in standing_e20 and fire_e20; all costs for 30 years):
 deer  : Cairngorms-type estates cull deer to let native woodland seed itself (no fence, no planting).
 graze : pay herders in Inner Mongolia to stop grazing land that is grazed now (soil carbon only).
 defer : pay Finnish forest owners a 20-year-style protection payment so that a stand is not cut.
"""
import csv, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
N, SEED, R, YEARS, REG, STUDY, C = 200_000, 20261231, 0.075, 30, 1.08, 300e3, 44 / 12
DISC = [(1 + R) ** -y for y in range(1, YEARS + 1)]
ANN = sum(DISC)
GBP, CNY, EUR = 1.28, 1 / 7.1, 1.10        # USD per unit [A]; prices not inflated further

def I(lo, mode, hi, fav, why): return dict(lo=lo, mode=mode, hi=hi, fav=fav, why=why)
OH = I(1.05, 1.15, 1.30, 1.05, "A: overhead and insurance")

CASES = {
 "deer": dict(
  name="Deer culling for self-sown native woodland, Cairngorms Connect type (Scotland)",
  ha=60_000, ha_why="S: Cairngorms Connect, 60,000 ha",
  inp=dict(
   cost=I(4 * GBP, 8 * GBP, 14 * GBP, 4 * GBP, "D/A on S: SEFARI deer estates spend GBP 12/ha/y and earn 5; the payer covers extra culling, staff and lost stalking income"),
   regen=I(.001, .0028, .006, .006, "D on S for the mode: 888 ha newly regenerated, Jan 2019 to Mar 2024, on 60,000 ha = 0.28 %/y; ends A"),
   rate=I(.5, 1.9, 5.7, 5.7, "S: Forest Policy Group, native woodland about 1.9 t CO2/ha/y to 2050; 5.7 is a modelled rapid natural colonisation case; low A"),
   lag=I(3, 8, 12, 3, "A: years before young trees gain much carbon"),
   mrv=I(50e3, 150e3, 400e3, 50e3, "A: lidar or drone survey, soil and tree plots, USD/y per project"),
   kept=I(.7, .95, 1, 1, "A: still standing at year 30 (fire, disease, deer back)"),
   oh=OH),
  p=dict(consent=(.7, "A: estates, neighbours, stalking interests"),
         additional=(.4, "A: public estates and charities already cull for this; Scotland already aims for it"),
         real=(.55, "A on S: Future Woodlands preliminary, 20 paired plots, no significant change in total ecosystem carbon after 10-30 y; Friggens 2020, planted birch lost soil carbon"))),
 "graze": dict(
  name="Paid grazing ban on grazed steppe, Inner Mongolia (China)",
  ha=100_000, ha_why="A: one county-scale project; S: 41 Mha of Inner Mongolia is under forage-livestock balance, i.e. grazed",
  inp=dict(
   cost=I(5.97 * 15 * CNY, 7.5 * 15 * CNY, 10.9 * 15 * CNY, 5.97 * 15 * CNY, "S: official ban payment 7.5 yuan/mu/y (112.5 yuan/ha); county opportunity-cost estimates 5.97-10.9"),
   fence=I(1, 3, 6, 1, "A: fence and patrol, USD/ha/y"),
   rate=I(.1, .4, .9, .9, "A: no opened source gives a rate per hectare for this steppe; search text gave about 0.5-1.9 t C/ha/y [U]; paired plots likely overstate"),
   sat=I(10, 15, 20, 20, "S: steady state after about 15 y (Hu 2016 synthesis abstract)"),
   leak=I(.2, .5, .8, .2, "A: displaced animals graze or eat feed from other land"),
   comply=I(.4, .7, .95, .95, "A: share of the ban actually kept"),
   mrv=I(150e3, 300e3, 800e3, 150e3, "A: repeated soil sampling with unfenced controls, USD/y per project"),
   oh=OH),
  p=dict(consent=(.6, "A: government and herders agree to outside payment; no route for it read"),
         additional=(.7, "A: would not have been placed under the state ban anyway"),
         real=(.7, "A on S: a 2022 synthesis found no significant soil gain in alpine steppe at any depth; paired plots are not a trial"))),
 "defer": dict(
  name="Paid harvest set-aside of mature forest, Finland (METSO-type temporary protection)",
  ha=20_000, ha_why="A: about 2,000 sites of 10 ha",
  inp=dict(
   cost=I(80 * EUR, 102 * EUR, 160 * EUR, 80 * EUR, "S (preprint): METSO 20-year temporary agreements 102 EUR/ha/y in 2023; ends A"),
   gain=I(1.0, 2.5, 4.0, 4.0, "A on S snippet: 5 m3/ha/y growth x 0.7 t CO2/m3 = 3.5 if nothing would be cut and nothing dies; extra stock over a managed stand"),
   leak=I(.57, .8, .89, .57, "S (read by the checker): Forests 2024 model, 57-89 % of a Finnish harvest cut moves to other countries, the rate falling as the cut grows; a small project sits near the top; mode was 0.7"),
   mrv=I(50e3, 100e3, 300e3, 50e3, "A: satellite shows cutting; few plots"),
   kept=I(.6, .85, 1, 1, "A: windthrow, bark beetle, cut after the agreement"),
   oh=OH),
  p=dict(consent=(.9, "A: voluntary scheme is popular and money-limited"),
         additional=(.6, "A: many owners would not have cut within the term"),
         real=(.9, "A: uncut boreal stands keep gaining for some decades"))),
}

def hectare(key, x):
    """Discounted and undiscounted extra t CO2 per enrolled ha still there at year 30."""
    pv = und = prev = 0.0
    for y in range(1, YEARS + 1):
        if key == "deer":          # ha of new woodland grows linearly; each cohort gains after a lag
            age = y - x["lag"]
            s = x["rate"] * x["regen"] * (age * (age + 1) / 2 if age > 0 else 0) * x["kept"]
        elif key == "graze":
            s = C * x["rate"] * min(y, x["sat"]) * x["comply"] * (1 - x["leak"])
        else:
            s = x["gain"] * y * (1 - x["leak"]) * x["kept"]
        pv += (s - prev) * DISC[y - 1]; und = prev = s
    return pv, und

def project(key, x):
    ha = CASES[key]["ha"]
    yearly = x["cost"] + x.get("fence", 0.0)
    cost = (ha * yearly * ANN + x["mrv"] * ANN) * x["oh"]
    t = ha * hectare(key, x)[0]
    return cost + REG * t, t

def point(key, which, **over):
    x = {k: v["fav" if which == "floor" else "mode"] for k, v in CASES[key]["inp"].items()}
    x.update(over)
    c, t = project(key, x)
    return c / t if t > 0 else math.inf

def simulate(key, prob=None, mult=None):
    reg = CASES[key]; p = {k: (prob or {}).get(k, v[0]) for k, v in reg["p"].items()}; mult = mult or {}
    rng = random.Random(SEED); Ct = T = 0.0; per = []
    for _ in range(N):
        x = {k: rng.triangular(v["lo"], v["hi"], v["mode"]) for k, v in reg["inp"].items()}
        u = {k: rng.random() for k in ("consent", "additional", "real")}
        for k, m in mult.items():
            if k in x: x[k] *= m
        if u["consent"] >= p["consent"]:
            c, t = STUDY, 0.0
        else:
            c, t = project(key, x); c += STUDY
            if u["additional"] >= p["additional"] or u["real"] >= p["real"]: t = 0.0
        Ct += c; T += t; per.append(c / t if t > 0 else math.inf)
    per.sort()
    return dict(e=Ct / T if T > 0 else math.inf, p10=per[N // 10], med=per[N // 2], p90=per[9 * N // 10],
                none=sum(v == math.inf for v in per) / N, le20=sum(v <= 20 for v in per) / N,
                le50=sum(v <= 50 for v in per) / N, le100=sum(v <= 100 for v in per) / N, t=T / N)

def f(v):
    if v == math.inf: return "no removal"
    if v == 0: return "0"
    return format(float(f"{v:.3g}"), "g") if abs(v) < 1000 else str(int(float(f"{v:.3g}")))

def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n"); w.writerow(head); w.writerows(rows)

inputs, results, sens, ledger = [], [], [], []
for key, reg in CASES.items():
    for k, v in reg["inp"].items():
        inputs.append([key, k, f(v["lo"]), f(v["mode"]), f(v["hi"]), f(v["fav"]), v["why"]])
    for k, (p, why) in reg["p"].items():
        inputs.append([key, "chance: " + k, "", f(p), "", "", why])
    inputs.append([key, "project ha", "", f(reg["ha"]), "", "", reg["ha_why"]])
    x = {k: v["mode"] for k, v in reg["inp"].items()}
    disc, und = hectare(key, x)
    m = simulate(key); ok = simulate(key, prob=dict(consent=1, additional=1, real=1))
    tpy = reg["ha"] * disc / ANN
    yearly = x["cost"] + x.get("fence", 0.0)
    results.append([key, reg["name"], f(yearly), f(und / YEARS), f(und), f(point(key, "floor")), f(point(key, "central")), f(ok["e"]),
                    f(m["e"]), f(m["p10"]), f(m["med"]), f(m["p90"]), f(m["none"]), f(m["le20"]), f(m["le50"]), f(m["le100"]),
                    f(tpy), f(m["t"] / ANN)])
    ledger.append([reg["name"] + " (class C)", "expected (E20)", "AI desk model", 2025, "", "", f(m["e"]), f(m["p10"]), "C", f(tpy / 1e6),
                   "payments or culling 30 years; overhead; monitoring; registry; study; refusals; non-additional and failed projects; leakage where listed",
                   "PAPER CASE: removal not measured on any paid project; chances and several inputs judged; reversal after payments stop not priced",
                   {"deer": "few hectares regrow; soil carbon may offset trees", "graze": "leakage, compliance and whether paired-plot gains are real",
                    "defer": "leakage and high rent"}[key],
                   {"deer": "gullett2023;cam2026;sefari;fpg;futurewoodlands;friggens2020", "graze": "nm_rate;oppcost;hu2016;syntheses",
                    "defer": "metso_preprint;leak_forests2024"}[key], "D on S and A"])
    def row(label, **k):
        s = simulate(key, **k); sens.append([key, label, f(s["e"]), f(s["le20"])])
    row("as modeled")
    row("gain shown real (chance 1)", prob=dict(real=1))
    row("real and additional shown", prob=dict(real=1, additional=1))
    row("payment or culling cost halved", mult=dict(cost=.5))
    row("monitoring at a third", mult=dict(mrv=1/3))
    if key == "deer":
        row("regrowth share doubled (seed-rich ground)", mult=dict(regen=2))
        row("carbon rate tripled", mult=dict(rate=3))
    else:
        row("no leakage", mult=dict(leak=0))
    # cost per ha per year that would give $20, other inputs central
    lo = point(key, "central", cost=0.0, **({"fence": 0.0} if key == "graze" else {}))
    sens.append([key, "central, land payment and fence set to zero (monitoring and registry only)", f(lo), ""])
    t = reg["ha"] * hectare(key, x)[0]
    be = ((20 - REG) * t / x["oh"] - x["mrv"] * ANN) / (reg["ha"] * ANN)
    sens.append([key, "central: total land cost, USD/ha/y, that would give 20 USD/t", f(be) if be > 0 else "none", ""])

# supply for the grazing case if a fifth of the grazed balance area joined
g = {k: v["mode"] for k, v in CASES["graze"]["inp"].items()}
sens.append(["graze", "supply, Mt/y, if a fifth of 41 Mha grazed land joined and it all worked (central)", f(8.2e6 * hectare("graze", g)[0] / ANN / 1e6), ""])

write("inputs.csv", ["case", "input", "low", "mode", "high", "favorable_end", "tag_and_reason"], inputs)
write("results.csv", ["case", "name", "land_cost_usd_per_ha_y_central", "extra_t_co2_per_ha_y_central", "extra_t_co2_per_ha_at_y30_central",
                      "floor", "central", "expected_if_allowed_and_works", "expected_E20", "p10", "median", "p90", "share_no_removal",
                      "share_le_20", "share_le_50", "share_le_100", "net_t_per_y_per_project_if_works", "expected_net_t_per_y_per_project"], results)
write("sensitivity.csv", ["case", "variant", "value", "share_le_20"], sens)
write("ledger.csv", ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor", "net_cost_usd_per_net_t",
                     "lowest_credible_usd_per_net_t", "durability_class", "scale_mt_per_yr_at_that_cost", "items_included", "items_missing",
                     "binding_constraint", "source_keys", "tag"], ledger)
for r in results: print(r)
for r in sens: print(r)
