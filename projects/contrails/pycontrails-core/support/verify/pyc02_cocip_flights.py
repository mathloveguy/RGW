"""Real CoCiP on real GFS met (1 deg, 3-hourly) + hourly rad; released rad vs own hourly rad vs patch rad."""
import warnings; warnings.filterwarnings('ignore')
import sys, numpy as np, xarray as xr, pandas as pd
from datetime import datetime,timedelta
from pycontrails import DiskCacheStore, Flight, Fleet, MetDataset
from pycontrails.datalib.gfs import GFSForecast
from pycontrails.datalib.gfs.gfs import _deaverage_radiation
from pycontrails.models.cocip import Cocip
from pycontrails.models.ps_model import PSFlight
from pycontrails.models.humidity_scaling import ConstantHumidityScaling
for d in sys.argv[1:]:
    t=datetime.strptime(d,'%Y%m%d%H')
    met=GFSForecast((t,t+timedelta(hours=24)),variables=Cocip.met_variables,pressure_levels=[400,350,300,250,200,150],grid=1,forecast_time=t,cachestore=DiskCacheStore(f'gfscache/met{d}')).open_metdataset()
    raw=xr.open_dataset(f'gfsd/{d}.nc').load()
    at=dict(provider='NCEP',dataset='GFS',product='forecast')
    own=raw.copy(deep=True)
    for k in raw.data_vars:
        a=raw[k].transpose('time',...).values.astype(float); h=a.copy()
        for s in range(1,26):
            L=(s-1)%6+1
            if L>1: h[s-1]=L*a[s-1]-(L-1)*a[s-2]
        own[k]=(('time',*[x for x in raw[k].dims if x!='time']),np.maximum(h,0).astype('f4'))
    own=own.assign_coords(time=own.time-np.timedelta64(30,'m'))
    pat=_deaverage_radiation(raw,t)
    R={'released':raw,'own':own,'patch':pat}
    rng=np.random.default_rng(1); fl=[]
    for i in range(600):
        lat=rng.uniform(30,60); lon=rng.uniform(-179,165); n=61; h0=rng.uniform(1,13.5); al=rng.choice([33000,35000,37000,39000]); dirn=rng.choice([-1,1])
        L=np.linspace(0,900/111/np.cos(np.radians(lat)),n)[::dirn]
        f=Flight(longitude=lon+L if lon+L.max()<179 else lon-L,latitude=np.full(n,lat),altitude_ft=np.full(n,float(al)),time=pd.date_range(np.datetime64(t,'ns')+np.timedelta64(int(h0*3600),'s'),periods=n,freq='1min',unit='ns'),aircraft_type='B738',flight_id=str(i))
        fl.append(f)
    ef={}
    for k,r in R.items():
        rad=MetDataset(r.copy(deep=True).assign_attrs(at))
        c=Cocip(met,rad,aircraft_performance=PSFlight(),humidity_scaling=ConstantHumidityScaling(rhi_adj=0.95),max_age=np.timedelta64(10,'h'),dt_integration=np.timedelta64(15,'m'))
        o=c.eval(Fleet.from_seq([f.copy() for f in fl])); df=o.dataframe
        ef[k]=df.groupby('flight_id').ef.sum(); 
    e=pd.DataFrame(ef); e=e[(e!=0).any(axis=1)]; c0=c.contrail
    print(d,'contrail flights',len(e),'mean age max h',c0.age.max(),'| total EF', {k:f'{v:.3e}' for k,v in e.sum().items()},f"released/own-1 {e.released.sum()/e.own.sum()-1:+.1%} patch/own-1 {e.patch.sum()/e.own.sum()-1:+.2%}",
      f"| sign differs {np.mean(np.sign(e.released)!=np.sign(e.own)):.1%}, median |rel err| {np.median(abs(e.released/e.own-1)):.0%}, sum|diff|/sum|own| {abs(e.released-e.own).sum()/abs(e.own).sum():.0%}")
    top=set(e.own.nlargest(max(1,len(e)//10)).index); tr=set(e.released.nlargest(max(1,len(e)//10)).index); print('   top-decile overlap',len(top&tr)/len(top))
