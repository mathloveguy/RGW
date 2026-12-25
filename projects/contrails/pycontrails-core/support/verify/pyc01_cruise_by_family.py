"""Cruise nvPM: measured (T4/T2) vs SCOPE11 released vs fixed, per TF engine with both data sets."""
import warnings; warnings.filterwarnings('ignore')
import dataclasses,numpy as np,pandas as pd,csv,pathlib
from pycontrails import Flight
from pycontrails.models.emissions import Emissions, emissions as em
T={r["UID No"]:r["Eng Type"] for r in csv.DictReader((pathlib.Path(em.__file__).parent/"static/edb-gaseous-v32-engines.csv").open())}
E=Emissions(); G=dict(E.edb_engine_gaseous); N=dict(E.edb_engine_nvpm); G0={k:dataclasses.replace(v,bypass_ratio=0.) for k,v in G.items()}
def run(u,nv,g,x):
    E.edb_engine_nvpm=nv; E.edb_engine_gaseous=g
    f=Flight(longitude=np.linspace(0,.4,3),latitude=np.full(3,50.),altitude=np.full(3,10700.),time=np.datetime64("2024-01-01","ns")+np.arange(3)*np.timedelta64(1,"m"),engine_uid=u,n_engine=2,aircraft_type="A320")
    f["air_temperature"]=np.full(3,220.);f["specific_humidity"]=np.full(3,5e-5);f["true_airspeed"]=np.full(3,235.);f["fuel_flow"]=np.full(3,2*x*G[u].ff_100)
    o=E.eval(f); return o['nvpm_ei_m'][0]*1e6,o['nvpm_ei_n'][0]/1e15
R=[]
for x in(.25,.30,.35):
  for u in N:
    g=G.get(u)
    if g is None or T[u]!='TF' or g.data_superseded or not g.has_finite_smoke_numbers or 'TAPS' in str(g.combustor): continue
    a,b,c=run(u,N,G,x),run(u,{},G,x),run(u,{},G0,x); R.append((x,u,g.engine_name,g.manufacturer,g.sn_85,a[0],b[0],c[0],a[1],b[1],c[1]))
d=pd.DataFrame(R,columns='x uid eng man sn85 m m_rel m_fix n n_rel n_fix'.split())
d['rel']=d.n_rel/d.n; d['fix']=d.n_fix/d.n; d['fixbetter']=np.abs(np.log(d.fix))<np.abs(np.log(d.rel))
print(d.groupby('x')[['rel','fix','fixbetter']].agg({'rel':['median'],'fix':['median'],'fixbetter':['mean','size']}).round(2))
y=d[d.x==.30]; print('rms log-error factor rel/fix',np.exp(np.sqrt((np.log(y.rel)**2).mean())).round(2),np.exp(np.sqrt((np.log(y.fix)**2).mean())).round(2))
y=y.assign(fam=y.eng.str.extract(r'^(CF34-8|CF34-10|CF6-80|GE90|CFM56-5|CFM56-7|LEAP|PW1\d|PW4|Trent ?\d+|Trent XWB|GEnx|RR)',expand=False).fillna(y.eng.str[:8]))
print(y.groupby('fam').agg(n=('uid','size'),rel=('rel','median'),fix=('fix','median'),m_rel=('m_rel','median'),m_fix=('m_fix','median'),m=('m','median'),better=('fixbetter','mean')).round(2).to_string())
print(y[y.eng.str.contains('CF6|CF34-10|CFM56-7B26')][['uid','eng','sn85','m','m_rel','m_fix','n','n_rel','n_fix']].round(2).to_string())
