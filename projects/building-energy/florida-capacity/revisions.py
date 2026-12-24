"""Recompute REVISIONS.md from Tampa Electric winter schedules in revisions.csv."""

import csv
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from statistics import median

# Latest plan first: actuals are taken from the newest plan that prints the winter.
FIRM_LIMIT, FIRM_2034 = 4905, 4892
# Schedule 7.2.1 firm peak at 29 F (vintage -> {winter ending: (31 F, 29 F)}).
# Transcribed from 2024 revised plan PDF p. 71 and 2026 plan PDF pp. 73-74.
COLDER = {2024: {2033: (4780, 5015)}, 2026: {2033: (4842, 5069), 2034: (4892, 5121)}}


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

    # Headline figures
    assert forecast[2026, 2034]["net_firm"] == FIRM_2034
    assert FIRM_LIMIT - FIRM_2034 == 13 and forecast[2026, 2034]["credit"] == 240
    assert COLDER[2026][2034][1] - COLDER[2026][2034][0] == 229
    assert set(v for v, _ in forecast) == {2015, 2016, 2017, 2018, 2019, 2020, 2023, 2024, 2026}
    return stats, errors


if __name__ == "__main__":
    main()
