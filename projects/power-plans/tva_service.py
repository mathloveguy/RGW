#!/usr/bin/env python3
"""Conditional peak service on historical TVA shapes. No forecast of system need or LOLE."""
import argparse
import csv
from datetime import date
from pathlib import Path
from dataclasses import dataclass
import math
import warnings

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_matrix

PATH = Path(__file__).resolve().parent
ETA = .85
YEARS = range(2019, 2027)


@dataclass(frozen=True)
class Offer:
    gap: int  # Difference between benchmark and unlimited common supply, MW
    mw: int
    hours: int
    industrial: int = 220
    commercial: int = 90
    rebound: float = 1.0
    calls: int = 1

    @property
    def mwh(self):
        return self.mw*self.hours


OFFERS = {
    "320-only": Offer(800, 320, 4, 0, 0),
    "320": Offer(800, 320, 4),
    "500": Offer(800, 500, 4),
    "500-long": Offer(800, 500, 8),
    "500-no-shift": Offer(800, 500, 4, rebound=0.0),
    "500-two": Offer(800, 500, 4, calls=2),
    "900-only": Offer(800, 900, 4, 0, 0),
    "900": Offer(800, 900, 4),
    "full-1000": Offer(1550, 1000, 4),
    "full-1500": Offer(1550, 1500, 4),
    "full-1500-long": Offer(1550, 1500, 8),
}


def panel(path=PATH/"tva_peak.csv"):
    """Arrays indexed by year. Rows are local days, columns are hours starting 0..23."""
    days = {fy: [] for fy in YEARS}
    with path.open() as f:
        for row in csv.DictReader(f):
            d = date.fromisoformat(row["day_ct"])
            fy = d.year + (d.month == 12)
            if len(days[fy])%24+1 != int(row["he_ct"]):
                raise ValueError("Hours out of order")
            days[fy].append((d, int(row["forecast_mw"]), int(row["adjusted_mw"])))
    for fy, rows in days.items():
        dates = np.array([r[0] for r in rows[::24]])
        fc, demand = [np.array([r[k] for r in rows], dtype=float).reshape(-1,24) for k in (1,2)]
        winter = np.array([d.month in (12,1,2) for d in dates])
        peak = np.where(winter, demand[winter].max(), demand[~winter].max())
        yield fy, dates, fc-peak[:,None], demand-peak[:,None]


def blocks(offer, kind):
    """Calendar-day starts. Repay shifted energy uniformly over the following 4 hours."""
    mw, first, last, least = ((offer.industrial, 0, 24, 2) if kind=="I"
                               else (offer.commercial, 5, 20, 1))
    if not mw:
        return
    for duration in range(least,5):
        for h in range(first,last+1-duration):
            net = np.zeros(28)
            net[h:h+duration] = mw
            net[h+duration:h+duration+4] = -offer.rebound*duration*mw/4
            yield h, duration, net


def dispatch(need, offer, initial=None):
    """Greedy storage, input or output in MW for each one-hour interval."""
    e = offer.mwh if initial is None else initial
    unmet = np.zeros(len(need))
    for j, load in enumerate(need):
        if load <= 0:
            e = min(offer.mwh, e + ETA*min(offer.mw, -load))
        else:
            supplied = min(offer.mw, load, e)
            e -= supplied
            unmet[j] = load-supplied
    return unmet, e


def solve_year(dates, demand, offer, timeout=120):
    """Minimize a constant firm top-up F with perfect information.

    Permit ordinary calls covering at least one positive pre-response need hour.
    I and C are each one aggregated cohort. Across the spring break both the
    battery and any rebound are settled, while fiscal call budgets carry over.
    """
    # Include four hours for any remaining rebound and enough unconstrained hours to recharge.
    pad = max(16, 4+math.ceil(offer.hours/ETA))
    nw = sum(d.month in (12,1,2) for d in dates)
    first_summer = 24*nw+pad
    base = demand.ravel()+offer.gap
    need = np.concatenate((base[:nw*24], np.full(pad,-1e5), base[nw*24:], np.full(pad,-1e5)))
    n = len(need)
    # Column zero = F. Columns 1 through n+1 are states just before hour 0 through after hour n-1.
    upper = [offer.gap]+[offer.mwh]*(n+1)
    lower = [0.0]*(n+2)
    for t in (0, first_summer, n):
        lower[t+1] = offer.mwh
    rr, cc, vv, rhs = [], [], [], []

    def cap(terms, bound):
        for i,v in terms:
            rr.append(len(rhs))
            cc.append(i)
            vv.append(v)
        rhs.append(bound)

    calls = []
    effect = [[] for _ in need]
    for kind, budget in [("I",96), ("C",32)]:
        limits = []
        candidates = list(blocks(offer,kind))
        for day in range(len(dates)):
            t = 24*day + pad*(day >= nw)
            if need[t:t+24].max() <= 0 or not candidates:
                continue
            starts = []
            for h,duration,net in candidates:
                if need[t+h:t+h+duration].max() <= 0:
                    continue
                i = len(upper)
                upper.append(1.)
                lower.append(0.)
                calls.append((kind,day,h,duration,t,net))
                limits.append((i,duration))
                starts.append((i,h,duration))
                for k in np.flatnonzero(net):
                    effect[t+k].append((i,net[k]))
            count = offer.calls if kind=="I" else 1
            cap([(i,1.) for i,_,_ in starts],count)
            if count > 1:  # distinct blocks with at least one hour in between
                for u in range(24):
                    cap([(i,1.) for i,h,d in starts if h<=u<=h+d],1)
        cap(limits,budget)

    for t,r in enumerate(need):
        # Net of DR and firm capacity. Concave state update = min of three affine bounds.
        delta = [(t+2,1.),(t+1,-1.)]
        a = [(0,-1.)]+[(i,-mw) for i,mw in effect[t]]
        cap(a, offer.mw-r)
        cap(delta+a, -r)
        cap(delta+[(i,v*ETA) for i,v in a], -ETA*r)
        cap(delta, ETA*offer.mw)
    integer = np.zeros(len(upper))
    integer[n+2:] = 1
    obj = np.zeros(len(upper))
    obj[0] = 1.
    mat = coo_matrix((vv,(rr,cc)), shape=(len(rhs),len(obj))).tocsc()
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", "Unrecognized options detected.*threads")
        sol = milp(obj, integrality=integer, bounds=Bounds(lower, upper),
                   constraints=LinearConstraint(mat,-np.inf,rhs),
                   options={"threads":1,"time_limit":timeout,"mip_rel_gap":1e-6})
    if sol.x is None:
        raise RuntimeError(sol.message)
    # Check the actual schedule, including charges, without the solver's state variables.
    net = need.copy()
    selected = []
    hours = {"C":0,"I":0}
    for yes,(kind,day,h,duration,t,profile) in zip(sol.x[n+2:],calls):
        if yes > .5:
            net[t:t+28] -= profile
            selected.append((str(dates[day]),kind,h,duration))
            hours[kind] += duration
    if hours["C"]>32 or hours["I"]>96:
        raise ValueError("Annual calls")
    firm = float(sol.fun)
    for segment in [net[:first_summer],net[first_summer:]]:
        unmet, e = dispatch(segment-firm,offer)
        if unmet.max()>2e-4 or abs(e-offer.mwh)>2e-4:
            raise ValueError(f"Replay failed: {unmet.max()}, {e}")
    bound = sol.mip_dual_bound if calls else firm
    return firm, bound, selected, hours


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--years", type=int, nargs="+", default=list(YEARS))
    p.add_argument("--offers", nargs="+", choices=OFFERS, default=list(OFFERS))
    p.add_argument("--seconds", type=int, default=120)
    p.add_argument("--out",type=Path)
    args = p.parse_args()
    import sys
    f = args.out.open("x",newline="") if args.out else sys.stdout
    w = csv.writer(f,lineterminator="\n")
    w.writerow(["fy","offer","firm_mw","lower_mw","industrial_h","commercial_h","calls_day_kind_start_duration"])
    for fy,dates,_,demand in panel():
        if fy not in args.years:
            continue
        for key in args.offers:
            firm,bound,calls,hours = solve_year(dates,demand,OFFERS[key],args.seconds)
            w.writerow([fy,key,f"{firm:.6f}", f"{bound:.6f}",hours["I"],hours["C"],
                        " ".join("/".join(map(str,call)) for call in calls)])
            f.flush()
    if args.out:
        f.close()


if __name__=="__main__":
    main()
