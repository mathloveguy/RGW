"""Build situations.csv: every design carried for the stable-state 20 % target.

Reads ratios.csv of the notes that designed to the target and standing.csv of the note that put
all earlier designs on the same footing. No figure is typed here: rerun after a note changes or
a new one (NOTES) appears. A note whose README has no "## Independent check" section is listed as
"not yet checked" and never counted as a pass. Run: python3 -I build_table.py (from this folder).
"""
import csv, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROUTES = os.path.dirname(HERE)
NOTES = ["iceland_s20", "iceland2_s20", "texas_s20", "korea_s20", "mineral_s20", "sites2_s20",
         "newmine_s20", "searock_s20",
         # second round, 2 January 2027
         "iceland3_s20", "iceland4_s20", "iceland5_s20", "towers_s20", "limesea_s20", "asu_s20", "vented_s20",
         "brucite_sea_s20", "biogenic_s20", "newmine2_s20", "iceland6_s20", "lngcold_s20", "operating_s20", "wollastonite_s20"]
MACHINE_NOTES = {"iceland_s20", "iceland2_s20", "texas_s20", "iceland3_s20", "iceland4_s20", "iceland5_s20", "towers_s20",
                 "iceland6_s20", "lngcold_s20"}
# Not re-run after the later corrections to iceland4_s20 (packed surface, heat credit, tower air, number of plants).
LOW = {"iceland_s20", "iceland2_s20", "iceland3_s20", "iceland5_s20", "towers_s20"}
VENT_NOTES = {"asu_s20", "vented_s20"}   # equipment added to a plant that already vents CO2 taken from air or sea
SHARE = 0.20        # the target
ALSO_BELOW = 40.0   # earlier designs expected under this percent are all carried
# Earlier cases that a later checked note recomputed: outfall slag (korea_s20), and rock in the sea (searock_s20),
# whose earlier figures built only the best sites and left out crediting margin, burial, weather and closures; turned
# or churned tailings (mineral_s20, sites2_s20); by-product magnesia at Halifax (operating_s20).
REPLACED = r"slag in a power-station outfall|open shelf|breaking zone|^tilled|^weekly churning|^M: bulk by-product magnesia|into a warm sea"
# Listed, never ranked and never counted as a pass.
APART = {"searock_s20": "research only", "limesea_s20": "research only", "brucite_sea_s20": "no operating permit",
         "biogenic_s20": "outside the subject"}

COLUMNS = ["situation", "place", "kind", "design", "source_note", "status", "current_cost_usd_per_net_t",
           "target20_usd_per_net_t", "floor_usd",
           "steady_if_works_usd_low", "steady_if_works_usd_high", "steady_if_works_pct",
           "steady_expected_usd_low", "steady_expected_usd_high", "steady_expected_pct",
           "with_road_usd_low", "with_road_usd_high", "with_road_pct", "chance_never_stable",
           "plants_before_stable", "net_t_per_year_low", "net_t_per_year_high",
           "passes_steady_expected", "passes_with_road", "show_first", "main_limit"]

# Situation: first pattern found in the place (or, for the S20 notes, in situation and place).
SITUATIONS = [
    (r"Seeley's Bay", "Ontario, farmland"),
    (r"Tufts Cove|^Halifax", "Halifax, Canada, power-station outfall"), (r"[Rr]ivers", "Acid rivers, Nova Scotia and Norway"),
    (r"Midlothian", "Midlothian prospect, Ontario (no mine)"), (r"Ronnbacken", "Ronnbacken project, Sweden (no mine)"),
    (r"\[plant carbon\]", "Plant carbon (outside the subject)"),
    (r"Ras Laffan|Jebel Ali|Ras Al Khair", "Gulf states, beside existing plants"), (r"Ningxia", "North China (Ningxia)"),
    (r"Rotterdam", "Rotterdam"), (r"Sturgeon", "Alberta"), (r"Jim Bridger", "Wyoming, power station"),
    (r"Nova Scotia|Port-Daniel", "Eastern Canada, coast"), (r"Granasen", "Norway, coast"),
    (r"Hellisheidi|Iceland", "Iceland"), (r"Kenya|Olkaria", "Kenya"),
    (r"Dumont", "Dumont mine, Quebec (not built)"), (r"Mount Keith(?! tailing)", "Mount Keith mine, Australia (idle)"),
    (r"Baptiste", "Baptiste mine, British Columbia (not built)"),
    (r"Crawford", "Crawford mine, Ontario (not built)"),
    (r"Turnagain", "Turnagain mine, British Columbia (not built)"),
    (r"Thetford|Woodsreef|Baie Verte|Kostanay", "Asbestos residues"),
    (r"Ector", "West Texas"), (r"Louisiana|Port Neches", "Gulf coast"),
    (r"Korea|Dangjin|Samcheok|Pohang|Sudokwon|Yeongheung|Andong|recycling yard", "South Korea"),
    (r"Ordos", "North China (Ordos)"), (r"Gujarat", "India (Gujarat)"), (r"Kosovo", "Kosovo"),
    (r"Oman|Hajar", "Oman"), (r"Atacama|Moomba|Arabian Gulf|Taweelah", "Hot desert"),
    (r"Norway|Stad|Quebec \(Bec|Alberta|Wyoming \(south|Patagonia \(", "Cold and windy places"),
    (r"Nigeria|Ghana|Malaysia|Indonesia|Bahia|Singapore", "Hot and humid places"),
    (r"Sao Paulo", "Brazil, farmland"), (r"Zealand", "New Zealand, gravel roads"),
    (r"Cheyenne|Niederaussem", "Air already blown by others"),
]
# What must be shown first, in words: first pattern found in "design | place".
SHOW = [
    (r"wollastonite", "net tonnes of CO2 per tonne of rock: the registry's record of issuance, deductions and share weathered"),
    (r"magnesia (into|bought)", "a lasting waste classification; a source near the coast; an operating permit; the price paid"),
    (r"acid rivers", "net CO2 per tonne of stone, over several seasons"),
    (r"LNG-cold", "a supplier's price and a measured run on humid air; zeolite release under vacuum; a Korean store"),
    (r"lime carried|lime released|tidewater quarry|idle cement kilns|store at \$110", "uptake at sea; a permit beyond research"),
    (r"research only|open shelf|breaking zone|warm sea", "dissolution rate in the sea; monitoring; a permit beyond research"),
    (r"brucite.*outfalls", "share of ground ore that dissolves, before and after settling; a written ore quote; a permit"),
    (r"purifier|flash distillers", "composition of the vent gas and a quoted price for the retrofit"),
    (r"potassium carbonate", "steam boiled off with the CO2 from solution loaded in air"),
    (r"glycinate|re-designed for least", "solvent loss over two winters; release heat on air-loaded solution"),
    (r"rotating lifts|designed-in tailings|thin-layer gain|no thin layers", "uptake per hectare in field cells fed at the real deposition rate, with and without turning and thin layers; cost per pass"),
    (r"tilled|thinner lifts", "extra uptake on paired turned and untouched plots for a year; then a whole facility credited for years"),
    (r"kimberlite", "extra uptake from turning, on paired plots; the uptake measured so far is small"),
    (r"churning", "extra uptake on paired churned and untouched plots at a mine"),
    (r"amino-acid|wet nets", "solvent loss over two winters; measured heat; yearly outdoor output"),
    (r"slag in", "share of ground slag that dissolves in real cooling water; spare slag; consent"),
    (r"heap|chrysotile", "air permeability of the heap (two-hole test); then a pilot"),
    (r"peridotite", "share of rock that reacts on plots; an inventory of quarry fines"),
    (r"ash|slag fines", "free lime, and carbon in a turned lift beside an untouched one"),
    (r"waste lime", "state of the heap; permission"),
    (r"foreign store|shipped abroad", "a shipping chain and a foreign store; falling plant cost"),
    (r"Korean offshore|shared offshore", "a Korean store in operation; falling plant cost"),
    (r"hydroxide|hub", "the first large plant at design output; falling plant cost"),
]


def rows(*path):
    with open(os.path.join(ROUTES, *path), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def span(text):
    """'142-252' -> (142, 252); '174' -> (174, 174); words -> None."""
    m = re.fullmatch(r"\s*([\d.]+)(?:\s*-\s*([\d.]+))?\s*", str(text))
    return (float(m[1]), float(m[2] or m[1])) if m else None


def num(x):
    return "" if x is None else f"{x:.0f}" if abs(x) >= 100 else f"{x:.3g}"


def pct(s, c0, given=None):
    """Percent of today's cost: the note's own ratio where it gives one, otherwise from the dollars."""
    if not s:
        return ""
    a, b = (f"{v:.1f}" for v in given or [100 * v / c0 for v in s])
    return a if a == b else f"{a}-{b}"


def find(table, text, default=""):
    return next((name for pat, name in table if re.search(pat, text)), default)


def verdict(s, target, checked):
    if not s:
        return "not computed"
    if not checked:
        return "check pending"
    return "yes" if s[1] <= target else "no" if s[0] > target else "on some readings only"


def record(place, kind, design, note, status, c0, floor, b, c, d, r, tonnes, given, apart=""):
    target = SHARE * c0
    out = dict(situation=find(SITUATIONS, place, place), place=place, kind=kind, design=design, source_note=note,
               status=status, current_cost_usd_per_net_t=num(c0), target20_usd_per_net_t=num(target), floor_usd=floor)
    for name, s, p in zip(("steady_if_works", "steady_expected", "with_road"), (b, c, d), given):
        out[name + "_usd_low"], out[name + "_usd_high"] = (num(s[0]), num(s[1])) if s else ("", "")
        out[name + "_pct"] = pct(s, c0, p)
    checked = status != "not yet checked"
    out.update(chance_never_stable=r["chance_never_stable"], plants_before_stable=r["plants_before_stable"],
               net_t_per_year_low=num(tonnes[0]) if tonnes else "", net_t_per_year_high=num(tonnes[1]) if tonnes else "",
               passes_steady_expected=apart or verdict(c, target, checked),
               passes_with_road=apart or verdict(d, target, checked),
               show_first=find(SHOW, design + " | " + place, r["main_limit"]), main_limit=r["main_limit"])
    if re.search(r"assumed (turning )?gain", design) and out["passes_steady_expected"] not in ("no", "check pending"):
        out["passes_steady_expected"] = "only on an assumed gain"  # a reading, not counted as a pass
    out["_order"] = 100 * c[0] / c0 if c else 1e9
    return out


def from_s20(note):
    readme = os.path.join(ROUTES, note, "README.md")
    if not (os.path.exists(readme) and os.path.exists(os.path.join(ROUTES, note, "ratios.csv"))):
        return None
    with open(readme, encoding="utf-8") as f:
        checked = "## Independent check" in f.read()
    # Rows a note itself marks as withdrawn are not carried.
    out, table = [], [r for r in rows(note, "ratios.csv") if "withdrawn" not in r["design"].lower()]
    names = [(r["place"], r["design"]) for r in table]
    for r in table:
        kind = "added to another plant" if note in VENT_NOTES else "machine" if note in MACHINE_NOTES or re.match(r"[MK]-[HS]", r["design"]) else "not a machine"
        place = r["place"]
        if "Louisiana" not in place and "coast" == r["situation"]:
            place += " (Louisiana)"
        if note == "korea_s20" and "Korea" not in place:
            place += ", Korea"
        b, c, d = (span(r[k]) for k in ("steady_if_works", "steady_expected", "expected_with_road"))
        none_left = r["steady_expected"] == "no net removal"
        given = [percent(r[k]) for k in ("ratio_steady_works", "ratio_steady_expected", "ratio_with_road")]
        if note == "searock_s20" and "one coast" in r["design"]:
            r = dict(r, main_limit=r["main_limit"] + "; dearer once the limit is read correctly (see the note's later finding)")
        if note in LOW:
            r = dict(r, main_limit=r["main_limit"] + "; too low: not re-run after the later corrections to iceland4_s20")
        if note == "biogenic_s20":
            place += " [plant carbon]"
        twice = names.count((r["place"], r["design"])) > 1  # two readings of one design: say which
        out.append(record(place, kind, r["situation"] if twice else r["design"], note, "checked" if checked else "not yet checked",
                          float(r["current_cost_usd_per_net_t"]), r["floor"], b, c, d, r,
                          span(r["net_t_per_year"].split("; ")[-1].replace(" then", "")), given, "kept apart: " + APART[note] if note in APART else "no" if none_left else ""))
    return out


def percent(ratio):
    s = span(ratio)
    return s and [100 * v for v in s]


def is_machine(r):
    note, design = r["note"], r["design"]
    if re.match(r"mineral|tailings_world|aerate|niche|korea_sites|redteam|rock_sea", note):
        return design.startswith("L fanless")
    return not re.search(r"slag|heap|peridotite ground to|one-way ground|bulk by-product", design)


def kosovo_ash():
    """Expected and with-road figures that standing_s20's dated line puts in place of its CSV row."""
    with open(os.path.join(ROUTES, "standing_s20", "README.md"), encoding="utf-8") as f:
        text = next(line for line in f if "Kosovo's ash is" in line)
    return [(float(re.search(pat, text)[1]),) * 2 for pat in (r"ash is \*\*\$(\d+)", r"road there: \$(\d+)")]


def from_standing():
    table, best = rows("standing_s20", "standing.csv"), {}
    ranked = [r for r in table if r["rank"].isdigit()]
    for r in ranked:
        key = find(SITUATIONS, r["place"], r["place"]), is_machine(r)
        if key not in best or float(r["steady_expected_pct"]) < float(best[key]["steady_expected_pct"]):
            best[key] = r
    out = []
    for r in table:
        if re.search(REPLACED, r["design"]):
            continue
        apart = not r["rank"].isdigit()
        if not (apart or r in best.values() or float(r["steady_expected_pct"]) < ALSO_BELOW):
            continue
        c = span(r["steady_expected"])
        given = [span(r[k]) for k in ("works_pct", "steady_expected_pct", "with_road_pct")]
        d = span(r["expected_with_road"])
        if "Kosovo" in r["place"] and "ash" in r["design"]:
            c, d = kosovo_ash()
            given[1:] = None, None
            r = dict(r, main_limit=r["main_limit"] + "; expected and with-road figures from the note's later finding, not its table")
        design = r["design"] + (f" [kept apart: {r['rank']}]" if apart else "")
        t = span(r["net_t_per_year"])
        out.append(record(r["place"], "machine" if is_machine(r) else "not a machine", design,
                          "standing_s20 (from " + r["note"] + ")", "checked", float(r["C0"]), r["floor"],
                          span(r["steady_if_works"]), c, d, r, t, given, "kept apart" if apart else ""))
    print(len(ranked), "earlier cases,", sum(map(is_machine, ranked)), "of them machines;", len(out), "carried")
    return out


def from_oman():
    """Oman's sea routes, done again in searock_s20 by one session and not checked: research only."""
    c0 = next(float(r["C0"]) for r in rows("standing_s20", "standing.csv") if r["place"] == "north coast of Oman")
    out = []
    for r in rows("searock_s20", "searock_oman_results.csv"):
        if not re.match("ground to|fine rock", r["case"]):
            continue
        r = dict(r, chance_never_stable="", plants_before_stable="",
                 main_limit="no dissolution rate measured in warm sea water; no operating permit route")
        given = [span(r[k]) for k in ("b_pct", "c_pct", "d_pct")]
        out.append(record("coast of Oman", "not a machine", r["case"] + "; " + r["rate"] + " [research only]", "searock_s20",
                          "computed by one session, not checked", c0, r["a_floor"], span(r["b_if_works"]),
                          span(r["c_expected"]), span(r["d_with_road"]), r, span(r["credited_t_per_y_c"]), given,
                          "kept apart: research only"))
    return out


def main():
    out = []
    for note in NOTES:
        got = from_s20(note)
        print(note, "absent" if got is None else f"{len(got)} rows, {got[0]['status']}")
        out += got or []
    out += from_standing() + from_oman()
    out.sort(key=lambda r: (r["passes_steady_expected"].startswith("kept apart"), r["_order"], r["place"], r["design"]))
    with open(os.path.join(HERE, "situations.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, COLUMNS, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    for what in ("passes_steady_expected", "passes_with_road"):
        for v in ("yes", "on some readings only", "only on an assumed gain", "check pending"):
            hit = [f"{r['design'][:45]} at {r['place'][:30]} ({r['source_note']})" for r in out if r[what] == v]
            print(f"{what} = {v}: {len(hit)}", *hit, sep="\n  ")
    print(len(out), "rows written to situations.csv")


main()
