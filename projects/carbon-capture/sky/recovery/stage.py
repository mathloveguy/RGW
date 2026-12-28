"""Real-fluid compressor segments with generous temperature bins for direct recuperation.
The objective is a lower bound for a fixed path under the stated set of heat transfers.
"""
from pathlib import Path
import math,csv
import CoolProp as cp
import numpy as np
HERE=Path(__file__).resolve().parent
ATM,FINAL,T0=101325.,15e6,298.15
def points():
    p=[ATM*math.exp(j*math.log(FINAL/ATM)/48) for j in range(49)]
    # Include liquid paths and condensation just either side of saturation.
    eos=cp.AbstractState('HEOS','CarbonDioxide')
    eos.update(cp.QT_INPUTS,0,T0)
    p.extend([eos.p()*.998,eos.p()*1.002])
    return sorted(p)
def table():
    p=points()
    eos=cp.AbstractState('HEOS','CarbonDioxide')
    state=[]
    for z in p:
        eos.update(cp.PT_INPUTS,z,T0)
        state.append((eos.hmass(),eos.smass()))
    # Integrate in enthalpy, retaining isothermal condensation inside a bin.
    # At fixed pressure a stable fluid has nondecreasing T(h).
    for j in range(1,len(p)):
        hc,sc=state[j]
        for i in range(j):
            h,s=state[i]
            eos.update(cp.PSmass_INPUTS,p[j],s)
            hd=h+(eos.hmass()-h)/.8
            assert hd>=hc and hd>h
            eos.update(cp.HmassP_INPUTS,hd,p[j])
            td=eos.T()
            # A hot-endpoint upper sum in temperature. All enthalpy between
            # the endpoints of a bin is credited at the hotter temperature.
            current=hc;bands={}
            for T in np.arange(T0+2.,td,2.):
                eos.update(cp.PT_INPUTS,p[j],T)
                after=eos.hmass()
                assert after>=current-1.e-5
                bands[math.ceil(T-273.15-1.e-9)]=(after-current)/3600
                current=after
            end=math.ceil(td-273.15)
            bands[end]=bands.get(end,0)+(hd-current)/3600
            assert min(bands.values())>=-1.e-8
            assert abs(sum(bands.values())-(hd-hc)/3600)<1.e-6
            # Above 131 C no higher price is possible with a 3 K approach.
            merged={}
            for k,v in bands.items():merged[min(k,131)]=merged.get(min(k,131),0)+v
            yield dict(i=i,j=j,inlet=p[i],outlet=p[j],T_C=td-273.15,
                power=(hd-h)/(.95*3600),rejection=(hd-hc)/3600,
                **{'C'+str(k):v for k,v in merged.items()})
if __name__=='__main__':
    r=list(table())
    with (HERE/'stages.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for d in r for k in d)),lineterminator='\n')
        w.writeheader()
        for d in r:w.writerow({k:format(v,'.12g') for k,v in d.items()})
    print(cp.__version__,len(r))
