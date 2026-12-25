"""PYC-02: download GFS TOA fluxes, hours 1-19 (33 MB). Usage: python pyc02_download.py OUTPUT_DIR"""
import urllib.request,sys,os
B="https://noaa-gfs-bdp-pds.s3.amazonaws.com/gfs.20261220/00/atmos/gfs.t00z.pgrb2.0p25.f%03d"
D=sys.argv[1]
def g(u,r=None):
    q=urllib.request.Request(u,headers={"Range":r} if r else {}); return urllib.request.urlopen(q,timeout=60).read()
tot=0
for s in range(1,20):
    L=[l.split(":") for l in g(B%s+".idx").decode().splitlines()]
    for i,l in enumerate(L):
        if l[3] in("USWRF","ULWRF") and l[4]=="top of atmosphere":
            b=g(B%s,"bytes=%s-%d"%(l[1],int(L[i+1][1])-1)); tot+=len(b); open(f"{D}/{l[3]}_{s:03d}.grib2","wb").write(b)
            print(s,l[3],l[5])
print(tot)
