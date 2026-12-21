"""Public event dates, case windows and MARS product linkage."""
import csv
import hashlib
import io
import zipfile
from datetime import date, timedelta

# Last excluded date, MGRS tile, first excluded date.
CASES = {
    "DZA_S_012": (date(2024, 10, 15), "T31SGR", date(2024, 10, 15)),
    "YEM_S_004": (date(2025, 4, 13), "T38PPC", date(2025, 4, 11)),
    "TKM_S_406": (date(2026, 3, 7), "T41SMC", date(2026, 3, 7)),
    # Positive comparison selected separately. Keep the original whole-month exclusion after verifying the day.
    "TKM_S_053": (date(2025, 7, 31), "T41TME", date(2025, 7, 1)),
    # Separate stress test with a late-entering plume in the first six months.
    "LBY_S_101": (date(2025, 6, 6), "T34RCS", date(2025, 6, 6)),
}
ARCHIVE = "79df38b1481c02ba03f438fd6974ce09a3df4a3b2598747a2f49a29f76b9883a"


def dates(sid):
    if sid == "TKM_S_053":
        return date(2024, 7, 1), date(2026, 7, 31)
    day = CASES[sid][0]
    if sid == 'LBY_S_101':
        return day - timedelta(days=365), date(2026, 10, 31)
    return day - timedelta(days=365), min(day + timedelta(days=365), date(2026, 10, 31))


def phase(sid, day):
    end, _, start = CASES[sid]
    return "before" if day < start else "after" if day > end else "exclude"


def product_key(name):
    parts = name.split("_")
    return parts[0], parts[2], parts[4], parts[5]


def load_archive(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != ARCHIVE:
        raise ValueError("Check archive version, case IDs, dates and labels before updating.")
    with zipfile.ZipFile(path) as z:
        def rows(kind):
            with io.TextIOWrapper(z.open("unep_methanedata_detected_" + kind + ".csv"),
                                  encoding="utf-8") as f:
                yield from (r for r in csv.DictReader(f) if r["source_id"] in CASES)

        sources = {r["source_id"]: r for r in rows("sources")}
        labels = {sid: {} for sid in CASES}
        for r in rows("plumes"):
            sid = r["source_id"]
            day = date.fromisoformat(r["plume_date_utc"][:10])
            lo, hi = dates(sid)
            if "Sentinel-2" not in r["satellite"] or not lo <= day <= hi:
                continue
            key = product_key(r["tile"])
            assert key[1][:8] == day.strftime("%Y%m%d")
            assert key not in labels[sid]
            labels[sid][key] = r
    assert set(sources) == set(CASES)
    return sources, labels
