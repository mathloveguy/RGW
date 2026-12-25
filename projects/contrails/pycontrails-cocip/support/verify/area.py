import sys,warnings,numpy as np; warnings.filterwarnings("ignore")
import xarray as xr
from pycontrails import MetDataset
from pycontrails.core.coordinates import slice_domain
from pycontrails.models.tau_cirrus import tau_cirrus
from pycontrails.physics import thermo,units
from pycontrails.models import sac
from pycontrails.utils import *
from pycontrails.physics import thermo
from pycontrails.datalib.ecmwf.model_levels import model_level_pressure
print("ML66 hPa",float(model_level_pressure(xr.DataArray([101325.],dims="x",name="sp"),[66,93]).squeeze().values[0]),flush=True) if 1 else 0
lat=np.linspace(90,-90,181)
for f,t in (("pl_2019-01-15_12","2019-01-15T12"),("pl_2019-07-15_06","2019-07-15T06")):
    z=np.load(sys.argv[1]+f"/{f}.npz"); L=z["level"].astype(float)
    ds=xr.Dataset({k:(("level","latitude","longitude","time"),z[k][...,None]) for k in ("air_temperature","specific_cloud_ice_water_content","specific_humidity")},dict(level=L,latitude=lat,longitude=np.arange(360.)-180,time=[np.datetime64(t)]))
    m=MetDataset(ds); F=tau_cirrus(m)
    for fl in (330,350,370,390,410):
        p=units.ft_to_pl(fl*100.); C=tau_cirrus(MetDataset(m.data.isel(level=slice_domain(m.data.level.values,np.array([p]),(40.,40.)))))
        g=lambda a:a.interp(level=p).isel(time=0).sel(latitude=slice(-20,20)); d=g(F)-g(C); T=g(m.data.air_temperature); q=g(m.data.specific_humidity)
        G=sac.slope_mixing_line(q.values,p*100,.33,1.25,43.2e6); Tc=sac.T_critical_sac(sac.T_sat_liquid(G),thermo.rh(q.values,T.values,p*100),G)
        ok=(T.values<Tc)&(thermo.rhi(q.values,T.values,p*100)>1); w=np.cos(np.radians(d.latitude.values))[:,None] if d.dims[0]=="latitude" else np.cos(np.radians(d.latitude.values))[None]
        w=np.broadcast_to(w,d.shape); B=d.values>.1
        print(t,"FL",fl,"tropical area losing >0.1: %.1f%%; persistent-contrail area %.1f%%; both %.2f%%; median T %.0f K"%(100*(w*B).sum()/w.sum(),100*(w*ok).sum()/w.sum(),100*(w*ok*B).sum()/w.sum(),np.median(T)))
