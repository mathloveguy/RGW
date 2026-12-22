"""Find unit breaks in PUDL's published tables: a column whose typical value jumps between
consecutive years for the same plant, utility or other key.

    python3 scan.py [cache_dir]     (needs pandas and pyarrow; downloads about 570 MB, runs about a minute)
"""
import os, pathlib, re, sys, urllib.parse, urllib.request, warnings
from multiprocessing import Pool
from multiprocessing.pool import ThreadPool
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

BUCKET = "https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop"
MAX_BYTES, MIN_PAIRS, MIN_FACTOR = 30e6, 20, 2
DATES = ("report_year", "report_date", "datetime_utc", "date", "report_quarter")
SKIP = ("_id", "_id_eia", "_id_pudl", "_id_ferc1", "_year", "_code", "_month")


def listing():
    token, out = None, []
    while True:
        url = f"{BUCKET}?list-type=2&prefix=nightly/&max-keys=1000"
        if token:
            url += "&continuation-token=" + urllib.parse.quote(token, safe="")
        text = urllib.request.urlopen(url, timeout=30).read().decode()
        out += re.findall(r"<Key>nightly/([^/<]+\.parquet)</Key>.*?<Size>(\d+)</Size>", text)
        more = re.search(r"<NextContinuationToken>(.*?)<", text)
        if not more:
            return [n for n, size in out if int(size) < MAX_BYTES]
        token = more[1]


def scan(path):
    schema = pq.read_schema(path)
    key = (schema.metadata or {}).get(b"primary_key", b"").decode().split(",")
    date = next((c for c in DATES if c in schema.names), None)
    numeric = [f.name for f in schema if f.name not in key and not f.name.endswith(SKIP) and "_id_" not in f.name
               and (pa.types.is_floating(f.type) or pa.types.is_integer(f.type) or pa.types.is_decimal(f.type))]
    entity = [c for c in key if c in schema.names and c not in DATES] or \
        [c for c in schema.names if c.endswith(("_id_eia", "_id_pudl", "_id_ferc1", "generator_id"))][:3]
    if not (date and numeric and entity):
        return None
    d = pq.read_table(path, columns=list(dict.fromkeys(entity + [date] + numeric))).to_pandas()
    d["_y"] = (d[date] if date == "report_year" else pd.to_datetime(d[date]).dt.year).astype(float)
    for c in entity:
        d[c] = pd.factorize(d[c].astype(str))[0]
    for c in numeric:
        d[c] = pd.to_numeric(d[c], errors="coerce").astype(float).where(lambda x: x > 0)
    g, found = d.groupby(entity + ["_y"])[numeric].mean().reset_index(), []
    for y in sorted(g._y.dropna().unique()):
        a, b = (g[g._y == t].set_index(entity)[numeric] for t in (y, y + 1))
        r = np.log((b / a).replace([np.inf, -np.inf], np.nan))
        for c in numeric:
            x = r[c].dropna()
            if len(x) >= MIN_PAIRS and abs(x.median()) > np.log(MIN_FACTOR):
                found.append((path.stem, c, int(y), int(y) + 1, len(x), *np.exp(x.quantile([.5, .25, .75]))))
    return found


if __name__ == "__main__":
    warnings.filterwarnings("ignore")
    cache = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "pudl_cache")
    cache.mkdir(exist_ok=True)
    names = listing()
    todo = [n for n in names if not (cache / n).exists()]
    ThreadPool(12).map(lambda n: urllib.request.urlretrieve(f"{BUCKET}/nightly/{n}", cache / n), todo)
    with Pool(min(4, os.cpu_count())) as pool:
        results = pool.map(scan, [cache / n for n in names], chunksize=2)
    rows = pd.DataFrame([x for r in results if r for x in r],
                        columns="table column from to pairs median q25 q75".split())
    print(f"{len(names)} tables listed, {sum(r is not None for r in results)} scanned, {len(rows)} breaks")
    rows = rows[~rows.table.str.startswith(("out_", "_core_eia__forensics"))]
    print(rows.sort_values("pairs", ascending=False).round(3).to_string(index=False))
