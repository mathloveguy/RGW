"""All sale gas at 66 bar. Impose measured-data-informed water and finite CO2 sensitivity."""
from dataclasses import replace
from math import log,tanh
from functools import lru_cache
from unittest.mock import patch
from common import write, read, OWN, ANNUITY, M, TARGET
from plant import Train, score, terms, Z, LIMIT, CHEAP
from tandem import membranes, henry, Pinch, Film
from staged import CO2, tail, split
from sorbate import LIFT, WET, FW
from dryer import spycher
from cost import pressure, FLOW
from burden import MEMBRANE, MODULE
from drying import SPEC
from utilities import account
from switching import switching
from vessel import vessel

P,A,T,Q=66,34,145,2.42
HOT=float(read('wet')[1]['CO2_mol_L'])
# Grant a CO2-rich initial heel at equal water-to-CO2 ratio. Use ideal cold gas.
DC=HOT-100/(8.314462618*(A+273.15)*(1+Z))
SAT,FACTOR,HENRY=spycher(P)


@lru_cache(None)
def humid(ppm=2000,drag=0.,supply=20,drive=.8,friction=1.,chill=False,new_cool=False):
    def correction(t):
        return HENRY if t==30. else henry(t)
    # Same consecutive gas dryers. Hold the stated 95% net removal after drains.
    with patch('tandem.henry',correction):
        try:
            d=membranes.__wrapped__(P,Z,t=supply,tail_ppm=ppm,ppm=200,
                         lo=Film(thickness=5),hi=Film(thickness=5,external=drag),
                         enhance=FACTOR,n=1024)
        except Pinch:
            return None
    args=Z,True,CO2-d['feed_co2'],d['gross'],d['tail_water']
    split.cache_clear()
    mean,cuts=split(12,95,*args)
    hc=LIFT*(mean/95+log(WET*friction/drive**2))
    hw=sum((j-i)*max(47.,LIFT*log(FW/(drive**2*tail(j,*args)[1])))
            for i,j in zip((0,)+cuts,cuts))/95
    pack=pressure(P,SPEC)
    fa,pa=d['feed_m2'],d['product_m2']
    dry=(pa+fa)*MEMBRANE+(MODULE*fa+200*pa)*OWN
    comp=pack['power']+pack['compression']*OWN/ANNUITY
    key='including_cooling' if new_cool else 'shared'
    def price(e):
        return account(dict(d,partial=0.,power=pack['power'],heat_GJ_t=e),
                       t=supply,carnot_fraction=1/3 if chill else None)[key]
    base=price(0)
    return (d['gross'],mean/95,dry,comp,base,price(1)-base,d['capture'],hc,hw,DC)


def capacity(n=20.,drive=.8,retention=1.):
    return 3*tanh(-.5*n*log(drive))*retention


def thresholds():
    for ppm in (2000,3000,4000,4400,5000,6000):
        for drag in (0,100,500,2000):
            for drive in (.7,.75,.8,.85,.9):
                h=humid(ppm,drag,drive=drive)
                if not h:
                    continue
                reaction=h[0]*(h[7]+Z*h[8])/M
                cap=(LIMIT/reaction-1)*Q/DC
                for n in (12.,20.,100.):
                    for r in (1.,.9):
                        clean=capacity(n,drive,r)
                        material=(clean-Q)/DC
                        yield dict(ppm=ppm,drag=drag,drive=drive,hill=n,retained=r,
                            gross=h[0],capture=h[6],co2_heat=h[7],water_heat=h[8],
                            reaction_GJ_t=reaction,heat_cap=cap,material_cap=material,
                            joint_L_kg=min(cap,material),capacity=clean,
                            min_retention_zero_void=Q/clean*r)


def scenarios():
    # The reference leaves utility switching unpriced. All other cases price it.
    plain=Train(N=0)
    live=replace(plain,coolant=1.5,dynamic=True)
    light=replace(live,joint=275.9,usd_lb=6.23,thermal=150.,head=20.)
    warm=replace(light,divert=60,gas_unit=2062,drop=250,multiplier=1)
    for case,b in [('anchor',plain),('hardware',live),('light',light),('preheat',warm),
                   ('discount',replace(warm,joint=0.,shell=CHEAP,basis='fob')),
                   ('fast',replace(warm,speedup=2.,gamma=286.2)),
                   ('low_body',replace(warm,basis='fob')),
                   ('service',replace(warm,chiller=True,cooling=True))]:
        for tail_ppm,drag,n,drive,r in [(2000,0,20,.8,1.),(4400,0,20,.8,1.),
            (2000,500,20,.8,1.),(2000,0,12,.8,1.),(2000,0,20,.8,.9),
            (2000,0,20,.85,1.),(2000,0,20,.9,1.),(2000,0,30,.9,1.)]:
            w=humid(tail_ppm,drag,drive=drive,chill=b.chiller,new_cool=b.cooling)
            if not w:
                continue
            usable=capacity(n,drive,r)
            for v in (0.,.005,.01,.02,.03,.04,.05,.06,.075,.1,.25,2.125):
                # At v=0 use the original solid inventory volume with free gas transfer.
                c=replace(b,clean_swing=usable,N=0 if v else -1,void=v or 2.125)
                if not terms(c,P,A,T,Z,Q,w):
                    continue
                best=None
                for units in (range(6,33) if b.dynamic else [24]):
                    cfg=replace(c,units=units)
                    row=score(cfg,P,A,T,Z,Q,0,w)
                    if row and (best is None or row['total']<best['total']):
                        best=row
                if not best:
                    continue
                cfg=replace(c,units=best['units'])
                row=score(cfg,P,A,T,Z,Q,1,w)
                assert row['reload']+Q<usable
                assert abs(row['rise']-DC*cfg.void)<1e-6
                yield dict(case=case,tail=tail_ppm,drag=drag,hill=n,drive=drive,retain=r,
                    swing=usable,water_heat=w[8],max_price_kg=(row['room']/
                    (row['initial']+row['later'])+1)*cfg.price,**row)


if __name__=='__main__':
    write('caps',thresholds())
    write('qualified',scenarios())
