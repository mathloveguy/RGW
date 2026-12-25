"""COCIP-03 independent check. (a) direction from an actual short segment; (b) tracer kinematics in linear shear; (c) Cocip's own convention."""
import numpy as np, warnings; warnings.filterwarnings("ignore")
from pycontrails.physics import geo
from pycontrails.models.cocip.wind_shear import wind_shear_normal
for lat in (0.,45.,60.):
  for az in (0.,30.,60.,90.,135.,250.):
    lo,la=geo.forward_azimuth(np.array([-40.]),np.array([lat]),np.array([az]),1000.)
    s,c=geo.segment_angle(np.r_[-40.,lo],np.r_[lat,la])          # what Cocip uses
    a,b=geo.azimuth_to_direction(np.array([az]),np.array([lat]))
    u,v=5e-3,2e-3    # shear per m
    # tracer: two parcels 100 m apart in height, 1 h; offset (m) projected on unit vector left of the axis
    e=np.array([np.sin(np.radians(az)),np.cos(np.radians(az))]); d=np.array([u,v])*100*3600; cross=e[0]*d[1]-e[1]*d[0]
    ex=cross/(100*3600)
    coc=wind_shear_normal(u,0,v,0,c[0],s[0],1.)
    dry=wind_shear_normal(u,0,v,0,a[0],b[0],1.)   # as coded: cos_a, sin_a = f()
    swap=wind_shear_normal(u,0,v,0,b[0],a[0],1.)  # order fixed only
    print(f"lat {lat:.0f} az {az:5.0f}: tracer {ex*1e3:+.3f} Cocip {coc*1e3:+.3f} DryAdvection {dry*1e3:+.3f} order-only fix {swap*1e3:+.3f}")
