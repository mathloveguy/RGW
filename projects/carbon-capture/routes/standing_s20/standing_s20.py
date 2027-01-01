#!/usr/bin/env python3
"""Every checked design of the 3 % campaign on the stable-state 20 % footing (S20). Standard library, deterministic.
AI desk model: nothing measured, nobody contacted, no expert review. 2025 USD per net t of CO2 from air, class A, capital 7.5 %.
The cost functions are those of the sibling notes, read by relative path; their own file output goes to a temporary folder.
Tags: A judged here, N sibling note, D computed here. Run: python3 -I standing_s20.py"""
import contextlib, csv, io, math, multiprocessing, os, random, shutil, sys, tempfile, traceback
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROUTES = os.path.abspath(os.environ.get("ROUTES", os.path.join(HERE, "..")))
os.environ["ROUTES"] = os.environ["ROUTES_DIR"] = os.environ["RGW_ROUTES"] = ROUTES
SEED, N = 20261231, 200_000
SPLIT = dict(central=1 / 3, low=0.1, high=0.6)                     # A: share of a lump chance that stays with an established plant
SPENT = 2.5 / 3                                                   # N: mean share of capital spent on a plant that never runs
KENYA_P, FACTORY = (180, 205, 230), (0.5, 0.6, 0.7)                # N: later findings of geo_basalt_t3 and china_t3
LINES = ("cap", "up", "energy", "sorb", "ts", "mrv")
LNAME = dict(cap="plant capital", up="upkeep, staff, overhead, permits", energy="energy", sorb="sorbent or rock, water", ts="CO2 transport and storage", mrv="measuring")

def read(path):
    with open(os.path.join(ROUTES, path), newline="", encoding="utf-8") as f: return list(csv.DictReader(f))
def sig(x, n=3):
    if x is None or x == "": return ""
    if isinstance(x, str): return x
    if x == 0: return "0"
    return f"{x:.{n}g}" if abs(x) < 10 ** n else str(int(round(x, n - 1 - int(math.floor(math.log10(abs(x)))))))
def load(note, stop=None, patch=()):
    """Run a sibling script (up to `stop`) with its output folder set to a temporary one."""
    tmp = tempfile.mkdtemp()
    with open(os.path.join(ROUTES, note, note + ".py"), encoding="utf-8") as f: src = f.read()
    if stop: src = src[:src.index(stop)]
    for a, b in patch:
        assert src.count(a) == 1, (note, a); src = src.replace(a, b)
    ns = {"__name__": "sibling", "__file__": os.path.join(tmp, note + ".py")}
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, note, "exec"), ns)
    shutil.rmtree(tmp); return ns
def module(name):
    for d in ("mineral_t3", "tailings_world_t3", "aerate_t3", "niche_t3", "korea_sites_t3", "humid_tropics_t3", "desert_t3", "pruned_e20"):
        p = os.path.join(ROUTES, d)
        if p not in sys.path: sys.path.insert(0, p)
    return __import__(name)

# ------------------------------------------------------------ remaining risks the notes leave out [A]
_cache = {}
def moments(kind, credit, mult):
    """Means over N draws, closing year included."""
    k = (kind, credit, mult)
    if k in _cache: return _cache[k]
    r = random.Random(SEED + 9); ann = lambda y: (1 - 1.075 ** -y) / .075; a20 = ann(20)
    t = lambda lo, m, hi: r.triangular(lo, hi, m)
    s = [0.0] * 4
    for _ in range(N):
        if kind == "injected":
            x, y = mult * t(0, .02, .06), mult * t(0, .02, .10); p = mult * t(.05, .10, .20)
            g = ann(5 + 15 * r.random()) / a20 if r.random() < p else 1.0
        else:
            x, y, g = mult * t(0, .10, .30), mult * t(0, .05, .20), 1.0
        if not credit: y = 0.0
        for i, v in enumerate((g, g * (1 - x), g * (1 - x) * (1 - y))): s[i] += v
    _cache[k] = [v / N for v in s[:3]]; return _cache[k]
def added(lines, kind, credit=True, mult=1.0):
    """Factor on cost per tonne. injected: capital is sunk, upkeep runs while open, the rest stops with the store.
    open: monitoring, permits and overhead run on while the host is idle."""
    if kind is None or mult == 0: return 1.0
    g, gx, gxy = moments(kind, credit, mult); T = sum(lines.values())
    if kind == "injected": return (lines["cap"] + g * lines["up"] + gx * (T - lines["cap"] - lines["up"])) / T / gxy
    fixed = (lines["cap"] + lines["up"] + lines["mrv"]) / T
    return (fixed + (1 - fixed) * gx) / gxy

def L6(**k): return {q: float(k.get(q, 0.0)) for q in LINES}
def split(p, s): return 1 - (1 - p) / (1 - s * p)                 # (i), once s*p is left with an established plant

def row(**k):
    """raw: dict(note=, central=, low=, high=) of the note's own risks; kind of added risks; q chance never stable."""
    return k
def finish(r):
    """(b), (c), (d) and the split range of one design."""
    L, raw = r["lines"], r["raw"]; T = sum(L.values()); share = L["cap"] / T
    f1, f2 = (added(L, r["kind"], r.get("credit", True), m) for m in (1.0, 2.0))
    r["c"] = raw["central"] * f1; r["c_low"] = raw["low"]; hi = raw["high"]
    cap = r.get("cap_exp") or share * raw["central"]
    if r["family"] == "machine": hi += (.10 / .90 - .02 / .98) * SPENT * cap
    r["c_high"] = hi * f2
    q = r["q"]
    if r["family"] == "machine": r["d"] = r.get("d_raw", raw["central"]) * f1 if "d_raw" in r else r["c"] + q / (1 - q) * SPENT * cap
    else: r["d"] = r["d_raw"] * f1
    k = r["b"] / T; r["lines"] = {a: v * k for a, v in L.items()}; r["factor"] = f1
    return r

COMMON = {r["situation"]: (float(r["C0_middle"]), float(r["C0_low"])) for r in read("baseline_t3/common_c0.csv")}
COMMON["ordos"] = (661.0, 547.0); COMMON["gujarat"] = (604.0, 525.0)   # N china_t3
DOC = ("permian", "iceland")

def pick(path, **kw):
    for r in read(path):
        if all(r[k].startswith(v) for k, v in kw.items()): return r
    raise SystemExit(f"no row {path} {kw}")
num = lambda s: float(s) if s not in ("", None, "none") else None

# ============================================================ machines
M0 = lambda dead: 1 - (1 - dead) / .98                            # the notes keep 2 % of plants failing when mature
def t_gulf(k):
    g = load("gulf_t3", "\nRES = {}\n"); a = g["DES"][k]; e = g["simulate"](k, False); w, L = g["point"](a, g["fixed"](a, "central"))
    c = pick("gulf_t3/results.csv", design=k); sit = "permian" if a["sit"] == "Permian" else "gulf_us"; c0p = {"Permian": "Ector County, Texas", "Gulf Coast": "Texas-Louisiana coast"}
    cap = e["lines"][0] + e["lines"][1]
    return row(note="gulf_t3", sit=sit, place=c0p[a["sit"]], design=k + ": " + a["name"], floor=num(c["floor"]), b=num(c["if_it_works"]), first=num(c["expected_first_plant"]),
               lines=L6(cap=L[0] + L[1], up=L[2], energy=L[3] + L[4] + L[5], sorb=L[6] + L[7], ts=L[8], mrv=L[9]), ref=num(c["expected_nth"]), rep=e["e"], cap_exp=cap,
               raw=dict(central=e["e"], low=e["e"], high=e["e"]), family="machine", kind="injected", q=M0(a["dead1"]), plants="3,500-18,000 (of 0.5 Mt)", tpy=a["mt"] * .83e6)
def t_geo(site, k):
    def go(pel):
        g = load("geo_basalt_t3", "\nR = {}\n")
        if pel: g["SITE"]["Kenya"]["pel"] = pel
        return sum(g["point"](k, site, g["MAT"], 1)[0]), g["point"](k, site, g["MAT"], 1)[0], g["sim"](k, site, g["MAT"], .02), g
    w, L, e, g = go(None); rep = e["e"]; note = ""
    if site == "Kenya": w, L, e, _ = go(KENYA_P); note = "power at a documented tariff"
    c = [r for r in read("geo_basalt_t3/ratios.csv") if r["situation"].startswith(site) and r["design"].startswith(k + " ")]
    n = {"Iceland": {"L": "7,100 (of 0.1 Mt)", "G": "over 16,000 (of 0.1 Mt)"}, "Kenya": {"L": "2,300 (of 0.1 Mt)", "G": "over 16,000 (of 0.1 Mt)"}}[site][k]
    return row(note="geo_basalt_t3", sit=site.lower(), place=c[0]["place"], design=c[0]["design"], floor=num(c[0]["floor"]), b=w, first=num(c[1]["expected"]), remark=note,
               lines=L6(cap=L[0], up=L[1], sorb=L[2] + L[7], energy=L[3] + L[4], ts=L[5], mrv=L[6]), ref=num(c[0]["expected"]), rep=rep, cap_exp=e["lines"][0],
               raw=dict(central=e["e"], low=e["e"], high=e["e"]), family="machine", kind="injected", q=M0(g["D"][k]["dead"]), plants=n, tpy=.083e6)
def t_cold(_):
    g = load("cold_wind_t3", "\n# ---------------- designs\nmatur"); out = []
    for d, a in g["DS"].items():
        for k in g["WHERE"][d]:
            v = g["PL"][k]; gas = a["hp"] == "gas"; hp = v["g"] if gas else (a["hp"] or (0, 0, 0)); cf = g["CF"][k] if d in g["LIQ"] else None
            mu = tuple(x * y for x, y in zip((.80, .90, .92), cf)) if cf else g["MU"]
            K = [x + y + a["Kx"][0] for x, y in zip(g["draws"]("Kc", a["Kc"]), g["draws"]("Kr", a["Kr"]))]
            e = g["simulate"](K, a["el"], a["heat"], hp, a["cons"], v["p"], v["st"], mu, g["MCAP"], g["MOM"], g["MEM"], (0, 0, 0), g["MMRV"], .02, g["F0"], gas=gas)
            w, L, _n = g["point"](a["Kc"][1] + a["Kr"][1] + a["Kx"][1], a["el"][1], a["heat"][1], hp[1], a["cons"][1], v["p"][1], v["st"][1], mu[1], g["MOM"][1], g["MMRV"][1], c=.04, carbon_gas=gas)
            c = [r for r in read("cold_wind_t3/ratios.csv") if r["situation"] == k and r["design"].startswith(d + " ")]; m = pick("cold_wind_t3/maturity.csv", situation=k, design=d)
            out.append(row(note="cold_wind_t3", sit=k, place=v["place"], design=c[0]["design"], floor=num(c[0]["floor"]), b=w, first=num(c[1]["expected"]),
                lines=L6(cap=L["capital"], up=L["upkeep"], energy=L["electricity"] + L["heat_or_gas"], sorb=L["sorbent_chemicals"], ts=L["transport_storage"], mrv=L["monitoring"]),
                ref=num(c[0]["expected"]), rep=e, raw=dict(central=e, low=e, high=e), family="machine", kind="injected", q=M0(max(.15, 1 - a["works"])), plants=m["plants_of_0.5_Mt"] + " (of 0.5 Mt)", tpy=.415e6))
    return out
def t_korea(k):
    g = load("korea_t3", "\nRES = {}\n"); a = g["DES"][k]; e = g["simulate"](a, False); w, L = g["point"](a, g["fixed"](a, "central"))
    c = [r for r in read("korea_t3/ratios.csv") if r["design"].startswith(k + ":")]
    return row(note="korea_t3", sit="korea", place="Ulsan, Pohang and Gwangyang coast, Korea", design=c[0]["design"], floor=num(c[1]["floor"]), b=w, first=num(c[0]["expected"]),
               lines=L6(cap=L[0] + L[1] + L[10], up=L[2], energy=L[3] + L[4] + L[5], sorb=L[6] + L[7], ts=L[8], mrv=L[9]), ref=num(c[1]["expected"]), rep=e["e"], cap_exp=e["lines"][0] + e["lines"][1],
               raw=dict(central=e["e"], low=e["e"], high=e["e"]), family="machine", kind="injected", q=M0(a["dead1"]), plants="not estimated" if k == "K2" else "3,500-18,000 (of 0.5 Mt)", tpy=a["mt"] * .8e6)
def t_china(k):
    g = load("china_t3", "\nRES = {}\n"); a = g["DES"][k]; rep = g["simulate"](a, False)["e"]; note = ""
    if a.get("modules"): a = dict(a, loc=FACTORY); note = "factory price compared like for like"
    e = g["simulate"](a, False); w, L = g["point"](g["fixed"](a, "central"))
    c = [r for r in read("china_t3/ratios.csv") if r["design"] == k + ": " + g["DES"][k]["name"]]
    n = "over 18,000 (of 0.5 Mt)" if k.startswith("CF") else "3,500-18,000 (of 0.5 Mt)"
    return row(note="china_t3", sit=a["place"], place=c[0]["place"], design=c[0]["design"], floor=num(c[0]["floor"]), b=w, first=num(c[1]["expected"]), remark=note,
               lines=L6(cap=L[0] + L[1], up=L[2], energy=L[3] + L[4], sorb=L[5], ts=L[6], mrv=L[7]), ref=num(c[0]["expected"]), rep=rep, cap_exp=e["lines"][0] + e["lines"][1],
               raw=dict(central=e["e"], low=e["e"], high=e["e"]), family="machine", kind="injected", q=M0(a["dead1"]), plants=n, tpy=a["mt"] * .8e6)
def t_combo(corrected):
    p = () if not corrected else (('spec = load("spec_t3"', 'geo["SITE"]["Kenya"]["pel"] = %r\nspec = load("spec_t3"' % (KENYA_P,)),
                                  ('gulf = load("gulf_t3"', 'china["DES"]["CF"]["loc"] = %r\ngulf = load("gulf_t3"' % (FACTORY,)))
    g = load("combo_t3", "\n# installed plant a 3 % machine may cost", p)
    return {k: {q: r[q] for q in ("w", "mature", "prog", "lines", "floor", "el", "place", "name", "size")} | dict(p=g["p_any"](r["el"]), first=r["first"]["tied 0.5"]) for k, r in g["OUT"].items()}
def combo_rows(old, new):
    out = []
    for k, r in new.items():
        L, o = r["lines"], old[k]; c = pick("combo_t3/results.csv", composite=k)
        out.append(row(note="combo_t3", sit=r["place"], place=c["place"], design=r["name"], floor=r["floor"], b=r["w"], first=num(c["expected_first"]), remark=("the note counts a fall-back to other designs, so its with-road figure can be lower; " if k.startswith("C4") else "") + "composite of 5-6 untested elements; corrected factory price" + (" and tariff" if "kenya" in k else ""),
            lines=L6(cap=L[0], up=L[1], sorb=L[2] + L[5], energy=L[3] + L[4], ts=L[6], mrv=L[7]), ref=num(c["expected_mature_chances_counted"]), rep=o["prog"],
            raw=dict(central=r["mature"], low=r["mature"], high=r["mature"]), d_raw=r["prog"], family="machine", kind="injected", q=r["p"], plants="1,700 (of 0.5 Mt)" if k.startswith("C4") else "over 16,000", tpy=r["size"] * .83e6))
    return out
def t_humid(_):
    h = module("humid_tropics_t3"); out = []; g = load("gulf_t3", "\nRES = {}\n"); PH = g["DES"]["PH"]; shares = g["point"](PH, g["fixed"](PH, "central"))[1]
    T = sum(shares); base = L6(cap=shares[0], up=shares[2], energy=shares[3] + shares[5], ts=shares[8], mrv=shares[9])
    for s, (place, p) in h.PLACES.items():
        c0 = h.total(h.c0(s, 1)); low = h.total(h.c0(s, 0))
        mature = 249.2 + 5.83 * (p["gas"][1] - 3.5) + 1.11 * (p["chain"][1] - 29.6); ex = 289 + mature - 249.2
        rr = {r["design"][:2]: r for r in read("humid_tropics_t3/ratios.csv") if r["situation"] == s}
        out.append(row(note="humid_tropics_t3", sit=s, place=place, c0=c0, c0_low=low, design=rr["H "]["design"], floor=num(rr["H "]["floor"]), b=mature, first=num(rr["H "]["expected"]), lines=dict(base), remark="lines split as gulf_t3's plant",
            ref={"singapore": 384, "johor": 327, "nigeria": 289, "ghana": 323, "bahia": 331, "java": 324}[s], rep=ex, raw=dict(central=ex, low=ex, high=ex), family="machine", kind="injected", q=M0(.15), plants="about 2,900 large plants", tpy=.415e6))
        for name, (fin, model, pfail) in h.DESIGNS.items():
            inp = fin(s); y, cap = model(h.middle(inp)); tot = sum(y.values())
            rng = random.Random(SEED); rows_ = [(k, min(v[0], v[2]), v[1], max(v[0], v[2])) for k, v in inp.items()]; C = X = 0.0
            for _i in range(N):
                d = {k: (lo if lo == hi else rng.triangular(lo, hi, m)) for k, lo, m, hi in rows_}
                yy, cp = model(d); over = rng.triangular(.8, 1.3, 1.0)                       # A: mature overrun as spec_t3
                if rng.random() < .02: C += cp * d["nf"] * over * rng.uniform(.5, 1)
                else: C += (sum(yy.values()) + cp * (over - 1)) * d["nf"]; X += d["nf"]
            e = C / X; en = sum(v for k, v in y.items() if k in ("gas", "power", "heat fuel"))
            ts = y["compression, transport, storage"]; mr = y["monitoring, registry"]; up = y["labour, upkeep"]; rrr = pick("humid_tropics_t3/ratios.csv", situation=s, design=name)
            rep = h.expected(inp, model, pfail)
            out.append(row(note="humid_tropics_t3", sit=s, place=place, c0=c0, c0_low=low, design=name, floor=num(rrr["floor"]), b=tot, first=num(rrr["expected"]), remark="reproduction is of the first-plant figure; no mature one in the note",
                lines=L6(cap=cap, up=up, energy=en, ts=ts, mrv=mr, sorb=tot - cap - up - en - ts - mr), ref=num(rrr["expected"]), rep=rep, raw=dict(central=e, low=e, high=e), family="machine", kind="injected", q=M0(pfail), plants="not estimated", tpy=.4e6))
    return out
def t_desert(name, s):
    h = module("desert_t3"); places, fin, model, pf, over = h.DESIGNS[name]; o = h.evaluate(s, fin, model, pf, over); y, nf, cap = o["works"]; c = pick("desert_t3/results.csv", situation=s, design=name)
    tot = sum(y.values()); groups = dict(cap=("solar heat (mirror field)", "calciner", "carbonation beds", "first charge of magnesia", "sheets and frames", "release, suction, compressor"), up=("labour, upkeep",), energy=("power", "grinding"), ts=("transport, storage",), mrv=("monitoring, registry",))
    L = {k: sum(y.get(n, 0) for n in v) for k, v in groups.items()}; L["sorb"] = tot - sum(L.values())
    rocky = name.startswith("D3"); e = o["mature"]
    if not rocky: e += .02 / .98 * SPENT * L["cap"]
    base = dict(note="desert_t3", sit={"gulf": "arabian_gulf"}.get(s, s), place=h.PLACES[s][0], design=name, floor=num(c["floor"]), b=tot, first=num(c["expected_first_plant"]), lines=L6(**L), ref=num(c["expected_first_plant"]), rep=o["expected"], remark="reproduction is of the first-plant figure; no mature one in the note",
                plants="not estimated", tpy=.5e6)
    if not rocky: return row(**base, raw=dict(central=e, low=e, high=e), family="machine", kind="injected", q=M0(pf))
    fail = lambda p: e * (1 + p / (1 - p) * .5 * .75)                                          # the note's own cost of a failed programme
    return row(**base, raw={k: fail(v * pf) for k, v in SPLIT.items()}, d_raw=fail(pf), family="open", kind="open", q=split(pf, SPLIT["central"]))
def t_lime(_):
    m = module("mineral_t3")
    def draw(r, p_ref, p_fail):                                    # mineral_t3.l_draw with its chances opened
        t = lambda a, mid, b: r.triangular(a, b, mid)
        if r.random() < p_ref: return 15.0, 0.0
        over = t(1.0, 1.3, 2.2); bed = t(.5, 1.0, 2.5); cost = 0.0
        for k, v in m.L_WORKS.items():
            v *= t(.7, 1.0, 1.6)
            if k in m.CAPITAL: v *= over
            if k in ("beds or trays", "upkeep, labour"): v *= bed
            cost += v
        return cost, 1.0 if r.random() >= p_fail else .2
    f = lambda a, b: m.expected(lambda r: (lambda c, x: (c / .90, x))(*draw(r, a, b)), 3); y = {k: v / .9 for k, v in m.L_WORKS.items()}; e = f(0, .02)
    return row(note="mineral_t3", sit="permian", place="Tracy, California (C0 of Ector County)", design="L fanless magnesia beds", floor=41.3, b=sum(y.values()), first=815, remark="no mature figure in the note: first-plant draws without learning",
        lines=L6(cap=sum(y[k] for k in m.CAPITAL), up=y["upkeep, labour"], energy=y["heat"] + y["power"], sorb=y["rock make-up, water"], ts=y["storage with compression"], mrv=y["monitoring"]),
        ref=815, rep=f(.15, .5), raw=dict(central=e, low=e, high=e), family="machine", kind="injected", q=M0(1 - .85 * .5), plants="not estimated", tpy=.5e6)
def t_air(key):
    g = load("airstream_t3", "\ntree, ratios, ledger, ctx"); name, place, loc, model, spec, pref = g["SIT"][key]; rep = g["expected"](model, spec, .15, pref)[0]; e = g["expected"](model, spec, .02, 0.0)[0]
    w, L, net = g["designed"](model, spec); c = pick("airstream_t3/ratios.csv", design=key) if key != "DC" else [r for r in read("airstream_t3/ratios.csv") if r["design"] == "DC"][0]
    if key == "DCH": c = [r for r in read("airstream_t3/ratios.csv") if r["design"] == "DCH"][0]
    L = {k: v / net for k, v in L.items()}
    return row(note="airstream_t3", sit="niederaussem" if key == "CT" else "cheyenne", place=place, design=key + ": " + name, floor=num(c["floor"]), b=w, first=num(c["expected"]), remark="no mature figure in the note: first-plant draws without learning",
        lines=L6(cap=L["capital"], up=L["upkeep, labour, tax"] + L["host charge"], energy=L["heat or gas"] + L["electricity"], sorb=L["sorbent and chemicals"], ts=L["compression, transport, storage"], mrv=L["monitoring and registry"]),
        ref=num(c["expected"]), rep=rep, raw=dict(central=e, low=e, high=e), family="machine", kind="injected", q=M0(1 - .85 * (1 - pref)), plants="not estimated", tpy={"CT": .15e6, "DCH": .415e6, "DC": .036e6}[key])
def t_ocean(_):
    g = load("ocean_t3", "\n# ---------------------------------------------------------------- results"); out = []
    def cells(key, p_ref, p_stop, p_dead):                          # ocean_t3.expected_e with its chances opened
        r = random.Random(g["SEED"]); E, S, tri = g["E"], g["SITE"][key], g["tri"]; C = X = 0.0
        for _i in range(N):
            d = {k: tri(r, E[k]) for k in ("flex", "upkeep", "membrane", "people", "storage", "mon", "grid")}
            d["uptake"] = tri(r, g["SITE_UPTAKE"].get(key, E["uptake"])); d["mwh"], d["capex"] = tri(r, E["mwh_e"]), tri(r, g["capex_draw"](key)); d["cheap"], d["firm"] = tri(r, S["cheap"]), tri(r, S["firm"])
            lines, net = min((g["design_e"](key, d, f) for f in (False, True)), key=g["total"]); u = r.random()
            if u < p_ref: C += .5 * g["CRF"] * d["capex"]; continue
            if u < p_ref + p_stop: C += g["CRF"] * d["capex"] * 10 + 2 * (sum(lines.values()) - lines["capital"]); X += net; continue
            if u < p_ref + p_stop + p_dead: C += 13 * SPENT * lines["capital"]; continue
            C += 13 * sum(lines.values()); X += 13 * net
        return C / X
    c = {(r["situation"], r["design"][0]): r for r in read("ocean_t3/ratios.csv")}
    for key, sit in (("halifax", "halifax"), ("taweelah", "arabian_gulf"), ("singapore", "tuas"), ("weymouth", "england")):
        y, n = g["mode_e"](key, "w"); y = {k: v / n for k, v in y.items()}; rep, e = cells(key, .20, .15, 0), cells(key, 0, 0, .02); r = c[key, "E"]
        out.append(row(note="ocean_t3", sit=sit, place=r["place"], design=r["design"], floor=num(r["floor"]), b=sum(y.values()), first=num(r["expected"]), remark="reproduction is of the first-plant figure; no mature one in the note" + ("; C0 is a developer's own estimate: context only" if sit == "england" else ""),
            lines=L6(cap=y["capital"], up=y["upkeep and membranes"] + y["labour"] + y["overhead"], energy=y["electricity"], ts=y["CO2 storage"], mrv=y["monitoring"]), ref=num(r["expected"]), rep=rep, raw=dict(central=e, low=e, high=e),
            status="context" if sit == "england" else "", family="machine", kind="injected", credit=False, q=M0(1 - .65), plants="not estimated", tpy=g["SITE"][key]["n"]))
    def magnesia(p_no):
        r = random.Random(g["SEED"] + 1); M, tri = g["M"], g["tri"]; C = X = 0.0
        for _i in range(N):
            price = tri(r, M["works"]) + tri(r, (30, 60, 150)); tpt = tri(r, (1.05, 1.15, 1.40))
            k = g["total"](g["design_m"](tpt, price, tri(r, (3, 5, 9)), tri(r, (1e6, 2e6, 5e6)), tri(r, (3e5, 8e5, 2e6)), tri(r, (5e4, 1e5, 3e5)), M["tonnes"])); u = r.random()
            if u < p_no: C += k; continue
            if u < p_no + .12: C += 3.3 * k; X += 3; continue
            C += 13 * k; X += 13
        return C / X
    y = g["m_works"][0]; r = c["halifax", "M"]
    out.append(row(note="ocean_t3", sit="halifax", place=r["place"], design=r["design"], floor=70.0, b=sum(y.values()), first=433.0, remark="a second project at an operating kind of site",
        lines=L6(cap=y["capital"] + y["studies and permits"], up=y["labour"] + y["upkeep and site"] + y["overhead"], sorb=y["alkali"], mrv=y["monitoring, registry, verifier"]), ref=433.0, rep=g["m_exp"],
        raw={k: magnesia(.08 * v) for k, v in SPLIT.items()}, d_raw=magnesia(.08), family="open", kind=None, q=split(.08, SPLIT["central"]), plants="1", tpy=23000))
    return out
def t_invent(_):
    g = load("invent_t3", 'E["mature"], E["first plant"] = '); e = g["simulate"](False, False)[0]; c = {r["item"]: num(r["value"]) if r["value"][0].isdigit() else 0 for r in read("invent_t3/chances.csv")}
    tot, L, *_ = g["design"](parts=True, **g["WM"]); reach = c["all three and a working pilot"]
    road = c["expected spending on tests and pilot, $ million"] / (reach * c["tonnes the site could hold, Mt"])
    cap = L["resin sheets, first fill and frames"] + L["covers and sprays (release)"]; raw = e + .02 / .98 * SPENT * cap
    return row(note="invent_t3", sit="australia", place="Mount Keith, Western Australia", design="resin sheets over tailings (three inventions)", floor=13.9, b=tot, first=1140, remark="needs three inventions nobody has made",
        lines=L6(cap=cap, up=L["upkeep"] + L["staff"], energy=L["other power"], sorb=L["sheets replaced"] + L["water"], ts=L["pipes, blowers and their power (store)"], mrv=L["monitoring, fees"]), ref=401, rep=e + road,
        raw=dict(central=raw, low=raw, high=raw), d_raw=raw + road, family="machine", kind="injected", q=1 - reach, status="invention", plants="about ten doublings", tpy=75000)
def t_spec(_):
    g = load("spec_t3"); cap6 = {}
    for r in read("spec_t3/cost_tree.csv"):
        if r["case"] == "if it works": cap6[r["design"], r["line"]] = float(r["usd_per_net_t"])
    S = {r["case"]: num(r["expected_usd_per_net_t"]) for r in read("spec_t3/expected.csv")}; R = {k: v[0] for k, v in g["res"].items()}; out = []
    c = {(r["design"][:10], r["maturity"]): r for r in read("spec_t3/ratios.csv")}
    a = R["A mature"]; fail = lambda p: a * (1 + p / (1 - p) * (222 + .25 * 110.7) / 332.7)     # the note's own cost of a heap that clogs: its holes and a quarter of its running cost
    r = c["breathing ", "mature"]
    out.append(row(note="spec_t3", sit="quebec", place=r["place"], design=r["design"], floor=num(r["floor"]), b=num(r["if_it_works"]), first=R["A first"], remark="the note's mature figure leaves out refusal and clogging",
        lines=L6(cap=222, up=16.5, energy=94.2), ref=S["A mature"], rep=a, raw={k: fail(.40 * v) for k, v in SPLIT.items()}, d_raw=fail(1 - .65 * .60), family="open", kind="open", q=split(1 - .65 * .60, SPLIT["central"] * .4 / .61), plants="not estimated", tpy=19400))
    b_ = R["B mature"]; fb = lambda p: b_ * (1 + p / (1 - p) * .2); r = c["peridotite", "mature"]; x = {k[1]: v for k, v in cap6.items() if k[0] == "B"}
    out.append(row(note="spec_t3", sit="oman", place=r["place"], design=r["design"], floor=num(r["floor"]), b=num(r["if_it_works"]), first=R["B first"], remark="uptake unmeasured; research permits only", status="research",
        lines=L6(cap=x["mill capital"], up=x["overhead"], energy=x["grinding power"], sorb=x["quarry"] + x["haul"] + x["media, labour"] + x["sea placement, land"], mrv=x["monitoring"]), ref=S["B mature"], rep=b_, raw={k: fb(.40 * v) for k, v in SPLIT.items()}, d_raw=fb(.7),
        family="open", kind=None, q=split(.7, SPLIT["central"] * .4 / .7), plants="not estimated", tpy=32700))
    w = R["C mature"]; x = {k[1]: v for k, v in cap6.items() if k[0] == "C"}; r = c["wet-net am", "mature"]; capn = ("wet net, m2", "basins, pumps, pipe", "heat exchangers, m2", "release vessels, vacuum, controls", "compressor to 25 bar", "sorbent fill, kg")
    cap = sum(x[k] for k in capn); e = w + .02 / .98 * SPENT * cap * w / 212
    out.append(row(note="spec_t3", sit="iceland", place=r["place"], design=r["design"], floor=num(r["floor"]), b=num(r["if_it_works"]), first=R["C first"], remark="2 % of plants failing added to the note's mature figure",
        lines=L6(cap=cap, up=x["staff"], energy=x["electricity"] + x["rejected heat, MWh"], sorb=x["nets replaced every 8 and 4 years, m2/y"] + x["solution lost, kg"], ts=x["storage in reinjection water"], mrv=x["monitoring"]), ref=S["C mature"], rep=w,
        raw=dict(central=e, low=e, high=e), family="machine", kind="injected", q=M0(.40), plants="not estimated", tpy=39600))
    return out
def t_sea(pl, kind):
    g = load("rock_sea_t3", "\nres, ratios, tree, led"); e, sb, t = g["expected"](pl, kind, "mature"); d = 500 if kind == "S" else g["best"][pl, "works"]; W = g["design"](pl, kind, d, "works")
    r = [x for x in read("rock_sea_t3/results.csv") if x["place"] == pl and x["design"] == g.get("lab", {"S": "dunite sand in the breaking zone", "M": "fine rock spread thin on an open shelf"})[kind]][0]
    T = sum(W["lines"].values()); mill = sum(v for k, v in W["lines"].items() if "mill" in k.lower() or "power" in k.lower()); q = .5
    road = q / (1 - q) * 14e6 / (g["SCALE"][kind]["mature"] * 25 * W["net"])
    return row(note="rock_sea_t3", sit=pl.lower(), place=r["rock"], design=r["design"], floor=num(r["floor"]), b=W["cost"], first=num(r["expected_first"]), status="research",
        remark=("about 100 times over a nickel guideline; " if kind == "S" else "") + "rate 4-8 times what tanks showed; research permits only; the operator builds only on good readings (share built %.2f)" % sb,
        lines=L6(energy=mill, mrv=W["lines"]["measuring"], sorb=T - mill - W["lines"]["measuring"]), ref=num(r["expected_mature"]), rep=e, raw=dict(central=e, low=e, high=e), d_raw=e + road, family="open", kind=None, q=q, plants="not estimated", tpy=g["SCALE"][kind]["mature"] * W["netx"])

# ============================================================ rock on land, tailings, residues
def tail6(y): return L6(cap=y.get("permits, one-off", y.get("permits, engineering", 0)), up=y["overhead"], sorb=y["rover or dozer passes"] + y["thinner or rotated lifts"], mrv=y["monitoring"] + y["registry fee"])
def own_practice(tw, m, s):
    """mineral_t3's present practice (20 t/ha, 50 passes at $80) moved to another tailings site by tailings_world_t3's factors."""
    fg, _, fp, pf = tw.setup(s); ha = m.HA * .5; work = ha * 50 * fp * 80 * pf
    net = (min(20 * fg * ha, m.FULL - m.PASSIVE) - ha * 50 * fp * 6 * 3.2 / 1000) * .8
    return (1.2 * work + .8e6 + 100 * m.HA + m.CRF * 2e6) / net + 8 if net > 0 else None
SITC = {"Mount Keith": "australia", "Baptiste": "alberta", "Crawford": "quebec", "Dumont": "quebec", "Turnagain": "alberta", "Kostanay": "ordos", "Venetia": "australia", "Thetford": "quebec", "Baie Verte": "quebec", "Woodsreef": "australia"}
def sitc(n): return next(v for k, v in SITC.items() if n.startswith(k))
def t_tail(i, strict=None):
    """strict: (reference grade that the cells imply, gain of a turn in t/ha) for the harsher readings of the same cells."""
    tw = module("tailings_world_t3"); m = tw.m; s = tw.W[i]; w = dict(m.T_WORKS); ref = None
    if strict:
        tw.REF = strict[0]; w["gain_till"] = strict[1]
        if i == 0: s = tuple(strict[0] if j == 5 else v for j, v in enumerate(s))
    (b, tn), lifts = tw.best(s, w); tw.setup(s)
    fg, fl, fp, pf = tw.setup(s); d = dict(w, gain_till=w["gain_till"] * fg, gain_lift=tw.lift(w["gain_lift"] * fl) if lifts else 0., passes=w["passes"] * fp, pass_usd=w["pass_usd"] * pf)
    if not lifts: d.update(dep_t=0., dep_fix=0.)
    y, net, _ = m.tail(**d); own = own_practice(tw, m, s)
    orig = m.tail
    if strict: m.tail = lambda gt, *a, **k: orig(gt * strict[1] / 15, *a, **k)
    f = lambda a, b_: tw.draw_w(tuple(a if j == 8 else b_ if j == 9 else v for j, v in enumerate(s)), lifts)
    out = {k: f(s[8] * v, s[9] * v) for k, v in SPLIT.items()}; e, en = f(s[8], s[9]); m.tail = orig
    ref = float(pick("tailings_world_t3/sites.csv", site=s[0])["expected_usd"]) if not strict else float(read("tailings_world_t3/mount_keith_range.csv")[6]["expected_usd"]) if i == 0 else e
    mk = s[0].startswith("Mount Keith"); q = split(1 - (1 - s[8]) * (1 - s[9]), (1 - (1 - s[8] / 3) * (1 - s[9] / 3)) / (1 - (1 - s[8]) * (1 - s[9])))
    extra = {v: f(s[8] * v, s[9] * v)[0] for v in (.25, .5)} if i == 3 and not strict else {}   # check: a quarter and a half
    tw.REF = 2.5                                                   # check: restore, or later tasks in the same worker inherit it
    return row(shares=extra, note="mineral_t3" if mk and not strict else "tailings_world_t3", sit=sitc(s[0]), place=s[0] + " (" + s[1] + ")", design="tilled tailings, thinner lifts" + (", reading: grade %s %%, gain %s t/ha" % strict if strict else ""), floor=num(pick("tailings_world_t3/sites.csv", site=s[0])["floor_usd"]) if not mk else 24.7,
        c0=415. if mk else None, c0_low=350. if mk else None, c0_alt=607. if mk else own, alt="a machine there" if mk else "the route's present practice, modeled as at Mount Keith", b=b, first=e, lines=tail6(y), ref=ref, rep=e, raw={k: v[0] for k, v in out.items()}, tonnes_c=out["central"][1],
        d_raw=e, family="open", kind="open", credit=False, q=q, plants="0 (first programme)", tpy=tn, remark="mine %s" % ("idle" if mk else "not built" if "planned" in s[1] else "as listed") + "; gain per turn unmeasured at a mine", tail=True, status="range" if i == 0 and strict == (1.2, 3.7) else "sensitivity" if strict else "", exp=(out["central"][0] * out["central"][1], out["central"][1]))
def t_heap(i):
    tw = module("tailings_world_t3"); s = tw.HEAPS[i]; f = lambda a, b: tw.draw_h(tuple(a if j == 6 else b if j == 7 else v for j, v in enumerate(s)))[0]
    w, tn = tw.heap(s, tw.H_WORKS, .5, .5e6, .15, tw.m.W[0], 4.0); mr = .5e6 / tn + 4; r = pick("tailings_world_t3/sites.csv", site=s[0]); p = 1 - (1 - s[6]) * (1 - s[7])
    return row(note="tailings_world_t3", sit=sitc(s[0]), place=s[0], design="old heap re-laid thin and turned", floor=num(r["floor_usd"]), b=w, first=num(r["expected_usd"]), lines=L6(mrv=mr, up=(w - mr) * .15 / 1.15, sorb=(w - mr) / 1.15), ref=num(r["expected_usd"]), rep=f(s[6], s[7]),
        raw={k: f(s[6] * v, s[7] * v) for k, v in SPLIT.items()}, d_raw=f(s[6], s[7]), family="open", kind="open", q=split(p, (1 - (1 - s[6] / 3) * (1 - s[7] / 3)) / p), plants="0 (first programme)", tpy=tn)
def t_churn(i):
    """aerate_t3 design B. Its expected figure multiplies the central cost by failure chances and draws no spread;
    here the spread is the one its sibling draws for the same work (gain, price of a pass, monitoring, overhead, credit)."""
    a = module("aerate_t3"); m = a.m; s = a.SITES[i]; y, net = a.churn(s, **a.B_WORKS); tot = sum(y.values()); own = own_practice(a.tw, m, a.tw.W[s["w"]])
    def f(p_ref, p_fail, spread, built=1.0):
        pgo = built * (1 - p_ref); idle = (1 - built) * .5e6 + built * p_ref * 1e6
        if not spread: return (pgo * ((1 - p_fail) * s["yrs"] * tot + p_fail * 2 * tot) + idle) / (pgo * (1 - p_fail) * s["yrs"] * net)
        r = random.Random(SEED + 31 + i); t = lambda lo, mid, hi: r.triangular(lo, hi, mid); C = X = 0.0; a.tw.setup(a.tw.W[s["w"]])
        for _i in range(N):
            l, n, _g = m.tail(t(0, 15, 30) * 24 / 15 * s["sea"], 0., 52 * s["sea"], t(10, 25, 80), 0., 0., .5, t(.3e6, .5e6, .9e6), t(.1, .15, .3), 4., t(.7, .85, .9), 2e6); c = sum(l.values())
            C += (1 - p_fail) * s["yrs"] * c + p_fail * 2 * c; X += (1 - p_fail) * s["yrs"] * n
        return (pgo * C / N + idle) / (pgo * X / N)
    r = pick("aerate_t3/results.csv", site=s["n"], design="B"); p = 1 - .7 * .65; mk = s["n"].startswith("Mount Keith")
    return row(note="aerate_t3", sit=sitc(s["n"]), place=s["n"], design="weekly churning before burial", floor=num(r["floor"]), b=tot / net, first=num(r["expected"]), c0=415. if mk else None, c0_low=350. if mk else None, c0_alt=607. if mk else own, alt="a machine there" if mk else "the route's present practice, modeled as at Mount Keith",
        lines=tail6(y), ref=num(r["expected"]), rep=f(.30, .35, False, s["built"]), raw=dict(central=f(.1, .35 / 3, True), low=f(.03, .035, False), high=f(.18, .21, True)), nospread=f(.1, .35 / 3, False), d_raw=f(.30, .35, True, s["built"]), family="open", kind="open", credit=False,
        q=1 - s["built"] * (1 - split(p, (1 - .9 * (1 - .35 / 3)) / p)), plants="0 (first programme)", tpy=net, remark=("mine idle" if mk else "mine not built: remove nothing until it exists") + "; the note's expected figure draws no spread of inputs")
def t_fans(i, kind):
    a = module("aerate_t3"); s = a.SITES[i]; salt = 1 if kind == "A" else 2; P0 = dict(a.P, gas=dict(a.P["gas"])); r = pick("aerate_t3/results.csv", site=s["n"], design=kind); rep = a.draws(s, kind, salt=salt)[0]
    out = {}
    for k in ("central", "high"):
        v = SPLIT[k]; a.P = dict(P0, refuse=P0["refuse"] * v, gas={q: z * v for q, z in P0["gas"].items()}); out[k] = a.draws(s, kind, salt=salt, built=1.0)[0]
    a.P = P0; x = a.WORKS_A if kind == "A" else a.WORKS_C; L, net, _ = a.design(s, kind, x); out["low"] = out["central"]
    p = 1 - .7 * (1 - P0["gas"][kind]); mk = s["n"].startswith("Mount Keith")
    l6 = L6(cap=L["layers that carry air"] + L["fans"] + L["permits, engineering"], up=L["overhead"], energy=L["power"], sorb=L["splitting, dewatering, placing"], mrv=L["monitoring"] + L["registry fee"])
    return row(note="aerate_t3", sit=sitc(s["n"]), place=s["n"], design=r["design"], floor=num(r["floor"]), b=sum(L.values()) / net, first=num(r["expected"]), c0=415. if mk else None, c0_low=350. if mk else None, c0_alt=607. if mk else None, alt="a machine there" if mk else "", lines=l6, ref=num(r["expected"]), rep=rep, raw=out, d_raw=rep,
        family="open", kind="open", credit=False, q=1 - s["built"] * (1 - split(p, (1 - .9 * (1 - P0["gas"][kind] / 3)) / p)), plants="not estimated", tpy=net, remark="built only where a pilot reads under today's cost")
def t_rock(key):
    m = module("mineral_t3"); t_ = lambda r: (lambda a, mid, b: r.triangular(a, b, mid))
    if key == "G":
        g = load("redteam_t3", "\n# ---------- 1. very dear places"); y_w, ROCK, W15 = g["y_w"], g["ROCK"], g["W15"]
        def draw(r, a, b):
            t = t_(r)
            if r.random() < a: return .3e6, 0.0
            y = t(.3, 1, 1.8) * y_w; ann = ROCK * W15 * (t(0, 2, 12) + t(4, 7.5, 12)) * (1 + t(.05, .1, .2)) + t(.2e6, .3e6, .6e6)
            if r.random() < b: return .2 * ann + .5e6, 0.0
            net = ROCK * y - ROCK * .005; return 15 * (ann + 4 * net), 15 * net
        pr, pf, salt, ref, sit, b, L, tn = .35, .40, 77, 245, "patagonia", g["rw15"], None, g["nr"]; ho = ROCK * 9.5 * W15 / tn
        L = L6(sorb=ho, up=.1 * ho, mrv=.3e6 / tn + 4); meta = dict(note="redteam_t3", place="Southland, New Zealand (C0 borrowed from Patagonia)", design="crushed dunite as road gravel, wait charged", floor=16.8)
    else:
        W, D = (m.P_WORKS, dict(pr=.30, pf=.40, salt=2, ref=231)) if key == "P" else (m.B_WORKS, dict(pr=.10, pf=.30, salt=4, ref=218)); pr, pf, salt, ref = D["pr"], D["pf"], D["salt"], D["ref"]
        y = m.rock(*W); b = sum(y.values()); L = L6(up=y["overhead"], mrv=y["monitoring, registry"], sorb=b - y["overhead"] - y["monitoring, registry"]); tn = 500000 * W[1]
        def draw(r, a, b_):
            t = t_(r)
            if r.random() < a: return .3e6, 0.0
            q = 500000.
            if key == "P":
                v = 0.0 if r.random() < b_ else t(.01, .04, .19); usd = t(4, 7, 14) * (1 + t(.1, .15, .3)) * t(*m.W)
                return (.1 * q * usd + .5e6, 0.0) if v == 0 else (q * usd + q * v * t(5, 8, 20), q * v)
            v = 0.0 if r.random() < b_ else t(.03, .12, .22); usd = t(8, 14.5, 35) * (1 + t(.05, .1, .2))
            return (.1 * q * usd + 1e6, 0.0) if v == 0 else (q * usd + q * v * t(8, 25, 55), q * v)
        sit = "oman" if key == "P" else "brazil"
        meta = dict(note="mineral_t3", place="Hajar mountains, Oman", design="existing peridotite fines, spread", floor=27.2, c0_alt=433., alt="ground rock, itself a paper design") if key == "P" else dict(note="mineral_t3", place="Sao Paulo state, Brazil", design="basalt fines with the liming pass", floor=18.2, c0_alt=604., alt="a machine in Bahia")
    f = lambda a, b_: m.expected(lambda r: draw(r, a, b_), salt); p = 1 - (1 - pr) * (1 - pf); rep = f(pr, pf)
    return row(**meta, sit=sit, b=b, first=ref, lines=L, ref=ref, rep=rep, raw={k: f(pr * v, pf * v) for k, v in SPLIT.items()}, d_raw=rep, family="open", kind="open", q=split(p, (1 - (1 - pr / 3) * (1 - pf / 3)) / p), plants="0 (first programme)", tpy=tn)
def t_residue(src, i):
    nt = module("niche_t3"); c = nt.CASES[i] if src == "niche_t3" else module("korea_sites_t3").CASES[i]; rep = nt.expected(c)[0]; w, tn = nt.point(c, "works"); a = nt.annuity(c["life"][1]); X = tn * a
    raw = {k: nt.expected(dict(c, p_no=c["p_no"] * v, p_fail=c["p_fail"] * v))[0] for k, v in SPLIT.items()}; r = pick(src + "/results.csv", case=c["key"]); p = 1 - (1 - c["p_no"]) * (1 - c["p_fail"])
    return row(note=src, sit="residue_" + c["key"], place=c["place"], c0=float(c["c0"]), c0_low=float(c.get("c0low", 859)), c0_alt=887. if c["key"] == "K" and src == "niche_t3" else None, alt="a modeled machine in Kosovo", design=c["name"], floor=num(r["floor_usd"]), b=w, first=num(r["expected_usd"]),
        lines=L6(cap=(c["study"][1] + nt.TRIAL + c["capex"][1]) / X, sorb=c["h"][1] * c["M"] * a / X, mrv=c["fixed"][1] * a / X + nt.FEE), ref=num(r["expected_usd"]), rep=rep, raw=raw, d_raw=rep, family="open", kind="open", credit=False, q=split(p, (1 - (1 - c["p_no"] / 3) * (1 - c["p_fail"] / 3)) / p), plants="0 (first programme)", tpy=tn,
        remark="no named site" if c["named"] == "no" else "")
class Remap(random.Random):
    """Changes the chance tested by the k-th uniform number of a draw from p0 to p."""
    def arm(self, k, p0, p): self.k, self.p0, self.p, self.i = k, p0, p, 0
    def random(self):
        u = super().random(); self.i += 1
        if self.i != self.k: return u
        return u * self.p0 / self.p if u < self.p else self.p0 + (u - self.p) * (1 - self.p0) / (1 - self.p)
def t_carried(_):
    g = module("pruned_e20"); out = []
    dev = {e[0]: (sum(g.DESK) + sum(e[7])) / 3 * 1e6 * g.CRF for e in g.P if e[0] in ("slag", "ash")}      # N: studies and permits, a year
    def slag(z):
        f = g.slag(zero=z); r = random.Random(SEED + 5); C = N * dev["slag"]; X = 0.0
        for _i in range(N): c, n, _s = f(r); C += c; X += n
        return C / X, X / N
    def ash(p):
        f = g.ash(9); r = Remap(SEED + 6); C = N * dev["ash"]; X = 0.0
        for _i in range(N): r.arm(2, .40, p); c, n, _s = f(r); C += c; X += n
        return C / X, X / N
    v = {k: slag(.10 * s) for k, s in SPLIT.items()}; rep = slag(.10)[0]
    out.append(row(note="korea_t3, pruned_e20", sit="korea", place="Dangjin, Korea", design="ground steel slag in a power-station outfall", floor=39., b=168., first=604., lines=L6(sorb=168.), ref=498., rep=rep, raw={k: z[0] for k, z in v.items()}, d_raw=604., family="open", kind=None, q=1 - .07 * .9 / (1 - .1 / 3),
        plants="0 (first programme)", tpy=30000, remark="ref is the note's figure once consent is given; consent is judged 1-6 % likely; almost all slag is sold; lines not split"))
    v = {k: ash(.40 * s) for k, s in SPLIT.items()}; rep = ash(.40)[0]
    out.append(row(note="niche_t3, pruned_e20", sit="niederaussem", place="Narva, Estonia", design="oil-shale ash worked in place", floor=36., b=370., first=623., lines=L6(sorb=370.), ref=num([r for r in read("pruned_e20/results.csv") if r["key"] == "ash" and r["odds"] == "central"][0]["cost_if_granted_usd_per_net_t"]), rep=rep, raw={k: z[0] for k, z in v.items()}, d_raw=623., family="open", kind=None, q=1 - .6 * .6 / (1 - .4 / 3),
        plants="0 (first programme)", tpy=5000, remark="ref is the note's figure once consent is given; lines not split"))
    out.append(row(note="niche_t3, idle_lime_e20", sit="ordos", place="Qingzhen, Guizhou, China", design="idle waste lime spread once", floor=17., b=129., first=352., lines=L6(sorb=129.), ref=240., rep=240., raw=dict(central=240., low=240., high=240.), d_raw=352., family="open", kind=None, q=1 - .0051 / .85,
        plants="0 (first programme)", tpy=14400, remark="(c) is that note's own figure with every permission held, not recomputed; stock may be gone; one-off"))
    return out

def work(t):
    try:
        with contextlib.redirect_stdout(io.StringIO()): return globals()[t[0]](*t[1:])
    except Exception: return "FAILED %r\n%s" % (t, traceback.format_exc())
T = [("t_combo", False), ("t_combo", True), ("t_humid", 0), ("t_cold", 0), ("t_invent", 0), ("t_spec", 0), ("t_ocean", 0), ("t_carried", 0), ("t_lime", 0)]
T += [("t_fans", i, k) for i in range(3) for k in "AC"]
T += [("t_gulf", k) for k in ("PH", "PL", "PM", "GH", "GL", "GA", "GT")] + [("t_geo", s, k) for s in ("Iceland", "Kenya") for k in "LG"] + [("t_korea", k) for k in ("K1", "K1E", "K2")] + [("t_china", k) for k in ("CG", "CC", "CE", "CF", "CFc", "IG")]
T += [("t_desert", "D1 sun-fired stone loop", s) for s in ("oman", "gulf", "atacama", "australia")] + [("t_desert", "D2 wet-release sheets into rock", s) for s in ("oman", "gulf", "atacama", "australia")] + [("t_desert", "D3 one-way ground peridotite", "oman")]
T += [("t_air", k) for k in ("CT", "DCH", "DC")] + [("t_sea", "Norway", "M"), ("t_sea", "Oman", "M"), ("t_sea", "Norway", "S")]
T += [("t_tail", i, False) for i in range(7)] + [("t_tail", 0, (1.2, 3.7))] + [("t_tail", 3, x) for x in ((2.5, 8.4), (2.5, 3.7), (1.2, 15.0), (1.2, 8.4), (1.2, 3.7))] + [("t_tail", 0, x) for x in ((2.5, 8.4), (2.5, 3.7), (1.2, 15.0), (1.2, 8.4))] + [("t_heap", i) for i in range(3)] + [("t_churn", i) for i in range(3)] + [("t_rock", k) for k in "PBG"]
T += [("t_residue", "niche_t3", i) for i in range(4)] + [("t_residue", "korea_sites_t3", i) for i in range(7)]

def collect():
    with multiprocessing.get_context("spawn").Pool(min(8, os.cpu_count() or 1)) as p: res = p.map(work, T, chunksize=1)
    bad = [r for r in res if isinstance(r, str)]
    if bad: raise SystemExit("\n".join(bad))
    rows = combo_rows(res[0], res[1])
    for r in res[2:]: rows += r if isinstance(r, list) else [r]
    for r in rows:
        if not r.get("c0"): r["c0"], r["c0_low"] = COMMON[r["sit"]]
        r.setdefault("status", ""); r.setdefault("remark", ""); finish(r)
    return rows

WHY = {"gulf_t3": "plant and compressor capital", "geo_basalt_t3": "tower capital; sorbent life", "cold_wind_t3": "capital idle when the wind drops", "korea_t3": "price of power and gas; capital", "china_t3": "plant capital; coal power", "combo_t3": "five or six untested elements at once",
 "humid_tropics_t3": "plant capital", "desert_t3": "capital idle at night; magnesia losses", "mineral_t3": "gain or uptake in the field unmeasured", "airstream_t3": "fan power and too little air", "ocean_t3": "cell and membrane capital; power", "invent_t3": "three inventions not made", "spec_t3": "uptake unmeasured; clogging or sorbent loss",
 "rock_sea_t3": "rate in the sea unproven; licence", "tailings_world_t3": "gain per turn unmeasured at a mine; permission", "aerate_t3": "gain of churning fresh slurry unmeasured; mine not built", "redteam_t3": "slow rock on roads; time value of the wait", "niche_t3": "few tonnes for the monitoring; permission", "korea_sites_t3": "few tonnes for the monitoring"}
REAL = lambda r: r["status"] in ("", "range")
def name(r): return r["place"].split(" (")[0] + ": " + r["design"]

def main():
    rows = collect(); f0 = lambda x: sig(x); pc = lambda x, y: sig(100 * x / y); yes = lambda c: "yes" if c else "no"
    for r in rows:
        r["t20"] = .2 * r["c0"]; r["why"] = WHY[r["note"].split(",")[0]]; r["diff"] = 100 * (r["rep"] / r["ref"] - 1)
        assert r["status"] == "sensitivity" or abs(r["diff"]) < 1.5, (name(r), r["diff"])
    for r in rows:
        if r["place"].startswith("Dumont, Quebec") and r.get("tail") and r["status"] == "": r["remark"] += "; passes on some readings of disputed inputs and misses on others (leans_on.csv)"
    rows.sort(key=lambda r: r["c"] / r["c0"]); sens = [r for r in rows if r["status"] == "sensitivity"]; rows = [r for r in rows if r["status"] != "sensitivity"]; k = 0
    def out(fn, head, body):
        with open(os.path.join(HERE, fn), "w", newline="", encoding="utf-8") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(body)
    b = []
    for r in rows:
        cand = r["status"] == ""
        if cand: k += 1
        alt = r.get("c0_alt"); C = r["c0"]
        b.append([k if cand else r["status"], r["place"], r["design"], f0(C), f0(r["t20"]), f0(r["floor"]), f0(r["b"]), f0(r["c"]), f0(r["c_low"]), f0(r["c_high"]), f0(r["d"]), f0(r["first"]), pc(r["floor"], C), pc(r["b"], C), pc(r["c"], C), pc(r["c_low"], C), pc(r["c_high"], C), pc(r["d"], C),
            yes(r["b"] <= r["t20"]), yes(r["c"] <= r["t20"]), yes(r["c_high"] <= r["t20"]), yes(r["d"] <= r["t20"]), f"{r['q']:.2f}", r["plants"], f0(r["tpy"]), f0(alt) if alt else "", r.get("alt", ""), pc(r["c"], alt) if alt else "", pc(r["c"], r["c0_low"]), r["why"], r["remark"], r["note"]])
    out("standing.csv", "rank,place,design,C0,target20,floor,steady_if_works,steady_expected,steady_expected_low,steady_expected_high,expected_with_road,first_plant_expected,floor_pct,works_pct,steady_expected_pct,low_pct,high_pct,with_road_pct,passes_if_works,passes_steady_expected,passes_at_high_end_too,passes_with_road,chance_never_stable,plants_before_stable,net_t_per_year,other_C0,other_C0_is,steady_expected_pct_of_other_C0,steady_expected_pct_of_low_C0,main_limit,remark,note".split(","), b)
    out("splits.csv", "place,design,note,note_expected_figure,reproduced_here,difference_pct,note_own_remaining_risks_only,added_risk_factor,steady_expected,chance_never_stable,with_road".split(","),
        [[r["place"], r["design"], r["note"], f0(r["ref"]), f0(r["rep"]), f"{r['diff']:.1f}", f0(r["raw"]["central"]), f"{r['factor']:.3f}", f0(r["c"]), f"{r['q']:.2f}", f0(r["d"])] for r in rows])
    R = lambda x, y: f"{x / y:.3f}"
    out("ratios.csv", "situation,place,class,current_cost_usd_per_net_t,target20_usd_per_net_t,design,plants_before_stable,floor,steady_if_works,steady_expected,expected_with_road,chance_never_stable,first_plant_expected,ratio_floor,ratio_steady_works,ratio_steady_expected,ratio_with_road,meets_steady_expected,meets_with_road,net_t_per_year,main_limit".split(","),
        [[r["sit"], r["place"], "A", f0(r["c0"]), f0(r["t20"]), r["design"] + {"": "", "research": " [research only]", "invention": " [needs inventions]", "range": " [harsh end of a range]", "context": " [context only]"}[r["status"]], r["plants"], f0(r["floor"]), f0(r["b"]), f0(r["c"]), f0(r["d"]), f"{r['q']:.2f}", f0(r["first"]),
          R(r["floor"], r["c0"]), R(r["b"], r["c0"]), R(r["c"], r["c0"]), R(r["d"], r["c0"]), yes(r["c"] <= r["t20"]), yes(r["d"] <= r["t20"]), f0(r["tpy"]), r["why"]] for r in rows])
    R2 = []
    for r in rows:
        if r["place"].startswith("Mount Keith") and r["note"] == "mineral_t3" and r["status"] == "":
            m_ = 607.0; R2.append([r["sit"], r["place"], "A", f0(m_), f0(.2 * m_), r["design"] + " [against a machine there]", r["plants"], f0(r["floor"]), f0(r["b"]), f0(r["c"]), f0(r["d"]), f"{r['q']:.2f}", f0(r["first"]),
                R(r["floor"], m_), R(r["b"], m_), R(r["c"], m_), R(r["d"], m_), yes(r["c"] <= .2 * m_), yes(r["d"] <= .2 * m_), f0(r["tpy"]), r["why"]])
    with open(os.path.join(HERE, "ratios.csv"), "a", newline="", encoding="utf-8") as f: csv.writer(f, lineterminator="\n").writerows(R2)
    L = []
    for r in rows:
        for v, x in (("steady expected (S20)", r["c"]), ("expected (E20)", r["d"])):
            miss = "no operation, survey or quotation" + ("; " + r["remark"] if r["remark"] else ""); miss = ("PAPER CASE: " if x <= 100 else "") + miss
            L.append([r["note"].split("_")[0] + "_standing", v + ": " + name(r), "AI model design", 2025, "", "", f0(x), f0(r["c_low"]), "A", f"{r['tpy'] / 1e6:.4g}", "lines of the sibling note; its own draws; added interruption, closure or idle-host and credit risks", miss, r["why"], r["note"].replace(", ", ";"), "D on N, A"])
    out("ledger.csv", "route,variant,evidence_class,basis_year,gross_cost_usd_per_t,net_factor,net_cost_usd_per_net_t,lowest_credible_usd_per_net_t,durability_class,scale_mt_per_yr_at_that_cost,items_included,items_missing,binding_constraint,source_keys,tag".split(","), L)
    # ---------------------------------------------------------------- gaps
    cand = [r for r in rows if r["status"] == ""]; miss = [r for r in cand if r["c"] > r["t20"]][:5]; extra = next(r for r in cand if r["note"] == "geo_basalt_t3"); G = []
    lump = lambda r: sum(v > 0 for v in r["lines"].values()) < 2 or r["c"] > r["c0"]       # no split lines, or itself dearer than today's cost
    prem = min((r for r in cand if r["family"] == "open" and not lump(r) and r["c"] > r["b"]), key=lambda r: r["c"] / r["b"]); prem2 = min((r for r in cand if r["family"] == "machine" and not lump(r)), key=lambda r: r["c"] / r["b"])
    for r in miss + [extra]:
        gap = r["c"] - r["t20"]; ratio = r["c"] / r["b"]
        for l in LINES + ("risk",):
            mine = r["c"] - r["b"] if l == "risk" else r["lines"][l]; where = ""; best = new = None
            if l == "risk":
                p = prem if r["family"] == "open" else prem2; best = r["b"] * (p["c"] / p["b"] - 1); where = name(p); new = r["b"] + best if best < mine else r["c"]
            elif mine > 0:
                o = min((z for z in cand if z["family"] == r["family"] and not lump(z) and z["lines"][l] > 0), key=lambda z: z["lines"][l]); best = o["lines"][l]; where = name(o); new = r["c"] - max(0, mine - best) * ratio
            G.append([name(r), f0(r["c0"]), f0(r["t20"]), f0(r["c"]), f0(gap), LNAME.get(l, "remaining-risk premium"), f0(mine), f0(best) if best is not None else "", where, f0(new) if new else "", yes(new <= r["t20"]) if new else "", "" if new is None else f0(r["c"] - new)])
    out("gaps.csv", "design,C0,target20,steady_expected,gap,line,now_usd_per_net_t,best_checked_value,best_value_is_in,steady_expected_after_this_one_swap,closes_the_gap,saving".split(","), G)
    # ---------------------------------------------------------------- what the results lean on
    S = []; dum = next(r for r in cand if name(r).startswith("Dumont, Quebec: tilled")); add = lambda a, x, c, n="": S.append([a, f0(x), f0(c), pc(x, c), yes(x <= .2 * c), n])
    add("Dumont tilled tailings, as ranked", dum["c"], dum["c0"]); add("  one tenth of the lump chances stays, nothing added", dum["c_low"], dum["c0"]); add("  six tenths stays, added risks doubled", dum["c_high"], dum["c0"])
    for v, x in sorted(dum["shares"].items()): add("  %s of the lump chances stays" % {.25: "a quarter", .5: "half"}[v], x * dum["factor"], dum["c0"], "central reading otherwise; risks as ranked")
    for r in sorted((r for r in sens if r["place"].startswith("Dumont")), key=lambda r: r["c"]): add("  " + r["design"].split(", reading: ")[1], r["c"], r["c0"], "other readings of the brucite share and of the outdoor test cells")
    add("  against the route's own present practice there", dum["c"], dum["c0_alt"], dum["alt"]); add("  against the low end of a machine's cost there", dum["c"], dum["c0_low"])
    mk = next(r for r in cand if name(r).startswith("Mount Keith") and r["note"] == "mineral_t3"); hi = next(r for r in rows if r["status"] == "range")
    add("Mount Keith tilled tailings, as ranked", mk["c"], 415); add("  against a machine there", mk["c"], 607)
    for r in sorted([r for r in sens if r["place"].startswith("Mount Keith")] + [hi], key=lambda r: r["c"]):
        lab = "  " + r["design"].split(", reading: ")[1]; add(lab, r["c"], 415); add(lab + ", against a machine", r["c"], 607)
    t = [r for r in cand if r.get("tail")]
    for lab, sel in (("seven mines pooled, cost over tonnes", t), ("five nickel mines pooled", [r for r in t if not r["place"].startswith(("Kostanay", "Venetia"))])):
        X = sum(r["exp"][1] for r in sel); add(lab, sum(r["c"] * r["exp"][1] for r in sel) / X, sum(r["c0"] * r["exp"][1] for r in sel) / X, "C0 weighted by tonnes")
    for r in cand:
        if "nospread" in r: add(name(r) + ", no spread of inputs (as its note)", r["nospread"] * r["factor"], r["c0"]); add("  with the spread its sibling draws", r["c"], r["c0"])
    out("leans_on.csv", ["case", "steady_expected_usd", "C0", "pct_of_C0", "at_or_under_20_pct", "note"], S)
    out("counts.csv", ["what", "count"], [["candidate designs", len(cand)]] + [[a, sum(1 for r in cand if t_(r))] for a, t_ in (("at or under 20 % if it works", lambda r: r["b"] <= r["t20"]), ("at or under 20 % steady expected", lambda r: r["c"] <= r["t20"]), ("still so at the high end", lambda r: r["c_high"] <= r["t20"]), ("at or under 20 % with the road", lambda r: r["d"] <= r["t20"]), ("under 30 % steady expected", lambda r: r["c"] <= .3 * r["c0"]), ("under 40 % steady expected", lambda r: r["c"] <= .4 * r["c0"]), ("machines among candidates", lambda r: r["family"] == "machine"), ("machines at or under 20 % steady expected", lambda r: r["family"] == "machine" and r["c"] <= r["t20"]))]
        + [["kept out of the ranking: research only, inventions, context, range end", len(rows) - len(cand)]])

if __name__ == "__main__": main()
