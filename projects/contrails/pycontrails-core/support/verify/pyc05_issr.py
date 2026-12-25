import warnings; warnings.filterwarnings('ignore')
import numpy as np, xarray as xr
from pycontrails import MetDataset
from pycontrails.models.humidity_scaling import HumidityScalingByLevel
from pycontrails.models.issr import ISSR
for nt in(1,3,24):
    sh=(4,4,3,nt); D=('longitude','latitude','level','time')
    m=MetDataset(xr.Dataset({'air_temperature':(D,np.full(sh,220.)),'specific_humidity':(D,np.full(sh,6e-5))},coords=dict(longitude=np.arange(4.),latitude=np.arange(4.),level=[200.,250,300],time=np.datetime64('2024-01-01','ns')+np.arange(nt)*np.timedelta64(1,'h'))))
    try: o=ISSR(met=m,humidity_scaling=HumidityScalingByLevel()).eval(); print(nt,'ran',type(o).__name__, o.data['rhi'].isel(longitude=0,latitude=0).transpose('level','time').values.round(3).tolist() if hasattr(o,'data') and 'rhi' in getattr(o,'data') else '')
    except Exception as e: print(nt,type(e).__name__,str(e)[:80])
