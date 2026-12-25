"""PYC-01: CoCiP in a synthetic humid layer. Run once unpatched and once with PYC-01.patch, then compare."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, xarray as xr, pandas as pd
from pycontrails import Flight, MetDataset
from pycontrails.models.cocip import Cocip
from pycontrails.models.ps_model import PSFlight
from pycontrails.physics import thermo, units
lon=np.arange(-30.,31,2);lat=np.arange(40.,61,2);lev=np.array([150.,175,200,225,250,275,300,350,400]);t=pd.date_range("2024-03-20","2024-03-21",freq="1h",unit="ns")
def run(ac,hour,rhi):
    T=np.interp(lev,[150,200,250,300,400],[215,216,219,228,243]); sh=(len(lon),len(lat),len(lev),len(t))
    b=lambda v:np.broadcast_to(np.asarray(v,"f4").reshape(1,1,-1,1),sh).astype("f4")
    q=np.where((lev>=210)&(lev<=260),rhi,0.8)*thermo.e_sat_ice(T)*0.622/(lev*100)
    u=5+ (lev-225)*0.12
    dv={"air_temperature":b(T),"specific_humidity":b(q),"eastward_wind":b(u),"northward_wind":b(u*0+(lev-225)*.05),"lagrangian_tendency_of_air_pressure":b(lev*0),"specific_cloud_ice_water_content":b(lev*0)}
    met=MetDataset(xr.Dataset({k:(("longitude","latitude","level","time"),v) for k,v in dv.items()},coords=dict(longitude=lon,latitude=lat,level=lev,time=t)),provider="ECMWF",dataset="ERA5",product="reanalysis")
    from pycontrails.physics import geo
    s2=(len(lon),len(lat),1,len(t)); LO,LA,TT=np.meshgrid(lon,lat,t.values-np.timedelta64(30,"m"),indexing="ij")
    sdr=geo.solar_direct_radiation(LO.ravel(),LA.ravel(),TT.ravel(),threshold_cos_sza=0.01).reshape(s2)
    rad=MetDataset(xr.Dataset({"top_net_solar_radiation":(("longitude","latitude","level","time"),.7*sdr*3600),"top_net_thermal_radiation":(("longitude","latitude","level","time"),np.full(s2,-240.*3600))},coords=dict(longitude=lon,latitude=lat,level=[-1],time=t)),provider="ECMWF",dataset="ERA5",product="reanalysis")
    for k in rad.data: rad.data[k].attrs["units"]="J m**-2"
    n=61; fl=Flight(longitude=np.linspace(-12,0,n),latitude=np.full(n,50.),altitude=np.full(n,units.pl_to_m(232.)),time=pd.date_range("2024-03-20",periods=n,freq="1min",unit="ns")+pd.Timedelta(hour,"h"),aircraft_type=ac,flight_id=ac)
    c=Cocip(met,rad,humidity_scaling=None,aircraft_performance=PSFlight(),max_age=np.timedelta64(10,"h"),dt_integration=np.timedelta64(10,"m"),interpolation_q_method=None)
    o=c.eval(fl); d=c.contrail
    return np.nanmean(o["nvpm_ei_n"])/1e15,np.nansum(o["ef"]),0 if d is None else d.age.max()/np.timedelta64(1,"h"), 0 if d is None else d.tau_contrail.mean()
for ac in ("B734","B772","A333","B764"):
    for rhi in (1.05,1.15,1.3):
        for h in (0,9): r=run(ac,h,rhi); print(ac,rhi,h,"EI %.2f EF %.3e age %.1f tau %.3f"%r)
