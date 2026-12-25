"""COCIP-01 on ERA5: CocipGrid default (loaded met) vs whole-column tau_cirrus vs lazy; one flight level at a time."""
import sys, warnings, time, numpy as np, pandas as pd, xarray as xr
warnings.filterwarnings("ignore")
from pycontrails import MetDataset
from pycontrails.models.cocipgrid import CocipGrid
from pycontrails.models.ps_model import PSGrid
from pycontrails.models.humidity_scaling import ExponentialBoostLatitudeCorrectionHumidityScaling
from pycontrails.physics import units
D,day,frozen=sys.argv[1],sys.argv[2],int(sys.argv[3]); out=sys.argv[4]
lat=np.linspace(90,-90,181); lon=np.arange(360.)
A=dict(provider="ECMWF",dataset="ERA5",product="reanalysis")
if frozen: z=[dict(np.load(f"{D}/pl_{day}_06.npz"))]*2; tt=[0,13]
else: z=[dict(np.load(f"{D}/pl_{day}_{h:02d}.npz")) for h in (0,6,12)]; tt=[0,6,12]
lev=z[0]["level"].astype(float)
def mk():
    ds=xr.Dataset({k:(("time","level","latitude","longitude"),np.stack([q[k] for q in z])) for k in z[0] if k!="level"},
      dict(time=[np.datetime64(day)+np.timedelta64(h,"h") for h in tt],level=lev,latitude=lat,longitude=np.where(lon>=180,lon-360,lon))).sortby("longitude")
    r=np.load(f"{D}/sl_{day}.npz")
    rd=xr.Dataset({k:(("time","level","latitude","longitude"),r[k][:,None],{"units":"J m**-2"}) for k in r},
      dict(time=[np.datetime64(day)+np.timedelta64(h,"h") for h in range(14)],level=[-1.],latitude=lat,longitude=ds_l(lon))).sortby("longitude")
    return MetDataset(ds,attrs=A,wrap_longitude=True),MetDataset(rd,attrs=A,wrap_longitude=True)
def ds_l(l): return np.where(l>=180,l-360,l)
fr=[]
for fl in (310,330,350,370,390,410):
    res={}
    for mode in ("default","full"):
        met,rad=mk()
        if mode=="lazy": met=MetDataset(met.data.chunk(time=1)); 
        g=CocipGrid(met,rad,aircraft_performance=PSGrid(),humidity_scaling=ExponentialBoostLatitudeCorrectionHumidityScaling(),
          dt_integration=np.timedelta64(10,"m"),max_age=np.timedelta64(10,"h"),aircraft_type="B738",show_progress=False,
          verbose_outputs_evolution=True,verbose_outputs_formation=False,
          compute_tau_cirrus_in_model_init=True if mode=="full" else "auto")
        src=MetDataset.from_coords(longitude=np.arange(-180,180,1.),latitude=np.arange(-75,75.1,1.),level=units.ft_to_pl(fl*100.),time=np.datetime64(day+"T01"))
        t0=time.time(); r=g.eval(src).data.isel(level=0,time=0)
        ev=g.contrail
        s=r["ef_per_m"].to_series().rename(mode); res[mode]=s
        n=ev.groupby("index")["tau_cirrus"].mean() if "index" in ev else None
        print(day,fl,mode,"tau in slab dims",dict(g.met.data.sizes),"%.0fs"%(time.time()-t0),float(np.nansum(s)),"mean tau_cirrus in contrails %.4f"%ev["tau_cirrus"].mean(),"rf_net %.3f"%ev["rf_net"].mean(), "frac wp tau>0.1 %.3f"%(ev["tau_cirrus"]>0.1).mean(),flush=True)
    d=pd.DataFrame(res).reset_index(); d["fl"]=fl; d["day"]=day; fr.append(d)
pd.concat(fr).to_parquet(out)
