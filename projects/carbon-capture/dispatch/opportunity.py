"""Reselect the raw heat exchanger when it displaces host heat. See HEAT.md."""
import argparse
import csv
from math import log
from model import HERE, Duty, FLOW, OWN, HEAT, STEAM, LIMIT, POWER_CW, VARIABLE_CW, recovery, write
from assist_heat import VOLUME
from allocate_heat import solutions
from reproduce import parse
from financed import hardware, calendar


def optimize(row,point,controls):
    name = row['case']
    x = parse(point)
    y = {k:float(v) for k,v in row.items() if k not in ('case','schedule')}
    duty = hardware(name,x,Duty(supply=22.,void=y['void'],product_ppm=int(y['water_ppm'])))
    cp = 1.5*(1+duty.ballast)
    dt = x.adsorb-duty.supply
    reaction = y['hot_duty']*FLOW/.0036-y['kg']*cp*x.period**(-1)*y['steam_span']
    y.update(reaction_kW=reaction,cold_lmtd=x.rise/log(dt/(dt-x.rise)))
    legs = int(y['legs'])
    y.update(recovery(x,duty,y,legs))
    # No change in the auxiliary chiller load below 25.6 C. The timing-sensitive
    # membrane and mixer charges are held fixed as a sensitivity only.
    assert max(calendar('coolest'))<=25.6
    def thermal(h,g,ua,share):
        fan = VOLUME*250/(.7*1000*FLOW) if g>0 else 0.
        return (2062*OWN*ua+fan*POWER_CW+h*VARIABLE_CW
                +HEAT*max(0.,h+g*share-STEAM))
    base = controls-thermal(y['hot_duty'],y['raw_duty'],y['gas_UA'],0.)
    opts = list(solutions(x,y,legs,ballast=duty.ballast))
    opts.append(dict(hot_GJ=y['required_GJ'],gas_GJ=0.,gas_UA=0.,drop=0))
    eligible = [r for r in opts if r['hot_GJ']<=LIMIT]
    if not eligible:
        return
    def bill(r,f):
        return base+thermal(r['hot_GJ'],r['gas_GJ'],r['gas_UA'],f)
    def maxshare(r):
        slack = 5.84-bill(r,0.)
        if slack<0:
            return -1.
        if r['gas_GJ']==0:
            return 1.
        cap = min(LIMIT,max(STEAM,r['hot_GJ'])+slack/HEAT)
        return min(1.,(cap-r['hot_GJ'])/r['gas_GJ'])
    best_share = max(map(maxshare,eligible))
    for f in (0.,.25,.5,.75,1.):
        feasible = [r for r in eligible if r['hot_GJ']+f*r['gas_GJ']<=LIMIT]
        best = min(feasible,key=lambda r:bill(r,f)) if feasible else None
        yield dict(case=name,overlap=f,original=controls,retained=controls+
                   HEAT*(max(0.,y['hot_duty']+f*y['raw_duty']-STEAM)-max(0.,y['hot_duty']-STEAM)),
                   original_heat_ok=int(y['hot_duty']+f*y['raw_duty']<=LIMIT),
                   options=len(feasible),drop=best['drop'] if best else None,
                   gas_UA=best['gas_UA'] if best else None,
                   retuned=bill(best,f) if best else None,
                   no_assist=bill(opts[-1],f),no_assist_heat_ok=int(y['required_GJ']<=LIMIT),
                   max_shared=best_share if best_share>=0 else None)


def table(prefix,files):
    points = {}
    for path in files:
        with (HERE/path).open() as f:
            for r in csv.DictReader(f):
                points[r.get('case',r.get('name'))] = r
    with (HERE/(prefix+'decision.csv')).open() as f:
        values = {r['case']:r for r in csv.DictReader(f)}
    with (HERE/(prefix+'package.csv')).open() as f:
        for row in csv.DictReader(f):
            key = row['case']
            alt = values[key]
            if row['schedule']=='coolest' and alt['geometry_and_cycle']=='1' and alt['subtotal']:
                yield from optimize(row,points[key],float(alt['subtotal']))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--prefix',default='')
    cli.add_argument('--inputs',nargs='+',default=['inputs.csv','finance_inputs.csv'])
    opt=cli.parse_args()
    write(opt.prefix+'opportunity.csv',table(opt.prefix,opt.inputs))
