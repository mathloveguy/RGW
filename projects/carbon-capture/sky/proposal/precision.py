"""Reverse the decision rule to obtain procurement thresholds, no equipment I/O."""
from pathlib import Path
import csv
D=Path(__file__).resolve().parent
USD_J=30/3.6e9
DENSE=61.99102695*.030/.70
def screen():
    with (D.parent/'choice/prediction.csv').open() as f:
        a={(r['arm'],float(r['k'])):{k:float(v) for k,v in r.items() if k!='arm'} for r in csv.DictReader(f)}
    for k in (.003,.01):
        o,h=a['O',k],a['H',k]
        g,hg=o['gas_g']*1e-6,h['gas_g']*1e-6
        fo,fh=g/o['recovery'],hg/h['recovery']
        # Recovery budget if feed already includes a relative error f.
        f=.002
        for x in (0,.001,.003,.005):
            # x is an aggregate relative allowance on credit, not on a single sensor.
            def slope(g):return USD_J/g
            u=(o['as_resistance']-DENSE)/(1+x)-(h['as_resistance']-DENSE)/(1-x)
            per=slope(g)/(1+x)+slope(hg)/(1-x)
            # One extra H load, only after allowing ±10 J per arm.
            free=(u-1.-10.*per)*(1-x)/slope(hg)
            yield dict(k=k,credit_error=x,feed_error=f,lower_recovery=min(o['recovery'],h['recovery'])*(1-x)/(1+f),
                max_loss_O_mg=(g-.745*fo*(1+f))*1e9,max_loss_H_mg=(hg-.745*fh*(1+f))*1e9,
                zero_energy_error=u,both_meter_allowance_J=(u-1)/per,saving_at_10J=u-10*per,
                extra_H_J=free,extra_H_mW_1800=free/1.8,extra_H_mW_cycle=free*1000/(2700+h['air_h']*3600))
if __name__=='__main__':
    a=list(screen())
    with (D/'precision.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(a[0]),lineterminator='\n')
        w.writeheader()
        for r in a:w.writerow({k:format(v,'.9g') for k,v in r.items()})
