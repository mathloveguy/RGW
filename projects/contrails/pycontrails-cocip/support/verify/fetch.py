"""Range-read selected pressure levels from ARCO ERA5 zarr v2 chunks (blosc lz4), thin to 1 deg, save npz."""
import sys, struct, os, numpy as np, urllib.request, numcodecs, datetime as D, time
from numcodecs import blosc
B="https://storage.googleapis.com/gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3/"
OUT=sys.argv[1]
tot=0
def get(u,a=None,b=None):
    global tot
    for k in range(5):
        try:
            r=urllib.request.Request(u,headers={} if a is None else {"Range":f"bytes={a}-{b}"})
            d=urllib.request.urlopen(r,timeout=120).read(); tot+=len(d); return d
        except Exception as e:
            err=e; time.sleep(2**k)
    raise err
LEV=np.array([1,2,3,5,7,10,20,30,50,70,100,125,150,175,200,225,250,300,350,400,450,500,550,600,650,700,750,775,800,825,850,875,900,925,950,975,1000])
i0,i1=list(LEV).index(70),list(LEV).index(350)+1
NP=721*1440
def hours(t): return int((t-D.datetime(1900,1,1)).total_seconds()//3600)
def pl(var,t):
    u=f"{B}{var}/{hours(t)}.0.0.0"
    h=get(u,0,65535)
    ver,verlz,flags,ts,nbytes,bs,cb=struct.unpack("<BBBBiii",h[:16])
    nb=-(-nbytes//bs)
    assert not flags&2 and nbytes==37*NP*4, (flags,nbytes)
    st=np.frombuffer(h[16:16+4*nb],"<i4")
    b0=(i0*NP*4)//bs; b1=-(-(i1*NP*4)//bs)
    lo=st[b0]; hi=(st[b1]-1) if b1<nb else cb-1
    d=get(u,int(lo),int(hi))
    # build a valid standalone buffer holding only blocks b0..b1
    k=b1-b0; last=b1==nb
    nby=(nbytes-b0*bs) if last else k*bs
    ns=(st[b0:b1]-lo+16+4*k).astype("<i4")
    buf=struct.pack("<BBBBiii",ver,verlz,flags,ts,nby,bs,16+4*k+len(d))+ns.tobytes()+d
    raw=np.frombuffer(blosc.decompress(buf),"<f4")
    off=i0*NP-b0*bs//4
    return raw[off:off+(i1-i0)*NP].reshape(i1-i0,721,1440)[:,::4,::4].copy()
def sl(var,t):
    return np.frombuffer(numcodecs.Blosc().decode(get(f"{B}{var}/{hours(t)}.0.0")),"<f4").reshape(721,1440)[::4,::4].copy()
PV=dict(air_temperature="temperature",specific_humidity="specific_humidity",specific_cloud_ice_water_content="specific_cloud_ice_water_content",eastward_wind="u_component_of_wind",northward_wind="v_component_of_wind",lagrangian_tendency_of_air_pressure="vertical_velocity")
for day in sys.argv[2:]:
    d0=D.datetime.fromisoformat(day)
    for h in (0,6,12):
        f=f"{OUT}/pl_{day}_{h:02d}.npz"
        if os.path.exists(f): continue
        t=d0+D.timedelta(hours=h); np.savez(f,level=LEV[i0:i1],**{k:pl(v,t) for k,v in PV.items()}); print(f,tot/1e6,"MB",flush=True)
    f=f"{OUT}/sl_{day}.npz"
    if not os.path.exists(f):
        np.savez(f,**{k:np.stack([sl(v,d0+D.timedelta(hours=h)) for h in range(0,14)]) for k,v in dict(top_net_solar_radiation="top_net_solar_radiation",top_net_thermal_radiation="top_net_thermal_radiation").items()}); print(f,tot/1e6,"MB",flush=True)
