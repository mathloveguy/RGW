#!/usr/bin/env python3
"""Write china_adipic_plants.csv: one row per plant or line, from the table in PERMITS.md.

The note stays the single source: this script only parses its "## The plants" table and the table of
names under it, and adds each plant's permit licence number and the address of its public permit
record from permits.csv.
Run in this folder:  python3 -I plants_table.py

Columns: "name_on_permit_record" is the company's Chinese name as the permit site gives it (the tool
permit_reports.py searches by it) and "place" is where the plant is; "group" is the note's grouping in its "Capacity by group" table (the script checks that the group
sums match); "province" is read from the licence code. Capacity is thousand tonnes of adipic acid a year; "capacity_search_only" is yes where
the note marks the figure [S] (read only in search results). "destruction_outlet" is the id of a
permit outlet whose name says N2O treatment, if any ("inferred" where the name says NOx reduction). A missing name does not show that gas is
vented, and a named outlet does not show that it is treated: see PERMITS.md.
"""
import csv
import re

KEYS = {  # first words of the note's plant name -> plant name in permits.csv
    "Chongqing Huafeng": "Chongqing Huafeng", "Same, phase VI": "Chongqing Huafeng",
    "Shenma Nylon Chemical": "Shenma Nylon Chemical", "Same, lines 1": "Shenma Nylon Chemical",
    "Shenma Nylon Technology": "Shenma Nylon Technology", "Hualu Hengsheng": "Hualu Hengsheng",
    "Hengli": "Hengli", "Zhonghao": "Zhonghao", "Haoyuan": "Haoyuan", "Taiyuan": "Taiyuan",
    "Liaoyang": "Liaoyang Petrochemical", "Tianli": "Tianli", "Jiangsu Haili": "Jiangsu Haili",
    "Shandong Haili": "Shandong Haili", "Hongding": "Hongding", "Fengxi": "Fengxi",
}


GROUPS = {  # the note's "Capacity by group" table: group -> (first words of the rows in it, low, high)
    "destruction outlet named, line in use": (("Chongqing Huafeng, phases", "Shenma Nylon Chemical, lines 3", "Zhonghao", "Taiyuan"), 1407, 1460),
    "treatment known only from another record": (("Haoyuan, line 1",), 160, 160),
    "in use, reactor outlet with no treatment named": (("Shenma Nylon Chemical, lines 1", "Shenma Nylon Technology", "Hualu"), 780, 835),
    "probably in use, no reactor outlet or treatment named": (("Chongqing Huafeng, phase VI", "Hengli"), 700, 700),
    "reported stopped, wholly or mostly": (("Jiangsu Haili", "Shandong Haili", "Fengxi"), 600, 600),
    "all zeros, no reason given": (("Liaoyang", "Tianli", "Hongding"), 355, 430),
    "unknown": (("Shuyang", "Haoyuan, second line"), 80, 240),
}
PROVINCE = {"11": "Beijing", "13": "Hebei", "14": "Shanxi", "21": "Liaoning", "32": "Jiangsu", "33": "Zhejiang",
            "34": "Anhui", "37": "Shandong", "41": "Henan", "50": "Chongqing", "65": "Xinjiang"}


def plain(cell):
    cell = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", cell)       # drop link targets, keep the words
    return cell.replace("**", "").replace("N₂O", "N2O").strip()


def main():
    permit = {}
    for r in csv.DictReader(open("permits.csv", encoding="utf8")):
        permit.setdefault(r["plant"], (r["licence"], r["source_url"]))

    lines = open("PERMITS.md", encoding="utf8").read().split("## The plants", 1)[1].split("\n")
    legal = {}                                                   # short name -> (name on the permit record, place)
    for line in lines:
        if line.startswith("## "):
            break
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(cells) == 3 and not line.startswith(("|---", "| Short name")):
            legal[cells[0]] = (cells[1], cells[2])
    rows, last = [], ""
    for line in lines:
        if line.startswith("## "):
            break
        if not line.startswith("|") or line.startswith("|---") or line.startswith("| Plant"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 5:
            continue
        name, cap, names, reports, other = (plain(c) for c in cells)
        key = next((k for k in KEYS if name.startswith(k)), None)
        owner = KEYS.get(key, "")
        if name.startswith("Same"):
            name = last.split(",")[0] + name[4:]
        else:
            last = name
        nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", cap.replace(",", ""))]
        outlet = re.search(r"Destruction(?: outlets)?:? ?(DA\d+)", names)
        licence, url = permit.get(owner, ("", ""))
        group = next((g for g, (keys, _, _) in GROUPS.items() if any(name.startswith(k) for k in keys)), "")
        short = next((s for s in legal if name.startswith(s)), None)
        rows.append({
            "plant_or_line": name,
            "name_on_permit_record": legal[short][0] if short and not legal[short][0].startswith("none found") else "",
            "place": legal[short][1] if short else "",
            "province": PROVINCE.get(licence[2:4], "") if licence else "",   # digits 3-4 of the licence code
            "group": group,
            "capacity_low_kt": f"{min(nums):g}" if nums else "",
            "capacity_high_kt": f"{max(nums):g}" if nums else "",
            "capacity_search_only": "yes" if "[S]" in cap else "no",
            "permit_names": names,
            "destruction_outlet": outlet.group(1) if outlet else ("DA110, DA118, DA051 (inferred)" if name.startswith("Chongqing Huafeng, phases") else ""),
            "reports_jan_sep_2026": reports,
            "other_public_record": "" if other in ("–", "-") else other,
            "permit_licence": licence,
            "permit_record": url,
        })
    with open("china_adipic_plants.csv", "w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    lo = sum(float(r["capacity_low_kt"]) for r in rows)
    hi = sum(float(r["capacity_high_kt"]) for r in rows)
    print(f"{len(rows)} rows; capacity {lo:,.0f}-{hi:,.0f} kt (PERMITS.md gives 4,082-4,425)")
    assert len(rows) == 18 and abs(lo - 4082) < 1 and abs(hi - 4425) < 1
    for g, (_, glo, ghi) in GROUPS.items():                      # group sums must match the note's table
        mine = [r for r in rows if r["group"] == g]
        slo, shi = sum(float(r["capacity_low_kt"]) for r in mine), sum(float(r["capacity_high_kt"]) for r in mine)
        assert mine and abs(slo - glo) < 1 and abs(shi - ghi) < 1, (g, slo, shi)
        print(f"  group {g}: {slo:,.0f}-{shi:,.0f} kt, {len(mine)} rows")
    assert all(r["group"] for r in rows)
    assert len(legal) == 15 and all(r["name_on_permit_record"] or not r["permit_licence"] for r in rows), "every plant with a permit needs a name from the names table"
    for r in rows:
        print(f"  {r['plant_or_line'][:42]:42} {r['capacity_low_kt']:>5}-{r['capacity_high_kt']:<5} {r['destruction_outlet'] or '-':20} {r['permit_licence']}")


if __name__ == "__main__":
    main()
