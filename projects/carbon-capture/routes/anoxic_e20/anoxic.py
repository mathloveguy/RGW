#!/usr/bin/env python3
"""Sugarcane bagasse sunk in the Orca Basin: floor, expected cost (E20), thresholds.
Standard library, deterministic, seed 20261231. AI model; nothing measured."""
import csv, math, os, random

SEED, N = 20261231, 200_000
HERE = os.path.dirname(os.path.abspath(__file__))
CRF = 0.075                               # capital charge per year, the study convention
TARGET = 100_000.0                        # net t CO2 a year, DECISION
CO2_PER_DRY = 0.47 * 44 / 12              # [A] carbon fraction 0.47 of dry bagasse

# name: (low, mode, high, tag, unit, note). Triangular.
INPUTS = {
 "residue": (0, 8, 40, "A", "USD/dry t", "surplus rots by mills (LSU blog [S]); price if a buyer appears is judgment"),
 "truck": (8, 16, 25, "N+A", "USD/dry t", "study's 50-mile truck haul (replication/biomass), mill to dock"),
 "plant_capital": (10e6, 20e6, 40e6, "A", "USD", "drying, briquetting, dock; 100,000 net t/y size"),
 "process_om": (12, 22, 40, "A", "USD/dry t", "drying and briquetting running cost incl. heat"),
 "ballast": (0.0, 0.10, 0.40, "A", "t/t dry", "brine is denser than seawater; trial uses steel anchors [S]"),
 "ballast_price": (15, 30, 50, "A", "USD/t", "rock or sand delivered to dock"),
 "vessel_day": (15000, 25000, 45000, "A", "USD/day", "offshore tug and barge; a fleet average of 22,573 seen only in a search summary [U]"),
 "trip_days": (4.5, 6, 9, "A", "days", "270 km offshore [S] plus inland leg, loading, placing"),
 "payload": (3000, 6000, 10000, "A", "t", "cargo per trip"),
 "bags_place": (3, 8, 25, "A", "USD/dry t", "bags or netting, placing without dispersal"),
 "monitor": (0.5e6, 2e6, 6e6, "A", "USD/y", "cruises, moorings, sampling, audits"),
 "registry": (1, 3, 6, "A", "USD/net t", "registry and verification fee"),
 "overhead": (0.10, 0.18, 0.30, "A", "share", "management, insurance, long-term liability"),
 "fuel_day": (5, 10, 18, "A", "t diesel/day", "tug fuel"),
 "process_co2": (0.02, 0.07, 0.15, "A", "t/dry t", "drying, briquetting, truck, ballast, bags"),
 "baseline_left": (0.01, 0.05, 0.15, "A", "share of C", "carbon the rotting pile would still hold at 100 y"),
 "ch4_to_air": (0.0, 0.001, 0.01, "A", "share of C", "carbon reaching the air as methane; brine traps it (preprint [S])"),
 "study_money": (3e6, 8e6, 20e6, "A", "USD", "trials, environmental review, legal work before any commercial permit"),
 "p_permit": (0.03, 0.10, 0.25, "A", "probability", "lasting permission to dispose at scale by the mid-2030s"),
}
# DECISION: study money in two steps. First a ruling on whether the material may be placed at all;
# the rest (trials, review) is spent only if that clears. Overall permit odds are unchanged.
STAGE1 = (0.5e6, 2e6, 1e6)   # low, high, mode USD [A]
P_CLEAR = (0.20, 0.60, 0.40) # low, high, mode chance that the ruling clears [A]
P_WORKS = 0.80   # [A] given permission: plant, logistics, public acceptance and supply hold
P_SURPLUS = 0.90 # [A] the surplus is still unwanted (pellet and fuel projects are proposed)
# retention scenarios: (weight, share of placed carbon still out of the air)  [A judgment]
CLASSES = {
 "B": [(0.70, 0.96), (0.18, 0.75), (0.08, 0.35), (0.04, 0.0)],
 "A": [(0.55, 0.95), (0.20, 0.60), (0.12, 0.20), (0.13, 0.0)],
 "unproven (heavy weight on failure)": [(0.40, 0.95), (0.20, 0.50), (0.40, 0.0)],
}
CGWP = 29.8 * 16 / 12  # t CO2e per t carbon emitted as CH4 [A: IPCC 100-year value, recalled]

def pick(scen, u):
    s = 0.0
    for w, v in scen:
        s += w
        if u <= s:
            return v
    return scen[-1][1]

def lines(x, ret):
    """cost lines USD per dry t placed, and net t CO2 per dry t."""
    bal = x["ballast"]
    dry_trip = x["payload"] / (1 / 0.9 + bal)            # briquettes 90 % dry
    ship = x["vessel_day"] * x["trip_days"] / dry_trip
    ship_co2 = x["fuel_day"] * 3.2 * x["trip_days"] / dry_trip
    base = 0.0 if x["baseline_left"] is None else x["baseline_left"]
    net = CO2_PER_DRY * (ret - base - x["ch4_to_air"]) - x["ch4_to_air"] * 0.47 * CGWP - ship_co2 - x["process_co2"]
    L = {"residue": x["residue"], "truck": x["truck"], "drying_briquetting_om": x["process_om"],
         "barge": ship, "ballast": bal * x["ballast_price"], "bags_placing": x["bags_place"]}
    return L, net

def plant(x, ret, gross_dry):
    """yearly cost and net tonnes of an operating plant handling gross_dry dry t."""
    L, net = lines(x, ret)
    direct = sum(L.values()) * gross_dry + x["plant_capital"] * CRF * gross_dry / DESIGN_DRY + x["monitor"]
    tonnes = net * gross_dry
    cost = direct * (1 + x["overhead"]) + x["registry"] * max(tonnes, 0)
    return cost, tonnes, L, net

mode = {k: v[1] for k, v in INPUTS.items()}
_, _n = lines(mode, 0.95)
DESIGN_DRY = TARGET / _n                 # DECISION: plant sized at the modal case

KEYS = list(INPUTS)
_cache = []
_stage = []

def draws(n):
    if not _cache:
        rng = random.Random(SEED)
        lohi = [(v[0], v[2], v[1]) for v in INPUTS.values()]
        for i in range(N):
            x = tuple(rng.triangular(*t) for t in lohi)
            _cache.append((x, rng.random(), rng.random(), rng.random(), rng.random()))
        r2 = random.Random(SEED + 1)
        for i in range(N):
            _stage.append((r2.triangular(*STAGE1), r2.triangular(*P_CLEAR), r2.random()))
    return _cache[:n]

def simulate(clsname, scale=1.0, override=None, n=N, staged=True):
    """one pass; returns totals, per-draw costs and the parts used for the analytic cases."""
    C = Nt = S_study = S_op = S_cap = S_t = 0.0
    per = []
    dry = DESIGN_DRY * scale
    scen = CLASSES[clsname]
    for (vals, u_ret, u_perm, u_work, u_sur), (s1, p_clear, u_clear) in zip(draws(n), _stage):
        x = dict(zip(KEYS, vals))
        if override:
            x.update(override)
        ret = pick(scen, u_ret)
        study = x["study_money"] * CRF
        if u_work < P_WORKS and u_sur < P_SURPLUS:
            c, t, _, _ = plant(x, ret, dry)
            op, cap = c, 0.0
        else:                                    # built, then stopped
            op, t = 0.0, 0.0
            cap = x["plant_capital"] * CRF * scale * (1 + x["overhead"])
        S_study += study
        if staged and u_perm >= x["p_permit"]:   # refused: was it stopped at the first step?
            p_ref_clear = max(p_clear - x["p_permit"], 0) / (1 - x["p_permit"])
            if u_clear >= p_ref_clear:
                study = min(s1 * CRF, study)
        S_op += op
        S_cap += cap
        S_t += t
        cost = study
        if u_perm < x["p_permit"]:
            cost += op + cap
        else:
            t = 0.0
        C += cost
        Nt += t
        per.append(cost / t if t > 0 else math.inf)
    return C, Nt, per, (S_study / n, (S_op + S_cap) / n, S_t / n)

def analytic(parts, p, m=1.0, study=1.0):
    """expected cost for permit probability p, operating-cost multiple m, study-money multiple."""
    st, op, t = parts
    return (study * st + p * m * op) / (p * t) if t > 0 and p > 0 else math.inf

def s3(v):
    if isinstance(v, str):
        return v
    if v == math.inf:
        return "no removal"
    if v == 0:
        return "0"
    d = 2 - int(math.floor(math.log10(abs(v))))
    r = round(v, d)
    return str(int(r)) if d <= 0 else str(r)

def summary(C, N_, per):
    q = sorted(per)
    e = C / N_ if N_ > 0 else math.inf
    share = lambda t: sum(c <= t for c in per) / len(per)
    return dict(expected=e, p10=q[len(q) // 10], median=q[len(q) // 2], p90=q[9 * len(q) // 10],
                none=sum(c == math.inf for c in per) / len(per), le20=share(20), le50=share(50),
                le100=share(100), net_t=N_ / len(per))

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)

SOURCES = [
 ("epa_permit","https://www.epa.gov/marine-protection-permitting/mprsa-research-permit-carboniferous-inc-research-project","permit number, March 2026, up to 20 packages of 1 t, 2,200 m, left in place","opened"),
 ("carbo","https://www.carboniferous.co/orca-basin-research","trial plan, 270 km, recovery at 8 and 14 months","opened"),
 ("conv","https://theconversation.com/a-deep-ocean-climate-plan-wins-rare-epa-approval-but-is-sinking-plants-in-the-sea-the-answer-282361","permit, developers, side effects (Burns)","opened"),
 ("egu","https://egusphere.copernicus.org/preprints/2025/egusphere-2025-6086/egusphere-2025-6086.pdf","preprint sections 1-3; capacity, methane, unknowns, competing interests","opened"),
 ("bg","https://bg.copernicus.org/articles/23/3755/2026/","published version; decay, capacity, legal (summarized by fetch tool; last part references)","opened"),
 ("lab","https://www.ravennoiselab.com/macs","unpublished incubations, 120-256 days","opened"),
 ("puro","https://7518557.fs1.hubspotusercontent-na1.net/hubfs/7518557/Marine%20Anoxic%20Carbon%20Storage%20-%202025.pdf","methodology: 200 years, lignocellulose, sinkers, sulfide; cites Keil et al. 2010 for 50-85 % preserved over 100 years","opened"),
 ("eos","https://eos.org/research-spotlights/comparing-carbon-trapping-capacities-of-anoxic-basins","capacity of three basins","opened"),
 ("ucsb","https://news.ucsb.edu/2024/021362/anoxic-marine-basins-are-among-best-candidates-deep-sea-carbon-sequestration","press release, no figures used","opened"),
 ("ov_comment","https://oceanvisions.org/wp-content/uploads/2025/07/Ocean-Visions_MPRSA-Permit-Comment_Carboniferous_14July2025.pdf","supporting comment; footprint; pesticide test","opened"),
 ("ov_cost","https://oceanvisions.org/?p=7372","10-80 USD per t for biomass sinking; no method or author","opened"),
 ("lsu","https://www.lsu.edu/blog/2025/12/agu_bagasse.php","about 3 million tons bagasse a year; 10-30 % rots by mills; methane","opened"),
 ("lp","https://wwwcdn.imo.org/localresources/en/OurWork/Environment/Documents/PROTOCOLAmended2006.pdf","art. 1 and Annex 1 (organic material of natural origin)","opened"),
 ("imo2026","https://www.imo.org/en/mediacentre/pressbriefings/pages/imo-adopts-marine-geoengineering-frameworks-for-research-activities.aspx","5-9 October 2026 research framework for biomass sinking","opened"),
 ("cfr220","https://www.law.cornell.edu/cfr/text/40/220.3","research permits expire within 18 months; special within 3 years","opened"),
 ("cfr227","https://www.law.cornell.edu/cfr/text/40/227.5","materials never permitted","opened"),
 ("usc1414b","https://www.law.cornell.edu/uscode/text/33/1414b","ban on dumping industrial waste; EPA may issue no permit for it to a new entrant; definition; exclusions are dredged material and some tuna waste","opened"),
 ("epa_memo","https://d32i4z0dxazdtp.cloudfront.net/system/files/documents/2025-09/memorandum-to-request-for-additional-data-and-information-related-to-proposed-mprsa-research-permit-no.-epa-hq-mprsa-2025-001.pdf","EPA request for data, September 2025: six topics on monitoring and impacts; industrial waste not mentioned (added in check)","opened"),
 ("epa_faq","https://www.epa.gov/marine-protection-permitting/marine-protection-research-and-sanctuaries-act-permits-frequently","no geoengineering project has met thresholds for more than research (as worded on page)","opened"),
 ("keil","search summary of Keil, Nuwer and Strand 2010, Marine Chemistry 122:91","700 days in deep-sea sediment, 3-8 % loss, k 0.004 per year; the methodology cites it for 50-85 % kept over 100 years","search summary only [U]; paper not opened"),
 ("raven2024","https://agupubs.onlinelibrary.wiley.com/doi/10.1029/2023AV000950","Raven et al. 2024","could_not_open (403)"),
 ("foe","https://foe.org/wp-content/uploads/backup/2025/08/Public-Comment-from-Friends-of-the-Earth-and-Biofuelwatch.pdf","opposing comment","could_not_open (403)"),
 ("regs","https://downloads.regulations.gov/EPA-HQ-OW-2025-0198-0002/content.pdf","permit application; the permit text was not read","could_not_open (403)"),
 ("tidewater","https://www.businesswire.com/news/home/20260226106218/en","vessel day rates","could_not_open (403)"),
 ("lsu_outlook","https://www.lsuagcenter.com/~/media/system/8/b/1/5/8b1588560ccefbdc573ce686f69555ab/ag%20outlook%202025%20sugarpdf.pdf","Louisiana sugar outlook","could_not_open (no answer)"),
 ("lsu_bmp","https://www.lsuagcenter.com/profiles/astrahan/articles/page1697731513153","bagasse surplus 5-20 %","could_not_open (no answer); figure seen in search summary [U]"),
 ("maritime","https://maritime-executive.com/editorials/could-dumping-crop-waste-in-the-ocean-help-reduce-co2","Rewind 100 t Black Sea application","search summary only [U]"),
]

def main():
    rows = [[k, v[0], v[1], v[2], v[4], v[3], v[5]] for k, v in INPUTS.items()]
    rows += [["P_WORKS", "", P_WORKS, "", "probability", "A", "given permission"],
             ["P_SURPLUS", "", P_SURPLUS, "", "probability", "A", "surplus stays unwanted"],
             ["co2_per_dry_t", "", s3(CO2_PER_DRY), "", "t/t", "A", "carbon 0.47"],
             ["design_dry_t", "", s3(DESIGN_DRY), "", "dry t/y", "D", "for 100,000 net t at modes"]]
    for c, sc in CLASSES.items():
        for w, v in sc:
            rows.append([f"retention {c}", "", v, "", f"weight {w}", "A", "share of placed carbon out of the air"])
    k = 0.004   # per year, Keil et al. 2010 in deep-sea sediment, seen in a search summary [U]
    rows += [["implied_loss_100y_sediment", "", s3(1 - math.exp(-100 * k)), "", "share", "D on U", "if k stayed constant"],
             ["implied_loss_1000y_sediment", "", s3(1 - math.exp(-1000 * k)), "", "share", "D on U", "if k stayed constant"],
             ["implied_loss_1000y_brine_limit", "", s3(1 - math.exp(-1000 * 0.00002)), "", "share", "D on S", "upper limit 0.002 %/y from 120 days, unpublished"],
             ["design_wet_t", "", s3(2 * DESIGN_DRY), "", "wet t/y", "D on A", "bagasse about half water"],
             ["louisiana_surplus_wet_t", 0.1 * 3e6, "", 0.3 * 3e6, "wet t/y", "D on S", "10-30 % of about 3 million tons (LSU blog; tons read as tonnes)"]]
    rows += [["stage1_money", STAGE1[0], STAGE1[2], STAGE1[1], "USD", "A", "DECISION: ruling on whether bagasse may be placed at all, before other study money"],
             ["p_clear", P_CLEAR[0], P_CLEAR[2], P_CLEAR[1], "probability", "A", "chance the first ruling clears; overall permit odds unchanged"]]
    write("inputs.csv", ["input", "low", "mode", "high", "unit", "tag", "note"], rows)

    # ---- floors and central, lines per net tonne ----
    lo = {k: v[0] for k, v in INPUTS.items()}
    lo.update(payload=10000, ch4_to_air=0.0, baseline_left=0.01)
    floor_rows, floors = [], {}
    def lay(label, L, net, tag, note):
        tot = 0.0
        for k, v in L.items():
            floor_rows.append([label, k, s3(v / net), tag, note]); tot += v / net
        floor_rows.append([label, "TOTAL USD per net t", s3(tot), tag, f"net t CO2 per dry t {s3(net)}"])
        floors[label] = (tot, net)
    lay("blind list (as published)", {"loading": 12, "barge_200km": 8, "sinking": 3, "checking": 3.1 * 1.46}, 1.46, "N", "coverage_e20/second L08")
    for label, x, ret, tag in (("floor: briquettes, every input favorable", lo, 0.96, "D on N,A"),
                               ("central: modal inputs, operating, permit given", mode, 0.96, "D on N,A")):
        c, t, L, net = plant(x, ret, DESIGN_DRY)
        L = dict(L)
        L["plant_capital"] = x["plant_capital"] * CRF / DESIGN_DRY
        L["monitoring"] = x["monitor"] / DESIGN_DRY
        L["overhead"] = sum(L.values()) * x["overhead"]
        L["registry"] = x["registry"] * net
        lay(label, L, net, tag, "")
    # wet bales: never tested design, no drying or briquetting, double mass on truck and barge
    w = dict(lo)
    wet_L = {"residue": 0, "truck": 2 * w["truck"] * 0.9, "baling_loading": 12,
             "barge": w["vessel_day"] * w["trip_days"] / (w["payload"] / 2.0), "bags_placing": w["bags_place"],
             "monitoring": w["monitor"] / DESIGN_DRY}
    wet_L["overhead"] = sum(wet_L.values()) * w["overhead"]
    wet_net = CO2_PER_DRY * (0.96 - 0.01) - w["fuel_day"] * 3.2 * w["trip_days"] / (w["payload"] / 2.0) - 0.02
    wet_L["registry"] = 1 * wet_net
    lay("paper floor: wet bales, no drying (untested design)", wet_L, wet_net, "D on N,A", "")
    write("floor.csv", ["case", "line", "usd_per_net_t", "tag", "note"], floor_rows)

    # ---- results ----
    res, keep, parts = [], {}, {}
    def row(label, c, s):
        res.append([label, c] + [s3(s[k]) if s.get(k) is not None else "" for k in
                   ("expected", "p10", "median", "p90", "none", "le20", "le50", "le100", "net_t")])
    for c in CLASSES:
        C, Nt, per, parts[c] = simulate(c)
        keep[c] = summary(C, Nt, per)
        row(f"expected, class {c} reading", c, keep[c])
    for c in CLASSES:
        row(f"class {c}, all study money spent before any ruling (not optimized)", c, summary(*simulate(c, staged=False)[:3]))
    op_only = simulate("B", override={"p_permit": 1.0, "study_money": 0.0})[2]
    op_only = [c for c in op_only if c != math.inf]
    s = summary(0.0, 1.0, op_only)
    s.update(expected=None, none=None, net_t=None)
    row("class B, spread over operating draws only (permit given, plant works, no study money)", "B", s)
    pm = sum(INPUTS["p_permit"][:3]) / 3          # [D] mean of the permit distribution
    for label, p, st in (("class B, permit already given, study money still paid", 1.0, 1.0),
                         ("class B, permit given, no study money", 1.0, 0.0),
                         ("class B, permission 50 %, study money up front", 0.5, 1.0),
                         ("class B, permission 30 %, study money up front", 0.3, 1.0),
                         ("class B, permission 3 %, study money up front", 0.03, 1.0)):
        row(label, "B", dict(expected=analytic(parts["B"], p, study=st)))
    for label, sc in (("class B, 250,000 t design, unit costs and study money unchanged", 2.5),
                      ("class B, 30,000 t design", 0.3)):
        row(label, "B", summary(*simulate("B", scale=sc)[:3]))
    write("results.csv", ["case", "class", "expected_usd_per_net_t", "p10", "median", "p90", "share_no_removal",
                          "share_le20", "share_le50", "share_le100", "expected_net_t_per_y"], res)

    # ---- from the central figure to the expected one, class B ----
    tot = dict.fromkeys(("c1", "t1", "c2", "t2", "c3", "t3"), 0.0)
    for vals, u_ret, _, u_work, u_sur in draws(N):
        x = dict(zip(KEYS, vals))
        a, b, _, _ = plant(x, 0.96, DESIGN_DRY)
        tot["c1"] += a; tot["t1"] += b
        a, b, _, _ = plant(x, pick(CLASSES["B"], u_ret), DESIGN_DRY)
        tot["c2"] += a; tot["t2"] += b
        if u_work < P_WORKS and u_sur < P_SURPLUS:
            tot["c3"] += a; tot["t3"] += b
        else:
            tot["c3"] += x["plant_capital"] * CRF * (1 + x["overhead"])
    write("gap.csv", ["step", "usd_per_net_t", "tag"], [
        ["central: every input at its most likely value, permit given", s3(floors["central: modal inputs, operating, permit given"][0]), "D"],
        ["inputs averaged over their ranges", s3(tot["c1"] / tot["t1"]), "D"],
        ["plus chance that carbon is not kept 100 years", s3(tot["c2"] / tot["t2"]), "D on A"],
        ["plus 28 % chance that the built plant fails or loses its feedstock", s3(tot["c3"] / tot["t3"]), "D on A"],
        ["plus study money, permit certain", s3(analytic(parts["B"], 1.0)), "D on A"],
        ["plus permit odds, study money in two steps (headline)", s3(keep["B"]["expected"]), "D on A"],
        ["plus permit odds, study money all up front", s3(analytic(parts["B"], pm)), "D on A"]])

    # ---- drivers: class B expected cost with one input fixed at its low / high value ----
    drv = []
    for k in INPUTS:
        a = summary(*simulate("B", override={k: INPUTS[k][0]}, n=20000)[:3])["expected"]
        b = summary(*simulate("B", override={k: INPUTS[k][2]}, n=20000)[:3])["expected"]
        drv.append((abs(a - b), k, a, b))
    drv.sort(reverse=True)
    # ---- thresholds (analytic from the class B pass, permit drawn independently) ----
    st, op, t_ = parts["B"]
    thr = []
    for tgt in (20, 50, 100):
        den = tgt * t_ - op                      # p (tgt t - op) >= study
        need = st / den if den > 0 else None
        thr.append([tgt, "permit probability needed (class B)",
                    s3(need) if need is not None and need <= 1 else "not reachable even at 100 %"])
        m_cert = tgt * t_ / op
        thr.append([tgt, "multiple of all operating and plant costs allowed; permit certain, no study money", s3(m_cert)])
        m_exp = (tgt * pm * t_ - st) / (pm * op)
        thr.append([tgt, "multiple of all operating and plant costs allowed; permit odds as judged, study money all up front",
                    s3(m_exp) if m_exp > 0 else "none: study money per expected tonne alone exceeds the target"])
    thr.append(["", "study money per expected net tonne at the judged permit odds, all up front, USD", s3(st / (pm * t_))])
    for _, k, a, b in drv[:8]:
        thr.append(["driver", f"{k}: expected at low / high value (20,000 draws)", f"{s3(a)} / {s3(b)}"])
    write("thresholds.csv", ["target_usd", "quantity", "value"], thr)

    # ---- ledger ----
    H = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,"
         "lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,"
         "binding_constraint,source_keys,tag").split(",")
    route = "land biomass sunk in an oxygen-free sea basin"
    inc = "residue; truck; drying and briquetting; plant capital; barge; ballast; bags and placing; monitoring; registry; overhead; transport emissions; methane; baseline"
    src = "epa_permit;carbo;egu;lab;puro;lsu;lp;usc1414b;cfr220"
    led = []
    for c in CLASSES:
        s = keep[c]
        cls = c if c in "AB" else "unproven"
        led.append([route, f"expected (E20): bagasse to Orca Basin, class {cls} reading", "AI simulation, 200,000 draws", 2025, "",
                    "", s3(s["expected"]), s3(s["p10"]), cls, s3(s["net_t"] / 1e6), inc + "; pre-permit study money in two steps",
                    "no real operation; research permit only; decay measured for months, unpublished; permit odds are judgment",
                    "permission beyond research", src, "D on S,N,A"])
    for label, key, cls in (("central, permit given (class unproven)", "central: modal inputs, operating, permit given", "unproven"),
                            ("floor, every input favorable (class unproven)", "floor: briquettes, every input favorable", "unproven"),
                            ("paper floor, wet bales (class unproven)", "paper floor: wet bales, no drying (untested design)", "unproven")):
        tot, net = floors[key]
        led.append([route, label, "AI calculation", 2025, s3(tot * net / CO2_PER_DRY), s3(net / CO2_PER_DRY), s3(tot), s3(min(tot, floors["floor: briquettes, every input favorable"][0])), cls,
                    "0.1", inc, "PAPER CASE: assumes commercial permission, which does not exist, and decay as in months-long tests",
                    "drying, shipping and monitoring", src, "D on N,A"])
    write("ledger.csv", H, led)
    write("sources.csv", ["key", "url", "what_was_read", "date_opened", "status"],
          [[k, u, w, "2027-01-01", st] for k, u, w, st in SOURCES])
    for r in res:
        print(r)
    for r in thr:
        print(r)
    for r in floor_rows:
        print(r[:3])
    print("design dry t", round(DESIGN_DRY))

main()
