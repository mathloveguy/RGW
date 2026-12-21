"""Compare validation on unseen samples and on unseen wells. Python 3, stdlib.

Derived analysis of Galilee Upper Permian coal measures gas contents from WCR.
© Commonwealth of Australia (Bioregional Assessment Programme) and Geological
Survey of Queensland. CC BY 4.0 https://creativecommons.org/licenses/by/4.0/
https://data.gov.au/data/dataset/959e8bf5-ec0f-4588-99cd-3524df683e97
Changes include subset selection, modelling, validation and aggregation.
"""
import csv
import hashlib
import io
import math
import random
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path
from statistics import mean
from zipfile import ZipFile

DIGEST = "2b8ddf5dcaa4c60338ddfa6dce54b5a6bef7a5c229acc3a234db28f3494f55a8"


def workbook(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Check workbook version and column meanings")
    with ZipFile(io.BytesIO(data)) as z:
        with ZipFile(io.BytesIO(z.read(z.namelist()[0]))) as w:
            ss = ["".join(x.itertext()) for x in ET.fromstring(w.read("xl/sharedStrings.xml"))]

            def sheet(i):
                root = ET.fromstring(w.read(f"xl/worksheets/sheet{i}.xml"))
                for row in root.find("{*}sheetData"):
                    result = {}
                    for cell in row:
                        value = cell.findtext("{*}v")
                        if value is not None:
                            key = re.sub(r"[0-9]+$", "", cell.get("r"))
                            result[key] = ss[int(value)] if cell.get("t") == "s" else value
                    if result:
                        yield int(row.get("r")), result

            coords = {r["A"].replace("_", " "): (float(r["B"]), float(r["C"]))
                      for i, r in sheet(1) if i > 1}
            cores = [r for i, r in sheet(2)
                     if r.get("B", "").lower() == "betts creek beds"
                     and r.get("C") == "Upper permian coal measures"]
    assert len(coords) == 34 and len(cores) == 317
    return coords, cores


def haversine(a, b):
    lat1, lon1 = map(math.radians, a)
    lat2, lon2 = map(math.radians, b)
    h = (math.sin((lat2-lat1)/2)**2
         + math.cos(lat1)*math.cos(lat2)*math.sin((lon2-lon1)/2)**2)
    return 12742.0*math.asin(math.sqrt(h))


def metrics(rows, by_well, km, folds):
    if sorted(i for group in folds for i in group) != list(range(len(rows))):
        raise ValueError("Each sample must be a test sample exactly once")
    results = defaultdict(list)
    for group in folds:
        test = set(group)
        train = [r for i, r in enumerate(rows) if i not in test]
        x0 = mean(x for _, x, _ in train)
        y0 = mean(y for _, _, y in train)
        slope = (sum((x-x0)*(y-y0) for _, x, y in train) /
                 sum((x-x0)**2 for _, x, _ in train))

        def trend(x):
            return y0 + slope*(x-x0)

        residuals = defaultdict(list)
        for b, x, y in train:
            residuals[b].append(y-trend(x))
        avg = {b: mean(v) for b, v in residuals.items()}
        for i in group:
            a, x, y = rows[i]
            if a in avg:
                correction = avg[a]  # exact location, other intervals from this well
            else:
                w = {b: 1/km[a, b]**2 for b in avg}
                correction = sum(w[b]*avg[b] for b in avg) / sum(w.values())
            # Each well gets the same total test weight and splits it over its intervals.
            weight = 1/(len(by_well)*len(by_well[a]))
            for model, pred in (("depth", trend(x)), ("depth_idw", trend(x)+correction)):
                results[model].append((weight, pred-y, a in avg))
    return {
        model: (sum(w*err for w, err, _ in errors),
                sum(w*abs(err) for w, err, _ in errors),
                math.sqrt(sum(w*err**2 for w, err, _ in errors)),
                sum(w for w, _, present in errors if present))
        for model, errors in results.items()
    }


def compare(rows, by_well, km, folds, label, split, out):
    observed = metrics(rows, by_well, km, folds)
    randomised = []
    rng = random.Random(917)
    for _ in range(20):
        order = list(range(len(rows)))
        rng.shuffle(order)
        shuffled = [[order.pop() for _ in group] for group in folds]
        randomised.append(metrics(rows, by_well, km, shuffled))
    for model in observed:
        for name, trials in (("rows", randomised), ("grouped", [observed])):
            series = [t[model] for t in trials]
            rmse = [r[2] for r in series]
            stats = [mean(col) for col in zip(*series)] + [min(rmse), max(rmse)]
            out.writerow([label, split, name, len(folds), len(trials), model]
                         + [round(x, 4) for x in stats])


def evaluate(coords, cores, include_comments, out):
    rows = []
    by_well = defaultdict(list)
    for r in cores:
        if r["A"] not in coords or not all(k in r for k in ("E", "F", "G", "K")):
            continue
        if not include_comments and "M" in r:
            continue
        a = r["A"]
        top, base, z, y = (float(r[k]) for k in ("E", "F", "G", "K"))
        assert top < base and abs(z - (top+base)/2) < .001
        by_well[a].append(len(rows))
        rows.append((a, z, y))
    label = "all_located_intervals" if include_comments else "no_comments"
    assert (len(rows), len(by_well)) == ((248, 25) if include_comments else (153, 16))
    km = {(a, b): haversine(coords[a], coords[b]) for a in by_well for b in by_well}
    nearest = [min(km[a, b] for b in by_well if a != b) for a in by_well]
    assert min(nearest) > 0
    print(label, len(rows), "rows,", len(by_well), "wells, depth range m",
          min(z for _, z, _ in rows), max(z for _, z, _ in rows),
          "nearest neighbour range km", round(min(nearest), 2), round(max(nearest), 2),
          file=sys.stderr)
    compare(rows, by_well, km, list(by_well.values()), label, "well", out)
    west_east = sorted(by_well, key=lambda a: coords[a][1])
    cuts = [round(j*len(by_well)/4) for j in range(5)]
    bands = [[i for a in west_east[lo:hi] for i in by_well[a]]
             for lo, hi in zip(cuts, cuts[1:])]
    compare(rows, by_well, km, bands, label, "longitude", out)


if __name__ == "__main__":
    locations, records = workbook(Path(sys.argv[1]))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["selection", "fold_basis", "assignment", "folds", "repeats", "model",
                     "mean_bias", "mean_mae", "mean_rmse", "mean_same_well_weight",
                     "min_rmse", "max_rmse"])
    for expanded in (False, True):
        evaluate(locations, records, expanded, writer)
