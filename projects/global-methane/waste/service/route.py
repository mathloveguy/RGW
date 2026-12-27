"""Conditional annual route costs, no carbon revenues. Python 3.10+, standard library."""
from argparse import ArgumentParser
from dataclasses import dataclass, replace
from math import ceil, floor, isfinite
from pathlib import Path
import csv

# Coaticook 2020 tables 1 and 2, ordered by municipality as printed.
# Gallons are imperial for tickets. Truck capacities are US gallons.
VISITS = [560, 387, 168, 129, 312]
TICKETS = [110250, 79095, 35900, 29380, 66525]
IMP_L, US_L = 4.54609, 3.785411784
MEAN = sum(TICKETS)/sum(VISITS)


@dataclass(frozen=True)
class Case:
    # 2,400 year-round accounts evenly phased on the 24-month comparator.
    homes: int = 2400
    annual_homes: int = 240
    days: int = 110
    baseline_usgal: int = 2000
    proposal_usgal: int = 3600
    usable: float = .90
    load_imp: float = MEAN
    km: float = 80
    km_cost: float = 1.65
    gate_imp: float = .12
    extra_stop: float = 10
    rebate_home: float = 1
    premium: float = 4000


def trips(stops, days, per_load):
    """Minimum transfer trips, up to two per day, 12 stops/day. Identical loads."""
    if per_load < 1 or stops > min(12, 2*per_load)*days:
        return None
    first = min(12, per_load)
    if stops <= days*first:
        return ceil(stops/first)
    second = min(12, 2*per_load)-first
    return days+ceil((stops-days*first)/second)


def screen(a):
    if (not all(isfinite(x) and 0 <= x <= 1e8 for x in vars(a).values())
            or not 0 < a.usable <= 1 or min(a.days, a.homes, a.load_imp) <= 0
            or a.annual_homes > a.homes or a.annual_homes%2 or a.homes%2):
        raise ValueError("Use finite nonnegative costs, positive days/load, even account counts and 0 < usable <= 1")
    # One transfer includes a round trip at assumed 80 km/h and 20 min at the outlet.
    # 9-hour window, 30 min per service including local travel. No >80 km routes.
    if a.km > 80:
        raise ValueError("Longer trips need a fresh shift schedule")
    old, extra = a.homes//2, a.annual_homes//2
    before, after = [floor(cap*US_L*a.usable/(a.load_imp*IMP_L))
                     for cap in (a.baseline_usgal, a.proposal_usgal)]
    b, p = trips(old, a.days, before), trips(old+extra, a.days, after)
    row = dict(load_imp=a.load_imp, baseline_stops_load=before, proposal_stops_load=after,
               baseline_trips=b, proposal_trips=p, feasible=b is not None and p is not None)
    if not row["feasible"]:
        return row
    saved = (b-p)*a.km*a.km_cost
    incremental = extra*(a.extra_stop+a.gate_imp*a.load_imp)
    cap = saved-incremental-a.rebate_home*a.homes
    return dict(row, haul_saved_CAD=saved, extra_services_CAD=incremental,
                rebate_CAD=a.rebate_home*a.homes, max_annual_premium_CAD=cap,
                net_CAD=cap-a.premium, hours_released=(b-p)*(a.km/80+1/3)-extra*.5)


def ch4(annual_homes, first_year, second_year, extra_chain):
    """Two-year randomized contrast annualized, kg CH4/year. No default benefit.
    first_year = measured year after early service, second_year = contemporaneous
    standard control year. extra_chain = incremental other emissions for that two-year pair.
    """
    if not all(isfinite(x) for x in (annual_homes, first_year, second_year, extra_chain)) or min(
            annual_homes, first_year, second_year) < 0:
        raise ValueError("Invalid years or account count")
    return annual_homes*(second_year-first_year-extra_chain)/2


def scenarios(a):
    return {
        "submitted": a,
        "installed_large": replace(a, baseline_usgal=a.proposal_usgal),
        "short_haul": replace(a, km=a.km/2),
        "10pct_more_volume": replace(a, load_imp=1.1*a.load_imp),
        "2020_Sainte_Edwidge": replace(a, load_imp=TICKETS[3]/VISITS[3]),
        "no_early_visits": replace(a, annual_homes=0),
        "no_upgrade_or_change": replace(a, proposal_usgal=a.baseline_usgal,
                                        annual_homes=0, rebate_home=0, premium=0),
    }


def main():
    parser = ArgumentParser(description=__doc__)
    for key, default in vars(Case()).items():
        parser.add_argument("--"+key.replace("_","-"), type=float if key in
                            {"usable", "load_imp", "km", "km_cost", "gate_imp", "extra_stop",
                             "rebate_home", "premium"} else int, default=default,
                            help=f"default {default}")
    parser.add_argument("--out", type=Path, help="New CSV path")
    args = vars(parser.parse_args())
    out = args.pop("out")
    try:
        rows = []
        for name, case in scenarios(Case(**args)).items():
            row = screen(case)
            rows.append({"case": name, **vars(case), **row})
            if row["feasible"]:
                print(f"{name:24} {row['baseline_trips']:4} -> {row['proposal_trips']:4} trips"
                      f" | premium cap {row['max_annual_premium_CAD']:10,.2f} | net {row['net_CAD']:10,.2f} CAD")
            else:
                print(f"{name:24} outside route capacity")
        if out:
            with out.open("x", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)), lineterminator="\n")
                w.writeheader()
                w.writerows([{k:round(v,8) if isinstance(v, float) else v for k,v in row.items()} for row in rows])
    except (ValueError, OSError, ArithmeticError) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
