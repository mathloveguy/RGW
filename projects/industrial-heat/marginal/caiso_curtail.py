"""Score plant E's CAISO schedules with measured factors that count curtailment.

Fossil-only CEMS factors cannot see renewable output that is curtailed. In an
interval when CAISO curtails wind or solar for system-wide oversupply, an
extra MWh of load absorbs output that would otherwise be lost, so its marginal
emissions are taken as zero. CAISO's 2025 production and curtailments
workbook lists every 5-minute interval with curtailment, with the reason
"System" or "Local". Times are Pacific prevailing, hour ending, and are moved
to Pacific Standard Time, the clock of California's CEMS data and of Cambium
CAISO. For each season (May-September, October-April) or month and hour of
day, the share of intervals with System curtailment p gives a factor
(1 - p) times the CEMS factor. Counting Local curtailment as well bounds the
effect, since extra load away from a constrained area does not relieve it.

The workbook named for June-December 2025 covers the whole year and repeats
the January-May records of the earlier 2025 workbook exactly; only it is read.
Plant E is dispatched on Cambium's 2025 CAISO prices, as in cems_mef.py.
With --prices (caiso_prices.py) it is also dispatched on CAISO's observed
2025 day-ahead prices at each trading hub. Prices and curtailment then share
dates, so the curtailment share of each actual hour is used as well as the
binned share, and Cambium's SRMER is rotated to 2025's weekdays. With --rtpd
(the price cache of caiso_rtpd.py) a stricter variant counts a 5-minute
interval of system curtailment as zero-emission only if the 15-minute market
price at the hub was at or below $0.

Run from the repository root:
    python3 projects/industrial-heat/marginal/caiso_curtail.py --cache DIR/cambium \
        --campd DIR/emissions-hourly-2025-ca.csv \
        --curtail DIR/production-and-curtailments-data-june-december-2025.xlsx \
        --prices DIR/caiso_hubs_2025.csv
"""
import argparse
import re
import sys
import zipfile
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from xml.etree import ElementTree as ET
from zoneinfo import ZoneInfo

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from storage import dispatch, replace  # noqa: E402
from cambium_test import plants  # noqa: E402
from fetch_cambium import load  # noqa: E402
from observed_mef import hourly, marginal_table  # noqa: E402
from cems_mef import level_table, read_campd  # noqa: E402
from observed_dispatch import prices as hub_prices  # noqa: E402
from tariff import weekdays  # noqa: E402

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
PT, PST = ZoneInfo("America/Los_Angeles"), timezone(timedelta(hours=-8))
START = datetime(2025, 1, 1, tzinfo=PST)


def rows(path, prefix):
    """Yield each data row of the first sheet whose name starts with prefix, keyed by header."""
    z = zipfile.ZipFile(path)
    rels = {r.get("Id"): r.get("Target")
            for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    strings = ["".join(t.text or "" for t in si.iter(NS + "t"))
               for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(NS + "si")]
    sheet = next(s for s in ET.fromstring(z.read("xl/workbook.xml")).iter(NS + "sheet")
                 if s.get("name").startswith(prefix))
    target = rels[sheet.get(REL)].lstrip("/")
    header = None
    for _, el in ET.iterparse(z.open(target if target.startswith("xl/") else "xl/" + target)):
        if el.tag != NS + "row":
            continue
        cells = {}
        for c in el.iter(NS + "c"):          # blank cells are omitted, so key by column
            v = c.find(NS + "v")
            x = None if v is None else v.text
            if c.get("t") == "s" and x is not None:
                x = strings[int(x)]
            cells[re.match(r"[A-Z]+", c.get("r")).group(0)] = x
        el.clear()
        if header is None:
            header = cells
            continue
        r = {header[k]: v for k, v in cells.items() if k in header}
        if r.get("Date") is not None:
            yield r


def curtailment(path):
    """Yield (date, hour ending, interval, wind MW, solar MW, reason) from the workbook."""
    for r in rows(path, "Curtailment"):
        yield (date(1899, 12, 30) + timedelta(days=int(float(r["Date"]))), int(float(r["Hour"])),
               int(float(r["Interval"])), float(r.get("Wind Curtailment") or 0),
               float(r.get("Solar Curtailment") or 0), (r.get("Reason") or "").strip())


def pst_hour(d, he, k):
    """PST hour index in 2025 and minute of a workbook interval (Pacific prevailing time)."""
    local = datetime(d.year, d.month, d.day) + timedelta(hours=he - 1, minutes=5 * (k - 1))
    t = local.replace(tzinfo=PT).astimezone(PST)
    return int((t - START).total_seconds() // 3600), t


def production(path):
    """Hourly (PST) mean CAISO load and net load in MW from the Production sheet."""
    acc = {"Load": defaultdict(list), "Net Load": defaultdict(list)}
    for r in rows(path, "Production"):
        d = date(1899, 12, 30) + timedelta(days=int(float(r["Date"])))
        i, _ = pst_hour(d, int(float(r["Hour"])), int(float(r["Interval"])))
        if 0 <= i < 8760:
            for key in acc:
                acc[key][i].append(float(r[key]))
    return {key: np.array([np.mean(v[i]) if v[i] else np.nan for i in range(8760)])
            for key, v in acc.items()}


def shares(path, rt=None, hub=None, minimum=0.0, scale=None, remap=False):
    """Share of 5-minute intervals in each 2025 PST hour with System, or any, curtailment.

    With remap, records of another year are moved to standard time with that
    year's daylight-saving dates, then placed on the same month, day and hour of
    2025 (29 February is dropped), to score 2025's schedules against that year's
    curtailment pattern.

    With rt (15-minute prices keyed by (hub, UTC start)), also the share with
    System curtailment in an interval priced at or below $0 at hub ("strict").
    System intervals count only when at least minimum MW was curtailed. With
    scale (MW of added load from many plants together), a System interval
    counts for min(1, curtailed MW / scale) instead of 1.
    """
    seen = {"System": defaultdict(dict), "any": defaultdict(dict), "strict": defaultdict(dict)}

    def mark(kind, i, slot, w=1.0):
        seen[kind][i][slot] = max(w, seen[kind][i].get(slot, 0.0))

    energy, keys = 0.0, set()
    for d, he, k, wind, solar, reason in curtailment(path):
        assert (d, he, k, reason) not in keys, "repeated interval"
        keys.add((d, he, k, reason))
        if wind + solar <= 0:
            continue
        i, t = pst_hour(d, he, k)
        if remap:
            if (t.month, t.day) == (2, 29):
                continue
            t = t.replace(year=2025)
            i = int((t - START).total_seconds() // 3600)
        if 0 <= i < 8760:
            energy += (wind + solar) / 12
            mark("any", i, t.minute // 5)
            if reason == "System" and wind + solar >= minimum:
                w = 1.0 if scale is None else min(1.0, (wind + solar) / scale)
                mark("System", i, t.minute // 5, w)
                if rt is not None:
                    utc = t.astimezone(timezone.utc).replace(tzinfo=None)
                    if rt.get((hub, utc - timedelta(minutes=utc.minute % 15)), 1.0) <= 0:
                        mark("strict", i, t.minute // 5, w)
    return {k: np.array([sum(s[i].values()) / 12 for i in range(8760)]) for k, s in seen.items()}, energy


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--campd", nargs="+", required=True)
    ap.add_argument("--curtail", required=True)
    ap.add_argument("--prices", help="observed hub prices from caiso_prices.py")
    ap.add_argument("--rtpd", help="15-minute price cache from caiso_rtpd.py")
    ap.add_argument("--minimum", type=float, default=0.0,
                    help="count System curtailment only in intervals of at least this many MW")
    ap.add_argument("--scale", type=float,
                    help="weight System curtailment by min(1, MW / scale), for this many MW of added load")
    ap.add_argument("--remap", action="store_true",
                    help="place another year's curtailment records on 2025's calendar (binned shares only)")
    a = ap.parse_args()
    assert not (a.remap and (a.prices or a.rtpd)), "actual-hour variants need 2025 records"
    share, energy = shares(a.curtail, minimum=a.minimum, scale=a.scale, remap=a.remap)
    month = np.array([(START + timedelta(hours=i)).month for i in range(8760)])
    hod = np.arange(8760) % 24
    warm = (month >= 5) & (month <= 9)

    def binned(x, keys):
        out = np.zeros(8760)
        for kv in np.unique(keys):
            for h in range(24):
                m = (keys == kv) & (hod == h)
                out[m] = x[m].mean()
        return out

    print(f"curtailed {energy / 1e6:.3f} TWh in {'the workbook, placed on ' if a.remap else ''}2025; hours with System curtailment "
          f"{int((share['System'] > 0).sum())}, with any {int((share['any'] > 0).sum())}")
    spring = (month >= 3) & (month <= 5)
    print("March-May share of intervals with System curtailment, hours 0-23 PST: "
          + " ".join(f"{share['System'][spring & (hod == h)].mean():.2f}" for h in range(24)))
    tot, n_units, _ = read_campd(a.campd, {})
    series = {t + timedelta(hours=1): (v[0], None, v[1]) for t, v in tot.items()}
    cems, levels = hourly(marginal_table(series, 0, 0)), hourly(level_table(tot))
    rates = {"Cambium SRMER": np.array(load(a.cache, "CAISO", 2025, "srmer_co2e")),
             "CEMS changes": cems, "CEMS levels": levels}
    for key in ("System", "any"):
        for label, keys in (("seasons", warm), ("months", month)):
            p = binned(share[key], keys)
            rates[f"CEMS changes, {key} curtailment as zero, {label}"] = cems * (1 - p)
            rates[f"CEMS levels, {key} curtailment as zero, {label}"] = levels * (1 - p)
    if a.rtpd:
        from caiso_rtpd import fetch
        rt = fetch(a.rtpd)
        for hub in ("TH_NP15_GEN-APND", "TH_SP15_GEN-APND"):
            strict = shares(a.curtail, rt, hub, minimum=a.minimum, scale=a.scale)[0]["strict"]
            print(f"System curtailment priced at or below $0 at {hub}: "
                  f"{strict.sum():.0f} of {share['System'].sum():.0f} hour-equivalents")
            name = hub.split("_")[1]
            rates[f"CEMS changes, System curtailment at or below $0 at {name} as zero, seasons"] = \
                cems * (1 - binned(strict, warm))
            rates[f"CEMS changes, System curtailment at or below $0 at {name} as zero, actual hour"] = \
                cems * (1 - strict)
    runs = [("Cambium 2025 prices", np.array(load(a.cache, "CAISO", 2025, "energy_cost_enduse")))]
    if a.prices:
        for hub in ("TH_NP15_GEN-APND", "TH_SP15_GEN-APND"):
            runs.append((f"observed {hub} day-ahead prices", hub_prices(a.prices, hub, 2025, 0)))
        for key in ("System", "any"):
            rates[f"CEMS changes, {key} curtailment as zero, actual hour"] = cems * (1 - share[key])
            rates[f"CEMS levels, {key} curtailment as zero, actual hour"] = levels * (1 - share[key])
    base = plants(2025, 5.0)["E"]
    for label, price in runs:
        run_rates = dict(rates)
        if not label.startswith("Cambium"):
            run_rates["Cambium SRMER"] = weekdays(rates["Cambium SRMER"])
        off = dispatch(replace(base, store=0.0), price, run_rates)
        on = dispatch(base, price, run_rates)
        e = off["model"].blocks["e"]
        added = np.clip(on["x"][e] - off["x"][e], 0, None)
        day = added.reshape(-1, 24).sum(0)
        in_sys = (added * (share["System"] > 0)).sum() / added.sum() * 100
        print(f"{label}: {n_units} California units; extra electricity "
              f"{(on['x'][e].sum() / off['x'][e].sum() - 1) * 100:+.2f}%; added load in hours "
              f"7-15 PST {day[7:16].sum() / day.sum() * 100:.0f}%, in hours with System curtailment "
              f"{in_sys:.0f}%; cost saved {(1 - on['cost'] / off['cost']) * 100:.1f}%")
        for k in rates:
            if "actual hour" in k and label.startswith("Cambium"):
                continue
            ref = sum(off["ranges"][k]) / 2
            lo, hi = on["ranges"][k]
            print(f"  {k}: {(lo - ref) / ref * 100:+.2f}% to {(hi - ref) / ref * 100:+.2f}%")

if __name__ == "__main__":
    main()
