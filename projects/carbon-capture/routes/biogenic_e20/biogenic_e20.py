#!/usr/bin/env python3
"""Expected-cost (E20) study of storing fermentation CO2 (biogenic point source, NOT air capture).
2025 USD. Stdlib only, deterministic, no network. Writes plants.csv, costs.csv, expected.csv,
supply.csv, levers.csv, ledger.csv, sources.csv. Tags: [S] opened source, [D] derived,
[A] assumed, [U] search snippet or unopened."""
import bisect, csv, math, pathlib, random
from array import array

HERE = pathlib.Path(__file__).resolve().parent
N = 200_000
SEED = 20261231
DEFL = {2014: 91.500690, 2019: 98.3, 2022: 112.000017, 2023: 116.144258, 2025: 122.361625}   # as biogenic.py; 2019 [U]
def d25(x, year): return x * DEFL[2025] / DEFL[year]
CRF = 0.075                      # study convention: yearly charge as a share of capital
TRUST = 0.03                     # [A] return on a post-closure fund
ROUTE = "biogenic point source storage (fermentation CO2, not direct air capture)"

# ---------------------------------------------------------------- inventory
# cap = design capture t/y. capex in dollars of capex_year; None = not reported.
# fields: key, name, place, status, start, capacity, injected_record, capex_text, distance, formation,
#         sold_before, fuel_claim, tag, sources
PLANTS = [
 ("adm", "ADM Decatur (CCS2)", "IL, US", "injecting; paused Sep 2024 to Aug 2025", "2011 pilot; 2017",
  "1,000,000 [S]", "about 1 Mt 2011-14 and 3.8 Mt 2017 on, almost 5 Mt [S]; Class VI 2017-21 = 2.52 Mt [D]",
  "$165M capital; $208M total includes $43M of 2017-22 operation [S, DOE final report]", "on site [S]", "Mt. Simon", "not found [U]",
  "removal offered via Super6 [U]", "S", "adm_deck;epa_supply;first_note"),
 ("rte", "Red Trail Energy (Gevo North Dakota)", "Richardton ND, US", "injecting", "June 2022", "180,000 [S]",
  "about 180,000 captured, 157,592 net, Jun 2022-Jul 2023; 253,444 Aug 2023-Jan 2025 [S]; 112,602 Feb-Sep 2025 and 136,950 Jan-Sep 2026 [U]",
  "$38.5M capitalised for CCS in FY2022 [S, 10-K]; $39M incl. research [S, secondary]", "on own land, 2-mile flowline [S]", "Broom Creek, 6,380 ft",
  "no sale found; CO2 was vented [S]", "58% of net tonnes retired for low-carbon fuel markets, Aug 2023-Jan 2025 [S]; about 80% of carbon benefits in Q4 2025 [S, owner]", "S",
  "puro_2025;payne;rte10k22;gevo_call;rte_plan;gevo_snip"),
 ("bf", "Blue Flint (The Andersons, ex-Harvestone)", "Underwood ND, US", "injecting", "October 2023", "200,000 [S]",
  "29,961 to end 2023 [S]; about 200,000 a year since [S, slides as reported]", "$60M total, $34M systems [S, operator]",
  "3-mile flowline [S]", "Broom Creek, 4,708 ft", "not found [U]", "45Z and 45Q [S]", "S", "bf23;bf_plan;hlcp;nd_minutes;andersons"),
 ("gp", "Green Plains York, Central City, Wood River", "NE, US (Trailblazer to WY)", "shipping since late 2025",
  "Oct-Dec 2025", "800,000 guidance [U]", "no tonnage published", "about $130M total, compression and capture only [S, CEO]",
  "Trailblazer, 392 mi system [U]", "southeast Wyoming saline", "not found [U]", "45Z [S]", "S", "gpre_call;gp_herald"),
 ("adm_col", "ADM Columbus and other Trailblazer shippers", "NE and IA, US", "shipping since 2025", "2025",
  "line capacity over 10 Mt/y [U]", "no tonnage published", "not reported", "pipeline to WY", "southeast Wyoming saline",
  "not found [U]", "45Z / 45Q [U]", "U", "trail_snip"),
 ("pf", "PureField Ingredients", "Russell KS, US", "permit Apr 2026; reported injecting", "2026 [U]", "150,000 [S]",
  "no tonnage published", "not reported (permit cost estimates only)", "about 5 miles [S]", "Arbuckle, 3,450 ft",
  "not found [U]", "not found", "S", "pf_fact"),
 ("coop", "Co-op Ethanol Complex (FCL)", "Belle Plaine SK, Canada", "commissioned Nov 2026 [U]", "2026", "90,000 [U]",
  "no tonnage published", "C$16M grant; total not reported [U]", "nearby hub [U]", "not opened",
  "earlier plan sent CO2 to oil recovery [U]", "Canada CFR, 51% lower intensity [U]", "U", "coop_snip"),
 ("oe", "One Earth Energy", "Gibson City IL, US", "capture built; awaiting Class VI permit", "not yet", "521,000 [S]",
  "none", "about $59.5M spent on capture to date [U]", "5-mile pipeline [S]", "Mt. Simon", "not found [U]", "45Z [S]", "S",
  "oe_agri;oe_wglt;rex_snip"),
 ("mq", "Marquis", "Hennepin IL, US", "permit Apr 2026; under appeal [U]", "not yet", "1,000,000+ [U]", "none",
  "not reported", "on or near site [U]", "Mt. Simon", "not found [U]", "not found", "U", "mq_snip"),
 ("fr", "Front Range Energy", "Weld County CO, US", "permit Jul 2026 [U]", "not yet", "not found", "none", "not reported",
  "not found", "not found", "not found", "not found", "U", "fr_snip"),
 ("ca_co", "Carbon America Denova (Sterling + Yuma)", "CO, US", "Class VI applied Dec 2023 [U]", "not yet", "350,000 [U]",
  "none", "not reported", "shared well [U]", "not found", "not found", "not found", "U", "ca_snip"),
 ("ca_ne", "Carbon America Bridgeport Ethanol", "NE, US", "announced 2022; no later news", "not yet", "175,000 [U]",
  "none", "not reported", "under 20 miles [U]", "not found", "not found", "not found", "U", "ca_snip"),
 ("aem", "Aemetis Keyes and Riverbank", "CA, US", "development", "not yet", "1,400,000 target [U]", "none", "not reported",
  "not found", "not found", "not found", "California LCFS planned [U]", "U", "aem_snip"),
 ("dak", "Harvestone Dakota Spirit and Iroquois", "ND and IN, US", "building; 2027 and 2028 [U]", "not yet",
  "about 400,000 more [U]", "none", "not reported", "liquid CO2 shipped to Blue Flint formation [U]", "Broom Creek and Indiana",
  "not found", "45Z [U]", "U", "andersons"),
 ("fs", "FS Lucas do Rio Verde", "Mato Grosso, Brazil", "financed; injection planned 2026, not confirmed", "not confirmed",
  "423,000 [U]", "none", "about R$500M project, R$384M BNDES loan [U]", "on site [U]", "Parecis basin", "not found",
  "removal credits pre-sold [U]", "U", "fs_snip;fs_agfeed"),
 ("green", "Danish biogas plants into Greensand (BioCirc and others)", "Denmark", "offshore storage open Sep 2026 [U]", "2026",
  "32,500 first plant; store up to 400,000 [U]", "no tonnage published", "not reported per plant",
  "truck and ship [U]", "North Sea reservoir", "some biogas CO2 is sold [U]", "removal credits", "U", "gs_snip"),
 ("summit", "Summit Carbon Solutions network", "IA, NE, MN to WY", "not built; rerouted 2026 [U]", "not yet",
  "12-18 Mt/y [U]", "none", "$4.0bn (2022 filing) [S, first note]; $8.9bn [U]", "about 2,000 mi", "Wyoming saline (planned)",
  "not found", "45Z / 45Q", "U", "summit_snip;first_note"),
]
EOR = [  # oil recovery: NOT counted as storage
 ("Husky Lloydminster ethanol (Canada)", "about 250 t/day trucked to oil fields [U]"),
 ("Conestoga ethanol plants (Arkalon, Bonanza), Kansas", "CO2 to oil fields; not opened this session [U]"),
 ("Co-op Belle Plaine, earlier supply to Whitecap Weyburn", "earlier arrangement [U]"),
]

# ---------------------------------------------------------------- distributions
def tri(r, lo, mode, hi): return r.triangular(lo, hi, mode)
def logn(r, med, hi95): return med * math.exp(r.gauss(0, math.log(hi95 / med) / 1.6449))
def poisson(r, lam):
    l, k, p = math.exp(-lam), 0, r.random()
    while p > l:
        k += 1; p *= r.random()
    return k

# Plant models. q = design t/y. kind: how capital is known.
#  "rte": reported spend; "bf": reported total; "gp": reported compression/capture, T&S paid as a tariff;
#  "adm": reported project value; "one": full chain modelled from scaling; "conn": compression modelled, tariff.
MODELS = {
 "rte": dict(q=180_000, capex="rte", kwh=(175, 184, 197), util=(0.82, 0.94, 1.00), pisc="nd", nf=(0.86, 0.873, 0.90), poor=0.0),
 "bf":  dict(q=200_000, capex="bf", kwh=(100, 120, 150), util=(0.80, 0.92, 1.00), pisc="nd", nf=None, poor=0.05),
 "adm": dict(q=1_000_000, capex="adm", kwh=(95, 115, 135), util=(0.45, 0.55, 0.85), pisc="epa", nf=None, poor=0.0),
 "pf":  dict(q=150_000, capex="one", kwh=(100, 130, 185), util=(0.70, 0.90, 0.98), pisc="epa", nf=None, poor=0.10),
 "coop":dict(q=90_000, capex="one", kwh=(100, 130, 185), util=(0.70, 0.90, 0.98), pisc="nd", nf=None, poor=0.10),
 "oe":  dict(q=521_000, capex="one", kwh=(95, 115, 135), util=(0.70, 0.90, 0.98), pisc="epa", nf=None, poor=0.10),
 "mq":  dict(q=1_000_000, capex="one", kwh=(95, 115, 135), util=(0.65, 0.88, 0.98), pisc="epa", nf=None, poor=0.10),
 "gp":  dict(q=800_000, capex="gp", kwh=(95, 110, 130), util=(0.75, 0.90, 1.00), pisc=None, nf=None, poor=0.0),
 # paper case: one well taking 1 Mt/y on site, new design
 "hub": dict(q=1_000_000, capex="one", kwh=(95, 110, 125), util=(0.75, 0.90, 0.97), pisc="epa", nf=None, poor=0.10),
}

# share granted as applied, share granted with costly conditions; the rest refused or vacated
PERMIT = {"oe": (0.85, 0.10), "mq": (0.90, 0.07), "hub": (0.80, 0.15)}

LINES = ["capital", "labour_maintenance", "insurance_tax", "power", "consumables", "injection_monitoring",
         "post_injection_care", "financial_assurance", "land_pore_space", "registry", "decommissioning",
         "remediation", "transport_storage_fee"]

def draw(r, key, common):
    """All unknowns for one plant in one possible world. common = shared market factors."""
    m = MODELS[key]; q = m["q"]; kind = m["capex"]; x = {}
    if kind == "rte":
        r.random()                                                     # keeps the draw sequence of the first version
        base = 38.5e6                                                  # capitalised for CCS in FY2022, 10-K [S]
        x["capex"] = d25(base, 2022) + 1e6 * tri(r, 0, 3, 8)          # characterisation paid by research funds [A]
    elif kind == "bf":
        x["capex"] = d25(60e6, 2023) * tri(r, 0.95, 1.00, 1.15)
    elif kind == "adm":
        # $208.3M in the final report is capital AND 2017-22 operation; capital is $165.2M, of which $141.9M
        # without donated software and a training building (Table 1 [S]); 2014 dollar year [A]
        x["capex"] = d25(165.15e6, 2014) * tri(r, 0.86, 0.93, 1.00)
    elif kind == "gp":
        x["capex"] = 130e6 * tri(r, 0.97, 1.00, 1.15)
    else:  # scaled from reported plants: $240 per t/y at 200,000 t/y, size exponent 0.65
        x["capex"] = q * 240 * (q / 200_000) ** -0.35 * common["capex"] * logn(r, 1.0, 1.30)
    x["om"] = tri(r, 0.02, 0.035, 0.06)
    x["instax"] = tri(r, 0.01, 0.02, 0.03)
    x["kwh"] = tri(r, *m["kwh"])
    x["price"] = common["price"]
    x["cons"] = tri(r, 0.2, 0.5, 1.0)
    x["mon"] = 1e6 * tri(r, 0.3, 0.6, 1.3) * (q / 180_000) ** 0.3
    if m["pisc"] == "nd":
        x["pisc"] = 1e6 * tri(r, 2, 5, 14) * (q / 180_000) ** 0.5       # 10 years of care
    elif m["pisc"] == "epa":
        x["pisc"] = 14.3e6 * (q / 150_000) ** 0.5 * logn(r, 1.0, 1.7)   # 50 years, PureField estimate
    else:
        x["pisc"] = 0.0
    x["emerg"] = 16.7e6 * (q / 150_000) ** 0.3 if m["pisc"] else 0.0    # emergency + corrective action
    x["fa_fee"] = tri(r, 0.005, 0.015, 0.04)
    x["land"] = tri(r, 0.25, 1.0, 2.5)
    x["reg"] = tri(r, 0.5, 1.2, 3.0)
    u = r.random()
    x["years"] = 12 if u < 0.2 else (20 if u < 0.9 else 30)
    hz = tri(r, 0.01, 0.04, 0.10) if m["pisc"] else 0.0
    x["n_inc"] = min(poisson(r, hz * x["years"]), int(x["years"] / 2)) if hz else 0
    x["inc_cost"] = 1e6 * tri(r, 1, 4, 15)
    x["util"] = tri(r, *m["util"])
    if r.random() < m["poor"]:
        x["util"] *= 0.6                                               # weak well or capture train
    x["fee"] = common["tariff"] if kind == "gp" else 0.0
    if m["nf"]:
        x["nf"] = tri(r, *m["nf"])
    else:
        x["nf"] = 1 - x["kwh"] * common["grid"] / 1000 - tri(r, 0.005, 0.01, 0.025)
    if key in ("rte", "bf"):   # Red Trail's filings imply $66-95/MWh ($12-18 per t captured, ../hub_e20) [D]
        x["price"] = common["price"] + 9
    if kind == "adm":          # running cost as reported (Table 1 [S]) in place of assumed upkeep and monitoring
        v = common["ops_r"]
        hist = 0.0 if v.random() < 0.10 else tri(v, 95, 113, 136) * tri(v, 50, 62, 75) / 1000 * 515878
        x["om_usd"] = (38022467 / 5.48 - hist) * 1.213                  # compression, pipeline, substation, management
        x["mon"] = 4592193 / 5.48 * 1.213                              # injection, seismic, monitoring
        x["cons"] = 0.0                                                 # inside the reported operation
        # outside Table 1: the older compressor that shares the load, and repairs after 2022 [A, as ../hub_e20]
        x["capex"] += 30.5e6 * v.random() + 1e6 * tri(v, 3, 8, 20)
    x["refused"] = False
    if key in PERMIT:                                                  # permit outcome is averaged [A]
        ok, costly = PERMIT[key]
        u = r.random()
        if u > ok + costly:
            x["refused"] = True
            x["util"] = 0.0
        elif u > ok:
            x["capex"] *= 1.10
            x["mon"] *= 1.5
    return x

OPS_R = random.Random(SEED + 7)       # separate stream, so other plants' draws keep their sequence

def common_draw(r):
    return dict(price=tri(r, 45, 67, 100), grid=tri(r, 0.20, 0.55, 0.85),
                capex=logn(r, 1.0, 1.20), tariff=tri(r, 12, 20, 35), ops_r=OPS_R)

def evaluate(x, q, lever=None, crf=CRF):
    """Yearly cost lines ($), gross tonnes, net tonnes. lever = dict of design changes."""
    lv = lever or {}
    qq = lv.get("q", q)
    capex = x["capex"] * lv.get("capex_mult", 1.0)
    if qq != q:
        capex *= (qq / q) ** 0.65
    s = qq / q
    years = x["years"]
    util = x["util"] * (1 - 0.9 * x["n_inc"] / years)
    t = qq * util
    sink = TRUST / ((1 + TRUST) ** years - 1)
    kwh = lv.get("kwh", x["kwh"])
    price = lv.get("price", x["price"])
    mon = x["mon"] * s ** 0.3 * lv.get("mon_mult", 1.0)
    pisc = x["pisc"] * s ** 0.5 * lv.get("mon_mult", 1.0) * lv.get("pisc_mult", 1.0)
    emerg = x["emerg"] * s ** 0.3 * lv.get("pisc_mult", 1.0)
    share = lv.get("well_share", 1.0)
    fa_fee = lv.get("fa_fee", x["fa_fee"])
    om = x["om"] * capex
    if capex and om < 0.5e6:
        om = 0.5e6                                                     # floor for staff [A]
    om = x.get("om_usd", om)
    lines = (crf * capex, om, x["instax"] * capex, kwh * price / 1000 * t, x["cons"] * t,
             mon * share if x["pisc"] else 0.0, pisc * sink * share,
             fa_fee * (pisc + emerg) * share, x["land"] * t, lv.get("reg", x["reg"]) * t,
             0.07 * capex * sink, x["n_inc"] * x["inc_cost"] / years * share,
             x["fee"] * lv.get("fee_mult", 1.0) * t)
    nf = x["nf"]
    if "kwh" in lv:
        nf = 1 - (1 - x["nf"]) * kwh / x["kwh"]
    return lines, t, t * nf

# ---------------------------------------------------------------- statistics
def sig(v, n=3):
    if v is None or math.isinf(v):
        return "no removal"
    if v == 0:
        return "0"
    return "%.*f" % (max(0, n - 1 - int(math.floor(math.log10(abs(v))))), round(v, n - 1 - int(math.floor(math.log10(abs(v))))))

def stats(cost, net):
    exp = sum(cost) / sum(net)
    per = sorted((c / n if n > 0 else math.inf) for c, n in zip(cost, net))
    L = len(per)
    share = lambda v: bisect.bisect_right(per, v) / L
    return dict(expected=exp, p10=per[int(0.10 * L)], median=per[L // 2], p90=per[int(0.90 * L)],
                le20=share(20), le30=share(30), le50=share(50), le75=share(75), le100=share(100),
                tonnes=sum(net) / L, nonet=sum(1 for n in net if n <= 0) / L)

LEVERS = [
 ("base", {}),
 ("gas compression, no liquefaction (power 115 kWh/t, capital -15%)", dict(kwh=115, capex_mult=0.85)),
 ("power at $35/MWh", dict(price=35)),
 ("standard skids: capital -25% [A]", dict(capex_mult=0.75)),
 ("one well shared by three plants (well costs x 1/3)", dict(well_share=1 / 3)),
 ("monitoring and post-injection care halved", dict(mon_mult=0.5)),
 ("financial assurance by own balance sheet (0.25% fee)", dict(fa_fee=0.0025, pisc_mult=1.0)),
 ("no registry fee (labelled column only)", dict(reg=0.0)),
 ("five times the size (scale exponent 0.65)", dict(qmult=5)),
]

def main():
    r = random.Random(SEED)
    keys = list(MODELS)
    res = {k: (array("d"), array("d")) for k in keys}
    tot = {k: [0.0] * len(LINES) for k in keys}
    gsum = dict.fromkeys(keys, 0.0); nsum = dict.fromkeys(keys, 0.0); capsum = dict.fromkeys(keys, 0.0)
    # levers: every 4th draw (50,000), common random numbers, one at a time then all together
    plans = {}
    for k in ("rte", "hub"):
        q = MODELS[k]["q"]; allin = {}; plan = []
        for name, d in LEVERS:
            d2 = dict(d)
            if "qmult" in d2:
                d2 = dict(q=q * d2.pop("qmult"))
            plan.append((name, d2))
            if name != "base" and "registry" not in name:
                if k == "hub" and ("five times" in name or "gas compression" in name or "shared" in name):
                    continue        # already in the design, or impossible for one full well
                allin.update(d2)
        if k == "rte":
            allin["capex_mult"] = 0.85 * 0.75
            allin["kwh"] = 115
        plan.append(("ALL of the above except removing the registry fee", allin))
        plans[k] = plan
    lsum = {k: [[0.0, 0.0, 0.0] for _ in plans[k]] for k in plans}     # cost, net, capital
    le20_all = dict.fromkeys(plans, 0)
    for i in range(N):
        c = common_draw(r)
        for k in keys:
            x = draw(r, k, c)
            q = MODELS[k]["q"]
            lines, t, nt = evaluate(x, q)
            res[k][0].append(sum(lines)); res[k][1].append(nt)
            tot[k] = [a + b for a, b in zip(tot[k], lines)]
            gsum[k] += t; nsum[k] += nt; capsum[k] += lines[0] / CRF
            if k in plans and i % 4 == 0:
                for j, (name, d) in enumerate(plans[k]):
                    ll, tt, nn = evaluate(x, q, d)
                    z = lsum[k][j]; z[0] += sum(ll); z[1] += nn; z[2] += ll[0] / CRF
                    if name.startswith("ALL") and sum(ll) <= 20 * nn:
                        le20_all[k] += 1
    perlines = {k: (tot[k], gsum[k], nsum[k]) for k in keys}
    pstat = {k: stats(*res[k]) for k in keys}

    def pool(ks):
        cost = [sum(v) for v in zip(*(res[k][0] for k in ks))]
        net = [sum(v) for v in zip(*(res[k][1] for k in ks))]
        return stats(cost, net)

    DEPLOY = [
        ("1 best documented plant: Red Trail", ["rte"]),
        ("2a on-site or <=50 km, injecting with reported capital: Red Trail, Blue Flint, ADM", ["rte", "bf", "adm"]),
        ("2b on-site or <=50 km, all seven built or permitted sites", ["rte", "bf", "adm", "pf", "coop", "oe", "mq"]),
        ("3 pipeline network: Green Plains three plants on Trailblazer", ["gp"]),
        ("paper case: one new 1 Mt/y well on site", ["hub"]),
    ]
    dstat = [(n, ks, pool(ks)) for n, ks in DEPLOY]

    with open(HERE / "expected.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["case", "plants", "expected_usd_per_net_t", "p10", "median", "p90", "share_le20", "share_le30",
                    "share_le50", "share_le75", "share_le100", "share_no_net_removal", "mean_net_t_per_yr"])
        for n, ks, s in dstat + [("plant " + k, [k], pstat[k]) for k in keys]:
            w.writerow([n, "+".join(ks)] + [sig(s[f]) for f in ("expected", "p10", "median", "p90")]
                       + ["%.3f" % s[f] for f in ("le20", "le30", "le50", "le75", "le100", "nonet")] + [sig(s["tonnes"])])

    with open(HERE / "costs.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["plant", "line", "basis", "usd_per_gross_t", "usd_per_net_t"])
        rep = {"rte": "reported spend (capital) and audited power", "bf": "reported total investment",
               "adm": "reported project value", "gp": "reported capital; fee assumed",
               "pf": "modelled", "coop": "modelled", "oe": "modelled", "mq": "modelled", "hub": "paper"}
        for k in keys:
            tot, g, nt = perlines[k]
            for name, v in zip(LINES, tot):
                basis = rep[k] if name == "capital" else ("audited kWh/t; price assumed" if (k == "rte" and name == "power") else "assumed")
                if k == "adm" and name in ("labour_maintenance", "injection_monitoring"):
                    basis = "reported operation, DOE final report; modelled power taken out of upkeep"
                if name == "transport_storage_fee":
                    basis = "ASSUMED: fee not public, no source"
                if name == "post_injection_care" and k in ("pf", "mq", "oe", "hub", "adm"):
                    basis = "scaled from EPA-reviewed estimate (PureField)"
                w.writerow([k, name, basis, "%.2f" % (v / g), "%.2f" % (v / nt)])
            w.writerow([k, "TOTAL", "", "%.2f" % (sum(tot) / g), "%.2f" % (sum(tot) / nt)])

    # capital-charge sensitivity (yearly cost is linear in the charge)
    sens = []
    for k in ("rte", "bf", "gp", "hub"):
        for lab, c in (("5%", 0.05), ("7.5%", 0.075), ("9.8% (7.5% interest, 20 y)", 0.0981), ("12.5%", 0.125)):
            sens.append((k, lab, (sum(perlines[k][0]) + (c - CRF) * capsum[k]) / nsum[k]))
    lev = []
    for k in plans:
        for (name, d), z in zip(plans[k], lsum[k]):
            lev.append((k, name, z[0] / z[1]))
        z = lsum[k][-1]
        lev.append((k, "ALL, share of draws <= $20", le20_all[k] / (N // 4)))
        lev.append((k, "ALL, and capital charge 5%", (z[0] - 0.025 * z[2]) / z[1]))
    tot_gp, g_gp, n_gp = perlines["gp"]                                # transport and storage fee fixed
    for f in (0, 10, 28.7, 35, 45):                                    # 28.7 = mean of the blind rebuild's 14-27-45
        lev.append(("gp", "transport and storage fee fixed at $%g per t (ASSUMED)" % f,
                    (sum(tot_gp) - tot_gp[LINES.index("transport_storage_fee")] + f * g_gp) / n_gp))
    with open(HERE / "levers.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["plant", "change", "expected_usd_per_net_t"])
        for k, n, v in lev:
            w.writerow([k, n, sig(v)])
        for k, n, v in sens:
            w.writerow([k, "capital charge " + n, sig(v)])

    # supply at E20
    groups = [("reported capital", ["rte", "bf", "adm", "gp"]), ("PAPER, not supply: adds sites with modelled capital", ["rte", "bf", "adm", "gp", "pf", "coop", "oe", "mq"])]
    sup = []
    for lab, ks in groups:
        for thr in (20, 30, 50, 75, 100):
            inc = [k for k in ks if pstat[k]["expected"] <= thr]
            sup.append((lab, thr, "+".join(inc) or "none", sum(pstat[k]["tonnes"] for k in inc)))
    with open(HERE / "supply.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["set", "expected_cost_at_or_below", "plants", "net_t_per_yr"])
        for lab, thr, p, t in sup:
            w.writerow([lab, thr, p, sig(t) if t else "0"])

    with open(HERE / "plants.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["key", "name", "location", "status", "start", "capture_capacity_t_per_yr", "tonnes_injected",
                    "reported_capital", "plant_to_well", "formation", "co2_sold_before", "fuel_claim", "tag", "source_keys"])
        for p in PLANTS:
            w.writerow(p)
        for name, note in EOR:
            w.writerow(["EOR-not-counted", name, "", note] + [""] * 10)

    cols = ["route", "variant", "evidence_class", "basis_year", "gross_cost_usd_per_t", "net_factor",
            "net_cost_usd_per_net_t", "lowest_credible_usd_per_net_t", "durability_class",
            "scale_mt_per_yr_at_that_cost", "items_included", "items_missing", "binding_constraint", "source_keys", "tag"]
    inc_txt = ("capital; labour; maintenance; insurance and tax; power; consumables; monitoring; post-injection care; "
               "financial assurance; land and pore space; registry; decommissioning; remediation; transport/storage")
    miss = {"1": "land-use effects of corn; no audited total cost; running costs assumed; 58% (to Jan 2025) to about 80% (Q4 2025) also used in fuel markets",
            "2a": "ADM value includes research; Blue Flint power not measured; fuel-market claims",
            "2b": "four sites have modelled capital; two not yet injecting",
            "3 ": "transport and storage fee not public (assumed); actual tonnage not published",
            "pa": "PAPER CASE: no such new plant has been priced or built"}
    with open(HERE / "ledger.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(cols)
        for n, ks, s in dstat:
            gross = sum(res_g for res_g in (sum(perlines[k][0]) for k in ks)) / sum(perlines[k][1] for k in ks)
            nf = sum(perlines[k][2] for k in ks) / sum(perlines[k][1] for k in ks)
            w.writerow([ROUTE, "expected (E20) " + n, "AI Monte Carlo on reported and assumed inputs", 2025, sig(gross),
                        "%.3f" % nf, sig(s["expected"]), sig(s["p10"]), "A", sig(s["tonnes"] / 1e6),
                        inc_txt, miss[n[:2].strip() if n[:2].strip() in miss else n[:2]],
                        "capital and power of compressing or liquefying, at plant scale", "puro_2025;bf_plan;hlcp;gpre_call;pf_fact;rte_plan", "D"])

    SRC = [
     ("adm_final", "https://www.osti.gov/servlets/purl/2315702", "Table 1 (page image): $208.3M is capital plus $43.1M operation; Table 2 yearly tonnes (1 Jan 2027)", "opened"),
     ("puro_2025", "https://carbonmeld.com/docs/red-trail-energy-llc-e3a0d8/7a2c1b17083c044d.pdf", "Red Trail output audit, Puro, 27 Feb 2025: tables 2 and 4, allocation text", "opened"),
     ("rte_plan", "https://www.epa.gov/system/files/documents/2022-04/rtemrvplan.pdf", "MRV plan: 180,000 t/y, 20 y injection, 10 y care, 2-mile flowline", "opened"),
     ("bf_plan", "https://www.epa.gov/system/files/documents/2023-06/bfscmrvplan.pdf", "project description: 200,000 t/y, 3-mile flowline, 20 y + 10 y", "opened"),
     ("bf23", "https://www.epa.gov/system/files/documents/2024-10/2023_blue_flint_sequester_company_llc_mrv_report.pdf", "2023 report: 29,960.82 t", "opened"),
     ("rte22", "https://www.epa.gov/system/files/documents/2023-09/2022_Red_Trail_Energy_MRV_Report.pdf", "monitoring narrative, no tonnage", "opened"),
     ("rte23", "https://www.epa.gov/system/files/documents/2024-10/2023_red_trail_energy_llc_mrv_report.pdf", "monitoring narrative, no tonnage", "opened"),
     ("adm23", "https://www.epa.gov/system/files/documents/2024-10/2023_archer_daniels_midland_co_mrv_report.pdf", "vented and leaked amounts; no injected total", "opened"),
     ("adm_deck", "https://www.rite.or.jp/news/events/pdf/1-2_Greenberg.pdf", "almost 5 Mt; pause; 2,670-3,940 t migrated", "opened"),
     ("epa_supply", "https://www.epa.gov/ghgreporting/supply-underground-injection-and-geologic-sequestration-carbon-dioxide", "Class VI tonnes 2016-2023", "opened"),
     ("epa_rr", "https://www.epa.gov/ghgreporting/subpart-rr-geologic-sequestration-carbon-dioxide", "list of approved MRV plans", "opened"),
     ("hlcp", "https://ndlegis.gov/sites/default/files/committees/68-2023/25.5134.02000presentation1150.pdf", "Blue Flint $34M systems, about $60M project", "opened"),
     ("nd_minutes", "https://ndlegis.gov/assembly/68-2023/interim/25-5134-03000-meeting-minutes.pdf", "total investment $60 million", "opened"),
     ("rte10k22", "https://www.sec.gov/Archives/edgar/data/1359687/000135968722000020/rte-20220930.htm", "Red Trail 10-K FY2022: capitalized $38.5 million in assets related to the CCS Project; no CCS running cost (opened by the checker)", "opened"),
     ("rte10k24", "https://www.sec.gov/Archives/edgar/data/1359687/000135968725000002/rte-20240930.htm", "Red Trail 10-K FY2024: closure obligation $1,002,032; no CCS running cost (opened by the checker)", "opened"),
     ("gpre10k", "https://www.sec.gov/Archives/edgar/data/1309402/000130940226000019/gpre-20251231.htm", "Green Plains 10-K FY2025: capacities 120, 120, 60 mmgy; carbon equipment liabilities $104.2M; no transport or storage fee in the parts read (opened by the checker)", "opened"),
     ("gevo_call", "https://www.fool.com/earnings/call-transcripts/2026/03/05/gevo-gevo-q4-2025-earnings-call-transcript", "In Q4, about 80% of our carbon benefits remained attached to ethanol gallons; 173,000 t in 2025 (opened by the checker)", "opened"),
     ("payne", "https://payneinstitute.mines.edu/largest-ccs-vcm-credit-issuance-to-date/", "$39M; 180,000 t", "opened"),
     ("eerc_2019", "https://www.trimeric.com/assets/pages-from-1631156-red-trail-subtask-1.3-final-report.pdf", "liquefaction $19.77M installed; 153.6 kWh/t", "opened"),
     ("eerc_2017", "https://www.trimeric.com/assets/pages-from-1899941-red-trail-energy-final-report.pdf", "injection-grade $13.1M, 111.8 kWh/t", "opened"),
     ("eerc_ghgt", "https://www.osti.gov/servlets/purl/1960760", "Table 2: liquefaction TASC $35.8M, $35/t captured", "opened"),
     ("eco", "https://www.ecoengineers.us/wp-content/uploads/2024/03/EcoEngineers-Red-Tail-Case-Study-Website.pdf", "Class VI portion estimated $30M", "opened"),
     ("pf_fact", "https://www.epa.gov/system/files/documents/2026-01/pcc-fact-sheet_2025-12_final.pdf", "150,000 t/y; 5 miles; financial responsibility amounts", "opened"),
     ("gpre_call", "https://s201.q4cdn.com/120229500/files/doc_events/2025/Nov/19/Stephens_GPRE_FS-Chat-Webcast-Transcript-Final.pdf", "about $130 million, 9% over 12 years", "opened"),
     ("gp_herald", "https://carbonherald.com/green-plains-activates-carbon-capture-at-all-nebraska-ethanol-plants/", "three plants operating; no tonnage", "opened"),
     ("andersons", "https://uk.investing.com/news/stock-market-news/andersons-q3-2026-slides-record-profit-915m-acquisition-93CH-4957154", "Harvestone sequestration 200,000 t now, 597,000 future", "opened"),
     ("oe_wglt", "https://www.wglt.org/local-news/2026-10-16/one-earth-energy-scales-back-proposed-carbon-capture-proposal-in-eastern-mclean-county", "one well, 5-mile line", "opened"),
     ("oe_agri", "https://www.agrinews-pubs.com/business/2025/12/17/ethanol-plant-plans-future-expansion/", "521,000 t/y; expansion", "opened"),
     ("gevo_cdr", "https://gevo.com/product/carbon-dioxide-removal/", "180,000 t/y; 378,000 credits", "opened"),
     ("fs_agfeed", "https://agfeed.com.br/esg/fs-acerta-venda-futura-de-creditos-de-carbono-e-preve-beccs-para-2026/", "July 2026 target; 423,000 per year", "opened"),
     ("first_note", "../biogenic/README.md", "earlier figures for ADM value and Summit", "opened"),
     ("gevo_snip", "https://investors.gevo.com/static-files/8cedd914-9418-4e6b-9d3f-0fb4db9b835b", "403; tonnes by quarter seen in search summaries only", "could_not_open"),
     ("gevo_gnw", "https://www.globenewswire.com/news-release/2026/11/10/3400173/23976/en/gevo-reports-record-third-quarter-2026-financial-results.html", "403", "could_not_open"),
     ("dmr", "https://www.dmr.nd.gov/dmr/oilgas/ClassVI", "no answer (two tries on two files of this site)", "could_not_open"),
     ("regs", "https://downloads.regulations.gov/EPA-R05-OW-2026-6569-0297/content.pdf", "403", "could_not_open"),
     ("rex_ir", "https://investors.rexamerican.com/node/13051/html", "403", "could_not_open"),
     ("rex_snip", "search summaries of REX filings", "$59.5M on sequestration", "could_not_open"),
     ("gasworld", "https://www.gasworld.com/story/agricultural-company-launches-ccs-operations-at-kansas-ethanol-plant/2256122.article/", "403", "could_not_open"),
     ("kxnet", "https://www.kxnet.com/news/local-news/underwood-ethanol-plant-now-has-multi-million-dollar-carbon-capture-and-storage-facility-one-of-first-in-nation/", "403", "could_not_open"),
     ("agribiz", "https://www.theagribiz.com/empresas/bioenergia/bndes-libera-384-milhoes-para-projeto-de-estocagem-de-carbono-da-fs", "403", "could_not_open"),
     ("coop_snip", "https://westcentralonline.com/articles/carbon-capture-project-brings-major-emissions-reductions-to-belle-plaine", "405; figures from search summaries", "could_not_open"),
     ("trail_snip", "search summaries", "Trailblazer shippers", "could_not_open"),
     ("mq_snip", "search summaries", "Marquis permit", "could_not_open"),
     ("fr_snip", "search summaries", "Front Range permit", "could_not_open"),
     ("ca_snip", "search summaries", "Carbon America", "could_not_open"),
     ("aem_snip", "search summaries", "Aemetis", "could_not_open"),
     ("fs_snip", "search summaries", "R$500M, R$384.3M", "could_not_open"),
     ("gs_snip", "search summaries", "Greensand", "could_not_open"),
     ("summit_snip", "search summaries", "Summit reroute", "could_not_open"),
    ]
    with open(HERE / "sources.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["key", "url", "what_was_read", "date_opened", "status"])
        for k, u, wr, st in SRC:
            w.writerow([k, u, wr, "2026-12-31", st])

    for n, ks, s in dstat:
        print(n, {k: sig(v) for k, v in s.items()})
    for k in keys:
        tot, g, nt = perlines[k]
        print(k, "exp", sig(pstat[k]["expected"]), "p10", sig(pstat[k]["p10"]), "p90", sig(pstat[k]["p90"]), "gross", sig(sum(tot) / g),
              "nf %.3f" % (nt / g), "t", sig(pstat[k]["tonnes"]), " ".join("%s=%.1f" % (a[:6], v / nt) for a, v in zip(LINES, tot) if v))
    for row in lev: print(row[0], row[1], sig(row[2]))
    for row in sens: print(row[0], row[1], sig(row[2]))
    for row in sup: print(row)
    # measured checks
    print("RTE kWh/t audited %.1f; net factor audited %.3f; t/y %.0f; LCFS share %.2f" % (46733e3 / 253444, 221264 / 253444, 253444 / 1.5, 128653 / 221265))
    print("Class VI 2017-2023 t", 506650 + 525002 + 519780 + 521581 + 443928 + 510544 + 738770, "ADM 2017-21", 506650 + 525002 + 519780 + 521581 + 443928)
    print("RTE documented injected to Jan 2025 [S]", 180000 + 253444, "with [U] 2025-26", 180000 + 253444 + 112602 + 136950)

main()
