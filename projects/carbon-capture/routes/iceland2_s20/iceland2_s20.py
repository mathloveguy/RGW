#!/usr/bin/env python3
"""Second design for air capture beside geothermal stations on basalt (Iceland): cold-air amino-acid cells, steam from the turbines, shared
injection water, spared machines. Steady-state expected cost against 20 % of today's cost.
AI desk model; nothing measured. Standard library, deterministic (seed 20261231). 2025 USD per net tonne, class A, 7.5 % a year.
Functions and the first design come from ../iceland_s20 (and through it ../geo_basalt_t3), run with file output sent to a temporary directory.
Tags: S source opened, U search summary, N sibling note, D derived, A judged."""
import csv, math, os, random, shutil, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROUTES = os.environ.get("ROUTES", os.path.join(HERE, "..")); os.environ["ROUTES"] = ROUTES
TMP = tempfile.mkdtemp(); _src = open(os.path.join(ROUTES, "iceland_s20", "iceland_s20.py"), encoding="utf-8").read()
P = {"__name__": "sibling", "__file__": os.path.join(TMP, "iceland_s20.py")}
exec(compile(_src[:_src.index("\nR = {}\n")], "iceland_s20", "exec"), P); shutil.rmtree(TMP)
ANN, sig, C0, tri_arr, Q, N, YR, KEYS, geo = (P[k] for k in ("ANN", "sig", "C0", "tri_arr", "Q", "N", "YR", "KEYS", "geo")); M = 50_000
def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

# ------------------------------------------------ 1. physical sizing
CONC = 420e-6 * 40.9                                                     # mol CO2 per m3 of air
K25 = P["flux"](25) / CONC * .7 * .6                                     # m/s, sarcosinate at 25 C, wetted and loaded as in the first design [D on N]
CAP = .12                                                                # mol CO2 per mol of amine and pass: 0.35 to 0.23 [S thesis, glycinate]
MW = 127.2; AMINE_KG = 1e6 / 44.01 / CAP * MW / 1000                     # kg of salt circulated per t CO2
VOL = AMINE_KG / MW                                                      # m3 of 1 M solution per t CO2
COLD_T = 314.7                                                           # K, steam at 0.08 bar
ETA2 = 45e6 / (77.2 * (2.773e6 - .174e6)) / (1 - COLD_T / 448.5)         # Theistareykir: 45 MW from 77.2 kg/s at 9 bar (175 C) to 0.08 bar [S]
def power_share(T): return ETA2 * max(0., 1 - COLD_T / (T + 273.15))     # power lost per unit of steam heat taken at T
TREL = 120.; SH = power_share(175.)                                      # checker: 9 bar live steam; the station's documented headers are 9 bar (175 C) and 2 bar (120 C), none at 125 C
def steam_raw(T, lean, rich, dH):
    """Heat of release at T, MWh/t. Carbamate equilibrium p = K (a/(1-2a))^2 with 42 Pa over a 0.42-loaded solution at 20 C [A]; tangent pinch, 50 % margin."""
    K = 42 / (.42 / .16) ** 2 * math.exp(dH / 8.314 * (1 / 293.15 - 1 / (T + 273.15))); w = rich - lean
    top = min(K * ((lean + i * w / 400) / (1 - 2 * (lean + i * w / 400))) ** 2 / (i / 400) for i in range(1, 401))      # highest CO2 pressure the off-steam can reach, Pa
    water = 133.322 * 10 ** (8.07131 - 1730.63 / (T + 233.426))                                                         # Pa, Antoine
    return 1.5 * water / top * 40.7e3 / .04401 / 3.6e6 + 1.5 / 3.6 + .4    # steam + warming the liquid + reaction
_a, _b = 50e3, 120e3                                                     # heat of absorption fitted so that the model returns the published 10.7 GJ/t at 123 C, 0.20 to 0.35
for _ in range(60):
    _m = (_a + _b) / 2
    if steam_raw(123.1, .20, .35, _m) > 10.7 / 3.6: _a = _m
    else: _b = _m
DH = _b
def steam_need(T): return steam_raw(T, .20, .35, DH)
def thermal(T, hold=.25): return AMINE_KG * hold * math.log(1 / .71) / (16 * 168) * math.exp(-29000 / 1.987 * (1 / (T + 273.15) - 1 / 393.15)) * 2   # kg/t
def drift(frac, rounds=3): return VOL * rounds * frac * 1000 * MW / 1000 # kg of salt per t CO2, 1 mol/L
KG_MID = round(thermal(TREL) + drift(1e-5) + .7, 1)
air_kg = P["ol2_heat"] / 35 * 303 / 57 * 1000; passing = air_kg * P["CO2_KG"] * YR / 1e6                                # kg/s of air; kt CO2 a year through Hellisheidi's towers
AH_V = 1.8 / .025                                                        # s/m, wetted area over air flow in a cooling tower: 1.8 gas-side transfer units at 0.025 m/s [A]
takeA = 1 - math.exp(-K25 * AH_V); ktA = passing * takeA * .9; circ = 2206 / 35 * 303
driftA = lambda frac: circ * frac * YR * MW / 1000 / (ktA * 1000)
takeB = 1 - math.exp(-K25 * 250 * 2 / 3.); slower = math.sqrt(1000 / 3.) # uptake goes with the root of hydroxide: 1 M against about 0.003 M in half-used carbonate [A]

# ------------------------------------------------ 2. the plant
STABLE = 100; H_MID = round(steam_need(TREL), 1); HEAT = (round(H_MID * 2.2 / 3, 1), H_MID, round(H_MID * 5.9 / 3, 1)); DUTY = (H_MID * 3.6 / 3.7) ** .65; P_CLOSE, P_CLOG = .08, .30              # checker: clogging as in the first design
COLD = {"Iceland": P["area"](5), "Kenya": P["area"](20, .80)}            # m2 per t/y
STO = {"Iceland": (10, 18, 40), "Kenya": (12, 24, 60)}                   # checker: as first design; no cold shared water shown
XF = {k: P["fan"] * (COLD[k] / P[a] - 1) for k, a in (("Iceland", "A_ice"), ("Kenya", "A_ken"))}   # checker: twice the surface in the same housing, fan energy in proportion [D on A]
def tod(site="Iceland"):
    return {"release": P["unit"] * P["OWN"] * P["INFL"] * .5 * DUTY, "compressor": P["COMP"], "heat link": 50., "packed cells": 192 * .5 / P["TAKE"] + COLD[site], "sorbent fill": 80.}
IN = dict(P["IN"]); IN.update(heat=HEAT)                                  # checker: output and sorbent spreads as in the first design
SPARED = dict(u=(.70, .90, .96), kg=(.8, KG_MID, 10.), sto=(7, 14, 35))   # the author's narrower spreads, now tests
def spec(site="Iceland", over=()):
    r = dict(IN); r.update({k: v for k, v in P["S"][site].items() if k != "loc"}); r["sto"] = STO[site]; r["el"] = tuple(x + XF[site] for x in r["el"]); r.update(over); return r
def plant(site, d, n, today, closed=False, clog=False, over=1., share=None):
    K = P["capital"](site, n, d["lr"], d["price"], d["site"], today, over); cl = .5 if closed else 1.; u = d["u"] * (.95 if clog else 1) * cl
    L = [K * ANN, d["om"] * K * cl, d["staff"] * cl, u * d["kg"] * d["usdkg"] + COLD[site] / d["life"] * cl, u * d["el"] / 1000 * d["pel"], u * d["heat"] * (SH if share is None else share) * d["pel"],
         u * (d["sto"] * d["site"] + (d["clog"] if clog else 0)), u * (d["mrv"] + d["hostfee"])]
    return L, u * (1 - .05 - d["el"] / 1000 * d["carbon"] - d["heat"] * .005) * (1 - d["credit"])
def works(site="Iceland", /, n=STABLE, today=None, **o):
    d = {k: v[1] for k, v in spec(site).items()}; d.update(u=.90, credit=0., hostfee=4.); d.update(o)
    L, net = plant(site, d, n, today or tod(site)); return [x / net for x in L]
def sim(site="Iceland", /, n=STABLE, draws=N, today=None, pclose=P_CLOSE, pclog=P_CLOG, over=None, dead=0., share=None, **o):
    sp = spec(site, o); fs = [(k, tri_arr(sp[k])) for k in KEYS]; ov = tri_arr(over) if over else None; today = today or tod(site)
    tot = [0.] * 8; nets = 0.; cs = []; ip = KEYS.index("price")
    for q in Q[:draws]:
        d = {k: f(q[i]) for i, (k, f) in enumerate(fs)}
        if over: d["lr"] = 0.
        L, net = plant(site, d, n, today, q[-1] < pclose, q[-2] < pclog, ov(q[ip]) if over else 1., share)
        if q[-3] < dead: L = [L[0]] + [0.] * 7; net = 0.
        for j in range(8): tot[j] += L[j]
        nets += net; cs.append(sum(L) / net if net > 0 else math.inf)
    cs.sort(); m = len(cs)
    return dict(net=nets / m, e=sum(tot) / nets, lines=[t / nets for t in tot], p10=cs[m // 10], p50=cs[m // 2], p90=cs[9 * m // 10], share=sum(c <= .2 * C0[site] for c in cs) / m)

# ------------------------------------------------ 3. chance that the stable state is never reached; the step from (b) to (c)
FAIL = {"cold amino-acid cells": .40, "release heated by turbine steam": .20, "host: steam, wells, permit": .20}
def never(rho=.5):
    r = random.Random(20261231 + 7); a, b = math.sqrt(rho), math.sqrt(1 - rho); c = 0
    def inv(p):
        lo, hi = -8., 8.
        for _ in range(60):
            m = (lo + hi) / 2
            if geo["phi"](m) < p: lo = m
            else: hi = m
        return lo
    t = [inv(p) for p in FAIL.values()]
    for _ in range(N):
        z = r.gauss(0, 1); c += any([a * z + b * r.gauss(0, 1) < x for x in t])
    return c / N
GROUPS = [("output below nameplate", ("u",)), ("sorbent loss, price and packing life", ("kg", "usdkg", "life")), ("equipment price, learning, upkeep", ("price", "lr", "om")), ("credit shortfall", ("credit",)),
          ("heat and power: amount and price", ("heat", "pheat", "pel", "el", "carbon")), ("site spread", ("site",)), ("storage, clogging, closure", ("sto", "clog")), ("staff, monitoring, host fee", ("staff", "mrv", "hostfee"))]
def walk(simfn, sp, closes):
    """(b) to (c): release the risk groups one after another, in this order."""
    fx = {k: (v[1],) * 3 for k, v in sp.items()}; fx.update(u=(.9,) * 3, credit=(0.,) * 3, hostfee=(4.,) * 3); out = []; ev = (0., 0.)
    for name, ks in [("if it works", ())] + GROUPS:
        for k in ks: fx[k] = sp[k]
        if "closure" in name: ev = closes
        e = simfn(pclose=ev[0], pclog=ev[1], **fx)["e"]; out.append([name, e, e - out[-1][1] if out else 0.])
    return out

if __name__ == "__main__":
    c0 = C0["Iceland"]; tg = .2 * c0; w = works(); b = sum(w); c = sim(); PN = never()
    geo["C0"] = {"Iceland": (1, 1, 1)}; fall = geo["sim"]("G", "Iceland", geo["MAT"], .02)["e"]; d = (1 - PN) * c["e"] + PN * fall
    first = sim(n=1, over=(1., 1.4, 2.5), dead=1 - (1 - .40) * (1 - .15), u=(.2, .5, .85), price=(1, 1, 1))
    pw = P["works"]("Iceland"); pc = P["sim"]("Iceland"); fl = sum(geo["commodity_floor"]("Iceland")); NL = P["NL"]; share = [.30, .10, .09, .14, .08, .12, .13, .04]; base = tod()
    write("screening.csv", ["move", "quantity", "value", "tag"], [["A", "CO2 passing through Hellisheidi's towers, kt/y", sig(passing), "D on S, A"], ["A", "share taken by the existing fill with absorbent in the loop", sig(takeA, 2), "D on A"], ["A", "CO2 taken, kt/y gross, whole station", sig(ktA, 2), "D"],
        ["A", "absorbent lost by drift at 0.001 %, kg/t", sig(driftA(1e-5), 2), "D on A"], ["A", "same at the EPA factor of 0.02 %, kg/t", sig(driftA(2e-4), 2), "D on S"],
        ["B", "share taken by 2 m of extra fill at 3 m/s", sig(takeB, 2), "D on A"], ["B", "kt/y gross, whole station", sig(passing * takeB * .9, 2), "D"], ["B", "extra fan power at 50 Pa, kWh/t", sig(1000 / (P["CO2_KG"] * takeB) / 1.18 * 50 / .65 / 3.6e6), "D"],
        ["C", "surface with carbonate against 1 M hydroxide, times", sig(slower, 2), "D on A"]] + [["D", "heat of release at %d C, MWh/t (our equilibrium model)" % T, sig(steam_need(T)), "D on A"] for T in (46, 60, 80, 100, 110, 120)] +
        [["D", "published model, MEA from air, 123 C, MWh/t (our model is fitted to it)", sig(10.7 / 3.6), "S"], ["D", "fitted heat of absorption, kJ/mol", sig(DH / 1000), "D"], ["D", "heat of release at 110 C if the heat of absorption is 62 kJ/mol, MWh/t", sig(steam_raw(110, .20, .35, 62e3)), "D on A"], ["E", "sodium carbonate circulated, t per t CO2", sig(105.99 / 44.01), "D"], ["E", "soda ash lost when 5 % stays underground, kg/t", sig(5299.5 / 44.01), "D"], ["E", "its cost at $300 a tonne, $/t", sig(105.99 / 44.01 * .05 * 300), "D on A"]])
    write("budget.csv", ["line", "allowed_at_20pct", "first_design_works", "first_design_steady_expected", "Q_works", "Q_steady_expected", "change_in_expected", "gap_to_allowed"],
          [[NL[j], sig(share[j] * tg), sig(pw[j]), sig(pc["lines"][j]), sig(w[j]), sig(c["lines"][j]), sig(c["lines"][j] - pc["lines"][j]), sig(c["lines"][j] - share[j] * tg)] for j in range(8)] +
          [["TOTAL", sig(tg), sig(sum(pw)), sig(pc["e"]), sig(b), sig(c["e"]), sig(c["e"] - pc["e"]), sig(c["e"] - tg)]])
    spP = P["spec"]("Iceland"); gP = walk(lambda **o: P["sim"]("Iceland", draws=M, **o), spP, (.08, .30)); gQ = walk(lambda **o: sim(draws=M, **o), spec(), (P_CLOSE, P_CLOG))
    write("gap_b_to_c.csv", ["risk_group_released_in_this_order", "first_design_running", "first_design_step", "Q_running", "Q_step"], [[x[0], sig(x[1]), sig(x[2]), sig(y[1]), sig(y[2])] for x, y in zip(gP, gQ)] + [["TOTAL step", "", sig(gP[-1][1] - gP[0][1]), "", sig(gQ[-1][1] - gQ[0][1])]])
    tests = []
    def t(lab, **o): e = sim(draws=M, **o)["e"]; tests.append([lab, sig(e), sig(e / c0, 3)])
    sp_ = dict(base); sp_["release"] *= 1.1; sp_["compressor"] *= 1.5; sp_["packed cells"] *= 1.05
    t("base (first 50,000 draws)")
    t("author's output spread, spares bought", u=SPARED["u"], today=sp_); t("spares bought, output as first design", today=sp_)
    t("author's sorbent loss built from parts (0.8, 3, 10 kg)", kg=SPARED["kg"]); t("author's shared wells and clogging", sto=SPARED["sto"], pclog=.15); t("heat amount as in the first design (2, 2.8, 6 MWh)", heat=(2., 2.8, 6.))
    t("all the author's narrower spreads and spares", u=SPARED["u"], kg=SPARED["kg"], sto=SPARED["sto"], pclog=.15, today=sp_)
    t("fan energy as first written (no rise for the colder, larger surface)", el=P["IN"]["el"])
    t("heat 1.5 MWh", heat=(1.5,) * 3); t("heat free", share=0.); t("steam extracted at 125 C (no such port documented)", share=power_share(125)); t("drift at the EPA factor of 0.02 %", kg=(4 + drift(2e-4) - drift(1e-5),) * 3); t("sorbent loss 1 kg", kg=(1,) * 3); t("sorbent never lost", kg=(0, 0, 0))
    t("output 0.90 every year", u=(.9,) * 3); t("equipment price at its mode", price=(1, 1, 1)); t("no credit shortfall", credit=(0, 0, 0)); t("storage free", sto=(0, 0, 0), pclog=0.)
    t("release part is 70 % of the amine unit, not 50 %", today=dict(base, release=base["release"] * 1.4)); t("release plant at half price", today=dict(base, release=base["release"] * .5)); t("no release plant at all", today=dict(base, release=0.)); t("air cells and first packing free", today=dict(base, **{"packed cells": 0.}))
    t("capital falls 5 % a doubling", lr=(.02, .05, .08)); t("after 10,000 plants", n=10000); t("one plant's learning", n=1)
    def sized(x): return dict(today={k: v * (x / .1) ** (-.35 if k in ("release", "compressor", "heat link") else 0) for k, v in base.items()}, staff=tuple(v * (x / .1) ** -.7 for v in P["S"]["Iceland"]["staff"]))
    t("unit of 0.05 Mt", **sized(.05)); t("unit of 0.3 Mt", **sized(.3))
    for T in (80, 100, 110, 115, 130):
        f = steam_need(T) / steam_need(TREL); k0 = 4 + thermal(T) - thermal(TREL)
        t("release at %d C: heat, plant and loss by the same rules" % T, heat=tuple(x * f for x in HEAT), share=power_share(175 if T > 115 else 120), today=dict(base, release=base["release"] * f ** .65), kg=(1, k0, 20))
    t("0.3 Mt unit and 10,000 plants (composed after the miss)", n=10000, **sized(.3)); t("no release plant and no air cells (composed after the miss)", today=dict(base, release=0., **{"packed cells": 0.}))
    g = steam_need(110) / 2.8; e = P["sim"]("Iceland", draws=M, heat=tuple(x * g for x in (2., 2.8, 6.)), today=dict(P["TODAY"], release=P["RELEASE"] * g ** .65))["e"]
    tests.append(["the FIRST design with the heat this model gives at its 110 C", sig(e), sig(e / c0, 3)])
    lo, hi = 0., 1.
    for _ in range(20):
        m = (lo + hi) / 2
        if sim(draws=10000, today={k: v * (1 - m) for k, v in base.items()})["e"] > tg: lo = m
        else: hi = m
    tests.append(["whole plant must be cheaper by this share for (c) = 20 %", sig(hi) if hi < .9999 else "not enough even free", ""])
    write("tests.csv", ["case", "steady_expected_or_value", "ratio"], tests)
    write("sizing.csv", ["quantity", "value", "tag"], [["wet surface at 5 C, m2 per t/y", sig(COLD["Iceland"]), "D on N"], ["salt circulated, t per t CO2", sig(AMINE_KG / 1000), "D on S"], ["loss by heat at 110 C, kg/t", sig(thermal(110), 2), "D on U, A"], ["loss by heat at 120 C, kg/t", sig(thermal(120), 2), "D on U, A"],
        ["loss by drift at 0.001 %, kg/t", sig(drift(1e-5), 2), "D on A"], ["loss by drift at the EPA factor 0.02 %, kg/t", sig(drift(2e-4), 2), "D on S"], ["loss built from parts, kg/t (test)", KG_MID, "D, A"], ["central loss as first design, kg/t", 4, "N"], ["turbine work over reversible work", sig(ETA2, 2), "D on S"],
        ["power lost per MWh of live 9 bar steam heat", sig(SH), "D on S"], ["price of heat at $40 per MWh of power, $/MWh", sig(SH * 40), "D"], ["power given up, own use and steam, kWh/t", sig(P["el_mid"] + XF["Iceland"] + 1000 * H_MID * SH), "D"]] +
        [["today's price, $ per t/y: " + k, sig(v), "D on S, A" if k in ("release", "compressor") else "A, N"] for k, v in base.items()] + [["sum today", sig(sum(base.values())), "D"], ["sum after 100 plants", sig(P["capital"]("Iceland", 100, .08, today=base)), "D on N"], ["Quest: mean of six years over 1.2 Mt", sig(sum((1.108, 1.138, 1.066, 1.128, .941, 1.055)) / 6 / 1.2), "D on U"]])
    SRC = dict(heat="D on S (10.7 GJ/t at 123 C, MEA); range D on N")
    write("inputs.csv", ["input", "low", "mode", "high", "first_design_low", "first_design_mode", "first_design_high", "source_or_tag"], [[k] + [sig(x) for x in v] + [sig(x) for x in spP[k]] + [SRC.get(k, "as first design")] for k, v in spec().items() if k != "pheat"] +
          [["chance of closure", "", P_CLOSE, "", "", .08, "", "as first design"], ["chance of clogging", "", P_CLOG, "", "", .30, "", "as first design"]] + [["chance never: " + k, "", v, "", "", "", "", "N, A"] for k, v in FAIL.items()])
    take = (P["el_mid"] + XF["Iceland"] + 1000 * H_MID * SH) / 1000; kt = lambda gwh: gwh * .10 / take; net = c["net"]; ken = sim("Kenya", draws=M); ice = kt(5570); kE = kt(385 * 8.0)
    write("supply.csv", ["place", "basis", "nameplate_kt_y", "net_kt_y", "tag"], [["Iceland, all stations", "10 % of 5,570 GWh of geothermal power a year given up", sig(ice, 2), sig(ice * net, 2), "D on U, A"], ["Hellisheidi", "10 % of 303 MW x 8,000 h", sig(kt(2424), 2), sig(kt(2424) * net, 2), "D on S, A"],
        ["Hellisheidi", "injection for air capture in the draft permit", 59, sig(59 * net, 2), "N"], ["Olkaria, Kenya", "10 % of 385 MW x 8,000 h", sig(kE, 2), sig(kE * ken["net"], 2), "D on N, A"],
        ["Hellisheidi", "injection water for 0.1 Mt, kg/s (about 690 kg/s is injected, mostly hot)", sig(P["storage_cost"](21, 40)[0] * 1e8 / YR), "", "D on N"]])
    kb = sum(works("Kenya")); write("kenya_context.csv", ["place", "C0", "target", "steady_works", "steady_expected", "ratio_expected"], [["Kenya (context)", sig(C0["Kenya"]), sig(.2 * C0["Kenya"]), sig(kb), sig(ken["e"]), sig(ken["e"] / C0["Kenya"])]])
    yn = lambda x: "yes" if x <= tg else "no"; tns = ice * net * 1000
    def head(f): return open(os.path.join(ROUTES, "iceland_s20", f), encoding="utf-8").readline().strip().split(",")
    write("ratios.csv", head("ratios.csv"), [["Iceland: geothermal heat beside basalt", "Hellisheidi and similar fields, Iceland", "A", sig(c0), sig(tg), "Q cold-air amino-acid cells, live turbine steam, 0.1 Mt/y", STABLE, sig(fl), sig(b), sig(c["e"]), sig(d), sig(PN, 2), sig(first["e"]), sig(fl / c0, 2), sig(b / c0), sig(c["e"] / c0), sig(d / c0), yn(c["e"]), yn(d), sig(tns, 2), "equipment capital with upkeep (tonnes: 10 % of Iceland's geothermal power; needs new permits)"]])
    write("ledger.csv", head("ledger.csv"), [["iceland2_s20 Iceland", v, "sibling baseline (routes/baseline_t3)" if v[:3] == "cur" else "AI calculation", 2025, "", "", sig(x), sig(l), "A", sig(tns / 1e6, 2), "capital, upkeep, staff, sorbent, packing, power, heat, storage, wells, monitoring, host fee, net factor",
        ("PAPER CASE: " if x <= 100 else "") + ("audited cost" if v[:3] == "cur" else "no such plant; permits, land, grid link"), "equipment capital with upkeep", "iceland_s20;kiani;theista;quest2021", "D"]
        for v, x, l in (("current cost (T3)", c0, float(P["C"]["iceland"]["C0_low"])), ("floor (T3)", fl, fl), ("if it works (T3): after 100 plants", b, fl), ("steady expected (S20)", c["e"], c["p10"]), ("expected (E20)", d, c["p10"]), ("expected (E20): first plant", first["e"], first["p10"]))])
    write("spread.csv", ["steady_expected", "p10", "median", "p90", "share_of_draws_at_or_below_20pct", "net_output_over_nameplate", "first_plant_if_it_works", "first_plant_expected", "fallback_mature_expected", "chance_never"],
          [[sig(c["e"]), sig(c["p10"]), sig(c["p50"]), sig(c["p90"]), sig(c["share"], 2), sig(net), sig(sum(works(n=1, price=1.4))), sig(first["e"]), sig(fall), sig(PN, 2)]])
    for f in ("screening.csv", "sizing.csv", "budget.csv", "gap_b_to_c.csv", "tests.csv", "spread.csv", "ratios.csv", "supply.csv", "kenya_context.csv"): print("==", f); print(open(os.path.join(HERE, f)).read())
