"""Fetch public New Mexico events and Carbon Mapper Permian STAC inputs.

Data by Carbon Mapper®, subject to its non-commercial terms.

Use a local directory outside the repository. No operator or facility names.
"""

import argparse
import json
from pathlib import Path
import subprocess
import time
from urllib.parse import urlencode, urlsplit

URL = ("https://services.arcgis.com/jDGuO8tYggdCCnUJ/arcgis/rest/services/"
       "New_Mexico_Gaseous_Oil_and_Gas_Releases/FeatureServer/0/query")
WHERE = ("Incident_Date >= DATE '2024-08-01' AND Incident_Date < DATE '2026-06-30' "
         "AND Latitude >= 32.0 AND Latitude <= 33.2 AND Longitude >= -104.6 AND Longitude <= -103.064")
FIELDS = ("OBJECTID,Incident_ID,Latitude,Longitude,Incident_Date_String,Incident_Type,"
          "Spill_Cause,Spill_Material,Dataset_Source")


def query(**params):
    url = URL + '?' + urlencode(dict(f="json", returnGeometry="false", **params))
    data = json.loads(subprocess.check_output(["curl", "-fsSL", "--retry", "2", "--max-time", "75", url]))
    if "error" in data:
        raise ValueError(data["error"])
    return data


def releases():
    expected = query(where=WHERE, returnCountOnly="true")["count"]
    last, rows = -1, []
    while len(rows) < expected:
        data = query(where=f"{WHERE} AND OBJECTID > {last}", outFields=FIELDS,
                     resultRecordCount=2000, orderByFields="OBJECTID ASC")
        if not data["features"]:
            raise ValueError("Missing a page of incidents")
        for row in data["features"]:
            fields = row["attributes"]
            if fields["OBJECTID"] <= last:
                raise ValueError("Objects out of order")
            last = fields["OBJECTID"]
            rows.append(fields)
    if len(rows) != expected:
        raise ValueError("Count changed during retrieval")
    print(f"{len(rows):,} raw records")
    return rows


STAC = "https://api.carbonmapper.org/api/v1/stac/search"
FIELDS_CM = {
    "scenes": "datetime platform cm:scene:cloud_cover_pct cm:pod updated",
    "plumes": ("datetime platform cm:plume:sector cm:plume_latitude cm:plume_longitude "
               "cm:emission cm:emission_uncertainty cm:scene:cloud_cover_pct"),
}


def stac(kind):
    """Keep the fields used in the December 20 catalog snapshot."""
    fields = FIELDS_CM[kind].split()
    level = "l2b" if kind == "scenes" else "l4a"
    for version in ["", *"abcdefg"]:
        col = f"{level}-ch4-mfa-v3{version}"
        url = STAC
        body = dict(collections=[col], bbox=[-104.6, 31.0, -101.5, 33.2],
                    datetime="2024-08-01/2026-11-30", limit=100)
        seen = set()
        while url:
            if (urlsplit(url).scheme, urlsplit(url).netloc) != ("https", "api.carbonmapper.org"):
                raise ValueError("Review changed STAC pagination host")
            key = (url, json.dumps(body, sort_keys=True))
            if key in seen:
                raise ValueError("Repeated page")
            seen.add(key)
            cmd = ["curl", "-fsS", "--retry", "2", "--max-time", "75"]
            if body is not None:
                cmd += ["-H", "Content-Type: application/json", "--data", json.dumps(body)]
            response = json.loads(subprocess.check_output(cmd + [url]))
            for f in response["features"]:
                p = f["properties"]
                if str(p.get("platform", "")).startswith("tan"):
                    yield dict(id=f["id"], collection=f.get("collection", col),
                               geometry=f["geometry"], properties={k: p.get(k) for k in fields})
            nxt = next((x for x in response.get("links", []) if x["rel"] == "next"), None)
            url = nxt["href"] if nxt else None
            body = nxt.get("body") if nxt and nxt.get("method", "GET").upper() == "POST" else None
            time.sleep(0.2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    args.folder.mkdir(exist_ok=True, parents=True)
    target = args.folder / "nm_permian_releases.json"
    if not target.exists():
        data = releases()
        with target.open("x") as f:
            json.dump(data, f, separators=(",", ":"))
    for kind in FIELDS_CM:
        target = args.folder / f"permian_{kind}.json"
        if not target.exists():
            data = list(stac(kind))
            print(f"{len(data):,} raw {kind}")
            with target.open("x") as f:
                json.dump({"features": data}, f)
