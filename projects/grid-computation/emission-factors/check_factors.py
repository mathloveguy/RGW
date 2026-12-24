"""Consistency tests for the UK (DESNZ/DEFRA) and US EPA emission-factor tables.

Needs pandas and openpyxl. Every input is a file path; give any subset:
  python check_factors.py --uk 2026 flat.xlsx full.xlsx --uk 2025 flat.xlsx full.xlsx \
      --epa hub.xlsx --egrid egrid_as_cited.xlsx --egrid egrid_later_revision.xlsx
Prints, for each test, how many comparisons were made and every failure.
"""
import argparse, collections, decimal, re, warnings
import openpyxl, pandas as pd
warnings.filterwarnings("ignore")

KEY = ["l1", "l2", "l3", "l4", "col", "uom"]
MILE = 1.609344
TOTAL = "kg CO2e"
# Blend compositions: IPCC 2006 Guidelines, vol. 3, table 7.8. R-424A: EPA SNAP composition page.
BLENDS = """R401A HCFC-22 53 HFC-152a 13 HCFC-124 34;R401B HCFC-22 61 HFC-152a 11 HCFC-124 28;R401C HCFC-22 33 HFC-152a 15 HCFC-124 52
R402A HFC-125 60 HCFC-22 38;R402B HFC-125 38 HCFC-22 60;R403A HCFC-22 75 PFC-218 20;R403B HCFC-22 56 PFC-218 39
R404A HFC-125 44 HFC-143a 52 HFC-134a 4;R405A HCFC-22 45 HFC-152a 7 HCFC-142b 5.5 PFC-318 42.5
R407A HFC-32 20 HFC-125 40 HFC-134a 40;R407B HFC-32 10 HFC-125 70 HFC-134a 20;R407C HFC-32 23 HFC-125 25 HFC-134a 52
R407D HFC-32 15 HFC-125 15 HFC-134a 70;R407E HFC-32 25 HFC-125 15 HFC-134a 60;R408A HFC-125 7 HFC-143a 46 HCFC-22 47
R409A HCFC-22 60 HCFC-124 25 HCFC-142b 15;R409B HCFC-22 65 HCFC-124 25 HCFC-142b 10;R410A HFC-32 50 HFC-125 50;R410B HFC-32 45 HFC-125 55
R411A HCFC-22 87.5 HFC-152a 11;R411B HCFC-22 94 HFC-152a 3;R412A HCFC-22 70 PFC-218 5 HCFC-142b 25;R413A PFC-218 9 HFC-134a 88
R414A HCFC-22 51 HCFC-124 28.5 HCFC-142b 16.5;R414B HCFC-22 50 HCFC-124 39 HCFC-142b 9.5;R415A HCFC-22 82 HFC-152a 18
R415B HCFC-22 25 HFC-152a 75;R416A HFC-134a 59 HCFC-124 39.5;R417A HFC-125 46.6 HFC-134a 50;R418A HCFC-22 96 HFC-152a 2.5
R419A HFC-125 77 HFC-134a 19;R420A HFC-134a 88 HCFC-142b 12;R421A HFC-125 58 HFC-134a 42;R421B HFC-125 85 HFC-134a 15
R422A HFC-125 85.1 HFC-134a 11.5;R422B HFC-125 55 HFC-134a 42;R422C HFC-125 82 HFC-134a 15;R424A HFC-125 50.5 HFC-134a 47
R500 CFC-12 73.8 HFC-152a 26.2;R501 HCFC-22 75 CFC-12 25;R502 HCFC-22 48.8 CFC-115 51.2;R503 HFC-23 40.1 CFC-13 59.9
R504 HFC-32 48.2 CFC-115 51.8;R507A HFC-125 50 HFC-143a 50;R508A HFC-23 39 PFC-116 61;R508B HFC-23 46 PFC-116 54;R509A HCFC-22 44 PFC-218 56"""


def report(name, n, bad, show=12):
    print(f"[{'ok' if not bad else 'LOOK'}] {name}: {n} compared, {len(bad)} outside tolerance")
    for b in bad[:show]:
        print("      ", b)
    if len(bad) > show:
        print("       ...", len(bad) - show, "more")


def norm(s):
    s = re.sub(r"\[note[^\]]*\]", "", str(s).replace("\n", " "), flags=re.I)
    return re.sub(r"[^a-z0-9.%<>+]", "", s.lower())


def load_flat(path):
    d = pd.read_excel(path, sheet_name="Factors by Category", header=5)
    d.columns = ["id", "scope"] + KEY + ["ghg", "v"]
    d["row"] = d.index + 7
    d = d[d.id.notna() & d.l1.notna()].copy()
    d[KEY] = d[KEY].fillna("")
    d["v"] = pd.to_numeric(d.v, errors="coerce")
    return d


def full_cells(ws):
    """(coordinate, value, labels) of each number; labels are the row texts to its left and the headers above."""
    merged = {}
    for r in ws.merged_cells.ranges:
        for i in range(r.min_row, r.max_row + 1):
            for j in range(r.min_col, r.max_col + 1):
                merged[i, j] = (r.min_row, r.min_col)
    head, left, was_head = {}, {}, False
    for i in range(8, ws.max_row + 1):
        vals = {}
        for j in range(1, min(ws.max_column, 80) + 1):
            v = ws.cell(*merged.get((i, j), (i, j))).value
            if v not in (None, ""):
                vals[j] = v
        nums = {j: v for j, v in vals.items() if isinstance(v, (int, float))}
        if not nums:
            if len(vals) >= 3:
                if not was_head:
                    head, left = collections.defaultdict(list), {}
                for j, v in vals.items():
                    head[j].append(norm(v))
                was_head = True
            continue
        was_head = False
        for j, v in vals.items():
            if j < min(nums) and isinstance(v, str):
                left[j] = norm(v)
                for k in [k for k in left if k > j]:
                    left.pop(k)
        for j, v in nums.items():
            yield ws.cell(i, j).coordinate, v, set(left.values()) | set(head.get(j, []))


def uk(year, flat, full):
    print(f"\n=== UK {year}")
    d = load_flat(flat)
    wb = openpyxl.load_workbook(full, data_only=True)
    sheets = {norm(w.title): w for w in wb}
    print(f"flat rows {len(d)}, with a number {d.v.notna().sum()}")

    # 1. total = CO2 + CH4 + N2O
    w = d.pivot_table(index=KEY, columns="ghg", values="v", aggfunc="first")
    parts = [c for c in w.columns if c.startswith("kg CO2e of")]
    p = w[w[parts].notna().all(axis=1) & w[TOTAL].notna()]
    diff = (p[TOTAL] - p[parts].sum(axis=1)).abs()
    report("total = sum of the three gases", len(p), [(k, float(x)) for k, x in diff[diff > 2.1e-5].items()])

    # 2. flat file = full set: same numbers on each sheet, then same labels
    n = miss = same = differ = 0
    bad = []
    for l1, g in d[d.v.notna()].groupby("l1"):
        cells = list(full_cells(sheets[norm(l1)]))
        extra = collections.Counter(round(x, 5) for x in g.v) - collections.Counter(round(v, 5) for _, v, _ in cells)
        n += len(g); miss += sum(extra.values())
        if extra:
            bad.append((l1, "in flat file only", dict(extra)))
        for r in g.itertuples():
            need = {norm(x) for x in (r.l2, r.l3, r.l4, r.col, r.uom, r.ghg) if x}
            hits = [(c, v) for c, v, lab in cells if need <= lab]
            if hits and any(abs(v - r.v) < 6e-6 for _, v in hits):
                same += 1
            elif hits:
                differ += 1; bad.append((l1, r.row, r.l3, r.col, r.uom, r.v, hits[:2]))
    report("flat file = full set, by sheet", n, bad)
    print(f"       of these, {same} also matched on every label, {differ} disagreed, {n-same-differ} could not be label-matched")

    # 3. miles = km x 1.609344; net CV factor > gross CV factor
    k = [x for x in KEY if x != "uom"] + ["ghg"]
    m = d[d.uom == "km"].merge(d[d.uom == "miles"], on=k, suffixes=("", "_mi")).dropna(subset=["v", "v_mi"])
    tol = m.ghg.map(lambda g: 4e-5 if g == TOTAL else 3e-5)
    q = m[(m.v_mi - MILE * m.v).abs() > tol]
    report("miles against km", len(m), [(r.l1, r.l3, r.l4, r.col, r.ghg, r.v, r.v_mi) for r in q.itertuples()])
    c = d[d.ghg == TOTAL]
    m = c[c.uom.str.contains("Net")].merge(c[c.uom.str.contains("Gross")], on=[x for x in KEY if x != "uom"], suffixes=("", "_g")).dropna(subset=["v", "v_g"])
    report("net factor above gross factor", len(m), [(r.l1, r.l3, r.v, r.v_g) for r in m[m.v <= m.v_g].itertuples()])

    # 4. fuel factors against the edition's own fuel-properties sheet
    ws, prop = wb["Fuel properties"], {}
    for i in range(14, 61):
        x = [ws.cell(i, j).value for j in range(2, 8)]
        if x[0] and isinstance(x[2], (int, float)):
            prop[norm(x[0])] = (x[2], x[3], x[5])
    for sheet, lim in (("Fuels", 0.005), ("WTT- fuels", 0.005)):
        t = c[c.l1 == sheet].pivot_table(index="l3", columns="uom", values="v", aggfunc="first")
        n, bad = 0, []
        for fuel, r in t.iterrows():
            pr = prop.get(norm(fuel))
            if not pr or not r.get("tonnes") == r.get("tonnes"):
                continue
            for u, ref in (("kWh (Net CV)", pr[0]), ("kWh (Gross CV)", pr[1]), ("litres", pr[2]), ("cubic metres", (pr[2] or 0) / 1000)):
                if u in r and r[u] == r[u] and r[u] and ref:
                    imp = r["tonnes"] / r[u] * (1 if u in ("litres", "cubic metres") else 0.0036)
                    n += 1
                    if abs(imp / ref - 1) > lim:
                        bad.append((fuel, u, f"implied {imp:.4g}, properties sheet {ref:.4g}, {imp/ref-1:+.1%}"))
        report(f"{sheet}: per tonne against per kWh, litre, m3 (0.5%)", n, bad)

    # 5. flights: with radiative forcing = CO2 x 1.7
    a = d[(d.l1 == "Business travel- air") & d.ghg.str.contains("CO2 per")].pivot_table(index=["l3", "l4"], columns="col", values="v")
    ratio = a["With RF"] / a["Without RF"]
    report("flights: CO2 with RF / without RF = 1.7", len(a), [x for x in ratio.items() if abs(x[1] - 1.7) > 5e-4])

    # 6. electric and plug-in vehicles: scope 1 + electricity + grid losses = business travel, freight, managed assets
    g = lambda s: c[(c.l1 == s) & c.v.notna()]
    k = ["l2", "l3", "l4", "col", "uom"]
    n, bad = 0, []
    for own, other in (("Passenger vehicles", "Business travel- land"), ("Passenger vehicles", "Managed assets- vehicles"),
                       ("Delivery vehicles", "Freighting goods"), ("Delivery vehicles", "Managed assets- vehicles")):
        o = g(other).copy()
        for x, y in (("Managed cars", "Cars"), ("Managed vans", "Vans"), ("Managed motorbikes", "Motorbike"), ("Managed HGV", "HGV")):
            o["l2"] = o.l2.str.replace(x, y)
        m = g(own).merge(o[k + ["v"]], on=k, suffixes=("", "_o"))
        for s, name in (("UK electricity for EVs", "e"), ("UK electricity T&D for EVs", "t")):
            m = m.merge(g(s)[k + ["v"]].rename(columns={"v": name}), on=k, how="left")
        gap = m.v + m.e.fillna(0) + m.t.fillna(0) - m.v_o
        n += len(m); bad += [(own, other, r.l3, r.col, r.uom, r.v_o) for r in m[gap.abs() > 4.5e-5].itertuples()]
    report("same vehicle on different sheets", n, bad)

    # 7. refrigerant blends from the sheet's own component values
    r = c[(c.l1 == "Refrigerant & other") & c.v.notna()]
    gwp = {}
    for x in r[r.col.str.contains("Total")].itertuples():
        name = re.search(r"(HFC-[\w-]+|HCFC-\w+|CFC-\d+|PFC-\d+)", x.l3)
        if name:
            gwp.setdefault(name.group(1), x.v)
    kyoto = r[r.col.str.contains("only Kyoto")].set_index("l3").v
    n, bad = 0, []
    for item in re.split(r"[;\n]", BLENDS):
        name, *rest = item.split()
        s = sum(gwp[a] * float(b) / 100 for a, b in zip(rest[::2], rest[1::2]) if a.startswith(("HFC", "PFC")))
        if name in kyoto.index:
            n += 1
            if abs(s - kyoto[name]) > 1:
                bad.append((name, "Kyoto part published", float(kyoto[name]), "implied", round(s, 1)))
    report("refrigerant blends = sum of components", n, bad)
    z = c[c.v == 0]
    print("       zero totals by sheet:", z.groupby("l1").size().to_dict())
    return d


def jumps(new, old, ny, oy):
    m = new.merge(old, on="id", suffixes=("", "_o"))
    m = m[(m.ghg == TOTAL) & m.v.notna()]
    b = m[(m.v_o.notna() & (m.v_o != 0) & ((m.v / m.v_o - 1).abs() > 0.25))]
    print(f"\n=== UK {oy} to {ny}: {m.v_o.notna().sum()} totals compared, {len(b)} moved more than 25%")
    b = b[~b.col.str.contains("Electric Vehicle")]
    for r in b.itertuples():
        print("      ", r.row, r.l1, "|", r.l3, r.l4, r.col, r.uom, r.v_o, "->", r.v)
    f = m[m.v_o.isna()]
    print("       newly filled:", [(r.row, r.l1, r.l3, r.l4 or r.col, r.v) for r in f.itertuples()])


def epa(path, egrids):
    print("\n=== EPA GHG Emission Factors Hub")
    ws = openpyxl.load_workbook(path, data_only=True).worksheets[0]
    val = lambda r, c: ws.cell(r, c).value
    num = lambda x: isinstance(x, (int, float))
    start = {}
    for r in range(1, ws.max_row + 1):
        if re.fullmatch(r"Table \d+", str(val(r, 2)).strip()):
            start[int(val(r, 2).split()[1])] = r
    n, bad = 0, []
    for r in range(start[1], start[2]):
        x = [val(r, c) for c in range(4, 11)]
        if all(map(num, x)):
            for a, b, gas in ((x[1], x[4], "CO2"), (x[2], x[5], "CH4"), (x[3], x[6], "N2O")):
                n += 1
                last_digit = 10.0 ** decimal.Decimal(str(b)).as_tuple().exponent
                if abs(x[0] * a - b) > max(0.51 * last_digit, 0.01 * x[0] * a):
                    bad.append((r, val(r, 3), gas, x[0] * a, b))
    report("Table 1: per unit = heat content x per mmBtu (1% or rounding)", n, bad)
    gwp = {str(val(r, 3)).strip(): val(r, 5) for r in range(start[11], start[12]) if num(val(r, 5))}
    n, bad = 0, []
    for r in range(start[12], ws.max_row + 1):
        if num(val(r, 4)):
            comp = re.findall(r"([\d.]+)% ([\w-]+)", val(r, 5))
            s = sum(float(a) / 100 * gwp.get(b, 0) for a, b in comp)
            n += 1
            if abs(s - val(r, 4)) > 1:
                bad.append((f"D{r}", val(r, 3), "published", val(r, 4), "implied", round(s, 1)))
    report("Table 12: blend = sum of Table 11 components", n, bad)
    # Table 3 motorcycles against Table 10 and Inventory Annex 3 table A-83 (g/mile): uncontrolled, non-catalyst, advanced
    a83 = {"CH4": (0.0899, 0.0672, 0.0661), "N2O": (0.0087, 0.0069, 0.0179)}
    r0 = next(r for r in range(start[3], start[4]) if "Motorcycles" in str(val(r, 3)))
    t10 = next(r for r in range(start[10], start[11]) if str(val(r, 3)).startswith("Motorcycle"))
    bad = [(f"row {r0+i}", val(r0 + i, 4), "CH4", val(r0 + i, 5), "source", a83["CH4"][i], "N2O", val(r0 + i, 6), "source", a83["N2O"][i])
           for i in range(3) if abs(val(r0 + i, 5) - a83["CH4"][i]) > 6e-4 or abs(val(r0 + i, 6) - a83["N2O"][i]) > 6e-4]
    report("Table 3 motorcycles against Annex table A-83", 3, bad)
    print("       Table 10 motorcycle row", t10, "CH4", val(t10, 5), "N2O", val(t10, 6))
    for i, p in enumerate(egrids):
        e = openpyxl.load_workbook(p, data_only=True)["Table 1"]
        E = {e.cell(r, 2).value: [e.cell(r, c).value for c in (4, 5, 6, 11, 12, 13, 18)] for r in range(4, 36)}
        n, bad = 0, []
        for r in range(start[6], start[7]):
            key = "U.S." if val(r, 3) == "US Average" else val(r, 3)
            if key in E and num(val(r, 5)):
                for c, y in zip(range(5, 12), E[key]):
                    x = val(r, c)
                    if num(x) and num(y):
                        n += 1
                        if abs(x - y) > 6e-4 and abs(x / y - 1) > 0.01:
                            bad.append((ws.cell(r, c).coordinate, key, x, "eGRID", y, f"{x/y-1:+.1%}"))
        report(f"Table 6 against eGRID file {i+1} (1%)", n, bad, 40)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--uk", nargs=3, action="append", default=[], metavar=("YEAR", "FLAT", "FULL"))
    ap.add_argument("--epa")
    ap.add_argument("--egrid", action="append", default=[])
    a = ap.parse_args()
    got = [(y, uk(y, f, s)) for y, f, s in a.uk]
    if len(got) == 2:
        jumps(got[0][1], got[1][1], got[0][0], got[1][0])
    if a.epa:
        epa(a.epa, a.egrid)
