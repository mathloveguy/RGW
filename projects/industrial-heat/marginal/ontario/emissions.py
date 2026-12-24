"""CO2 attributed to the SEASONS.md storage schedules, June 2025 - November 2026. See EMISSIONS.md.

    python3 -B emissions.py CACHE_DIR > emissions.csv

Needs NumPy and SciPy (tested with 2.5.5 and 1.18.1), as seasons.py does.
CACHE_DIR (outside the repository) holds four public IESO files; missing ones
are downloaded, about 23 MB in total:
    https://reports-public.ieso.ca/public/GenOutputbyFuelHourly/PUB_GenOutputbyFuelHourly_{2025,2026}.xml
    https://reports-public.ieso.ca/public/Demand/PUB_Demand_{2025,2026}.csv
The 2026 files change daily. A digest that differs from the one read on
24 December 2026 prints a warning; the checks below still apply.
Gas factor: 390 t CO2e/GWh, the IESO's stated Ontario gas-fleet average
(Annual Planning Outlook, March 2024, Carbon Pricing Module). All other fuels
count as zero (biogenic CO2 from biofuel is not counted).
Schedules come from seasons.py / settlement.py. No optimiser is rewritten here.
Run time about one minute on one core. Summary tables go to stderr, monthly rows
to stdout. Exit status is non-zero if a check fails.
"""

import csv
import hashlib
import sys
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import replace
from datetime import date, timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from demand import BASE, GA_PLAN, peak_plan  # noqa: E402
from seasons import CAPS, GA, load, planned, rate_for  # noqa: E402
from settlement import PLANT, hourly, net_rate, require, schedule  # noqa: E402

GEN = "https://reports-public.ieso.ca/public/GenOutputbyFuelHourly/"
DEM = "https://reports-public.ieso.ca/public/Demand/"
FILES = {  # name: (folder, sha256 read on 24 December 2026)
    "PUB_GenOutputbyFuelHourly_2025.xml": (GEN, "a41cca8cc7a872257dfe20e4e8dc07f9f42bc16d1e9a6b88bae31bc6cc1ae672"),
    "PUB_GenOutputbyFuelHourly_2026.xml": (GEN, "72004d94d498b1ac785f1578a8b992a48f06ad31a59f000b02e7d6859c3c9891"),
    "PUB_Demand_2025.csv": (DEM, "24d5dfabd8854b35acee4af186143d1835d7516c6e82f7ab8ae2797453d4d488"),
    "PUB_Demand_2026.csv": (DEM, "3a0b7f95aca08dc053fc0b849abd21bb48118e8c3e44bafe86308a3367fe5922"),
}
EF = 390.0  # kg CO2e per MWh of gas generation
THRESHOLDS = (500, 250, 1000, 2000)  # MWh of gas in the hour; the first is the main case
CONVENTIONS = ["average", *[f"margin{t}" for t in THRESHOLDS], "netload"]


def fetch(cache):
    cache.mkdir(parents=True, exist_ok=True)
    require(HERE not in cache.resolve().parents and cache.resolve() != HERE, "cache must be outside the folder")
    for name, (folder, sha) in FILES.items():
        path = cache / name
        if not path.exists():
            with urllib.request.urlopen(folder + name, timeout=200) as r:
                path.write_bytes(r.read())
        got = hashlib.sha256(path.read_bytes()).hexdigest()
        if sha and got != sha:
            print("warning: digest differs from 24 December 2026:", name, file=sys.stderr)
        print(name, path.stat().st_size, got[:16], file=sys.stderr)


def reports(cache):
    """{(date, he): (gas, total, ontario_demand - wind - solar - nuclear, gas_quality)}"""
    fuels, demand = {}, {}
    for y in (2025, 2026):
        root = ET.parse(cache / f"PUB_GenOutputbyFuelHourly_{y}.xml").getroot()
        for d in root.findall("{*}DocBody/{*}DailyData"):
            day = d.findtext("{*}Day")
            for h in d.findall("{*}HourlyData"):
                out, quality = {}, {}
                for node in h.findall("{*}FuelTotal"):
                    fuel = node.findtext("{*}Fuel")
                    value = node.findtext("{*}EnergyValue/{*}Output")
                    if value is not None:
                        out[fuel] = float(value)
                        quality[fuel] = int(node.findtext("{*}EnergyValue/{*}OutputQuality"))
                fuels[day, int(h.findtext("{*}Hour"))] = out, quality
        with (cache / f"PUB_Demand_{y}.csv").open(encoding="utf-8-sig", newline="") as f:
            for r in csv.reader(f):
                if len(r) == 4 and r[0][:4] == str(y):
                    demand[r[0], int(r[1])] = float(r[3])
    out = {}
    for k, (f, q) in fuels.items():
        if k in demand and {"GAS", "HYDRO", "NUCLEAR", "WIND", "SOLAR"} <= set(f):
            out[k] = (f["GAS"], sum(f.values()), demand[k] - f["WIND"] - f["SOLAR"] - f["NUCLEAR"], q["GAS"])
    return out


def month_keys(m):
    day, out = date.fromisoformat(m + "-01"), []
    while day.isoformat()[:7] == m:
        out += [(day.isoformat(), h) for h in range(1, 25)]
        day += timedelta(days=1)
    return out


def factors(oemp, gas, total, net):
    """Hourly kg CO2e per MWh of load under each convention."""
    out = {"average": EF * gas / total}
    for t in THRESHOLDS:
        out[f"margin{t}"] = EF * (gas > t)
    # README.md's second estimate (settlement.net_rate, which assumes 400).
    out["netload"] = net_rate(oemp, gas, net) * EF / 400
    return out


def compare(f, e):
    """Flat 0.4 MW against schedule e. Extra use is valued at the month's mean factor."""
    delta = e - BASE
    flat, shifted = BASE * f.sum() / 1000, f @ e / 1000
    use = delta.sum() * f.mean() / 1000
    return dict(flat_mwh=BASE * len(e), shifted_mwh=e.sum(), flat_t=flat, shifted_t=shifted,
                diff_t=shifted - flat, extra_use_t=use, timing_t=shifted - flat - use)


def reproduce(rep):
    """README.md: 1 October - 24 November 2026, DA, daily replanning."""
    da, oemp, gas, total, net = [z[:1320] for z in hourly()]
    keys = [((date(2026, 10, 1) + timedelta(days=d)).isoformat(), h) for d in range(55) for h in range(1, 25)]
    new = np.array([rep[k][:3] for k in keys]).T
    e = schedule(da, "roll")[0]
    delta = e - BASE
    print(f"\nREPRODUCTION 1 Oct-24 Nov 2026: extra use {100 * delta.sum() / (BASE * 1320):.6f}%", file=sys.stderr)
    for label, g, t, n in [("pinned hourly.csv", gas, total, net), ("files read now", *new)]:
        f = factors(oemp, g, t, n)
        pct = {k: 100 * (v @ delta) / (BASE * v.sum()) for k, v in f.items()}
        print(f"  {label:18}", " ".join(f"{k} {v:+.4f}%" for k, v in pct.items()), file=sys.stderr)
        if label.startswith("pinned"):
            require(abs(pct["average"] + 0.594201) < 2e-5 and abs(pct["netload"] - 6.840970) < 2e-5,
                    "README estimates not reproduced")
    print(f"  hours with different gas {int((gas != new[0]).sum())}, total {int((total != new[1]).sum())}, "
          f"net load {int((net != new[2]).sum())}", file=sys.stderr)


def main(cache):
    fetch(cache)
    rep = reports(cache)
    reproduce(rep)
    months = load()
    with (HERE / "seasons.csv").open(encoding="utf-8") as f:
        ref = {r["month"]: r for r in csv.DictReader(f)}
    names = list(GA)
    rows, pool, carried = [], [], None
    for i, m in enumerate(names):
        keys = month_keys(m)
        require(all(k in rep for k in keys), f"generation or demand hours missing in {m}")
        da, oemp, _ = months[m]
        gas, total, net, quality = np.array([rep[k] for k in keys]).T
        f = factors(oemp, gas, total, net)
        pool.append((m, da, gas, f, quality, oemp, total, net, []))
        actual, signal = oemp + GA[m][1], da + GA_PLAN

        def cost_net(e):
            return -(actual @ (e - BASE) + 1000 * rate_for(m) * (max(e) - BASE))

        cases = {"energy": planned(da, "roll")[0]}
        require(abs(oemp @ (BASE - cases["energy"]) - float(ref[m]["roll_saved"])) < 0.01, f"seasons.csv roll {m}")
        for c in CAPS:
            cases[f"cap{c}"] = planned(signal, "roll", replace(PLANT, import_cap=c / 1000))[0]
            require(abs(cost_net(cases[f"cap{c}"]) - float(ref[m][f"cap{c}_net"])) < 0.01, f"seasons.csv cap{c} {m}")
        if carried:
            cases["carried"] = planned(signal, "roll", replace(PLANT, import_cap=carried))[0]
            require(abs(cost_net(cases["carried"]) - float(ref[m]["carried_net"])) < 0.01, f"seasons.csv carried {m}")
        if i + 1 < len(names):
            carried = max(peak_plan(signal, rate_for(names[i + 1]))[0])
        pool[-1][8].append(cases)
        for case, e in cases.items():
            for conv in CONVENTIONS:
                r = compare(f[conv], e)
                require(r["flat_t"] > 0 and abs(r["diff_t"] - r["extra_use_t"] - r["timing_t"]) < 1e-9, "split")
                rows.append(dict(month=m, case=case, convention=conv, **r, diff_pct=100 * r["diff_t"] / r["flat_t"]))
        print(m, "done", file=sys.stderr)

    print("# Copyright © 2004-2026 Independent Electricity System Operator, all rights reserved.")
    print("# This information is subject to the Terms of Use set out in the IESO’s website (www.ieso.ca)")
    print("# Monthly model results derived from IESO data. Tonnes CO2e. Flat = 0.4 MW with no storage.")
    fields = ["month", "case", "convention", "flat_mwh", "shifted_mwh", "flat_t", "shifted_t", "diff_t",
              "diff_pct", "extra_use_t", "timing_t"]
    w = csv.DictWriter(sys.stdout, fields, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: f"{r[k]:.4f}" if isinstance(r[k], float) else r[k] for k in fields})
    summary(rows, pool)


def summary(rows, pool):
    out = sys.stderr
    seasons = {"DJF": (12, 1, 2), "MAM": (3, 4, 5), "JJA": (6, 7, 8), "SON": (9, 10, 11)}

    def agg(case, conv, keep=lambda m: True):
        x = [r for r in rows if r["case"] == case and r["convention"] == conv and keep(r["month"])]
        s = {k: sum(r[k] for r in x) for k in ("flat_mwh", "shifted_mwh", "flat_t", "shifted_t", "diff_t",
                                                "extra_use_t", "timing_t")}
        return s | dict(pct=100 * s["diff_t"] / s["flat_t"], up=sum(r["diff_t"] > 0 for r in x), n=len(x))

    cases = ["energy", *[f"cap{c}" for c in CAPS], "carried"]
    print("\nTOTALS case convention flat_MWh shifted_MWh flat_t shifted_t diff_t diff_% use_t timing_t months_up", file=out)
    for case in cases:
        for conv in CONVENTIONS:
            a = agg(case, conv)
            print(f"{case:8} {conv:10} {a['flat_mwh']:9.1f} {a['shifted_mwh']:9.1f} {a['flat_t']:8.2f} "
                  f"{a['shifted_t']:8.2f} {a['diff_t']:+7.2f} {a['pct']:+6.2f} {a['extra_use_t']:+6.2f} "
                  f"{a['timing_t']:+7.2f} {a['up']}/{a['n']}", file=out)
    print("\nBY SEASON diff_t (diff_%, months up/n)", file=out)
    for case in ("energy", "cap500", "cap600", "carried"):
        for conv in CONVENTIONS:
            cells = []
            for s, ms in seasons.items():
                a = agg(case, conv, lambda m: int(m[5:]) in ms)
                cells.append(f"{s} {a['diff_t']:+.2f} ({a['pct']:+.2f}%, {a['up']}/{a['n']}, timing {a['timing_t']:+.2f})")
            print(f"{case:8} {conv:10}", "; ".join(cells), file=out)
    print("\nMONTHLY energy case", file=out)
    for m, *_ in pool:
        cells = [agg("energy", c, lambda x: x == m) for c in ("average", "margin500", "netload")]
        a = cells[0]
        print(m, f"{a['flat_mwh']:.1f} {a['shifted_mwh']:.1f}",
              " | ".join(f"{c['flat_t']:.2f} {c['shifted_t']:.2f} {c['diff_t']:+.2f} {c['pct']:+.2f} "
                         f"{c['extra_use_t']:+.2f} {c['timing_t']:+.2f}" for c in cells), file=out)
    signs = {m: [np.sign(agg("energy", c, lambda x: x == m)["diff_t"]) for c in CONVENTIONS] for m, *_ in pool}
    for i, c in enumerate(CONVENTIONS[1:], 1):
        print(f"same sign as average: {c} {sum(s[0] == s[i] for s in signs.values())}/18", file=out)

    print("\nCORRELATION of day-ahead price with hourly factor: pooled / within-day", file=out)
    for s, ms in [*seasons.items(), ("all", tuple(range(1, 13)))]:
        part = [p for p in pool if int(p[0][5:]) in ms]
        da = np.concatenate([p[1] for p in part])
        within = lambda v: (v.reshape(-1, 24) - v.reshape(-1, 24).mean(axis=1, keepdims=True)).ravel()
        cells = []
        for conv in CONVENTIONS:
            v = np.concatenate([p[3][conv] for p in part])
            if np.ptp(v) == 0:
                cells.append(f"{conv} constant")
                continue
            cells.append(f"{conv} {np.corrcoef(da, v)[0, 1]:+.2f}/{np.corrcoef(within(da), within(v))[0, 1]:+.2f}")
        print(s, ", ".join(cells), file=out)
    # Net-load estimate fitted once on all 18 months instead of month by month.
    oemp, gas, total, net = [np.concatenate([p[i] for p in pool]) for i in (5, 2, 6, 7)]
    once = net_rate(oemp, gas, net) * EF / 400
    print("\nNET-LOAD SLOPE fitted once over 18 months: case diff_t diff_% months_up", file=out)
    for case in ("energy", "cap500", "cap600", "carried"):
        pos, flat, diff = 0, 0.0, []
        for p in pool:
            n = len(p[1])
            if case in p[8][0]:
                r = compare(once[pos:pos + n], p[8][0][case])
                flat += r["flat_t"]
                diff.append(r["diff_t"])
            pos += n
        print(f"  {case:8} {sum(diff):+.2f} {100 * sum(diff) / flat:+.2f} {sum(d > 0 for d in diff)}/{len(diff)}", file=out)

    q = np.concatenate([p[4] for p in pool])
    print(f"\nGas MWh/h min {gas.min():.0f} p10 {np.percentile(gas, 10):.0f} median {np.median(gas):.0f} "
          f"p90 {np.percentile(gas, 90):.0f} max {gas.max():.0f}; negative quality code in {int((q < 0).sum())} "
          f"of {len(q)} hours", file=out)
    for t in THRESHOLDS:
        print(f"share of hours with gas > {t}: {100 * (gas > t).mean():.1f}%; by season",
              " ".join(f"{s} {100 * np.mean(np.concatenate([p[2] for p in pool if int(p[0][5:]) in ms]) > t):.1f}%"
                       for s, ms in seasons.items()), file=out)


if __name__ == "__main__":
    require(len(sys.argv) == 2, "usage: emissions.py CACHE_DIR > emissions.csv")
    main(Path(sys.argv[1]))
