"""Four reversible illustrative joint responses. Each has the same unary data."""
import math, csv
from pathlib import Path
from vapor import psat,heat
from math import exp,log

HERE=Path(__file__).resolve().parent
def table(name):
    with (HERE/name).open() as f: return [tuple(map(float,r)) for r in list(csv.reader(f))[1:]]
SITES=table('sites.csv')
CAP,Z1,E1,EXT=table('layers.csv')[0]
R=.008314462618
# m waters in a single associated state, K on relative humidity basis.
VARIANTS={'separate':(0,0.,0.),'one':(1,8.,0.),'two':(2,16.,0.),'hot':(1,8.,30.)}


def state(t,p,w,variant):
    """Return carbon, water in mol/kg and bound energy in kJ/kg relative to vapour."""
    m,k,dh=VARIANTS[variant]
    d=(1/t-1/298.15)/R
    a=w/psat(t)
    y=k*a**m*exp(dh*d)
    en=0.
    co=0.
    for z,h,q in SITES:
        u=p*exp(z+h*d)*(1+y)
        n=q*u/(1+u)
        co+=n
        en+=h*n
    n_h=co*m*y/(1+y)
    u=w*exp(Z1+E1*d)
    l=EXT*a
    assert 0<=l<1
    layer=CAP*u/(1-l+u)
    bulk=layer*l/(1-l)
    return co,layer+bulk+n_h,en+E1*layer+(bulk+n_h)*heat(t)+(dh*n_h/m if m else 0.)


def report():
    with (HERE/'checks.csv').open('w',newline='') as f:
        r=csv.writer(f,lineterminator='\n')
        r.writerow(['T_C','a','CO2_kPa','source','approximate_observation_mol_kg',
                    *[x+'_'+k for k in VARIANTS for x in ('carbon','water')]])
        cases=[]
        for T in [15,25,35]:
            for a in [.2,.5,.8]:
                cases.append((T,a,.042,'ambient design',''))
        # Approximate nonoverlapping markers from Young et al. Fig. 7. Exclude the
        # unresolved cluster nearest p=0 and any inference from fit lines.
        cases.extend((int(T),float(a),float(p),'Young Fig 7',float(obs))
                     for T,a,p,obs in table('markers.csv'))
        for T,a,p,src,y in cases:
            t=T+273.15
            out=[round(x,5) for k in VARIANTS for x in state(t,p,a*psat(t),k)[:2]]
            r.writerow([T,a,p,src,y,*out])


if __name__=='__main__': report()
