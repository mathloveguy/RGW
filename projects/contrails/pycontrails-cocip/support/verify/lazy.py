"""COCIP-01 triggers: which ways of opening the same file hit the slab route."""
import runpy,sys,warnings,numpy as np,xarray as xr,os,tempfile; warnings.filterwarnings("ignore")
import importlib.util,pycontrails
src=open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "..", "..", "repros", "COCIP-01.py")).read().split("def run(")[0]
ns={}; exec(src,ns); make,flight,P,Cocip,MetDataset=ns["make"],ns["flight"],ns["P"],ns["Cocip"],ns["MetDataset"]
d=tempfile.mkdtemp(dir="."); print(pycontrails.__version__)
met,rad=make(ci={125:1e-5,150:5e-5},lat0=0); A=dict(provider="ECMWF",dataset="ERA5",product="reanalysis")
met.data.to_netcdf(d+"/m.nc"); met.data.to_zarr(d+"/m.zarr")
opens=dict(open_mfdataset=lambda:xr.open_mfdataset(d+"/m.nc"),open_dataset_nochunks=lambda:xr.open_dataset(d+"/m.nc"),
 open_dataset_chunks=lambda:xr.open_dataset(d+"/m.nc",chunks={}),open_zarr_default=lambda:xr.open_zarr(d+"/m.zarr"),open_zarr_chunksNone=lambda:xr.open_zarr(d+"/m.zarr",chunks=None),mfdataset_then_load=lambda:xr.open_mfdataset(d+"/m.nc").load())
for k,f in opens.items():
    m=MetDataset(f()); m.data.attrs.update(A)
    c=Cocip(m,rad,**P); c.eval(flight(t0="2022-01-01T00:10",lat=10.)); print(f"{k:24s} dask={m.data['air_temperature'].chunks is not None} mean tau_cirrus {c.contrail['tau_cirrus'].mean():.3f}")
# level-set dependence (loaded vs column) and level buffer
for lv in ([200,250,300],[150,175,200,225,250,300,350,400],[100,125,150,175,200,225,250,300,350,400]):
    r=[]
    for init in (True,"auto"):
        m=MetDataset(met.data.sel(level=lv).copy(deep=True)); m.data.attrs.update(A); m.data=m.data.drop_vars("tau_cirrus",errors="ignore")
        c=Cocip(m,rad,compute_tau_cirrus_in_model_init=init,**P); c.eval(flight(t0="2022-01-01T00:10",lat=10.)); r.append(c.contrail['tau_cirrus'].mean())
    print("levels",lv,"init/True %.3f auto-loaded %.3f"%tuple(r))
