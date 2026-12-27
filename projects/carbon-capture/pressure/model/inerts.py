"""End-of-adsorption void nitrogen and oxygen screen. Bed at 1 bar. No purge credit."""
from math import expm1
from bed import simulate,TA,TD,COLD, Q, F, INERT, W, TARGET, Z, G
from retune import config
from common import read,write
from qualified import A


def test(m=8,ticks=640):
    x={k:float(v) for k,v in read('pulse')[-1].items()}
    n=9
    ta=1780*(5/9+.0001)
    td=1780*(2/9+.0001)
    cfg=config(m,-.2875,0.,.08,.7)
    profiles,q,start,ledger=simulate(m,ticks,time=ta/TA,extra_hot=td/TD,
        variable=True,feed=x['q']/Q,detail=True,units=n,period=1780.,
        spec=[(k,*r) for k,r in enumerate(cfg)])
    feed=F
    mol=x['q']/TARGET*profiles[-1]['relative_feed']/ticks
    dt=ta/ticks
    frac=-expm1(-dt/COLD)
    inert=co2=water=0.
    # One further step from the terminal loading at the last modeled flow.
    for i,(mass,onset,h,cmax,hmax) in enumerate(cfg):
        a,b=0.,min(feed+q[i]*mass/mol,1.)
        for _ in range(36):
            y=(a+b)/2
            w=W+Z*(y-F+TARGET)
            gas=INERT+y+w
            p=y/gas
            eq=3/(1+(onset/p)**30)
            if y+min(dt*cmax,frac*(eq-q[i]))*mass/mol>feed:
                b=y
            else:
                a=y
        feed=y
        inert+=mass*INERT/gas
        co2+=mass*p
        water+=mass*w/gas
    assert abs(inert+co2+water-1)<1e-10
    # 200 ppmv assigned to residual water. All nonadsorbing inerts enter the product.
    sale=ledger/G
    conc=100/(8.314462618*(A+273.15))
    allowance=sale*.0003/.9995
    for v in (.02,.0225,.025,.03):
        nitrogen_oxygen=v*conc*inert
        frac=nitrogen_oxygen/(nitrogen_oxygen+sale)
        yield dict(cells=m,ticks=ticks,swing=ledger,volume=v,end_inert=inert,end_water=water,
          end_co2=co2,inert_mol_kg=nitrogen_oxygen,allowance=allowance,
          inert_ppm=1.e6*frac*.9998,water_ppm=200.,purity_pct=99.98*(1-frac),
          allowable_volume=allowance/(inert*conc),residual_mol_kg=allowance-nitrogen_oxygen,
          displaced_heel_CO2=v*conc*(1/(1+Z)-co2))


if __name__=='__main__':
    write('inerts',(row for m,t in ((4,320),(8,640),(20,1600)) for row in test(m,t)))
