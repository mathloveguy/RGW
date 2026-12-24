"""Winter 2025-26 demand and temperature at three Florida utilities. Standard library only.

Usage: python3 winter_2026.py --eia EIA930_BALANCE_*.csv --hourly hourly.csv --daily daily.csv
                              [--csv winter_2026.csv]
Links for every input are in WINTER_2026.md. Full EIA files, or files cut down to the
TEC, FPC and FPL rows with the header kept, both work.
"""
import argparse
import csv
from datetime import date, datetime, timedelta
from statistics import mean, median

AREA = {"TEC": "TPA", "FPC": "MCO", "FPL": "MIA"}  # EIA code -> airport used here
# Tampa Electric 2026 plan, Schedule 3.2: winter -> total, residential and C/I conservation, net firm
TAMPA = {2016: (4034, 533, 67, 3171), 2017: (3748, 541, 70, 2905), 2018: (4670, 548, 77, 3883),
         2019: (3913, 556, 88, 3071), 2020: (4238, 564, 99, 3336), 2021: (4151, 568, 103, 3247),
         2022: (4414, 572, 108, 3473), 2023: (4396, 582, 113, 3380), 2024: (4142, 588, 114, 3213),
         2025: (4542, 601, 122, 3554), 2026: (5429, 613, 126, 4446)}
# Duke recorded winter net peak, Schedule 4, as listed in DELIVERY.md
DUKE = {2017: 7538, 2020: 8407, 2022: 9240, 2023: 9157, 2024: 7365, 2025: 9009}
DUKE_FORECAST = 11728 - 1105 - 270 - 196  # total less conservation and other, before load control
FPL_ACTUAL_2025, FPL_FORECAST = 21502, 23478 - 12 - 6  # Schedule 3.2, before load control
SLOPE = (5121 - 4892) / 2  # Tampa plan: MW per degree F between 31 F and 29 F


def number(text):
    text = (text or "").replace(",", "").strip()
    return float(text) if text else None


def load_eia(paths):
    out = {code: {} for code in AREA}
    for path in paths:
        with open(path, encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                code = row["Balancing Authority"]
                if code in out:
                    end = datetime.strptime(row["Local Time at End of Hour"], "%m/%d/%Y %I:%M:%S %p")
                    out[code][end] = (number(row["Demand (MW)"]), number(row["Demand (MW) (Imputed)"]),
                                      number(row["Demand (MW) (Adjusted)"]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--eia", nargs="+", required=True)
    ap.add_argument("--hourly", required=True)
    ap.add_argument("--daily", nargs="+", required=True)
    ap.add_argument("--csv")
    a = ap.parse_args()
    eia = load_eia(a.eia)
    low, temp = {}, {}
    for path in a.daily:
        with open(path, newline="") as handle:
            for r in csv.DictReader(handle):
                if r["min_temp_f"] not in ("", "None", "M"):
                    low[r["station"], date.fromisoformat(r["day"])] = float(r["min_temp_f"])
    with open(a.hourly, newline="") as handle:
        for r in csv.DictReader(handle):
            if r["tmpf"] not in ("", "M"):
                temp[r["station"], datetime.strptime(r["valid"], "%Y-%m-%d %H:%M")] = float(r["tmpf"])

    def reading(code, end):  # last reading inside the hour that ends at `end`
        hits = [(t, v) for (s, t), v in temp.items() if s == AREA[code] and end - timedelta(hours=1) <= t < end]
        return max(hits)[1] if hits else ""

    def peak(code, first, last):  # highest adjusted demand, local days first..last
        lo = datetime(first.year, first.month, first.day)
        hi = datetime(last.year, last.month, last.day) + timedelta(days=1)
        return max((v[2], t) for t, v in eia[code].items() if lo < t <= hi and v[2])

    def winter(code, y):
        return peak(code, date(y - 1, 11, 1), date(y, 3, 31))

    rows = []
    print("Cold spell: area, day, peak MW, hour ending, airport, low F, F in peak hour")
    for i in range(8):
        d = date(2026, 1, 30) + timedelta(days=i)
        for code in AREA:
            mw, t = peak(code, d, d)
            row = ["daily", code, d, int(mw), t.strftime("%Y-%m-%d %H:%M"), AREA[code],
                   low.get((AREA[code], d), ""), reading(code, t)]
            rows.append(row)
            print(*row[1:])
    print("Winter 2025-26 peak (1 Nov - 31 Mar): (reported, imputed, adjusted)")
    for code in AREA:
        mw, t = winter(code, 2026)
        print(code, t, eia[code][t], "F in hour:", reading(code, t))
        cold = min((v, d) for (s, d), v in low.items()
                   if s == AREA[code] and date(2025, 11, 1) <= d <= date(2026, 3, 31))
        print("   coldest day:", *cold)
        day = (t - timedelta(hours=1)).date()
        rows.append(["winter_peak", code, "2025-26", int(mw), t.strftime("%Y-%m-%d %H:%M"), AREA[code],
                     low.get((AREA[code], day), ""), reading(code, t)])

    print("Tampa: winter, EIA peak, hour, plan served load (total less conservation), firm, EIA-served, EIA-firm")
    served_gap, firm_gap = [], []
    for y in range(2016, 2026):
        mw, t = winter("TEC", y)
        total, res, ci, firm = TAMPA[y]
        served_gap.append(mw - total + res + ci)
        firm_gap.append(mw - firm)
        print(y, int(mw), t, total - res - ci, firm, int(served_gap[-1]), int(firm_gap[-1]))
        day = (t - timedelta(hours=1)).date()
        rows.append(["winter_peak", "TEC", f"{y - 1}-{y % 100:02d}", int(mw), t.strftime("%Y-%m-%d %H:%M"),
                     "TPA", low.get(("TPA", day), ""), ""])
    now = winter("TEC", 2026)[0]
    total, res, ci, firm = TAMPA[2026]
    served = total - res - ci
    print("  EIA-served: median", median(served_gap), "range", min(served_gap), max(served_gap))
    print("  EIA-firm:   median", median(firm_gap), "range", min(firm_gap), max(firm_gap))
    print("  2026 firm estimate: median", now - median(firm_gap), "range", now - max(firm_gap),
          now - min(firm_gap), "forecast", firm)
    est = now - median(served_gap)
    print("  2026 served estimate", est, "forecast", served, "difference", served - est)
    print("  moved to 31 F at the plan slope", SLOPE, ": from daily low 34 F", est + 3 * SLOPE,
          "; from peak-hour 36 F", est + 5 * SLOPE)
    sunday = peak("TEC", date(2026, 2, 1), date(2026, 2, 1))[0]
    print("  Sunday 1 Feb served estimate, no temperature change", sunday - median(served_gap))

    print("Tampa cold-weekday slope: Dec-Feb, daily low 45 F or less, each winter centred on its mean")
    for last in (2025, 2026):
        xs, ys = [], []
        for y in range(2016, last + 1):
            pts = []
            for (s, d), v in low.items():
                if s == "TPA" and date(y - 1, 12, 1) <= d < date(y, 3, 1) and d.weekday() < 5 and v <= 45:
                    m = [eia["TEC"].get(datetime(d.year, d.month, d.day, h), (0, 0, None))[2]
                         for h in range(6, 12)]
                    if None not in m:
                        pts.append((v, max(m)))
            if len(pts) >= 3:
                mx, my = mean(p[0] for p in pts), mean(p[1] for p in pts)
                xs += [p[0] - mx for p in pts]
                ys += [p[1] - my for p in pts]
        print("  winters to", last, "days", len(xs), "MW per F",
              round(sum(x * z for x, z in zip(xs, ys)) / sum(x * x for x in xs), 1))

    gaps = {y: winter("FPC", y)[0] - v for y, v in DUKE.items()}
    now = winter("FPC", 2026)[0]
    print("Duke: EIA area less recorded net peak", gaps)
    print("  implied 2026 recorded peak", now - max(gaps.values()), "to", now - min(gaps.values()),
          "forecast before load control", DUKE_FORECAST)
    old, t = peak("FPL", date(2025, 1, 1), date(2025, 1, 31))
    now = winter("FPL", 2026)[0]
    print("FPL: Jan 2025 EIA", old, t, "less plan actual", old - FPL_ACTUAL_2025,
          "; 2026 EIA less forecast before load control", now - FPL_FORECAST)

    if a.csv:
        with open(a.csv, "w", newline="") as handle:
            w = csv.writer(handle, lineterminator="\n")
            w.writerow(["row_type", "eia_area", "day_or_winter", "peak_mw", "hour_ending_local", "station",
                        "low_f_that_day", "f_in_peak_hour"])
            w.writerows(rows)


if __name__ == "__main__":
    main()
