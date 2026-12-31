"""Checks candidates.csv and writes frozen.csv. Standard library, no network."""
import csv, pathlib

here = pathlib.Path(__file__).resolve().parent
rows = list(csv.DictReader(open(here / "candidates.csv", newline="")))
keys = {r["key"] for r in csv.DictReader(open(here / "sources.csv", newline=""))}
assert len({r["id"] for r in rows}) == len(rows) >= 25
countries = {r["country"] for r in rows}
assert len(countries) >= 8
VERDICTS = {"idle and reactive", "used", "already carbonated", "unknown"}
for r in rows:
    assert r["verdict"] in VERDICTS and r["tonnes_tag"] in "SDAU" and r["tonnes_tag"], r["id"]
    assert all(k in keys for k in r["source_key"].split(";")), r["id"]

def total(tag):  # dry-or-as-reported tonnes of named sites; excludes the US national figure, liquid, m3, flows
    return sum(float(r["tonnes"]) for r in rows
               if r["kind"] == "stock" and r["unit"] == "t" and r["tonnes_tag"] == tag and r["id"] != "C11")

K = 0.59  # t CO2 per t Ca(OH)2
# id: (tonnes or m3, (dry t per unit low, high), (Ca(OH)2 share low, high), inputs)
CASES = {
    "C01": (3.1e6, (0.6, 1.0), (0.7, 0.8), "mass S 2018; dry fraction and share A"),
    "C16": (1.5e6, (0.5, 0.8), (0.5, 0.8), "m3 S; dry density and share A"),
    "C17": (3.6e5, (0.6, 1.0), (0.4, 0.7), "mass S 2011; dry fraction and share A"),
    "C13": (2.0e7, (0.5, 1.0), (0.04, 0.10), "mass U; share U generic; dry fraction A"),
}
out = [("item", "value", "note"),
       ("candidates", len(rows), ""), ("countries", len(countries), ""),
       ("stock_tonnes_tag_S", round(total("S")), "named sites, unit t; mixed materials, not additive as lime"),
       ("stock_tonnes_tag_U", round(total("U")), "unverified"),
       ("sites_with_verdict_idle_and_reactive", sum(r["verdict"] == "idle and reactive" for r in rows), ""),
       ("sites_with_a_current_site_assay", 0, "no opened source gives a recent portlandite assay of a heap")]
for cid, (m, dry, share, note) in CASES.items():
    for end, i in (("low", 0), ("high", 1)):
        out.append((f"co2_ceiling_{cid}_{end}_t", round(m * dry[i] * share[i] * K, -3), note))
with open(here / "frozen.csv", "w", newline="") as f:
    csv.writer(f, lineterminator="\n").writerows(out)
for row in out:
    print(*row, sep=" | ")
