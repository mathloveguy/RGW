#!/usr/bin/env python3
"""TVA Board final IRP, 20 Dec 2026 snapshot. Run offline, or rebuild from the seven XLSXs.

Direct CO2 is a component of life-cycle CO2. All deltas are first less second.
"""
import argparse
import csv
import hashlib
import math
from pathlib import Path
from urllib.parse import unquote

from tva_audit import read_xlsx_stdlib, _parse_blocks

ROOT = Path(__file__).resolve().parent
YEARS = range(2026, 2051)
METRIC = 0.90718474  # metric tonnes per short ton
BASE = "https://tva-azr-eastus-cdn-ep-tvawcm-prd.azureedge.net/cdn-tvawcma/docs/default-source/environment/environmental-stewardship/integrated-resource-plan/"
FILES = [
    ("2026-irp/data-files/1---tva-final-2026-irp_load-and-commodity-forecast-tables.xlsx",
     "5bc8e835702bf4888d896f2deb3ec2e5bfc919e43f1ac6ec12f26ef9fdbcece0"),
    ("2026-final-irp/2---tva-final-2026-irp_resource-cost-estimates_r1.xlsx",
     "b3b448b5504bbc3050338a90073916841a31426845c647c87e8d9427ccad6a09"),
    ("2026-final-irp/3---tva-final-2026-irp_incremental-capacity-tables_r1.xlsx",
     "ea4f2d39f869317d43349887578f30a76cdafc25ad78df9eeb4dbf8ca14408e1"),
    ("2026-irp/data-files/4---tva-final-2026-irp_total-capacity-tables.xlsx",
     "1ccbbd8a4aa7dfc575a095794708632745332360238ea68434d7a892e1200517"),
    ("2026-irp/data-files/5---tva-final-2026-irp_total-energy-and-co2-emissions-tables.xlsx",
     "1c47a7e4196fbcc15521e42bc6285e63fc05cd0325230301d773dc1846388946"),
    ("2026-irp/data-files/6---tva-final-2026-irp_ghg-lifecycle-assessment-tables-%281%29.xlsx",
     "6ad673fb3d84965d9c29934c4f60934f4988a60299df84a5ebd857c0f47d9d61"),
    ("2026-irp/data-files/7---tva-final-2026-irp_metrics-tables-%281%29.xlsx",
     "f8a8e298de3b17a404ceb6952f84e056c767aeaac7d1e427b8cb52be62f710b8"),
]
CORE = [f"{i}{s}" for i in (1, 2, 3) for s in "ABC"]
SENS = ["Supercharged", "Low Growth", "Lower renewable and storage",
        "Lower gas resource", "Earlier coal", "Later coal", "Higher EE",
        "Higher natural gas", "Lower natural gas"]


def check(ok, message):
    if not ok:
        raise ValueError(message)


def source(folder, fetch):
    result = {}
    for i, (suffix, checksum) in enumerate(FILES, 1):
        path = folder / unquote(Path(suffix).name)
        if fetch and not path.exists():
            from urllib.request import urlopen
            with urlopen(BASE + suffix, timeout=60) as response:
                content = response.read()
            check(hashlib.sha256(content).hexdigest() == checksum,
                  f"Source changed, review before using W{i}")
            folder.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as out:
                out.write(content)
        check(hashlib.sha256(path.read_bytes()).hexdigest() == checksum,
              f"Different revision of W{i}: {path}")
        result[i] = read_xlsx_stdlib(str(path))
    return result


def pv(values):
    return math.fsum(value / 1.07**i for i, value in enumerate(values))


def capacity(book):
    w = book[3]
    gas = _parse_blocks(w["Natural Gas"], "SND")
    summary = _parse_blocks(w["Incremental Capacity Summary"], "SND")
    dr = _parse_blocks(w["Demand-side"], "SND")
    check(set(gas) == set(summary) == set(CORE), "Missing portfolio")
    errors = []
    print("2032 net additions vs 2031, summer MW. DR growth columns are levels.")
    print("     Frame CT   CC    C&I DR  Growth DR 2032   2033")
    for name in CORE:
        g, s, d = gas[name], summary[name], dr[name]
        for j in range(25):
            ct = sum(g[key][j] for key in ("Frame CT", "Aero", "RICE"))
            errors.extend([g["Gas CC"][j] - 1000*s["Gas CC"][j],
                           ct - 1000*s["CT"][j],
                           g["Subtotal"][j] - (ct + g["Gas CC"][j])])
        growth = d["DR Industrial Growth"]
        print(name, *(f"{g[k][6] - g[k][5]:8.0f}" for k in ("Frame CT", "Gas CC")),
              f"{d['DR Commercial and Industrial'][6]:7.0f} {growth[6]:11.3f} {growth[7]:7.0f}")
    check(max(map(abs, errors)) < 1e-7, "W3 detail or subtotal mismatch")
    print("W3 detail and summary agree, 225 portfolio-years.")
    cap = book[4]["Capacity Table Scenario 1"]
    for row in (12, 14):
        print(f"W4 {cap[row][0]}, 1C minus 1A, 2031-33 MW",
              [round((cap[row+24][i]-cap[row][i])*1000, 3) for i in (6,7,8)])
    cost = book[2]["Resource Cost Estimates"]
    print("W2 4h/8h pre-ITC, 2026$/kW", cost[15][16], cost[15][17])
    print("W2 2032 nominal post-ITC, frame CT/4h/8h $/kW",
          *(round(cost[22][i], 2) for i in (50, 56, 57)))


def extract(book):
    """Construct compact annual, metric results. Keep unavailable generation blank."""
    c = book[7]["Core Portfolio Metrics"]
    s = book[7]["Sensitivities Metrics"]
    p = book[7]["PVRR"]
    l = book[6]["Life Cycle Emissions Tables"]
    direct = book[5]["CO2 Direct Emissions"]
    columns = [2, 3, 4, 6, 7, 8, 10, 11, 12, *range(14, 23)]
    for i, (name, col) in enumerate(zip(CORE+SENS, columns)):
        start = 4+14*i
        check(p[4][col].strip() == name and l[start][0].lower().startswith(name.lower()),
              f"Case mapping {name}")
        revenue = [p[j+8][col] for j in range(25)]
        cost = pv(revenue)/1000
        core = i < 9
        risk = {}
        if core:
            a, b = divmod(i, 3)
            value, sac, direct_mean = [c[row+a][1+b] for row in (7, 11, 39)]
            energy = book[5][f"Energy Tables Scenario {a+1}"]
            check(energy[4+11*b][0].startswith(name), "Energy block")
            risk = dict(exposure_bn=c[23+a][1+b], risk_benefit=c[19+a][1+b],
                        p95_unserved_ratio=c[51+a][1+b], trc_bn=c[15+a][1+b])
        else:
            sr = s[[9, 10, 12, 13, 14, 15, 16, 18, 19][i-9]]
            check(sr[0].lower().startswith(name.lower()), f"Sensitivity mapping {name}")
            value, sac, direct_mean = [sr[k] for k in (2, 3, 4)]
        check(max(abs(cost-x) for x in [value, p[5][col]]) < 1e-8, f"PV mismatch {name}")
        co2 = [l[start+4][t] for t in range(2, 27)]
        check(abs(sum(co2)-25e6*direct_mean) < 25, f"Mean direct CO2 mismatch {name}")
        if core:
            check(max(abs(co2[j]-direct[i+5][j+1]*1e6) for j in range(25)) < 10,
                  f"Annual direct CO2 mismatch {name}")
        for j, year in enumerate(YEARS):
            check(p[8+j][1] == int(l[start][j+2]) == year, "Unaligned years")
            ghg = [METRIC*sum(l[start+k][j+2] for k in range(offset,13,3))
                   for offset in (1,2,3)]
            result = dict(case=name, year=year, revenue_m=revenue[j],
                          direct_co2_t=co2[j]*METRIC, lc_co2_t=ghg[0], lc_ch4_t=ghg[1],
                          lc_n2o_t=ghg[2], coal_twh=None, gas_twh=None, sac=None,
                          exposure_bn=None, risk_benefit=None, p95_unserved_ratio=None,
                          trc_bn=None, demand_gwh=None)
            if core:
                result.update(coal_twh=energy[7+11*b][j+1], gas_twh=energy[8+11*b][j+1],
                              demand_gwh=book[1][f"Forecast Tables Scenario {a+1}"][8][j+1])
            if j == 0:  # case-level fields, stored once
                result.update(sac=sac, **risk)
            yield result

def report(rows):
    data = {name: [r for r in rows if r["case"] == name] for name in CORE+SENS}
    cost, sales = {}, {}
    print("2026-50. Sales is implied by PVRR/SAC. Width uses I.6 and I.7, not Figure I-5.")
    print("Case, PVRR $B, SAC $/MWh, implied PV sales TWh, W1 PV TWh, P95-P5 $B, P95 unserved ratio")
    for name, records in data.items():
        check([r["year"] for r in records] == list(YEARS), f"Annual coverage: {name}")
        case = records[0]
        cost[name] = pv(r["revenue_m"] for r in records)/1000
        sales[name] = cost[name]*1000/case["sac"]
        if name in CORE:
            baseline = pv(r["demand_gwh"] for r in records)/1000
            width = case["exposure_bn"]*(1+1/case["risk_benefit"])
            extra = f"{baseline:.5f}, {width:.3f}, {case['p95_unserved_ratio']:.6g}"
        else:
            extra = "—, —, —"
        print(f"{name}, {cost[name]:.6f}, {case['sac']:.5f}, {sales[name]:.5f}, {extra}")

    def changes(a, b, start=2026, end=2050):
        def total(rows, field):
            return math.fsum(r[field] for r in rows if start <= r["year"] <= end)
        def delta(field):
            return total(data[a], field) - total(data[b], field)
        direct, co2, methane, nitrous = (delta(f)/1e6 for f in
                                        ("direct_co2_t", "lc_co2_t", "lc_ch4_t", "lc_n2o_t"))
        equivalent = co2 + 27.9*methane + 273*nitrous
        cash = sum((x["revenue_m"]-y["revenue_m"])/1.07**i
                   for i,(x,y) in enumerate(zip(data[a],data[b])) if start <= x["year"] <= end)
        print(f"{a} − {b}, {start}-{end}, {cash:.3f}, {direct:.4f}, {co2:.4f}, "
              f"{methane*1e3:.3f}, {nitrous*1e3:.3f}, {equivalent:.4f}", end="")
        if a in CORE and b in CORE:
            print(f", {delta('coal_twh'):.4f}, {delta('gas_twh'):.4f}")
        else:
            print()

    print("Pair, years, PV $M, direct Mt, life-cycle CO2 Mt, CH4 kt, N2O kt, "
          "life-cycle MtCO2e100, [coal TWh, gas TWh]")
    for a,b in [("Earlier coal","Later coal"), ("Earlier coal","1A"), ("1A","Later coal"),
                ("1C","1A"), ("2C","2A"), ("3C","3A"), ("Lower renewable and storage","1A")]:
        changes(a,b)
        if (a,b) in [("Earlier coal","Later coal"), ("1C","1A"),
                     ("Lower renewable and storage","1A")]:
            for start,end in [(2026,2031),(2032,2034),(2035,2039),(2040,2050)]:
                changes(a,b,start,end)
    for year in (2032, 2033, 2034):
        changes("1C","1A",year,year)

    earlier, later = "Earlier coal", "Later coal"
    print("Implied sales spread TWh", sales[later]-sales[earlier])
    print("At 1A PV sales: SAC required for published PVRRs",
          *(cost[k]*1000/sales["1A"] for k in (earlier, later)))
    print("At 1A PV sales: hypothetical PV cost difference $B for published SACs",
          sales["1A"]*(data[earlier][0]["sac"]-data[later][0]["sac"])/1000)
    print("Do not rank by $/t without common service, or by a reconstructed P95.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, help="Read seven original Excel workbooks here")
    parser.add_argument("--fetch", action="store_true", help="Download missing public files to --data")
    parser.add_argument("--export", type=Path, help="Write annual extract from checked primary files")
    args = parser.parse_args()
    if (args.fetch or args.export) and not args.data:
        parser.error("--fetch and --export require --data")
    if args.data:
        book = source(args.data, args.fetch)
        capacity(book)
        rows = list(extract(book))
        if args.export:
            with args.export.open("w", newline="", encoding="utf-8") as out:
                writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
                writer.writeheader()
                writer.writerows(rows)
    else:
        with (ROOT/"tva_annual.csv").open(encoding="utf-8") as f:
            rows = [{k: (v if k=="case" else int(v) if k=="year" else float(v) if v else None)
                     for k,v in r.items()} for r in csv.DictReader(f)]
    report(rows)


if __name__ == "__main__":
    main()
