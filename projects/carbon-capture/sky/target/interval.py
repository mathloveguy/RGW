"""Necessary temperature swing for a uniform occupancy interval at two fixed pressures."""
import math,csv
from pathlib import Path
from math import exp,atanh,log,tanh
R=.008314462618
HERE=Path(__file__).resolve().parent


def test(t,u,hot_p,n,fraction,w):
    cold_p=42.*w
    d=(1./(273.15+t)-1./(273.15+u))/R
    lift=log(hot_p/cold_p)
    required=(lift+4*atanh(fraction)/n)/d
    # Logistic optimum equidistant from half loading on each log axis.
    half=cold_p*exp(-2.*atanh(fraction)/n)
    return dict(air_C=t,release_C=u,air_CO2_Pa=cold_p,vent_CO2_Pa=hot_p,
                n=n,swing_fraction=fraction,H_min_kJ_mol=required,
                half_at_air_Pa=half,binding_GJ_t=required/44.0095,
                fraction_at_85_kJ=max(0.,tanh(n*(85.*d-lift)/4.)))


if __name__=='__main__':
    with (HERE/'intervals.csv').open('w',newline='') as f:
        w=None
        for t in (15,25,35):
            for hot in (95,110,120):
                for p in (3000.,10000.,35000.,101325.):
                    for n in (1,2,4,8):
                        for q in (.5,.75):
                            for r in (1.,.255):
                                row=test(t,hot,p,n,q,r)
                                if w is None:
                                    w=csv.DictWriter(f,fieldnames=list(row),lineterminator='\n')
                                    w.writeheader()
                                w.writerow({k:round(x,7) for k,x in row.items()})
