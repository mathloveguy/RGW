"""Link each price to reversible gas compression over just part of the pressure range."""
from climate import histories,save,min_MWh,HERE,read
from functools import lru_cache
import CoolProp as cp
import math
@lru_cache(None)
def phase(p):
    a=cp.AbstractState('HEOS','CO2&Nitrogen')
    a.set_mole_fractions([p,1.-p])
    a.specify_phase(cp.iphase_gas)
    return a
@lru_cache(None)
def reversible(T,p):
    a=phase(p)
    a.update(cp.PT_INPUTS,120000.,T)
    g=a.gibbsmolar();s=a.smolar()
    a.update(cp.PT_INPUTS,2000000.,T)
    assert s>a.smolar() and a.rhomolar()>0.
    return (a.gibbsmolar()-g)/(p*.0440095*3.6e6)
def run():
    F={q['site']:q for q in read(HERE/'floors.csv')}
    for site,weather in histories():
        a=F[site]
        e=float(a['tariff']);h=float(a['gas']) if a['gas'] else None
        hours=[(t,x) for t,y,x in weather if 5<=t<=45 and .05<=y<=.95]
        assert max(x for _,x in hours)<=120.
        for p in (.95,.995):
            # Grant both the lowest split and lowest compression separately.
            s=min(min_MWh(t,p=p) for t in set(t for t,x in hours))
            v=min(reversible(t+273.15,p) for t in set(t for t,x in hours))
            max_phi=1.-(min(t for t,x in hours)+273.15)/393.15
            best=min(e,3.6*h/max_phi) if h else e
            yield dict(site=site,p=p,hours=len(hours),min_split_kWh=1000*s,min_lift_kWh=1000*v,
                       e=e,h=h,effective_USD_MWh=best,electric_cost=e*(s+v),
                       available_cost=best*(s+v),ceiling_for_5=5/(s+v),
                       lift_share_exhausting_5=(5/best-s)/v)
def verify():
    # Independent pressure quadrature vs Gibbs difference at the cold edge.
    for p in (.95,.995):
        a=phase(p)
        T=278.15
        n=240;step=math.log(2.e6/120000.)/n
        integral=0.
        for j in range(n+1):
            P=120000.*math.exp(step*j)
            a.update(cp.PT_INPUTS,P,T)
            integral+=P/a.rhomolar()*(1 if j in (0,n) else (2 if j%2==0 else 4))
        v=integral*step/3/(p*.0440095*3.6e6)
        ref=reversible(T,p)
        assert abs(v/ref-1.)<1e-4
        print(cp.__version__,p,1000*v,1000*ref)
if __name__=='__main__':
    verify()
    save('delivery.csv',run())
