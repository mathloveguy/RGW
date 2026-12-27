"""Reduce NOAA LCDv2 station files to hourly wet-bulb counts. See README.md."""
import argparse
import csv
import hashlib
import io
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from urllib.request import urlopen

BASE = "https://www.ncei.noaa.gov/oa/local-climatological-data/v2/access"
ALPENA, INDY = "USW00094849", "USW00093819"
SOURCES = {
    (2022, ALPENA): "7f8e95643ebb8da0aed2b472d431d9c0a47daed92d22cf3ce60de19c4e3d251a",
    (2023, ALPENA): "135506536f018219d2d3f47ffdc9d9560265f77e66fa67271fd6db1cde1298b3",
    (2024, ALPENA): "f78dcd8afe8a66103e6c2accae48013226b365a6d0fdc5ee966f4d3aaeb321b9",
    (2025, ALPENA): "318a0bfe071bb94d26aee21582f7cd9b2ca47130931e23b8b834618321c3f353",
    (2022, INDY): "379065bfa1231ac9fbfe0560f4a3c667f8990ade9558a095f1420556040266ab",
}
DUTY = 7446
TEMP = re.compile(r"-?[0-9]+\.[0-9]")


def source(year, station, directory):
    filename = f"LCD_{station}_{year}.csv"
    if directory:
        raw = (directory / filename).read_bytes()
    else:
        with urlopen(f"{BASE}/{year}/{filename}", timeout=120) as stream:
            raw = stream.read()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != SOURCES[year, station]:
        raise ValueError(f"Source changed, review before updating {filename} ({digest})")
    return io.StringIO(raw.decode("utf-8-sig"))


def histogram(year, station, stream):
    hours = defaultdict(set)
    rows = flags = 0
    for row in csv.DictReader(stream):
        if row["REPORT_TYPE"] != "FM-15":
            continue
        when = datetime.fromisoformat(row["DATE"])
        if row["STATION"] != station or when.year != year or when.tzinfo:
            raise ValueError(row["DATE"])
        rows += 1
        values = hours[when.replace(minute=0, second=0, microsecond=0)]
        wet = row["HourlyWetBulbTemperature"]
        if not wet:
            continue
        if not TEMP.fullmatch(wet):
            flags += 1
            continue
        dew, dry = row["HourlyDewPointTemperature"], row["HourlyDryBulbTemperature"]
        if not (TEMP.fullmatch(dew) and TEMP.fullmatch(dry)
                and float(dew) <= float(wet) <= float(dry)):
            raise ValueError(f"Inspect {when}: {dew}, {wet}, {dry}")
        values.add(float(wet))

    calendar = (datetime(year+1, 1, 1) - datetime(year, 1, 1)).days * 24
    blank = sum(not values for values in hours.values())
    conflict = sum(len(values) > 1 for values in hours.values())
    wet = sorted(next(iter(values)) for values in hours.values() if len(values) == 1)
    if len(wet) + blank + conflict != len(hours):
        raise ValueError("Inconsistent coverage")
    missing = calendar-len(wet)
    cool = sum(v <= 10.8 for v in wet)
    low = wet[DUTY-missing-1] if missing < DUTY else "unknown"
    high = wet[DUTY-1] if len(wet) >= DUTY else "unknown"
    print(year, station, "absent", calendar-len(hours), "extra rows", rows-len(hours),
          "flagged values", flags, "no usable value", blank, "conflict", conflict,
          "retained", len(wet), "missing", missing, "at or below 10.8 C", cool,
          "minimum warmer hours", max(0, DUTY-cool-missing),
          "at or below 17.74 C", sum(v <= 17.74 for v in wet),
          "7446th coolest bounds C", low, high, "observed max C", wet[-1])
    return Counter(wet)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, help="Use local station CSVs instead of NOAA")
    args = parser.parse_args()
    output = []
    for y, s in SOURCES:
        counts = histogram(y, s, source(y, s, args.raw))
        output.extend((y, s, f"{t:.1f}", n) for t, n in sorted(counts.items()))
    with Path(__file__).with_name("wet_bulb.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["year", "station", "wet_C", "hours"])
        writer.writerows(output)
