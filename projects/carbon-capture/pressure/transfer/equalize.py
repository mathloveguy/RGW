"""Pressure inventory and ideal hot-to-cold capital-free transfer screen."""
from os import environ
from CoolProp import AbstractState, PT_INPUTS, DmolarT_INPUTS
CO=AbstractState('HEOS','CO2')
TC,TH=307.15,418.15
V=float(environ.get('VOID_L_KG','2.125'))*1.e-3
M=44.0095
R=8.314462618e-3
Z=.0352
Q=2.42

def mol(p,t):
    CO.update(PT_INPUTS,p*1.e5,t)
    return V*CO.rhomolar()

def bar(n,t):
    CO.update(DmolarT_INPUTS,n/V,t)
    return CO.p()/1.e5

def energy(n,t):
    CO.update(DmolarT_INPUTS,n/V,t)
    return CO.umolar()*n/1.e3

def enthalpy(n,t):
    CO.update(DmolarT_INPUTS,n/V,t)
    return CO.hmolar()/1.e3

L,H=mol(1,TC),mol(66,TH)

def ladder(low=L,high=H,tc=TC,th=TH,loss=0.0):
    # Return hot donor quantities descending. Cold receivers traverse backwards.
    path=[high]
    while path[-1] > low:
        stop = max(low,mol(bar(path[-1],tc)+loss,th))
        if stop >= path[-1]-1.e-10:
            return None
        path.append(stop)
        if len(path)>10000: raise ValueError('too many contacts')
    return path

def thermal(low=L,high=H,tc=TC,th=TH,n=1024):
    # Enthalpy conveyed by donor. Pump work and brine transfer are excluded.
    step=(high-low)/n
    flow_h=sum(enthalpy(low+step*(j+.5),th) for j in range(n))*step
    hot=flow_h-(energy(high,th)-energy(low,th))
    cold=flow_h-(energy(high,tc)-energy(low,tc))
    warm=energy(high,th)-energy(high,tc)
    cool=energy(low,th)-energy(low,tc)
    assert abs(hot+warm-cold-cool)<1.e-8
    return hot,cold,warm,cool

def first():
    print('CO2 at 1 bar cold, 66 bar hot mol/kg',L,H)
    print('charge, hot dry bar, void max for zero net, heel requirement, cold bar')
    for q in [2.42,3.]:
        print(q,bar(L+q,TH),V*1e3*q/(H-L),H-L-q,bar(H-q,TC))
    print('single full cold contact without any desorption')
    a,b=1.,66.
    for _ in range(80):
        p=(a+b)/2
        if (mol(p,TC)+mol(p,TH))>(H+L):
            b=p
        else:
            a=p
    print(p, 'donor remain',mol(p,TH), 'receiver at 145 C',bar(mol(p,TC),TH), 'sales', Q-H+mol(p,TC))
    for loss in (0.,.01,.05,.10,.20,.25):
        path=ladder(loss=loss)
        print('terminal driving bar',loss,'contacts',len(path)-1 if path else None)
        if not loss:
            for j,n in enumerate(path):
                print(j, *(round(v,5) for v in (n,bar(n,TH),bar(n,TC))))
    print('hot in, cold out, warm high, cool low, kJ/kg', thermal())
    print('hot in, cold out, warm high, cool low, GJ/t',tuple(v/Q/M for v in thermal()))
    print('hot makeup only, $/t at 4.37/GJ', thermal()[0]/Q/M*4.61/1.055056)
    print('water carry wet hot', H*Z/(1+Z), 'mol/kg')
    n_sat=.053255*100*V/(R*TC)
    print('ideal saturation mol/kg',n_sat)
    for enhance in (1,1.4,5):
        w=H*Z/(1+Z)-n_sat*enhance
        print('enrichment, water condenses, GJ/t extra',enhance,w,w*47/Q/M)

if __name__=='__main__': first()
