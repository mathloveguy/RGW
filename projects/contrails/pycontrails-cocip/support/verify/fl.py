"""COCIP-01 on ERA5 with Cocip and individual straight flights (one eval per flight), default vs whole column vs patched clone."""
import sys,warnings,numpy as np,pandas as pd; warnings.filterwarnings("ignore")
src=open("exp2.py").read().split("fr=[]")[0]; exec(src)
from pycontrails import Flight
from pycontrails.models.cocip import Cocip
from pycontrails.models.ps_model import PSFlight
from pycontrails.physics import geo
import pycontrails; print(pycontrails.__file__)
rng=np.random.default_rng(1); rows=[]
regs=dict(NAtl=(-50,-15,45,57),Europe=(-5,20,40,55),CONUS=(-115,-80,28,45),TropAsia=(75,130,0,22),TropAtlAm=(-75,-20,-15,15))
fls={}
met0,rad0=mk(); metf,radf=mk()
cd=Cocip(met0,rad0,aircraft_performance=PSFlight(),humidity_scaling=ExponentialBoostLatitudeCorrectionHumidityScaling(),dt_integration=np.timedelta64(10,"m"),max_age=np.timedelta64(8,"h"))
cf=Cocip(metf,radf,aircraft_performance=PSFlight(),humidity_scaling=ExponentialBoostLatitudeCorrectionHumidityScaling(),dt_integration=np.timedelta64(10,"m"),max_age=np.timedelta64(8,"h"),compute_tau_cirrus_in_model_init=True)
for r,(a,b,c,d) in regs.items():
    for i in range(60):
        lo,la,az,fl=rng.uniform(a,b),rng.uniform(c,d),rng.uniform(0,360),rng.choice([330,350,370,390,410])
        n=150; x,y=geo.forward_azimuth(np.full(n,lo),np.full(n,la),np.full(n,az),np.arange(n)*13800.*1.)
        f=lambda:Flight(longitude=x,latitude=y,altitude_ft=np.full(n,fl*100.),time=pd.date_range(day+"T00:30",periods=n,freq="1min"),flight_id=str(i),aircraft_type="B738" if fl<400 else "B77W")
        try: e=[float(np.nansum(m.eval(f())["ef"])) for m in (cd,cf)]
        except Exception as ex: print("err",r,i,ex); continue
        rows.append((r,fl,*e))
t=pd.DataFrame(rows,columns=["reg","fl","dflt","full"]); t=t[t.full!=0]
g=t.groupby("reg"); o=g[["dflt","full"]].sum(); o["n"]=g.size(); o["net%"]=100*(o.dflt/o.full-1); o["|d|%"]=g.apply(lambda q:100*(q.dflt-q.full).abs().sum()/q.full.abs().sum(),include_groups=False); o["n>5%"]=g.apply(lambda q:((q.dflt-q.full).abs()>.05*q.full.abs()).sum(),include_groups=False)
print(o.round(3)); 
