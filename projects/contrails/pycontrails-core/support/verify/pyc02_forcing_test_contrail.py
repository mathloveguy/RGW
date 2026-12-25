"""Second check: effect of GFS bucket averages on CoCiP forcing, own implementation (no patch code used)."""
import warnings; warnings.filterwarnings('ignore')
import numpy as np, xarray as xr, sys
from pycontrails import GeoVectorDataset
from pycontrails.models.cocip import CocipParams
from pycontrails.models.cocip.cocip import calc_radiative_properties
from pycontrails.models.cocip import radiative_forcing as rf
from pycontrails.physics import geo
import dataclasses
P={f.name:getattr(CocipParams(),f.name) for f in dataclasses.fields(CocipParams)}
def rfs(LO,LA,T,rsr,olr,tau,bug=False):
    n=LO.size; tt=np.full(n,T)
    sdr=geo.solar_direct_radiation(LO,LA,tt,threshold_cos_sza=0.01)
    c=dict(time=tt,air_temperature=np.full(n,218.),r_ice_vol=np.full(n,12e-6),tau_contrail=np.full(n,tau),tau_cirrus=np.zeros(n),sdr=sdr,rsr=rsr,olr=olr)
    if bug:
        hw=rf.habit_weights(np.full(n,12.),P['habit_distributions'],P['radius_threshold_um'])
        return rf.shortwave_radiative_forcing(np.full(n,12.),sdr,rsr,sdr/1360.8,c['tau_contrail'],c['tau_cirrus'],hw),None
    v=GeoVectorDataset(longitude=LO,latitude=LA,level=np.full(n,230.),time=tt)
    for k,x in c.items():
        if k!='time': v[k]=x
    calc_radiative_properties(v,P); return v['rf_sw'],v['rf_lw']
for day in ('2026122000','2026062000','2026092200'):
    ds=xr.open_dataset(f'gfsd/{day}.nc').isel(level=0).transpose('time','latitude','longitude')
    lat,lon=ds.latitude.values,ds.longitude.values; LA,LO=[a.ravel() for a in np.meshgrid(lat,lon,indexing='ij')]
    t0=ds.time.values[0]-np.timedelta64(1,'h'); w0=np.cos(np.radians(LA)).clip(0)
    H={}
    for k in('toa_upward_shortwave_flux','toa_upward_longwave_flux'):
        a=ds[k].values.reshape(25,-1).astype(float); h=a.copy()
        for s in range(1,26):
            L=(s-1)%6+1            # hours since reset
            if L>1: h[s-1]=L*a[s-1]-(L-1)*a[s-2]
        H[k]=(a,np.maximum(h,0))
    (sa,sh),(la,lh)=H.values()
    M={'global':w0>0,'NAtl+Eur 30-60N 80W-20E':(LA>=30)&(LA<=60)&(LO>=-80)&(LO<=20),'30-60N':(LA>=30)&(LA<=60)}
    res={k:[] for k in M}; signs={k:[] for k in M}
    for t in range(1,25):
        T=t0+np.timedelta64(t,'h')
        rs=(sa[t-1],0.5*(sh[t-1]+sh[t])); rl=(la[t-1],0.5*(lh[t-1]+lh[t]))   # stamped at t vs midpoint interpolation
        out=[rfs(LO,LA,T,rs[i],rl[i],0.2) for i in(0,1)]
        bg=[rfs(LO,LA,T,rs[i],rl[i],0.2,True)[0] for i in(0,1)]
        for k,m in M.items():
            w=w0*m/ (w0*m).sum(); A=lambda x:(x*w).sum()
            res[k].append([A(out[0][0]),A(out[1][0]),A(out[0][1]),A(out[1][1]),A(bg[0]),A(bg[1]),A(abs(rs[0]-rs[1])),A(abs(rl[0]-rl[1]))])
            signs[k].append(A(np.sign(out[0][0]+out[0][1])!=np.sign(out[1][0]+out[1][1])))
    for k in M:
        r=np.array(res[k]); 
        for nm,s in(('h1-18',slice(0,18)),('h1-24',slice(0,24))):
            q=r[s].mean(0); n0,n1=q[0]+q[2],q[1]+q[3]
            print(day,k,nm,f"SW {q[0]:.2f} vs {q[1]:.2f} ({(q[0]/q[1]-1)*100:+.1f}%) LW {q[2]:.2f} vs {q[3]:.2f} NET {n0:.2f} vs {n1:.2f} ({(n0/n1-1)*100:+.1f}%) sign {np.mean(signs[k][s])*100:.1f}% | auditor-mue SW {q[4]:.2f} vs {q[5]:.2f} | MAE rsr {q[6]:.0f} olr {q[7]:.1f}")
        if 'NAtl' in k:
            print('   by UTC h: ',' '.join(f"{t+1}:{x[0]:.1f}/{x[1]:.1f}|{x[0]+x[2]:.1f}/{x[1]+x[3]:.1f}" for t,x in enumerate(r)))
            print('   12UTC auditor-mue',r[11][4:6])
        if k=='global': print('   MAE rsr h1..6',r[:6,6].round(0),'olr',r[:6,7].round(1))
