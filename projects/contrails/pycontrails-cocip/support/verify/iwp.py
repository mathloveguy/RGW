src=open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "..", "..", "repros", "COCIP-06.py")).read().split("bad = False")[0]; exec(src)
t0,t1=np.datetime64("2022-01-01T10:00"),np.datetime64("2022-01-01T14:00")
from pycontrails.physics import geo
s=time_slice_statistics(t0,t1,GeoVectorDataset(f.dataframe),ct.copy(),humidity_scaling=None)
e=ct.dataframe.query("time==@t1"); A=5.1e14
print("reported mean_contrail_ice_water_path",s["mean_contrail_ice_water_path"],"ice mass from reported/true ratio",s["mean_contrail_ice_water_path"]*geo.domain_surface_area()/(e.iwc*e.plume_mass_per_m*e.segment_length).sum())
