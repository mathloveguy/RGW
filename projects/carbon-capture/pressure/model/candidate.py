"""Break points for a hypothetical low-volume contactor. Price all listed items separately."""
from dataclasses import replace
from math import sqrt,log
from common import write, OWN, HOURS, TARGET
from qualified import humid, capacity, P,A,T,Z,Q,DC, Train, score, CHEAP
from switching import switching, FEED, TAIL, RAW

DRIVE=.9
ORDER=30
V=.02
BASE=Train(N=0,head=20,coolant=1.5,dynamic=True,void=V,thermal=150.,shell=CHEAP,
           clean_swing=capacity(ORDER,DRIVE))
UNITS=range(6,33)


def best(cfg=BASE,wet=None,counts=UNITS):
    if not wet:
        wet=humid(drive=DRIVE)
    feasible=(score(replace(cfg,units=n),P,A,T,Z,Q,1,wet) for n in counts)
    return min((x for x in feasible if x),key=lambda r:r['total'],default=None)


def cases():
    for case,kw,ww in [
         ('screen',{},{}),
         ('compact',dict(joint=275.9,usd_lb=6.23),{}),
         ('separate',dict(shell=1.),{}),
         ('body_discount',dict(basis='fob'),{}),
         ('no_hardware_discount',dict(thermal=300,shell=1.),{}),
         ('thermal_300',dict(thermal=300.),{}),
         ('thermal_500',dict(thermal=500.),{}),
         ('historical_metal',dict(joint=120.7,usd_lb=4.33),{}),
         ('head_85',dict(head=85.),{}),
         ('chill',{},dict(chill=True)),
         ('new_cooling',{},dict(new_cool=True)),
         ('no_20C_supply',{},dict(supply=30)),
         ('product_resistance_500',{},dict(drag=500)),
         ('step_ratio_1.1',{},dict(friction=1.1)),
         ('old_drive',dict(clean_swing=capacity(20)),dict(drive=.8)),
         ('slower_step',dict(clean_swing=capacity(24,DRIVE)),{}),
         ('price_10',dict(price=10.),{}),
         ('price_30',dict(price=30.),{}),
         ('coat_940',dict(fill=1.02/(1/.94+.02)),{}),
         ('extra_mass_10pct',dict(resistance_heat=.1),{}),
         ('loss_1pct',dict(retain=.99),{}),('loss_5pct',dict(retain=.95),{}),
         ('loss_10pct',dict(retain=.90),{}),
         ('100k',dict(turns=100000),{}),
         ('enclosure_10pct_hot',dict(steel=.10),{}),
         ('enclosure_hot',dict(steel=1.),{}),
         ('dwell_30',dict(seconds=30.),{}),
         ('dwell_100',dict(seconds=100.),{}),
         ('void_0.03',dict(void=.03),{}),('void_0.05',dict(void=.05),{}),
         ('void_0.08',dict(void=.08),{}),
         ('independent_cooling',dict(head=85.,shell=1.,thermal=300.),
            dict(chill=True,new_cool=True)),
         ('operating_stress',dict(head=85.,shell=1.,thermal=300.,resistance_heat=.1,
              retain=.95,seconds=30.),dict(chill=True,new_cool=True,drag=500)),
         ('combined',dict(retain=.99,seconds=30.,fill=1.02/(1/.94+.02)),dict(drag=100))]:
        w=humid(**dict({'drive':DRIVE},**ww))
        cfg=replace(BASE,**kw)
        x=best(cfg,w) if w else None
        if x:
            yield dict(case=case,swing=cfg.clean_swing*cfg.retain,**x,
                       thermal_room=cfg.thermal+x['room']/(x['UA']*OWN),
                       media_room=cfg.price*(1+x['room']/(x['initial']+x['later'])),
                       remaining_USD=x['room']/OWN)
        else:
            print('rejected',case)


def access():
    for v in (.005,.01,.02,.025,.03,.04,.05,.06,.075):
        cfg=replace(BASE,void=v)
        x=best(cfg)
        if not x: continue
        n,kg,sec=x['units'],x['mass'],x['seconds']
        s=switching(x['volume'],P,0,units=n,cold=x['ta']/sec,hot=x['td']/sec,period=sec)
        dp=(1000-s['equivalent_pa'])*RAW/FEED
        assert dp>0
        for share in (1.,.75,.5,.25):
            depth=.000525/2*sqrt(1/5.)
            gap=2*depth*v*share
            opening=kg*v/1000*s['ads']/n
            length=sqrt(dp*opening*share*gap**2/(12*17.5e-6*.5*(FEED+TAIL)))
            area=kg/(2*depth*1000)
            distance=opening*(1-share)*30/(FEED+TAIL)
            yield dict(void=v,share=share,units=n,ads=s['ads'],kg=kg,seconds=sec,
                total=x['total'],dp=dp,depth_um=1.e6*depth,gap_um=gap*1.e6,
                max_length_mm=1.e3*length,manifold_m=distance,area_m2=area,
                support_max=(x['hx']+x['room'])/(area*OWN),
                extra_plate_USD_m2=x['room']/(area*OWN),
                cycles_to_ten_years=36000*HOURS/sec,
                minimum_retention=(Q+DC*v)/cfg.clean_swing,external_fraction=v/(1+v))


def boundaries():
    for name,left,right in [('retain',1.,.90),('void',V,.08),('head',20.,85.),('thermal',150.,300.),
                             ('turns',210000,50000),('price',6.,10.),('seconds',0.,200.),
                             ('shell',CHEAP,1.),('resistance_heat',0.,1.)]:
        def attempt(point):
            x=best(replace(BASE,**{name:point}),counts=[7])
            return x['total'] if x else 1e9
        # Local crossing on the fixed seven-bed branch. No global monotonicity claim.
        assert attempt(left)<=TARGET<attempt(right),name
        for _ in range(22):
            mid=(left+right)*.5
            if attempt(mid)<=TARGET:
                left=mid
            else:
                right=mid
        yield dict(parameter=name,passes=left,fails=right,cost_pass=attempt(left),cost_fail=attempt(right))


if __name__=='__main__':
    write('candidate',cases())
    write('access',access())
    write('edges',boundaries())
