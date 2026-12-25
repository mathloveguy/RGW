"""PYC-01: effect on energy forcing with real GFS met and corrected radiation. Released vs unmixed fix (b=0)."""
import warnings; warnings.filterwarnings('ignore')
import numpy as np, xarray as xr, pandas as pd
from datetime import datetime,timedelta
from pycontrails import DiskCacheStore, Flight, Fleet, MetDataset
from pycontrails.datalib.gfs import GFSForecast
from pycontrails.models.cocip import Cocip
from pycontrails.models.ps_model import PSFlight
from pycontrails.models.emissions import nvpm
from pycontrails.models.humidity_scaling import ConstantHumidityScaling
m0,n0=nvpm.mass_ei_scope11,nvpm.number_ei_scope11
def setfix(on):
    nvpm.mass_ei_scope11=(lambda **k:m0(**{**k,'bypass_ratio':0.})) if on else m0
    nvpm.number_ei_scope11=(lambda **k:n0(**{**k,'bypass_ratio':0.})) if on else n0
rows=[]
for d in('2026122000','2026062000','2026092200'):
    t=datetime.strptime(d,'%Y%m%d%H')
    met=GFSForecast((t,t+timedelta(hours=24)),variables=Cocip.met_variables,pressure_levels=[400,350,300,250,200,150],grid=1,forecast_time=t,cachestore=DiskCacheStore(f'gfscache/met{d}')).open_metdataset()
    raw=xr.open_dataset(f'gfsd/{d}.nc').load(); own=raw.copy(deep=True)
    for k in raw.data_vars:
        a=raw[k].transpose('time',...).values.astype(float); h=a.copy()
        for s in range(1,26):
            L=(s-1)%6+1
            if L>1: h[s-1]=L*a[s-1]-(L-1)*a[s-2]
        own[k]=(('time',*[x for x in raw[k].dims if x!='time']),np.maximum(h,0).astype('f4'))
    own=own.assign_coords(time=own.time-np.timedelta64(30,'m')).assign_attrs(provider='NCEP',dataset='GFS',product='forecast')
    for ac,alts in(('B772',[33000,35000,37000]),('B734',[31000,33000,35000]),('A333',[35000,37000,39000]),('B764',[33000,35000,37000]),('E190',[33000,35000,37000])):
        rng=np.random.default_rng(2); fl=[]
        for i in range(500):
            lat=rng.uniform(30,60); lon=rng.uniform(-179,165); n=61; h0=rng.uniform(1,13.5); al=rng.choice(alts)
            L=np.linspace(0,900/111/np.cos(np.radians(lat)),n)[::rng.choice([-1,1])]
            fl.append(Flight(longitude=lon+L if lon+L.max()<179 else lon-L,latitude=np.full(n,lat),altitude_ft=np.full(n,float(al)),time=pd.date_range(np.datetime64(t,'ns')+np.timedelta64(int(h0*3600),'s'),periods=n,freq='1min',unit='ns'),aircraft_type=ac,flight_id=f'{d}{i}'))
        out={}
        for fix in(0,1):
            setfix(fix)
            c=Cocip(met,MetDataset(own.copy(deep=True)),aircraft_performance=PSFlight(),humidity_scaling=ConstantHumidityScaling(rhi_adj=0.95),max_age=np.timedelta64(10,'h'),dt_integration=np.timedelta64(15,'m'))
            o=c.eval(Fleet.from_seq([f.copy() for f in fl])).dataframe
            out[fix]=(o.groupby('flight_id').ef.sum(),o.nvpm_ei_n.mean(),c.contrail.age.mean()/np.timedelta64(1,'h'),(c.contrail.tau_contrail).mean())
        setfix(0)
        e=pd.DataFrame({'rel':out[0][0],'fix':out[1][0]}); e['ac']=ac; e['d']=d; rows.append(e[(e[['rel','fix']]!=0).any(axis=1)])
        print(d,ac,f"EIn {out[0][1]/1e15:.2f}->{out[1][1]/1e15:.2f} ({out[0][1]/out[1][1]:.2f}x) sumEF {e.rel.sum():.3e}->{e.fix.sum():.3e} rel/fix {e.rel.sum()/e.fix.sum():.2f} age {out[0][2]:.2f}/{out[1][2]:.2f} tau {out[0][3]:.3f}/{out[1][3]:.3f}",flush=True)
a=pd.concat(rows)
for ac,g in [*a.groupby('ac'),('all',a)]:
    w=g[(g.fix>0)]; c=g[g.fix<0]
    print(ac,len(g),f"total rel/fix {g.rel.sum()/g.fix.sum():.2f} | warming flights {len(w)}: sum ratio {w.rel.sum()/w.fix.sum():.2f} median {np.median(w.rel/w.fix):.2f}| cooling {len(c)}: ratio {c.rel.sum()/c.fix.sum():.2f} median {np.median(c.rel/c.fix):.2f} | larger magnitude {np.mean(abs(g.rel)>abs(g.fix)):.0%} sign flips {np.mean(np.sign(g.rel)!=np.sign(g.fix)):.1%}")
rng=np.random.default_rng(0); b=[]
F=a.assign(f=a.index).groupby('f')[['rel','fix']].sum()
for _ in range(1000):
    s=F.sample(len(F),replace=True,random_state=int(rng.integers(1<<31))); b.append(s.rel.sum()/s.fix.sum())
print('bootstrap 90% of pooled ratio',np.quantile(b,[.05,.95]).round(2))
