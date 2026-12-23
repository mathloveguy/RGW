"""Compare processed WPuQ pump traces to the 09:28 IEEE threshold. See OCHRE_COINCIDENCE.md."""

import argparse
import csv
import sys
from datetime import date, datetime, timedelta
from itertools import combinations
from pathlib import Path
from zoneinfo import ZoneInfo

import h5py
import numpy as np

YEAR = 2020
START = 1577836800  # 2020-01-01 00:00 UTC
DAYS = 366
TICKS = START + 60 * np.arange(DAYS * 1440)


def read(path):
    columns = []
    with h5py.File(path, "r") as f:
        for group in ("NO_PV", "WITH_PV"):
            for home in sorted(f[group]):
                building = f[group][home]
                if "HEATPUMP" not in building:
                    continue
                table = building["HEATPUMP/table"]
                values = table.fields(["index", "P_TOT"])[:]
                if not np.array_equal(values["index"], TICKS):
                    raise ValueError(f"Unexpected minute grid for {home}")
                columns.append(values["P_TOT"])
    if len(columns) != 36:
        raise ValueError("unexpected panel size")
    return np.column_stack(columns)


def minute(day, zone):
    local = datetime(YEAR, 1, 1, 9, 28, tzinfo=ZoneInfo(zone)) + timedelta(days=day)
    stamp = int(local.timestamp())
    idx, offset = divmod(stamp - START, 60)
    if offset or not 0 <= idx < len(TICKS) or TICKS[idx] != stamp:
        raise ValueError("invalid time")
    return idx


def classify(data):
    """Ceil for safety and floor for a witness. A missing value may be anywhere in [0, 1000]."""
    valid = np.isfinite(data)
    clipped = np.where(valid, np.clip(data, 0, 1000), 0)
    upper = np.where(valid, np.ceil(clipped * 1000), 1000000).astype(np.int64)
    safe = upper.sum(axis=1) <= 14825000
    full = (clipped >= 1000).sum(axis=1)
    witness = (full >= 14) & ((clipped >= 830).sum(axis=1) >= 15)
    if np.any(safe & witness):
        raise ValueError("contradictory bounds")
    return valid.sum(axis=1), full, safe, witness


def summarize(data, label):
    seen, full, safe, witness = classify(data)
    return [label, data.shape[1], len(data), int(seen.min()), int(seen.max()),
            int((seen == data.shape[1]).sum()), int(full.max()), int(safe.sum()),
            int(witness.sum()), int((~(safe | witness)).sum())]


def same_placement(data):
    """Count date pairs and triples that can use the exact same 14 + 1 witness."""
    hits = data[classify(data)[3]]
    counts = []
    for size in (2, 3):
        n = 0
        for indices in combinations(range(len(hits)), size):
            smallest = hits[list(indices)].min(axis=0)
            n += int((smallest >= 1000).sum() >= 14 and (smallest >= 830).sum() >= 15)
        counts.append(n)
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hdf5", type=Path)
    args = parser.parse_args()
    values = read(args.hdf5)
    print("Finite minutes per channel", np.isfinite(values).sum(axis=0).tolist(), file=sys.stderr)
    print("Negative entries", int((values < 0).sum()), file=sys.stderr)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["sample", "pumps", "minutes", "min_present", "max_present", "complete_rows",
                     "max_at_least_1kw", "safe_any_placement", "witness_possible", "unresolved"])
    writer.writerow(summarize(values, "all_minutes_as_stress_inputs"))
    months = np.array([(date(YEAR, 1, 1) + timedelta(days=d)).month for d in range(DAYS)])
    for zone in ("Europe/Berlin", "UTC"):
        observed = values[[minute(day, zone) for day in range(DAYS)]]
        print(zone, "same placement pairs and triples", same_placement(observed), file=sys.stderr)
        writer.writerow(summarize(observed, zone))
        for month in range(1, 13):
            writer.writerow(summarize(observed[months == month], f"{zone}-{month:02d}"))


if __name__ == "__main__":
    main()
