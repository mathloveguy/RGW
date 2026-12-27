"""Price declining-pressure delivery to the same final battery limit. See OUTLETS.md."""
from functools import lru_cache
from bisect import bisect_right
from common import read, write, ELEC, OWN, ANNUITY
from cost import POWER, pressure
from temperatures import DENSITY
from drying import SPEC
from utilities import COOLING_DUTY, AUX

GAS=dict(DENSITY)
GAS.update({(int(r['t']),int(r['p'])):float(r['moles_L']) for r in read('low')})
FACTOR=1+pressure(40,SPEC)['compression']*OWN/(ANNUITY*POWER[40]*ELEC)
VARIABLE=FACTOR*ELEC+.0036*AUX/COOLING_DUTY


@lru_cache(None)
def split(p,t,a,n=0):
    """One L of void, zero or n hot-to-hot equalizations, then gas routed to lower headers.
    Enumerate up to four extra pressure levels. First header at 1 bar. Flow weighted work.
    """
    cold=.039334742*(307.15/(273.15+a))
    final=cold+(GAS[t,p]-cold)/(1+n)
    j=min(p-1,bisect_right([GAS[t,i] for i in range(1,p+1)],final))
    # A passive lower outlet has to remain below the donor pressure until the end.
    r=[cold]+[GAS[t,i] for i in range(2,j+1)]+[final]
    assert min(y-x for x,y in zip(r,r[1:]))>=-1.e-9
    # k discrete compressor inlets, W per tonne weighted by mol/L.
    table={(1,k):(POWER[1]*(r[k]-cold),(1,)) for k in range(1,j+1)}
    for d in range(2,min(j,4)+1):
        for k in range(d,j+1):
            table[d,k]=min((table[d-1,i][0]+POWER[i+1]*(r[k]-r[i]),
                            table[d-1,i][1]+(i+1,)) for i in range(d-1,k))
    delta=final-cold
    credit=POWER[p]*delta
    result={d:(w-credit,cuts) for (d,k),(w,cuts) in table.items() if k==j}
    # Equilibrium withdrawal with continuously adjustable inlet. Monotone-work brackets.
    result['lower']=sum(POWER[i+1]*(r[i]-r[i-1]) for i in range(1,j+1))-credit
    result['upper']=sum(POWER[i]*(r[i]-r[i-1]) for i in range(1,j+1))-credit
    return delta,result


def extra(p,t,a,void,q,n,headers,gross=1.):
    delta,power=split(p,t,a,n)
    remaining=delta*void
    if remaining>q or headers not in power:
        return None
    if headers in ('lower','upper'):
        w=power[headers]
        cuts=()
    else:
        w,cuts=power[headers]
    return dict(fraction_high=1-remaining/q,low='-'.join(map(str,cuts)),
                incremental_kWh_t=w*gross*void/q,incremental_cost=w*gross*void/q*VARIABLE)


def examples():
    for p,t,a in ((66,145,34),(40,144,35),(25,144,34)):
        for void,n in ((2.125,0),(2.125,1),(2.125,3),(2.125,8),(1.,0),(.6,0),(.25,0),(.1,0)):
            for k in (1,2,3,4,'lower','upper'):
                x=extra(p,t,a,void,2.42,n,k)
                if x:
                    yield dict(bar=p,t=t,a=a,void=void,levels=n,headers=k,**x)


if __name__=='__main__':
    write('blowdown',examples())
