#!/usr/bin/env python3
"""BUY cleared pasture and let it regrow (CLASS C, decades; not durable removal), priced under E20
with the tonne accounting and loss draws of ../standing_e20/standing.py.

Standard library, no network, deterministic. Writes results.csv, sites.csv, check.csv, ledger.csv; sources.csv
is kept by hand. Tags: [S] read in a source, [D] derived, [A] assumed, [N] sibling note.
ROUTES_DIR may point at the folder that holds standing_e20 (default: the parent folder).
"""
import csv, math, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
ROUTES = os.environ.get("ROUTES_DIR") or os.path.dirname(HERE)
exp, INF = math.exp, math.inf

def upto(marker, *path):
    """Run a sibling script's definitions only; it computes and writes nothing."""
    p = os.path.join(ROUTES, *path)
    with open(p, encoding="utf-8") as f: src = f.read()
    assert marker in src
    ns = {"__name__": "sibling", "__file__": p}
    exec(compile(src.split(marker)[0], p, "exec"), ns)
    return ns

ST = upto("# ================================================================ survival table", "standing_e20", "standing.py")
N, FEW, SEED, R, BRL = ST["N"], ST["FEW"], ST["SEED"], ST["R"], 5.53
CO2_C, ROOT, LIFE, LEVY, DEV, SHAPE = (ST[k] for k in ("CO2_C", "ROOT", "LIFE", "LEVY", "DEV", "SHAPE"))
sig, stats = ST["sig"], ST["stats"]

def rent(brl):  # INCRA price x national pasture lease yield / exchange rate, as the sibling notes [D]
    return brl * 770 / 17524 / BRL

# ---------------------------------------------------------------- places
# pas: INCRA atlas 2025, formed pasture, total property value, R$/ha [S]; veg: same atlas, native vegetation [S]
ACRE_PAS = .887 * 9829.28 + .075 * 4533.69 + .038 * 2996.05      # weights = cattle shares [N]
ACRE_VEG = .887 * 2244.08 + .075 * 1212.18 + .038 * 995.83
A = ST["CASES"]["Acre, all degraded pasture"]
J = ST["CASES"]["Acre far west: Jurua only"]
def around(x): m = rent(x); return (.75 * m, 1.25 * m, m)
SITES = {  # name: (regrowth/other inputs, pasture price, native-vegetation price, status)
 "Acre, all degraded pasture": (A, ACRE_PAS, ACRE_VEG, "pasture price and area read; no parcel"),
 "Acre far west (Jurua)": (J, 2996.05, 995.83, "price read (5 samples); area derived; no parcel"),
 "Western Amazonas": (dict(J, ag=(1.6, 3.2, 2.4), bau=(.10, .70, .30), rent=(rent(928.19), 20, rent(1218.11))), 1218.11, 683.03, "price read; area not found; no parcel"),
 "Para, south-west highways": (dict(A, ag=(1.0, 3.0, 2.1), rent=around(6511.57)), 6511.57, .25 * 6511.57, "pasture price read; forest price assumed; area not found; no parcel"),
 "Para, Maraba zone": (dict(A, ag=(0.8, 1.7, 1.25), rent=around(18205.60)), 18205.60, .25 * 18205.60, "pasture price read; forest price assumed; area not found; no parcel"),
 "Rondonia, BR-429 zone": (dict(A, ag=(1.0, 3.0, 2.1), rent=around(13062.39)), 13062.39, 4639.38, "prices read; area not found; growth borrowed; no parcel"),
}

# ---------------------------------------------------------------- the purchase hectare
def extra(rng):
    """Inputs that only the buyer has (all [A])."""
    t = rng.triangular
    return dict(prem_buy=t(0, .4, .1), tc=t(.04, .12, .07), mgmt=t(5, 30, 12), tau=t(.001, .02, .005),
                leak_add=t(0, .10, .04), resale=t(.5, 2.5, 1.0), itr=rng.random() < .10)

def buy(p, x, site, opt):
    """Present cost and discounted tonnes standing at year H, per hectare bought."""
    case, pas, veg, _ = site
    r = opt.get("r", R); H = opt.get("H", 30); v = 1 / (1 + r)
    o = 1 + p["ovh"]
    pv = DEV * o
    if p["refused"]: return pv, 0.0                        # sale does not close: preparation only
    k = p["rent"] / case["rent"][2]                        # local price level, moves rent and price together
    price = opt.get("price", pas / BRL * k * (1 + x["prem_buy"])) * opt.get("pf", 1.0)
    pv += price * (1 + x["tc"])
    leak = min(.95, p["leak"] + (0 if opt.get("same_leak") else x["leak_add"]))
    g = CO2_C * (p["ag"] * (1 + ROOT) + p["soil"])
    nf = (1 - leak) * (1 - p["bau"]) * (1 - p["alb"]) * (1 - LIFE)
    tau = opt.get("tau", x["tau"])                          # yearly chance of losing title or possession
    yearly = (p["up"] + p["mrv"] + opt.get("mgmt", x["mgmt"])) * o
    h0, col = p["h"], p["collapse"]
    keep = (1 - h0) * (1 - tau); alive = 1.0; own = 1.0; cum = prev = pvg = 0.0; d = 1.0
    pv += p["est"] * o * v
    for y in range(1, H + 1):
        if y == col: keep = (1 - min(.5, h0 + .10)) * (1 - tau)
        d *= v
        c = alive * yearly
        if opt.get("itr_open"):                             # no easement: idle large holding, Law 9393 top-size rows
            if y <= 10: c += own * .086 * .85 * price
        elif x["itr"] and y <= 10: c += own * .02 * .85 * price
        if y <= 30: q = g * SHAPE[y - 1]; cum += q; pvg += q * d
        alive *= keep; own *= 1 - tau
        stock = cum * alive * nf; dt = stock - prev; prev = stock
        if dt > 0: c += LEVY * dt
        pv += c * d
    how = opt.get("exit", "forest")
    if how == "forest": value = veg / BRL * k * x["resale"]         # sold or valued as protected forest land
    elif how == "pasture": value = price / (1 + x["prem_buy"])      # cleared again and sold as pasture
    elif how == "pasture+2": value = price / (1 + x["prem_buy"]) * 1.02 ** H
    elif how == "pasture+g": value = price / (1 + x["prem_buy"]) * (1 + opt["g"]) ** H      # independent check
    else: value = 0.0
    pv -= value * .95 * own * d
    return pv, pvg * alive * nf

def draws(name, n, **k):
    rng = random.Random(SEED + 2)
    for p in ST["draws"](SITES[name][0], n, **k):
        yield p, extra(rng)

def sim_buy(name, n=N, opt={}, **k):
    cost, tons = [], []
    for p, x in draws(name, n, **k):
        c, t = buy(p, x, SITES[name], opt); cost.append(c); tons.append(t)
    return stats(cost, tons, n)

def sim_pay(name, n=N, **k):
    cost, tons = [], []
    for p in ST["draws"](SITES[name][0], n, **k):
        c, t = ST["run"](p); cost.append(c); tons.append(t)
    return stats(cost, tons, n)

def solve(name, target, **opt):
    """Multiple of the price (and nothing else) at which the expected cost equals target."""
    lo, hi = 0.0, 3.0
    if sim_buy(name, 10_000, dict(opt, pf=0.0))["e"] > target: return None
    for _ in range(14):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if sim_buy(name, 10_000, dict(opt, pf=m))["e"] < target else (lo, m)
    return lo

# ---------------------------------------------------------------- results
HEAD = ["block", "site", "variant", "expected_usd_per_net_t", "median", "p10", "p80", "p90", "share_no_removal", "share_le_20", "share_le_50", "share_le_100", "net_t_per_ha_y"]
RES = []
def rec(block, name, variant, s):
    RES.append([block, name, variant, sig(s["e"]), sig(s["med"]), sig(s["p10"]), sig(s["p80"]), sig(s["p90"]), sig(s["none"], 2),
                sig(s["le20"], 2), sig(s["le50"], 2), sig(s["le100"], 2), sig(s["t"] / 30)])
    return s

BUY, PAY, SITEROWS = {}, {}, []
for name, site in SITES.items():
    BUY[name] = rec("headline", name, "buy, register conservation easement, guard; forest-land value at 30", sim_buy(name))
    PAY[name] = rec("payment design, same place", name, "standing_e20 model with this place's rent", sim_pay(name))
    # floor: every input at its favorable end
    case = site[0]
    fl = dict(soil=case["soil"][1], ag=case["ag"][1], rent=case["rent"][2], prem=0, est=case["est"][0], up=case["up"][0], mrv=case["mrv"][0],
              ovh=case["ovh"][0], leak=case["leak"][0], bau=case["bau"][0], alb=case["alb"][0], h=.10 * .07, collapse=0, refused=False)
    xf = dict(prem_buy=0, tc=.04, mgmt=5, tau=.001, leak_add=0, resale=1.0, itr=False)
    c, t = buy(fl, xf, site, dict(price=site[1] * .85 / BRL, exit="pasture")); floor = c / t
    c, t = buy(fl, xf, site, dict(price=0.0, exit="none")); floor0 = c / t
    be = solve(name, PAY[name]["e"]); p20 = solve(name, 20.0)
    price = site[1] / BRL
    lo, hi = 0.0, 1500.0
    for _ in range(13):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if sim_pay(name, 10_000, fix=dict(rent=m))["e"] < BUY[name]["e"] else (lo, m)
    SITEROWS.append([name, site[3], sig(site[1]), sig(site[2]), sig(price), sig(sum(case["rent"]) / 3), sig(BUY[name]["e"]), sig(PAY[name]["e"]), sig(floor),
                     sig(floor0), "not reached even if land is free" if p20 is None else sig(p20 * price),
                     "not reached even if land is free" if be is None else sig(be * price),
                     sig(price * R), sig(rent(site[1])), sig(lo)])

VARIANTS = [
 ("land for nothing (price, premium and resale value zero)", dict(pf=0.0, exit="none"), {}),
 ("buyer-only costs removed: no title loss, management, price premium, extra leakage or disputed tax; resold as pasture", dict(tau=0.0, mgmt=0.0, same_leak=True, pf=1 / 1.167, exit="pasture"), {}),
 ("the same, at 5 % capital", dict(tau=0.0, mgmt=0.0, same_leak=True, pf=1 / 1.167, exit="pasture", r=.05), {}),
 ("capital at 5 % (money and tonnes)", dict(r=.05), {}),
 ("capital at 12.5 %", dict(r=.125), {}),
 ("capital at 4.4 % (the pasture lease yield)", dict(r=770 / 17524), {}),
 ("no resale value and nothing kept", dict(exit="none"), {}),
 ("cleared again and sold as pasture at 30, same real price", dict(exit="pasture"), {}),
 ("same, price up 2 % a year real (not verified)", dict(exit="pasture+2"), {}),
 ("no easement: rural land tax on idle land years 1-10, sold as pasture", dict(itr_open=True, exit="pasture"), {}),
 ("leakage the same as the payment design", dict(same_leak=True), {}),
 ("no loss of title or possession", dict(tau=0.0), {}),
 ("title loss 2 % a year", dict(tau=.02), {}),
 ("no extra management cost", dict(mgmt=0.0), {}),
 ("all regrowth additional (hypothesis: bau = 0)", {}, dict(fix=dict(bau=0.0))),
 ("no leakage at all", dict(same_leak=True), dict(fix=dict(leak=0.0))),
 ("clearing ratio 0.13 (no chance of no effect)", {}, dict(mfix=.13)),
 ("clearing ratio 0.47 (no chance of no effect)", {}, dict(mfix=.47)),
 ("guarding does nothing (unpaid clearing rate)", {}, dict(mfix=1.0)),
 ("no clearing on owned land", {}, dict(mfix=0.0)),
 ("guarded to year 50; tonnes standing at year 50", dict(H=50), {}),
]
for name in SITES:
    for label, opt, kw in VARIANTS:
        if name not in ("Acre, all degraded pasture", "Acre far west (Jurua)") and not label.startswith(("land for nothing", "capital at 4.4", "no resale", "cleared again", "same, price")):
            continue
        rec("one change", name, label, sim_buy(name, FEW, opt, **kw))
    rec("one change", name, "headline at this draw count", sim_buy(name, FEW))
for name in ("Acre, all degraded pasture", "Acre far west (Jurua)"):
    rec("payment design, same place", name, "payments stop at 30; standing at year 50", ST["simulate"](SITES[name][0], horizons=(50,))[50])
    rec("payment design, same place", name, "capital at 7.5 % (check, standing_e20 published)", ST["simulate"](SITES[name][0])[30])

def write(fname, head, rows):
    with open(os.path.join(HERE, fname), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)
write("results.csv", HEAD, RES)
write("sites.csv", ["site", "status", "pasture_brl_ha", "forest_brl_ha", "pasture_usd_ha", "mean_rent_usd_ha_y", "buy_expected_usd_per_t", "pay_expected_usd_per_t",
                    "buy_floor", "floor_with_free_land", "price_usd_ha_giving_20", "price_usd_ha_equal_to_paying", "price_x_7.5pct_usd_ha_y", "rent_usd_ha_y", "rent_at_which_paying_costs_as_much_as_buying"], SITEROWS)

# ---------------------------------------------------------------- independent check (second AI session): check.csv
CK = []
def ck(test, place, variant, usd, note=""): CK.append([test, place, variant, sig(usd) if isinstance(usd, float) else usd, note])
AC, JU, WA = "Acre, all degraded pasture", "Acre far west (Jurua)", "Western Amazonas"

def pay_x(name, weight=None, r=None, n=FEW, case=None, **k):
    """Payment design through standing_e20's own draws() and run(); weight(p) may replace the additionality share."""
    old = ST["R"]
    if r is not None: ST["R"] = r
    cost = tons = 0.0
    for p in ST["draws"](case or SITES[name][0], n, **k):
        w = weight(p) if weight else 1.0
        c, t = ST["run"](p); cost += c; tons += t * w
    ST["R"] = old
    return cost / tons

def less_baseline(base):
    """Additional = paid standing share minus unpaid standing share (base: number, or function of the unpaid rate)."""
    def w(p):
        h, col = p["h"], p["collapse"]
        paid = (1 - h) ** 30 if not col else (1 - h) ** (col - 1) * (1 - min(.5, h + .10)) ** (31 - col)
        b = base(p["hu"]) if callable(base) else base
        p["bau"] = 0.0
        return (paid - b) / paid
    return w

def unpaid_stock(share, hu):
    """Unpaid pasture at year 30, as a share of a full 30-year stand: pasture enters regrowth at the yearly rate that
    keeps `share` of cleared land under regrowth in steady state, and regrowth is re-cleared at hu."""
    a = share * hu / (1 - share); past, coh = 1.0, []
    for _ in range(30):
        new = past * a; back = sum(coh) * hu
        coh = [c * (1 - hu) for c in coh] + [new]; past += back - new
    return sum(c * sum(SHAPE[:30 - i]) for i, c in enumerate(coh)) / 30 if abs(sum(SHAPE) - 30) < 1e-9 else INF

for name in (AC, JU, WA):
    ck("1 pay: same functions", name, "as published here, 40,000 draws", pay_x(name))
    for hu in (.08, .05, .035, .02, .01):
        ck("1 pay: local unpaid re-clearing", name, f"{hu:g} a year; assumed regrow-anyway share kept", pay_x(name, hu_fix=hu))
        for f in (.5, 1.0):
            ck("1 pay: local unpaid re-clearing", name, f"{hu:g} a year; {f:g} of enrolled land would start regrowing at once", pay_x(name, less_baseline(lambda u, f=f: f * (1 - u) ** 30), hu_fix=hu))
    for share, lab in ((.18, "Acre .18"), (.43, "Amazonas .43")):
        if (name, share) in ((AC, .43), (WA, .18)): continue
        for hu in (.08, .05, .035, .02):
            b = unpaid_stock(share, hu)
            ck("1 pay: baseline from the state's regrowth share (Nunes 2020)", name, f"share {lab}; re-clearing {hu:g}", pay_x(name, less_baseline(b), hu_fix=hu), f"unpaid stock at 30 = {sig(b, 2)} of a full stand")
def more(name, **m):  # multiply cost ranges
    c = dict(SITES[name][0])
    for k, v in m.items(): c[k] = tuple(v * z for z in c[k])
    return c
ck("1 pay: price", WA, "rent from the zone's all-pasture price, R$2,031", pay_x(WA, case=dict(SITES[WA][0], rent=around(2031.35))))
REMOTE = dict(est=2, up=2, mrv=2)
ck("1 pay: remoteness", WA, "establishment, upkeep and monitoring doubled (assumed)", pay_x(WA, case=more(WA, **REMOTE)))
ck("1 pay: remoteness", WA, "both of the above", pay_x(WA, case=dict(more(WA, **REMOTE), rent=around(2031.35))))
ck("1 pay: remoteness", JU, "establishment, upkeep and monitoring doubled (assumed)", pay_x(JU, case=more(JU, **REMOTE)))
ck("1 pay: price", JU, "rent from all six low-capacity samples, R$3,247 (INCRA drops a R$4,500 offer)", pay_x(JU, case=dict(SITES[JU][0], rent=tuple(z * 3246.71 / 2996.05 for z in SITES[JU][0]["rent"]))))

STRIP = dict(tau=0.0, mgmt=0.0, same_leak=True, pf=1 / 1.167)
for name in (AC, JU, WA):
    for r in (770 / 17524, .05, R):
        ck("2 buy: same rate for both", name, f"capital {sig(100 * r, 2)} %: pay", pay_x(name, r=r))
        ck("2 buy: same rate for both", name, f"capital {sig(100 * r, 2)} %: buy", sim_buy(name, FEW, dict(r=r))["e"])
        ck("2 buy: same rate for both", name, f"capital {sig(100 * r, 2)} %: buy without buyer-only costs, resold as pasture", sim_buy(name, FEW, dict(STRIP, r=r, exit="pasture"))["e"])
    for g in (.02, .03, .04, .05):
        ck("2 buy: end value", name, f"pasture price up {100 * g:g} % a year real: buy", sim_buy(name, FEW, dict(exit="pasture+g", g=g))["e"])
        ck("2 buy: end value", name, f"pasture price up {100 * g:g} % a year real: buy without buyer-only costs", sim_buy(name, FEW, dict(STRIP, exit="pasture+g", g=g))["e"])
    for g in (.02, .03):    # capital cheaper than the land's own total return (yield 4.4 % + growth)
        o = dict(r=770 / 17524, exit="pasture+g", g=g)
        ck("2 buy: cheap capital and rising price", name, f"capital 4.4 %, price up {100 * g:g} %: buy", sim_buy(name, FEW, o)["e"])
        ck("2 buy: cheap capital and rising price", name, f"capital 4.4 %, price up {100 * g:g} %: buy without buyer-only costs", sim_buy(name, FEW, dict(STRIP, **o))["e"])
    price = SITES[name][1] / BRL
    for lab, opt in (("full design", {}), ("without buyer-only costs, resold as pasture", dict(STRIP, exit="pasture"))):
        target = sim_buy(name, FEW, opt)["e"]; lo, hi = 0.0, 1500.0
        for _ in range(13):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if pay_x(name, n=10_000, fix=dict(rent=m)) < target else (lo, m)
        ck("2 buy: rent at which paying costs the same", name, lab, f"{sig(lo)} a ha a year = {sig(100 * lo / price, 2)} % of price")

# 3: what free land leaves. Each line removed alone from the free-land case; then all three loss lines together
FREE = dict(pf=0.0, exit="none")
base = sim_buy(AC, FEW, FREE)["e"]; ck("3 free land", AC, "as published", base)
z = dict(est=0.0, up=0.0, mrv=0.0, ovh=0.0)
for lab, opt, kw in (("no establishment cost", {}, dict(fix=dict(est=0.0))), ("no upkeep, monitoring or management", dict(mgmt=0.0), dict(fix=dict(up=0.0, mrv=0.0))),
                     ("no overhead", {}, dict(fix=dict(ovh=0.0))), ("no re-clearing", {}, dict(mfix=0.0)), ("no title loss", dict(tau=0.0), {}),
                     ("no leakage", dict(same_leak=True), dict(fix=dict(leak=0.0))), ("all regrowth additional", {}, dict(fix=dict(bau=0.0))),
                     ("no refusal or collapse", {}, dict(fail=(0, 0))),
                     ("no re-clearing, title loss, refusal or collapse", dict(tau=0.0), dict(mfix=0.0, fail=(0, 0))),
                     ("the same, and no leakage", dict(tau=0.0, same_leak=True), dict(mfix=0.0, fail=(0, 0), fix=dict(leak=0.0))),
                     ("neither establishment nor yearly costs", dict(mgmt=0.0), dict(fix=z))):
    ck("3 free land", AC, lab, sim_buy(AC, FEW, dict(FREE, **opt), **kw)["e"])
for name in (AC, JU, WA):   # cost if it works: no refusal, no collapse, guarding has its usual effect
    ck("4 if it works", name, "buy", sim_buy(name, FEW, fail=(0, 0), pnone=0.0)["e"])
    ck("4 if it works", name, "pay", pay_x(name, fail=(0, 0), pnone=0.0))
write("check.csv", ["test", "place", "variant", "expected_usd_per_net_t", "note"], CK)

# ---------------------------------------------------------------- ledger
LH = ("route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,"
      "scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag").split(",")
INC = "land price and premium; transaction; capital at 7.5 %; value left at year 30; establishment; upkeep; management; monitoring and levy; overhead; land tax risk; leakage; additionality; re-clearing; title loss; refusal and collapse; albedo; own emissions"
MISS = "PAPER CASE: no parcel, owner or title checked; title loss, resale value, management, transaction cost, loss on owned land and leakage assumed; foreign-controlled buyers restricted by Law 5709; class C"
LG = []
for name in SITES:
    s = BUY[name]
    mt = sig(100_000 * s["t"] / 30 / 1e6, 2) if name == "Acre, all degraded pasture" else ""
    LG.append(["forest regrowth on bought pasture (class C)", f"expected (E20), {name}, buy and protect", "AI calculation on published inputs", 2025, "", "", sig(s["e"]), sig(s["p10"]), "C", mt,
               INC, f"{MISS}; {SITES[name][3]}", "capital tied in land; leakage; re-clearing", "incra;l9393;stf5709;standing", "D on S and A"])
write("ledger.csv", LH, LG)

for r in SITEROWS: print(" | ".join(map(str, r)))
for r in RES: print(" | ".join(map(str, (r[0][:6], r[1][:14], r[2], r[3], r[5], r[7], r[12]))))
for r in CK: print(" | ".join(map(str, r)))
