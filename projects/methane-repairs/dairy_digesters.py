#!/usr/bin/env python3
"""Tanager methane plumes per clear pass at California dairies, with and without digesters.

See DAIRY_DIGESTERS.md.  Two steps:

  build   public inputs -> dairy_passes_latest.csv (one row per facility and UTC date covered by a Tanager scene)
      python3 -I dairy_digesters.py build --plumes PLUMES.csv --scenes SCENES.json --cadd "CADD v2.0.0.xlsx" \
          --out dairy_passes_latest.csv [--fetch-scenes] [--control] [--legacy]
  stats   dairy_passes.csv -> every table in DAIRY_DIGESTERS.md (no network, no other input)
      python3 -P dairy_digesters.py stats --passes dairy_passes.csv
  (build needs only the standard library unless --fetch-scenes, which needs requests; stats needs NumPy and
   SciPy, so run it with -P rather than -I when those live in user site-packages)

Inputs
  PLUMES  Carbon Mapper Tanager CH4 plume CSV:
          https://api.carbonmapper.org/api/v1/catalog/plume-csv?plume_gas=CH4&instrument=tan&limit=50000
  SCENES  Tanager L2B STAC scene footprints over the Central Valley (written by --fetch-scenes)
  CADD    CARB California Dairy & Livestock Database v2.0.0 (October 2025):
          https://ww2.arb.ca.gov/sites/default/files/2025-10/CADD%20v2.0.0.xlsx

Definitions
  pass        one CADD facility on one UTC date inside at least one Tanager scene polygon; cloud is the
              least cloudy covering scene's scene-level cloud percentage
  clear       cloud < 25% (the convention of duration_catalog.py)
  detection   a livestock-sector (4B) plume on that date whose nearest CADD facility is this one,
              within the radius (1,000 m main; 600 and 1,500 m sensitivities)
  digester    CADD OperationalYear <= 2023 and no ShutdownYear (operating through every pass)
  none        not in CADD's Anaerobic Digesters table
  later       in that table with a start year of 2024 or later, or unknown (reported separately)
"""
import argparse, csv, json, math, random, re, sys, zipfile
import xml.etree.ElementTree as ET
from collections import defaultdict, Counter
from datetime import date

CLEAR = 25.0
RADII = (600.0, 1000.0, 1500.0)
LAST_DAY = date(2026, 11, 20)          # last plume date in the 21 Dec 2026 catalog download
GWP_AR4 = 25.0                         # CARB inventory (2024 ed.) uses AR4 100-year values
EF_LAGOON = 8.3 / GWP_AR4 * 1e6 / 8760    # g CH4/h per cow: CARB Jan 2026 dairy report p. 20, ~8.3 tCO2e/cow/yr
EF_DIGESTER = 2.1 / GWP_AR4 * 1e6 / 8760  # ~2.1 tCO2e/cow/yr with a digester

# Candidate links from CADD dairies absent from CADD's digester table to a California dairy-manure
# pathway in CARB's LCFS current-pathways_all.xlsx (downloaded 21 Dec 2026; reviewed by hand).
# value: (first certification date in that table, pathway number, match quality)
LCFS_MATCH = {
    "10898": ("2024-06-27", "B060002", "name+city"), "10928": ("2024-09-27", "B054302", "name+city"),
    "10352": ("2020-12-31", "B012703", "name, upgrader in county"),
    "11005": ("2024-12-09", "B009805", "ambiguous: several Sousa dairies"),
    "10519": ("2026-09-30", "B095103", "name+city"), "10666": ("2026-08-27", "A074209", "name+city"),
    "10726": ("2026-08-27", "A074206", "name+city"), "10772": ("2026-08-27", "A074208", "name+city"),
    "10018": ("2026-11-06", "A075305", "name+city"), "11474": ("2026-11-06", "A075305", "uncertain: different city"),
    "10383": ("2026-11-06", "A075306", "name+city"), "11431": ("2026-11-06", "A075304", "name+city"),
    "11527": ("2026-11-06", "A075301", "name+city"), "11517": ("2026-07-13", "A061202", "name+city"),
    "11533": ("2026-07-13", "A061205", "name+city"), "11534": ("2026-07-13", "A061207", "name+city"),
    "11686": ("2026-12-03", "A063502", "uncertain: different city"),
}
# Rejected name hits: 10055 (Kern vs "Aukeman Farm in Tulare"), 10624 (Kern vs Turlock), 11008 (Tulare vs
# Hilmar), 11102 (Tulare vs Ceres), 11549 ("central" in an SMR description).

# ------------------------------------------------------------------------------------------ xlsx (stdlib)
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}


def _col(ref):
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group(0):
        n = n * 26 + ord(ch) - 64
    return n - 1


def read_xlsx(path):
    z = zipfile.ZipFile(path)
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    ss = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
            ss.append("".join(t.text or "" for t in si.iter("{%s}t" % NS["m"])))
    out = {}
    for s in wb.find("m:sheets", NS):
        tgt = rels[s.get("{%s}id" % NS["r"])].lstrip("/")
        tgt = tgt if tgt.startswith("xl/") else "xl/" + tgt
        rows = []
        for row in ET.fromstring(z.read(tgt)).iter("{%s}row" % NS["m"]):
            vals = {}
            for c in row.findall("m:c", NS):
                v = c.find("m:v", NS)
                if c.get("t") == "s" and v is not None:
                    val = ss[int(v.text)]
                elif c.get("t") == "inlineStr":
                    val = "".join(x.text or "" for x in c.iter("{%s}t" % NS["m"]))
                else:
                    val = v.text if v is not None else None
                vals[_col(c.get("r"))] = val
            if vals:
                rows.append([vals.get(i) for i in range(max(vals) + 1)])
        out[s.get("name").strip()] = [dict(zip(rows[0], r)) for r in rows[1:]]
    return out


def num(x):
    try:
        v = float(x)
        return None if math.isnan(v) else v
    except (TypeError, ValueError):
        return None


# ------------------------------------------------------------------------------------------ geometry
def haversine(lat1, lon1, lat2, lon2):
    R = 6371008.8
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def _in_ring(lon, lat, ring):
    inside, n = False, len(ring)
    for i in range(n):
        x1, y1 = ring[i][0], ring[i][1]
        x2, y2 = ring[(i + 1) % n][0], ring[(i + 1) % n][1]
        if (y1 > lat) != (y2 > lat) and lon < x1 + (lat - y1) * (x2 - x1) / (y2 - y1):
            inside = not inside
    return inside


def in_polygon(lon, lat, coords):
    return _in_ring(lon, lat, coords[0]) and not any(_in_ring(lon, lat, h) for h in coords[1:])


# ------------------------------------------------------------------------------------------ build
STAC_COLS = ("l2b-ch4-mfa-v3", "l2b-ch4-mfa-v3a", "l2b-ch4-mfa-v3b", "l2b-ch4-mfa-v3c",
             "l2b-ch4-mfa-v3d", "l2b-ch4-mfa-v3e", "l2b-ch4-mfa-v3f", "l2b-ch4-mfa-v3g")


def fetch_scenes(path, bbox=(-122.6, 34.8, -118.6, 40.2), step=0.5, end="2026-12-20"):
    import requests, concurrent.futures
    boxes, x = [], bbox[0]
    while x < bbox[2]:
        y = bbox[1]
        while y < bbox[3]:
            boxes.append([round(x, 2), round(y, 2), round(x + step, 2), round(y + step, 2)])
            y += step
        x += step

    def one(b):
        s, out = requests.Session(), []
        for col in STAC_COLS:
            url = "https://api.carbonmapper.org/api/v1/stac/search"
            body = {"collections": [col], "bbox": b, "datetime": f"2024-08-01/{end}", "limit": 100}
            while url:
                r = s.post(url, json=body, timeout=60)
                r.raise_for_status()
                j = r.json()
                for f in j.get("features", []):
                    p = f.get("properties", {})
                    if str(p.get("platform", "")).startswith("tan"):
                        out.append({"id": f["id"], "collection": f["collection"], "geometry": f["geometry"],
                                    "properties": {k: p.get(k) for k in
                                                   ("datetime", "platform", "cm:scene:cloud_cover_pct", "cm:pod")}})
                nxt = next((link for link in j.get("links", []) if link.get("rel") == "next"), None)
                url = nxt["href"] if nxt else None
                if nxt:
                    body = nxt.get("body", body)
        return out

    seen = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        for batch in ex.map(one, boxes):
            for f in batch:
                seen.setdefault((f["id"], f["collection"]), f)
    json.dump({"features": list(seen.values())}, open(path, "w"))


def load_scenes(path, legacy=False):
    """Choose one footprint per ID before checking any site. See DAIRY_VERSIONS.md."""
    features = json.load(open(path))["features"]
    if not legacy:
        # Reprocessed images can change platform labels, POD and polygon together.
        # Collections in STAC_COLS are ordered from oldest to newest.
        by_id = {}
        for f in sorted(features, key=lambda f: STAC_COLS.index(f["collection"])):
            by_id[f["id"]] = f
        features = [by_id[key] for key in sorted(by_id)]
    acq = {}
    for f in features:
        p = f["properties"]
        d = date.fromisoformat(p["datetime"][:10])
        if d > LAST_DAY:
            continue
        cc = p.get("cm:scene:cloud_cover_pct")
        cc = 100.0 if cc is None else float(cc)
        geom = f["geometry"]["coordinates"]
        key = (p["datetime"], p["platform"]) if legacy else f["id"]
        if key not in acq or cc < acq[key]["cloud"]:
            lons, lats = [c[0] for c in geom[0]], [c[1] for c in geom[0]]
            acq[key] = {"day": d, "cloud": cc, "pod50": (p.get("cm:pod") or {}).get("0.5"), "geom": geom,
                        "bb": (min(lons), min(lats), max(lons), max(lats))}
    return list(acq.values())


def load_cadd(path):
    S = read_xlsx(path)
    herd = defaultdict(dict)
    for r in S["Facility Herd Size"]:
        if r.get("CADDID") and num(r.get("Year")) is not None:
            herd[r["CADDID"]][int(num(r["Year"]))] = r
    dig = defaultdict(list)
    for r in S["Anaerobic Digesters"]:
        if r.get("CADDID"):
            dig[r["CADDID"]].append((num(r["OperationalYear"]), num(r["ShutdownYear"]), r["DataSource"]))
    fac = []
    for r in S["Facility General Information"]:
        lat, lon = num(r.get("Latitude")), num(r.get("Longitude"))
        if not r.get("CADDID") or lat is None or lon is None:
            continue
        cid, yrs = r["CADDID"], herd.get(r["CADDID"], {})
        h = yrs[max(yrs)] if yrs else {}
        milk, dry = num(h.get("MilkCows")) or 0, num(h.get("DryCows")) or 0
        fac.append({"cid": cid, "lat": lat, "lon": lon, "county": r.get("County"),
                    "herd_year": max(yrs) if yrs else "", "milk": milk, "mature": milk + dry,
                    "is_dairy": str(h.get("LabeledAsDairy")) in ("1", "1.0"), "dig": dig.get(cid, [])})
    return fac, dig


def build(a):
    if a.fetch_scenes:
        fetch_scenes(a.scenes)
    fac, dig = load_cadd(a.cadd)
    grid = defaultdict(list)
    for f in fac:
        grid[(int(f["lat"] / 0.05), int(f["lon"] / 0.05))].append(f)

    def nearest2(lat, lon):
        gi, gj = int(lat / 0.05), int(lon / 0.05)
        c = [(haversine(lat, lon, f["lat"], f["lon"]), f["cid"]) for di in (-1, 0, 1) for dj in (-1, 0, 1)
             for f in grid.get((gi + di, gj + dj), ())]
        return sorted(c)[:2]

    rows = [r for r in csv.DictReader(open(a.plumes)) if r["region"] == "California"
            and date.fromisoformat(r["datetime"][:10]) <= LAST_DAY]
    liv = [r for r in rows if "4B" in r["ipcc_sector"]]
    print(f"California Tanager CH4 plumes <= {LAST_DAY}: {len(rows)}; livestock (4B): {len(liv)}")
    plumes = defaultdict(list)
    amb = mixed = 0
    for r in liv:
        lat, lon = float(r["plume_latitude"]), float(r["plume_longitude"])
        c = nearest2(lat, lon)
        if len(c) == 2 and c[1][0] < 1.5 * c[0][0]:
            amb += 1
            mixed += (c[0][1] in dig) != (c[1][1] in dig)
        if c and c[0][0] <= max(RADII):
            q = num(r["emission_auto"])
            plumes[(c[0][1], date.fromisoformat(r["datetime"][:10]))].append(
                (r["plume_id"], q, c[0][0]))
    print(f"Livestock plumes within {max(RADII):.0f} m of their nearest CADD facility: "
          f"{sum(len(v) for v in plumes.values())}; second facility within 1.5x the nearest distance: {amb} "
          f"(of which with a different digester status: {mixed})")

    scenes = load_scenes(a.scenes, legacy=a.legacy)
    print(f"Tanager scene groups over the Central Valley box <= {LAST_DAY}: {len(scenes)}")
    inside = sum(1 for r in liv if any(
        s["day"] == date.fromisoformat(r["datetime"][:10]) and
        in_polygon(float(r["plume_longitude"]), float(r["plume_latitude"]), s["geom"]) for s in scenes))
    print(f"Livestock plumes inside a same-day scene polygon: {inside}/{len(liv)}")

    passes = defaultdict(dict)
    for s in scenes:
        x0, y0, x1, y1 = s["bb"]
        for f in fac:
            if x0 <= f["lon"] <= x1 and y0 <= f["lat"] <= y1 and in_polygon(f["lon"], f["lat"], s["geom"]):
                cur = passes[f["cid"]].get(s["day"])
                if cur is None or s["cloud"] < cur[0]:
                    passes[f["cid"]][s["day"]] = (s["cloud"], s["pod50"])
    covered = sum(1 for (cid, d) in plumes if d in passes.get(cid, {}))
    print(f"Plume facility-days on a covered date: {covered}/{len(plumes)}")

    with open(a.out, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["caddid", "county", "date", "cloud_pct", "pod50_kg_h", "milk_cows", "mature_cows", "herd_year",
                    "labeled_dairy", "digester_op_year", "digester_shutdown_year", "digester_source",
                    "lcfs_first_cert", "lcfs_pathway", "plumes"])
        n = 0
        for f in sorted(fac, key=lambda f: f["cid"]):
            for d, (cc, pod) in sorted(passes.get(f["cid"], {}).items()):
                ops = [o for o in f["dig"]]
                op = ";".join("" if o[0] is None else str(int(o[0])) for o in ops)
                sd = ";".join("" if o[1] is None else str(int(o[1])) for o in ops)
                src = ";".join(o[2] or "" for o in ops)
                lm = LCFS_MATCH.get(f["cid"], ("", "", ""))
                pl = ";".join(f"{pid}:{'' if q is None else round(q, 1)}:{round(dist, 1)}"
                              for pid, q, dist in plumes.get((f["cid"], d), []))
                w.writerow([f["cid"], f["county"], d.isoformat(), round(cc, 1), "" if pod is None else round(pod, 1),
                            int(f["milk"]), int(f["mature"]), f["herd_year"], int(f["is_dairy"]),
                            op, sd, src, lm[0], lm[1], pl])
                n += 1
    print(f"Wrote {n} facility-date passes to {a.out}")

    if a.control:
        for radius in (600.0, 1000.0):
            actual = sum(dist <= radius for events in plumes.values() for _, _, dist in events)
            hit = tot = 0
            for ang in range(0, 360, 45):
                dlat = 5000 * math.cos(math.radians(ang)) / 111195
                for r in liv:
                    lat = float(r["plume_latitude"]) + dlat
                    lon = float(r["plume_longitude"]) + 5000 * math.sin(math.radians(ang)) / (
                        111195 * math.cos(math.radians(lat)))
                    c = nearest2(lat, lon)
                    tot += 1
                    hit += bool(c) and c[0][0] <= radius
            print(f"Shifted control (5 km, 8 directions): {hit}/{tot} = {100*hit/tot:.1f}% of moved livestock plumes "
                  f"fall within {radius:.0f} m of a CADD facility (vs {actual}/{len(liv)} unshifted)")


# ------------------------------------------------------------------------------------------ stats
def strata_of(mature):
    return "<1k" if mature < 1000 else "1-2k" if mature < 2000 else "2-3.5k" if mature < 3500 else ">=3.5k"


def load_passes(path, radius, cloud, lcfs_mode="cadd"):
    """lcfs_mode: cadd (CADD only) | move (pre-2025 LCFS matches -> digester, later matches dropped) | drop."""
    recs = []
    for r in csv.DictReader(open(path)):
        if r["labeled_dairy"] != "1" or int(r["mature_cows"]) <= 0 or float(r["cloud_pct"]) >= cloud:
            continue
        ops = [(num(o), num(s)) for o, s in zip(r["digester_op_year"].split(";"), r["digester_shutdown_year"].split(";"))] \
            if r["digester_source"] else []
        if not ops:
            g = "none"
        elif any(o is not None and o <= 2023 and s is None for o, s in ops):
            g = "digester"
        else:
            g = "later"
        if g == "none" and r["lcfs_first_cert"] and lcfs_mode != "cadd":
            g = "digester" if (lcfs_mode == "move" and r["lcfs_first_cert"] < "2025-01-01") else "dropped"
        hits = []
        for p in filter(None, r["plumes"].split(";")):
            pid, q, dist = p.split(":")
            if float(dist) <= radius:
                hits.append((pid, num(q)))
        recs.append({"cid": r["caddid"], "day": date.fromisoformat(r["date"]), "group": g,
                     "stratum": strata_of(int(r["mature_cows"])), "mature": int(r["mature_cows"]),
                     "milk": int(r["milk_cows"]), "pod50": num(r["pod50_kg_h"]),
                     "hit": 1 if hits else 0, "q": sum(q or 0.0 for _, q in hits),
                     "unquantified": sum(q is None for _, q in hits)})
    return recs


def cp(k, n, alpha=0.05):
    from scipy.stats import beta
    return (0.0 if k == 0 else beta.ppf(alpha / 2, k, n - k + 1),
            1.0 if k == n else beta.ppf(1 - alpha / 2, k + 1, n - k))


def mh_ratio(R):
    cells = defaultdict(lambda: [0, 0, 0, 0])
    for r in R:
        c = cells[(r["day"], r["stratum"])]
        if r["group"] == "digester":
            c[0] += r["hit"]; c[1] += 1
        elif r["group"] == "none":
            c[2] += r["hit"]; c[3] += 1
    nu = sum(a * n0 / (n1 + n0) for a, n1, b, n0 in cells.values() if n1 + n0)
    de = sum(b * n1 / (n1 + n0) for a, n1, b, n0 in cells.values() if n1 + n0)
    return nu / de if de else float("nan")


def add_expectations(recs):
    cell = defaultdict(lambda: [0, 0, 0.0])
    for r in recs:
        c = cell[(r["day"], r["stratum"])]
        c[0] += 1; c[1] += r["hit"]; c[2] += r["q"]
    for r in recs:
        n, h, q = cell[(r["day"], r["stratum"])]
        r["exp"], r["expq"] = h / n, q / n


def perm_test(recs, n_perm, seed=7):
    """Observed minus expected digester detections; digester label permuted across dairies within herd strata."""
    R = [r for r in recs if r["group"] in ("digester", "none")]
    by, lab = defaultdict(lambda: [0.0, None]), {}
    for r in R:
        by[r["cid"]][0] += r["hit"] - r["exp"]
        by[r["cid"]][1] = r["stratum"]
        lab[r["cid"]] = r["group"] == "digester"
    strata = defaultdict(list)
    for c, (_, st) in by.items():
        strata[st].append(c)
    t_obs = sum(v[0] for c, v in by.items() if lab[c])
    rng, ge, le = random.Random(seed), 0, 0
    for _ in range(n_perm):
        t = sum(by[c][0] for st, cs in strata.items() for c in rng.sample(cs, sum(lab[x] for x in cs)))
        ge += t >= t_obs - 1e-12
        le += t <= t_obs + 1e-12
    return t_obs, min(1.0, 2 * min(ge, le) / n_perm)


def clogit(R):
    """Exact conditional logit by date: hit ~ digester + log(mature cows / 1000)."""
    import numpy as np
    from scipy.optimize import minimize
    by = defaultdict(list)
    for r in R:
        by[r["day"]].append(r)
    S = []
    for rr in by.values():
        k = sum(r["hit"] for r in rr)
        if 0 < k < len(rr):
            X = np.array([[1.0 if r["group"] == "digester" else 0.0, math.log(r["mature"] / 1000)] for r in rr])
            S.append((X, np.array([r["hit"] for r in rr]), k))

    def nll(b):
        ll = 0.0
        for X, y, k in S:
            eta = X @ b
            lb = np.full(k + 1, -np.inf)
            lb[0] = 0.0
            for e in eta:
                lb[1:] = np.logaddexp(lb[1:], lb[:-1] + e)
            ll += float(eta[y == 1].sum()) - lb[k]
        return -ll
    return minimize(nll, np.zeros(2), method="BFGS").x


def cluster_boot(R, n_boot, seed, fn):
    by = defaultdict(list)
    for r in R:
        by[r["cid"]].append(r)
    pools = defaultdict(list)
    for c, rr in by.items():
        pools[(rr[0]["group"], rr[0]["stratum"])].append(c)
    rng, out = random.Random(seed), []
    for _ in range(n_boot):
        S = [r for cs in pools.values() for c in (rng.choice(cs) for _ in cs) for r in by[c]]
        v = fn(S)
        if v == v and abs(v) != float("inf"):
            out.append(v)
    out.sort()
    return out[int(0.025 * len(out))], out[int(0.975 * len(out)) - 1], out


def flux_ratio(S, per_cow=False):
    """(observed / expected detected flux) at digester dairies over the same at no-digester dairies.
    Expected flux of a pass = mean detected flux per pass (or per milk cow x milk cows) of its date x herd cell."""
    cell = defaultdict(lambda: [0.0, 0.0])
    for r in S:
        c = cell[(r["day"], r["stratum"])]
        c[0] += r["milk"] if per_cow else 1.0
        c[1] += r["q"]
    o, e = defaultdict(float), defaultdict(float)
    for r in S:
        if r["group"] in ("digester", "none"):
            w, qsum = cell[(r["day"], r["stratum"])]
            o[r["group"]] += r["q"]
            e[r["group"]] += qsum / w * (r["milk"] if per_cow else 1.0)
    if not (e["digester"] and e["none"] and o["none"]):
        return float("nan")
    return (o["digester"] / e["digester"]) / (o["none"] / e["none"])


def summary(recs):
    add_expectations(recs)
    res = {}
    for g in ("digester", "none", "later"):
        G = [r for r in recs if r["group"] == g]
        if G:
            res[g] = dict(k=sum(r["hit"] for r in G), n=len(G), e=sum(r["exp"] for r in G),
                          dairies=len({r["cid"] for r in G}), q=sum(r["q"] for r in G),
                          eq=sum(r["expq"] for r in G))
    res["mh"] = mh_ratio([r for r in recs if r["group"] in ("digester", "none")])
    res["flux"] = flux_ratio([r for r in recs if r["group"] in ("digester", "none")])
    return res


def stats(a):
    recs = load_passes(a.passes, 1000.0, CLEAR)
    res = summary(recs)
    R = [r for r in recs if r["group"] in ("digester", "none")]
    print(f"Clear dairy passes (cloud < {CLEAR:.0f}%, radius 1,000 m): {len(recs)} at {len({r['cid'] for r in recs})} "
          f"dairies; passes with a plume: {sum(r['hit'] for r in recs)}")
    print("\n| Group | Dairies | Clear passes | Passes with a plume | Share (95% CP) | Expected from date x herd cells | O/E |")
    print("|---|---|---|---|---|---|---|")
    for g in ("digester", "none", "later"):
        v = res[g]
        lo, hi = cp(v["k"], v["n"])
        print(f"| {g} | {v['dairies']} | {v['n']} | {v['k']} | {100*v['k']/v['n']:.1f}% ({100*lo:.1f}–{100*hi:.1f}%) | "
              f"{v['e']:.1f} | {v['k']/v['e'] if v['e'] else float('nan'):.2f} |")
    print("\n| Herd (milk + dry cows) | Digester: plumes / passes (dairies) | No digester: plumes / passes (dairies) |")
    print("|---|---|---|")
    for st in ("<1k", "1-2k", "2-3.5k", ">=3.5k"):
        cells = []
        for g in ("digester", "none"):
            G = [r for r in recs if r["group"] == g and r["stratum"] == st]
            cells.append(f"{sum(r['hit'] for r in G)} / {len(G)} ({len({r['cid'] for r in G})})")
        print(f"| {st} | {cells[0]} | {cells[1]} |")

    t, p = perm_test(recs, a.perm)
    lo, hi, _ = cluster_boot(R, a.boot, 11, mh_ratio)
    print(f"\nMantel-Haenszel ratio of detection shares, digester / none, over date x herd cells: {res['mh']:.2f} "
          f"(dairy-cluster bootstrap 95% {lo:.2f}-{hi:.2f})")
    print(f"Observed - expected digester detections {t:+.2f}; stratified dairy-label permutation two-sided p = {p:.4f}")
    b = clogit(R)
    blo, bhi, draws = cluster_boot(R, a.boot_clogit, 3, lambda S: math.exp(clogit(S)[0]))
    print(f"Conditional logit by date: digester odds ratio {math.exp(b[0]):.2f} (bootstrap 95% {blo:.2f}-{bhi:.2f}; "
          f"{100*sum(d >= 1 for d in draws)/len(draws):.1f}% of draws >= 1); odds ratio per e-fold herd {math.exp(b[1]):.1f}")
    for pc in (False, True):
        lo, hi, _ = cluster_boot(R, a.boot, 13, lambda S: flux_ratio(S, pc))
        print(f"Detected-flux ratio, digester / none, expectation per {'milk cow' if pc else 'pass'} in date x herd "
              f"cells: {flux_ratio(R, pc):.2f} (dairy-cluster bootstrap 95% {lo:.2f}-{hi:.2f})")
    print(f"  inventory ratio of per-cow factors (digester / lagoon): {EF_DIGESTER/EF_LAGOON:.3f}")
    days = Counter(r["day"] for r in R if r["hit"])
    print("Leave one date out (MH): " + ", ".join(
        f"{d} {mh_ratio([r for r in R if r['day'] != d]):.2f}" for d, _ in days.most_common(4)))

    print("\nFloor test: detected flux per clear pass vs CARB inventory (per milk cow, AR4 GWP 25):")
    print(f"  lagoon {EF_LAGOON:.1f} g CH4/h per cow; digester {EF_DIGESTER:.1f} g CH4/h per cow")
    print("| Group | Herd | Passes | Detected flux (kg/h) | Floor per pass (kg/h) | Inventory per pass (kg/h) | Floor / inventory |")
    print("|---|---|---|---|---|---|---|")
    for g, ef in (("digester", EF_DIGESTER), ("none", EF_LAGOON)):
        for st in ("all", "2-3.5k", ">=3.5k"):
            G = [r for r in recs if r["group"] == g and (st == "all" or r["stratum"] == st)]
            q, inv = sum(r["q"] for r in G), sum(ef * r["milk"] / 1000 for r in G)
            print(f"| {g} | {st} | {len(G)} | {q:.0f} | {q/len(G):.1f} | {inv/len(G):.1f} | {q/inv:.2f} |")
    flo, fhi, _ = cluster_boot(R, a.boot, 11, lambda S: sum(r["q"] for r in S if r["group"] == "digester") /
                               max(1, sum(1 for r in S if r["group"] == "digester")))
    print(f"  digester floor bootstrap 95%: {flo:.1f}-{fhi:.1f} kg/h per pass")
    unq = sum(r["unquantified"] for r in recs)
    print(f"  plumes without an emission estimate (counted as detections, zero flux): {unq}")

    print("\nConditional duration bound, assuming at least 50% public matches at or above POD50:")
    for g, st in (("digester", "all"), ("digester", ">=3.5k"), ("none", "2-3.5k"), ("none", ">=3.5k")):
        G = [r for r in recs if r["group"] == g and (st == "all" or r["stratum"] == st)]
        k, n = sum(r["hit"] for r in G), len(G)
        print(f"  {g} {st}: {k}/{n} -> <= {200*k/n:.1f}% (95% upper {200*cp(k, n)[1]:.1f}%)")
    pods = sorted(r["pod50"] for r in recs if r["pod50"])
    print(f"  POD50 on clear passes with a value ({len(pods)}/{len(recs)}): median {pods[len(pods)//2]:.0f} kg/h, "
          f"quartiles {pods[len(pods)//4]:.0f}-{pods[3*len(pods)//4]:.0f}")

    print("\nDairies with a plume on more than one clear pass:")
    per = defaultdict(list)
    for r in recs:
        per[r["cid"]].append(r)
    for c, rr in sorted(per.items()):
        k = sum(r["hit"] for r in rr)
        if k >= 2:
            q = sum(r["q"] for r in rr)
            ef = EF_DIGESTER if rr[0]["group"] == "digester" else EF_LAGOON
            seen = ", ".join("%s %.0f" % (r["day"], r["q"]) for r in rr if r["hit"])
            print(f"  CADD {c} ({rr[0]['group']}, {rr[0]['milk']} milk cows): {k}/{len(rr)} clear passes "
                  f"[{seen}]; "
                  f"floor {q/len(rr):.0f} kg/h vs inventory {ef*rr[0]['milk']/1000:.0f} kg/h "
                  f"(lagoon {EF_LAGOON*rr[0]['milk']/1000:.0f})")

    print("\nPower (two-sided 0.05, 80%, independent passes): passes per group to detect a ratio")
    from scipy.stats import norm
    za, zb = norm.ppf(0.975), norm.ppf(0.8)
    for p0 in (0.10, 0.05):
        for ratio in (0.5, 0.25):
            p1, pb = p0 * ratio, p0 * (1 + ratio) / 2
            n = (za * math.sqrt(2 * pb * (1 - pb)) + zb * math.sqrt(p0 * (1 - p0) + p1 * (1 - p1))) ** 2 / (p0 - p1) ** 2
            print(f"  baseline {p0:.0%}, ratio {ratio}: {math.ceil(n)}")
    span = (max(r["day"] for r in R) - min(r["day"] for r in R)).days / 365.25
    print(f"  current record: {res['digester']['n']} digester and {res['none']['n']} no-digester clear passes in {span:.1f} years")

    print("\nSensitivity:")
    for label, radius, cloud, mode in (("radius 600 m", 600, CLEAR, "cadd"), ("radius 1,500 m", 1500, CLEAR, "cadd"),
                                       ("cloud < 50%", 1000, 50, "cadd"), ("any cloud", 1000, 101, "cadd"),
                                       ("LCFS move", 1000, CLEAR, "move"), ("LCFS drop", 1000, CLEAR, "drop")):
        rr = load_passes(a.passes, radius, cloud, mode)
        s = summary(rr)
        t, p = perm_test(rr, a.perm // 4)
        print(f"  {label}: digester {s['digester']['k']}/{s['digester']['n']} ({s['digester']['dairies']}), none "
              f"{s['none']['k']}/{s['none']['n']} ({s['none']['dairies']}); O/E {s['digester']['k']/s['digester']['e']:.2f} vs "
              f"{s['none']['k']/s['none']['e']:.2f}; MH {s['mh']:.2f}; flux ratio {s['flux']:.2f}; perm p {p:.3f}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--plumes", required=True)
    b.add_argument("--scenes", required=True)
    b.add_argument("--cadd", required=True)
    b.add_argument("--out", default="dairy_passes_latest.csv")
    b.add_argument("--legacy", action="store_true", help="replay original timestamp/platform grouping and input order")
    b.add_argument("--fetch-scenes", action="store_true")
    b.add_argument("--control", action="store_true")
    s = sub.add_parser("stats")
    s.add_argument("--passes", default="dairy_passes.csv")
    s.add_argument("--perm", type=int, default=20000)
    s.add_argument("--boot", type=int, default=4000)
    s.add_argument("--boot-clogit", type=int, default=400)
    a = ap.parse_args()
    build(a) if a.cmd == "build" else stats(a)


if __name__ == "__main__":
    main()
