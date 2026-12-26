"""Cross-check the offer against a complete synthetic matched year. Never settles a fee."""
import csv
from io import StringIO
import json
from math import isclose
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
protocol = here.parent / 'validation'
sys.path.insert(0, str(protocol))
from validate import assess, design, INPUT

sites = json.loads((here/'sites.json').read_text())
plan = json.loads((protocol/'example_plan.json').read_text())
plan.update(before='2025-01-01', after='2026-01-01', days=365,
            max_meter_kWh_per_kg=sites['mwh'], annual_charge_USD=26000,
            pairs=[['TEST','Trial','Peer']])
plant = next(x for x in sites['data'] if x['id']=='60701')


def paired(case, avoided):
    # The changes in this example are hypotheses. The peer has no change.
    price = float(case['price_USD_MWh'])*.90/1000
    plan['price_USD_kWh'] = price
    kg = plant['t']*float(case['gain_pct'])*10
    kwh = kg*sites['mwh']
    assert isclose(kwh/1000, float(case['MWh']), abs_tol=.005)
    stream = StringIO()
    writer = csv.writer(stream)
    writer.writerow(INPUT)
    for key in design(plan)['TEST']:
        treated = key[1:3] == ('Trial','after')
        writer.writerow([*key,'OK',12e6+kg*treated,1e6-avoided*8760*treated,
                         35e6+kwh*.95*treated,1e6+kwh*.035*treated])
    stream.seek(0)
    summary, (row,) = assess(plan,stream)
    assert summary['decision']=='HOLD'  # A single pair cannot pass a replication gate.
    operating = row['min_surplus_USD_h']*8760+26000
    assert isclose(operating,float(case['adjusted_surplus']),abs_tol=.01)
    eligible = min(row[k] for k in ('min_extra_kg_h','min_paid_kW','min_avoided_kg_h'))>0
    fee = min(26000,.8*max(0,operating)) if eligible else 0
    if eligible:
        assert isclose(fee,float(case['adjusted_fee']),abs_tol=.01)
    else:
        assert fee==0
    return [case['case'],avoided,round(row['min_avoided_kg_h'],3),round(operating,2),
            round(fee,2),round(operating-fee,2),round(fee-20800,2),summary['decision']]


out = csv.writer(sys.stdout,lineterminator='\n')
out.writerow(['synthetic_case','hypothetical_avoided_kg_h','lower_avoided_kg_h','lower_surplus_USD',
              'conditional_fee_USD','site_after_fee_USD','supplier_after_cost_USD','replication'])
with (here/'deal.csv').open() as f:
    for row in csv.DictReader(f):
        if row['case'] in ('lean','lean_volume','lean_high','lean_low'):
            for drop in [20,8]:
                out.writerow(paired(row,drop))
