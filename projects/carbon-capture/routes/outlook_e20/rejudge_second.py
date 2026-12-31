#!/usr/bin/env python3
"""Second model's re-judgment of 1 Jan 2027. Every number is one AI's JUDGMENT, not data or a calculation.

"Earlier" is read from the frozen judgment_second.csv and round2_second.csv. The new numbers are typed here.
Checks monotonicity and union bounds, then writes rejudged_second.csv. Standard library only.
"""
import csv, os

HERE = os.path.dirname(os.path.abspath(__file__))
def rows(name):
    with open(os.path.join(HERE, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

# family: ((2035 $20,$50,$100), (2040 $20,$50,$100), 2030 values or None, reason)
NEW = {
    "1": ((.003, .01, .1), (.01, .08, 1), None, "First large plant about $916 and short of nameplate; mature cost needs about 2,900 plants; learning alone misses $100."),
    "2": ((.03, .2, 1), (.12, 1, 3.5), None, "No documented idle reactive lime to feed it; nothing new on the contactor itself."),
    "3": ((.3, 55, 98), (1, 68, 99), (.05, 30, 93), "Hub floor $17.9 with every input best leaves little below $20; best design $47 needs an unbuilt site."),
    "4": ((.1, .6, 2.5), (.4, 2, 5), None, "Best site about $605, $20 needs 1.06 Mt of alkali, no lasting-consent precedent, no Chinese works at the $100 size."),
    "5": ((.25, 1, 3.5), (.8, 3, 10), None, "No new cost evidence on rock or microbes."),
    "6": ((.07, .4, 2), (.3, 1.5, 7), None, "No new evidence weighed."),
    "7": ((.6, 8, 33), (2, 17, 52), None, "Boiler char at $134 is above the routes already counted."),
    "7A": ((.1, .8, 5), (.4, 2.5, 12), None, "No new evidence."),
    "8": ((.2, .4, .8), (.8, 1.8, 3.5), None, "No new evidence."),
    "9": ((14, 70, 93), (20, 78, 95), (9, 55, 88), "Measured loss raises prices: design $58, ordinary $77, real $77-92 if payment stops; $33 in Acre even with no clearing."),
    "10": ((.4, 2, 9), (1.6, 7, 25), (.05, .4, 1.5), "Union of 1, 2, 4, 5, 6, 7A after lowering 1, 2 and 4."),
    "11": ((.65, 56, 98), (2.4, 69, 99.2), (.1, 30, 93), "Union of 3 and 10."),
}
EVEN = [("Class A from ambient air", 2035, 230, 350), ("Class A from ambient air", 2040, 140, 220),
        ("Class A including plant-captured carbon", 2035, 38, 47), ("Class A including plant-captured carbon", 2040, 33, 40),
        ("Class C", 2035, 22, 35), ("Class C", 2040, 18, 30)]
T = ("20", "50", "100")

old = {(r["family"], r["year"], r["threshold_usd_per_net_t"]): float(r["probability"]) * 100 for r in rows("judgment_second.csv")}
old.update({(r["family"], r["year"], r["threshold_usd"]): float(r["second_round2_percent"]) for r in rows("round2_second.csv")})
new = {}
for fam, (a, b, c, _) in NEW.items():
    for year, vals in (("2030", c), ("2035", a), ("2040", b)):
        if vals:
            new.update({(fam, year, t): v for t, v in zip(T, vals)})

for (fam, year, t), v in new.items():
    assert 0 <= v <= 100
    if t != "100": assert v <= new[fam, year, T[T.index(t) + 1]], (fam, year, t)
    later = {"2030": "2035", "2035": "2040"}.get(year)
    if later: assert v <= new[fam, later, t], (fam, year, t)
for year in ("2030", "2035", "2040"):
    for t in T:
        for union, members in (("10", ("1", "2", "4", "5", "6", "7A")), ("11", ("3", "10"))):
            m = [new[f, year, t] for f in members if (f, year, t) in new]
            if (union, year, t) in new and m:
                assert new[union, year, t] >= max(m), (union, year, t)
                if len(m) == len(members): assert new[union, year, t] <= sum(m) + 1e-9, (union, year, t)

with open(os.path.join(HERE, "rejudged_second.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["family", "year", "threshold_usd_per_net_t_or_even_odds", "earlier", "new", "unit", "reason_judgment_not_measurement"])
    for key in sorted(new, key=lambda k: (list(NEW).index(k[0]), k[1], int(k[2]))):
        w.writerow([*key, f"{old[key]:g}" if key in old else "not judged", f"{new[key]:g}", "percent chance", NEW[key[0]][3]])
    for group, year, a, b in EVEN:
        w.writerow([group, year, "even odds", a, b, "2025 USD per net t", "Follows the changed chances."])
print("checks passed:", len(new), "chances,", len(EVEN), "even-odds costs")
