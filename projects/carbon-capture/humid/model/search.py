"""Re-optimize the hypothetical train under the operating burden. All costs USD/t."""
import csv
from math import floor
from paths import HERE
from burden import (EXTRA, LABOR, AUX, ANNUITY, MEMBRANE, MODULE, SPEC,
                    TARGET, STEAM, sheet)
from drying import C, D, H2O
from staged import split, best, HOT, saturation
from screen import KILN

MAX_GAS = (1-(1325543-213678)/KILN)/(213678/8760/(133.472*3.6))


def feeds(temp, resolution):
    p = min(H2O,saturation(temp+273.15))
    ratio = p/(1-p)
    top = D*ratio/C
    yield top,0.,0.    # no membrane, whole remaining water intake cycles
    for i in range(floor(ratio*resolution)+1, int(top*resolution)+1):
        z = i/resolution
        if z >= top:
            continue
        area,leak,_ = sheet(temp,z)
        yield z,area,leak


def choose(temp, stages, prices=SPEC, resolution=500, bars=range(9,71), duty=MAX_GAS,
           min_z=0., max_z=1., label='grid'):
    best_so_far = {}
    count = 0
    for z,area,leak in feeds(temp,resolution):
        if z < min_z or z > max_z:
            continue
        split.cache_clear()
        equipment = area*(MODULE*ANNUITY*(1+EXTRA)+MEMBRANE)
        for n in stages:
            for p in bars:
                if z*p/(1+z) >= saturation(HOT):
                    continue
                x = best(n,p,prices,z=z,leak=leak,dry_feed=True,gamma=143.1,kinetics=True,
                         duty_limit=STEAM+duty if duty is not None else None,
                         equipment_adder=EXTRA)
                if not x:
                    continue
                count += 1
                value = x['total']+equipment+LABOR
                if n not in best_so_far or value < best_so_far[n]['cost']:
                    best_so_far[n] = dict(label=label,t=temp,n=n,bar=p,water=z,area=area,
                        capture=C/(.3075-leak),cuts=x['cuts'],kJ_mol=x['h'],r=x['r'],
                        heat=x['heat'],seconds=x['seconds'],cost=value,quarter=value+.25*AUX,
                        gap=value-TARGET)
    print(label, temp, count, 'admissible configurations', flush=True)
    yield from best_so_far.values()


def results():
    for t in (20,25,30,40):
        winners = list(choose(t,(1,2,4,5,6,8,12)))
        yield from winners
        # A finer local check near the best five-section point.
        for win in winners:
            if win['n']==5:
                yield from choose(t,(5,),resolution=5000,bars=range(max(9,win['bar']-2),
                     min(71,win['bar']+3)),min_z=win['water']-.003,
                     max_z=win['water']+.003,label='local')
    yield from choose(20,(5,12), duty=None, label='clean_heat')


if __name__ == '__main__':
    with (HERE/'search.csv').open('w',newline='') as out:
        for i,row in enumerate(results()):
            if i == 0:
                writer = csv.DictWriter(out, row.keys(),lineterminator='\n')
                writer.writeheader()
            writer.writerow({k:round(x,8) if isinstance(x,float) else x for k,x in row.items()})
            out.flush()
