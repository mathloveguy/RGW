#!/usr/bin/env python3
"""Write situations.csv: the best examined design in each situation against the common current cost.

Reads the ratios.csv and maturity.csv of the checked notes and ../baseline_t3/common_c0.csv.
Percentages are always recomputed on the common current cost (middle), not copied from a note.
Nothing here is a new estimate. Run from this folder: python3 -I build_table.py
"""
import csv
import re

NOTES = ["limits_t3", "gulf_t3", "geo_basalt_t3", "cold_wind_t3", "desert_t3", "ocean_t3", "mineral_t3",
         "airstream_t3", "humid_tropics_t3", "spec_t3", "korea_t3", "rock_sea_t3", "china_t3",
         "combo_t3", "invent_t3"]


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


RATIOS = {n: read(f"../{n}/ratios.csv") for n in NOTES}
C0 = {r["situation"]: r for r in read("../baseline_t3/common_c0.csv")}

# humid_tropics_t3 treats places that are not in the common table: its own C0 (same model, as designed) is used.
TROPICS = []
for r in RATIOS["humid_tropics_t3"]:
    if r["design"].startswith("H "):
        c0, low = float(r["current_cost_usd_per_net_t"]), float(r["current_cost_low"])
        TROPICS.append(r["situation"])
        C0["tropics_" + r["situation"]] = {
            "place": r["place"], "route_class": "machine: model, from humid_tropics_t3 (place not in the common table)",
            "C0_low": low, "C0_middle": c0, "target_3pct_of_low": 0.03 * low, "target_3pct_of_middle": 0.03 * c0}

# china_t3 (checked later than the common table) replaces that table's 788 for Ordos, a small sorbent plant,
# by the cheaper hydroxide plant as designed there, and adds Gujarat: the table's own rule is to keep the lower figure.
for key in ("ordos", "gujarat"):
    r = next(x for x in RATIOS["china_t3"] if x["situation"] == key)
    c0, low = float(r["current_cost_usd_per_net_t"]), float(r["current_cost_low"])
    C0[key] = {"place": r["place"], "route_class": "machine: model, from china_t3",
               "C0_low": low, "C0_middle": c0, "target_3pct_of_low": 0.03 * low, "target_3pct_of_middle": 0.03 * c0}

MACHINE, ROCK, SEA = "machine", "rock on land", "seawater route"
COMBO = "composite of elements from several notes"
INVENT = "machine that needs three inventions nobody has made"
RESEARCH = "research only: unmeasured, and not permitted beyond research"
YARD = "yardstick, not a design"

# Stage of the (if it works, expected) figures of a row, by the wording of its note. "later (n-th) plant ...
# expected: first plant" (desert_t3, ocean_t3) and the humid_tropics_t3 rows mix the two stages in one row.
def stages(note, r):
    m = r["maturity"]
    if m.startswith("floor and if it works: later") or (note == "humid_tropics_t3" and m.startswith("mature")):
        return "mature", "first"
    if m.startswith("mature") or "mature" in m:
        return "mature", "mature"
    return "first", "first"


def code(r):
    """First word of a design name, e.g. PH, WK, D1: joins the first and the mature row of a design."""
    return r["design"].split()[0].rstrip(":")


def maturity(note, place, design):
    """Plants to be built before 'mature', and the plant size, as the note gives them."""
    if note == "geo_basalt_t3":
        for r in read("../geo_basalt_t3/maturity.csv"):
            if place.startswith(r["place"]) and r["design"] == design:
                return r["plants_of_100000_t"], "0.1 Mt a year"
    if note == "cold_wind_t3":
        for r in read("../cold_wind_t3/maturity.csv"):
            if r["situation"] == place and r["design"] == design:
                return r["plants_of_0.5_Mt"], "0.5 Mt a year"
    if note == "gulf_t3" and design in ("PH", "GH"):
        n = [int(r["plants_of_500kt"]) for r in read("../gulf_t3/maturity.csv")
             if r["learning_per_doubling"] == "0.08" and "from STRATOS" in r["case"]]
        return f"{min(n)}-{max(n)}", "0.5 Mt a year"
    if note == "china_t3":
        for r in read("../china_t3/maturity_path.csv"):
            if r["design"] == design:
                return r["plants_of_500kt"], "0.5 Mt a year"
    if note == "combo_t3":
        for r in read("../combo_t3/maturity.csv"):
            if r["composite"] == f"{design} {place}":
                return r["plants_before_mature"], r["plant_size_mt"] + " Mt a year"
    if note == "invent_t3":
        return "about ten doublings", ""
    if note == "korea_t3":
        for r in RATIOS[note]:
            n = re.search(r"([\d,]+-[\d,]+) plants", r["maturity"])
            if code(r) == design and n:
                return n.group(1).replace(",", ""), "0.5 Mt a year"
    if note == "humid_tropics_t3" and design == "H":
        return "about 2900", "large plants"
    return "not estimated", ""


# situation key in common_c0.csv, label, kind, [(note, text found in the row's situation or place, designs)]
ANY = None
PLAN = [
    ("permian", MACHINE, [("gulf_t3", "Permian", ANY)]),
    ("gulf_us", MACHINE, [("gulf_t3", "Gulf Coast", ANY)]),
    ("iceland", MACHINE, [("geo_basalt_t3", "Iceland", ANY)]),
    ("iceland", MACHINE, [("spec_t3", "iceland", ANY)]),
    ("kenya", MACHINE, [("geo_basalt_t3", "Kenya", ANY)]),
    ("norway", MACHINE, [("cold_wind_t3", "norway", ANY)]),
    ("quebec", MACHINE, [("cold_wind_t3", "quebec", ANY)]),
    ("alberta", MACHINE, [("cold_wind_t3", "alberta", ANY)]),
    ("patagonia", MACHINE, [("cold_wind_t3", "patagonia", ANY)]),
    ("wyoming", MACHINE, [("cold_wind_t3", "wyoming", ANY)]),
    ("oman", MACHINE, [("desert_t3", "oman", ("D1", "D2"))]),
    ("arabian_gulf", MACHINE, [("desert_t3", "gulf", ("D1", "D2"))]),
    ("atacama", MACHINE, [("desert_t3", "atacama", ("D1", "D2"))]),
    ("australia", MACHINE, [("desert_t3", "australia", ("D1", "D2"))]),
    ("korea", MACHINE, [("korea_t3", "korea", ("K1", "K1E", "K2"))]),
    ("ordos", MACHINE, [("china_t3", "ordos", ANY)]),
    ("gujarat", MACHINE, [("china_t3", "gujarat", ANY)]),
    ("niederaussem", MACHINE, [("airstream_t3", "Niederaussem", ANY)]),
    ("cheyenne", MACHINE, [("airstream_t3", "Cheyenne", ANY)]),
    *[("tropics_" + k, MACHINE, [("humid_tropics_t3", k, ("H", "D1", "D2"))]) for k in TROPICS],
    ("permian", MACHINE, [("mineral_t3", "Magnesia or lime", ANY)]),
    ("mount_keith_tailings", ROCK, [("mineral_t3", "Ultramafic", ANY)]),
    ("oman", ROCK, [("mineral_t3", "Peridotite", ANY), ("desert_t3", "oman", ("D3",))]),
    ("brazil", ROCK, [("mineral_t3", "Crushed basalt", ANY)]),
    ("permian", COMBO, [("combo_t3", "permian", ANY)]),
    ("iceland", COMBO, [("combo_t3", "iceland", ANY)]),
    ("kenya", COMBO, [("combo_t3", "kenya", ANY)]),
    ("ordos", COMBO, [("combo_t3", "ordos", ANY)]),
    ("oman", COMBO, [("combo_t3", "oman", ANY)]),
    ("australia", INVENT, [("invent_t3", "australia", ANY)]),  # its Oman case is not carried: see its check section
    ("quebec", ROCK, [("spec_t3", "quebec", ANY)]),
    ("oman", RESEARCH, [("spec_t3", "oman", ANY)]),
    # rock_sea_t3: fine rock only (its surf sand breaks a nickel guideline) and only the two places with their own C0
    ("norway", RESEARCH, [("rock_sea_t3", "Norway", ("fine",))]),
    ("oman", RESEARCH, [("rock_sea_t3", "Oman", ("fine",))]),
    ("korea", SEA, [("korea_t3", "korea", ("S",))]),
    ("halifax", SEA, [("ocean_t3", "halifax", ANY)]),
    ("tuas", SEA, [("ocean_t3", "singapore", ANY)]),
    ("arabian_gulf", SEA, [("ocean_t3", "taweelah", ANY)]),
    ("england", SEA, [("ocean_t3", "weymouth_50kt", ANY)]),
]
PLACE = {  # where the design's place is not the place named in the common table's row
    "Magnesia or lime": "Tracy, California",
    "Peridotite": "Hajar mountains, Oman (rock)",
    "taweelah": "Taweelah, Abu Dhabi (seawater)",
    "quebec_heap": "Thetford Mines, Quebec",
    "oman_sea": "north coast of Oman, in the sea",
    "norway_shelf": "Stad coast, Norway, in the sea",
    "oman_shelf": "Muscat to Fujairah coast, Oman, in the sea",
    "korea_slag": "Korea, steel slag in an outfall",
    "australia": "Moomba, Australia",  # the common row also names Mount Keith, about 1,940 km away
    "invent": "Mount Keith, Western Australia",
}
REMARK = {
    "Magnesia or lime": "C0 borrowed from Ector County, Texas, the cheapest plant orderable; no cost is published for Tracy",
    "Peridotite": "C0 is the capture machine at that place: no current cost of spread rock exists; on the "
                  "note's own C0 of 433, itself a paper design, the percentages are higher",
    "invent": "expected if the inventions exist; with the judged chance that they can be made, 401 mature and 1140 first; "
              "C0 is the machine modeled with the storage chain of Moomba",
    "combo": "stacks five or six untested elements; expected counts every element's chance of failure",
    "Ultramafic": "C0 is the modeled present practice of this route, not a machine; against a judged machine at the mine "
                  "(607 to 662) 13 to 14 % if it works and 20 to 22 % expected (redteam_t3, niche_t3); 25,400 t a year if it "
                  "works, about 47,000 only in the floor case; present practice at this mine is put at 420 if it works and 706 expected (desert_t3); "
                  "the cut rests mostly on a judged 25 dollars a pass; restart of the idle mine not counted",
    "quebec_heap": "C0 is the capture machine modeled for Becancour, Quebec",
    "oman_sea": "not a candidate: uptake in the sea is unmeasured; carry the land row for peridotite",
    "norway_shelf": "not a candidate: assumes dissolution 4-8 times faster than tanks have shown; research permits only",
    "oman_shelf": "not a candidate: deeper study of the idea in the row from spec_t3; same conditions as Norway",
    "korea_slag": "carried from other notes; expected figure is coarse; C0 is the capture machine in Korea; "
                  "almost all slag is already sold",
    "Cheyenne": "C0 takes no output loss from cold; cold_wind_t3 has 872 for southwest Wyoming",
    "weymouth_50kt": "context only: C0 is a developer's own estimate, not a current cost",
}
# The two lines that stop 3 %, as the README of the note names them (design code -> lines).
STOPS = {
    "PH:": "plant and compressor capital with its upkeep; kiln gas plus transport and storage",
    "GH:": "plant and compressor capital with its upkeep; kiln gas plus transport and storage",
    "wet-net": "installed equipment; staff, solution and storage",
    "breathing": "drilled holes (air permeability of the heap); power for the fans",
    "peridotite ground": "rock handled per tonne of CO2; grinding",
    "resin sheets over": "pipes in the tailings; sheets",
    "CF:": "electricity; module capital with its upkeep",
    "IG:": "plant capital with its upkeep; imported gas",
    "K1:": "plant capital with its upkeep; transport and offshore storage",
    "fine rock": "mill and its power; monitoring and the rock itself",
    "S:": "grinding and crew at small scale; slag already sold",
    "CT": "regeneration plant with its upkeep; storage",
    "DCH": "regeneration plant with its upkeep; compression, transport and storage",
    "H hydroxide": "plant capital; gas",
    "L brine": "equipment capital with its upkeep; solvent consumption",
    "WK ": "capital of contactor and regenerator with its upkeep; transport and storage",
    "WH ": "capital of contactor and regenerator with its upkeep; transport and storage",
    "D1 ": "first charge of magnesia; carbonation beds",
    "D2 ": "sheets and frames; labour and upkeep on them",
    "L fanless": "magnesia beds; upkeep and labour",
    "T rover": "spreading in thinner layers; monitoring",
    "P existing": "spreading and turning; haulage",
    "B quarry": "spreading; haulage",
    "M:": "bought magnesia with its freight; monitoring, registry and permits",
    "E:": "electricity; stack and water-handling equipment",
}


def stops(r):
    if r["design"][:3] in ("C1 ", "C2 ", "C3 ", "C4 "):  # combo_t3 names its two lines in the row itself
        return r["main_limit"]
    for k, v in STOPS.items():
        if r["design"].startswith(k):
            return v
    raise KeyError(r["design"])


def num(x):
    return f"{x:.3g}" if x < 1000 else f"{x:.0f}"


def pct(x, base):
    return "" if x is None else f"{100 * x / base:.1f}"


FIELDS = ["situation", "place", "kind", "class", "c0_low", "c0_middle", "c0_basis", "target_3pct_of_low",
          "target_3pct_of_middle", "best_design", "floor", "works_first", "works_mature", "expected_first",
          "expected_mature", "floor_pct", "works_first_pct", "works_mature_pct", "expected_first_pct",
          "expected_mature_pct", "plants_before_mature", "plant_size", "meets_if_it_works", "meets_expected",
          "two_lines_that_stop_3pct", "lowest_pct_any_design_floor", "lowest_pct_any_design_works_first",
          "lowest_pct_any_design_works_mature", "lowest_pct_any_design_expected_first",
          "lowest_pct_any_design_expected_mature", "designs_compared", "c0_in_the_note", "remark", "source_note"]
SLOTS = ["floor", "works_first", "works_mature", "expected_first", "expected_mature"]


def collect(specs):
    """Designs of a situation: code -> figures in the five slots."""
    out = {}
    for note, text, codes in specs:
        for r in RATIOS[note]:
            if not (r["situation"].startswith(text) or r["place"].startswith(text)):
                continue
            if codes and code(r) not in codes:
                continue
            if note == "combo_t3" and "all elements work" in r["maturity"]:
                continue  # the row with every element's chance of failure counted is the expected one
            if note == "invent_t3" and "chance that they can be made" in r["maturity"]:
                continue  # expected here supposes the inventions exist; the remark gives the other figures
            d = out.setdefault((note, code(r)), {"row": r, "note": note, **{s: None for s in SLOTS}})
            w, e = stages(note, r)
            d["works_" + w], d["expected_" + e] = float(r["if_it_works"]), float(r["expected"])
            f = float(r["floor"])
            d["floor"] = f if d["floor"] is None else min(f, d["floor"])
    if specs[0][0] == "humid_tropics_t3":  # first plant if it works, and mature expected, stand in other files
        for (note, c), d in out.items():
            for r in read("../humid_tropics_t3/results.csv"):
                if r["situation"] == specs[0][1] and code(r) == c:
                    d["works_first"] = float(r["first_plant_if_works"])
            for r in read("../humid_tropics_t3/checks.csv"):
                q = r["quantity"]
                if c == "H" and q.startswith("hydroxide, mature plant, expected") and q.endswith(", " + specs[0][1]):
                    d["expected_mature"] = float(r["value"])
    return out


def rank(d):
    """Best design: lowest expected cost when mature; where no note gives one, lowest if it works."""
    if d["expected_mature"] is not None:
        return 0, d["expected_mature"]
    return 1, min(x for x in (d["works_mature"], d["works_first"]) if x is not None)


def line(key, kind, specs):
    c = C0[key]
    low, mid = float(c["C0_low"]), float(c["C0_middle"])
    designs = collect(specs)
    best = min(designs.values(), key=rank)
    r, text = best["row"], specs[0][1]
    text = {("spec_t3", "quebec"): "quebec_heap", ("spec_t3", "oman"): "oman_sea",
            ("rock_sea_t3", "Norway"): "norway_shelf", ("rock_sea_t3", "Oman"): "oman_shelf"}.get((best["note"], text), text)
    if code(r) == "S":
        text = "korea_slag"
    if best["note"] in ("combo_t3", "invent_t3"):
        text = best["note"][:-3]
    works = [x for x in (best["works_first"], best["works_mature"]) if x is not None]
    exp = [x for x in (best["expected_first"], best["expected_mature"]) if x is not None]
    n, size = maturity(best["note"], r["situation"] if best["note"] in ("cold_wind_t3", "china_t3", "combo_t3") else r["place"]
                       if best["note"] != "geo_basalt_t3" else r["situation"], code(r))
    if best["works_mature"] is None:
        n = "no mature figure"
    out = {
        "situation": key, "place": PLACE.get(text, c["place"]), "kind": kind, "class": r["class"],
        "c0_low": num(low), "c0_middle": num(mid), "c0_basis": c["route_class"],
        "target_3pct_of_low": num(float(c["target_3pct_of_low"])), "target_3pct_of_middle": num(float(c["target_3pct_of_middle"])),
        "best_design": r["design"], "plants_before_mature": n, "plant_size": size,
        "meets_if_it_works": "yes" if min(works) <= 0.03 * mid else "no",
        "meets_expected": "yes" if min(exp) <= 0.03 * mid else "no",
        "two_lines_that_stop_3pct": stops(r), "designs_compared": len(designs),
        "c0_in_the_note": num(float(r["current_cost_usd_per_net_t"])),
        "remark": REMARK.get(text, ""), "source_note": best["note"]}
    for s in SLOTS:
        out[s] = "" if best[s] is None else num(best[s])
        out[s + "_pct"] = pct(best[s], mid)
        have = [d[s] for d in designs.values() if d[s] is not None]
        out["lowest_pct_any_design_" + s] = pct(min(have), mid) if have else ""
    return out


def yardsticks():
    """limits_t3: borrowed industrial prices. Not a design, so kept apart from every other row."""
    keys = {"Ector": "permian", "Hellisheidi": "iceland", "Shreveport": "gulf_us", "Ibri": "oman", "Cabo": "patagonia"}
    for start, key in keys.items():
        row = None
        for r in RATIOS["limits_t3"]:
            if r["place"].startswith(start):
                s = "first" if r["maturity"].startswith("first") else "mature"
                if row is None:
                    c = C0[key]
                    mid = float(c["C0_middle"])
                    row = {"situation": key, "place": r["place"], "kind": YARD, "class": r["class"],
                           "c0_low": num(float(c["C0_low"])), "c0_middle": num(mid), "c0_basis": c["route_class"],
                           "target_3pct_of_low": num(float(c["target_3pct_of_low"])), "target_3pct_of_middle": num(float(c["target_3pct_of_middle"])),
                           "best_design": "every line at the best price of a mature industry",
                           "floor": num(float(r["floor"])), "floor_pct": pct(float(r["floor"]), mid),
                           "plants_before_mature": "not estimated", "two_lines_that_stop_3pct": "",
                           "c0_in_the_note": num(float(r["current_cost_usd_per_net_t"])),
                           "remark": "floor here is reversible energy only", "source_note": "limits_t3"}
                row["works_" + s], row["works_" + s + "_pct"] = num(float(r["if_it_works"])), pct(float(r["if_it_works"]), mid)
                row["expected_" + s], row["expected_" + s + "_pct"] = num(float(r["expected"])), pct(float(r["expected"]), mid)
                row["two_lines_that_stop_3pct"] = r["main_limit"]
        yield row


def undesigned():
    """Places with a checked current cost but no design in a checked note."""
    for key in ("east_mesa", "midwest", "chhattisgarh"):
        c = C0[key]
        low, mid = float(c["C0_low"]), float(c["C0_middle"])
        yield {"situation": key, "place": c["place"], "kind": ROCK if "rock" in c["route_class"] else MACHINE,
               "class": "A", "c0_low": num(low), "c0_middle": num(mid), "c0_basis": c["route_class"],
               "target_3pct_of_low": num(float(c["target_3pct_of_low"])), "target_3pct_of_middle": num(float(c["target_3pct_of_middle"])),
               "best_design": "none examined", "source_note": "baseline_t3"}


rows = [line(*p) for p in PLAN] + list(yardsticks()) + list(undesigned())
with open("situations.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, FIELDS, restval="", lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print(len(rows), "rows written to situations.csv")
