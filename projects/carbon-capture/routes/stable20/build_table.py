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
         "newmine_s20", "searock_s20"]
MACHINE_NOTES = {"iceland_s20", "iceland2_s20", "texas_s20"}
SHARE = 0.20        # the target
ALSO_BELOW = 40.0   # earlier designs expected under this percent are all carried
# Earlier cases that a later checked note recomputed: outfall slag (korea_s20), and rock in the sea (searock_s20),
# whose earlier figures built only the best sites and left out crediting margin, burial, weather and closures.
REPLACED = r"slag in a power-station outfall|open shelf|breaking zone"
RESEARCH_ONLY = {"searock_s20"}   # listed, never ranked

COLUMNS = ["situation", "place", "kind", "design", "source_note", "status", "current_cost_usd_per_net_t",
           "target20_usd_per_net_t", "floor_usd",
           "steady_if_works_usd_low", "steady_if_works_usd_high", "steady_if_works_pct",
           "steady_expected_usd_low", "steady_expected_usd_high", "steady_expected_pct",
           "with_road_usd_low", "with_road_usd_high", "with_road_pct", "chance_never_stable",
           "plants_before_stable", "net_t_per_year_low", "net_t_per_year_high",
           "passes_steady_expected", "passes_with_road", "show_first", "main_limit"]

# Situation: first pattern found in the place (or, for the S20 notes, in situation and place).
SITUATIONS = [
    (r"Hellisheidi|Iceland", "Iceland"), (r"Kenya|Olkaria", "Kenya"),
    (r"Dumont", "Dumont mine, Quebec (not built)"), (r"Mount Keith(?! tailing)", "Mount Keith mine, Australia (idle)"),
    (r"Baptiste", "Baptiste mine, British Columbia (not built)"),
    (r"Crawford", "Crawford mine, Ontario (not built)"),
    (r"Turnagain", "Turnagain mine, British Columbia (not built)"),
    (r"Thetford|Woodsreef|Baie Verte|Kostanay", "Asbestos residues"),
    (r"Ector", "West Texas"), (r"Louisiana", "Gulf coast"),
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
    (r"research only|open shelf|breaking zone|warm sea", "dissolution rate in the sea; monitoring; a permit beyond research"),
    (r"rotating lifts", "on pilot-plant tailings before the mine is built: brucite, untouched uptake, both gains, cost per pass"),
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


def record(place, kind, design, note, status, c0, floor, b, c, d, r, tonnes, given, counts=True):
    target = SHARE * c0
    out = dict(situation=find(SITUATIONS, place, place), place=place, kind=kind, design=design, source_note=note,
               status=status, current_cost_usd_per_net_t=num(c0), target20_usd_per_net_t=num(target), floor_usd=floor)
    for name, s, p in zip(("steady_if_works", "steady_expected", "with_road"), (b, c, d), given):
        out[name + "_usd_low"], out[name + "_usd_high"] = (num(s[0]), num(s[1])) if s else ("", "")
        out[name + "_pct"] = pct(s, c0, p)
    checked = status != "not yet checked"
    out.update(chance_never_stable=r["chance_never_stable"], plants_before_stable=r["plants_before_stable"],
               net_t_per_year_low=num(tonnes[0]) if tonnes else "", net_t_per_year_high=num(tonnes[1]) if tonnes else "",
               passes_steady_expected=verdict(c, target, checked) if counts else "kept apart",
               passes_with_road=verdict(d, target, checked) if counts else "kept apart",
               show_first=find(SHOW, design + " | " + place, r["main_limit"]), main_limit=r["main_limit"])
    out["_order"] = 100 * c[0] / c0 if c else 1e9
    return out


def from_s20(note):
    readme = os.path.join(ROUTES, note, "README.md")
    if not (os.path.exists(readme) and os.path.exists(os.path.join(ROUTES, note, "ratios.csv"))):
        return None
    with open(readme, encoding="utf-8") as f:
        checked = "## Independent check" in f.read()
    out, table = [], rows(note, "ratios.csv")
    names = [(r["place"], r["design"]) for r in table]
    for r in table:
        kind = "machine" if note in MACHINE_NOTES or re.match(r"[MK]-[HS]", r["design"]) else "not a machine"
        place = r["place"]
        if "Louisiana" not in place and "coast" == r["situation"]:
            place += " (Louisiana)"
        if note == "korea_s20" and "Korea" not in place:
            place += ", Korea"
        b, c, d = (span(r[k]) for k in ("steady_if_works", "steady_expected", "expected_with_road"))
        given = [percent(r[k]) for k in ("ratio_steady_works", "ratio_steady_expected", "ratio_with_road")]
        if r["design"].startswith("V1 "):  # corrected pass price; the other two figures were not recomputed
            b, c, d, given = None, own_machines(), None, [None] * 3
            r = dict(r, main_limit="corrected by newmine_s20: $15-60 a pass; a sharing partner unconfirmed")
        twice = names.count((r["place"], r["design"])) > 1  # two readings of one design: say which
        out.append(record(place, kind, r["situation"] if twice else r["design"], note, "checked" if checked else "not yet checked",
                          float(r["current_cost_usd_per_net_t"]), r["floor"], b, c, d, r,
                          span(r["net_t_per_year"]), given, note not in RESEARCH_ONLY))
    return out


def own_machines():
    """Mount Keith with the mine's own machines at $15-60 a pass (newmine_s20); mineral_s20's $12 had no source."""
    v = [float(r["value"]) for r in rows("newmine_s20", "checks.csv") if r["site"] == "Mount Keith" and "$15-60" in r["check"]]
    return min(v), max(v)


def percent(ratio):
    s = span(ratio)
    return s and [100 * v for v in s]


def is_machine(r):
    note, design = r["note"], r["design"]
    if re.match(r"mineral|tailings_world|aerate|niche|korea_sites|redteam|rock_sea", note):
        return design.startswith("L fanless")
    return not re.search(r"slag|heap|peridotite ground to|one-way ground|bulk by-product", design)


def readings():
    """Lowest and highest expected figure over the readings the standing note lists for a case."""
    out, block = {}, ""
    for r in rows("standing_s20", "leans_on.csv"):
        if not r["case"].startswith(" "):
            block = r["case"].split(" tilled")[0]
            out[block] = []
        if "as ranked" in r["case"] or ("grade" in r["case"] and "machine" not in r["case"]):
            out[block].append(float(r["steady_expected_usd"]))
    return {k: (min(v), max(v)) for k, v in out.items() if v}


def from_standing():
    table, spread, best = rows("standing_s20", "standing.csv"), readings(), {}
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
        if "tilled" in r["design"] and not apart:
            c = next((s for k, s in spread.items() if r["place"].startswith(k)), c)
            given[1] = None  # a range over readings: percent from the dollars
        design = r["design"] + (f" [kept apart: {r['rank']}]" if apart else "")
        t = span(r["net_t_per_year"])
        out.append(record(r["place"], "machine" if is_machine(r) else "not a machine", design,
                          "standing_s20 (from " + r["note"] + ")", "checked", float(r["C0"]), r["floor"],
                          span(r["steady_if_works"]), c, span(r["expected_with_road"]), r, t, given, not apart))
    print(len(ranked), "earlier cases,", sum(map(is_machine, ranked)), "of them machines;", len(out), "carried")
    return out


def main():
    out = []
    for note in NOTES:
        got = from_s20(note)
        print(note, "absent" if got is None else f"{len(got)} rows, {got[0]['status']}")
        out += got or []
    out += from_standing()
    out.sort(key=lambda r: (r["passes_steady_expected"] == "kept apart", r["_order"], r["place"], r["design"]))
    with open(os.path.join(HERE, "situations.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, COLUMNS, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    for what in ("passes_steady_expected", "passes_with_road"):
        for v in ("yes", "on some readings only"):
            hit = [f"{r['design'][:45]} at {r['place'][:30]} ({r['source_note']})" for r in out if r[what] == v]
            print(f"{what} = {v}: {len(hit)}", *hit, sep="\n  ")
    print(len(out), "rows written to situations.csv")


main()
