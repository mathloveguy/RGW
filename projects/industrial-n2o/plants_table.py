#!/usr/bin/env python3
"""Write china_adipic_plants.csv: one row per plant or line, from the table in PERMITS.md.

The note stays the single source: this script only parses its "## The plants" table and adds
each plant's permit licence number and the address of its public permit record from permits.csv.
Run in this folder:  python3 -I plants_table.py

Columns: capacity is thousand tonnes of adipic acid a year; "capacity_search_only" is yes where
the note marks the figure [S] (read only in search results). "destruction_outlet" is the id of a
permit outlet whose name says N2O treatment, if any. A missing name does not show that gas is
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


def plain(cell):
    cell = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", cell)       # drop link targets, keep the words
    return cell.replace("**", "").replace("N₂O", "N2O").strip()


def main():
    permit = {}
    for r in csv.DictReader(open("permits.csv", encoding="utf8")):
        permit.setdefault(r["plant"], (r["licence"], r["source_url"]))

    lines = open("PERMITS.md", encoding="utf8").read().split("## The plants", 1)[1].split("\n")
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
        rows.append({
            "plant_or_line": name,
            "capacity_low_kt": f"{min(nums):g}" if nums else "",
            "capacity_high_kt": f"{max(nums):g}" if nums else "",
            "capacity_search_only": "yes" if "[S]" in cap else "no",
            "permit_names": names,
            "destruction_outlet": outlet.group(1) if outlet else ("DA051, DA110, DA118" if name.startswith("Chongqing Huafeng, phases") else ""),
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
    for r in rows:
        print(f"  {r['plant_or_line'][:42]:42} {r['capacity_low_kt']:>5}-{r['capacity_high_kt']:<5} {r['destruction_outlet'] or '-':20} {r['permit_licence']}")


if __name__ == "__main__":
    main()
