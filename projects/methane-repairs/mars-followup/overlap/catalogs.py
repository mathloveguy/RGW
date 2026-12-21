"""Optional rebuild of products.csv from public footprint metadata. No raster downloads."""

import hashlib
import json
import subprocess
from urllib.parse import urlencode

AWS = "https://earth-search.aws.element84.com/v1/search"
USGS = "https://landsatlook.usgs.gov/stac-server/search"
NASA = "https://cmr.earthdata.nasa.gov/search/granules.json"
DLR = "https://geoservice.dlr.de/eoc/ogc/stac/v1/collections/ENMAP_HSI_L1B/items"


def fetch(cache, url, **params):
    url += "?" + urlencode(params, doseq=True, safe=",")
    path = cache / (hashlib.sha256(url.encode()).hexdigest() + ".json")
    if not path.exists():
        raw = subprocess.check_output(["curl", "-fsSL", "--max-time", "75", "--retry", "2", url])
        json.loads(raw)
        path.write_bytes(raw)
    return json.loads(path.read_bytes())


def batches(names, size=45):
    names = sorted(set(names))
    for i in range(0, len(names), size):
        yield names[i:i+size]


def search(cache, url, collection, ids):
    for group in batches(ids):
        data = fetch(cache, url, collections=collection, ids=",".join(group), limit=len(group))
        for item in data["features"]:
            if item["id"] not in group:
                raise ValueError("Catalogue ignored the product ID filter")
            yield item


def emit_geometry(item):
    # CMR stores latitude before longitude.
    def ring(line):
        coords = list(map(float, line.split()))
        return list(zip(coords[1::2], coords[::2]))
    return {"type": "MultiPolygon",
            "coordinates": [[ring(line) for line in polygon] for polygon in item["polygons"]]}


def records(cache, tiles):
    """Index by MARS product ID. Keep exact names ahead of alternate processing versions."""
    index = {}

    def add(name, item, exact=True):
        kind = "exact" if exact else "alternate"
        index[name] = kind, item["properties"]["datetime"][:10], item["geometry"]

    def family(prefix):
        return {t for t in tiles if t.startswith(prefix)}

    # S2 lookup IDs use a daily sequence. Check the full product URI on return.
    s2 = {}
    for seq in range(3):
        wanted = family("S2") - s2.keys()
        ids = ["_".join((p[0], p[5][1:], p[2][:8], str(seq), "L1C"))
               for p in (name.split("_") for name in wanted)]
        for h in search(cache, AWS, "sentinel-2-l1c", ids):
            s2[h["properties"]["s2:product_uri"].removesuffix(".SAFE")] = h
    for name in family("S2"):
        if name in s2:
            add(name, s2[name])
        else:
            def key(s):
                p = s.split("_")
                return p[:3] + p[4:6]  # platform, level, datatake, orbit and MGRS tile
            versions = [h for n, h in s2.items() if key(n) == key(name)]
            if len(versions) == 1:
                add(name, versions[0], False)

    for h in search(cache, USGS, "landsat-c2l1", family("L")):
        add(h["id"], h)
    fallback = {}
    for name in family("L") - index.keys():
        p = name.split("_")
        fallback[name] = "_".join((p[0], "L2SP", p[2], p[3], p[5], "T1"))
    l2 = {h["id"]: h for h in search(cache, AWS, "landsat-c2-l2", fallback.values())}
    for name, substitute in fallback.items():
        if substitute in l2:
            add(name, l2[substitute], False)

    for group in batches(family("EMIT"), 35):
        data = fetch(cache, NASA, short_name="EMITL1BRAD", page_size=len(group),
                     **{"granule_ur[]": group})
        for h in data["feed"]["entry"]:
            if h["title"] in group:
                index[h["title"]] = "exact", h["time_start"][:10], emit_geometry(h)

    # Retain datatake, acquisition time and tile. A processor change is an alternate.
    enmap = {}
    for group in batches(family("ENMAP"), 18):
        prefixes = [s.rsplit("_", 2)[0] for s in group]
        query = " OR ".join("id LIKE '" + p + "_%'" for p in prefixes)
        data = fetch(cache, DLR, filter=query, limit=100, **{"filter-lang": "cql2-text"})
        if data["numberMatched"] != len(data["features"]):
            raise ValueError("Incomplete DLR catalogue page")
        for h in data["features"]:
            enmap[h["id"]] = h
    for name in family("ENMAP"):
        alternatives = [h for n, h in enmap.items() if n.rsplit("_", 2)[0] == name.rsplit("_", 2)[0]]
        if name in enmap:
            add(name, enmap[name])
        elif len(alternatives) == 1:
            add(name, alternatives[0], False)
    return index


def contains(geometry, point):
    x, y = point

    def inside(ring):
        odd = False
        for a, b in zip(ring, ring[1:]):
            if (a[1] > y) != (b[1] > y) and x < a[0] + (b[0]-a[0])*(y-a[1])/(b[1]-a[1]):
                odd = not odd
        return odd

    if geometry["type"] not in {"Polygon", "MultiPolygon"}:
        raise ValueError("Expected polygonal footprint")
    polygons = geometry["coordinates"]
    if geometry["type"] == "Polygon":
        polygons = [polygons]
    return any(inside(p[0]) and not any(map(inside, p[1:])) for p in polygons)


def match(candidates, locations, cache):
    index = records(cache, {row[0] for row in candidates.values()})
    for (case, token), (tile, _, stamp, peers) in candidates.items():
        if tile not in index:
            continue
        kind, day, geom = index[tile]
        if day == stamp[:10] and contains(geom, locations[case]) and any(contains(geom, p) for p in peers):
            yield case, token, kind
