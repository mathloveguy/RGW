"""Read cached public Carbon Mapper results, optionally retrieving missing files."""

import json
import subprocess
import time
from itertools import count
from urllib.parse import urlsplit

SEARCH = "https://api.carbonmapper.org/api/v1/stac/search"
PLUMES = (
    "https://api.carbonmapper.org/api/v1/catalog/plume-csv?plume_gas=CH4&instrument=tan&limit=50000"
)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def download(dest, url, fetch, body=None):
    if dest.exists():
        return dest
    if not fetch:
        raise FileNotFoundError(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    args = [
        "curl",
        "--proto",
        "=https",
        "--proto-redir",
        "=https",
        "-fsSL",
        "--max-time",
        "90",
        "--retry",
        "2",
    ]
    if body is not None:
        args += ["-H", "Content-Type: application/json", "--data", json.dumps(body)]
    payload = subprocess.check_output(args + ["--", url])
    with dest.open("xb") as f:
        f.write(payload)
    time.sleep(0.6)
    return dest


def search(base, collections, bbox, interval, fetch):
    """Follow Carbon Mapper STAC POST pagination. Cache the complete pages separately."""
    body = {
        "collections": list(collections),
        "bbox": list(bbox),
        "datetime": interval,
        "limit": 100,
    }
    url = SEARCH
    seen = set()
    for page in count(1):
        require(
            urlsplit(url)._replace(query="").geturl() == SEARCH and url not in seen,
            "unexpected STAC link",
        )
        seen.add(url)
        path = base.with_name(f"{base.name}_{page}.json")
        doc = json.loads(download(path, url, fetch, body).read_bytes())
        for row in doc["features"]:
            require(row["collection"] in collections, "unexpected collection")
            if str(row["properties"].get("platform", "")).startswith("tan"):
                yield row
        links = [link for link in doc["links"] if link["rel"] == "next"]
        if not links:
            return
        require(len(links) == 1 and links[0]["method"] == "POST", "unexpected STAC pagination")
        url, body = links[0]["href"], links[0]["body"]
