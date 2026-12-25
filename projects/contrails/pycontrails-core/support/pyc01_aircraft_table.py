"""PYC-01: cruise soot indices for the 41 affected default aircraft types, released vs patched method.

Run on the unpatched commit. The patched method is emulated by a zero bypass ratio for TF engines.
"""
import warnings; warnings.filterwarnings("ignore")
import csv,pathlib,numpy as np,dataclasses
from pycontrails import Flight
from pycontrails.models.emissions import Emissions, emissions as em
P=pathlib.Path(em.__file__).parent/"static"/"edb-gaseous-v32-engines.csv"
T={r["UID No"]:r["Eng Type"] for r in csv.DictReader(P.open())}
E=Emissions(); d=E.default_engines
def run(u):
    n=3; f=Flight(longitude=np.linspace(0,.4,n),latitude=np.full(n,50.),altitude=np.full(n,10700.),time=np.datetime64("2024-01-01","ns")+np.arange(n)*np.timedelta64(1,"m"),engine_uid=u,n_engine=2,aircraft_type="A320")
    f["air_temperature"]=np.full(n,220.);f["specific_humidity"]=np.full(n,5e-5);f["true_airspeed"]=np.full(n,235.);f["fuel_flow"]=np.full(n,.6*G0[u].ff_100)
    o=E.eval(f); return o["nvpm_ei_m"][0]*1e6,o["nvpm_ei_n"][0]/1e15
G0=dict(E.edb_engine_gaseous); L=[]
G1={k:(dataclasses.replace(v,bypass_ratio=0.) if T[k]=="TF" else v) for k,v in G0.items()}
for t,row in d.iterrows():
    u=E.get_latest_engine_uid(row.engine_uid)
    if u is None or u in E.edb_engine_nvpm or not G0[u].has_finite_smoke_numbers or T[u]!="TF": continue
    E.edb_engine_gaseous=G0; a=run(u); E.edb_engine_gaseous=G1; b=run(u); L.append((a[0]/b[0],a[1]/b[1])); print(t,row.engine_name,u,"m %.0f->%.0f n %.2f->%.2f  ratio %.1f %.2f"%(a[0],b[0],a[1],b[1],a[0]/b[0],a[1]/b[1]))
print(len(L),np.median(L,0),np.min(L,0),np.max(L,0))
