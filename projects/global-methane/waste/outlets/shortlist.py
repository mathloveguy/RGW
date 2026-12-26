"""Rank a conservative subset of the outlet screen. Python 3.10+."""
import argparse
import calendar
import csv
import hashlib
from collections import Counter, defaultdict
from pathlib import Path

from outlets import NET, YEAR, rows, screen

LIVE = "november_generator2026.xlsx"
LIVE_SHA = "e2664fc5924c5d2600fe8ef52e9b0f59c1a4d65f7db347c94b80b1778a637fc5"
HOURS = [calendar.monthrange(2025,m)[1]*24 for m in range(1,13)]
MWH = ["C"+letter for letter in "BCDEFGHIJKLM"]
FEE, VARIABLE, SALE = 75000, 35, 75
STANCES = {
    "60701":"verify energy price and uncommitted volume",
    "57123":"exclude pending replacement PPA and gas rights",
    "54756":"hold below monthly cash threshold"
}


def live_status(folder):
    path = folder / LIVE
    if hashlib.sha256(path.read_bytes()).hexdigest() != LIVE_SHA:
        raise ValueError("Recheck latest generator status before changing the file digest.")
    live = defaultdict(list)
    for g in rows(path, None, "C M N O Q R V W"):
        if g.get("R") == "IC" and g.get("Q") == "LFG" and g.get("W","").startswith("(OP)"):
            if not g.get("V"):
                live[g["C"]].append(g)
    return live


def electric(folder):
    for year in (2022, 2025):
        cols = "A R N O CR " + " ".join(MWH)
        for r in rows(folder / f"f923_{year}.zip", "Schedules_2_3_4_5", cols):
            if r.get("N") != "IC" or r.get("O") != "LFG" or r.get("A") == "99999":
                continue
            if any(r.get(m) in (None,"",".") for m in MWH):
                continue
            seq = [float(r[m]) for m in MWH]
            assert abs(sum(seq)-float(r["CR"])) < 0.1
            yield (year, r["A"]), (r["R"], seq)


def used(s, committed, uptime=.85, uplift=.05):
    # Spread measured annual gas totals by hours. No carry between months.
    weights = [h/YEAR for h in HOURS]
    assert abs(sum(weights)-1) < 1e-8
    amount = 0
    for h, weight, prior in zip(HOURS,weights,committed,strict=True):
        net_room = max(0, s["mw"] * uptime * h - prior)
        additional = max(0, net_room / NET - s["flare"]*weight)
        amount += min(s["col"]*uplift*weight, additional)
    # The aligned monthly stress can contain months with physically incompatible
    # fixed commitments. Those excess commitments must not create new annual room.
    annual_cap = max(0, (s["mw"]*uptime*YEAR-sum(committed))/NET-s["flare"])
    return min(amount, annual_cap)


def evaluate(s, live, power):
    code = s["id"]
    old, new = [power[(y,code)][1] for y in (2022,2025)]
    assert abs(sum(old)-s["old"]) < .1 and abs(sum(new)-s["net"]) < .1
    # No upward credit for a plant enlarged after the original sample.
    mw = min(.93*s["gross"], s["limit"],
             .93*sum(float(g["M"]) for g in live[code]),
             sum(min(float(g["N"]), float(g["O"]), float(g["M"])) for g in live[code]))
    s = dict(s, mw=mw)
    prior = [max(a,b,0) for a,b in zip(old,new)]
    flat = [max(sum(old),sum(new))*h/YEAR for h in HOURS]
    volume = used(s,prior)
    floor = max(0, volume*NET*(SALE-VARIABLE))
    return {
        "EIA":code, "EPA":s["landfill"], "filing_2022_25":''.join(power[y,code][0] for y in (2022,2025)),
        "usable_MW":mw, "annual_only_t":used(s,flat),
        "monthly_t_93pct":used(s,prior,.93), "monthly_t_85pct":volume,
        "monthly_t_80pct":used(s,prior,.80), "incremental_MWh":volume*NET,
        "break_even_USD_MWh":VARIABLE+FEE/(volume*NET) if volume else None,
        "annual_fixed_ceiling_USD":floor, "annual_margin_USD":floor-FEE,
        "annual_margin_at_65_USD":volume*NET*(65-VARIABLE)-FEE,
        "annual_margin_at_3pct_gain_USD":used(s,prior,uplift=.03)*NET*(SALE-VARIABLE)-FEE,
        "decision":STANCES.get(code,"unreviewed"),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("inputs",type=Path)
    p.add_argument("output",type=Path)
    args = p.parse_args()
    _, pairs = screen(args.inputs)
    live = live_status(args.inputs)
    power = dict(electric(args.inputs))
    pool = [s for s in pairs if .8 <= s["ratio"] <= 1.2]
    missing = [s["id"] for s in pool if any((y,s["id"]) not in power for y in (2022,2025))]
    complete = [s for s in pool if s["id"] not in missing]
    print("Missing monthly data", missing)
    result = [evaluate(s,live,power) for s in complete]
    result.sort(key=lambda r:-r["annual_margin_USD"])
    print("Reporting frequencies",Counter(r["filing_2022_25"] for r in result))
    print("Without usable MW in update",sum(r["usable_MW"] <= 0 for r in result))
    for key in ("annual_only_t","monthly_t_93pct","monthly_t_85pct","monthly_t_80pct"):
        ok = [r for r in result if r[key]*NET*(SALE-VARIABLE)>FEE]
        print(key, sum(r[key]>0 for r in result), "with room,", len(ok), "above cost,",
              round(sum(r[key] for r in ok),2), "t intake above cost")
    for key in ("annual_margin_at_65_USD","annual_margin_at_3pct_gain_USD"):
        print(key, sum(r[key]>0 for r in result))
    for y in (2022,2025):
        a,b = [power[y,id][1] for id in ("60701","57123")]
        print(y,"maximum absolute difference in monthly shares",
              max(abs(x/sum(a)-z/sum(b)) for x,z in zip(a,b)))
    assert {r["EIA"] for r in result[:3]} == set(STANCES)
    with args.output.open("w", newline="") as f:
        out = csv.DictWriter(f, fieldnames=result[0].keys(),lineterminator="\n")
        out.writeheader()
        for row in result[:3]:
            out.writerow({k:round(v,2) if isinstance(v,float) else v for k,v in row.items()})


if __name__ == "__main__":
    main()
