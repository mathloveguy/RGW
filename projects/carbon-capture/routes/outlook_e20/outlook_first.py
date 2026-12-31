#!/usr/bin/env python3
"""First AI model's judged chances for the $20/$50/$100 outlook.

Nothing here is calculated from data: P, EVEN and BETS are judgments typed in by
the author. The script writes them to CSV, checks that they are coherent, and does
the few lines of arithmetic quoted in README.md. Standard library only.
"""
import csv, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
YEARS, LEVELS = (2035, 2040), (20, 50, 100)

# family: (name, storage class, (2035: p20,p50,p100), (2040: ...), basis); percent
P = {
 "1": ("Machines, underground storage", "A", (0.005, 0.05, 0.5), (0.02, 0.2, 2),
       "central 249-371, best 165-184; injection alone 31 expected at 1 Mt/y"),
 "2": ("Machines or passive contactors, mineral or bicarbonate storage", "A", (0.03, 0.2, 0.8), (0.1, 0.7, 2.5),
       "film machine 244 expected, 19.6 with every untested lever"),
 "3": ("Plant-captured point-source CO2, underground (not air capture)", "A", (0.4, 30, 92), (1, 40, 95),
       "Red Trail 75 expected and running; 30-37 judged lowest plausible by 2035"),
 "4": ("Waste alkalinity", "A", (0.2, 1, 2.5), (0.6, 2.5, 5),
       "best real works 497 at 760 t/y; paper works of 200,000 t/y 48"),
 "5": ("Rock weathering on land", "A if shown", (0.04, 0.3, 1.5), (0.2, 1.2, 5),
       "cropland rock about 420 central, 127 best; microbes 1,030 expected"),
 "6": ("Ocean alkalinity and electrochemical", "A", (0.03, 0.2, 1.2), (0.15, 0.9, 4),
       "shore slag about 130 central, 33 best; lowest contract found 272"),
 "7": ("Biomass made durable, any class", "mostly B", (0.5, 8, 50), (1.2, 15, 65),
       "slash 85, biochar 150, buried wood 157 expected; offers at 87-100"),
 "7A": ("Class A part of family 7: slurry or bio-oil injection", "A", (0.05, 0.7, 4), (0.15, 1.8, 8),
       "sludge 173, distillery waste 142 expected; contract average 382"),
 "8": ("Ocean biology", "B at most", (0.1, 0.4, 0.8), (0.6, 2, 3.5),
       "iron 140 expected, 16 best; research only under present rules"),
 "9": ("Forest regrowth", "C", (12, 62, 92), (18, 70, 95),
       "Acre 53, cheapest modeled land 24 expected; programmes report 11-32 partial"),
 "10": ("ANY class A route from ambient air (1, 2, 4, 5, 6, 7A)", "A", (0.3, 2.2, 9), (1, 5, 20),
       "union of the class A air rows"),
 "11": ("Any class A route including plant-captured carbon (10 plus 3)", "A", (0.65, 31, 93), (1.9, 43, 96),
       "almost entirely family 3 at 50 and 100"),
}
UNIONS = {"10": ("1", "2", "4", "5", "6", "7A"), "11": ("10", "3")}

# cost per net tonne with even odds that a 100,000 t/y operation exists
EVEN = {"Class A from ambient air": (230, 165),
        "Class A including plant-captured carbon": (57, 53),
        "Class C": (45, 40)}

# bet, class, cost, time, chance of success (percent), expected cost if it succeeds
BETS = [
 ("Alkaline-stream search, then titration and a consent application", "A", "$5,000, then $0.1-0.4M, then $0.5-5M", "2 months, then 1-3 years", 0.6, "44"),
 ("Show whether a stable part of biochar lasts 1,000 years", "B to A", "$1-2M", "3 years", 20, "214"),
 ("Thick organic waste down existing deep wells", "A", "$10,000 desk, then $3-6M pilot", "3-4 years", 10, "80-100"),
 ("Shared wells and plain gas compression for ethanol plants, books open", "A, plant-captured", "$50,000 quote, then $50-150M", "4-5 years", 25, "37"),
 ("Outdoor ageing of purchasable air-capture sorbents", "A", "$0.2M", "15 months", 15, "310"),
]

# Judged again on 1 January 2027, after the later evidence. Percent; same event; 2030 was not judged before.
# family: (2030: p20,p50,p100), (2035), (2040), one line of reason
AGAIN = {
 "1": ((.001, .005, .02), (.002, .02, .15), (.005, .05, .5),
       "first large plant about 916, mature paper plant 289 only after some 2,900 plants, floor about 110 on paper"),
 "2": ((.005, .02, .05), (.02, .1, .4), (.06, .4, 1.5),
       "first plants cost far more than models, and no idle lime was found to feed the cheapest design"),
 "3": ((.05, 8, 94), (.2, 35, 95), (.5, 48, 97),
       "only two unbuilt sites are near 47-48 and their permits are open; ADM's own report supports about 75 today; no design reaches 20"),
 "4": ((.005, .03, .1), (.03, .15, .5), (.1, .5, 1.5),
       "100 needs about 152,000 t of alkali a year at one works, 20 about 1.06 Mt; largest that might be released 48,400; no lasting consent on record; no idle lime"),
 "5": ((.005, .03, .2), (.05, .3, 1.5), (.2, 1.2, 5),
       "the microbe trial has about a 4% chance of about 67, not run or funded; a success still has to be scaled"),
 "6": ((.003, .02, .1), (.03, .2, 1.2), (.15, .9, 4), "stay: none of the later notes re-prices it"),
 "7": ((.1, 2, 25), (.3, 6, 46), (.8, 12, 62),
       "char from sugar-mill boilers 134, small plants; slash 85 or 72 with best design, still no burial site"),
 "7A": ((.003, .05, .3), (.03, .4, 2.5), (.1, 1.2, 5.5),
        "slurry at a real Kansas site 840 with 1,000-year storage unproven, not the 173 used before"),
 "8": ((.01, .04, .1), (.1, .4, .8), (.6, 2, 3.5), "stay: still research only, nothing new"),
 "9": ((3, 40, 84), (7, 52, 88), (10, 60, 91),
       "best design on documented land 58 (42-82), 30-33 with no clearing; real programmes 77-92 if payment stops; only modeled land with no site comes near 20"),
 "10": ((.02, .15, .7), (.15, 1.1, 5.5), (.5, 3.7, 14), "union of the class A air rows"),
 "11": ((.07, 8.1, 94), (.3, 36, 95.2), (.95, 50, 97.3), "union of rows 3 and 10"),
}
EVEN_AGAIN = {"Class A from ambient air": (330, 240), "Class A including plant-captured carbon": (57, 50), "Class C": (49, 44)}
BETS_AGAIN = [("Alkaline-stream search, then consent", .6, .1, "about 1% to find a works, about 12% for lasting consent"),
              ("Biochar 1,000-year share", 20, 20, "stay"),
              ("Thick organic waste down deep wells", 10, 6, "Kansas slurry came out at 840 with class unproven"),
              ("Shared wells and plain compression", 25, 15, "sharing wells and dropping liquefaction save little; it leaves about 47, not 37"),
              ("Outdoor ageing of sorbents", 15, 15, "stay; its 310 is a mature paper plant, not a plant built today")]

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)

def check():
    for k, (_, _, a, b, _) in P.items():
        for p in (a, b):
            assert 0 <= p[0] <= p[1] <= p[2] <= 100, k
        assert all(x <= y for x, y in zip(a, b)), k
    for u, members in UNIONS.items():
        for col in (2, 3):
            for i in range(3):
                m = [P[x][col][i] for x in members]
                assert max(m) <= P[u][col][i] <= sum(m) + 1e-9, (u, col, i)
    for col in (2, 3):
        assert all(x <= y for x, y in zip(P["7A"][col], P["7"][col]))
    for a, b in EVEN.values():
        assert b <= a

def check_again():
    for k, (a, b, c, _) in AGAIN.items():
        for p in (a, b, c):
            assert 0 <= p[0] <= p[1] <= p[2] <= 100, k
        assert all(x <= y <= z for x, y, z in zip(a, b, c)), k
    for u, members in UNIONS.items():
        for col in range(3):
            for i in range(3):
                m = [AGAIN[x][col][i] for x in members]
                assert max(m) <= AGAIN[u][col][i] <= sum(m) + 1e-9, (u, col, i)
    assert all(x <= y for col in range(3) for x, y in zip(AGAIN["7A"][col], AGAIN["7"][col]))

def earlier():
    """The first model's chances as they stood after round 2."""
    old = {(k, y, t): p for k, (_, _, a, b, _) in P.items() for y, ps in zip(YEARS, (a, b)) for t, p in zip(LEVELS, ps)}
    with open(os.path.join(HERE, "round2_first.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            old[r["family"], int(r["year"]), int(r["threshold_usd"])] = float(r["first_round2_percent"])
    return old

def main():
    check(); check_again()
    old = earlier()
    write("rejudged_first.csv", ["family", "name", "storage_class", "year", "threshold_usd", "earlier_percent", "new_percent", "reason_judgment"],
          [[k, P[k][0], P[k][1], y, t, old.get((k, y, t), "not judged"), p, why] for k, (a, b, c, why) in AGAIN.items()
           for y, ps in zip((2030,) + YEARS, (a, b, c)) for t, p in zip(LEVELS, ps)])
    with open(os.path.join(HERE, "round2_even_odds_first.csv"), newline="", encoding="utf-8") as f:
        ev = {(r["group"], int(r["year"])): r["usd_per_net_t"] for r in csv.DictReader(f)}
    write("rejudged_first_other.csv", ["item", "unit", "earlier", "new", "reason_judgment"],
          [[f"even odds, {g}, {y}", "usd_per_net_t", ev[g, y], v, "follows the new chances"] for g, vs in EVEN_AGAIN.items() for y, v in zip(YEARS, vs)]
          + [["bet: " + b, "percent", o, n, w] for b, o, n, w in BETS_AGAIN])
    write("judgment_first.csv", ["family", "name", "storage_class", "year", "threshold_usd", "probability_percent", "basis"],
          [[k, n, c, y, t, p, basis] for k, (n, c, a, b, basis) in P.items()
           for y, ps in zip(YEARS, (a, b)) for t, p in zip(LEVELS, ps)])
    write("even_odds.csv", ["group", "year", "usd_per_net_t"],
          [[g, y, v] for g, vs in EVEN.items() for y, v in zip(YEARS, vs)])
    write("bets.csv", ["bet", "storage_class", "cost", "time", "chance_percent", "expected_cost_if_it_works_usd"], BETS)
    doublings = lambda a, b, r: math.log(b / a) / math.log(1 - r)
    write("arithmetic.csv", ["quantity", "value"], [
        ["doublings from 249 to 100 at 10%", round(doublings(249, 100, .10), 1)],
        ["doublings from 249 to 100 at 5%", round(doublings(249, 100, .05), 1)],
        ["amine central 371 less sorbent saving 78.9-18.3", round(371 - (78.9 - 18.3))],
        ["biochar 150 if 70% (assumed) is stable", round(150 / .7)],
        ["site found 3% times consent 20%, percent", round(3 * .2, 1)]])
    # quoted from the second model's earlier judgment (round 2 discussion of the two disputes); not re-judged
    write("fewer_costs_second.csv", ["family", "question", "chance_percent", "whose", "status", "rule"], [
        ["3", "Plant-captured CO2 at or below $50 by 2035", 92, "second model", "earlier judgment, not re-judged", "fewer costs counted: capture, compression and storage only"],
        ["9", "Forest regrowth at or below $20 by 2035", 65, "second model", "earlier judgment, not re-judged", "fewer costs counted: programme-style costs, no discounting"]])
    print("coherent; wrote judgment_first.csv, even_odds.csv, bets.csv, arithmetic.csv, rejudged_first.csv, rejudged_first_other.csv, fewer_costs_second.csv")

if __name__ == "__main__":
    main()
