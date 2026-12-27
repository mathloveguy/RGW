"""Bound a passive tracer after equal-split plug-flow branches. See DELAY.md."""
import argparse
import csv
from math import ceil, log, log2, expm1
from model import HERE, GAS_DENSITY, OWN, WORK, POWER_CW, prepare, write
from mixing import shells
from reproduce import parse


def design(row,point,retention=.99,loss=.25):
    x = parse(point)
    s = x.period/x.beds
    water = int(row['water_ppm'])
    y = {k:float(v) for k,v in row.items() if k not in ('case','schedule')}
    g = prepare(water)[2]
    inert = y['q']/g*y['inert_ppm']/(1e6-water-y['inert_ppm'])
    H = y['hot_gas']
    V = y['delivered']
    mu = inert*(-expm1(-V/H))/V
    ratio = 1/retention
    limit = (500-water)/(999500*ratio)
    def ppm(a):
        return water+(1e6-water)*ratio*a/(1+ratio*a)
    base = dict(case=row['case'],retention=retention,mean_ppm=ppm(mu),limit=limit,mean=mu,allowed_ripple=limit/mu-1)
    if not (x.hot_slots>=2 and y['gas_contact_s']<s and limit>mu):
        return base
    bound = inert/H*(1+1/x.hot_slots+s/(4*y['hot_tau']))
    levels = max(1,ceil(log2(bound/(limit-mu))))
    n = 2**levels
    peak = mu+bound/n
    tol = ((limit-mu)/bound-1/n)/2
    assert ppm(peak)<=500.0000001 and tol>=0
    cycle = V*y['kg']/x.beds/(1000*GAS_DENSITY)
    volume = .5*cycle*(1-1/n)
    equivalent = shells(volume,1)['reference_t']
    extra = loss*POWER_CW*(WORK[65]-WORK[66])*V/y['q']
    cost = y['adjusted_USD_t']+extra
    return dict(**base,bound=bound,levels=levels,samples=n,peak_ppm=ppm(peak),
                cycle_m3=cycle,increment_m3=volume,smallest_L=cycle*500/n,
                max_shift_pct=100*tol,timing_ms_at_mean=1000*tol*s,
                press_ok=int(y['valve_bar']+loss<=1),added_bar=loss,
                compression_add=extra,hardware_cap=(5.84-cost)/OWN,
                shell_proxy=equivalent,with_shell=cost+equivalent,
                with_3shell=cost+3*equivalent,with_10shell=cost+10*equivalent,
                plus_tower=cost+equivalent+y['tower_floor'],
                plus_overlap=cost+equivalent+y['same_heat_charge'])


def rows(prefix,files):
    points = {}
    for file in files:
        with (HERE/file).open() as f:
            for row in csv.DictReader(f):
                points[row.get('name',row.get('case'))] = row
    out = []
    with (HERE/(prefix+'package.csv')).open() as f:
        for row in csv.DictReader(f):
            out.append(design(row,points[row['case']]))
    fields = max(out,key=len).keys()
    for r in out:
        yield {k:r.get(k,'') for k in fields}


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--prefix',default='')
    cli.add_argument('--inputs',nargs='+',default=['inputs.csv','finance_inputs.csv'])
    a = cli.parse_args()
    write(a.prefix+'delay.csv',rows(a.prefix,a.inputs))
