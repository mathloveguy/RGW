"""Recompute REVISIONS.md from Tampa Electric winter schedules in revisions.csv."""

import csv
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from statistics import median

# Latest plan first: actuals are taken from the newest plan that prints the winter.
FIRM_LIMIT, FIRM_2034 = 4905, 4892
STATS_1, STATS_6 = (72, 28), (39, 136)  # (pairs, median absolute MW)
# Schedule 7.2.1 firm peak at 29 F (vintage -> {winter ending: (31 F, 29 F)}).
# Transcribed from 2024 revised plan PDF p. 71 and 2026 plan PDF pp. 73-74.
COLDER = {2024: {2033: (4780, 5015)}, 2026: {2033: (4842, 5069), 2034: (4892, 5121)}}
DESIGN_F = 31  # temperature at peak printed under Schedule 7.2, 2024 and 2026 plans
# Coldest daily minimum (F) at Tampa airport, 1 Nov - 31 Mar, by winter ending: (F, date).
# Iowa Environmental Mesonet daily summary, network FL_ASOS, station TPA, min_temp_f.
# https://mesonet.agron.iastate.edu/cgi-bin/request/daily.py?network=FL_ASOS&stations=TPA&year1=2014&month1=11&day1=1&year2=2025&month2=3&day2=31&var=min_temp_f&format=csv
COLDEST = {2015: (34, "2015-02-20"), 2016: (37, "2016-01-24"), 2017: (34, "2017-01-08"),
           2018: (29, "2018-01-18"), 2019: (40, "2019-01-21"), 2020: (36, "2020-01-22"),
           2021: (38, "2020-12-26"), 2022: (37, "2022-01-30"), 2023: (32, "2022-12-24"),
           2024: (37, "2024-01-21"), 2025: (34, "2025-01-25")}
# Schedule 4 actual monthly peaks, MW (retail plus wholesale, conservation removed),
# for Nov, Dec, Jan, Feb, Mar of each winter. None = the plan carrying it was not read.
# Calendar year Y is in the plan of Y+1: PDF pages 2015:40, 2016:64, 2017:69, 2018:59,
# 2019:59, 2023:61, 2024 revised:60, 2025:61 (page image), 2026:62.
MONTHS = ("Nov", "Dec", "Jan", "Feb", "Mar")
MONTHLY = {
    2015: (2785, 2884, 2760, 3609, 2997), 2016: (3424, 3003, 3339, 3105, 3169),
    2017: (2891, 2996, 3138, 2994, 3077), 2018: (2974, 2940, 4044, 3120, 2881),
    2019: (3272, 2890, None, None, None), 2020: (None,) * 5, 2021: (None,) * 5,
    2022: (None, None, 3735, 3042, 3242), 2023: (3666, 3526, 3347, 3273, 3585),
    2024: (3440, 2982, 3029, 2709, 3208), 2025: (3567, 2935, 3787, 3209, 3437)}


def ranks(values):
    order = sorted(values)
    return [order.index(x) + (order.count(x) + 1) / 2 for x in values]


def spearman(a, b):
    a, b = ranks(a), ranks(b)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    top = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    return top / (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5


def weather(forecast, actual):
    print("\nWeather by winter ending: coldest F, actual firm, median forecast - actual, "
          "range, plans; peak month")
    rows = []
    for y in sorted(COLDEST):
        gaps = [d["net_firm"] - actual[y]["net_firm"] for (v, t), d in forecast.items() if t == y]
        a = actual[y]
        gross = a["total"] - a["res_cons"] - a["ci_cons"]
        known = [(mw, m) for m, mw in zip(MONTHS, MONTHLY[y]) if mw is not None]
        match = [m for mw, m in known if abs(mw - gross) <= 10]
        rows.append((y, COLDEST[y][0], a["net_firm"], median(gaps)))
        print(y, COLDEST[y][0], a["net_firm"], f"{median(gaps):g}",
              f"{min(gaps)}..{max(gaps)}", len(gaps), "S3.2 gross", gross,
              "month " + match[0] if match else "month not matched")
    cold = [r[1] for r in rows]
    rho_gap = spearman(cold, [r[3] for r in rows])
    rho_load = spearman(cold, [r[2] for r in rows])
    rest = [r for r in rows if r[0] != 2018]
    rho_rest = spearman([r[1] for r in rest], [r[3] for r in rest])
    at_design = [r[0] for r in rows if r[1] <= DESIGN_F]
    print(f"Spearman coldest F vs gap {rho_gap:.2f}, vs actual firm {rho_load:.2f}, n={len(rows)};"
          f" vs gap without 2018 {rho_rest:.2f}, n={len(rest)}; winters at or below "
          f"{DESIGN_F} F: {at_design}")
    assert at_design == [2018] and len(rows) == 11
    return rows, rho_gap, rho_load, rho_rest


def ranks_check():
    assert spearman([1, 2, 3], [3, 2, 1]) == -1


def load():
    forecast, history = {}, defaultdict(dict)
    failures = []
    with Path(__file__).with_name("revisions.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            v, y = int(r["vintage"]), int(r["winter_ending"])
            d = {k: int(r[k]) if r[k] else 0 for k in (
                "total", "wholesale", "retail", "interruptible", "res_lm",
                "res_cons", "ci_lm", "ci_cons", "net_firm")}
            d["credit"] = d["interruptible"] + d["res_lm"] + d["ci_lm"]
            if r["schedule"] == "3.2":
                cuts = d["credit"] + d["res_cons"] + d["ci_cons"]
                assert abs(d["retail"] - cuts - d["net_firm"]) <= 1, (v, y, "retail")
                assert abs(d["wholesale"] + d["retail"] - d["total"]) <= 1, (v, y)
                if abs(d["total"] - cuts - d["net_firm"]) > 1:
                    failures.append((v, y, d["wholesale"]))
            else:
                d["credit"] = None  # Schedule 7.2 does not split reductions
            (history[y] if r["row_type"] == "history" else forecast)[
                v if r["row_type"] == "history" else (v, y)] = d
    actual = {y: rows[max(rows)] for y, rows in history.items()}
    return forecast, history, actual, failures


def summary(values):
    return (f"n={len(values)} median={median(values):g} "
            f"range={min(values):g} to {max(values):g}")


def main():
    forecast, history, actual, failures = load()
    print("Rows where total - reductions != net firm (all equal wholesale sales):",
          len(failures), "max wholesale", max(w for _, _, w in failures))

    series = defaultdict(dict)
    for (v, y), d in forecast.items():
        series[y][v] = d
    print("\n(a) firm forecast by target winter and plan vintage")
    for y in sorted(series):
        print(y, {v: d["net_firm"] for v, d in sorted(series[y].items())},
              "actual", actual[y]["net_firm"] if y in actual else "-")

    pairs = [(y, i, j, series[y][j]["net_firm"] - series[y][i]["net_firm"])
             for y in series for i, j in combinations(sorted(series[y]), 2)]
    groups = {"1 year": (1, 1), "2-3 years": (2, 3), "4-5 years": (4, 5),
              "6+ years": (6, 99), "all": (1, 99)}
    stats = {}
    for name, (low, high) in groups.items():
        d = [p[3] for p in pairs if low <= p[2] - p[1] <= high]
        over = sum(abs(x) > 13 for x in d)
        stats[name] = (len(d), median(map(abs, d)))
        print(f"revision, plans {name} apart: signed {summary(d)}; "
              f"|.| {summary([abs(x) for x in d])}; over 13 MW {over}")
    long_pairs = [p for p in pairs if p[2] - p[1] >= 6]
    print("targets in 6+ group:", sorted({p[0] for p in long_pairs}),
          "earlier vintages:", sorted({p[1] for p in long_pairs}))
    first_last = [series[y][max(s)]["net_firm"] - series[y][min(s)]["net_firm"]
                  for y, s in series.items() if y - min(s) >= 6 and len(s) > 1]
    print("one pair per target, earliest (lead >= 6) to latest:", summary(first_last),
          "|.|", summary([abs(x) for x in first_last]))

    print("\n(b) forecast minus actual firm peak, by lead (winter ending - plan year)")
    errors = defaultdict(list)
    for (v, y), d in forecast.items():
        if y in actual:
            errors[y - v].append((d["net_firm"] - actual[y]["net_firm"], y, v))
    for lead in sorted(errors):
        e = [x[0] for x in errors[lead]]
        pct = [100 * x / actual[y]["net_firm"] for x, y, _ in errors[lead]]
        print(lead, summary(e), f"median pct={median(pct):.1f}")
    everything = [x[0] for v in errors.values() for x in v]
    long_lead = [x[0] for lead in errors if lead >= 7 for x in errors[lead]]
    print("all leads", summary(everything))
    print("lead 7+", summary(long_lead))
    firm = [actual[y]["net_firm"] for y in actual if 2015 <= y <= 2025]
    print("actual firm 2015-2025", summary(firm))

    print("\n(c) credited interruptible + load management by target winter")
    for y in sorted(series):
        row = {v: d["credit"] for v, d in sorted(series[y].items()) if d["credit"] is not None}
        a = actual.get(y)
        print(y, row, "history", a["credit"] if a else "-",
              "(interruptible %d, C/I LM %d, res LM %d)" % (
                  a["interruptible"], a["ci_lm"], a["res_lm"]) if a else "")
    credit_pairs = [series[y][j]["credit"] - series[y][i]["credit"]
                    for y, i, j, _ in pairs
                    if series[y][i]["credit"] is not None and series[y][j]["credit"] is not None]
    print("credit revisions |.|", summary([abs(x) for x in credit_pairs]))
    gaps = [(v, y, d["credit"] - actual[y]["credit"]) for (v, y), d in forecast.items()
            if y in actual and d["credit"] is not None]
    print("credit forecast minus history:", summary([g for _, _, g in gaps]))
    recorded = [actual[y]["credit"] for y in actual if 2015 <= y <= 2025]
    print("history credit 2015-2025", summary(recorded))

    print("\nColder-day sensitivity (29 F minus 31 F, firm MW)")
    for v, rows in COLDER.items():
        for y, (base, cold) in rows.items():
            assert series[y][v]["net_firm"] == base
            print(v, y, cold - base)

    print("\n2026 minus 2024 plan, same targets:",
          {y: series[y][2026]["net_firm"] - series[y][2024]["net_firm"]
           for y in series if {2024, 2026} <= set(series[y])})

    rows, rho_gap, rho_load, rho_rest = weather(forecast, actual)
    assert [round(x, 2) for x in (rho_gap, rho_load, rho_rest)] == [0.41, -0.55, 0.21]
    assert [r[3] for r in rows] == [488, 762, 1097, 186, 1071, 874, 1022, 856.5, 1004, 1216.5, 936.5]
    ranks_check()
    step = [series[y][2026]["net_firm"] - series[y][2025]["net_firm"] for y in range(2026, 2035)]
    print("2026 minus 2025 plan:", step)
    assert step == [50, 54, 60, 58, 58, 60, 63, 66, 67]

    # Headline figures
    assert stats["1 year"] == STATS_1 and stats["6+ years"] == STATS_6
    assert stats["2-3 years"] == (83, 42) and stats["4-5 years"] == (44, 149.5)
    assert stats["all"] == (238, 52.5)
    assert summary(everything) == "n=56 median=970.5 range=158 to 1257"
    assert forecast[2025, 2034]["net_firm"] == 4825
    assert forecast[2026, 2034]["net_firm"] == FIRM_2034
    assert FIRM_LIMIT - FIRM_2034 == 13 and forecast[2026, 2034]["credit"] == 240
    assert COLDER[2026][2034][1] - COLDER[2026][2034][0] == 229
    assert set(v for v, _ in forecast) == {2015, 2016, 2017, 2018, 2019, 2020, 2023, 2024, 2025, 2026}
    # Remaining figures in the note: revision, lead and credit tables
    def shape(values):
        return len(values), median(values), min(values), max(values)

    for name, want in {"1 year": (3, 93, 44), "2-3 years": (0, 191, 70),
                       "4-5 years": (16, 197, 44), "6+ years": (31, 207, 39),
                       "all": (0, 207, 197)}.items():
        low, high = groups[name]
        d = [abs(p[3]) for p in pairs if low <= p[2] - p[1] <= high]
        assert (min(d), max(d), sum(x > 13 for x in d)) == want, name
    assert shape([abs(x) for x in first_last]) == (14, 91.5, 37, 168)
    leads = [shape([x[0] for x in errors[k]]) for k in sorted(errors)]
    assert leads == [(9, 889, 213, 1097), (8, 959.5, 177, 1111), (7, 887, 195, 1081),
                     (6, 945.5, 158, 1071), (6, 1003.5, 869, 1255), (6, 994, 821, 1247),
                     (5, 970, 850, 1257), (4, 990.5, 792, 1198), (3, 930, 918, 1235),
                     (2, 1048.5, 955, 1142)]
    pct = [round(median(100 * e / actual[y]["net_firm"] for e, y, _ in errors[k]))
           for k in sorted(errors)]
    assert pct == [26, 29, 27, 28, 30, 29, 29, 29, 28, 31]
    assert shape(firm)[2:] == (2905, 3883)
    assert shape([abs(x) for x in credit_pairs]) == (181, 26, 0, 88)
    assert shape([g for _, _, g in gaps]) == (50, -41.5, -164, 90)
    assert shape(recorded) == (11, 234, 162, 322)
    assert (actual[2018]["credit"], actual[2019]["credit"]) == (162, 199)
    return stats, errors


if __name__ == "__main__":
    main()
