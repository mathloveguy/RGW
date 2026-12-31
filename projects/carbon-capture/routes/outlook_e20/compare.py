#!/usr/bin/env python3
"""Put the two models' frozen judgments side by side. Standard library only.

Reads judgment_first.csv (percent), judgment_second.csv (fraction of 1),
even_odds.csv (first model) and the even-odds table in reasons_second.md.
Both models use the same family labels, including 7A (the class A part of
family 7, used in the row 10 union), so no relabeling is needed.
Round 2 comes from round2_first.csv, round2_second.csv and
round2_even_odds_first.csv; final_both.csv shows both rounds of both models.
"""
import csv, os, re

HERE = os.path.dirname(os.path.abspath(__file__))

def read(name):
    with open(os.path.join(HERE, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)

def round2(name, column, round1):
    """Latest figures of one model: round 1, replaced where round 2 has a row."""
    latest, seen = dict(round1), set()
    old = column.replace("round2", "round1")
    for r in read(name):
        key = (r["family"], r["year"], r["threshold_usd"])
        if old in r:  # round 1 must be quoted unchanged
            assert abs(float(r[old]) - round1[key]) < 1e-9, key
        latest[key] = float(r[column])
        seen.add(key)
    fams = {k[0] for k in latest}
    for f in fams:
        for y in ("2035", "2040"):
            v = [latest[f, y, t] for t in ("20", "50", "100")]
            assert v == sorted(v), (name, f, y)
        for t in ("20", "50", "100"):
            assert latest[f, "2035", t] <= latest[f, "2040", t], (name, f, t)
    for union, parts in {"10": ("1", "2", "4", "5", "6", "7A"), "11": ("3", "10")}.items():
        for y in ("2035", "2040"):
            for t in ("20", "50", "100"):
                m = [latest[p, y, t] for p in parts]
                assert max(m) - 1e-9 <= latest[union, y, t] <= sum(m) + 1e-9, (name, union, y, t)
    return latest, seen

def final_table(first, second, flagged, even_second):
    """Rounds 1 and 2 of both models: every cell, then the even-odds costs."""
    f2, seen = round2("round2_first.csv", "first_round2_percent", first)
    s2, _ = round2("round2_second.csv", "second_round2_percent", second)
    assert flagged <= seen, "a flagged cell has no round-2 answer"
    rows = [[f, y, "chance in percent at $" + t] + ["%g" % d[f, y, t] for d in (first, f2, second, s2)]
            for f, y, t in first]
    e2 = {(r["group"], r["year"]): r["usd_per_net_t"] for r in read("round2_even_odds_first.csv")}
    for r in read("even_odds.csv"):
        k = (r["group"], r["year"])
        rows.append([*k, "even-odds cost in $", r["usd_per_net_t"], e2[k], even_second[k], "not restated"])
    write("final_both.csv", ["row", "year", "quantity", "first_round1", "first_round2",
                             "second_round1", "second_round2"], rows)

def main():
    first = {(r["family"], r["year"], r["threshold_usd"]): float(r["probability_percent"])
             for r in read("judgment_first.csv")}
    second = {(r["family"], r["year"], r["threshold_usd_per_net_t"]): 100 * float(r["probability"])
              for r in read("judgment_second.csv")}
    assert first.keys() == second.keys(), "the two files cover different cells"
    rows = []
    for key in first:  # order of the first model's file
        a, b = first[key], second[key]
        ratio = b / a
        flag = "3x or more" if ratio >= 3 - 1e-9 or ratio <= 1 / 3 + 1e-9 else ""
        rows.append([*key, f"{a:g}", f"{b:g}", f"{ratio:.3g}", flag])
    write("side_by_side.csv", ["family", "year", "threshold_usd", "first_percent",
                               "second_percent", "ratio_second_over_first", "flag"], rows)

    groups = {"Class A from ambient air": "Class A from ambient air",
              "Class A including plant-captured carbon": "Class A including plant-captured",
              "Class C": "Class C"}
    with open(os.path.join(HERE, "reasons_second.md"), encoding="utf-8") as f:
        text = f.read()
    mine = {}
    for group, label in groups.items():
        m = re.search(r"^\| %s \| \$(\d+) \| \$(\d+) \|" % re.escape(label), text, re.M)
        mine[group, "2035"], mine[group, "2040"] = m.group(1), m.group(2)
    write("even_odds_both.csv", ["group", "year", "first_usd_per_net_t", "second_usd_per_net_t"],
          [[r["group"], r["year"], r["usd_per_net_t"], mine[r["group"], r["year"]]]
           for r in read("even_odds.csv")])
    final_table(first, second, {tuple(r[:3]) for r in rows if r[-1]}, mine)
    print("cells", len(rows), "flagged", sum(1 for r in rows if r[-1]))

if __name__ == "__main__":
    main()
