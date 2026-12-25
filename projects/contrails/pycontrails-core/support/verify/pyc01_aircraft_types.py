import pandas as pd, numpy as np
from pycontrails.models.emissions import emissions as em, Emissions
import inspect
m=Emissions(); d=m.default_engines if hasattr(m,'default_engines') else None
print([a for a in dir(m) if 'engine' in a.lower()])
p=em.__file__.rsplit('/',1)[0]+'/static/'
t=pd.read_csv(p+'default-engine-uids-v32.csv'); print(t.head(3), len(t))
g=pd.read_csv(p+'edb-gaseous-v32-engines.csv').set_index('UID No'); n=set(pd.read_csv(p+'edb-nvpm-v32-engines.csv')['UID No'])
def cls(u):
    if u in n: return 'nvpm'
    if u not in g.index: return 'no edb'
    r=g.loc[u]; ok=np.isfinite(r[['SN Idle','SN App','SN C/O','SN T/O']].astype(float)).all()
    return ('scope11-' if ok else 'const-')+r['Eng Type']
uc=[c for c in t.columns if 'uid' in c.lower()][0]
t['cls']=t[uc].map(cls); print(t.cls.value_counts())
a=t[t.cls=='scope11-TF'].join(g[['Engine Identification','Combustor Description','B/P Ratio','SN C/O','SN T/O','SN App','SN Idle']],on=uc)
print(a.to_string())
