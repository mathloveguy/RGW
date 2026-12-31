#!/usr/bin/env python3
"""What happens to the $20 verdict when each accounting rule is relaxed, one at a time and together.
Standard library, no network, deterministic (seed 20261231). Reuses the sibling notes' own models read-only: their functions are
loaded with file writing switched off, rerun, and compared with the figure the note printed (relaxations.csv, rows "check").
Writes matrix.csv, relaxations.csv and sets.csv here. 2025 USD per net t of CO2. Tags: S source, N sibling note, D derived, A assumed.
"""
import sys; sys.dont_write_bytecode = True
import contextlib, csv, io, math, os, random
HERE = os.path.dirname(os.path.abspath(__file__)); ROUTES = os.path.dirname(HERE)
SEED, INF = 20261231, math.inf
CAP, LOW, FLAT = .075, .03 / (1 - 1.03 ** -30), .03       # study rule; 3 % real with capital repaid over 30 years (5.10 %/y); interest only
RATES = (CAP, LOW, FLAT)

def load(rel, until=None, start=None, swap=(), ns=None):
    p = os.path.join(ROUTES, *rel.split("/"))
    with open(p, encoding="utf-8") as f: s = f.read()
    if until: s = s[:s.index(until)]
    if start: s = s[s.index(start):]
    for a, b in swap:
        assert s.count(a) == 1, (rel, a); s = s.replace(a, b)
    s = s.replace("\ndef write(", "\ndef _write(").replace("\ndef w(", "\ndef _w(")
    off = lambda *a, **k: None
    if ns is None: ns = {"__name__": "sibling", "__file__": p}
    ns.update(write=off, w=off)
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(s, p, "exec"), ns)
    return ns
def table(rel):
    with open(os.path.join(ROUTES, *rel.split("/")), newline="", encoding="utf-8") as f: return list(csv.DictReader(f))
def sig(x, n=3):
    if x is None: return ""
    if isinstance(x, str): return x
    if x == INF: return "no removal"
    if abs(x) < 1e-12: return "0"
    d = n - 1 - math.floor(math.log10(abs(x))); return f"{round(x, d):.{max(d, 0)}f}"

REL = []                                                   # relaxations.csv
def note(route, what, value, src, tag="D on N", unit="USD/net t"): REL.append([route, what, sig(value) if not isinstance(value, str) else value, unit, src, tag])
def check(route, mine, theirs, src, tol=.02):
    ok = abs(mine / theirs - 1) <= tol
    REL.append([route, "check: strict figure rebuilt here against the note's", f"{sig(mine)} against {sig(theirs)}", "USD/net t", src, "agrees" if ok else "DIFFERS"])
    assert ok, (route, mine, theirs)

class R:
    """One route. c[rate, fee] = expected cost per net t; cc = the same for typical conditions. credit, ccredit = avoided real cost per net t: (low, high)."""
    def __init__(s, key, name, cls, src, site, mt, c, cc, credit=None, ccredit=None, nomin=None, pay=None, why="", missing=""):
        s.__dict__.update(locals()); R.all.append(s)
    def cost(s, avoid=None, nofee=False, rate=CAP, central=False, nomin=False):
        t = s.cc if central else s.nomin[0] if nomin and s.nomin else s.c
        cr = s.ccredit if central else s.nomin[1] if nomin and s.nomin else s.credit
        if t is None: return None
        v = t[rate, not nofee]
        return v if avoid is None or cr is None else v - cr[avoid]
R.all = []

# ================================================================ avoided acid: price of 1,000 equivalents
H2SO4 = 120 * 49.04e-3                                     # N, A: replication/effluent CASES central, 120 USD/t of 100 % acid, 49.04 kg per 1,000 eq
HCL33 = 94.2 / (330 / 36.46)                               # S: Intratec page, Germany, 33 % HCl, contract, delivered, May 2026 (sources.csv)
HCLCN = 21.3 / (310 / 36.46)                               # S: same page, China, 31 % HCl, spot, at the works
HCL_LOW, HCL_HIGH = 0., 150. / (330 / 36.46)            # A, set by the check on S points (sources.csv): 0 = acid with no market; 150 USD/t of 33 % = bulk border values 2021-23
ACID = (HCL_LOW, HCL_HIGH)                                # low and high worth of the acid not used; this works doses hydrochloric, not sulfuric
for lab, v, src, tag in (("sulfuric acid at $120/t of pure acid", H2SO4, "replication/effluent/replication.py, CASES central acid price", "A in note"),
                    ("hydrochloric acid, 33 %, high case $150/t", HCL_HIGH, "sources.csv: bulk values", "A on S"),
                    ("hydrochloric acid, 33 %, at $94.2/t delivered in Germany", HCL33, "sources.csv: intratec_hcl", "D on S"),
                    ("hydrochloric acid, 31 %, at $21.3/t at a Chinese works", HCLCN, "sources.csv: intratec_hcl", "D on S")):
    note("wastewater", "value of acid not used: " + lab, v, src, tag, "USD per 1,000 equivalents")

# ================================================================ 1. alkaline wastewater: effluent_sites model, consent_e20 weights
ES = load("effluent_sites/effluent_sites.py", swap=(("    return state, net, eq\n", "    return state, net, (eq, dosed_left, leak)\n"),))
CE = load("consent_e20/consent_e20.py")                      # restates the site model; settled consent weights
CH = {z["outcome_or_item"].split(":")[0].split(" (")[0]: float(z["central"].split()[0]) / 100 for z in table("consent_e20/chances.csv") if z["central"].endswith("%")}
PF, PP = CH["full consent"], CH["lasting partial consent"]
SETTLED_W = "second session, central 2/10/88"
CEX = {(z["deployment"], z["acid_usd_per_t_33pct"]): z for z in table("consent_e20/expected.csv") if z["kind"] == "expected" and z["weights"] == SETTLED_W}
CTH = {z["item"]: float(z["settled_2_10_88"]) for z in table("consent_e20/thresholds.csv")}
assert (PF, PP) == (.02, .10) and SETTLED_W.endswith(f"{round(PF * 100)}/{round(PP * 100)}/{round((1 - PF - PP) * 100)}")
_puro, _paper, _min = CE["puro_fee"], CE["PAPER_MEQ"], CE["MIN_NET"]

def eff_new(size=None, minimum=None):
    """size None: Rosignano; else a paper works of that net t/y before losses. Returns cost per net t, acid keq per net t, net t/y"""
    CE["MIN_NET"] = _min if minimum is None else minimum
    CE["PAPER_MEQ"] = _paper if size is None else size / (CE["MCO2"] * 1e6 * .70 * .95)
    ws = CE["worlds"](size is not None); o = {}
    for r in RATES:
        for fee in (True, False):
            CE["CRF"] = r; CE["puro_fee"] = _puro if fee else (lambda n: (0., 0.))
            m = CE["means"](ws, CE["CHECK_SHARE"]); o[r, fee] = CE["mix"](m, PF, PP, 0.)[0]
            if r == CAP and fee:
                net = CE["mix"](m, PF, PP, 0.)[1]; keq = (PF * m["full"][2] + PP * m["partial"][2]) / net
    CE["CRF"], CE["puro_fee"], CE["MIN_NET"], CE["PAPER_MEQ"] = CAP, _puro, _min, _paper
    return o, keq, net

def eff_sum(acc, c, w, protocol):                            # alumina sites only (notes): the site note's own weights
    st, net, (eq, left, leak) = w; go = st not in ES["OUT"]
    for r in RATES:
        ES["CRF"] = r
        for fee in (True, False): acc[r, fee] = acc.get((r, fee), 0.) + ES["standalone_cost"](c, st, net, protocol, fee)
    if go:
        acc["net"] = acc.get("net", 0.) + net
        if leak == 1.0: acc["keq"] = acc.get("keq", 0.) + eq * 1e3 * left       # thousand equivalents of acid no longer dosed; none if it is an unavoidable by-product
def eff_real(minimum, n):
    ES["MIN_NET"] = minimum; rng = random.Random(SEED); A = {s: {} for s in ES["SITES"]}
    for _ in range(n):                                     # same order of draws as effluent_sites.simulate
        shared = rng.random(); cs = [ES["site_costs"](rng) for _ in ES["SITES"]]; ws = [ES["site_draw"](rng, s, shared) for s in ES["SITES"]]
        p = ES["tri"](rng, .3e6, 1e6, 3e6)
        for v in ((2e5, 3.5e5, 6e5), (.5, 1., 2.), (.1, .2, .3)): ES["tri"](rng, *v)
        for s, c, w in zip(ES["SITES"], cs, ws): eff_sum(A[s], c, w, p)
    ES["MIN_NET"] = 5000.; return A
def per(a): return {k: v / a["net"] for k, v in a.items() if isinstance(k, tuple)}, a["keq"] / a["net"]

NE = 200_000
real = eff_real(5000., NE)
exprow = {(z["scenario"], z["deployment"]): z for z in table("effluent_sites/expected.csv")}
EX = load("expected/expected.py")                          # also gives slash, wood, char, lime, pools and the effluent central case
EF = EX["EFF"]; _reg, _iso = EF["registry"], EF["iso_fee"]
def eff_central(net):
    out = {}; meq_base = net / (.7 * .95)
    for r in RATES:
        EX["CRF"] = r
        for fee in (True, False):
            EF["registry"] = _reg if fee else (lambda *a: (0., 0., 0.))
            c, q = EX["effluent"](meq_base, 1, .7, 1, 0, 1, 1, 1); out[r, fee] = c / q
    EX["CRF"] = CAP; EF["registry"] = _reg
    return out, net / (.7 * .95) / 44.01e-6 / 1e3 / net     # thousand eq of acid per net t
KEQ = {}
def eff_route(key, name, site, a, a0, net_c, mt, checkval, src):
    c, k, _ = a; cc, kc = eff_central(net_c); KEQ[key] = (k, c[CAP, True], kc)
    check(name, c[CAP, True], checkval, src)
    nm = None
    if a0: c0, k0, _ = a0; nm = (c0, (k0 * ACID[0], k0 * ACID[1]))
    r = R(key, name, "A", "air", site, mt, c, cc, (k * ACID[0], k * ACID[1]), (kc * ACID[0], kc * ACID[1]), nm, ("ocean alkalinity contract average, claims_e20/table.csv (Planetary)", 272.),
          "avoided cost is acid", "")
    note(name, "acid not used, thousand equivalents per expected net t", k, src + "; saved only if consent is given and the acid is not an unavoidable by-product (15 % chance it is)", unit="1,000 eq")
    note(name, "acid price at which expected cost, acid credited, is $20", (c[CAP, True] - 20) / k, "this script", unit="USD per 1,000 equivalents")
    note(name, "the same as a price of 33 % hydrochloric acid", (c[CAP, True] - 20) / k * 330 / 36.46, "this script", unit="USD/t of 33 % acid")
    return r
ROS, ROS0 = eff_new(), eff_new(minimum=0.)
ros = eff_route("eff_ros", "Wastewater, Rosignano", "documented works", ROS, ROS0, 500e6 * 44.01e-6 * .7 * .95, ROS[2] / 1e6,
                float(CEX["Rosignano", ""]["expected_usd_per_net_t"]), "consent_e20/expected.csv, strict, " + SETTLED_W)
check(ros.name + ", capital at 3 % over 30 years", ros.c[LOW, True], CTH["Rosignano, expected, capital at 3 % over 30 years (5.1 % a year)"], "consent_e20/thresholds.csv")
for _p in ("87.5", "150"):
    check(f"{ros.name}, acid credited at {_p} USD/t", ros.c[CAP, True] - KEQ["eff_ros"][0] * float(_p) / (330 / 36.46), float(CEX["Rosignano", _p]["expected_usd_per_net_t"]), "consent_e20/expected.csv")
note(ros.name, "expected tonnes", ROS[2], "consent_e20 model", unit="net t/y")
note(ros.name, "expected tonnes with no minimum size", ROS0[2], "consent_e20 model with MIN_NET = 0", unit="net t/y")
note(ros.name, "acid price at which expected cost, acid credited, is zero", ros.c[CAP, True] / KEQ["eff_ros"][0] * 330 / 36.46, "this script", unit="USD/t of 33 % acid")
check(ros.name + ", typical conditions", ros.cc[CAP, True], 87.09, "expected/expected.py, check of eff_ros at 500 million equivalents")
note(ros.name, "acid price needed with fee dropped and capital at 3 % as well, as 33 % hydrochloric acid", (ros.c[LOW, False] - 20) / KEQ["eff_ros"][0] * 330 / 36.46, "this script", unit="USD/t of 33 % acid")
note(ros.name, "acid at the Chinese price", ros.c[CAP, True] - KEQ["eff_ros"][0] * HCLCN, "this script")
note(ros.name, "acid at the German price, credited only for the share the works makes on purpose (47 of 77 kt)", ros.c[CAP, True] - KEQ["eff_ros"][0] * HCL33 * 47 / 77, "effluent_sites/README.md, section on acid no longer bought; partly double counts the 15 % leakage chance")
note(ros.name, "typical conditions with acid at the Chinese price", ros.cc[CAP, True] - KEQ["eff_ros"][2] * HCLCN, "expected/expected.py eff_ros central case; consent taken as granted")
note(ros.name, "acid saved, expected", ROS[1] * ROS[2] * 36.46e-3 / .33, "consent_e20 model", unit="t/y of 33 % acid")
for s in ("aughinish", "alunorte"):
    c, k = per(real[s]); check("Wastewater, " + s.title(), c[CAP, True], float(exprow["base", s]["expected_usd_per_net_t"]), "effluent_sites/expected.csv, base, " + s)
    note("Wastewater, " + s.title(), "avoided costs credited: sulfuric acid at $120/t", c[CAP, True] - k * H2SO4, "effluent_sites model; acid tonnage itself inferred; the acid also removes aluminium, not charged here", "D on A")
wi = {z["key"]: z for z in table("expected/results.csv")}
eff_route("eff200", "Wastewater, 200,000 t/y works", "PAPER", eff_new(2e5), None, 2e5, 0, CTH["paper works 200,000 t/y, expected cost"], "consent_e20/thresholds.csv")
note("Wastewater, 700,000 t/y works (PAPER)", "strict rules", eff_new(7e5)[0][CAP, True], "consent_e20 model; 17.8 at the earlier consent weights")
note("Wastewater, one works (PAPER)", "size for an expected USD 20, strict rules", CTH["one works, size for expected USD 20"], "consent_e20/thresholds.csv", "N", "t CO2-eq/y")

# ================================================================ 2. fermentation CO2: hub_e20 model
HB = load("hub_e20/hub_e20.py"); DS = {d[0]: d for d in HB["DESIGNS"]}; opt = {z["key"]: z for z in table("hub_e20/options.csv")}
class Mode:                                                # every range at its most likely value, every chance event at even odds or better
    def triangular(s, lo, hi, mode): return mode
    def random(s): return .5
def hub(key, n, mode=False):
    f = DS[key][3]; o = {}; net = gross = 0.
    for r in RATES:
        HB["CHG"] = r; rng = Mode() if mode else random.Random(SEED); a = b = net = gross = 0.
        for _ in range(n):
            w = HB["world"](rng); L, q = f(w); a += sum(L); b += L[8]; net += q; gross += L[8] / (w["reg"] * (.6 if key in ("7a", "7b") else 1.))
        o[r, True], o[r, False] = a / net, (a - b) / net
    HB["CHG"] = CAP; return o, gross / net
def hub_route(key, name, site, documented):
    c, g = hub(key, 40_000); check(name, c[CAP, True], float(opt[key]["expected_usd_per_net_t"]), f"hub_e20/options.csv, {key}")
    cc = hub(key, 1, True)[0]
    r = R("hub" + key, name, "A", "plant gas", site, float(opt[key]["mean_net_mt_per_yr"]) if documented else 0, c, cc, None, None, None, ("US storage credit, $85 per t stored, claims_e20", 85 * g),
          "nothing is no longer bought: the gas was vented", "")
    note(name, "t stored per net t", g, "hub_e20 model", unit="t/t"); return r
rt = hub_route("1a", "Ethanol CO2, Red Trail", "documented, injecting", True)
hub_route("1b", "Ethanol CO2, Blue Flint", "documented, injecting", True)
hub_route("1c", "Ethanol CO2, ADM Decatur", "documented, injecting", True)
hub_route("6", "Ethanol CO2, Nebraska pipeline shippers", "documented, shipping", True)
hub_route("3", "Ethanol CO2, Marquis (cheapest named site)", "permit stayed, unbuilt", False)
hub_route("7b", "Ethanol CO2, best design at Marquis", "what-if", False)
note(rt.name, "strict figure in the other rebuild", 74.7, "replication/fermentation/README.md", "N")
note("Ethanol CO2, ADM Decatur", "only new spending counted at a plant already built: each added tonne", 22.8, "hub_e20/totals.csv; not one of the nine rules", "N")
note("Ethanol CO2, plants examined", "tonnes that can count as removal after fuel claims", "0.458-0.963", "hub_e20/totals.csv; its checker warns the lower end could be near zero", "N", "Mt/y")

# ================================================================ 3. forest regrowth: forest_design model
FD = load("forest_design/design.py", until="# ================================================================ A. waterfall")
A0 = FD["SETTLED"]; DES = dict(ag=(1.4, 3., 2.5), est=(170, 800, 350), prem=(0, .3, .1), mrv=(1, 8, 3)); CHEAP = dict(bau=(.05, .50, .20), ovh=(.10, .50, .25))   # N: design.py D1-D4, CHEAP
_a = (1 - .95 ** 30) / .05; RT = (2.17 * 44 / 12 * 2.2 * 1.25 * _a - 140) / _a * 1.22                                                                            # N: design.py RT
CASES = [("for_jur", "Forest, far-west Acre (Jurua), designed", {**A0, **DES, **CHEAP, "rent": (15, 45, 2996.05 * 770 / 17524 / 5.53)}, "priced land; area derived, not documented", 36.7, 0, "Acre far west"),
         ("for_acre", "Forest, all Acre, designed", {**A0, **DES}, "documented land, no contract", 48.2, .30, "Acre, all degraded pasture"),
         ("for_paper", "Forest, cheapest modeled land", {**A0, **DES, "est": (50, 600, 200), "ag": (1.4, 3.2, 2.4), "up": (3, 30, 10), "ovh": (.05, .35, .15), "rent": (RT, RT * 2.2, RT * 1.3)}, "PAPER", 21.6, 0, "PAPER")]
def forest(case, n):
    o = {}
    for r in (CAP, .03):
        for fee in (True, False):
            fix = {} if fee else dict(levy=0.)
            if n: e = FD["simulate"](FD["drawer"](case, fix=fix), n, r=r)["e"]
            else: p = {k: v[2] for k, v in case.items()}; p.update(h=.015, **fix); z = FD["run"](p, r); e = z[0] / z[1]
            o[LOW if r == .03 else CAP, fee] = e
    return o
fund = load("forest_design/design.py", until="SUP = []", start="CURVE = [", ns=FD)
SUB = FD["DD"][:20_000]; WS = sum(d["net"] for d in SUB)
def renew(c):                                              # design.py section F, variant C (cheapest), 3 % real: land cost as in the note, and scaled to c
    lo = sum(d["net"] * FD["fund"]("C", d, .03, FD["BUSCH"], c - FD["first"](FD["BUSCH"])) for d in SUB) / WS
    hi = sum(d["net"] * FD["fund"]("C", d, .03, (c * FD["G"] - FD["M"]) / FD["K"], 0) for d in SUB) / WS
    return min(lo, hi)
FAM = table("standing_e20/family.csv")
def famc(start, part):
    z = [x for x in FAM if x["cell"].startswith(start) and part in x["cell"] and x["carry"].startswith("after")]
    assert len(z) == 1, (start, part, len(z)); return float(z[0]["after"])
# Measured survival (standing_e20): its own run() and draws(), with its interest rate R and levy LEVY set per rule
ST = load("standing_e20/standing.py", until="# ================================================================ survival table")
STRES = {(z["block"], z["case"]): float(z["expected_usd_per_net_t"]) for z in table("standing_e20/results.csv") if z["block"] in ("headline", "check")}
STNAME = {"for_jur": "Acre far west: Jurua only", "for_acre": "Acre, all degraded pasture"}
def standing(case, rate, fee, loss="new"):
    ST["R"], ST["LEVY"] = rate, .23 if fee else 0.
    z = ST["simulate"](case, loss=loss)[30]; ST["R"], ST["LEVY"] = CAP, .23
    return z
def stypical(case, rate, fee, h=None):
    ST["R"], ST["LEVY"] = rate, .23 if fee else 0.
    mode = {k: v[2] for k, v in case.items()}; h = ST["M"][2] * ST["HU"][2] if h is None else h
    pv, t = ST["run"](dict(mode, h=h, ha=h, collapse=0, refused=False)); ST["R"], ST["LEVY"] = CAP, .23
    return pv / t
for key, name, case, site, v, mt, lab in CASES:
    old = forest(case, 40_000); check(name + ", before measured survival", old[CAP, True], v, "forest_design/sites.csv, " + lab)
    stc = ST["CASES"].get(STNAME.get(key), None)
    if stc is None:                                        # paper land: not in standing_e20; same function, forest_design's paper inputs
        stc = {**ST["SETTLED"], **ST["DESIGN"], **{k: case[k] for k in ("est", "ag", "up", "ovh", "rent")}}
    z = {(r, f): standing(stc, .03 if r == LOW else CAP, f) for r in (CAP, LOW) for f in (True, False)}
    c = {k: x["e"] for k, x in z.items()}
    cc = {(r, f): stypical(stc, .03 if r == LOW else CAP, f) for r in (CAP, LOW) for f in (True, False)}
    check(name + ", typical conditions with the old loss", stypical(stc, CAP, True, h=.015), forest(case, 0)[CAP, True], "forest_design typical case, rebuilt with standing.py's function", .005)
    check(name + ", expected with the old loss", standing(stc, CAP, True, loss="fd")["e"], v, "forest_design/sites.csv, rebuilt with standing.py's function")
    if key in STNAME:
        check(name + ", measured survival", c[CAP, True], STRES["headline", STNAME[key]], "standing_e20/results.csv, headline")
        if key == "for_acre": mt = ST["AREA_HA"][STNAME[key]] * z[CAP, True]["t"] / 30 / 1e6
    r = R(key, name, "C", "air", site, mt, c, cc, None, None, None, ("forest credit average, claims_e20 (about 17)", 17.), "", "timber, grazing and grass value: no figure in the notes")
    note(name, "typical-conditions yearly loss on paid land", ST["M"][2] * ST["HU"][2], "standing_e20/standing.py, modes of M and HU", unit="share a year")
    note(name, "owner premium left out (a transfer, not a resource)", ST["simulate"](stc, 40_000, fix=dict(prem=0))[30]["e"], "standing_e20 model")
    if key != "for_acre":                                  # renewal: first cost at measured survival, the fund keeps its own loss on land it owns
        first = [z for z in table("forest_design/renewal.csv") if z["first_cost_case"].startswith("PAPER" if key == "for_paper" else "designed, Acre far west") and z["variant"].startswith("C") and z["real_interest"] == "0.03"][0]
        check(name + ", renewed 1,000 years, before measured survival", renew(old[CAP, True]), float(first["fund_usd_per_t_land_cost_as_in_note"]), "forest_design/renewal.csv, variant C at 3 % real, lower figure")
        rn, rc = {k: renew(x) for k, x in c.items()}, {k: renew(x) for k, x in cc.items()}
        fam = famc(("PAPER designed" if key == "for_paper" else "designed, Acre far west") , "regrow lost forest; low; only the first cost")
        check(name + ", renewed 1,000 years", rn[CAP, True], fam, "standing_e20/family.csv, carry, low end")
        R(key + "_1000", ("Forest, Jurua" if key == "for_jur" else "Forest, cheapest modeled land") + ", renewed 1,000 years by a fund", "fund", "air", site, mt, rn, rc, why="", missing="fund loss is its own; if the contract loss applies for 1,000 years the figure is higher (family.csv)")
pr = [z for z in table("forest_design/programmes.csv") if z["programme_and_reading"].startswith("Humbo")]
for z in pr: note("Forest, Humbo (Ethiopia, real programme)", z["programme_and_reading"], float(z["expected_usd_per_net_t"]), "forest_design/programmes.csv", "N")
note("Forest, Khasi Hills (India, real programme)", "land and labor free, no later loss", 19.2, "forest_design/programmes.csv", "N")
def humbo(n, hm=.015):                                     # design.py humbo30: whole 30 years, cost and tonnes at a constant pace, so the discount rate cancels
    rng = random.Random(SEED); C = T = 0.; crop = 689 / 8.68 * 321.9 / 195.3; ta = 181650 / 11 / 2728
    tr = rng.triangular if n else (lambda lo, hi, m: m)
    for _ in range(max(n, 1)):
        leak, bau, h = tr(.05, .55, .25), tr(.05, .35, .12), min(.3, .015 * math.exp(.84 * rng.gauss(0, 1))) if n else hm
        C += 8.37 * ta + tr(0, crop / 3, crop / 4.5) + tr(5, 30, 12) + tr(.4, 3.7, 1.) * ta; T += ta * (1 - leak) * (1 - bau) * math.exp(-30 * h)
    return C / T
h1 = humbo(200_000); check("Forest, Humbo, Ethiopia, real programme", h1, [float(z["expected_usd_per_net_t"]) for z in pr if "forecast" in z["programme_and_reading"]][0], "forest_design/programmes.csv, 30-year forecast row")
h2 = famc("Humbo forecast for all 30 years", "Humbo")          # measured survival, standing_e20
hc = humbo(0, ST["M"][2] * ST["HU"][2]); full = lambda v: {(r, f): v for r in (CAP, LOW) for f in (True, False)}
note("Forest, Humbo, Ethiopia, real programme", "forecast before measured survival (loss 1.5 %/y)", h1, "forest_design/programmes.csv")
R("humbo", "Forest, Humbo, Ethiopia, real programme", "C", "air", "documented, running", .017, full(h2), full(hc), pay=("lowest forest credit in claims_e20 to average (9.12-17); average used", 17.),
  missing="registry fee and interest not separable; value of the cut grass not given")

# ================================================================ 4. organic slurry: slurry_e20 model
SL = load("slurry_e20/slurry_e20.py", until="results, samples = [], {}")
def slurry(key, n):
    d = SL["DEPLOY"][key]; ev, draw = SL["evaluate"], SL["draw"]; rng = random.Random(SEED); o = {}; A = B = keep = wet_go = 0.; reg = 5.54   # N: registry part of the $14.4 monitoring line, replication/ancillary via slurry_e20
    c = {(r, f): 0. for r in RATES for f in (True, False)}
    for _ in range(n):
        v = {k: draw(rng, s[0]) for k, s in d["spec"].items()}; up, uc, uf, ur = (rng.random() for _ in range(4)); ra, fa = rng.triangular(.10, .40, .25), rng.triangular(.2, 1., .5)
        rec = ra if key.startswith("la") and ur < .20 else 0.
        for r in RATES:
            SL["CRF"] = r; x, net, wet, gross, _ = ev(key, v, rec)
            c[r, True] += x if up < d["p_permit"] else d["study"] * r
            c[r, False] += x - max(net, 0.) * min(reg, v["mrv"]) * SL["OVER"] if up < d["p_permit"] else d["study"] * r
        if uf < .05: net -= wet * gross * fa
        if up < d["p_permit"]:
            q = max(net, 0.); B += q; wet_go += wet
            if uc < d["p_class"]: A += q
    SL["CRF"] = CAP
    v = SL["point"](key, "central"); cc = {}
    for r in RATES:
        SL["CRF"] = r; x, q, wet, *_ = ev(key, v); cc[r, True] = x / q; cc[r, False] = x / q - reg * SL["OVER"]
    SL["CRF"] = CAP
    return {k: x / A for k, x in c.items()}, {k: x / B for k, x in c.items()}, cc, wet_go / B, wet / q, B / n
slres = table("slurry_e20/results.csv")
def slfig(dep, case): return float([z for z in slres if z["deployment"].startswith(dep) and z["case"] == case][0]["usd_per_net_t"])
for key, name, dep in (("kansas", "Slurry, Kansas salt caverns", "Kansas"), ("la", "Slurry, Los Angeles deep wells", "Los Angeles deep")):
    sA, sB = slfig(dep, "expected (E20), class A as ruled"), slfig(dep, "expected (E20) if any durability class were accepted")
    a, b, cc, wb, wc, mt = slurry(key, 60_000); check(name + ", 1,000-year class required", a[CAP, True], sA, "slurry_e20/results.csv"); check(name + ", any class", b[CAP, True], sB, "slurry_e20/results.csv")
    cr = ccr = None
    if key == "la":                                        # S via N: city report 2026, composting haul and tipping 39.62-107.30 per wet short ton, less 19.96 haul to the wells (the model charges no haul)
        band = [(x - 19.96) / .907185 for x in (39.62, 107.30)]; cr, ccr = tuple(x * wb for x in band), tuple(x * wc for x in band)
        note(name, "disposal no longer paid: composting haul and tipping less the haul to the wells", f"{sig(band[0])}-{sig(band[1])}", "slurry_e20/sources.csv, cao26 ($39.62-107.30 less $19.96 per wet short ton)", "D on S", "USD/t of cake")
    r = R("sl_" + key, name, "unproven", "plant waste", "documented, operating", mt / 1e6, b, cc, cr, ccr, None, ("slurry contract average, claims_e20 (Vaulted)", 382.), "",
          "suppliers' disposal fee in Kansas" if key == "kansas" else "")
    r.strict = a[CAP, True]
    if key == "kansas": note(name, "disposal fee per wet t that would bring any-class cost to $20", (b[CAP, True] - 20) / wb, "this script; no such fee is published", unit="USD/wet t")

# ================================================================ 5. biomass, waste lime: expected model
RT_ = {r.key: r for r in EX["ROUTES_"]}; RED = EX["RED"]; BURN = RED["BURN"]; BIO = EX["BIO"]; lerp = EX["lerp"]
def fee_of(key, d, x, q):                                  # registry and third-party audit line, USD a year; programme and site monitoring stays
    if q <= 0: return 0.
    if key == "slash": return lerp(1.02, 6, 6, x[3]) * q / (x[4] or 1e9)
    L = x[-1]; i = 0 if L > 1.5 else 1 if L > .5 else 2
    return (BIO["AUDIT"]["programme_1Mt"][i] + BIO["registry"]("programme_1Mt", .12 if key == "wood" else 0.)) * q
def bio(key, name, central, checkcol, site, mt, pay, n=60_000):
    r = RT_[key]; r.choose(); d = r.design; tabs = r.tables(); rnd = random.Random(SEED).random; f = r.model; C = F = Q = G = 0.
    for _ in range(n):
        x = [t[int(rnd() * 4000)] for t in tabs]; c, q = f(d, *x); C += c; Q += q
        if key == "slash": n0 = f(d, *x[:4], 1)[1]; F += lerp(1.02, 6, 6, x[3]) * max(n0, 0.); G += BURN * d * (x[4] > .5)
        else: F += fee_of(key, d, x, q)
    check(name, C / Q, float(checkcol), f"expected/results.csv, {key}")
    c = {(s, True): C / Q for s in RATES}; c.update({(s, False): (C - F) / Q for s in RATES})
    c0, q0 = f(d, *central); f0 = fee_of(key, d, central, q0); cc = {(s, True): c0 / q0 for s in RATES}; cc.update({(s, False): (c0 - f0) / q0 for s in RATES})
    cr = (G / Q,) * 2 if key == "slash" else None; ccr = (BURN * d / q0,) * 2 if key == "slash" else None
    if key == "slash": note(name, "pile burning no longer paid", BURN, "redteam/redteam.py, BURN = 98 / 13.5; only where the pile would have been burned", "D on S via N", "USD/bone-dry t")
    R(key, name, "B", "air, through plants", site, mt, c, cc, cr, ccr, None, pay, "", "machine capital is inside the handling rates, so 3 % cannot be applied" + ("" if key != "char" else "; crop value of biochar: no figure in the notes"))
bio("slash", "Slash piles buried", (38, .5, .01, 1, 1), wi["slash"]["expected_usd_per_net_t"], "partly: real forests, no burial site", 0, ("biomass burial averages 61-127, claims_e20; middle used", 94.))
bio("wood", "Wood buried in clay vaults", (39, 16.4, .05, .05, 1), wi["wood"]["expected_usd_per_net_t"], "PAPER", 0, ("as above", 94.))
bio("char", "Field biochar", (4.6, 18.8, 15, 1), wi["char"]["expected_usd_per_net_t"], "PAPER", 0, ("biochar average, claims_e20", 136.))

YUAN = 7.2                                                 # A: yuan per USD, not in the notes; matters by cents
BURY = (29 / YUAN, 40 / YUAN)                              # S via N: evidence/carbide_sites/README.md, Yinglite's burial contractor
def lime_like(key, name, central, checkcol, n):
    r = RT_[key]; r.choose(); d = r.design; tabs = r.tables(); f = r.model; pool = key.startswith("pool"); feeold, pf = EX["fee"], EX["POOL"]["puro"]
    o, cc = {}, {}; W = Q = 0.
    def one(x):
        c, q = f(d, *x); wet = 0.
        if not pool and x[-2] > .5: ny = d[2][x[3]] if x[3] in d[2] else None; wet = EX["wet_cake"](x[3]) / ny[1] * d[0] * (x[-1] > .5)
        if pool and q > 0: wet = q * LIMEW * (x[-1] > .5)
        return c, q, wet
    for s in RATES:
        for fee in (True, False):
            EX["CRF"] = EX["POOL"]["CRF"] = s; EX["fee"] = feeold if fee else (lambda *a: 0.); EX["POOL"]["puro"] = pf if fee else (lambda *a: 0.)
            rnd = random.Random(SEED).random; C = Q = W = 0.
            for _ in range(n):
                c, q, w = one([t[int(rnd() * 4000)] for t in tabs]); C += c; Q += q; W += w
            o[s, fee] = C / Q
            if central: c, q, wc = one(central); cc[s, fee] = c / q
    EX["CRF"] = EX["POOL"]["CRF"] = CAP; EX["fee"] = feeold; EX["POOL"]["puro"] = pf
    check(name, o[CAP, True], float(checkcol), f"expected/results.csv, {key}", .05)
    w = W / Q; w0 = wc / q; note(name, "wet lime used per net t", w, "model's own cake or slurry", unit="t/t")
    R(key, name, "A", "air", "PAPER" if "wet" in key else "stock partly, field no", 0, o, cc, (w * BURY[0], w * BURY[1]), (w0 * BURY[0], w0 * BURY[1]), None, ("enhanced weathering contracts 270-352, claims_e20; low end", 270.), "", "liming value of the spent lime: no figure in the notes")
LIMEW = 74.09 / 44.01 / .65 / .9                           # t of wet cake (65 % solids, 90 % lime) per t CO2: D on A
note("waste lime", "burial fee no longer paid", f"{sig(BURY[0])}-{sig(BURY[1])}", "evidence/carbide_sites/README.md line on Yinglite, 29-40 yuan/t at 7.2 yuan per USD; another site, and most of that slag is now used", "D on S and A", "USD/t")
note("waste lime", "idle stocks of reactive lime documented", "none; no named site at or below $100 expected", "idle_lime_e20/README.md; paper rows here are unchanged", "N", "text")
lime_like("lime_wet", "Waste lime spread thinly, humid", (1, .3, .6, .05, 93, EX["LIME"]["haul"](25000, .5, .8, .25), 1, 1, 1), wi["lime_wet"]["expected_usd_per_net_t"], 40_000)
lime_like("lime_dry", "Waste lime spread thinly, dry (Wuhai)", (1, .3, math.sqrt(.12 * .35), .05, 93, EX["LIME"]["haul"](2000, .5, .8, .25), 1, 1, 1), wi["lime_dry"]["expected_usd_per_net_t"], 40_000)
lime_like("pool_wet", "Waste lime in pools, humid", (117.3, .75, .6, 1, 12, 93, .30, 1, 1, 1), wi["pool_wet"]["expected_usd_per_net_t"], 15_000)

# ================================================================ 6. capture machine: reconcile_machine model with the expected note's coarse weights
MC = load("replication/reconcile_machine/reconcile.py", until="# ---- bridge")
def machine(case, s, fee):
    x, y = MC["allin"](case, crf=s); return sum(x.values()) + sum(y.values()) - (0 if fee else y["monitoring and registry"])
W3 = dict(documented=.3, central=.5, best=.2)              # N: expected.py W3
MM = load("machines_e20/machines_e20.py", until="# ------------------------------------------------------------------ waterfall")
MRES = {z["case"].split(",")[0]: float(z["expected"]) for z in table("machines_e20/results.csv") if "hydroxide" in z["case"]}
_hc, _hcrf = MM["h_cap"]["central"], MM["CRF"]
def mset(key, rate, fee, designed=False):
    """machines_e20's own model with the capital rate, the monitoring-and-registry line and, for typical, design performance"""
    first = key == "first_hyd"; spec = MM["HYD1"] if first else MM["NTH_H"]
    MM["CRF"] = rate                                      # first plant: capital charge; nth plant: shift its capital lines by the reconciliation's own difference
    MM["h_cap"]["central"] = _hc - (machine("central", CAP, True) - machine("central", rate, True)) * MM["NF_H"]["central"]
    model = MM["first_hyd"] if first else MM["nth_hyd"]
    def one(d): return model(d if fee else dict(d, mrv=0.))
    if designed:
        d = MM["fixed"](spec, "central")
        if first: d.update(u=.9, emult=1.0, delay=0)
        v = MM["point"](one, d)
    else:
        v = MM["stats"](one, MM["DS"][key], 1)["expected"]
    MM["CRF"], MM["h_cap"]["central"] = _hcrf, _hc
    return v
for key, rkey, name, site, label in (("first_hyd", "machine_first", "Capture machine, first large plant", "modeled, no site", "first plant today"),
                                     ("nth_hyd", "machine_nth", "Capture machine, mature plant, paper", "PAPER (mature plant)", "nth plant PAPER CASE")):
    mc = {(s, f): mset(key, s, f) for s in RATES for f in (True, False)}
    mcc = {(s, f): mset(key, s, f, True) for s in RATES for f in (True, False)}
    check(name, mc[CAP, True], MRES[label], "machines_e20/results.csv, expected")
    R(rkey, name, "A", "air", site, 0, mc, mcc, None, None, None, ("US credit for air capture, $180 per t stored, claims_e20", 180 / .9), "makes nothing and replaces nothing", "no-fee column takes out monitoring together with the registry fee")
note("Capture machine, first large plant", "central inputs with the plant running (not as designed)", MM["P"]["first_hyd"]["central"], "machines_e20/results.csv, central")
note("Capture machine, solid amine", "typical conditions", 371, "replication/reconcile_amine via INDEX.md", "N")

# ================================================================ 7. farm microbes
MB = {z["case"]: z for z in table("microbial/fieldcheck/e20.csv")}["base"]; ci = {z["line"]: z for z in table("microbial/fieldcheck/cost_inputs.csv")}
m = lambda k, i=None: float(ci[k]["mode"]) if i else sum(float(ci[k][j]) for j in ("low", "mode", "high")) / 3
def mic(s, central):
    g = lambda k: m(k, central); ha = g("product") + g("application") + g("agronomy_and_enrolment") + .12 * g("sample_usd_each") + g("modelling_data") + g("programme_fixed_musd_y") * 5 + s * g("development_capital_musd") * 5 + g("farmer_payment")
    return ha
check("Farm microbes, cost per hectare", mic(CAP, None), float(MB["cost_usd_ha"]), "microbial/fieldcheck/e20.csv, base, cost_usd_ha")
nt = float(MB["net_t_ha"]); mc = {(s, f): mic(s, None) / nt for s in RATES for f in (True, False)}; mcc = {(s, f): 224 * mic(s, 1) / mic(CAP, 1) for s in RATES for f in (True, False)}
check("Farm microbes", mc[CAP, True], float(MB["expected_usd_t"]), "microbial/fieldcheck/e20.csv, base")
R("micro", "Farm microbes", "unproven", "air", "PAPER (200,000 ha)", 0, mc, mcc, None, None, None, ("enhanced weathering contracts, low end, claims_e20", 270.), "", "yield gain excluded in the note and no value given; no separate fee line; typical case assumes a 0.5 t gain is real")
note("Farm microbes", "farmer payment inside the strict cost, a transfer", m("farmer_payment") / nt, "microbial/fieldcheck/cost_inputs.csv")

# ================================================================ outputs
def adm(r, cls, src): return (r.cls in cls or r.cls == "A") and (src or r.src not in ("plant gas",))
ALLC = ("A", "fund", "B", "C", "unproven")
def band(r, **k):
    lo = r.cost(avoid=1, **k); hi = r.cost(avoid=0, **k)
    return lo, hi
def cell(v, ok=True):
    if isinstance(v, tuple):
        t = sig(v[0]) if abs(v[0] - v[1]) < .05 else f"{sig(v[0])} to {sig(v[1])}"; p = v[0] <= 20
    else: t = sig(v); p = v is not None and v <= 20
    return (t if ok else f"({t})") + (" <=20" if p else "")
COLS = ["route", "site", "storage_class", "carbon_source", "strict", "1a_century_storage", "1b_any_storage", "2_plant_gas_counted", "3_avoided_costs", "4_product_value", "5_policy_payments_TRANSFER", "6_no_registry_fee",
        "7_capital_3pct", "8_typical_conditions", "9_no_minimum_size", "all_real_cost_rules_expected", "all_real_cost_rules_typical", "documented_net_Mt_per_y", "not_computable"]
M_ = []
for r in R.all:
    base = r.cost(); s = getattr(r, "strict", base); ok = r.cls == "A" and r.src == "air"
    av = band(r) if r.credit else ("0 avoided" if r.cls == "A" and r.src != "air" or r.key.startswith("machine") else "not computable")
    M_.append([r.name, r.site, r.cls, r.src, cell(s, ok), cell(base, adm(r, ("B", "unproven"), False)) if r.cls != "C" and r.cls != "fund" else cell(base, False), cell(base, adm(r, ALLC, False)), cell(base, adm(r, (), True)),
               cell(av, ok) if r.credit else av, "none made" if r.src == "plant gas" or r.key.startswith("machine") or r.key.startswith("eff") else "not computable",
               cell(base - r.pay[1]) + " (operator)" if r.pay else "no price", cell(r.cost(nofee=True), ok), cell(r.cost(rate=LOW), ok), cell(r.cost(central=True), ok),
               cell(r.cost(nomin=True), ok), cell(band(r, nofee=True, rate=LOW)), cell(band(r, nofee=True, rate=LOW, central=True)), sig(r.mt) if r.mt else "0", r.missing])
    for lab, v in (("strict rules", s), ("6 no registry or third-party fee", r.cost(nofee=True)), ("7 capital at 3 % real, 30 years", r.cost(rate=LOW)), ("7 literal flat 3 % a year", r.c.get((FLAT, True))),
                   ("8 typical conditions", r.cost(central=True)), ("9 no minimum size", r.cost(nomin=True) if r.nomin else None)):
        if v is not None: note(r.name, lab, v, {"e": "consent_e20 (site model, settled consent)", "h": "hub_e20" if r.key != "humbo" else "forest_design", "f": "forest_design" if r.key.endswith("_1000") else "standing_e20", "m": "machines_e20" if r.key.startswith("machine") else "microbial/fieldcheck", "s": "slurry_e20" if r.key != "slash" else "expected"}.get(r.key[0], "expected; replication/reconcile_machine; microbial/fieldcheck") + " model rerun")
    if r.credit: note(r.name, "3 avoided costs credited", cell(band(r)).replace(" <=20", ""), "strict or any-class cost less the credit; low and high price of the avoided purchase")
    if r.pay: note(r.name, "5 after policy or market payment", base - r.pay[1], r.pay[0], "TRANSFER")
def w(name, head, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f: z = csv.writer(f, lineterminator="\n"); z.writerow(head); z.writerows(rows)
w("matrix.csv", COLS, M_)
w("relaxations.csv", ["route", "quantity", "value", "unit", "source_note_and_cell", "tag"], REL)

# no minimum size is permitted in sets 5 and 7 but not used, because it raises the cost
SETS = [("0 strict", ("A",), False, None, {}), ("1 durable, plant gas counted", ("A",), True, None, {}),
        ("2 durable, plant gas counted, avoided costs credited", ("A",), True, "a", {}),
        ("3 a century or more, any plant source, avoided costs credited", ("A", "B", "unproven"), True, "a", {}),
        ("4 decades accepted, everything else strict", ("A", "B", "C", "unproven"), False, None, {}),
        ("5 every real-cost rule relaxed, failures still counted", ALLC, True, "a", dict(nofee=True, rate=LOW)),
        ("6 strict except avoided costs credited and typical conditions", ("A",), False, "a", dict(central=True)),
        ("7 every real-cost rule relaxed, typical conditions", ALLC, True, "a", dict(nofee=True, rate=LOW, central=True))]
S_ = []; TYP = {"eff_ros": 500e6 * 44.01e-6 * .7 * .95 / 1e6}       # tonnes if consent is given and the works yields what the central case says
for name, cls, src, av, k in SETS:
    for lim in (20, 50, 100):
        sure, maybe, plan, t1, t2 = [], [], [], 0., 0.
        for r in R.all:
            if r.cls not in cls or (r.src == "plant gas" and not src): continue
            lo, hi = band(r, **k) if av else (r.cost(**k),) * 2
            if lo > lim: continue
            mt = TYP.get(r.key, r.mt) if k.get("central") else r.mt
            tag = f"{r.name} ({sig(lo)}" + (f" to {sig(hi)})" if hi - lo > .05 else ")")
            if not r.mt: plan.append(tag); continue
            dup = r.key.endswith("_1000") or r.key == "for_jur"      # already inside other rows
            if hi <= lim: sure.append(tag); t1 += 0 if dup and any(x.key in ("for_acre", "for_jur") and x.key != r.key and band(x, **k)[0] <= lim and x.cls in cls for x in R.all) else mt
            else: maybe.append(tag); t2 += mt
        S_.append([name, lim, "; ".join(sure) or "none", sig(t1), "; ".join(maybe) or "none", sig(t2), "; ".join(plan) or "none"])
w("sets.csv", ["rule_set", "expected_usd_at_or_below", "documented_deployments", "documented_net_Mt_per_y", "documented_only_if_avoided_cost_is_at_its_high_price", "net_Mt_per_y_of_those", "paper_unbuilt_no_site_or_area_derived"], S_)
if __name__ == "__main__":
    for a in M_: print(" | ".join(a))
    for a in S_: print(a)
    for a in REL: print(" | ".join(a[:4]))
