#!/usr/bin/env python3
"""Are the study's cost lines too high? Two operating alkalinity projects rebuilt from documented quantities, then the leading
routes recomputed with documented overhead lines as a LABELED SENSITIVITY.
Standard library, no network, deterministic (seed 20261231). AI desk model; nothing measured by us. 2025 USD per net t CO2, capital 7.5 %/y.
Reads and imports sibling notes (operating_e20, magadi_e20, consent_e20, expected, machines_e20, standing_e20, hub_e20); changes none of them.
Writes inputs.csv, rebuild.csv, lines.csv, river.csv, overhead_by_size.csv, subsidy.csv, routes.csv, ledger.csv. sources.csv is by hand.
ROUTES_DIR may point to the routes folder; default is the parent folder.
Tags: S opened source, D derived, A assumed, U unverified, N sibling note."""
import csv, importlib.util, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROUTES = os.environ.get("ROUTES_DIR") or os.path.join(HERE, "..")
sys.dont_write_bytecode = True
def mod(name, rel):
    s = importlib.util.spec_from_file_location(name, os.path.join(ROUTES, *rel.split("/"))); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
O = mod("operating_e20", "operating_e20/operating_e20.py"); MG = mod("magadi_e20", "magadi_e20/magadi_e20.py")
C = mod("consent_e20", "consent_e20/consent_e20.py"); E = mod("expected", "expected/expected.py")
P = O.P; CRF, N, NS, SEED = .075, 200_000, 40_000, 20261231; sig = P.sig; EUR, GBP, CAD, NOK = 1.13, 1.28, .73, 1 / 10.2
def write(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)

# ---------------------------------------------------------------- registry fee that includes the verifier (Isometric, marine and mineral pathways)
ISO = [(5e3, 30.), (62.5e3, 8.), (1e5, 6.), (5e5, 3.)]                     # S and N at these sizes; log-linear between them [A]
def iso(t):
    if t <= ISO[0][0]: return ISO[0][1]
    for (a, x), (b, y) in zip(ISO, ISO[1:]):
        if t <= b: return x + (y - x) * math.log(t / a) / math.log(b / a)
    return ISO[-1][1]

# ---------------------------------------------------------------- Halifax, from physical quantities: low, mode, high
H = {
 "netper": (.80, .90, .95, "net t credited per t of feed", "S, D", "operator's report: 1,103 t dosed, 1,020.5 net t projected at 10 years = 0.925; registry feed batch 1 (1,103 t): 1.08 t/t gross modeled by Sep 2026, 0.94 after the reported 0.14 t/t emissions, before discount. Modeled uptake, not measured; feed treated as waste, so no calcination emissions are charged"),
 "works": (50, 200, 320, "USD/t feed at the Spanish works", "A on S", "mean Spanish export value of caustic calcined magnesia EUR 205-222/t (2016-20); the feed is a by-product with 57.5 % MgO, so mode is a pro-rata price; no contract price published"),
 "freight": (60, 110, 180, "USD/t ship, port, 1.2 t bags, warehouse, truck", "A", "ships from Spain, Dartmouth warehouse [S]; no price opened"),
 "crew": (4, 6, 9, "people at 10,000 t feed a year", "S, A", "five site operators and a manager named in the 2025 update"),
 "wage": (60e3, 80e3, 110e3, "USD per person-year, loaded", "A", ""),
 "cap": (.6e6, 1.2e6, 3e6, "USD plant at 10,000 t a year", "A on S", "two shipping containers, tank, dosing pump, shelters, trailer [S]; no price"),
 "site": (.03e6, .10e6, .30e6, "USD a year, power, water, host, permits", "A", ""),
 "boat": (1.5e3, 3e3, 6e3, "USD per boat day, 60 days a year", "A on S", "77 trips in 467 days [S] = 60 a year; mostly crewed by Dalhousie University [S]"),
 "bottle": (30, 60, 120, "USD per water sample, 52 weeks x 15", "A on S", "weekly samples [S], number per week assumed"),
 "gear": (50e3, 100e3, 200e3, "USD a year, sensors, mooring, seabed camera", "A on S", ""),
 "model": (1, 2, 4, "people on data and ocean modeling", "A", ""),
 "ovh": (.10, .20, .30, "overhead on crew and monitoring", "N", "study rule"),
}
STUDIES = None
HL = ("alkali", "crew", "upkeep and site", "overhead", "monitoring", "registry and verifier", "capital", "studies and permits")
def halifax(feed, mode, n=N, fix=None):
    """mode 'credited': uptake as the registry credits it. 'expected': 5 % no uptake, 10 % half, 15 % stopped early (study rule)."""
    rng = random.Random(SEED); s = dict.fromkeys(HL, 0.); nt = 0.; per = []
    global STUDIES                                                      # $ a year, carried from the study's model, not rebuilt (checker)
    if STUDIES is None: F_, n_ = O.run("halifax", 1e4, None, True); STUDIES = F_["studies and permits"] * n_
    for _ in range(n):
        x = {k: rng.triangular(v[0], v[2], v[1]) for k, v in H.items()}; u, w, z = rng.random(), rng.random(), rng.random()
        if fix: x.update(fix)
        g = 0. if u < .05 else .5 if u < .15 else 1.; life = 1 - (.2 + .8 * z) if w < .15 else 1.
        if mode == "credited": g = life = 1.
        em = .14                                                        # project emissions stay if uptake fails [S]
        net = feed * ((x["netper"] + em) * g - em) * life; cap = x["cap"] * max(feed / 1e4, .1) ** .6
        crew = x["crew"] * x["wage"] * max(feed / 1e4, .1) ** .5
        mon = (60 * x["boat"] + 780 * x["bottle"] + x["gear"] + x["model"] * 110e3) * max(feed / 1e4, .1) ** .26
        L = dict(zip(HL, (feed * (x["works"] + x["freight"]) * life, crew * life, (cap * .04 + x["site"] * max(feed / 1e4, .1) ** .6) * life,
                          (crew + mon) * x["ovh"] * life, mon * life, iso(max(net, 1.)) * max(net, 0.), cap * CRF * 1.1, STUDIES)))
        for k, v in L.items(): s[k] += v
        nt += net; c = sum(L.values()); per.append(c / net if net > 0 else math.inf)
    per.sort(); return {k: v / nt for k, v in s.items()}, nt / n, per[n // 10], per[n // 2], per[9 * n // 10]

def main():
    write("inputs.csv", ["input", "low", "mode", "high", "what", "tag", "basis"], [[k, *v] for k, v in H.items()])
    # 1 --------------------------------------------------- Halifax at three sizes, and line by line against the study's model
    rows, cmp_, pc = [], [], O.PRICE["halifax"]; fc = O.SIZE["halifax"] / (sum(H["netper"][:3]) / 3)
    sizes = (("2024 as run, 1,103 t feed", 1103.2), ("10,000 t feed a year", 1e4), ("contract size", fc)); keep = {}
    for lab, feed in sizes:
        for md in ("credited", "expected"):
            L, nt, a, b, c = halifax(feed, md); tot = sum(L.values()); keep[lab, md] = (L, nt, tot, a)
            rows.append(["Halifax", lab, md, sig(nt), sig(tot), sig(a), sig(b), sig(c) if c < math.inf else "no removal", *(sig(L[k]) for k in HL)])
        F, n1 = O.run("halifax", feed, None, True); G, n2 = O.run("halifax", feed, None, False)
        rows.append(["Halifax", lab, "study's model, permit held, works", sig(n1), sig(sum(F.values())), "", "", "", *(sig(F[k]) for k in ("alkali", "crew", "upkeep", "overhead", "monitoring")), "in monitoring", sig(F["capital"])])
        rows.append(["Halifax", lab, "study's model, permit held, expected", sig(n2), sig(sum(G.values()))] + [""] * 10)
        keep[lab, "study"] = (F, n1, sum(F.values())); keep[lab, "studyE"] = sum(G.values()); R = keep[lab, "credited"][0]
        for name, new, old in (("alkali", R["alkali"], F["alkali"]), ("crew", R["crew"], F["crew"]), ("upkeep, site", R["upkeep and site"], F["upkeep"]), ("overhead", R["overhead"], F["overhead"]),
                               ("monitoring, registry, verifier", R["monitoring"] + R["registry and verifier"], F["monitoring"]), ("capital", R["capital"], F["capital"]), ("studies and permits", R["studies and permits"], F["studies and permits"]),
                               ("total", keep[lab, "credited"][2], sum(F.values()))):
            cmp_.append([lab, name, sig(old), sig(new) if new else "not rebuilt", sig(new - old), sig(old / new, 2) if new else ""])
    write("rebuild.csv", ["project", "size", "reading", "net_t_per_y", "usd_per_net_t", "p10", "median", "p90", *HL], rows)
    Lc, nt, tc, _ = keep["contract size", "credited"]; per = fc / nt; rest = tc - Lc["alkali"]; be = (pc - rest) / per
    cmp_ += [["contract size", "check: alkali, t per net t (rebuilt / study)", sig(O.feed_for("halifax", O.SIZE["halifax"], True) / O.SIZE["halifax"]), sig(per), "", ""],
             ["contract size", "check: alkali price delivered, USD/t, mean (study / rebuilt)", sig(1400 / 3), sig(Lc["alkali"] / per), "", ""],
             ["contract size", "check: delivered alkali price at which the rebuilt cost equals the contract price, USD/t", "", sig(be), "", ""],
             ["contract size", "check: rebuilt total less the contract price, USD/t", "", sig(tc - pc), "", ""],
             ["contract size", "check: rebuilt total with the cheapest alkali and freight of the range", "", sig(rest + per * 110), "", ""],
             ["contract size", "check: rebuilt total over contract price", "", sig(tc / pc), "", ""],
             ["10,000 t feed a year", "check: study expected / rebuilt expected", sig(keep["10,000 t feed a year", "studyE"]), sig(keep["10,000 t feed a year", "expected"][2]), "", sig(keep["10,000 t feed a year", "studyE"] / keep["10,000 t feed a year", "expected"][2])]]
    # checker: the registry's own feed batches (datapoints of GHG entry rmv_1M1F8QM5V1S042FD: feed t, near field t, far field t)
    for i, (m, nf, ff) in enumerate(((1103.22, 507.042, 680.350), (1223.990, 770.847, 642.394), (2301.207, 1018.947, 1400.271)), 1):
        cmp_.append(["registry batch", f"check: batch {i}, modeled uptake to 24 Sep 2026 per t of feed, before emissions and discount", "", sig((nf + ff) / m), "", ""])
    cmp_.append(["registry batch", "check: batch 1 less 0.14 t/t emissions (operator report), before discount", "", sig((507.042 + 680.350) / 1103.22 - .14), "", ""])
    base_gap = keep["contract size", "study"][2] - pc
    cmp_.append(["contract size", "check: share of the study-to-price gap the rebuild removes, permit held, working", "", sig((keep["contract size", "study"][2] - tc) / base_gap), "", ""])
    best = {k: (v[0] if k in ("works", "freight", "crew", "wage", "cap", "site", "boat", "bottle", "gear", "model", "ovh") else v[2]) for k, v in H.items()}
    cmp_.append(["contract size", "floor: every input at its best end, rebuilt total as credited", "", sig(sum(halifax(fc, "credited", 10, best)[0].values())), "", ""])
    for k, v in (("works", 50), ("works", 320), ("freight", 60), ("freight", 180), ("netper", .724), ("crew", 30), ("wage", 110e3)):
        cmp_.append(["contract size", f"swing: {k} fixed at {v:g}, rebuilt total as credited", "", sig(sum(halifax(fc, "credited", NS, {k: v})[0].values())), "", ""])
    write("lines.csv", ["size", "line", "study_usd_per_net_t", "rebuilt_usd_per_net_t", "rebuilt_minus_study", "study_over_rebuilt"], cmp_)
    for r in rows + cmp_: print(*r, sep=" | ")
    # 2 --------------------------------------------------- river: documented cost of spreading a tonne of lime
    d98, d93 = 128.893 / 75.3, 128.893 / 68.9                          # US GDP deflator to 2025; 1993 and 1998 index values recalled [U]
    doc = [("Nova Scotia doser, 1,000 t/y, planned (1998 CAD 50)", 50 * .674 * d98, "S; hypothetical"), ("lime dosers, literature (1998 CAD 188)", 188 * .674 * d98, "S"),
           ("Maryland doser, 770 t/y (1993 USD 100)", 100 * d93, "S; real"), ("Maryland doser, 362 t/y (1993 USD 155)", 155 * d93, "S; real"),
           ("Agder, Norway, whole programme 2025: NOK 44 M for about 22,100 t", 44e6 * NOK / 22100, "S; real; lakes, gravel and administration included; exchange rate U")]
    F, n = O.run("kvina", O.feed_for("kvina", O.SIZE["kvina"], False)); ft = O.feed_for("kvina", O.SIZE["kvina"], False); yld = n / ft; pr = O.PRICE["kvina"]
    study_t = sum(v for k, v in F.items()) * yld; ym = 76.69 / 1480; rv = [[a, sig(v), t, sig(v / ym), sig(v / yld), sig(v / pr, 2)] for a, v, t in doc]
    rv.insert(0, ["study's model at contract size, every line", sig(study_t), "D", sig(study_t / ym), sig(study_t / yld), sig(study_t / pr, 2)])
    real = [v for a, v, t in doc if "real" in t]; mid = sum(real) / len(real)
    rv += [["mean of the three real programmes", sig(mid), "D", sig(mid / ym), sig(mid / yld), sig(mid / pr, 2)], ["yield measured at Kvina, t/t", sig(ym), "S", "", "", ""], ["mean yield in the study's model, t/t", sig(yld), "N", "", "", ""],
           ["most that limestone can add: 1 CO2 per CaCO3, t/t, before any loss", ".44", "D", "", "", ""], ["first Nova Scotia site, sellers' 2023 application: 260 t a year at USD 387", "387", "S; price offer", "", "", ""]]
    write("river.csv", ["item", "usd_2025_per_t_lime_or_value", "tag", "usd_per_net_t_at_Kvina_yield", "usd_per_net_t_at_study_mean_yield", "yield_needed_to_meet_458"], rv)
    for r in rv: print(*r, sep=" | ")
    # 3 --------------------------------------------------- what sellers and registries say monitoring costs, by size
    app = [("Carbin Minerals, mineral", 320, 17, None), ("Noya, capture machine", 700, 200, 0), ("Kodama, buried wood", 820, 111, None), ("Arbor, biomass with storage", 1000, 50, 25), ("Carbon Lockdown, buried wood", 2000, 100, 0),
           ("Seafields, sunk seaweed", 2032, 30, 5), ("Cella, mineral storage", 2198, 15, None), ("Andes, soil microbes", 5000, 98.95, 6.28)]
    study = lambda t: (.3 + .55 + 1.) / 3 * 1e6 * (max(t, 5e3) / 1e5) ** P.EXP / t
    sz = [["application, 2022", a, t, m, "" if f is None else f, sig(study(t)), sig(P.fee(t) / t), "S; sellers' forecast, not accounts"] for a, t, m, f in app]
    med = sorted(x[2] for x in app); med = (med[3] + med[4]) / 2
    sz.append(["median of the eight", "", "", sig(med), "", "", "", "D"])
    sz.append(["operating, 2024", "Charm, tests on bio-oil, per t of oil", "", "215 to 21.6", "", "", "", "S; Sept 2024 to Jan 2025"])
    sz.append(["operating", "ADM Decatur, injection monitoring build 49.4 M and running 3.85 M, per t injected", 515878, "18.8", "", sig(study(515878)), sig(P.fee(515878) / 515878), "N on S; research-grade, mixed with injection"])
    for t in (1e3, 1e4, 1e5, 1e6): sz.append(["by size", f"{t:,.0f} t a year", int(t), {1e3: "15-200 (sellers)", 1e4: "none found", 1e5: "none found", 1e6: "1-4 (storage only)"}[t], sig(iso(t)), sig(study(t)), sig(P.fee(t) / t), "S, N, D"])
    sz.append(["this note's rebuild, judged", "Halifax outfall at 2024 size, monitoring line", int(keep[sizes[0][0], "credited"][1]), sig(keep[sizes[0][0], "credited"][0]["monitoring"]), "", sig(study(keep[sizes[0][0], "credited"][1])), "", "A"])
    write("overhead_by_size.csv", ["kind", "who", "t", "documented_measurement_usd_per_t", "documented_registry_and_verifier_usd_per_t", "study_measurement_usd_per_t", "study_registry_fee_usd_per_t_no_auditor", "tag"], sz)
    for r in sz: print(*r, sep=" | ")
    # 4 --------------------------------------------------- outside money, bounded
    sb = []
    for who, pub, inv, con, ver, price in (("Planetary", 455300 * CAD, 22e6 * CAD, 115211, 9005.12, pc), ("CarbonRun", 674880 * CAD + 1e6, None, 55442, 76.69, pr)):
        al = pub + (inv or 0); sb.append([who, sig(pub), sig(inv) if inv else "amount not found", sig(pub / con), sig(al / con), sig(al / ver), sig(price), sig(price + al / con), "S on amounts; D; no document ties the money to these tonnes"])
    write("subsidy.csv", ["seller", "public_and_grant_usd", "investors_usd", "grants_per_contracted_t", "all_money_per_contracted_t", "all_money_per_verified_t", "contract_price", "price_plus_all_money_per_contracted_t", "tag"], sb)
    for r in sb: print(*r, sep=" | ")
    # 5 --------------------------------------------------- leading routes, line swaps
    RT, LG = [], []
    crewr = keep["10,000 t feed a year", "study"][0]["crew"] * keep["10,000 t feed a year", "study"][1] / (keep["10,000 t feed a year", "credited"][0]["crew"] * keep["10,000 t feed a year", "credited"][1])
    def add(name, cls, real, pub, base, lo, hi, zero, what, staff="", mt="", p10=""):
        assert abs(base / pub - 1) < .012, (name, base, pub)
        RT.append([name, cls, real, sig(pub), sig(base), sig(lo), sig(hi), sig(staff) if staff != "" else "no such line", sig(zero), sig((1 - zero / base) * 100, 2), what]); print(*RT[-1], sep=" | ")
        for v, x in (("documented overhead, low", lo), ("documented overhead, high", hi)):
            LG.append([name, "expected (E20) SENSITIVITY: " + v, "AI model on desk inputs; line swap in a sibling note's model", 2025, "", "", sig(x), p10, cls, mt, "as the sibling note; only monitoring, registry and method lines changed",
                       ("PAPER CASE: " if x <= 100 and real != "yes" else "") + "not a new estimate; the published level stands; P10 not recomputed where blank", "documents on monitoring cost at this size", "isometric_pricing;puro;frontier_apps;sibling note", "D on S, N, A"])
    lowfee = lambda t: P.fee(t) + 9000 * EUR                               # Puro plus an average EU auditor
    # Lake Magadi
    nm = "1 Mt a year"; X = MG.draws(nm, NS); q = MG.flow(nm); od = MG.ODDS["central"][nm]; f0 = MG.fee; r = lambda ch=None: MG.mix(MG.means([{**x, **ch(x)} for x in X] if ch else X, q), *od)
    base, t = r(); m0 = sum(MG.works(x, q, False, True)[0]["monitoring and registry"] for x in X[:5000]); tn = sum(MG.works(x, q, False)[1] for x in X[:5000])
    MG.fee = lambda s: 0.; meas = (sum(MG.works(x, q, False, True)[0]["monitoring and registry"] - x["protocol"] * 1e6 * CRF for x in X[:5000])) / tn
    MG.fee = lowfee; lo = r(lambda x: {"protocol": 0., "mrv1": x["mrv1"] * .45 / meas})[0]
    MG.fee = lambda s: iso(s) * s; hi = r(lambda x: {"mrv1": x["mrv1"] * 4 / meas})[0]
    MG.fee = f0; st = r(lambda x: {"staff": x["staff"] / crewr})[0]
    MG.fee = lambda s: 0.; ze = r(lambda x: {"protocol": 0., "mrv1": 0., "staff": 0., "desk": 0., "dev": 0.})[0]; MG.fee = f0
    add("Lake Magadi brine to the sea", "A", "no", 559, base, lo, hi, ze, f"measurement {sig(meas)} -> 0.45 / 4 USD/t; fee Puro with auditor / Isometric; method work 0 / kept", st, f"{t / 1e6:.3g}")
    # Rosignano
    ws = C.worlds(False); g0 = C.puro_fee; W = (.02, .10)
    def ros(ch, fee):
        C.puro_fee = fee; v = C.mix(C.means([(({**w[0], **ch(w[0])}),) + w[1:] for w in ws], C.CHECK_SHARE), *W, 0.); C.puro_fee = g0; return v
    base, t = ros(lambda c: {}, g0)[:2]; held = C.means(ws[:20000], C.CHECK_SHARE)["full"]; mt_ = held[1]
    ms = sum(w[0]["mrv1"] for w in ws[:20000]) / 20000 * (mt_ / 1e5) ** P.EXP / mt_
    lo = ros(lambda c: {"protocol": 0., "mrv1": c["mrv1"] * 15 / ms}, lambda s: (g0(s)[0] + 9000 * EUR, g0(s)[1]))[0]
    hi = ros(lambda c: {"mrv1": c["mrv1"] * max(1., 30 / ms)}, lambda s: (0., iso(s)))[0]
    st = ros(lambda c: {"fte1": c["fte1"] / crewr}, g0)[0]; ze = ros(lambda c: {"protocol": 0., "mrv1": 0., "fte1": 0., "desk": 0., "permit": 0.}, lambda s: (0., 0.))[0]
    add("Rosignano soda works outfall", "A", "no", 605, base, lo, hi, ze, f"measurement about {sig(ms)} -> 15 / {sig(max(ms, 30))} USD/t (sellers' forecasts at 1-5 kt); fee as above; method work 0 / kept", st, f"{t / 1e6:.3g}")
    # checker: the same outfall monitoring budget this note rebuilds for Halifax, scaled to each route's size (size^0.26)
    L_, n_ = keep["10,000 t feed a year", "credited"][:2]
    def outfall(t): return L_["monitoring"] * n_ * (t / n_) ** .26 / t
    x1 = outfall(mt_); v1 = ros(lambda c: {"mrv1": c["mrv1"] * x1 / ms}, g0)[0]
    MG.fee = lowfee; tm = tn / 5000; x2 = outfall(tm); v2 = r(lambda x: {"mrv1": x["mrv1"] * x2 / meas})[0]; MG.fee = f0
    for nm_, cl, pub_, v, x, t_ in (("Rosignano, outfall monitoring as rebuilt at Halifax", "A", 605, v1, x1, mt_), ("Lake Magadi, outfall monitoring as rebuilt at Halifax", "A", 559, v2, x2, tm)):
        RT.append([nm_, cl, "no", pub_, "", "", sig(v), "", "", "", f"measurement {sig(x)} USD/t at {sig(t_)} t a year, from this note's judged Halifax monitoring budget"])
        LG.append([nm_.split(",")[0] + (" soda works outfall" if "Rosi" in nm_ else " brine to the sea"), "expected (E20) SENSITIVITY: monitoring as rebuilt at the Halifax outfall", "AI model on desk inputs; line swap in a sibling note's model", 2025, "", "", sig(v), "", cl, "", "only the measurement line changed", "not a new estimate; the published level stands; P10 not recomputed", "a documented outfall monitoring budget", "sibling note", "D on A"])
    # first capture machine
    K = E.load("machines_e20/machines_e20.py", "\nCASES = ["); D = K["draws"](K["HYD1"], K["P_NEVER"]); ma = lambda v: K["stats"](K["first_hyd"], [dict(d, mrv=v) for d in D] if v is not None else D, 500000)
    b = ma(None); nt = b["net_mt"] * 1e6; lowm = 1 + lowfee(nt) / nt; him = 4 + iso(nt)
    add("First large capture machine", "A", "no; one is starting up", 916, b["expected"], ma(lowm)["expected"], ma(him)["expected"], ma(0.)["expected"], f"monitoring and registry 2/3.5/7 -> {sig(lowm)} / {sig(him)} USD/t", "", f"{b['net_mt']:.3g}")
    # iron and slash, through expected.py's own routes
    RR = {r.key: r for r in E.ROUTES_}; ir = RR["iron"]; I0 = dict(E.SEA["IRON"]); tabs = ir.tables()
    def irn(**k):
        E.SEA["IRON"].update(k); v = E.ratio(*ir.run(N, tabs, 5e5)[:2]); E.SEA["IRON"].clear(); E.SEA["IRON"].update(I0); return v
    base = irn(); rr = lambda v: (v, v, v)
    add("Ocean iron, 100-year count", "B", "no; only research is allowed", 140, base, irn(verify_t=rr(.23), mrv_year=rr(10e6)), irn(verify_t=rr(3.), mrv_year=rr(32e6)), irn(verify_t=rr(0.), mrv_year=rr(0.), permit_year=rr(0.)),
        "programme 10-20 -> 10 / 32 M USD a year (planned research programme); fee 0.5-2 -> 0.23 / 3 USD/t", "", "0.984")
    sl = RR["slash"]; tabs = sl.tables(); wood = E.RED["wood"]
    def sla(fee=None, mon=None, eng=None):
        def f(d, h, keep_, ch4, L, burned):
            c = dict(h=h, keep=keep_, ch4=ch4, fuel=E.lerp(.02, .05, .08, L), fee=E.lerp(1.02, 6, 6, L) if fee is None else fee, mon=E.lerp(.25, 3, 6, L) if mon is None else mon, eng=E.lerp(.1, 1, 2, L) if eng is None else eng)
            n_, l = E.rwood(c); q_ = n_ * d; return (h * 1.1 * d, q_) if q_ <= 0 else (sum(l.values()) * q_, q_ * burned)
        o = sl.model; sl.model = f; v = E.ratio(*sl.run(N, tabs, 1e6)[:2]); sl.model = o; return v
    add("Forest slash buried", "B", "no", 85.2, sla(), sla(1.02, .25), sla(5., 7.85), sla(0., 0., 0.), "monitoring 0.25-6 -> 0.25 / 7.85; fee 1.02-6 -> 1.02 / 5 USD/t", "", "0.530")
    small = sla(5., 105.5); RT.append(["Forest slash buried, at 1-2 kt a year as two sellers forecast", "B", "no", "", "", "", sig(small), "", "", "", "measurement 100-111 USD/t; handling not rescaled"])
    # ethanol CO2
    a = next(r for r in csv.DictReader(open(os.path.join(ROUTES, "hub_e20", "lines.csv"), encoding="utf-8")) if r["key"] == "1c"); tot, reg, inj = float(a["total"]), float(a["registry"]), float(a["injection and monitoring"])
    add("Ethanol fermentation CO2, ADM Decatur (not air capture)", "A", "yes", 75, tot, tot - reg + .25, tot - reg + iso(5e5), tot - reg - inj, "registry 2.0 -> 0.25 (low-price registry) / 3 USD/t; monitoring is inside injection and kept; last column drops all injection too", "", "0.477")
    # forest, class C
    S = E.load("standing_e20/standing.py", "\nSURV = []"); cs = S["CASES"]["Acre, all degraded pasture"]; z = lambda **k: S["simulate"]({**cs, **k})[30]
    b = z(); nomrv = z(mrv=(0, 1e-9, 0))["e"]; S["LEVY"] = 0.; nolevy = z(mrv=(0, 1e-9, 0))["e"]; line = b["e"] - nomrv
    add("Forest regrowth, Acre", "C", "priced land, no contracted site", 58.4, b["e"], nomrv + .17, nomrv + 8.3, nolevy, f"monitoring {sig(line)} -> 0.17 / 8.3 USD/t (low: search summary only [U]; high: survey mean for forests, GBP 6.5)", "", sig(1e5 * b["t"] / 30 / 1e6))
    RT.append(["check: crew line, study over rebuilt at 10,000 t feed (used in the staff column)", "", "", "", "", "", "", sig(crewr), "", "", ""])
    write("routes.csv", ["route", "storage_class", "operates_today", "published_expected", "reproduced_here", "documented_low", "documented_high", "staff_cut_by_Halifax_crew_ratio", "bound_all_overhead_lines_zero", "most_overhead_could_explain_percent", "what_was_swapped"], RT)
    LG.insert(0, ["magnesia added at a power-station outfall, Halifax", "expected (E20) rebuilt from documented quantities, 10,000 t feed a year, permit held", "AI rebuild of an operating project; verified tonnes rest on modeled uptake", 2025, "", "", sig(keep["10,000 t feed a year", "expected"][2]), sig(keep["10,000 t feed a year", "expected"][3]), "A",
               f"{keep['10,000 t feed a year', 'expected'][1] / 1e6:.2g}", "alkali at works; freight; crew; plant; site; monitoring; registry with verifier; overhead; uptake failure; early stop; studies and permits carried from the study model", "alkali price and freight not documented; company head office; refused applications; upstream emissions of the feed (treated as waste)", "price of by-product magnesia", "omr_tc24;registry_prj;igme;planetary_ns", "D on S and A"])
    LG.insert(1, ["magnesia added at a power-station outfall, Halifax", "expected (E20) rebuilt from documented quantities, contract size, permit held", "AI rebuild of an operating project; size not yet reached", 2025, "", "", sig(keep["contract size", "expected"][2]), sig(keep["contract size", "expected"][3]), "A",
               f"{keep['contract size', 'expected'][1] / 1e6:.2g}", "as above", "as above; plant of this size not built", "price of by-product magnesia", "omr_tc24;registry_prj;igme;planetary_ns", "D on S and A"])
    write("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), LG)
if __name__ == "__main__": main()
