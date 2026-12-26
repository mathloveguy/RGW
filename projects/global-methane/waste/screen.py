"""Calculate the most a waste receiver can bid, excluding public incentives."""
import csv
import math
import sys


def screen(row):
    data = {k: float(v) for k, v in row.items() if k != 'case'}
    if not all(math.isfinite(v) and v >= 0 for v in data.values()):
        raise ValueError("Use finite nonnegative quantities")
    years = int(data['years'])
    rate = data['discount']
    cost = data['capital_USD']
    gallons = data['paid_gallons_per_year']
    if not (0 < years <= 100 and years == data['years'] and rate <= 1 and gallons and cost):
        raise ValueError("Check life, discount as fraction, paid volume and price")
    pv = sum((1+rate)**(-y) for y in range(1, years+1))
    repairs = data['overhaul_USD']*sum((1+rate)**(-y) for y in range(10, years+1, 10))
    power = data['net_kWh_per_year']*data['avoided_USD_kWh']
    gate = data['fee_USD_gal']*gallons
    needed = (cost+repairs)/pv + data['annual_opex_USD']-power
    ceiling = (power+gate-data['annual_opex_USD'])*pv-repairs
    margin = gate-needed
    assert math.isclose(margin*pv, ceiling-cost, abs_tol=.0001)
    return dict(case=row['case'], net_annual_USD=round(margin), max_bid_USD=round(ceiling),
                minimum_fee_USD_gal=round(max(0, needed/gallons),5),
                required_capital_cut_pct=round(max(0, 1-ceiling/cost)*100,2))


if __name__ == '__main__':
    with open(sys.argv[1], newline='') as f:
        results = [screen(r) for r in csv.DictReader(f)]
    out = csv.DictWriter(sys.stdout,fieldnames=results[0].keys(),lineterminator='\n')
    out.writeheader()
    out.writerows(results)
