import pandas as pd,numpy as np,glob
for f in sorted(glob.glob("f_*.pq")):
    d=pd.read_parquet(f).fillna(0); w=np.cos(np.radians(d.latitude)); d["D"]=d.default*w; d["F"]=d.full*w
    d["band"]=pd.cut(d.latitude,[-76,-60,-30,-20,20,30,60,76]).astype(str)
    d["reg"]=np.where(d.latitude.between(40,60)&d.longitude.between(-60,-10),"NAtl",np.where(d.latitude.between(35,60)&d.longitude.between(-10,30),"Eur",np.where(d.latitude.between(25,50)&d.longitude.between(-125,-65),"CONUS",np.where(d.latitude.between(-10,35)&d.longitude.between(65,145),"S+SE Asia","other"))))
    c=d[(d.full!=0)|(d.default!=0)]
    def t(g): 
        return pd.Series(dict(n=len(g),netF=g.F.sum()/1e9,dnet_pct=100*(g.D.sum()/g.F.sum()-1),d_over_abs=100*(g.D-g.F).sum()/g.F.abs().sum(),absdiff_pct=100*(g.D-g.F).abs().sum()/g.F.abs().sum(),frac_gt5=(abs(g.D-g.F)>.05*abs(g.F)).mean()))
    print(f);print("total",t(c).round(3).to_dict())
    print(c.groupby("fl").apply(t,include_groups=False).round(3));print(c.groupby("band").apply(t,include_groups=False).round(3));print(c.groupby("reg").apply(t,include_groups=False).round(3))
    e=c[c.latitude.abs()<=20]; print("tropics by FL");print(e.groupby("fl").apply(t,include_groups=False).round(3))
