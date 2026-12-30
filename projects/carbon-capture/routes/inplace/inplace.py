#!/usr/bin/env python3
"""In-place carbonation of alkaline waste by ordinary air: uptake, baseline, cost, supply.

Stdlib only, deterministic, no network. Rewrites validation.csv, classes.csv, ledger.csv,
supply_curve.csv. All costs are 2025 USD unless noted. Evidence tags are in README.md and in
the comments: [S] opened source, [N] sibling note, [D] derived, [A] assumed.
"""
import csv, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
YR = 3.156e7            # s
C = 0.0172              # mol CO2/m3 air at 420 ppm, 298 K [D]
D0 = 1.6e-5             # m2/s, CO2 in air (Criado & Abanades 2022) [S]
MC = 0.044              # kg/mol
KB = 1.6e-2            # 1/s, brucite tailings: from the churned Baptiste flux, 3.7 kg/m2/y = C*sqrt(De*KB) [D]
KA = 0.005              # m/s, atmosphere-to-surface transfer velocity [A]
CRF = 0.075

# ---------------------------------------------------------------- physics
def deff(phi, s):
    """Millington-Quirk; at s=0 it is phi^(4/3), within ~30% of the lab fits checked below."""
    a = phi * (1 - s)
    return D0 * a ** (10 / 3) / phi ** 2

def resist(De, kv):
    """Air film + wet-film reaction zone in series (s/m). kv = volumetric rate constant, 1/s."""
    return 1 / KA + 1 / math.sqrt(De * kv)

def front(layers, t, De, R):
    """Uptake (mol/m2) after wet time t (s). layers = [(thickness m, N mol/m3), ...].
    dn/dt = C / (R + x/De), dn = N dx. Square root of time when x/De >> R; linear before."""
    up = x = 0.0
    for L, N in layers:
        if N <= 0:
            x += L; continue
        A = N / C
        need = A * (R * L + ((x + L) ** 2 - x ** 2) / (2 * De))
        if need <= t:
            t -= need; up += N * L; x += L; continue
        # solve A(R y + (2xy + y^2)/(2De)) = t
        b = R + x / De
        y = De * (-b + math.sqrt(b * b + 2 * t / (A * De)))
        return up + N * y
    return up

class Mat:
    def __init__(s, rho, mol, phi, sat, wet, kv, deep=10.0):
        s.rho, s.N, s.phi, s.wet, s.kv, s.deep = rho, rho * mol, phi, wet, kv, deep
        s.De = deff(phi, sat); s.R = resist(s.De, kv)
    def passive(s, y):       # mol/m2 after y years, never disturbed
        return front([(s.deep, s.N)], y * YR * s.wet, s.De, s.R)

def treat(m, d, n, Y, H, age, eff, m0=None):
    """Till depth d, n passes/y, Y years, then leave alone to horizon H.
    Returns (uptake in project, uptake to H, passive increment to H, passive in project), mol/m2.
    Each pass mixes the layer and restarts the front; eff = share of the ideal extra uptake kept."""
    m0 = m0 or m            # m0 = untreated state (drier than m if the plot is wetted)
    base = lambda y: m0.passive(age + y) - m0.passive(age)
    left = max(0.0, m.N * d - m0.passive(age))
    k = max(1, round(n * Y)); dt = Y / k; got = 0.0
    for i in range(k):
        und = base((i + 1) * dt) - base(i * dt)
        fresh = front([(d, left / d)], dt * YR * m.wet, m.De, m.R)
        u = min(left, und + eff * max(0.0, fresh - und))
        got += u; left -= u
    post = front([(d, left / d), (m.deep - d, m.N)], (H - Y) * YR * m.wet, m.De, m.R)
    und = base(H) - base(Y); post = und + eff * max(0.0, post - und)   # same discount after the last pass
    return got, got + post, base(H), base(Y)

def credit(t, bm=1.0, tail=False):
    """Creditable extra uptake: delivered inside the project AND still extra at the horizon."""
    late = t[1] - bm * t[2]
    return late if tail else min(t[0] - bm * t[3], late)

T = MC * 10               # mol/m2 -> t CO2/ha

# ---------------------------------------------------------------- validation
def validation():
    rows = []
    def add(case, meas, lo, hi, mod, unit, note, src):
        mid = meas
        rows.append(dict(case=case, measured=meas, measured_low=lo, measured_high=hi,
            model=round(mod, 3), unit=unit, model_over_measured=round(mod / mid, 2),
            inside_range=("yes" if lo <= mod <= hi else "no"), comment=note, source_keys=src))
    for e, tau in ((.83, 1.2), (.71, 1.29), (.52, 1.30), (.25, 1.85)):
        f = D0 * e / tau
        add(f"Lab Ca(OH)2, porosity {e}: effective diffusivity", round(f * 1e6, 2), round(f * .8e6, 2),
            round(f * 1.2e6, 2), deff(e, 0) * 1e6, "1e-6 m2/s", "dry samples; +-20% band is mine", "criado")
    m = Mat(550, .8 * 13.5, .75, 0, 1, 6.6)
    add("Lab lime powder, days to carbonate 5 mm", 31, 21, 42,
        (m.N / C) * (m.R * .005 + .005 ** 2 / 2 / m.De) / 86400, "days",
        "TIME to 5 mm: ratio below 1 means the model is FASTER than measured. Value is literature cited by Criado (not their run); density and conversion assumed", "criado")
    m = Mat(1700, 200 / .0741 / 1700, .30, .3, 1, 6.6)
    add("Lime mortar front", 19.6, 4.2, 39.4, m.passive(1) / m.N * 1000, "mm/y^0.5",
        "200 kg lime/m3, porosity 0.30, saturation 0.3 assumed", "xi_t1")
    m = Mat(2300, 1800 / 2300, .12, .6, 1, 6.6)
    add("Concrete front", 2.1, .30, 15.0, m.passive(1) / m.N * 1000, "mm/y^0.5",
        "geometric mid of the range; porosity 0.12, saturation 0.6 assumed", "xi_t1")
    mk = Mat(1600, .025 / .0583 * .85 * .8, .46, .4, 1, KB)
    add("Mount Keith passive, bed left alone 1 y", 2.4, 2.3, 2.5, mk.passive(1) * MC, "kg/m2/y",
        "no fresh deposition", "gazzetti")
    add("Mount Keith passive, 4 fresh layers/y", 2.4, 2.3, 2.5, 4 * mk.passive(.25) * MC, "kg/m2/y",
        "four layers a year assumed", "gazzetti")
    kc = Mat(1600, .075 / .0583 * .85 * .8, .46, .4, 1, KB)
    add("King City old tailings, rate at 50 y", 1.15, 1.03, 1.26,
        (kc.passive(50) - kc.passive(49)) * MC, "kg/m2/y", "surface age assumed", "N:tailings")
    # Baptiste: 5.8 g/kg = 45% of capacity -> 12.9 g/kg; 145 kg/m2 in 12 cm (from 3.7 kg/m2/y over 83 d)
    kgm2 = 3.7 * 83 / 365 / 5.8e-3
    b = Mat(kgm2 / .12, .0129 / MC, .55, .38, 1, KB, .12)
    add("Baptiste control cells, 83 d", 2.5, 2.0, 3.0, b.passive(83 / 365) * MC / kgm2 * 1000,
        "g/kg", "12 cm cells; +-0.5 band is mine", "fpx")
    got = treat(b, .1199, 365, 83 / 365, 83 / 365 + 1e-9, 0, 1)[0]
    add("Baptiste churned cells, 83 d (first 24 daily)", 5.8, 5.0, 6.5, got * MC / kgm2 * 1000, "g/kg",
        "rate constant was derived from this result, so NOT a test", "fpx")
    def grain(k, R_mm, y): return 1 - max(0, 1 - k * math.sqrt(y) / R_mm) ** 3
    add("Ravenscraig slag blocks, 30 y", 19, 9, 29, 400 * .3 * grain(.23, 25, 30), "kg/t",
        "50 mm blocks, 0.23 mm/y^0.5, 30% of 400 kg/t accessible: size and share assumed", "khudhur xi_t1")
    co = Mat(1900, .316 / MC * .3, .40, .3, .8, 1e-2, 21)
    add("Consett 21 m heap, 100 y", 3.6, 0, 12.1, co.passive(100) * MC / (21 * 1900 * .316) * 100,
        "% of capacity", "static heap; ignores tipping exposure and air draughts", "pullin")
    osa = Mat(1100, .150 / MC, .55, .6, .8, .1, 30)
    lift = .65; add("Estonian oil-shale ash plateau, 1 layer a year", 43, 43 * .5, 43 * 1.5,
        osa.passive(1) * MC / (lift * 1100) * 1000, "kg/t",
        "slurry transport uptake not modelled; authors say measured average may be too high near edges", "leben")
    pf = Mat(1100, .177 / .0561, .55, .3, 1, .1, .06)
    add("Oil-shale ash, 6 cm bed in open air, 8 weeks", 8.9, 6, 12, pf.passive(56 / 365) * MC / (1100 * .06) * 1000, "g/kg",
        "average of layers 1-6, pulverised-firing ash, wetted weekly; range is mine", "kuusik")
    pa = Mat(1100, .29 / .0561, .55, .3, 1, .1, .005)
    add("Oil-shale ash, 5 mm, 30 d (measured mixed daily)", 96.5, 90, 100, pa.passive(30 / 365) / (pa.N * .005) * 100,
        "% of free lime", "model has no mixing; 29% free CaO assumed", "N:ash kuusik")
    pb = Mat(1100, .177 / .0561, .55, .3, 1, .1, .01)
    add("Oil-shale ash, 1 cm unmixed, 8 weeks (upper bound)", 50, 0, 50, pb.passive(56 / 365) * MC / (1100 * .01) * 1000,
        "g/kg", "measured 'under 5 wt%'; same ash as the 6 cm bed", "N:ash kuusik")
    # carbide-slag conflict: thickness at which the inventories' 68.7%/y is possible
    c = CL["central"]
    for L in (.01, .02, .05, 1, 10):
        m = Mat(c[0], c[1], c[2], c[3], 1, c[5], L)
        f = m.passive(1) / (m.N * L) * 100
        rows.append(dict(case=f"Carbide lime layer {L} m, share carbonated in 1 y", measured=68.7, measured_low=49.9,
            measured_high=91.9, model=round(f, 2), unit="% of reactive lime", model_over_measured=round(f / 68.7, 4),
            inside_range="yes" if 49.9 <= f <= 91.9 else "no",
            comment="inventory value has no stated thickness; always moist", source_keys="xi_t1 xi_si bing"))
    return rows

# ---------------------------------------------------------------- materials (worst, central, best)
# rho kg/m3, fast-reacting mol CO2/kg, porosity, saturation, wet share of year, kv 1/s
CL = {"worst": (800, .70 * 13.5 * .6, .64, .60, .35, 6.6),
      "central": (800, .75 * 13.5 * .8, .64, .40, .6, 6.6),
      "best": (800, .80 * 13.5 * .9, .64, .30, .9, 6.6)}
def tri(rho, caps, phi, kv, deep=10):
    return {k: (rho, c / 1000 / MC, phi, s, w, kv) for k, c, s, w in
            zip(("worst", "central", "best"), caps, (.6, .4, .3), (.35, .6, .9))}
CLASSES = {
 # name: materials, till depth, surface age y, programme ha, ha per site, extra $/ha/y hazard (w,c,b),
 #       class area ha (low, central, high), area evidence, capacity evidence
 "carbide_lime_yard": dict(m=CL, d=.25, age=10, A=1000, site=50, haz=(500, 100, 0),
    area=(0, 2000, 5000), aev="extrapolated: 20 y of output (32 Mt/y dry) at 10 m, 25% unused (one city's official 2021 share) or 60% (uncited review)",
    unused="0% (2016 industry claim), 25% (Wuhai 2021 bulletin) or 60% (uncited review)", uev="conflicting; only the city figure is official"),
 "steel_slag": dict(m=tri(1700, (18, 60, 107), .45, 1e-2), d=.30, age=20, A=1600, site=100, haz=(500, 100, 0),
    area=(0, 2800, 8500), aev="assumed: 10-30% dumped, 20 y at 10 m",
    unused="EU 18% of steel slag not used; world unknown", uev="statistic for EU; assumed elsewhere"),
 "lime_kiln_dust": dict(m=tri(900, (60, 180, 280), .62, 6.6), d=.25, age=10, A=200, site=10, haz=(300, 50, 0),
    area=(0, 200, 600), aev="extrapolated from US 1.8-3.6 Mt/y, 20 y at 10 m, a third still bare",
    unused="'most' of US output", uev="documented statement, no figure"),
 "cement_kiln_dust": dict(m=tri(900, (30, 100, 180), .62, 1.0), d=.25, age=25, A=200, site=10, haz=(300, 50, 0),
    area=(0, 300, 1000), aev="extrapolated from 90 Mt US kiln-dust stock (1997) at 10 m, a third still bare",
    unused="about 80% of surplus (1990s)", uev="documented statistic, old"),
 "oil_shale_and_calcic_ash": dict(m=tri(1100, (30, 60, 150), .55, .1), d=.30, age=5, A=2000, site=1000, haz=(500, 100, 0),
    area=(0, 2000, 2000), aev="documented: over 20 km2 of Estonian plateaus, named sites",
    unused="most ash deposited", uev="documented, 300 Mt at named sites"),
 "brucite_tailings": dict(m=tri(1600, (6, 15, 19), .46, KB), d=.30, age=2, A=1660, site=1660, haz=(500, 100, 0),
    area=(0, 1660, 1660), aev="named site (Mount Keith), idle; area from sibling notes",
    unused="all", uev="documented"),
 "kimberlite_chrysotile": dict(m=tri(1500, (3, 8, 15), .45, KB), d=.30, age=20, A=1000, site=100, haz=(2000, 1000, 0),
    area=(0, 1800, 1800), aev="extrapolated: 800 Mt Quebec chrysotile at 30 m",
    unused="nearly all", uev="documented"),
 "concrete_fines": dict(m=tri(1300, (10, 28, 50), .50, 1.0), d=.25, age=1, A=200, site=5, haz=(300, 100, 0),
    area=(0, 500, 500), aev="assumed; no survey found",
    unused="unknown", uev="none found"),
}
CASE = {  # cost and method inputs per case. staff excludes the third-party verifier: the registry fee line carries it
           # (Isometric includes it; fee() adds $104k/y to Puro and at-cost). Was 800/490/247k with 104/104/52k of audit inside.
 "worst":   dict(pas=230, fuel=.12, eff=.35, bm=2.0, access=400, staff=696e3, site=50e3, core=250, ovh=.25, cap=500, close=1500, fee="isometric"),
 "central": dict(pas=93,  fuel=.05, eff=.50, bm=1.0, access=50,  staff=386e3, site=25e3, core=120, ovh=.15, cap=200, close=500, fee="isometric"),
 "best":    dict(pas=53.7, fuel=.03, eff=1.0, bm=1.0, access=0,  staff=195e3, site=15e3, core=60,  ovh=.10, cap=50,  close=100, fee="puro"),
}
ISO = [(5e3, 30), (1e4, 25), (1.5e4, 20), (2.5e4, 15), (5e4, 10), (7.5e4, 8), (1e5, 7), (1.5e5, 6), (2e5, 5),
       (2.5e5, 4), (3e5, 3.5), (3.5e5, 3.4), (4e5, 3.3), (4.5e5, 3.2), (5e5, 3.1), (9e99, 3.0)]
PURO = [(1e4, 7.75), (2e4, 7.5), (3e4, 7), (4e4, 6.66), (5e4, 6.33), (6e4, 6), (7e4, 5.5), (8e4, 5), (9e4, 4.5), (1e5, 4),
        (1.25e5, 3.5), (1.5e5, 3.25), (1.75e5, 3), (2e5, 2.75), (2.5e5, 2.5), (3e5, 2.25), (3.5e5, 2.2), (4e5, 2.1),
        (4.5e5, 2), (5e5, 1.75), (6e5, 1.5), (7e5, 1.35), (8e5, 1.2), (9e5, 1.05), (1e6, .9), (2e6, .75), (3e6, .7), (9e99, .66)]
def fee(kind, q):
    if kind == "isometric": return next(p for lim, p in ISO if q < lim)
    if kind == "puro": return 1.13 * next(p for lim, p in PURO if q <= lim) + 104e3 / q   # + 600 auditor h [N]
    return 104e3 / q + .05            # at cost: audit hours plus a token levy
def cores(m, d, gain, prec=.2, z=1.645, cv=.8, age=10):
    """Cores (both arms, before/after change unpaired) so that z*SE = prec*gain."""
    sd = cv * (m.passive(age) + gain)
    return 2 * max(30, math.ceil(4 * (z * sd / (prec * gain)) ** 2))   # four unpaired groups

def cost(name, case, n, Y, H=100, A=None, over=None, tail=False):
    c = CLASSES[name]; k = dict(CASE[case]); k.update(over or {})
    j = ("worst", "central", "best").index(case); mat = k.pop("mat", case); m = Mat(*c["m"][mat])
    m0 = m
    if "wetover" in k: m = Mat(*c["m"][mat]); m.wet = k["wetover"]
    if "u" in k: m = Mat(*c["m"][mat]); m.De *= k["u"] ** 2
    if "basewet" in k: m0 = Mat(*c["m"][mat]); m0.wet = k["basewet"]     # untreated pile under the site climate
    A = A or c["A"]; d = c["d"]
    tr = treat(m, d, n, Y, H, c["age"], k["eff"], m0); got, tot, base, baseY = tr
    add = credit(tr, k["bm"], tail)
    if "bmp" in k: add = min(got - k["bmp"] * baseY, tot - base - (k["bmp"] - 1) * baseY)   # faster natural uptake, project years only
    gain = add * T / Y                                  # t/ha/y averaged over project years
    emis = n * k["fuel"] + .02
    net = gain - emis
    if net <= 0: return None
    q = net * A; ns = max(1, A / c["site"])
    nc = cores(m, d, got - baseY, age=c["age"]) if got > baseY else 0
    lines = dict(passes=n * k["pas"], hazard=k.get("haz", c["haz"][j]), water=k.get("water", 0), access=k["access"],
                 staff=k["staff"] / A, sites=k["site"] * ns / A, cores=(nc * k["core"] * 2 / Y + ns * 60 * k["core"] / Y) / A,
                 capital=k["cap"] * CRF, closure=k["close"] / Y)
    sub = sum(lines.values()); lines["overhead"] = sub * k["ovh"]
    f = fee(k["fee"], q)
    out = dict(usd=(sub * (1 + k["ovh"])) / net + f, net=net, gross_gain=(got - baseY) * T / Y, add100=gain,
               base100=base * T, got=got * T, factor=net / (got * T / Y), q=q, n=n, Y=Y, fee=f, cores=nc,
               keep=(tot - k["bm"] * base) / max(1e-9, got - baseY), cap=m.N * d * T, baseY=baseY * T / Y,
               lines={a: b / net for a, b in lines.items()})
    return out

NS = (.5, 1, 2, 3, 4, 6, 8, 12, 18, 26, 52); YS = (2, 3, 5, 7, 10, 15)
def best(name, case, **kw):
    r = [x for n in NS for Y in YS if n * Y >= 1 for x in [cost(name, case, n, Y, **kw)] if x]
    return min(r, key=lambda x: x["usd"]) if r else None

# ---------------------------------------------------------------- fresh carbide lime laid in thin lifts
LIFT = {  # lift m, passes/y, baseline multiple on static 10 m pile, placing $/ha per lift, pad capital $/ha, area ha
 "worst": dict(bm=10, place=3 * 230 + 1.31 * 800 * 1.5, pad=79000, per_wet_t=0),
 "central": dict(bm=3, place=3 * 207, pad=5000, per_wet_t=1.31),   # N load+haul (../minerals)
 "best": dict(bm=1, place=2 * 53.7, pad=0, per_wet_t=.22)}          # N loading only
def lift(case, h=.10, n=12, A=5000, over=None):
    k = dict(CASE[case]); k.update(LIFT[case]); k.update(over or {}); m = Mat(*CL[k.get("mat", case)])
    m0 = Mat(*CL[k.get("mat", case)]); m.De *= k.get("u", 1) ** 2
    if "wetover" in k: m.wet = k["wetover"]
    if "basewet" in k: m0.wet = k["basewet"]
    wett = h * m.rho * 10 / .65        # t wet cake per ha and lift (35% water)
    k["place"] = max(k["place"], k["per_wet_t"] * wett)
    left = tot = m.N * h; got = 0
    still = lambda i: front([(h, m.N)], YR * i / n * m.wet, m.De, m.R)
    for i in range(n):           # the first exposure is the laying itself, so it takes no mixing discount
        und = still(i + 1) - still(i); fresh = front([(h, left / h)], YR / n * m.wet, m.De, m.R)
        u = min(left, und + k["eff"] * max(0.0, fresh - und)); got += u; left -= u
    base = k["base_frac"] * tot if "base_frac" in k else k["bm"] * m0.passive(100) / (m0.N * 10) * tot
    gain = (got - base) * T; net = gain - (n + 2) * k["fuel"] - .05
    if net <= 0: return None
    q = net * A; ns = A / 250
    per = dict(passes=(n - 1) * k["pas"], placing=k["place"], pad=k["pad"] * CRF, hazard=(500, 100, 0)[("worst", "central", "best").index(case)],
               access=k["access"], staff=k["staff"] / A, sites=k["site"] * ns / A, cores=120 * k["core"] * ns / A / 1,
               capital=k["cap"] * CRF, closure=k["close"] / 10, water=k.get("water", 0))
    sub = sum(per.values()) * (1 + k["ovh"]); f = fee(k["fee"], q)
    return dict(usd=sub / net + f, net=net, got=got * T, base=base * T, conv=got / tot, q=q, h=h, n=n, fee=f,
                lime_t=A * h * m.rho * 10, lines={a: b / net for a, b in per.items()})
def bestlift(case, **kw):
    r = [x for h in (.03, .05, .1, .15, .2) for n in (1, 2, 4, 6, 12, 26, 52) for x in [lift(case, h, n, **kw)] if x]
    return min(r, key=lambda x: x["usd"]) if r else None

def bisect(f, lo, hi):
    """largest/smallest x with f crossing 5; f monotone."""
    s = f(lo) > 5
    if (f(hi) > 5) == s: return None
    for _ in range(50):
        mid = math.sqrt(lo * hi)
        if (f(mid) > 5) == s: lo = mid
        else: hi = mid
    return hi

def write(name, rows):
    with open(os.path.join(HERE, name), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
r2 = lambda x, k=2: "" if x is None else round(x, k)
usd = lambda x: "no net removal" if x is None else round(x["usd"], 1)

def main():
    v = validation(); write("validation.csv", v)
    print("VALIDATION"); [print(f"  {r['case']:58s} meas {r['measured']:<7} model {r['model']:<8} {r['unit']:12s} x{r['model_over_measured']}") for r in v]
    m = Mat(*CL["central"])
    print(f"\nCENTRAL carbide lime: N {m.N:.0f} mol/m3, De {m.De:.2e}, uptake y1 {m.passive(1)*T:.0f} t/ha, depth {m.passive(1)/m.N*1000:.1f} mm; "
          f"50 y {m.passive(50)*T:.0f}, 100 y {m.passive(100)*T:.0f} t/ha; 10 m pile used in 10 y {m.passive(10)/m.N/10*100:.2f}%, 100 y {m.passive(100)/m.N/10*100:.2f}%")
    wet = Mat(*CL["central"][:4], 1, 6.6)
    print(f"  always moist: y1 {wet.passive(1)*T:.0f} t/ha, {wet.passive(1)/wet.N*1000:.1f} mm; air-film cap {KA*C*YR*T:.0f} t/ha/y; "
          f"68.7% in 1 y needs layer <= {wet.passive(1)/wet.N/.687*100:.1f} cm; 10 m pile at 68.7%/y needs {.687*10*wet.N*T:.0f} t/ha/y = {.687*10*wet.N/(KA*C*YR):.0f}x air-film cap")
    print(f"  50% in 15 d needs layer <= {wet.passive(15/365)/wet.N/.5*1000:.1f} mm")
    rows, led, sup = [], [], []; R = {}
    print("\nCLASSES (cheapest schedule per case)")
    for name, c in CLASSES.items():
        R[name] = {k: best(name, k) for k in CASE}; x = R[name]["central"]
        mc = Mat(*c["m"]["central"])
        one = treat(mc, c["d"], 1, 5, 100, c["age"], .5); four = treat(mc, c["d"], 4, 5, 100, c["age"], .5)
        wt = Mat(*c["m"]["central"]); wt.wet = .9
        wtt = treat(wt, c["d"], 4, 5, 100, c["age"], .5, mc)
        h50 = treat(mc, c["d"], 4, 5, 50, c["age"], .5)
        a = lambda z: credit(z) * T / 5
        b0, b50, b100 = [(mc.passive(c["age"] + y) - mc.passive(c["age"])) * T for y in (1, 50, 100)]
        print(f"  {name:26s} base 1/50/100y {b0:5.1f}/{b50:5.0f}/{b100:5.0f} | till x1 {a(one):5.1f} x4 {a(four):5.1f} | "
              + " | ".join(f"{k} ${usd(R[name][k])}" + (f" (n{R[name][k]['n']} Y{R[name][k]['Y']} net {R[name][k]['net']:.1f} q {R[name][k]['q']/1e3:.0f}k keep {R[name][k]['keep']:.2f} fee {R[name][k]['fee']:.1f} cores {R[name][k]['cores']})" if R[name][k] else "") for k in CASE))
        ac = best(name, "best", over=dict(fee="cost"))
        rows.append(dict(deposit_class=name, bulk_density_kg_m3=c["m"]["central"][0],
            fast_capacity_kgCO2_t_worst_central_best="/".join(str(round(c["m"][k][1] * MC * 1000)) for k in CASE),
            porosity=c["m"]["central"][2], central_saturation=.4, central_wet_share=.6, till_depth_m=c["d"], assumed_surface_age_y=c["age"],
            baseline_1y_t_ha=r2(b0, 1), baseline_50y_t_ha=r2(b50, 0), baseline_100y_t_ha=r2(b100, 0),
            extra_till_1x_t_ha_y_100yrule=r2(a(one), 1), extra_till_4x_t_ha_y_100yrule=r2(a(four), 1),
            extra_till_4x_t_ha_y_50yrule=r2(credit(h50) * T / 5, 1),
            extra_till_4x_plus_wetting_vs_dry_baseline=r2(credit(wtt) * T / 5, 1),
            extra_ridging_1p4x_area_upper=r2(.4 * b0, 1),
            central_schedule=f"{x['n']} passes/y for {x['Y']} y" if x else "", central_net_t_ha_y=r2(x and x["net"], 1),
            programme_ha=c["A"], cost_worst=usd(R[name]["worst"]), cost_central=usd(x), cost_best_defensible=usd(R[name]["best"]),
            best_with_fee_at_cost=usd(ac), best_net_t_ha_y=r2(R[name]["best"]["net"], 1), unused_share=c["unused"], unused_evidence=c["uev"],
            class_area_ha_central=c["area"][1], area_evidence=c["aev"]))
        for k in ("central", "best"):
            z = R[name][k]
            if not z: continue
            led.append(dict(route="in-place", variant=f"{name}, tilled, {k}", evidence_class="model on assumed site", basis_year=2025,
                gross_cost_usd_per_t=r2(z["usd"] * z["factor"], 1), net_factor=r2(z["factor"]), net_cost_usd_per_net_t=r2(z["usd"], 1),
                lowest_credible_usd_per_net_t=r2(R[name]["best"]["usd"], 1), durability_class="A", scale_mt_per_yr_at_that_cost=r2(z["q"] / 1e6, 3),
                items_included="passes; hazard; access; staff; sites; cores; published registry fee; capital 7.5%; closure; overhead; fuel CO2; 100-y baseline",
                items_missing="water; lost cement use; dam-safety work; metals in runoff; permitting; programme set-up and mobilisation; soft-ground access; decommissioning beyond the closure allowance" + ("; favorable stack" if k == "best" else ""),
                binding_constraint="reaction rate" if "tail" in name or "kimb" in name else "diffusion, area and unused tonnage",
                source_keys="criado wis plant isometric puro", tag="D on A"))
    # thin lifts
    print("\nTHIN LIFTS of fresh carbide lime"); L = {k: bestlift(k) for k in CASE}
    for k, z in L.items():
        print("  ", k, None if not z else {a: (round(b, 2) if isinstance(b, float) else b) for a, b in z.items() if a != "lines"}, z and {a: round(b, 2) for a, b in z["lines"].items()})
    lac = bestlift("best", over=dict(fee="cost"))
    zc = L["central"]
    rows.append({**{h: "" for h in rows[0]}, "deposit_class": "carbide_lime_fresh_thin_lifts", "bulk_density_kg_m3": 800,
        "fast_capacity_kgCO2_t_worst_central_best": rows[0]["fast_capacity_kgCO2_t_worst_central_best"], "porosity": .64, "central_saturation": .4, "central_wet_share": .6,
        "baseline_100y_t_ha": r2(zc["base"], 1), "central_schedule": f"{zc['h']} m lift a year, {zc['n']} passes", "central_net_t_ha_y": r2(zc["net"], 1), "programme_ha": 5000,
        "cost_worst": usd(L["worst"]), "cost_central": usd(zc), "cost_best_defensible": usd(L["best"]), "best_with_fee_at_cost": usd(lac), "best_net_t_ha_y": r2(L["best"]["net"], 1),
        "unused_share": "0-60%, see yard row", "unused_evidence": "conflicting", "class_area_ha_central": 5000,
        "area_evidence": "assumed: tops of existing yards"})
    for k in ("central", "best"):
        z = L[k]; led.append(dict(route="in-place", variant=f"fresh carbide lime, thin lifts, {k}", evidence_class="model on assumed site", basis_year=2025,
            gross_cost_usd_per_t=r2(z["usd"] * z["net"] / z["got"], 1), net_factor=r2(z["net"] / z["got"]), net_cost_usd_per_net_t=r2(z["usd"], 1),
            lowest_credible_usd_per_net_t=r2(L["best"]["usd"], 1), durability_class="A", scale_mt_per_yr_at_that_cost=r2(z["q"] / 1e6, 2),
            items_included="as above plus placing and pad", items_missing="water; lost cement use; liner; runoff control; permitting; programme set-up" + ("; favorable stack" if k == "best" else ""),
            binding_constraint="unused lime and flat area", source_keys="criado wis plant isometric puro", tag="D on A"))
    write("classes.csv", rows); write("ledger.csv", led)
    # supply
    print("\nSUPPLY Mt/y (demonstrated is zero everywhere)")
    tot = {}
    for name, c in list(CLASSES.items()) + [("carbide_lime_fresh_thin_lifts", None)]:
        for case, ai in (("central", 1), ("best", 2)):
            z = (L[case] if case == "central" else bestlift("best", A=25000)) if c is None else R[name][case]
            area = 5000 if (c is None and case == "central") else 25000 if c is None else c["area"][ai]
            # existing deposits: tonnes averaged over ten years; thin lifts: capped by unused dry lime: 25% or 60% of 32 Mt/y [D on weak S]
            if z and c is None: q = z["net"] * min(area, (8e6 if case == "central" else 19e6) / (z["h"] * 8000)) / 1e6
            else: q = z["net"] * area * min(1, z["Y"] / 10) / 1e6 if z else 0
            row = dict(deposit_class=name, scenario=case + (" (favorable stack)" if case == "best" else ""), usd_per_net_t=usd(z), area_ha=area)
            for p in (5, 10, 20, 50):
                y = q if z and z["usd"] <= p else 0; row[f"demonstrated_below_{p}"] = 0; row[f"hypothetical_Mt_y_below_{p}"] = round(y, 3)
                # yard and thin lifts use the same land: count only the larger
                g = "carbide" if name.startswith("carbide") else name
                tot.setdefault((case, p), {}); tot[case, p][g] = max(tot[case, p].get(g, 0), y)
            row["project_years"] = z["Y"] if (z and c) else "while unused lime arises"
            row["tonnage_evidence"] = "assumed area; flow extrapolated" if c is None else c["aev"]; sup.append(row)
    for case in ("central", "best"):
        row = dict(deposit_class="TOTAL (carbide counted once)", scenario=case, usd_per_net_t="", area_ha="")
        for p in (5, 10, 20, 50): row[f"demonstrated_below_{p}"] = 0; row[f"hypothetical_Mt_y_below_{p}"] = round(sum(tot[case, p].values()), 3)
        row["project_years"] = ""; row["tonnage_evidence"] = "sum of the above"; sup.append(row); print("  ", case, [row[f"hypothetical_Mt_y_below_{p}"] for p in (5, 10, 20, 50)])
    write("supply_curve.csv", sup)
    # what must be true
    print("\nCARBIDE YARD lines, $/t")
    for k in CASE: z = R["carbide_lime_yard"][k]; print("  ", k, z and {a: round(b, 2) for a, b in z["lines"].items()}, z and round(z["fee"], 2))
    print("\nSENSITIVITY, carbide yard, central then one input to its best value")
    B, K = CASE["best"], CASE["central"]
    f = lambda **o: best("carbide_lime_yard", "central", over=o)["usd"]
    print("   central", round(f(), 1))
    for key in ("pas", "eff", "access", "staff", "site", "core", "ovh", "fee"): print("   ", key, round(f(**{key: B[key]}), 1))
    print("    hazard 0", round(f(haz=0), 1)); print("    material and climate best", round(f(mat="best"), 1))
    print("    area 10000 ha", round(best("carbide_lime_yard", "central", A=10000)["usd"], 1), "| area 100 ha", round(best("carbide_lime_yard", "central", A=100)["usd"], 1))
    print("    wetting (0.9 wet) with 100 mm/y at $0.5/m3:", round(f(wetover=.9, water=500), 1), "; at $0.05:", round(f(wetover=.9, water=50), 1))
    print("    50-y horizon:", round(best("carbide_lime_yard", "central", H=50)["usd"], 1), " crediting the slow tail after the project too:", round(best("carbide_lime_yard", "central", tail=True)["usd"], 1), " baseline zero (pile would be capped):", round(f(bm=0), 1))
    print("\nREACHING $5, carbide yard")
    g = lambda **o: best("carbide_lime_yard", "best", **o)
    print("   favorable stack, puro fee", round(g()["usd"], 2), "isometric", round(g(over=dict(fee="isometric"))["usd"], 2), "at cost", round(g(over=dict(fee="cost"))["usd"], 2))
    print("   favorable stack but eff 0.5:", round(g(over=dict(eff=.5))["usd"], 2), " central material:", round(g(over=dict(mat="central"))["usd"], 2))
    print("   min area, favorable, puro:", bisect(lambda A: g(A=A)["usd"], 20, 1e5), " at-cost fee:", bisect(lambda A: g(A=A, over=dict(fee="cost"))["usd"], 20, 1e5))
    for A in (1000, 5000, 20000):
        z = g(A=A, over=dict(fee="cost")); print(f"   favorable, {A} ha: ex-fee {z['usd']-z['fee']:.2f}, so fee ceiling {5-(z['usd']-z['fee']):.2f} at {z['q']/1e3:.0f} kt/y; schedule {z['n']}x{z['Y']}y net {z['net']:.0f}")
        z = best("carbide_lime_yard", "central", A=A, over=dict(fee="cost")); print(f"   central,   {A} ha: ex-fee {z['usd']-z['fee']:.2f} at {z['q']/1e3:.0f} kt/y")
    for ha in (5000, 25000, 100000):
        z = bestlift("best", A=ha, over=dict(fee="cost")); y = bestlift("best", A=ha, over=dict(fee="isometric")); w = bestlift("best", A=ha)
        print(f"   thin lifts favorable, {ha} ha: fee at cost {z['usd']:.2f}, ex-fee {z['usd']-z['fee']:.2f}; Puro {w['usd']:.2f}; Isometric {y['usd']:.2f}; lime {z['lime_t']/1e6:.0f} Mt/y; net {z['net']:.0f} t/ha/y; lift {z['h']} n {z['n']}")
    t = bisect(lambda A: bestlift("best", A=A)["usd"], 2e4, 1e5); z = bestlift("best", A=t)
    print(f"   thin lifts favorable reach $5 at Puro's fee from about {t:,.0f} ha: lime {z['lime_t']/1e6:.1f} Mt/y, CO2 {z['q']/1e6:.1f} Mt/y")
    for kk, vv in (("eff", .5), ("mat", "central"), ("place", 621), ("per_wet_t", 1.31), ("pas", 93), ("pad", 5000), ("bm", 3)):
        print(f"   thin lifts favorable but {kk} central: {bestlift('best', over={kk: vv})['usd']:.1f}")
    # required uptake per pass: ex-uptake annual cost / (5 - fee)
    for nm, pas, ov, oth, fe in (("central rates, at-cost fee", 93, .15, 404, .3), ("central rates, $3 fee", 93, .15, 404, 3), ("farm rates, at-cost fee", 53.7, .1, 90, .3), ("farm rates, $3 fee", 53.7, .1, 90, 3)):
        print(f"   required net gain per pass at 4/y, {nm}: {(4*pas+oth)*(1+ov)/(5-fe)/4:.0f} t/ha")
    sc = []
    for label, kw in (("yard central", {}), ("yard favorable", {})):
        case = "central" if "central" in label else "best"
        for u in (.6, 1, 2):
            for bm in (1, 3, 9):
                z = best("carbide_lime_yard", case, over=dict(u=u, bmp=bm))
                sc.append(dict(variant=label, treated_uptake_multiple=u, baseline=f"{bm}x model in project years", usd_per_net_t=usd(z)))
    for case in ("central", "best"):
        for u in (.6, 1, 2):
            for bf in (None, .1, .2):
                o = dict(u=u)
                if bf is not None: o["base_frac"] = bf
                z = bestlift(case, A=25000 if case == "best" else 5000, over=o)
                sc.append(dict(variant=f"thin lifts {case}", treated_uptake_multiple=u,
                    baseline="model" if bf is None else f"dumped pile reaches {bf:.0%} of capacity", usd_per_net_t=usd(z)))
    write("scenarios.csv", sc)
    print("\nCHECKER SCENARIOS"); [print("  ", *r.values()) for r in sc]
    for u in (2, 4, 10): print(f"   thin lifts central costs, uptake x{u}: {usd(bestlift('central', over=dict(u=u)))}")
    z = best("carbide_lime_yard", "central", over=dict(eff=1)); print("   yard central, eff 1:", usd(z))
    for e in (.3,): print(f"   yard central, eff {e}:", usd(best("carbide_lime_yard", "central", over=dict(eff=e))))
    mm = Mat(*CL["central"]); print(f"   fresh always-moist {Mat(*CL['central'][:4],1,6.6).passive(1)*T:.1f}; fresh 0.6 moist {mm.passive(1)*T:.1f}; 10-y-old surface {(mm.passive(11)-mm.passive(10))*T:.1f} t/ha/y")
    # arid site (Wuhai: 161 mm rain, 3,025 mm potential evaporation, 41% RH; S in ../evidence/carbide_sites)
    RAIN, PET, SLOW = 161, 3025, 2          # mm/y, mm/y, A: falling-rate drying doubles the time the water lasts
    cake = [.05 * 800 * f / (1 - f) for f in (.35, .40)]     # mm water in a 5 cm lift at 35-40% water, wet basis
    cake10 = .10 * 800 * .40 / .60
    ARID = SLOW * (cake[1] + RAIN) / PET
    MM = .9 * PET - RAIN                    # irrigation to hold a wet surface 90% of the year
    print(f"\nARID SITE: 5 cm lift holds {cake[0]:.0f}-{cake[1]:.0f} mm, 10 cm up to {cake10:.0f} mm; 10 cm lift moist about {SLOW*cake10/(PET/365):.0f} d without rain; "
          f"derived moist share {ARID:.2f} (10 cm: {SLOW*(cake10+RAIN)/PET:.2f}); irrigation {MM:.0f} mm/y (at 0.7 x evaporation: {.9*.7*PET-RAIN:.0f})")
    cases = [("no irrigation, moist 0.35", dict(wetover=.35, basewet=.35), 0),
             (f"no irrigation, moist {ARID:.2f} (derived)", dict(wetover=ARID, basewet=ARID), 0)]
    cases += [(f"irrigated to 0.90, water ${p:.2f}/m3", dict(wetover=.9, basewet=ARID, water=MM * 10 * p), MM) for p in (.5, 1.0)]
    out = []
    for label, o, mm in cases:
        for route, f in (("thin lifts", lambda A: bestlift("best", A=A, over=o)), ("tilled yard", lambda A: best("carbide_lime_yard", "best", A=A, over=o))):
            for A in (5000, 25000, 36000, 1000000):
                z = f(A)
                out.append(dict(route=route, treatment=label, area_ha=A, usd_per_net_t=usd(z), net_t_co2_ha_y=r2(z and z["net"], 1),
                    water_mm_y=round(mm), water_m3_per_t_co2=r2(z and mm * 10 / z["net"], 0) if mm else 0))
                print("  ", *out[-1].values())
    for r in out: r["inputs"] = "favorable"
    for label, o, mm in cases:
        for route, f in (("thin lifts", lambda A: bestlift("central", A=A, over=o)), ("tilled yard", lambda A: best("carbide_lime_yard", "central", A=A, over=o))):
            for A in (5000, 25000):
                z = f(A)
                out.append(dict(route=route, treatment=label, area_ha=A, usd_per_net_t=usd(z), net_t_co2_ha_y=r2(z and z["net"], 1),
                    water_mm_y=round(mm), water_m3_per_t_co2=r2(z and mm * 10 / z["net"], 0) if mm else 0, inputs="central"))
                print("   central", *out[-1].values())
    write("arid.csv", out)
    # referee's one-at-a-time cases on the favorable thin-lift stack (published Puro fee unless stated)
    ACRE = 4046.86
    LINER_HI = (114e3 - 32e3) / ACRE * 1e4   # $/ha: fully lined minus minimally lined algae pond (DOE/NREL slides, S); inferred increment
    LINER_LO = .51 * 1e4                     # $/ha: greenhouse film, material only (../challenge, N); a floor, not an installed liner
    ref = [("favorable stack (base)", 25000, {}, None), ("placing at $1.31 per wet t", 25000, dict(per_wet_t=1.31), 10.5),
           ("central pad $5,000/ha", 25000, dict(pad=5000), 9.8), ("verification at cost", 25000, dict(fee="cost"), 4.3),
           ("uptake 2x model, 5,000 ha", 5000, dict(u=2), 4.5), ("no placing cost", 25000, dict(place=0, per_wet_t=0), 3.1),
           ("uptake 0.6x model", 25000, dict(u=.6), None),
           ("added liner, film material only $0.51/m2", 25000, dict(pad=LINER_LO), None),
           ("added liner, pond-liner increment $20/m2", 25000, dict(pad=LINER_HI), None)]
    out = []
    print("\nREFEREE SENSITIVITY, thin lifts")
    for label, A, o, theirs in ref:
        a = bestlift("best", A=A, over=o); b = bestlift("best", A=A, over={**o, "wetover": .35, "basewet": .35})
        out.append(dict(case=label, area_ha=A, usd_per_net_t_humid=usd(a), referee_usd=theirs or "",
            reproduced="" if theirs is None else ("yes" if abs(a["usd"] - theirs) < .06 else "no"),
            usd_per_net_t_arid_unirrigated_0p35=usd(b), net_t_co2_ha_y_humid=r2(a["net"], 1)))
        print("  ", *out[-1].values())
    write("sensitivity.csv", out)
    # field-test power
    mt = Mat(*CL["central"]); g4 = treat(mt, .25, 4, 1, 1.0001, 10, .5); ideal = treat(mt, .25, 4, 1, 1.0001, 10, 1)
    pure = (g4[0] - g4[3]) * T; idl = (ideal[0] - ideal[3]) * T
    sd = .3 * (mt.passive(10) * T + pure)
    print(f"\nFIELD TEST: 1-y gain at 4 passes central {pure:.0f}, ideal {idl:.0f} t/ha; plot sd {sd:.0f}; min detectable (95%/80%, 6 plots per arm) {2.8*sd*math.sqrt(2/6):.0f} t/ha; paired before/after (sd halved) {2.8*sd/2*math.sqrt(2/6):.0f}")
    for e in (.5, 1):
        a, b = (lift("central", .10, k, over=dict(eff=e, bm=1)) for k in (1, 4)); c12 = lift("central", .10, 12, over=dict(eff=e, bm=1))
        print(f"  fresh 10 cm lift, first year, central material, mixing share {e}: laid once {a['got']:.0f}, 4 passes {b['got']:.0f}, 12 passes {c12['got']:.0f} t/ha")
    print(f"  cement equivalence: {44/74:.3f} t CO2 per t Ca(OH)2 either way")
main()
