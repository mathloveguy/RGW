import pandas as pd, numpy as np
from pycontrails.models.emissions import emissions as em, nvpm
import pathlib
p=pathlib.Path(em.__file__).parent/'static'
g=pd.read_csv(p/'edb-gaseous-v32-engines.csv').set_index('UID No'); n=pd.read_csv(p/'edb-nvpm-v32-engines.csv').set_index('UID No')
print(g['Eng Type'].value_counts(dropna=False).to_dict(), n['Eng Type'].value_counts().to_dict())
print((g['Eng Type'].reindex(n.index)!=n['Eng Type']).sum(),'type mismatches gas/nvpm')
print(n[n['Engine Identification'].str.contains('PW41|PW42|PW40')][['Engine Identification','Combustor Description','Eng Type','B/P Ratio','nvPM EImass_SL C/O (mg/kg)','nvPM EImass C/O (mg/kg)','nvPM EInum_SL C/O (#/kg)']].to_string())
print(g[g['Engine Identification'].str.contains('PW416')][['Engine Identification','Combustor Description','Eng Type','B/P Ratio','SN C/O','SN T/O','SN Max']].to_string())
# ground, independent of T4/T2: SCOPE11 at LTO points with b=BPR and b=0 vs measured SL-corrected
afr=dict(zip(['Idle','App','C/O','T/O'],[106.,83,51,45]))
rows=[]
for u in n.index.intersection(g.index):
    if 'TAPS' in str(g.loc[u,'Combustor Description']): continue
    for m,a in afr.items():
        sn=g.loc[u,f'SN {m}']; ms=n.loc[u,f'nvPM EImass_SL {m} (mg/kg)']
        if not np.isfinite(sn) or not ms>0: continue
        b=g.loc[u,'B/P Ratio']
        f=lambda x: nvpm.mass_ei_scope11(np.array(sn),np.array(a),x)*1e6
        rows.append((g.loc[u,'Eng Type'],m,sn,ms,f(b)/ms,f(0.)/ms,b,g.loc[u,'Engine Identification'],g.loc[u,'Manufacturer']))
d=pd.DataFrame(rows,columns='t m sn meas r_bpr r_0 b eng man'.split())
for lo in(0,3,6):
    print('SN>=',lo); print(d[d.sn>=lo].groupby(['t','m'])[['r_bpr','r_0']].agg(['median','count']).round(2).to_string())
x=d[(d.sn>=3)&(d.t=='TF')&d.m.isin(['C/O','T/O'])]
print(x.groupby('man')[['r_bpr','r_0']].agg(['median','count']).round(2)); print('share closer to 1 (log) with b=0:',(np.abs(np.log(x.r_0))<np.abs(np.log(x.r_bpr))).mean())
x=d[(d.sn>=3)&(d.t=='MTF')&d.m.isin(['C/O','T/O'])]; print(x.groupby('eng')[['r_bpr','r_0','b']].median().round(2).to_string())
print('=====')
y=g[g['Engine Identification'].str.contains('535E|524G|524H|Trent 7|CFM56-5C|V25|ALF|LF507|PW20|RB211-22|524D')]
print(y.groupby(['Eng Type',y['Engine Identification'].str[:9]]).size().to_string())
z=d[(d.sn>=3)&d.m.isin(['C/O','T/O'])]
print(z[z.eng.str.contains('Trent 7|535|524|V25|CF34-10|CF34-8|CFM56-5B|CFM56-7B')].groupby(['t',z.eng.str[:10]])[['r_bpr','r_0','b']].median().round(2).to_string())
w=x=d[(d.sn>=3)&d.m.isin(['C/O','T/O'])]
print('TF max BPR r_0 quantiles',w[w.t=='TF'].r_0.quantile([.05,.25,.5,.75,.95]).round(2).to_dict()); print(w[w.t=='TF'].r_bpr.quantile([.05,.25,.5,.75,.95]).round(2).to_dict())
print('slope log r_bpr vs log(1+b):',np.polyfit(np.log(1+w[w.t=='TF'].b),np.log(w[w.t=='TF'].r_bpr),1))
lb=w[(w.t=='TF')&(w.b<7)]; print('TF b<7',lb[['r_bpr','r_0']].median().round(2).to_dict(),len(lb))
x=d[(d.sn>=3)&d.m.isin(['C/O','T/O'])]; print('POOL',x.groupby('t')[['r_bpr','r_0']].agg(['median','count']).round(2).to_string()); print(x[x.t=='TF'].eng.nunique(), d[d.eng.str.contains('34-10E')].to_string())
print('LOWSN'); q=d[(d.t=='TF')&d.m.isin(['C/O','T/O'])].copy(); q['bin']=pd.cut(q.sn,[-1,.5,1.5,3,6,100]); q['closer0']=np.abs(np.log(q.r_0))<np.abs(np.log(q.r_bpr))
print(q.groupby('bin',observed=True).agg(n=('sn','size'),bpr=('r_bpr','median'),zero=('r_0','median'),closer0=('closer0','mean'),engs=('eng','nunique')).round(2))
print(q[(q.sn>1.5)&(q.sn<=3)][['eng','m','sn','meas','r_bpr','r_0']].round(2).to_string())
