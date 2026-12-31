"""Checks candidates.csv and writes frozen.csv. Standard library, no network."""
import csv, pathlib, re

here = pathlib.Path(__file__).resolve().parent
def read(p): return list(csv.DictReader(open(p, newline="")))
rows = read(here / "candidates.csv")
keys = {r["key"] for r in read(here / "sources.csv")}
# Rows marked "third search only" are this list itself, merged into the parent file later, so they are not "earlier".
earlier = [r["site"] for r in read(here.parent / "sites.csv") if not r["found_by"].startswith("third search")]
earlier += [r["name"] for r in read(here.parent / "second" / "candidates.csv")]

COMMON = set("carbide lime slag yard pile heap sludge dump dumps soda the of and waste landfill lagoons plant works "
             "county city group chemical old open site pond ponds mud paper mill kiln residue industrial park estate port west limestone yards heaps former works district town village dumping hills hill yunnan sichuan xinjiang ash".split())
def words(s): return {w for w in re.findall(r"[a-z]{3,}", s.lower())} - COMMON
for r in rows:
    for name in earlier:
        shared = words(r["name"]) & words(name)
        assert not shared, (r["id"], name, shared)

assert len({r["id"] for r in rows}) == len(rows) >= 15
countries = {r["country"] for r in rows}
assert len(countries) >= 5
for r in rows:
    assert r["verdict"] in {"idle and reactive", "used", "already carbonated", "unknown"}, r["id"]
    assert r["tonnes_tag"] in ("S", "D", "A", "U"), r["id"]
    assert all(k in keys for k in r["source_key"].split(";")), r["id"]

def stock(tag):  # named stocks with a mass in tonnes; mixed materials, not additive as lime
    return [r for r in rows if r["kind"] == "stock" and r["unit"] == "t" and r["tonnes"] and r["tonnes_tag"] == tag]
out = [("item", "value", "note"),
       ("candidates", len(rows), ""), ("countries", len(countries), ""),
       ("stock_tonnes_tag_S", sum(int(r["tonnes"]) for r in stock("S")), "mixed materials, not additive as lime"),
       ("stock_tonnes_tag_U", sum(int(r["tonnes"]) for r in stock("U")), "unverified"),
       ("of_which_soda_sludge_T08", 11130000, "hydroxide not reported"),
       ("stocks_of_10000_t_or_more", sum(int(r["tonnes"]) >= 10000 for t in "SU" for r in stock(t)), ""),
       ("candidates_under_10000_t_stock", sum(int(r["tonnes"]) < 10000 for t in "SU" for r in stock(t)), ""),
       ("sites_with_verdict_idle_and_reactive", sum(r["verdict"] == "idle and reactive" for r in rows), ""),
       ("sites_with_free_lime_share_of_the_heap", 0, "none reported in anything read")]
with open(here / "frozen.csv", "w", newline="") as f:
    csv.writer(f, lineterminator="\n").writerows(out)
for row in out:
    print(*row, sep=" | ")
