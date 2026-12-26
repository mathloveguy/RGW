"""Numbers behind PFC318.md. Python standard library only.

  python3 -I pfc318.py                      arithmetic on published figures
  python3 -I pfc318.py air <data folder>    Dordrecht air data (Rust and others 2024,
                                            https://doi.org/10.5281/zenodo.11208168:
                                            data_subset.csv and data_extended.csv; not stored here)
  python3 -I pfc318.py us <l_o_freq_request_data.xlsx>
                                            US plant reports, from https://www.epa.gov/ghgreporting/data-sets
  python3 -I pfc318.py us-process <same file>
                                            where fully fluorinated gases leave: vents by destruction range, and leaks
  python3 -I pfc318.py us-save <same file>  write pfc318_us_plants.csv and hfc23_us_plants.csv from it (file address:
                                            https://www.epa.gov/system/files/other-files/2024-10/l_o_freq_request_data.xlsx)
  python3 -I pfc318.py permits <folder>     word search of saved Chinese permit pages
"""
import csv, os, random, re, statistics, sys, zipfile
import xml.etree.ElementTree as ET

GWP = 10_200                 # IPCC sixth report; also Annex I to Regulation (EU) 2024/573
M = {"HFC-23": 70.01, "HCFC-22": 86.47, "PFC-318": 200.03, "HFC-161": 48.06}
MADE = 47 / 0.0019           # t HCFC-22 a year at Dordrecht, implied by published HFC-23 figures


def arithmetic():
    mt = lambda t: t * GWP / 1e6
    print("World emissions, Mt CO2e:", {y: round(mt(t), 1) for y, t in
          ((2002, 770), (2010, 1430), (2016, 2090), (2017, 2260), (2019, 2260), (2020, 2320))})
    print(f"2020: 2,320 t / 713,536 t of feedstock HCFC-22 = {2320/713536:.2%}; "
          f"less 100-140 t from other sources: {2180/713536:.2%}-{2220/713536:.2%}")
    print("\nHCFC-22 feedstock 990,395 t in 2024, growing 4% a year to 2050")
    for y in (2024, 2050):
        fs = 990_395 * 1.04 ** (y - 2024)
        lo, hi = fs * 0.97 * 0.003, fs * 0.0031 + 140
        print(f"  {y}: {fs:,.0f} t; 0.3% of 97%: {lo:,.0f} t = {mt(lo):.0f} Mt; "
              f"study's line (0.31% + 140 t): {hi:,.0f} t = {mt(hi):.0f} Mt; at 0.02%: {mt(fs*0.97*0.0002):.1f} Mt; "
              f"share of 58 Gt: {mt(lo)/58e3:.2%}-{mt(hi)/58e3:.2%}")
    print("\nChina 2020: 1,120 t at 3.02 g/kg implies", f"{1120/0.00302:,.0f} t of HCFC-22; share of world {1120/2320:.0%}")
    rest_fs = 713_536 - 1120 / 0.00302
    print(f"  rest of world 2020: 1,200 t on {rest_fs:,.0f} t = {1200/rest_fs:.2%}; "
          f"less 100-140 t: {1060/rest_fs:.2%}-{1100/rest_fs:.2%}")
    print(f"  with the published ranges (world 2,160-2,480 t, China 1,050-1,190 t): {2160-1190}-{2480-1050} t ="
          f" {(2160-1190)/rest_fs:.2%}-{(2480-1050)/rest_fs:.2%}; the two estimates are not independent draws")
    parts = {"China 2020": 1120, "Russia, two plants 2016": 240, "India 2016": 140, "US inventory 2020": 120,
             "NW Europe 2013-17": 26, "W Japan, Koreas, Taiwan 2017": 20 + 14 + 6 + 10, "Australia": 15}
    s = sum(parts.values())
    print("  located:", parts, f"sum {s} t = {s/2320:.0%}; not located {2320-s} t = {1-s/2320:.0%}")
    na5 = 26 + 240 + 20 + 130
    print(f"\nDeveloped countries (treaty sense, with Russia): 26 + 240 + 20 + 130 = {na5} t on about 200,000 t = {na5/200_000:.2%};"
          f" with Russia at 90 or 390 t: {(na5-150)/200_000:.2%}-{(na5+150)/200_000:.2%}")
    print(f"NW Europe: 26 +- 13 t on about 75,000 t (EU chart, FEEDSTOCK_EU.md) = {13/75e3:.3%} - {26/75e3:.3%} - {39/75e3:.3%}")
    us_max = 200_100 - 208 * 54_954 / 157 
    print(f"US 2019: at most {us_max:,.0f} t of feedstock HCFC-22, so at least {95/us_max:.2%} (95 t reported by plants;"
          f" the EPA inventory's 150 t adds a default for plants that do not report)")
    made = {2019: (9.7, 150, 95), 2020: (8.2, 120, 75), 2021: (7.5, 130, 88), 2022: (11, 120, 66), 2023: (9.1, 130, 84)}
    print("EPA inventory less plants' sum, per kt made by non-reporting facilities (Table 4-67, 1990-2023 edition):",
          ", ".join(f"{y}: {(inv-rep)/kt:.1f} t" for y, (kt, inv, rep) in made.items()))
    print(f"\nIf every plant matched Dordrecht (0.012-0.03%), world 2020 saving: "
          f"{mt(2200-713536*.97*.0003):.0f}-{mt(2200-713536*.97*.00012):.0f} Mt (2,200 t taken as from pyrolysis)")
    print(f"HFC-23, 14,000 t x 14,600: {14_000*14_600/1e6:.0f} Mt; PFC-318 2020 is {mt(2320)/(14_000*14_600/1e6):.0%} of it")
    print(f"PFC-318 used in chip making 630-1,160 t (2021) against about 2,200 t emitted by pyrolysis: {630/2200:.0%}-{1160/2200:.0%}")
    print(f"A 20,000 t HCFC-22 line at 0.3% emits {20_000*.003:.0f} t = {mt(60):.2f} Mt a year")


def load(path):
    rows, hdr = {}, None
    for r in csv.reader(open(path, encoding="utf8", errors="replace")):
        if r and r[0].startswith("dd/mm/yyyy"):
            hdr = r
        elif hdr and r and r[0].strip():
            v = [None if x in ("NA", "") else float(x) for x in r[6:13]]
            rows[r[0]] = dict(zip(("HFC-23", "HCFC-22", "PFC-318", "x1", "x2", "HFC-161", "flow"), v))
    return rows


def air(folder):
    S = load(os.path.join(folder, "data_subset.csv"))
    X = load(os.path.join(folder, "data_extended.csv"))
    gases = ("HCFC-22", "HFC-23", "PFC-318")
    S = {k: v for k, v in S.items() if None not in v.values()}
    print("1. Tracer ratio on the subset, samples with tracer running and seen, by background and threshold (t/yr)")
    absent = [v for v in S.values() if v["HFC-161"] <= 0.015]
    for name, q in (("10th percentile", .1), ("median, tracer absent", None)):
        for least in (.1, .3, 1.):
            sel = [v for v in S.values() if v["HFC-161"] > least and v["flow"] > 0]
            out = []
            for g in gases:
                bg = (sorted(v[g] for v in S.values())[int(q * len(S))] if q else statistics.median(v[g] for v in absent))
                out.append(f"{g} {sum(v[g]-bg for v in sel)/sum(v['HFC-161']/v['flow'] for v in sel)*M[g]/M['HFC-161']:.1f}")
            print(f"   {name}, above {least} ppt, {len(sel)} samples: " + ", ".join(out))
    sel = [(k[:10], v) for k, v in S.items() if v["HFC-161"] > .1 and v["flow"] > 0]
    bg = statistics.median(v["PFC-318"] for v in absent)
    days = sorted({d for d, _ in sel}); rnd = random.Random(1); est = []
    for _ in range(5000):
        n = d = 0
        for day in (rnd.choice(days) for _ in days):
            for dd, v in sel:
                if dd == day:
                    n += v["PFC-318"] - bg; d += v["HFC-161"] / v["flow"]
        est.append(n / d * M["PFC-318"] / M["HFC-161"])
    est.sort()
    print(f"   PFC-318, redrawing whole days ({len(days)}): 95% of draws {est[125]:.1f}-{est[4874]:.1f} t/yr (sampling only)")

    print("\n2. Samples the tracer method leaves out: highest PFC-318 values of the whole campaign (ppt)")
    for k, v in sorted(X.items(), key=lambda kv: -(kv[1]["PFC-318"] or 0))[:4]:
        print("  ", k, {g: v[g] for g in gases}, "| tracer release rate", S[k]["flow"] if k in S else "not in subset")

    full = {k: v for k, v in X.items() if None not in (v["HCFC-22"], v["HFC-23"], v["PFC-318"])}
    spike = ("24/06/2022 18:54", "24/06/2022 20:04")
    print("\n3. PFC-318 per HCFC-22 over the whole campaign, scaled to the published 62 t/yr of HCFC-22")
    for name, ks in (("all samples", list(full)), ("without the two 24 June samples", [k for k in full if k not in spike])):
        res = []
        for q in (.1, .25, .5):
            b = {g: sorted(v[g] for v in full.values())[int(q * len(full))] for g in gases}
            res.append(sum(full[k]["PFC-318"] - b["PFC-318"] for k in ks) / sum(full[k]["HCFC-22"] - b["HCFC-22"] for k in ks)
                       * M["PFC-318"] / M["HCFC-22"] * 62)
        print(f"   {name}, {len(ks)}: {min(res):.1f}-{max(res):.1f} t/yr")
    v = full[spike[0]]
    print(f"   24 June 18:54 alone: {(v['PFC-318']-2.05)/(v['HCFC-22']-259)*M['PFC-318']/M['HCFC-22']:.2f} t PFC-318 per t HCFC-22")
    print(f"\n4. As a share of HCFC-22 (about {MADE:,.0f} t made): 2.7 t {2.7/MADE:.3%}, 3.1 t {3.1/MADE:.3%}, 4.6 t {4.6/MADE:.3%},"
          f" 8 t {8/MADE:.3%}; if only half were pyrolysed on site: {2*2.7/MADE:.3%}-{2*8/MADE:.3%}")
    print(f"   0.3% is {0.003*MADE/8:.0f}-{0.003*MADE/2.7:.0f} times higher ({0.003*MADE:.0f} t)")

    # A test added by the second check (PFC318_VERIFY.md): method 3 applied to a gas whose answer is published.
    def ratio(num, den, ks, scale):
        res = []
        for q in (.1, .25, .5):
            b = {g: sorted(v[g] for v in full.values())[int(q * len(full))] for g in gases}
            res.append(sum(full[k][num] - b[num] for k in ks) / sum(full[k][den] - b[den] for k in ks)
                       * M[num] / M[den] * scale)
        return f"{min(res):.1f}-{max(res):.1f}"
    sets = (("all samples", list(full)), ("without the two 24 June samples", [k for k in full if k not in spike]))
    print("\n5. Method 3 tested on HFC-23 (published 47 t/yr): HFC-23 per HCFC-22, scaled to 62 t of HCFC-22")
    for name, ks in sets:
        print(f"   {name}: {ratio('HFC-23', 'HCFC-22', ks, 62)} t/yr, so method 3 reads low; HCFC-22 has other sources near the tower")
    print("6. PFC-318 per HFC-23, scaled to the published 47 t/yr of HFC-23")
    for name, ks in sets:
        print(f"   {name}: {ratio('PFC-318', 'HFC-23', ks, 47)} t/yr")
    seen = [k for k in full if k in S and S[k]["HFC-161"] > .1 and S[k]["flow"] > 0]
    print(f"   samples with the tracer seen ({len(seen)}): {ratio('PFC-318', 'HFC-23', seen, 47)} t/yr")


def us(path):
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    z = zipfile.ZipFile(path)
    ss = ["".join(t.text or "" for t in si.iter(ns + "t")) for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rel = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    rid = next(s.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
               for s in wb.iter(ns + "sheet") if s.get("name") == "Emissions from P&T Proc by Chem")
    tot = {}
    for row in ET.fromstring(z.read("xl/" + rel[rid].lstrip("/").removeprefix("xl/"))).iter(ns + "row"):
        c = {}
        for x in row:
            v = x.find(ns + "v")
            if v is not None:
                c[re.sub(r"\d", "", x.get("r"))] = ss[int(v.text)] if x.get("t") == "s" else v.text
        if c.get("F") == "115-25-3":
            tot.setdefault(c["C"], {})[int(c["A"])] = tot.get(c["C"], {}).get(int(c["A"]), 0) + float(c.get("H", 0))
    for f, d in sorted(tot.items()):
        print(f, {y: round(t, 1) for y, t in sorted(d.items())})
    print("sum", {y: round(sum(d.get(y, 0) for d in tot.values()), 1) for y in range(2011, 2024)})


def us_save(path):
    """Write pfc318_us_plants.csv: PFC-318 and HFC-23 process emissions by plant and year (subpart L)."""
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    z = zipfile.ZipFile(path)
    ss = ["".join(t.text or "" for t in si.iter(ns + "t")) for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rel = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}

    def rows(sheet):
        rid = next(s.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
                   for s in wb.iter(ns + "sheet") if s.get("name") == sheet)
        for row in ET.fromstring(z.read("xl/" + rel[rid].lstrip("/").removeprefix("xl/"))).iter(ns + "row"):
            c = {}
            for x in row:
                v = x.find(ns + "v")
                if v is not None:
                    c[re.sub(r"\d", "", x.get("r"))] = ss[int(v.text)] if x.get("t") == "s" else v.text
            yield c
    place = {c.get("B"): (c.get("E", ""), c.get("F", "")) for c in rows("Facility Overview")}
    gas = {"115-25-3": "PFC-318", "75-46-7": "HFC-23"}
    out = sorted((c["C"], gas[c["F"]], int(c["A"]), c["B"], round(float(c.get("H", 0)), 4))
                 for c in rows("Emissions from P&T Proc by Chem") if c.get("F") in gas)
    dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pfc318_us_plants.csv")
    with open(dest, "w", newline="", encoding="utf8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["facility_name", "city", "state", "epa_facility_id", "gas", "reporting_year", "process_emissions_t",
                    "source"])
        for name, g, year, fid, tonnes in out:
            w.writerow([name, *place.get(fid, ("", "")), fid, g, year, tonnes,
                        "US EPA greenhouse gas reporting program, subpart L, l_o_freq_request_data.xlsx (October 2024 file)"])
    print(f"{len(out)} rows written to {dest}")

    # HCFC-22 plants and HFC-23 destruction (subpart O), facility lines only. Years are as the file gives them.
    cols = (("C", "reporting_year"), ("D", "facility_name"), ("E", "city"), ("F", "state"), ("A", "epa_facility_id"),
            ("J", "subpart_o_total_t_co2e"), ("M", "hfc23_emitted_t_equation_o4"), ("N", "hfc23_emitted_t_equation_o5"),
            ("O", "hfc23_from_equipment_leaks_t"), ("Q", "hfc23_from_process_vents_t"),
            ("S", "hfc23_from_destruction_device_t"))
    def tidy(v):
        try:
            return f"{float(v):.6g}" if re.fullmatch(r"-?[0-9.]+(E-?[0-9]+)?", v or "") and "." in v or "E" in (v or "") else (v or "")
        except ValueError:
            return v or ""
    out = sorted(([tidy(c.get(k, "")) for k, _ in cols] for c in rows("HCFC-22 Prod. HFC-23 Dest.")
                  if (c.get("I") or "").startswith("Facility") and c.get("C") != "Year"), key=lambda r: (r[1], r[0]))
    dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hfc23_us_plants.csv")
    with open(dest, "w", newline="", encoding="utf8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow([name for _, name in cols] + ["source"])
        for r in out:
            w.writerow(r + ["US EPA greenhouse gas reporting program, subpart O, l_o_freq_request_data.xlsx (October 2024 file)"])
    print(f"{len(out)} rows written to {dest}")


def us_process(path, save=False):
    """Fully fluorinated gases by process at the PFC-318 plants: vents, leaks and the reported range of effective
    destruction efficiency (40 CFR 98.126(a)(2)-(6): by process and gas group, in t CO2e; the file's factor for
    PFC-318 is 10,300, and the rule's table has given 9,540 since its 2024 revision). Where PFC-318 is the only gas of the group that a plant names, the rows are PFC-318 alone."""
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    z = zipfile.ZipFile(path)
    ss = ["".join(t.text or "" for t in si.iter(ns + "t")) for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rel = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}

    def rows(sheet):
        rid = next(s.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
                   for s in wb.iter(ns + "sheet") if s.get("name") == sheet)
        for row in ET.fromstring(z.read("xl/" + rel[rid].lstrip("/").removeprefix("xl/"))).iter(ns + "row"):
            c = {}
            for x in row:
                v = x.find(ns + "v")
                if v is not None:
                    c[re.sub(r"\d", "", x.get("r"))] = ss[int(v.text)] if x.get("t") == "s" else v.text
            yield c
    num = lambda v: float(v) if re.fullmatch(r"-?[0-9.]+(E-?[0-9]+)?", v or "") else 0.0
    plants = ("DAIKIN AMERICA INC.", "CHEMOURS WASHINGTON WORKS", "CHEMOURS CHAMBERS WORKS")
    every = [(c["A"], c["C"], c.get("D", ""), num(c.get("U")) + num(c.get("Y")))
             for c in rows("Emissions by Process") if c.get("A", "").isdigit()]
    proc = [(int(c["A"]), c["C"], c.get("D", ""), c.get("F", ""), num(c.get("U")), c.get("X", ""), num(c.get("Y")))
            for c in rows("Emissions by Process")
            if c.get("A", "").isdigit() and c.get("T") == "Fully fluorinated GHGs" and c.get("C") in plants]
    pfc = {}
    for c in rows("Emissions from P&T Proc by Chem"):
        if c.get("F") == "115-25-3":
            pfc[(int(c["A"]), c["C"])] = pfc.get((int(c["A"]), c["C"]), 0) + num(c.get("H"))
    if save:
        dest = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pfc318_us_processes.csv")
        with open(dest, "w", newline="", encoding="utf8") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["reporting_year", "facility_name", "process_name", "process_type", "gas_group",
                        "process_vents_t_co2e", "effective_destruction_efficiency_range", "equipment_leaks_t_co2e",
                        "plant_pfc318_t_that_year", "source"])
            for y, fac, name, kind, vents, rng, leaks in sorted(proc):
                w.writerow([y, fac, name, kind, "Fully fluorinated GHGs", f"{vents:.6g}", rng, f"{leaks:.6g}",
                            f"{pfc.get((y, fac), 0):.6g}",
                            "US EPA greenhouse gas reporting program, subpart L, l_o_freq_request_data.xlsx (October 2024 file)"])
        print(f"{len(proc)} rows written to {dest}")
        return
    for fac in plants[:2]:
        print(f"\n{fac}: fully fluorinated gases by process (t CO2e), and the share of the group")
        for y in sorted({r[0] for r in proc if r[1] == fac}):
            sel = [r for r in proc if r[0] == y and r[1] == fac]
            total = sum(r[4] + r[6] for r in sel)
            only = abs(total - pfc.get((y, fac), 0) * 10300) < 0.001 * total
            print(f"  {y}: group {total:,.0f}; PFC-318 {pfc.get((y, fac), 0):.1f} t x 10,300 = {pfc.get((y, fac), 0)*10300:,.0f}"
                  f"{' (the group is PFC-318 alone)' if only else ''}")
            for r in sorted(sel, key=lambda r: -(r[4] + r[6])):
                if r[4] + r[6] >= 0.005 * total:
                    print(f"      {r[2][:26]:26s} vents {r[4]:9,.0f} [{r[5]}]  leaks {r[6]:9,.0f}  {(r[4]+r[6])/total:4.0%}"
                          f"{'  = %.1f t' % ((r[4]+r[6])/10300) if only else ''}")
    d = [r for r in proc if r[1] == plants[0] and 2016 <= r[0] <= 2020]
    for key in ("Melt Resin", "TFE", "HFP"):
        t = [sum(r[4] + r[6] for r in d if r[0] == y and r[2].startswith(key)) / 10300 for y in range(2016, 2021)]
        s = [sum(r[4] + r[6] for r in d if r[0] == y and r[2].startswith(key)) /
             sum(r[4] + r[6] for r in d if r[0] == y) for y in range(2016, 2021)]
        print(f"Daikin 2016-2020, {key}: {min(t):.1f}-{max(t):.1f} t of PFC-318 a year, {min(s):.1%}-{max(s):.1%} of the plant's")
    mono = [sum(r[4] + r[6] for r in d if r[0] == y and not r[2].startswith("Melt")) / 10300 for y in range(2016, 2021)]
    print(f"Daikin 2016-2020, TFE and HFP units together: {min(mono):.1f}-{max(mono):.1f} t a year (Dordrecht from the air: 3-8 t)")
    d23 = [r for r in proc if r[1] == plants[0] and r[0] == 2023]
    melt = sum(r[4] + r[6] for r in d23 if r[2].startswith("Melt"))
    other = sum(r[4] + r[6] for r in d23) - pfc[(2023, plants[0])] * 10300
    print(f"Daikin 2023: melt resin {melt:,.0f} t CO2e; other gases of the group {other:,.0f}; so melt resin holds "
          f"{(melt-other)/10300:.1f}-{melt/10300:.1f} t of the plant's {pfc[(2023, plants[0])]:.1f} t of PFC-318 "
          f"({(melt-other)/10300/pfc[(2023, plants[0])]:.0%}-{melt/10300/pfc[(2023, plants[0])]:.0%})")
    for year in ("2022", "2023"):
        allrows = [r for r in every if r[0] == year]
        total = sum(r[3] for r in allrows)
        byproc = {}
        for r in allrows:
            byproc[(r[1], r[2])] = byproc.get((r[1], r[2]), 0) + r[3]
        (fac, name), top = max(byproc.items(), key=lambda kv: kv[1])
        melt = byproc.get((plants[0], "Melt Resin Production"), 0)
        print(f"{year}: all {len({r[1] for r in allrows})} reporting plants, all gas groups, vents and leaks: {total/1e6:.2f} Mt CO2e; "
              f"largest process {fac} / {name}: {top/1e6:.2f} Mt; Daikin melt resin {melt/1e6:.2f} Mt ({melt/total:.0%})")
    w = sorted((pfc[(y, plants[1])], y) for y in range(2011, 2024))
    print(f"Washington Works, PFC-318 by year: lowest {w[0][0]:.1f} t ({w[0][1]}), highest {w[-1][0]:.1f} t ({w[-1][1]})")


def permits(folder):
    names = {"PFC-318 by any name": r"环丁烷|C4F8|C-?318|PFC", "TFE or HFP named as a pollutant": None,
             "cracking furnace or superheater for TFE": r"四氟乙烯(装置裂解炉|过热炉)|TFE装置裂解炉",
             "greenhouse gas (温室气体) or perfluorocarbon": r"温室气体|全氟化碳|全氟碳|全氟烷",
             "burner or plasma unit": r"焚烧|等离子|RTO"}
    hit = {k: [] for k in names}; n = 0
    for lab in sorted(os.listdir(folder)):
        p = os.path.join(folder, lab, "air.html.txt")
        if not os.path.exists(p):
            continue
        n += 1
        t = open(p, encoding="utf8", errors="replace").read()
        for k, rx in names.items():
            if rx is None:
                ok = any(len(c) > 2 and re.fullmatch(r"四氟乙烯|六氟丙烯", c[2].strip()) for c in (l.split("|") for l in t.splitlines()))
            else:
                ok = re.search(rx, t, re.I)
            if ok:
                hit[k].append(lab)
    print(n, "permits")
    for k, v in hit.items():
        print(f"  {k}: {len(v)} {v if len(v) < 12 else ''}")


if len(sys.argv) == 3:
    {"air": air, "us": us, "us-save": lambda p: (us_save(p), us_process(p, save=True)), "us-process": us_process,
     "permits": permits}[sys.argv[1]](sys.argv[2])
else:
    arithmetic()
