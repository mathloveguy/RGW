#!/usr/bin/env python3
"""Put the study's headline air-capture costs on a 2025-dollar basis. Stdlib only, no network.
AI desk bookkeeping, not new cost evidence. Reads sibling CSVs (read only); writes
indices.csv, lines.csv, headline.csv, sources.csv beside this file."""
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
UP = os.path.dirname(HERE)

def read(*p):
    with open(os.path.join(UP, *p), newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))
def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n"); w.writerow(header); w.writerows(rows)

# ---------------------------------------------------------------- indices (annual averages)
Y = list(range(2002, 2026))
def ser(start, text): return {start + i: float(v) for i, v in enumerate(text.split())}
GDP = ser(2002, "75.515 77.006 79.077 81.556 84.071 86.349 88.013 88.556 89.632 91.481 93.185 94.771 96.421 97.316 98.241 100.000 102.291 103.979 105.377 110.159 118.026 122.451 125.587 128.893")
CPI = ser(2002, "179.9 184.0 188.9 195.3 201.6 207.342 215.303 214.537 218.056 224.939 229.594 232.957 236.736 237.017 240.007 245.120 251.107 255.657 258.811 270.970 292.655 304.702 313.689 321.943")
PPI = ser(2002, "154.2 155.6 160.1 168.6 175.5 183.8 193.2 199.2 200.6 207.6 213.9 218.3 222.8 225.8 228.0 231.6 239.2 247.1 251.0 265.493 304.480 328.008 340.034 358.370")
CE = {2016: 541.7, 2017: 567.5, 2018: 603.1, 2019: 607.5, 2020: 596.2, 2021: 708.8, 2022: 816.0, 2023: 797.9, 2024: 795.0}
CE[2025] = CE[2024] * 1.016      # publisher: 2025 average 1.6 % above 2024 [S]; 2024 average not opened
# Check: the publisher also says 2024 fell from 2023, so it is below 797.9; 790-797.9 taken as the range, 795 as the point [A].
CE_RANGE = (790.0, 797.9)

def cap_factor(y, idx="cepci"):
    if idx == "gdp": return GDP[2025] / GDP[y]
    if idx == "ppi": return PPI[2025] / PPI[y]
    if y in CE: return CE[2025] / CE[y]
    return CE[2025] / CE[2016] * PPI[2016] / PPI[y]        # before 2016: chained with the machinery PPI [A]
def ce_range(y): return tuple(round(v * 1.016 / CE[y], 3) for v in CE_RANGE)
def op_factor(y): return GDP[2025] / GDP[y]

write("indices.csv", ["year", "cepci_capital", "cepci_status", "ppi_wpu114_general_machinery", "gdp_deflator_2017_100", "cpi_u"],
      [[y, f"{CE[y]:.1f}" if y in CE else "", ("assumed: 795 in 790-797.9 (publisher: below 2023)" if y == 2024 else "derived: 2024 x 1.016" if y == 2025 else "read: CE Sept 2024 page" if y in CE else "not obtained"),
        PPI[y], GDP[y], CPI[y]] for y in Y])

# ---------------------------------------------------------------- component rules for the machine stacks
# A component is (share of the line, stated dollar year or None, publication year, kind, note).
# kind: cap (plant-cost index), op (GDP deflator), now (current price, study assumption or already 2025),
# plant (follows the stack's own contactor + regeneration capital).
def now(s, why): return (s, 2025, 2025, "now", why)
def cap(s, st, pub, why): return (s, st, pub, "cap", why)
def op(s, st, pub, why): return (s, st, pub, "op", why)
def plant(s, why): return (s, None, None, "plant", why)

W = read("levers", "waterfall.csv")
L = {}
for r in W:
    if r["kind"] == "line":
        v5, v, v12 = (float(r[f"net_usd_per_t_{q}pct"]) for q in ("5", "7.5", "12.5"))
        L[r["family"][1], r["case_or_step"], r["line"]] = (v, v12 - v5)
SHEET = "rigid cassette and liquid-gear inputs, mixed years"
BACK = "ancillary/ already converted to 2025 USD"
CRF, UPT = .075, .9
NF_D = {"documented": .85 * .31, "central": .90 * .85, "best": .97 * .95}

# Check: the rigid cassette packing is priced in contactor.py from Keith 2018 (PVC under $250/m3). Packing share of cassette
# capital: 1.726 of 2.31 $/m2 (hydroxide) and of 2.20 $/m2 (amine-like uptake).
PACK = {("a", "central"): 8.56 * 1.726 / 2.31 / 11.06, ("a", "best"): 8.56 * 1.726 / 2.31 / 9.46,
        ("b", "central"): 16.10 * 1.726 / 2.20 / (16.10 + CRF * 92 / UPT), ("b", "best"): 8.56 * 1.726 / 2.31 / (8.56 + CRF * 29.5 / UPT)}
def pack(f, c): return PACK["a" if f == "d" else f, c]
KP = "PVC packing price from Keith 2018; year not stated beside it, study's 2016 basis used"

def comps(f, c, line, v, vc):
    """Return [(value, stated, pub, kind, note)] for one line; v = net $/t at 7.5 %, vc = its capital-charge part."""
    s = vc / v if v else 0.0
    two = lambda a, b: [(v * s,) + a[1:], (v * (1 - s),) + b[1:]] if s else [(v,) + b[1:]]
    def parts(*p): return [(v * q[0],) + q[1:] for q in p]
    if line in ("compression", "transport", "storage or sink placement", "monitoring and registry") and f != "d":
        if line == "compression" and f == "b" and c == "documented": return parts(now(1, "electric power at an assumed price"))
        return parts(now(1, BACK if line != "monitoring and registry" else "current registry fees"))
    if line in ("owner's costs and contingency", "decommissioning"): return parts(plant(1, "share of plant capital"))
    if line == "land": return parts(cap(1, None, 2021, "$3,000/acre from NETL cost method; year not stated"))
    if line == "contactor and air movement":
        power = now(1, "fan and pump power at an assumed price")
        if c == "documented" and f in "ad": return two(cap(1, 2016, 2018, "Keith 2018 Table 3, 2016 USD"), power)
        if c == "documented": return two(cap(1, 2019, 2022, "NETL 2022 DAC study, cost base September 2019"), power)
        q = pack(f, c)
        return [(v * s * q, None, 2016, "cap", KP), (v * s * (1 - q), None, 2024, "cap", SHEET), (v * (1 - s),) + power[1:]]
    if line == "water": return parts(now(1, "assumed or current water price"))
    if f == "a":
        if line == "sorbent": return parts(op(1, None, 2018, "drift and purge; price year not stated"))
        if line == "regeneration": return two(cap(1, 2016, 2018, "Keith 2018 capital, 2016 USD"), now(1, "gas and power at assumed prices"))
        if line.startswith("O&M"):
            kreg = 30.63 * UPT / CRF
            con = {"documented": 17.3, "central": 11.06, "best": 9.46}[c]
            kcon = con * UPT / CRF
            if c == "documented":
                tax = .02 * (kreg + kcon) / UPT
                t = 26 + tax
                return parts(op(26 / t, 2016, 2018, "Keith O&M, 2016 USD"), cap(tax / t, 2016, 2018, "tax and insurance on Keith capital"))
            r, q = (.03, .02) if c == "central" else (.02, .005)
            a1, a2, a3 = 12.01, q * kreg / UPT, r * kcon / UPT
            t = a1 + a2 + a3
            return parts(op(a1 / t, 2016, 2018, "Keith loop O&M"), cap(a2 / t, 2016, 2018, "tax on Keith loop capital"), cap(a3 / t * pack(f, c), None, 2016, "upkeep % of packing capital"), cap(a3 / t * (1 - pack(f, c)), None, 2024, "upkeep % of other contactor capital"))
    if f == "b":
        if line == "sorbent":
            return parts(now(1, "amine and silica market prices, 2026") if c == "best" else op(1, None, 2019, "$15/kg, Academies 2019 low end quoted by NETL; year not stated"))
        if line == "regeneration":
            if c == "documented": return parts(now(1, "electric boiler at an assumed power price"))
            if c == "best": return two(cap(1, None, 2019, "Academies 2019 model"), now(1, "mostly energy at assumed prices"))
            oth = v * (1 - s); e = 12.3 / 13.6
            return [(v * s, None, 2019, "cap", "Academies 2019 model"), (oth * e, 2025, 2025, "now", "heat at assumed $3/GJ"), (oth * (1 - e), None, 2019, "op", "non-energy operating, Academies")]
        if line.startswith("O&M"):
            return parts(op(1, 2019, 2022, "NETL Case 0B-EB O&M, cost base September 2019") if c == "documented" else plant(1, "% of overnight cost"))
    if f == "d":
        if line == "sorbent":
            if c == "documented": return parts(op(1.49 / 12.89, None, 2018, "drift; year not stated"), now(11.4 / 12.89, "soda at current caustic price"))
            return parts(now(1, "current caustic soda price"))
        if line == "regeneration":
            mv, fop = {"documented": (5.76, 6.46), "central": (5.76, 6.46), "best": (1.66, 2.91)}[c]
            oth = v * (1 - s)
            tk = {"documented": 2.69 / 4.70, "central": 2.69 / 4.70, "best": .07 / 2.0}[c]
            return [(v * s * tk, 2025, 2025, "cap", "tank price assumed by the study"),
                    (v * s * (1 - tk), None, 2007, "cap", "filter capital, Scola 2007"),
                    (oth * mv / (mv + fop), None, 2023, "op", "lime moving, from 2023 mine study"),
                    (oth * fop / (mv + fop), None, 2010, "op", "filtration and thickening, Hogg 2010 / Scola 2007")]
        if line.startswith("O&M"):
            crew = {"documented": 27, "central": 10, "best": 3.2}[c]
            sh = min(1, crew / NF_D[c] / v)
            cr = op(sh, None, 2024, "published labor cost model; year not stated") if c == "documented" else now(sh, "assumed current crew pay")
            return parts(cr, plant(1 - sh, "% of overnight cost"))
        if line == "storage or sink placement":
            return parts(op(1, 2023, 2023, "load and dump $1.64/t, 2023 mine study") if c != "best" else now(1, "assumed $0.50/t"))
        if line == "monitoring and registry": return parts(now(1, "current registry fees"))
    raise KeyError((f, c, line))

# (c) from the plant note's own component lines
PL = read("enrich", "plant", "ledger_lines.csv")
def comps_c(c, name, v):
    if name == "sink cover and pipes":       # WSU liner price plus assumed pipe; best case wholly assumed
        q = {"documented-worst": 5.92 / 10.92, "central": 5.92 / 8.92, "best defensible": 0}[c]
        out = [(v * (1 - q), 2025, 2025, "cap", "pipe or film price assumed by the study")]
        return ([(v * q, None, 2017, "cap", "liner case study; year not stated")] if q else []) + out
    col = {"sorbent": op(1, 2024, 2024, "UN Comtrade 2024 export value, doubled") if c == "best defensible" else op(1, None, 2022, "resin $7-100/kg in a 2025 preprint; its reference 55 is a 2015 paper; 2022 is a midpoint"),
           "sorbent forming and change-out": now(1, "assumed by the study"),
           "enclosure, mechanism, mist, controls": cap(1, None, 2016, "curtain, steel and liner prices, 2010-2024"),
           "ducts and blowers": cap(1, None, 2016, "year not stated"), "power": now(1, "assumed power price"),
           "water": now(1, "2026 desalinated-water report or assumed $0.50"),
           "sink material placement": now(1, "handling $/t assumed by the study"),
           "maintenance": plant(1, "% of capital"), "tax, insurance, overhead": plant(1, "% of capital"),
           "labor": op(1, None, 2024, "published labor cost model") if c == "documented-worst" else now(1, "current US mine pay"),
           "monitoring": now(1, "current fees"), "land and decommissioning": cap(1, None, 2021, "year not stated")}[name]
    return [(v,) + col[1:]]

FAM = {"a": "hydroxide calcium loop", "b": "solid amine", "c": "humidity-swing resin", "d": "hydroxide film, waste lime"}
CASES = ("documented", "central", "best")
STACK = {}
for f in "abcd":
    for c in CASES:
        out = []
        if f == "c":
            key = "documented-worst" if c == "documented" else "best defensible" if c == "best" else c
            for r in PL:
                if r["line"] not in ("TOTAL per net tonne", "net factor"):
                    for p in comps_c(key, r["line"], float(r[key + "_7.5%"])): out.append((r["line"], "levers/enrich-plant") + p)
            vc_tot = sum(float(r[key + "_12.5%"]) - float(r[key + "_5%"]) for r in PL if r["line"] not in ("TOTAL per net tonne", "net factor"))
        else:
            vc_tot = 0
            for (ff, cc, line), (v, vc) in L.items():
                if (ff, cc) != (f, c): continue
                vc_tot += vc
                for p in comps(f, c, line, v, vc): out.append((line, "levers") + p)
        # lines added by roadmap/ (same arithmetic as roadmap.py)
        out.append(("interest during construction", "roadmap", vc_tot * (1.0556 ** 1.5 - 1), None, None, "plant", "share of plant capital"))
        if f == "b" and c != "documented":
            had, fan = (82, 400) if c == "central" else (0, 300)
            nf = .90 if c == "central" else .97
            out.append(("fans, sorbent contactor", "roadmap", (fan - had) * .03 / nf, 2025, 2025, "now", "power at $30/MWh"))
        if f == "d":
            out.append(("lined pad", "roadmap", 8 / NF_D[c], None, 2014, "cap", "$8/t pad at $28.88/m2, 2014 leach-pad benchmark (cycle note)"))
        if c == "best" and f == "c": out.append(("crew at US mine pay", "roadmap", 36.2 - 34.5, 2025, 2025, "now", "current pay"))
        if c == "best" and f == "d": out.append(("crew at US mine pay", "roadmap", 3.2 * (121 / 80 - 1) / NF_D["best"], 2025, 2025, "now", "current pay"))
        STACK[f, c] = out

# check totals against roadmap/ledger.csv
RM = [float(r["net_cost_usd_per_net_t"]) for r in read("roadmap", "ledger.csv")[:12]]
for (k, comp), tot in zip(STACK.items(), RM):
    assert abs(sum(x[2] for x in comp) - tot) < .2, (k, sum(x[2] for x in comp), tot)

def plant_factor(f, c, mode, idx):
    num = den = 0.0
    for line, src, v, st, pub, kind, why in STACK[f, c]:
        if kind == "cap" and line in ("contactor and air movement", "regeneration", "enclosure, mechanism, mist, controls", "ducts and blowers", "sink cover and pipes"):
            y = st if st else (2025 if mode == "stated" else pub)
            num += v * cap_factor(y, idx); den += v
    return num / den

def factor(f, c, st, pub, kind, mode, idx="cepci"):
    if kind == "now": return 1.0
    if kind == "plant": return plant_factor(f, c, mode, idx)
    if mode == "hi" and f == "c" and kind == "op" and pub == 2022: pub = 2015     # oldest reading of the resin price
    y = st if st else (2025 if mode == "stated" else pub)
    return cap_factor(y, idx) if kind == "cap" else op_factor(y)

ANC = ("compression", "transport", "storage or sink placement", "monitoring and registry", "owner's costs and contingency",
       "decommissioning", "sink cover and pipes", "sink material placement", "monitoring", "land and decommissioning")
def total(f, c, mode="pub", idx="cepci", capture_only=False, crf_mult=1.0):
    t = 0.0
    for line, src, v, st, pub, kind, why in STACK[f, c]:
        if capture_only and line in ANC: continue
        t += v * factor(f, c, st, pub, kind, mode, idx)
    return t

lines = []
for (f, c), comp in STACK.items():
    for line, src, v, st, pub, kind, why in comp:
        f1, f2 = factor(f, c, st, pub, kind, "stated"), factor(f, c, st, pub, kind, "pub")
        year = "follows plant capital" if kind == "plant" else "2025 or current" if kind == "now" else (st if st else "not stated")
        index = {"cap": "CEPCI", "op": "GDP deflator", "now": "none", "plant": "stack capital mix"}[kind]
        lines.append([src, f"({f}) {FAM[f]}", c, line, f"{v:.2f}", "USD/net t", year, "" if kind in ("now", "plant") else pub, kind, index,
                      f"{f1:.3f}", f"{f2:.3f}", f"{v*f1:.2f}", f"{v*f2:.2f}", "FLAG: year not stated" if (st is None and kind != "plant") else "", why])

# ---------------------------------------------------------------- shared lines and other routes' dated inputs
def inp(note, route, line, value, unit, year, pub, kind, why):
    if kind == "now": f1 = f2 = 1.0
    else:
        fn = cap_factor if kind == "cap" else op_factor
        f1 = fn(year) if year else 1.0; f2 = fn(year or pub)
    lines.append([note, route, "input", line, value, unit, "2025 or current" if kind == "now" else (year or "not stated"), "" if kind == "now" else pub, kind,
                  {"cap": "CEPCI", "op": "GDP deflator", "now": "none"}[kind], f"{f1:.3f}", f"{f2:.3f}", f"{float(value)*f1:.2f}", f"{float(value)*f2:.2f}",
                  "FLAG: year not stated" if (not year and kind != "now") else "", why])
inp("ancillary", "compression", "complete plant 1 Mt/y, central", 13.95, "USD/t", None, 2025, "now", "already converted from Dec 2018 USD in ancillary.py")
inp("ancillary", "compression", "complete plant 1 Mt/y, documented", 16.43, "USD/t", None, 2025, "now", "already converted")
inp("ancillary", "storage", "lowest estimate (GCCSI 2025)", 2.06, "USD/t", None, 2025, "now", "converted from an assumed 2024 basis in ancillary.py; year not stated at source")
inp("ancillary", "storage", "NETL Mt Simon", 10.17, "USD/t", None, 2025, "now", "already converted from 2023 USD")
inp("mrv; evidence/verification", "monitoring", "registry fees, 1 Mt/y, low", 2.4, "USD/t", None, 2025, "now", "current fee schedules, ECB 2025 rates")
inp("mrv; evidence/verification", "monitoring", "registry fees, 1 Mt/y, high", 5.7, "USD/t", None, 2025, "now", "current fee schedules")
inp("inplace; challenge; minerals", "waste in place and to sea", "load and haul per t material", 1.31, "USD/t material", 2023, 2023, "op", "Baptiste PFS Oct 2023")
inp("minerals/deposition", "tailings", "practice costs", 1.0, "multiplier", None, 2025, "now", "deposition.py escalates with rounded CPI")
inp("microbial", "farm microbes", "inoculant blend per acre", 9.10, "USD/acre", None, 2024, "op", "extension article; year not stated")
inp("hybrids", "soda brine", "pipeline per m3 per 100 km (doubled from the paper)", 0.11, "USD/m3", None, 2025, "now", "author doubled a paper of about 2004; GDP factor would be 1.63, so not understated")
inp("claims", "forecast", "Sievert median, liquid", 341, "USD/net t", 2022, 2024, "op", "2022 USD")
inp("claims", "forecast", "Sievert median, solid", 374, "USD/net t", 2022, 2024, "op", "2022 USD")
inp("claims", "forecast", "Young lower bound at Gt/y", 100, "USD/net t", 2019, 2023, "op", "2019 USD")
inp("claims", "market", "average disclosed DACCS price", 516, "USD/credit", None, 2026, "now", "cumulative average of past transactions; years mixed")

write("lines.csv", ["note", "route", "case", "line", "value", "unit", "stated_dollar_year", "publication_year", "kind", "index",
                    "factor_stated_only", "factor_with_publication_year", "value_2025_stated_only", "value_2025_with_publication_year", "flag", "basis"], lines)

# ---------------------------------------------------------------- headline figures
H = []
def add(group, item, old, stated, pub, lo, hi, how):
    H.append([group, item, f"{old:g}", f"{stated:.1f}", f"{pub:.1f}", f"{100*(pub/old-1):+.0f}%", f"{lo:.1f}", f"{hi:.1f}", how])
PUBLISHED = {"a": (212, 158, 118), "b": (865, 233, 81), "c": (1172, 192, 37), "d": (672, 118, 51)}
def stack_row(group, item, old, f, c, **kw):
    base = sum(x[2] for x in STACK[f, c]) if not kw else total_now(f, c, **kw)
    r = old / base                                  # keeps the published rounding
    vals = [total(f, c, m, i, **kw) * r for m, i in (("stated", "cepci"), ("pub", "cepci"), ("pub", "gdp"), ("pub", "ppi"), ("hi", "cepci"))]
    add(group, item, old, vals[0], vals[1], min(vals), max(vals), "line by line")
def total_now(f, c, capture_only=False):
    return sum(x[2] for x in STACK[f, c] if not (capture_only and x[0] in ANC))
for f in "abcd":
    for c, old in zip(CASES, PUBLISHED[f]): stack_row("machine stack", f"({f}) {FAM[f]}, {c}", old, f, c)
for i, c in enumerate(CASES):
    best_f = min("ab", key=lambda f: total(f, c))
    old = min(PUBLISHED["a"][i], PUBLISHED["b"][i])
    def scaled(mode, idx="cepci"):                 # same rounding correction as the stack rows
        return min(total(f, c, mode, idx) * PUBLISHED[f][i] / total_now(f, c) for f in "ab")
    v = [scaled("stated"), scaled("pub"), scaled("pub", "gdp"), scaled("pub", "ppi")]
    add("frontier class A, 1 Mt to 1 Gt", c, old, v[0], v[1], min(v), max(v), f"cheaper of (a), (b): ({best_f})")
for f, old in zip("abcd", (88, 60, 33, 42)):
    stack_row("capture only, best", f"({f})", old, f, "best", capture_only=True)
for f, old in zip("abcd", (109, 186, 138, 86)):
    stack_row("capture only, central", f"({f})", old, f, "central", capture_only=True)
def b125(mode, idx="cepci"):
    cp = sum(float(L["b", "best", ln][1]) for ln in [k[2] for k in L if k[:2] == ("b", "best")])
    idc = cp * (1.0556 ** 1.5 - 1)
    return total("b", "best", mode, idx) + (cp + idc) * (12.5 / 7.5 - 1) * plant_factor("b", "best", mode, idx)
add("sensitivity", "amine best at 12.5 % capital charge", 100, b125("stated"), b125("pub"), b125("pub", "gdp"), b125("pub", "ppi"), "line by line")

# other rows: (label, old values, largest factor any material dated input could justify, how)
H23, H24 = op_factor(2023), op_factor(2024)
OTHER = [("old lime yard; steel slag (documented)", (2188, 2000), H23), ("old lime yard; steel slag (central)", (77, 220), H23),
         ("fresh lime thin lifts (documented, central, humid, arid)", (1193, 52, 7.3, 10.9), H23),
         ("tailings tilled (central, best)", (400, 41), H23), ("tailings thinner lifts (central, best)", (222, 11.6), H23),
         ("slag in cooling water (central, best)", (86, 32), H23), ("slag on tidal shore (documented, central, best)", (132, 34, 12), H23),
         ("soda brine to sea (documented, best)", (389, 34), 1.0), ("ocean iron (central, best)", (310, 78), 1.0),
         ("ocean phosphate (central, best)", (100, 25), 1.0), ("farm microbes (documented, central, best)", (197, 62, 8.3), H24),
         ("biochar (documented, central, best)", (1071, 100, 23), H24), ("buried residue (documented, central, best)", (200, 67, 51), H24),
         ("forest regrowth (documented low, high, best)", (10.7, 11.8, 5), 1.0), ("fermentation CO2 (documented low, high, central, floor low, high)", (126, 153, 65, 18, 20), 1.0),
         ("frontier 1 Mt assumed scales (documented, central, best)", (132, 34, 5.1), H23)]
for label, olds, hi in OTHER:
    for o in olds:
        add("other route", f"{label}: {o:g}", o, o, o, o, o * hi, "note already in 2025 or current prices; high = ceiling if its oldest dated input applied to the whole row")
for label, o, y in (("forecast Young lower bound", 100, 2019), ("forecast median, low", 341, 2022), ("forecast median, high", 374, 2022)):
    v = o * op_factor(y)
    add("published forecast", label, o, v, v, v, o * CPI[2025] / CPI[y], "GDP deflator; high = CPI")
add("market", "average disclosed DACCS price", 516, 516, 516, 516, 516, "transaction average; not converted")
write("headline.csv", ["group", "item", "old", "new_stated_years_only", "new_with_publication_years", "change_with_publication_years", "new_low", "new_high", "method"], H)

S = [("bea_nipa", "https://apps.bea.gov/national/Release/TXT/NipaDataA.txt", "series A191RD, GDP implicit price deflator, annual 2002-2025", "opened"),
     ("bls_api", "https://api.bls.gov/publicAPI/v2/timeseries/data/", "CUUR0000SA0 (CPI-U) and WPU114 (general purpose machinery) annual averages 2002-2025", "opened"),
     ("ce_sep2024", "https://www.chemengonline.com/wp-content/uploads/2024/08/19_CHE_0924_EconInd_p45.pdf", "annual CEPCI 2016-2023; June 2024 preliminary month 798.8", "opened"),
     ("ce_2025", "https://www.chemengonline.com/inflationary-pressures-push-2025-cepci-annual-average-higher-than-2024/", "2025 annual average 1.6 % above 2024, reversing two years of decreases; no level shown", "opened"),
     ("keith2018", "https://davidkeith.earth/wp-content/uploads/2023/10/Keith-et-al.-2018-A-Process-for-Capturing-CO2-from-the-Atmosphere.pdf", "Table 3 heading: capital costs in 2016 dollars", "opened"),
     ("netl2022", "https://www.netl.doe.gov/projects/files/DirectAirCaptureCaseStudiesSorbentSystem_070822.pdf", "all costs in 2019 dollars; Exhibits 6-8 to 6-10 cost base September 2019 (only the transport and storage Exhibit 3-7 is 2018)", "opened"),
     ("flory2025", "https://arxiv.org/pdf/2508.02650", "Table S5 resin $7-100/kg, labelled Sinha, reference 55, which is Amini et al. 2015", "opened by the check"),
     ("emr_pei", "https://www.expertmarketresearch.com/price-forecast/polyethyleneimine-price-trends", "prices are Q2 2026", "opened by the check"),
     ("repo", "../", "sibling notes' CSVs, scripts and READMEs; other source years are as those notes describe them", "read, not reopened")]
write("sources.csv", ["key", "url", "what_was_read", "status_2026_12_31"], S)

print("2016->2025: CEPCI %.3f, PPI %.3f, GDP %.3f, CPI %.3f; 2018: CEPCI %.3f, GDP %.3f" % (cap_factor(2016), cap_factor(2016, "ppi"), op_factor(2016), CPI[2025] / CPI[2016], cap_factor(2018), op_factor(2018)))
for r in H:
    if r[0] != "other route": print(" | ".join(r[:8]))
flag = sum(float(r[4]) for r in lines if r[14] and r[2] != "input")
allv = sum(float(r[4]) for r in lines if r[2] != "input")
for f in "abcd":
    for c in CASES:
        u = sum(x[2] for x in STACK[f, c] if x[3] is None and x[5] != "plant")
        print(f, c, f"year not stated {u/total_now(f,c):.0%}")
