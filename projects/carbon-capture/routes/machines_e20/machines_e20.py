#!/usr/bin/env python3
"""Expected (E20) cost of a capture machine with underground storage (class A).
Standard library, deterministic (seed 20261231), no network. Writes every CSV in this folder.
2025 USD per net tonne, capital charged at 7.5 % a year, no credits or revenue.
Tags: S source opened 1 Jan 2027, N sibling note, D derived, A assumed, U unverified.
AI desk model; nothing measured by us; no expert review."""
import csv, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
SEED, N = 20261231, 200_000
CRF = 0.075
IDC = 1.0556 ** 1.5 - 1          # three-year build, as in the machine reconciliations [N]
SFF = 0.0556 / (1.0556 ** 25 - 1)
OP19 = 128.893 / 103.979         # 2019 -> 2025 deflator, basis/indices.csv [N]

def read(*p):
    with open(os.path.join(HERE, *p), newline="") as f:
        return list(csv.DictReader(f))

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)

def sig(x, n=3):
    if x is None or x == math.inf:
        return "no removal"
    if x == 0:
        return "0"
    d = n - 1 - int(math.floor(math.log10(abs(x))))
    v = round(x, d)
    return str(int(v)) if v == int(v) else str(v)

# ------------------------------------------------------------------ inputs restated from last night's notes
def lines(folder):
    """cells 'line: X' of replication/<folder>/quote.csv, by case [N]; $ per net tonne."""
    out, tot = {}, {}
    for r in read("..", "replication", folder, "quote.csv"):
        item = r["item"].strip()
        val = r.get("usd_2025_per_net_t") or r.get("value_2025_usd_per_net_t_unless_noted")
        if item.startswith("line: "):
            out.setdefault(r["case"], {})[item[6:]] = float(val)
        if item == "RECONCILED all-in, class A":
            tot[r["case"]] = float(val)
    return out, tot

HL, HT = lines("reconcile_machine")
AL, AT = lines("reconcile_amine")
NF_H = dict(documented=0.90, central=0.90, best=0.94)   # reconcile_machine/reconcile.py NF_R
NF_A = dict(central=0.90, best=0.95)                    # reconcile_amine/reconcile.py NF
H_CAP = ["contactor capital", "other plant capital", "tax and insurance", "interest during construction",
         "owner's costs", "decommissioning", "interest on compressor and owner's costs"]
H_OM = ["O&M, sorbent, water", "land"]
H_EN = ["gas", "power, air side", "power, rest"]
A_CAP = ["contactor and chamber", "fans, vacuum pump, condenser (equipment)", "balance of plant",
         "interest during construction", "contingency and owner's costs",
         "interest on compressor and owner's costs", "decommissioning"]
A_OM = ["labor, upkeep, tax, insurance", "water and land"]
A_EN = ["power for fans and vacuum", "heat, with heat pump in central"]
restate = []
for design, L, T in (("hydroxide and kiln", HL, HT), ("solid amine", AL, AT)):
    for case in ("documented", "central", "best"):
        if case in L:
            s = sum(L[case].values())
            assert abs(s - T[case]) < 0.6, (design, case, s, T[case])
            restate.append([design, case, sig(s), "sum of 'line:' cells, replication/reconcile_%s/quote.csv" % ("machine" if design[0] == "h" else "amine"), "N"])
        else:
            restate.append([design, case, sig(T[case]), "total only: reconcile_amine/quote.csv 'RECONCILED all-in, class A'", "N"])
write("restated.csv", ["design", "case", "usd_per_net_t", "cell", "tag"], restate)

def per_gross(L, nf, case, keys):
    return sum(L[case][k] for k in keys) * nf[case]

# ------------------------------------------------------------------ distributions
# name: (low, mode, high, tag, source or reason)
HYD1 = {  # first hydroxide-and-kiln plant ordered today, 500,000 t/y gross nameplate
 "K": (1700, 3200, 4500, "S,A", "installed capital $/(t/yr gross): STRATOS $1.8bn for 500,000 t/y = 3,600 (S energyintel, N eenews); low = study's documented early plant; high 25 % above STRATOS"),
 "delay": (0, 1, 2.5, "S,A", "years of delay carried as extra interest: STRATOS planned end-2024, full start-up about end-2026"),
 "u": (0.35, 0.70, 0.90, "A", "steady gross capture / nameplate: design assumes 0.9 (Keith 2018); operating air plants deliver 0.4 or less; no hydroxide data"),
 "om": (0.025, 0.04, 0.055, "N,A", "labor, upkeep, tax, insurance, chemicals as share of capital a year; US laboratory 4.1 % (reconcile_amine)"),
 "emult": (1.0, 1.3, 2.0, "S,A", "energy use / design: Mammoth 5-6 MWh/t against about 2.65 planned (other technology)"),
 "gas": (3.0, 3.5, 6.0, "N,A", "$/GJ: Keith 3.5, US laboratory 4.19"),
 "power": (35, 67, 90, "N,A", "$/MWh: NETL low and central (replication/ancillary); hub_e20 industrial about 78"),
 "carbon": (0.02, 0.10, 0.37, "A", "t CO2/MWh of purchased power; operator picks a low-carbon site"),
 "chain": (12, 24, 35, "N,A", "compression, pipeline, storage $/t stored at design flow, replication/ancillary 17-39 less compressor capital already inside K"),
 "mrv": (2.0, 3.5, 7.0, "N", "monitoring and registry $/net t: replication/ancillary fees 1-3, mrv note 2.4-5.7"),
 "extra": (0, 8, 32, "N,A", "extra make-up chemicals $/t: US laboratory's KOH and limestone (reconcile_machine)"),
}
SOR1 = {  # first solid-sorbent plant ordered today, 36,000 t/y gross nameplate (Mammoth size)
 "K": (1500, 3500, 8300, "S,N,A", "low = US laboratory model (reconcile_amine); Hinwil 3,300-4,400 (N press); Mammoth low-triple-digit millions / 36,000 t = up to 8,300 (S canarymedia)"),
 "delay": (0, 1, 2.5, "S,A", "Mammoth's build-out halted at 12 of 72 containers"),
 "u": (0.20, 0.50, 0.85, "S,A", "Mammoth about 0.4 of installed net design (D from S); all Iceland output, Orca included, under 0.25 of Orca nameplate (heimildin)"),
 "om": (0.025, 0.04, 0.055, "N,A", "as above"),
 "emult": (1.0, 1.5, 3.0, "S,A", "x 878 kWh/t (fans plus heat pump, reconcile_amine central); Mammoth 5,000-6,000 kWh/t (S heimildin)"),
 "power": (35, 67, 90, "N,A", "$/MWh"),
 "carbon": (0.02, 0.05, 0.37, "A", "t CO2/MWh"),
 "kg": (3.0, 7.5, 14.0, "N", "sorbent use kg/t: 3-7.5 from developer data, 2.3-14 published (reconcile_amine)"),
 "price": (15, 27, 50, "N", "sorbent $/kg, 2019 dollars"),
 "chain": (25, 60, 100, "N,A", "compression to storage $/t at 36,000-100,000 t/y: ancillary 59-124 at 100,000 t; low end if a shared hub takes it"),
 "mrv": (3.0, 6.0, 12.0, "N,A", "small-plant fees (replication/ancillary 8-17 with monitoring at 100,000 t)"),
}
P_NEVER = 0.15      # [A] chance a first plant never reaches steady operation; sunk capital, no tonnes
P_NEVER_N = 0.02    # [A] nth plant
RHO = 0.5           # [A] one 'troubled project' factor moves capital, delay, use and energy together
LOAD = {"K": 1, "delay": 1, "u": -1, "emult": 1}

def inv_tri(p, lo, mode, hi):
    f = (mode - lo) / (hi - lo)
    if p < f:
        return lo + math.sqrt(p * (hi - lo) * (mode - lo))
    return hi - math.sqrt((1 - p) * (hi - lo) * (hi - mode))

def Phi(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))

def draws(spec, p_never, n=N, seed=SEED):
    rng = random.Random(seed)
    out = []
    a, b = math.sqrt(RHO), math.sqrt(1 - RHO)
    for _ in range(n):
        z = rng.gauss(0, 1)
        d = {}
        for k, v in spec.items():
            if k in LOAD:
                p = Phi(a * LOAD[k] * z + b * rng.gauss(0, 1))
            else:
                p = rng.random()
            d[k] = inv_tri(p, *v[:3])
        d["dead"] = rng.random() < p_never
        d["spent"] = inv_tri(rng.random(), 0.5, 1.0, 1.0001)
        out.append(d)
    return out

def fixed(spec, which):
    """which: 'best', 'central', 'worst'."""
    d = {}
    for k, v in spec.items():
        if which == "central":
            d[k] = v[1]
        else:
            lo_good = k not in ("u", "nf")
            d[k] = v[0] if (which == "best") == lo_good else v[2]
    d["dead"], d["spent"] = False, 1.0
    return d

# ------------------------------------------------------------------ models: yearly cost and net t per t/yr of nameplate
def capital_yr(d):
    cap = d["K"] * (1 + IDC) * (1 + 0.0556 * d["delay"])
    return cap * CRF + cap * 0.10 * SFF

def first_hyd(d):
    cy = capital_yr(d)
    if d["dead"]:
        return cy * d["spent"], 0.0
    u, m = d["u"], d["emult"]
    energy = m * (5.25 * d["gas"] + 0.194 * d["power"])          # GJ and MWh per gross t, Keith plant C less compressor [N]
    nf = 1 - 0.06 * m - (0.194 * m + 0.10) * d["carbon"]
    cost = cy + d["om"] * d["K"] + u * (energy + d["extra"]) + d["chain"] * (0.6 + 0.4 * u)
    net = u * max(nf, 0.0)
    return cost + d["mrv"] * net, net

def first_sor(d):
    cy = capital_yr(d)
    if d["dead"]:
        return cy * d["spent"], 0.0
    u = d["u"]
    mwh = 0.878 * d["emult"]
    price = d["price"] * OP19
    sorb = d["kg"] * price
    stock = 1000 / (1.2 * 0.0440095 * 8000 / 1.0) * price * CRF  # inventory at 1.2 mol/kg, 1 h cycle [N]
    nf = 0.95 - mwh * d["carbon"]
    cost = cy + d["om"] * d["K"] + u * (mwh * d["power"] + sorb) + stock + d["chain"] * (0.6 + 0.4 * u)
    net = u * max(nf, 0.0)
    return cost + d["mrv"] * net, net

# nth plant: the reconciled lines themselves, multiplied; storage from the storage notes
h_cap = {c: per_gross(HL, NF_H, c, H_CAP) for c in ("documented", "central", "best")}
h_om = {c: per_gross(HL, NF_H, c, H_OM) for c in ("documented", "central", "best")}
h_en = per_gross(HL, NF_H, "central", H_EN)
a_cap = {c: per_gross(AL, NF_A, c, A_CAP) for c in ("central", "best")}
a_om = {c: per_gross(AL, NF_A, c, A_OM) for c in ("central", "best")}
a_en = {c: per_gross(AL, NF_A, c, A_EN) for c in ("central", "best")}
a_stock = AL["central"]["interest on sorbent inventory"] * 0.9
NTH_H = {
 "mcap": (h_cap["best"] / h_cap["central"], 1.0, h_cap["documented"] / h_cap["central"], "N", "capital-linked lines: best / central / documented cells of reconcile_machine/quote.csv"),
 "mom": (h_om["best"] / h_om["central"], 1.0, h_om["documented"] / h_om["central"], "N", "O&M and land lines, same cells"),
 "men": (0.95, 1.0, 1.2, "A", "energy use and price around reconcile_machine central (gas $3.5, power $30)"),
 "u": (0.80, 0.90, 0.92, "N,A", "study assumes 0.90"),
 "chain": (17, 29.6, 39, "N", "compress, pipe and store $/t stored, replication/ancillary 1 Mt frozen low/central/high"),
 "mrv": (1.9, 2.7, 4.4, "N", "monitoring and registry cells"),
 "nf": (0.85, 0.90, 0.94, "N", "net factor cells"),
}
NTH_A = {
 "mcap": (a_cap["best"] / a_cap["central"], 1.0, 1490 / 890, "N", "best and central cells; high = US laboratory installed capital 1,490 against central 890"),
 "mom": (a_om["best"] / a_om["central"], 1.0, 1.25, "N,A", "upkeep cells"),
 "men": (a_en["best"] / a_en["central"], 1.0, 1.5, "N,A", "energy cells; low needs cheap low-carbon waste heat"),
 "u": (0.80, 0.90, 0.92, "N,A", "study assumes 0.90"),
 "kg": (3.0, 3.0, 7.5, "N", "reconciled 3 kg/t; 7.5 early plant"),
 "price": (15, 27.4, 50, "N", "reconciled 15 best, 27 central (2019 $/kg)"),
 "chain": (17, 29.6, 39, "N", "as above"),
 "mrv": (1.9, 2.7, 4.4, "N", ""),
 "nf": (0.85, 0.90, 0.95, "N", ""),
}

def nth_hyd(d):
    if d["dead"]:
        return h_cap["central"] * d["mcap"] * 0.9 * d["spent"], 0.0
    u = d["u"]
    cost = (h_cap["central"] * d["mcap"] + h_om["central"] * d["mom"]) * 0.9 + u * h_en * d["men"] + d["chain"] * (0.6 + 0.4 * u / 0.9) * 0.9
    # at u = 0.9 the chain term is chain per stored tonne x 0.9
    net = u * d["nf"]
    return cost + d["mrv"] * net, net

def nth_sor(d):
    if d["dead"]:
        return a_cap["central"] * d["mcap"] * 0.9 * d["spent"], 0.0
    u = d["u"]
    sorb = d["kg"] * d["price"] * OP19
    cost = ((a_cap["central"] * d["mcap"] + a_om["central"] * d["mom"] + a_stock * d["price"] / 27.4) * 0.9
            + u * (a_en["central"] * d["men"] + sorb) + d["chain"] * (0.6 + 0.4 * u / 0.9) * 0.9)
    net = u * d["nf"]
    return cost + d["mrv"] * net, net

# ------------------------------------------------------------------ summaries
def stats(model, ds, nameplate):
    res = [model(d) for d in ds]
    C = sum(r[0] for r in res)
    T = sum(r[1] for r in res)
    pc = sorted(r[0] / r[1] if r[1] > 0 else math.inf for r in res)
    n = len(pc)
    q = lambda p: pc[min(n - 1, int(p * n))]
    share = lambda x: sum(1 for v in pc if v <= x) / n
    return dict(expected=C / T if T > 0 else math.inf, median=q(0.5), p10=q(0.1), p90=q(0.9),
                none=sum(1 for v in pc if v == math.inf) / n,
                le100=share(100), le200=share(200), le300=share(300), le500=share(500),
                net_mt=T / n * nameplate / 1e6)

def point(model, d):
    c, t = model(d)
    return c / t if t > 0 else math.inf

CASES = [  # key, label, model, spec, p_never, nameplate t/y
 ("first_hyd", "first plant today, hydroxide and kiln, 500,000 t/y nameplate", first_hyd, HYD1, P_NEVER, 500_000),
 ("first_sor", "first plant today, solid sorbent, 36,000 t/y nameplate", first_sor, SOR1, P_NEVER, 36_000),
 ("nth_hyd", "nth plant PAPER CASE, hydroxide and kiln, 1 Mt/y", nth_hyd, NTH_H, P_NEVER_N, 1_000_000),
 ("nth_sor", "nth plant PAPER CASE, solid sorbent, 1 Mt/y", nth_sor, NTH_A, P_NEVER_N, 1_000_000),
]
R, DS, P = {}, {}, {}
for key, label, model, spec, pn, size in CASES:
    DS[key] = draws(spec, pn)
    R[key] = stats(model, DS[key], size)
    P[key] = {w: point(model, fixed(spec, w)) for w in ("worst", "central", "best")}
    if key.startswith("nth"):
        L, T = (HL, HT) if key == "nth_hyd" else (AL, AT)
        P[key] = dict(worst=T["documented"], central=T["central"], best=T["best"])  # the notes' own figures
    assert R[key]["expected"] >= P[key]["best"], (key, R[key]["expected"], P[key]["best"])
restate_chain = {k: point(m, fixed(s, "central")) for k, m, s in (("nth_hyd", nth_hyd, NTH_H), ("nth_sor", nth_sor, NTH_A))}

write("results.csv", ["case", "documented_worst", "central", "best_defensible", "expected", "median", "p10", "p90",
                      "share_no_removal", "share_le_100", "share_le_200", "share_le_300", "share_le_500", "expected_net_mt_per_yr"],
      [[label, sig(P[k]["worst"]), sig(P[k]["central"]), sig(P[k]["best"]), sig(R[k]["expected"]), sig(R[k]["median"]), sig(R[k]["p10"]), sig(R[k]["p90"]),
        "%.3f" % R[k]["none"], "%.3f" % R[k]["le100"], "%.3f" % R[k]["le200"], "%.3f" % R[k]["le300"], "%.3f" % R[k]["le500"], sig(R[k]["net_mt"])]
       for k, label, *_ in CASES])

inp = []
for key, label, model, spec, pn, size in CASES:
    for k, v in spec.items():
        inp.append([label, k, sig(v[0]), sig(v[1]), sig(v[2]), v[3], v[4]])
    inp.append([label, "chance never reaches steady operation", pn, pn, pn, "A", "no dataset read; sensitivity 0 and 0.30 in levers.csv"])
write("inputs.csv", ["case", "input", "low", "mode", "high", "tag", "source_or_reason"], inp)

# ------------------------------------------------------------------ waterfall: favorable -> expected (first hydroxide plant)
STEPS = [("installed capital", ["K"]), ("construction delay", ["delay"]), ("share of nameplate captured", ["u"]),
         ("upkeep, tax, chemicals", ["om", "extra"]), ("energy use, price and carbon", ["emult", "gas", "power", "carbon"]),
         ("storage and monitoring", ["chain", "mrv"]), ("chance of never running", ["dead", "spent"])]
base = fixed(HYD1, "best")
wf = [["favorable: every input at its good end", "", sig(P["first_hyd"]["best"])]]
free, prev = [], P["first_hyd"]["best"]
for name, keys in STEPS:
    free += keys
    ds = [dict(base, **{k: d[k] for k in free}) for d in DS["first_hyd"]]
    v = stats(first_hyd, ds, 500_000)["expected"]
    wf.append([name, "%+.0f" % (v - prev), sig(v)])
    prev = v
assert abs(prev - R["first_hyd"]["expected"]) < 1e-6
write("waterfall.csv", ["step_added_in_this_order", "change_usd_per_net_t", "expected_so_far"], wf)

# what evidence would move it: fix one input at the 10th or 90th percentile of its draws
def quantile(key, k, p):
    v = sorted(d[k] for d in DS[key])
    return v[int(p * len(v))]
lev = []
for key, label, model, spec, pn, size in CASES[:1] + CASES[2:3]:
    for k in spec:
        lo, hi = quantile(key, k, 0.1), quantile(key, k, 0.9)
        a = stats(model, [dict(d, **{k: lo}) for d in DS[key]], size)["expected"]
        b = stats(model, [dict(d, **{k: hi}) for d in DS[key]], size)["expected"]
        lev.append([label, k, sig(lo), sig(a), sig(hi), sig(b), sig(abs(b - a))])
    for p in (0.0, 0.30):
        v = stats(model, draws(spec, p), size)["expected"]
        lev.append([label, "chance never running", p, sig(v), "", "", ""])
lev.sort(key=lambda r: (r[0], -float(r[6] or 0)))
write("levers.csv", ["case", "input", "value_at_p10", "expected_if_p10", "value_at_p90", "expected_if_p90", "swing"], lev)

# ------------------------------------------------------------------ independent check, 1 Jan 2027: ramp-up and overlap tests
def ramped(ds, years, mode, life=25, r=0.0556, start=0.20, top=0.85):
    """First hydroxide plant whose use changes over its life; costs and tonnes both discounted at 5.56 %.
    'to steady': starts at 20 % of the drawn steady use and climbs to it. 'improves': starts at the drawn use, climbs to 0.85."""
    ann = sum((1 + r) ** -y for y in range(1, life + 1))
    c = n = 0.0
    for d in ds:
        if not d["dead"]:
            u = 0.0
            for y in range(1, life + 1):
                w = min(1.0, (y - 1) / years)
                u += (d["u"] * (start + (1 - start) * w) if mode == "to steady" else d["u"] + (max(top, d["u"]) - d["u"]) * w) * (1 + r) ** -y
            d = dict(d, u=u / ann)              # cost and tonnes are both linear in use
        a, b = first_hyd(d)
        c, n = c + a, n + b
    return c / n
sub = DS["first_hyd"][::5]
chk = [["as published: use constant for life", sig(R["first_hyd"]["expected"])]]
for y in (3, 4, 5):
    chk.append(["use starts at 20 %% of its steady value and reaches it after %d years" % y, sig(ramped(sub, y, "to steady"))])
for y in (3, 4, 5):
    chk.append(["drawn use is only the first year; climbs to 0.85 after %d years" % y, sig(ramped(sub, y, "improves"))])
def respec(p=P_NEVER, **k):
    return sig(stats(first_hyd, draws(dict(HYD1, **{a: v + HYD1[a][3:] for a, v in k.items()}), p), 500_000)["expected"])
chk += [["overlap test: no 'never runs' chance, use range unchanged", respec(0.0)],
        ["overlap test: 'never runs' kept, use cut off below 0.50", respec(u=(0.50, 0.70, 0.90))],
        ["overlap test: energy overrun capped at 1.6", respec(emult=(1.0, 1.3, 1.6))],
        ["capital centered on STRATOS's own 3,600", respec(K=(2600, 3600, 4600))],
        ["storage chain at 0.4 Mt/y with wells outside the capital, 25 / 35 / 50", respec(chain=(25, 35, 50))]]
write("checks.csv", ["test_on_first_hydroxide_plant", "expected_usd_per_net_t"], chk)

# ------------------------------------------------------------------ 2035
# cumulative nameplate of large air plants: about 0.55 Mt/y now (STRATOS 0.5, not yet running, plus small plants) [D]
Q0 = 0.55
SCEN = {"slow": (0.6, 0.05), "middle": (1.5, 0.08), "fast": (4.5, 0.15)}   # Mt/y by 2035 (BNEF: up to 4.5, many unlikely [S]); capital learning rate [N]
def learned(d, q, lr, catch_up):
    n = math.log2(q / Q0)
    w = min(1.0, n / 3.0) if catch_up else 0.0       # [A] three doublings close the gap to a mature plant
    e = dict(d)
    f = (1 - lr) ** n
    e["K"] = d["K"] * f
    e["emult"] = 1 + (d["emult"] - 1) * (1 - 0.025) ** n
    e["om"] = d["om"]
    e["u"] = d["u"] + w * max(0.0, 0.85 - d["u"])
    e["delay"] = d["delay"] * (1 - w)
    return e, w
fut = []
for name, (q, lr) in SCEN.items():
    for catch in (False, True):
        rng = random.Random(SEED + 1)
        ds = []
        for d in DS["first_hyd"]:
            e, w = learned(d, q, lr, catch)
            if d["dead"] and rng.random() < w * (1 - P_NEVER_N / P_NEVER):
                e["dead"] = False
            ds.append(e)
        s = stats(first_hyd, ds, 500_000)
        fut.append((name, q, lr, "learning plus reliability catching up [A]" if catch else "published learning rates on cost only", s))
write("future_2035.csv", ["scenario", "cumulative_mt_per_yr_2035", "capital_learning_rate", "variant", "expected", "median", "p10", "p90"],
      [[n, q, lr, v, sig(s["expected"]), sig(s["median"]), sig(s["p10"]), sig(s["p90"])] for n, q, lr, v, s in fut])

# ------------------------------------------------------------------ real plants
# yearly cost = capital x (1+IDC) x 7.5 % + upkeep share x capital + energy + compression-to-storage; per tonne delivered
def plant_cost(capex, gross_t, net_t, om, kwh, price, gas_gj, gas_price, chain, mrv):
    cap = capex * (1 + IDC) * CRF
    other = om * capex + gross_t * (kwh / 1000 * price + gas_gj * gas_price + chain) + mrv * net_t
    return cap / net_t, (cap + other) / net_t

PL = []
def plant(name, status, nameplate, delivered, capex, energy, storage, operator_cost, basis, capex_range, gross_t, net_t, om, kwh, gj, chain, tag, note, pw=(35, 67)):
    lo = hi = clo = chi = None
    if capex_range and net_t:
        a = plant_cost(capex_range[0], gross_t, net_t, om[0], kwh[0], pw[0], gj, 3.0, chain[0], 2)
        b = plant_cost(capex_range[1], gross_t, net_t, om[1], kwh[1], pw[1], gj, 4.2, chain[1], 6)
        clo, lo, chi, hi = a[0], a[1], b[0], b[1]
    f = lambda x: "" if x is None else sig(x, 2)
    PL.append([name, status, nameplate, delivered, capex, energy, storage, operator_cost, basis, f(clo), f(chi), f(lo), f(hi), tag, note])

om = (0.025, 0.055)
plant("STRATOS, Texas (1PointFive)", "commissioning; calciner supports being repaired; full start-up to begin about end-2026, ramp-up in 2027 (operator); first planned end-2024", "500,000 t/y gross", "over 2,000 t captured into pellet stock; none reported stored", "$1.8bn estimated construction cost (10 Nov 2026); share and scope not stated", "natural gas and power; use not published", "saline wells, Class VI; some contracts allow oil recovery", "none published; cost increases raise its cost per tonne about 10 % (operator)", "at nameplate (90 % gross, 0.9 net)",
      (1.8e9, 1.8e9), 450_000, 405_000, om, (194, 400), 5.25 * 1.3, (12, 35), "S,D", "capital $1.8bn S energyintel (first lines only); 2,000 t S fool transcript; nameplate S ogj_stratos")
plant("STRATOS, Texas (1PointFive)", "if it captured half its nameplate (hypothetical, not a result)", "500,000 t/y gross", "not yet known", "$1.8bn", "", "", "", "at half nameplate",
      (1.8e9, 1.8e9), 250_000, 222_000, om, (194, 400), 5.25 * 1.3, (12, 35), "D,A", "scenario only")
plant("Mammoth, Iceland (Climeworks)", "operating since May 2024, 12 of 72 containers", "36,000 t/y gross; 20,000-22,000 net at full build", "675 t net in first half 2026 (119 a year earlier); 105 t credited in first ten months", "'low triple-digit millions' (operator, currency and scope unstated)", "geothermal heat and power; 5,000-6,000 kWh/t", "Carbfix basalt mineralization", "about $1,000/t (operator claim, 2024)", "as it actually runs (1,350 t/y net)",
      (100e6, 300e6), 1_600, 1_350, om, (5000, 6000), 0, (20, 60), "S,D,A", "capex canarymedia; tonnes cleanthinking and heimildin; geothermal heat and power assumed 15-35 $/MWh", pw=(15, 35))
plant("Mammoth, Iceland (Climeworks)", "full build never completed", "36,000 t/y gross", "not built", "'low triple-digit millions'", "", "", "", "at nameplate (full build, same capital: favorable)",
      (100e6, 300e6), 23_000, 21_000, om, (2650, 5000), 0, (20, 60), "S,D,A", "capital may cover only what was built, so this is a floor", pw=(15, 35))
plant("Orca, Iceland (Climeworks)", "operating since 2021; written down", "4,000 t/y", "not published for Orca alone; Iceland total, Orca plus Mammoth from May 2024: 876 t Dec 2023-Oct 2024, about 860 t a year, best year about 1,000 t (press)", "$10-15m incl. site and storage (operator, 2021, Bloomberg)", "geothermal", "Carbfix", "about $1,000-1,300/t (press)", "as it actually runs: not separable; lower bound, giving Orca all 900 t/y net of the Iceland total",
      (10e6, 15e6), 1_000, 900, om, (2650, 6000), 0, (20, 60), "S,D,A", "capital is the operator's 2021 statement (bloomberglinea); tonnes heimildin S and are the Iceland total, not Orca alone; so the figure is a floor and no upper value exists", pw=(15, 35))
plant("Orca, Iceland (Climeworks)", "", "4,000 t/y", "", "$10-15m", "", "", "", "at nameplate",
      (10e6, 15e6), 4_000, 3_600, om, (2650, 2650), 0, (20, 60), "S,D,A", "", pw=(15, 35))
plant("Heirloom Shreveport, Louisiana", "announced 2024 for 2026; no operation reported", "17,000 t/y", "none reported", "$475m planned for the first facility (state release, June 2024)", "renewable power, electric kilns; use not published", "saline storage planned", "none published", "at nameplate",
      (475e6, 475e6), 17_000, 15_300, om, (1500, 2500), 0, (20, 60), "S,D,A", "capital S opportunitylouisiana; energy assumed; scope of $475m not itemized")
plant("Hinwil, Switzerland (Climeworks, closed 2022)", "closed", "900 t/y", "not published", "$3-4m (press)", "waste-incinerator heat", "used as product, not stored", "none read", "at nameplate, capture only",
      (3e6, 4e6), 900, 810, om, (500, 500), 0, (0, 0), "N,D,A", "capital from reconcile_amine; product use, so not removal")
plant("Heirloom Tracy, California", "operating since 2023", "about 1,000 t/y", "not published", "not published", "not published", "into concrete", "about $1,000/t order (operator, press)", "cannot be rebuilt",
      None, 0, 0, om, (0, 0), 0, (0, 0), "U", "")
plant("Deep Sky Alpha, Alberta", "first certified removals June 2026; more units being added", "not published for units running", "2.96 certificates (t) issued for 18 Apr-11 May 2026", "not published", "not published", "injected underground", "none", "cannot be rebuilt",
      None, 0, 0, om, (0, 0), 0, (0, 0), "S", "registry issuance iss_1KW8ZDHGB1S0HPKN")
plant("Octavia Hummingbird, Kenya", "first units commissioned by June 2026", "1,000 t/y net target", "none reported", "not published", "geothermal", "basalt injection test May 2026", "under $200/t (unverified claim)", "cannot be rebuilt",
      None, 0, 0, om, (0, 0), 0, (0, 0), "U", "")
plant("CarbonBox, China", "reliability test passed July 2024", "600 t/y", "none reported", "not published", "not published", "not stated", "none", "cannot be rebuilt",
      None, 0, 0, om, (0, 0), 0, (0, 0), "U", "")
plant("NICE-Climeworks, Inner Mongolia", "reported under construction June 2026 (single repost)", "50,000 t/y", "none", "not published", "solar", "saline aquifer", "none", "cannot be rebuilt",
      None, 0, 0, om, (0, 0), 0, (0, 0), "U", "")
plant("Aramco test unit, Saudi Arabia", "launched 2025", "12 t/y", "not published", "not published", "not published", "not stated", "none", "cannot be rebuilt",
      None, 0, 0, om, (0, 0), 0, (0, 0), "U", "")
for row in PL:
    if "not separable" in row[8]:          # only a floor is known: Orca alone is not published
        row[10] = row[12] = "not separable"
write("plants.csv", ["plant", "status", "nameplate", "delivered", "capital", "energy", "storage", "operator_cost_claim", "rebuild_basis",
                     "capital_charge_only_low", "capital_charge_only_high", "rebuilt_all_in_low", "rebuilt_all_in_high", "tag", "note"], PL)

# ------------------------------------------------------------------ routes side by side
m = R["first_hyd"]
write("routes.csv", ["rank_group", "route", "expected_usd_per_net_t", "tonnes_net_per_yr", "standing", "source"], [
 ["real site, nothing removed there yet", "Alkaline wastewater, Rosignano, stop neutralizing", "about 605 (500-1,130)", "about 410", "real works; needs a consent judged 88 % refused", "consent_e20"],
 ["modeled new plant, no site; capital and size from STRATOS", "First large capture machine (modeled STRATOS-type plant)", sig(m["expected"]), sig(m["net_mt"] * 1e6), "no plant of this kind has stored a tonne yet", "this note"],
 ["operating and storing", "Capture machine at Mammoth as it runs", "rebuilt %s-%s (not an expected value)" % (PL[2][11], PL[2][12]), "1350", "operating plant", "plants.csv"],
 ["effect unproven", "Farm microbes, 200,000 ha, if the effect is real", "about 1,000", "not established", "effect unproven", "microbial/fieldcheck"],
 ["paper", "Alkaline wastewater works of 200,000 t/y alkali", "56", "about 11,600", "no such works found", "expected, consent_e20"],
 ["paper", "Thin waste lime in the open", "109-162", "0 documented", "hypothetical sites", "expected"],
 ["paper", "Lime pools", "154-332", "0 documented", "hypothetical", "expected"],
 ["paper", "Waste-lime film machine, every lever", "244", "0 documented", "unbuilt", "expected"],
 ["paper", "Recirculated leachate", "280", "0 documented", "uptake unproven", "expected"],
 ["paper", "nth capture machine, hydroxide and kiln", sig(R["nth_hyd"]["expected"]), "%s per 1 Mt/y plant" % sig(R["nth_hyd"]["net_mt"] * 1e6), "middle assumptions achieved", "this note"],
])

# ------------------------------------------------------------------ ledger
HEAD = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,"
        "durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag").split(",")
ROUTE = "capture machine with underground storage (class A)"
INC = "installed capital at 7.5 %, construction interest, delay, upkeep, tax, insurance, energy, sorbent or chemicals, compression, pipeline, storage, monitoring and registry, decommissioning, chance of never running"
LED = []
def led(variant, cls, net, low, scale, miss, bind, src, tag):
    LED.append([ROUTE, variant, cls, 2025, "", "", net, low, "A", scale, INC, miss, bind, src, tag])
for k, label, *_ in CASES:
    miss = "nothing measured by us; chance of failure and share of nameplate are judgment; no refused-permit study cost"
    if k.startswith("nth"):
        miss = "PAPER CASE: no such plant exists; " + miss
    led("expected (E20): " + label, "AI simulation", sig(R[k]["expected"]), sig(R[k]["p10"]), sig(R[k]["net_mt"]), miss,
        "installed capital and share of nameplate captured" if k.startswith("first") else "plant capital and sorbent", "stratos_capex;mammoth;sibling_reconciliations", "S,N,D,A")
for n, q, lr, v, s in fut:
    if n == "middle":
        led("expected (E20): new hydroxide plant in 2035, " + ("cost learning only" if "only" in v else "learning and reliability"), "AI projection",
            sig(s["expected"]), sig(s["p10"]), "", "a projection, not a result", "deployment and learning rate", "bnef_pipeline;levers_learning", "A,D")
for row in PL:
    if row[11]:
        as_runs = "as it actually runs" if "actually" in row[8] else "at nameplate" if "at nameplate" in row[8] else row[8]
        low = row[11].replace(",", "")
        floor = row[12] == "not separable"
        LED.append([ROUTE, "%s, %s" % (row[0], as_runs), "desk rebuild of a real plant", 2025, "", "", "" if floor else "%s-%s" % (row[11], row[12]), low if floor else "", "A" if "Hinwil" not in row[0] else "C",
                    "", "capital charge, upkeep, energy, storage", "operator has not published energy price or full capital scope; " + row[14], "tonnes delivered against capital spent", "plants.csv", row[13]])
write("ledger.csv", HEAD, LED)

# ------------------------------------------------------------------ sources
S = [
 ("cleanthinking", "https://www.cleanthinking.de/climeworks-mammoth-durchsatz-kosten-2026/", "Mammoth 119 and 675 t, 12 of 72 containers, 20-22 kt net full build", "opened"),
 ("heimildin", "https://heimildin.is/FGY3", "Mammoth 105 t in ten months; Iceland totals (no Orca-only tonnage): 876 t Dec 2023-Oct 2024, best year about 1,000 t, about 2,400 t since 2021; 5,000-6,000 kWh/t, write-down", "opened"),
 ("canary_mammoth", "https://www.canarymedia.com/articles/carbon-capture/worlds-largest-direct-air-capture-plant-starts-sucking-co2-from-the-sky", "36 kt, low-triple-digit millions, about $1,000/t", "opened"),
 ("canary_gen3", "https://www.canarymedia.com/articles/carbon-capture/co2-removal-leader-climeworks-says-new-tech-can-halve-costs-energy-use", "about $1,000/t now; next generation claims", "opened"),
 ("energyconnects", "https://www.energyconnects.com/news/renewables/2026/september/carbon-removal-pioneer-climeworks-increases-co2-capture-sixfold/", "675 t; BNEF 4.5 Mt/y by 2035, many unlikely", "opened"),
 ("esgtoday", "https://www.esgtoday.com/climeworks-doubles-co2-capture-performance-at-iceland-carbon-removal-plant/", "upgrade claims", "opened"),
 ("quinta", "https://quintaearth.com/stories/climeworks-mammoth", "secondary summary, cross-check only", "opened"),
 ("stratos_capex", "https://www.energyintel.com/000001a1-c75d-dd9b-adff-ef7d920f0000", "$1.8bn, 40 % above 2023 estimate (10 Nov 2026)", "opened"),
 ("oxy_q3", "https://www.fool.com/earnings/call-transcripts/2026/11/10/occidental-petroleum-oxy-q3-2026-earnings-call-transcript/", "2,000 t captured, repairs, start-up, cost increase causes (third-party transcript via a reading tool)", "opened"),
 ("oxy_release", "https://www.sec.gov/Archives/edgar/data/0000797468/000162828026072193/oxyex9919-30x26earningsrel.htm", "no STRATOS figure in the part read", "opened"),
 ("eenews", "../claims/README.md", "STRATOS 500,000 t/y design, planned end-2024 (sibling note's reading of eenews)", "not reopened"),
 ("heirloom_led", "https://www.opportunitylouisiana.gov/project/heirloom-carbon-technologies", "$475m capital, completion 2026", "opened"),
 ("heirloom_herald", "https://carbonherald.com/heirloom-announces-two-direct-air-capture-plants-in-louisiana/", "17,000 t/y; Cypress", "opened"),
 ("deepsky_pr", "https://www.prnewswire.com/news-releases/deep-sky-delivers-north-americas-first-certified-direct-air-capture-carbon-removal-credits-302812360.html", "first certified removals, no tonnage or cost", "opened"),
 ("deepsky_registry", "https://registry.isometric.com/issuance/iss_1KW8ZDHGB1S0HPKN", "3.02 certificates, 2.959 to supplier, 18 Apr-11 May 2026", "opened"),
 ("cdrfyi", "https://www.cdr.fyi/blog/direct-air-capture-market-snapshot-2025", "1,186 t delivered by six suppliers", "opened"),
 ("china_gobi", "https://china-environment-news.net/2026/06/22/chinas-largest-direct-air-capture-plant-is-under-construction-in-the-gobi-desert/", "50,000 t/y, repost of a social-media post", "opened"),
 ("gioja", "https://netl.doe.gov/sites/default/files/netl-file/23CM_CDR30_Gioja.pdf", "FEED for 5,000 t/y; developer's anticipated $431-570/t; no capital figure found", "opened"),
 ("aramco_rigzone", "https://www.rigzone.com/news/aramco_launches_co2_dac_test_plant_in_saudi_arabia-24-mar-2025-180017-article/", "test unit; capacity not stated", "opened"),
 ("cec_meeting", "https://www.energy.ca.gov/filebrowser/download/7378?fid=7378", "nothing usable extracted", "could_not_open"),
 ("unric_orca", "https://unric.org/en/iceland-carbon-capture-plant-operational/", "HTTP 403; not retried; the Orca figure is now read in orca_bloomberg", "could_not_open"),
 ("orca_bloomberg", "https://www.bloomberglinea.com/2021/09/12/worlds-largest-carbon-sucking-plant-starts-making-tiny-dent-in-emissions/", "Orca cost $10-15m incl. construction, site development and storage (operator); second session", "opened"),
 ("ogj_stratos", "https://www.ogj.com/energy-transition/news/55361290/oxys-1pointfive-expects-stratos-dac-plant-online-in-second-quarter-2026", "designed for up to 500,000 t/y when fully operational, two phases; three wells; second session", "opened"),
 ("heirloom_release", "https://www.opportunitylouisiana.gov/news/heirloom-carbon-technologies-announces-475-million-investment-to-establish-north-americas-second-direct-air-capture-facility-in-louisiana", "$475m first phase, first facility, about 17,000 t/y; second session", "opened"),
 ("search_only", "web search summaries, 1 Jan 2027", "Octavia, CarbonBox, Aramco 12 t/y, Project Bison pause, Heirloom about $1,000/t: all [U]", "search summary only"),
 ("sibling_reconciliations", "../replication/reconcile_machine/quote.csv and ../replication/reconcile_amine/quote.csv", "every 'line:' cell", "opened"),
 ("ancillary", "../replication/ancillary/README.md", "storage chain and registry fees", "opened"),
 ("levers_learning", "../levers/learning/README.md", "learning rates 5-19 % capital", "opened"),
 ("bnef_pipeline", "see energyconnects", "up to 4.5 Mt/y by 2035", "opened"),
 ("routes", "../expected/README.md, ../consent_e20/README.md, ../microbial/fieldcheck (via expected)", "other routes' expected costs", "opened"),
]
write("sources.csv", ["key", "url", "what_was_read", "date_opened", "status"], [[k, u, w, "2027-01-01", s] for k, u, w, s in S])

print("restated nth central with storage-note chain:", {k: round(v) for k, v in restate_chain.items()})
for f in ("restated.csv", "results.csv", "waterfall.csv", "future_2035.csv", "plants.csv", "levers.csv"):
    print("==", f)
    for r in read(f):
        print(" | ".join(list(r.values())[:13]))
