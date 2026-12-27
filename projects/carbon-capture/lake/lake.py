"""Seasonal Alpena observations, Buffalo intake controls and lake-loop parity."""
import argparse
from calendar import monthrange
import csv
import gzip
import re
from datetime import datetime, timedelta
from pathlib import Path
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
NDBC = "https://www.ndbc.noaa.gov/data/historical/stdmet/"
NWS = "https://www.weather.gov/buf/LakeErie"
YEARS = (2022, 2023, 2024)
HOUR = timedelta(hours=1)


def read(directory, url, filename):
    if directory:
        return (directory / filename).read_bytes()
    with urlopen(url, timeout=60) as stream:
        return stream.read()


def buffalo(directory):
    """Daily plant readings in whole degrees F, converted without rounding."""
    annual = {year: [] for year in YEARS}
    for month in range(1, 13):
        name = datetime(2023, month, 1).strftime("%B")
        page = read(directory, NWS+name, name+".html").decode(errors="replace")
        for row in re.findall(r"<tr[^>]*>(.*?)</tr>", page, re.I | re.S):
            fields = re.sub(r"<.*?>", " ", row).split()
            if not fields or fields[0] not in {"2022", "2023", "2024"}:
                continue
            year = int(fields[0])
            days = monthrange(year, month)[1]
            assert len(fields) == days+1
            annual[year].extend((int(v)-32)*5/9 for v in fields[1:])
    for year, values in annual.items():
        assert len(values) == 365+(year == 2024)
        yield summary("Buffalo", year, "days", "year", len(values), values)


def alpena(directory, station, year):
    """One maximum per observed local standard hour. Keep the matching clock."""
    file = f"{station}h{year}.txt.gz"
    rows = gzip.decompress(read(directory, NDBC+file, file)).decode().splitlines()
    assert rows[0].split()[14] == "WTMP" and rows[1].split()[14] == "degC"
    start, end = datetime(year, 6, 1), datetime(year, 10, 1)
    by_hour = {}
    for row in rows[2:]:
        fields = row.split()
        hour = datetime(*map(int, fields[:4]))-5*HOUR
        value = float(fields[14])
        if start <= hour < end and value != 999:
            assert -1 < value < 40
            by_hour[hour] = max(by_hour.get(hour, value), value)
    yield summary(station, year, "hours", "Jun-Sep", (end-start)//HOUR, by_hour.values())
    # Fixed weekly 2022 dates in weather/CALENDAR.md, with 24 extra hours in 2024.
    offsets = [(5, 31, 10), (6, 25+(year == 2024), 14), (7, 19, 8),
               (8, 7, 13), (8, 24, 7), (9, 3, 16)]
    dates = [datetime(year, *x) for x in offsets]
    stops = list(zip(dates[::2], dates[1::2]))
    year_hours = (datetime(year+1, 1, 1)-datetime(year, 1, 1))//HOUR
    assert year_hours-sum((b-a)//HOUR for a, b in stops) == 7446
    active = [v for h, v in by_hour.items() if not any(a <= h < b for a, b in stops)]
    possible = (end-start)//HOUR-sum((b-max(a, start))//HOUR for a, b in stops)
    yield summary(station, year, "hours", "Jun-Sep_fixed_weekly", possible, active)


def summary(site, year, unit, period, possible, values):
    return [site, year, unit, period, possible, len(values), round(max(values), 3),
            *(sum(v > t for v in values) for t in (12.6, 15.6, 19, 22, 25))]


def parity():
    flow = 1_181_467*.95/8760
    annual = flow*7446
    power = .06728
    own = (.0884+(11089624+3548680*1.25+5323019)/671212000)/annual
    # Leave the process circulation pump and valves on both sides of the comparison.
    credit = ((674328+581474)/annual+(690+120)*power/flow)*180/(632*1.055056)
    water = 50/(4.18*8)
    pump = water*9.80665/.80
    print("m3/s, m3/day, annual m3, kW/m, USD/t/m", water, water*86400, water*3600*7446,
          pump, pump*power/flow)
    surface = 50000*150*own
    print("tower credit, exchanger USD/t at 1 K, total head limit at 3 K (m)",
          credit, surface, (credit-surface/3)*flow/(pump*power))
    for head in (10, 30.48):
        margin = credit-pump*head*power/flow
        print("head m, pump USD/t, minimum K, residual USD/t and USD at 3 K, USD at 11.6 K",
              head, credit-margin, surface/margin, margin-surface/3,
              (margin-surface/3)/own, (margin-surface/11.6)/own)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, help="Read local copies of the NOAA files")
    parser.add_argument("--fetch", action="store_true", help="Refresh the table online")
    args = parser.parse_args()
    parity()
    if args.raw or args.fetch:
        rows = list(buffalo(args.raw))
        for year in YEARS:
            for station in ("45162", "lpnm4"):
                rows.extend(alpena(args.raw, station, year))
        with (HERE/"temperatures.csv").open("w", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(["station", "year", "unit", "window", "possible", "observed",
                             "peak_C", "gt12.6", "gt15.6", "gt19", "gt22", "gt25"])
            writer.writerows(rows)
