import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd, sys
from pycontrails import Flight
import pycontrails.core.flight as F
class NP:  # emulate patch: np.max -> nanmax inside module
    pass
def mk(a0,a1,gapmin,dt=5,rocd=None,noise=0,seed=0,n=360):
    rng=np.random.default_rng(seed); s=np.arange(n)*dt; s=np.concatenate([s,s[-1]+gapmin*60+s]).astype(float)
    alt=np.where(np.arange(2*n)<n,a0,a1).astype(float)+ (np.round(rng.normal(0,noise,2*n)/25)*25 if noise else 0)
    return Flight(longitude=-60+.0025*s,latitude=np.full(s.size,50.),altitude_ft=alt,time=np.datetime64('2024-01-01','ns')+(s*1e9).astype('timedelta64[ns]')),s[n-1],s[n]
tag=sys.argv[1]
for a0,a1 in((34000,36000),(36000,34000),(34000,34000),(35000,39000),(10000,35000),(35000,5000)):
  for g in(4,6,10,60,180):
    for dt in (5,):
      f,b,a=mk(a0,a1,g,dt,noise=20)
      o=f.clean_and_resample(); t=(o['time']-f['time'][0])/np.timedelta64(1,'s'); q=(t>b+30)&(t<a-30); al=o.altitude_ft[q]
      e=np.abs(o.altitude_ft[~q]-np.where(t[~q]<=b+30,a0,a1)); print(tag,a0,a1,f'gap {g} min: gap alt min/median/max {al.min():.0f}/{np.median(al):.0f}/{al.max():.0f}; max error outside gap {e.max():.0f}')
f,b,a=mk(34000,36000,90,12); o=f.clean_and_resample(); t=(o['time']-f['time'][0])/np.timedelta64(1,'s'); q=(t>b+60)&(t<a-60); print('12 s sampling',np.unique(o.altitude_ft[q].round()))
