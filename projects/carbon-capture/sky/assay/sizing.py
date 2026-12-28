"""Necessary supply and measurement budgets, not an instrument specification."""
from pathlib import Path
from math import log
import csv,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'amine'))
from vapor import psat
R=8.314462618
T=298.15
water=.8*psat(T)
wet=100*1000/(R*T) # mmol per actual L
dry=(100-water)*1000/(R*T)
carbon=dry*420.e-6
def data():
    with (HERE.parent/'materials/joint.csv').open() as f:
        for d in csv.DictReader(f):
            if d['high']=='6':yield d
def results():
    for r in data():
        i=int(r['recipe']);C=float(r['CO2']);W=float(r['H2O'])
        t=float(r['uptake_half_min']);k=log(2)/t
        m=.050
        for drop in (.05,.10,.20):
            f=k*C*m/(carbon*drop)
            a=5*t;total=f*a
            signal=(1-2**(-5))*C*m/(dry*total)*1e6
            wsignal=W*m/(wet*total)*1e6
            assert abs(signal-420*drop*(1-2**(-5))/(5*log(2)))<1e-9
            yield dict(arm=i,drop=drop,inlet_mmol_L=carbon,water_mmol_L=wet-dry,
              t_half=t,minimum_half_min_10g=C*5/(7.56*carbon),flow_L_min_50mg=f,
              minimum_sample_time_min=a,litres=total,CO2_signal_dry_ppm=signal,
              water_signal_wet_ppm_max=wsignal,H2O_error_10pct_ppm=wsignal*.1,
              CO2_mg_eq=m*C*44.0095,water_mg_eq=m*W*18.01528,
              CO2_relative_error_for_water10=.1*W*18.01528/(C*44.0095),
              water_swing10_ug=m*W*18.01528*100,
              ratio_required=C/W)
if __name__=='__main__':
    a=list(results())
    with (HERE/'limits.csv').open('w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=list(a[0]),lineterminator='\n');wr.writeheader()
        for x in a:wr.writerow({k:format(v,'.9g') if type(v)==float else v for k,v in x.items()})
