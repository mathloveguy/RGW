"""2025 US landfill engine generation and spare capacity. Python 3.10+, no packages."""
import argparse
import csv
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
import math
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

DIGEST = {
    "eia8602025.zip": "2b27929d26cc1da9ad6a530da1cac6718cd8496098ee560c4d47cfffd96d08ba",
    "f923_2025.zip": "1bff7092a86f6678c069c986829da5a23104048fc1aafb65b0776e3c904284de",
    "f923_2022.zip": "2f030b7da3802b9310ecd93ef98014890d3519e6d1db55e5a49173121e5e82e4",
    "landfilllmopdata.xlsx": "2fc1d72ca9c022fb3ce9225f3b4ae5466b0b9c28b7d7efe7a10d2ac1415a0aa6",
}
RHO = .0423 * .45359237 / 1000  # metric tonnes CH4 per scf
NET = 1012 / 11250 * .93 / 1000 / RHO  # net MWh per metric tonne delivered
YEAR = 8760
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def rows(file, member, columns, sheet=1):
    """Read selected columns from the pinned XLSX inputs."""
    columns = set(columns.split())
    if member:
        with ZipFile(file) as archive:
            member, = [name for name in archive.namelist() if member in name]
            file = BytesIO(archive.read(member))
    with ZipFile(file) as book:
        strings = ["".join(t.itertext()).strip()
                   for t in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        with book.open(f"xl/worksheets/sheet{sheet}.xml") as data:
            for _, row in ET.iterparse(data):
                if row.tag != NS + "row":
                    continue
                record = {}
                for cell in row:
                    col = cell.get("r").rstrip("0123456789")
                    if col in columns:
                        v = cell.findtext(NS + "v")
                        if v is not None:
                            record[col] = strings[int(v)] if cell.get("t") == "s" else v
                yield record
                row.clear()


def distance(site, landfill):
    lat, lat2 = map(math.radians, [float(site["J"]), float(landfill["J"])])
    dlon = math.radians(float(site["K"]) - float(landfill["K"]))
    return 12742 * math.asin(math.sqrt(math.sin((lat-lat2)/2)**2 +
                                      math.cos(lat)*math.cos(lat2)*math.sin(dlon/2)**2))


def screen(folder):
    for name, digest in DIGEST.items():
        if sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Source changed. Verify fields before using {name}.")
    form = folder / "eia8602025.zip"
    stations = {r["C"]:r for r in rows(form, "2___Plant", "C G J K") if r.get("C")}
    gens = defaultdict(list)
    for r in rows(form, "3_1_Generator", "C I P R S U X AA AD AH"):
        if r.get("I") == "IC" and r.get("X") == "OP":
            gens[r["C"]].append(r)
    active = {k:g for k,g in gens.items() if any(x["AH"] == "LFG" for x in g)}
    engines = [x for g in active.values() for x in g if x["AH"] == "LFG"]
    print("Operating sites, engines, nameplate MW", len(active), len(engines),
          round(sum(float(x["P"]) for x in engines), 1))
    generation = defaultdict(list)
    for year in (2022, 2025):
        for r in rows(folder / f"f923_{year}.zip", "Schedules_2_3_4_5", "A B G N O CP CR CS"):
            if r.get("N") == "IC" and r.get("A") in active:
                assert r["CS"] == str(year) and r["G"] == stations[r["A"]]["G"]
                generation[year, r["A"]].append(r)
    lm = rows(folder / "landfilllmopdata.xlsx", None, "B D J K AF AG AH AI AL AM", 2)
    assert next(lm)["AL"] == "LFG Flared (mmscfd)"
    landfills = [l for l in lm if l.get("J") and l.get("K")]
    assert len(landfills) == 2323
    close, reverse = defaultdict(list), defaultdict(list)
    for k in active:
        t = stations[k]
        for l in landfills:
            if l["D"] == t["G"] and distance(t, l) <= 2:
                close[k].append(l)
                reverse[l["B"]].append(k)

    eligible, samples = [], []
    for k, g in active.items():
        # Keep single-fuel, non-CHP engines operating before 2025.
        if any(x["AH"] != "LFG" or int(x["AA"]) >= 2025 or
               x["AD"] != "N" or x["U"] == "Y" for x in g):
            continue
        recent = generation[2025, k]
        if len(recent) != 1 or recent[0]["O"] != "LFG" or recent[0]["B"] != "N":
            continue
        gross = sum(float(x["P"]) for x in g)
        limit = sum(min(float(x[c]) for c in ("P","R","S")) for x in g)
        net = float(recent[0]["CR"])
        if not 0 < net <= limit * YEAR:
            continue
        row = dict(id=k, gross=gross, limit=limit, net=net)
        eligible.append(row)
        if len(close[k]) != 1:
            continue
        l = close[k][0]
        if len(reverse[l["B"]]) != 1 or l.get("AF") != "Yes":
            continue
        if l.get("AH") != "2022" or l.get("AM") != "2022" or not all(l.get(c) for c in ("AI","AG","AL")):
            continue
        old = generation[2022, k]
        if len(old) != 1 or old[0]["O"] != "LFG" or old[0]["B"] != "N":
            continue
        factor = 365e6 * float(l["AI"]) / 100 * RHO
        collected, flared = [float(l[c])*factor for c in ("AG","AL")]
        if not (0 <= flared <= collected and collected > 0):
            continue
        engine = float(old[0]["CP"]) * 1e6 / 1012 * RHO
        if engine <= 0 or float(old[0]["CR"]) <= 0:
            continue
        samples.append(dict(row, landfill=l["B"], km=distance(stations[k],l),
                            col=collected, flare=flared, ratio=(engine+flared)/collected,
                            old=float(old[0]["CR"])))
    return eligible, samples


def room(site, uptime=.93):
    annual = min(site["limit"], .93*site["gross"]) * uptime * YEAR
    return max(0, annual-site["net"]) / NET


def summarize(sites, change, uptime, reserve, price, fixed):
    load = [min(change*s["col"], max(0, room(s, uptime)-reserve*s["flare"])) for s in sites]
    # Fixed is a hypothetical annual burden including capital recovery.
    accepted = [q for q in load if q * NET * (price-35) > fixed]
    return (len(sites), sum(q > 0 for q in load), round(sum(load)), len(accepted), round(sum(accepted)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("inputs", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    pool, pairs = screen(args.inputs)
    consistent = [s for s in pairs if .8 <= s["ratio"] <= 1.2]
    assert len({s["landfill"] for s in pairs}) == len(pairs)
    for group in [pool, pairs, consistent]:
        print("Sites, net MWh, room t CH4", len(group), round(sum(s["net"] for s in group)),
              round(sum(map(room, group))))
    print("Consistent subset, total collected and flared t CH4",
          round(sum(s["col"] for s in consistent)), round(sum(s["flare"] for s in consistent)))
    print("Net MWh per t CH4", round(NET, 6))
    # Independent dimensional check, using reported volume and the efficiency directly.
    expected = 3.884e6 * .449 * 365 * .10 * 1012 / 11250 * .93 / 1000
    jed, = [s for s in consistent if s["id"] == "60701"]
    assert jed["landfill"] == "11621"
    assert math.isclose(min(.10*jed["col"], room(jed)-jed["flare"]) * NET, expected)
    print("JED example", round(expected, 1), "MWh at", round(35+50000/expected, 2), "USD/MWh")
    # Higher prior generation makes use of apparent capacity a worse bet.
    marina, = [s for s in consistent if s["id"] == "10748"]
    assert room(marina) > marina["flare"] > room(dict(marina, net=marina["old"]))
    print("Marina proxy residual room after flare reserve in t CH4",
          round(room(marina)-marina["flare"]), 0)
    with args.output.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["cohort","new_fraction","uptime","flare_reserve","USD_per_MWh",
                    "USD_annual_charge","n","positive_room","intake_t_CH4","cash_positive_n",
                    "cash_positive_intake_t_CH4"])
        for name, subset in [("all_pairs", pairs), ("consistent", consistent),
                             ("within_1km", [s for s in consistent if s["km"]<=1]),
                             ("higher_prior_output", [dict(s, net=max(s["net"], s["old"])) for s in consistent])]:
            for change, uptime, reserve, price, fixed in [
                (.10, .93, 1, 75, 50000), (.05, .93, 1, 75, 50000),
                (.10, .93, 0, 75, 50000), (.10, .80, 1, 75, 50000),
                (.10, .93, 1, 50, 50000), (.10, .93, 1, 75, 100000),
                (.05, .80, 1, 50, 50000)]:
                w.writerow([name, change, uptime, reserve, price, fixed,
                            *summarize(subset, change, uptime, reserve, price, fixed)])


if __name__ == "__main__":
    main()
