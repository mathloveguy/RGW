"""Short reproducibility checks against the bundled case tables."""
import csv
from collections import Counter
from math import isclose, log
from cost import HERE, LOW, read, original, optimum, pressure, M
from front import Bed
from release import Heating, Release
from heated import heater
from linked import calibrate, release, C0, W0
from bound import MEAN, D, CO2, C
from optimize import candidate
from geometry import limits


def rows(name,n):
    with (HERE/(name+'.csv')).open() as f:
        data=list(csv.DictReader(f))
    assert len(data)==n,(name,len(data))
    assert all(None not in x and None not in x.values() for x in data)
    return data


def close(a,b,tol=1.e-6):
    assert isclose(float(a),float(b),rel_tol=tol,abs_tol=tol),(a,b)


def main():
    close(original()['subtotal'],7.8209343893)
    grid=rows('grid',1080)
    assert Counter(x['status'] for x in grid)==dict(closed=753,no_cut=288,unresolved=39)
    costs=list(read('ranked.csv'))
    assert len(costs)==18
    x=costs[0]
    close(x['subtotal'],13.277492)
    close(optimum(x,LOW)['subtotal'],x['subtotal'])
    for name,n in (('gas',70),('stress',152),('release',71),('header',29),('linked',518),
            ('coupled',76),('pinch',48),('resistance',108),('interface',14),('long',6),
            ('warm',14),('burden',16),('search',30),('tandem',48),('sensitivity',34)):
        rows(name,n)
    for h,expected in ((47.,0.),(60.,.47570130)):
        out=release(C0,W0,calibrate(3,2,h),10.5)
        close(out['delivered'],expected)
    for x in rows('heated',42):
        if x['status']!='closed':
            continue
        close(sum(float(x[k]) for k in ('delivery','fabricated','installation','initial',
                                        'replacement','heat_cost')),x['total'])
        close(float(x['duty'])/(M*float(x['delivered'])),x['GJ_t'])
        assert float(x['required'])<float(x['gamma'])+.0001
    raw=rows('release',71)[3]
    hot=heater(Bed(cp=1.5+.075*(float(raw['water_left'])-float(raw['err_W']))),
               Release(void=2.125),Heating(),143.1,C0,W0)
    close(hot['delivered'],raw['delivered'])
    stages=rows('cascade',25)+rows('residual',20)
    closed=[x for x in stages if x['status']=='closed']
    assert len(closed)==40
    ratio=pressure(1,LOW)['compression']/pressure(1,LOW)['power']
    close(min(float(x['energy_optimistic'])+float(x['continuous_min'])*ratio
              for x in closed),6.38472137)
    close(sum(log((D-C*(i+.5)/10000)/(CO2-C*(i+.5)/10000)) for i in range(10000))/10000,MEAN)
    x=candidate(28,.036,20.,5,divisions=4096)
    close(x['partial'],5.68541261)
    close(x['including_cooling'],8.27113472)
    close(limits(x,.56)['area_bound'],81935.784)
    close(limits(x,.56,active_only=True)['area_bound'],59731.531)
    assert abs(x['capture']*x['feed_co2']-x['product_loss']-x['product_drain']-C)<1.e-9
    assert min(float(x['including_cooling']) for x in rows('tandem',48))>7.96
    for x in rows('verify_wet',6):
        assert x['status']=='closed' and float(x['net_min'])>.95
        assert float(x['minimum_pc'])>=10. and float(x['heat_and_power'])>11.5
    rows('budget',96)
    rows('states',1456)
    costs=rows('bound',18)
    close(costs[0]['cost'],6.24251344)
    close(rows('shared',11)[0]['floor'],5.48929204)
    trade=rows('trade',20)[0]
    close(trade['hx_unit_limit'],382.88953)
    from temperatures import prepare, rate
    match=rate(55,.0352,35,144,prepare(55,.0352,12))
    close(match['cooling'],trade['cooling'])
    close(match['cooling'],min(float(x['cooling']) for x in rows('temperatures',14)))
    close(match['shared'],6.22317408)
    margins=rows('margin',8)
    close(margins[0]['shared'],match['shared'])
    from utilities import AUX, COOLING_DUTY
    cheap=rate(66,.0352,34,145,prepare(66,.0352,12),0.,300.,AUX/COOLING_DUTY)
    close(cheap['shared']+.25,margins[1]['budgeted'])
    close(cheap['UA']*300/1.18,margins[1]['purchase'])
    assert float(margins[4]['room'])>0>float(margins[5]['room'])
    assert float(margins[1]['room_after_chilling'])<0
    # Reprice actual purchase dates without a salvage credit. Keep the 66 bar point fixed.
    for life,expected in ((2,6.786105),(5,6.034495),(8,5.856827),(9,5.834693),(10,5.787294)):
        dates=sum(1.0656**(-j) for j in range(0,30,life))
        row=margins[1]
        close(float(row['budgeted'])-float(row['replacement'])+
              float(row['initial'])*(dates-1),expected)
    from tandem import membranes, Film, Pinch
    high=membranes(66,.0352,t=20.,tail_ppm=2000.,lo=Film(thickness=5.),
                   hi=Film(thickness=5.),n=8192)
    low=prepare(66,.0352,12)[0]
    for key in ('feed_m2','product_m2','capture'):
        close(low[key],high[key],tol=3.e-6)
    assert abs(high['feed_co2']*high['capture']-high['product_loss']-high['product_drain']-C)<1.e-8
    for resistance,expected in ((100.,5.805888),(500.,5.893149),(2000.,6.786380),(5100.,None)):
        try:
            adjusted=prepare(66,.0352,12,5.,resistance)
        except Pinch:
            assert expected is None
            continue
        revised=rate(66,.0352,34,145,adjusted,0.,300.,AUX/COOLING_DUTY)
        close(revised['shared']+.25,expected)
    print('Wet-cycle, pressure, material, utility and geometry checks passed.')


if __name__=='__main__':
    main()
