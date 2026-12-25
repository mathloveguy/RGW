# end-to-end through GFSForecast itself (real download path), unpatched processing
import warnings; warnings.filterwarnings('ignore')
import sys; from datetime import datetime,timedelta
from pycontrails import DiskCacheStore
from pycontrails.datalib.gfs import GFSForecast
for d in sys.argv[1:]:
    t=datetime.strptime(d,'%Y%m%d%H')
    g=GFSForecast((t+timedelta(hours=1),t+timedelta(hours=25)),variables=['toa_upward_shortwave_flux','toa_upward_longwave_flux'],forecast_time=t,cachestore=DiskCacheStore(f'gfscache/{d}'))
    m=g.open_metdataset(); x=m.data.isel(latitude=slice(None,None,6),longitude=slice(None,None,6)).load()
    x.to_netcdf(f'gfsd/{d}.nc'); print(d,x.sizes,m.provider_attr,dict(x['time'].attrs),x['toa_upward_shortwave_flux'].attrs)
