"""Contiguous outage lower bounds and operating histograms. See CALENDAR.md."""
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from itertools import accumulate, combinations
import argparse
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOUR = timedelta(hours=1)
RUN = 7446
SCENARIOS = {"one": (1, 1), "two": (2, 1), "three": (3, 1), "weekly": (3, 168)}
LABELS = [*SCENARIOS, *("fixed_"+name for name in SCENARIOS)]


def observations(year, station, directory):
    """Calendar indexed in local standard hours, preserving gaps."""
    import weather
    origin = datetime(year, 1, 1)
    data = defaultdict(set)
    for row in csv.DictReader(weather.source(year, station, directory)):
        wet = row["HourlyWetBulbTemperature"]
        if row["REPORT_TYPE"] == "FM-15" and weather.TEMP.fullmatch(wet):
            h = (datetime.fromisoformat(row["DATE"]) - origin) // HOUR
            data[h].add(float(wet))
    n = (datetime(year+1, 1, 1) - origin) // HOUR
    values = [next(iter(data[h])) if len(data[h]) == 1 else None for h in range(n)]
    with (HERE / "wet_bulb.csv").open() as f:
        counts = {float(r["wet_C"]): int(r["hours"]) for r in csv.DictReader(f)
                  if int(r["year"]) == year and r["station"] == station}
    assert Counter(v for v in values if v is not None) == counts
    return values


def minimum_span(hours, count, minimum):
    """Lower bound for covering the mandatory hours with at most count stops."""
    if not hours:
        return 0, []
    gaps = [(p+1, q) for p, q in zip(hours, hours[1:]) if q-p-1 >= minimum]
    if minimum == 1:  # Only the longest gaps can improve this bound.
        gaps = sorted(gaps, key=lambda x: x[0]-x[1])[:count-1]
    options = []
    for k in range(count):
        for cuts in combinations(sorted(gaps), k):
            spans = list(zip([hours[0]]+[q for _, q in cuts], [p for p, _ in cuts]+[hours[-1]+1]))
            options.append((sum(max(b-a, minimum) for a, b in spans), spans))
    return min(options)


def minimum_stops(values, ceiling, fill_gaps):
    """Fewest outages with no duration restrictions. Return None if impossible."""
    hours = [i for i, v in enumerate(values) if (fill_gaps if v is None else v > ceiling)]
    if not hours:
        return 0
    required = hours[-1]+1-hours[0]
    gaps = sorted((q-p-1 for p, q in zip(hours, hours[1:]) if q-p > 1), reverse=True)
    for count, gap in enumerate([0]+gaps, start=1):
        required -= gap
        if required <= len(values)-RUN:
            return count
    return None


def optimize(values, count, minimum):
    off = len(values)-RUN
    # Filling missing observations at the annual maximum makes all schedules tie.
    holes = [i for i, v in enumerate(values) if v is None]
    assert minimum_span(holes, count, 1)[0] > off
    # The best observed peak t is certified by failure to cover every value >= t.
    observed = [(i, v) for i, v in enumerate(values) if v is not None]
    spans = []
    for t in sorted({v for _, v in observed}, reverse=True):
        bound, candidate = minimum_span([i for i, v in observed if v >= t], count, minimum)
        if bound > off:
            break
        spans = candidate
    assert len(spans) == count
    # A witness for these inputs only. Increase the shortest stop first. Each
    # stop can slide over its assigned span. Prefer covering the most excess heat.
    lengths = [max(minimum, b-a) for a, b in spans]
    for _ in range(off-sum(lengths)):
        lengths[lengths.index(min(lengths))] += 1
    burden = list(accumulate((max(0, round(100*v)-1774) if v is not None else 0
                              for v in values), initial=0))
    result = []
    for (a, b), length in zip(spans, lengths):
        earliest = result[-1][1]+minimum if result else 0
        starts = range(max(earliest, b-length), min(a, len(values)-length)+1)
        start = max(starts, key=lambda i: burden[i+length]-burden[i])
        result.append((start, start+length))
    return result, t, bound


def transfer(stops, year):
    """Repeat 2022 local start dates, adding the leap day to the longest outage."""
    longest = max(range(len(stops)), key=lambda i: stops[i][1]-stops[i][0])
    result = []
    for i, (a, b) in enumerate(stops):
        start = (datetime(2022, 1, 1)+a*HOUR).replace(year=year)
        offset = (start-datetime(year, 1, 1)) // HOUR
        result.append((offset, offset+b-a+(24 if year == 2024 and i == longest else 0)))
    return result


def summarize(year, station, values, label, stops, minimum, optimum=None, certificate=None):
    assert all(0 <= a < b <= len(values) and b-a >= minimum for a, b in stops)
    assert all(c-b >= minimum for (_, b), (c, _) in zip(stops, stops[1:]))
    active = Counter(v for i, v in enumerate(values) if not any(a <= i < b for a, b in stops))
    assert sum(active.values()) == RUN
    missing = active.pop(None, 0)
    if optimum is not None:
        assert max(active) == optimum and certificate > len(values)-RUN
    origin = datetime(year, 1, 1)
    dates = " ".join(f"{origin+a*HOUR:%m-%d %H} to {origin+b*HOUR:%m-%d %H}" for a, b in stops)
    print(station, year, label, dates, f"peak {max(active):.1f} gaps {missing} bound {certificate}")
    return active, missing


def main(directory):
    import weather
    assert RUN == weather.DUTY
    plans = {}
    output = []
    for year, station in weather.SOURCES:
        if year == 2025:
            continue
        values = observations(year, station, directory)
        known = sorted(v for v in values if v is not None)
        for limit in (17.74, known[RUN-1]):
            print(station, year, limit, "minimum outages, gaps cool / hot",
                  minimum_stops(values, limit, False), minimum_stops(values, limit, True))
        if year == 2023:
            print("Alpena 2023, 16th hottest observation", known[-16])
        group = {}
        for name, (count, minimum) in SCENARIOS.items():
            stops, peak, bound = optimize(values, count, minimum)
            group[name] = summarize(year, station, values, name, stops, minimum, peak, bound)
            if year == 2022:
                plans[station, name] = stops
            else:
                fixed = transfer(plans[station, name], year)
                group["fixed_"+name] = summarize(year, station, values, "fixed_"+name, fixed, minimum)
        for t in sorted(set(known)):
            for kind in (["observed", "gap"] if t == known[-1] else ["observed"]):
                row = []
                for label in LABELS:
                    if label not in group:
                        row.append("")
                    else:
                        counts, missing = group[label]
                        row.append(missing if kind == "gap" else counts[t])
                if any(row):
                    output.append([year, station, f"{t:.1f}", kind, *row])
    with (HERE / "shutdown.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["year", "station", "wet_C", "kind", *LABELS])
        writer.writerows(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, help="Use local files instead of NOAA")
    main(parser.parse_args().raw)
