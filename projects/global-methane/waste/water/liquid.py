"""Indicative incremental dissolved-methane retrofit, real EUR and CH4 mass."""
import csv
import math
import sys

INPUT = ('case,m3_year,mg_L,to_meter,used,destruction,base_escape,residual_escape,'
         'electric_yield,kWh_m3,EUR_kWh,service_EUR_m3,saved_EUR_m3,fixed_EUR_year,'
         'installed_EUR,years,rate').split(',')
LHV = 50 / 3.6  # kWh per kg, methane lower heating value at 50 MJ/kg


def screen(row):
    if set(row) != set(INPUT) or not row['case']:
        raise ValueError('Use the offers.csv header and a nonempty case')
    data = {k: float(v) for k,v in row.items() if k != 'case'}
    if not all(math.isfinite(x) and x >= 0 for x in data.values()):
        raise ValueError('Enter nonnegative finite values')
    if any(data[k] > 1 for k in INPUT[3:9]+['rate']):
        raise ValueError('Fractions must be between 0 and 1')
    volume = data['m3_year']
    years = data['years']
    if not (0 < years <= 100 and years.is_integer() and volume > 0):
        raise ValueError('Enter positive annual water flow and whole years up to 100')
    pv = sum((1+data['rate'])**-t for t in range(1, int(years)+1))
    price = data['EUR_kWh']
    mg = data['mg_L']
    r, d = data['to_meter'], data['destruction']
    # Yield is electricity per unit of destroyed methane energy in the usable branch.
    kWh_per_mg = LHV * r * data['used'] * d * data['electric_yield'] / 1000
    net = mg*kWh_per_mg - data['kWh_m3']
    unit = net*price - data['service_EUR_m3'] + data['saved_EUR_m3']
    op = volume*unit - data['fixed_EUR_year']
    profit = op - data['installed_EUR']/pv
    mass = mg * volume / 1e6
    project_escape = (1-r)*data['residual_escape'] + r*(1-d)
    abated = mass * (data['base_escape'] - project_escape)
    required = data['service_EUR_m3']-data['saved_EUR_m3']+data['kWh_m3']*price
    required += (data['fixed_EUR_year'] + data['installed_EUR']/pv)/volume
    slope = kWh_per_mg * price
    min_mg = round(max(0, required)/slope, 3) if slope else ('none' if required > 0 else 0)
    return dict(case=row['case'], metered_CH4_t=round(mass*r,3),
                avoided_CH4_t=round(abated,3), net_kWh=round(net*volume),
                operating_EUR=round(op), max_capital_EUR=round(op*pv),
                annual_margin_EUR=round(profit), minimum_mg_L=min_mg,
                extra_savings_EUR_m3=round(max(0,-profit)/volume,6),
                joint_screen='candidate' if profit > 0 and abated > 0 else 'hold')


if __name__ == '__main__':
    with open(sys.argv[1], newline='', encoding='utf-8-sig') as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != INPUT:
            raise SystemExit('Use the offers.csv header')
        results = [screen(r) for r in reader]
    if not results:
        raise SystemExit('No cases found')
    target = csv.DictWriter(sys.stdout,fieldnames=results[0],lineterminator='\n')
    target.writeheader()
    target.writerows(results)
