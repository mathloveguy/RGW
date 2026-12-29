"""Offline local association diagnostics using exported results. Units kJ/mol, 298.15 K, 1 bar."""
from math import exp,expm1,log,log1p
import csv
from collect import HERE,save
R=.008314462618
T=298.15
beta=1/(R*T)
E0=2625.49963948
ev=96.4853321233
pW=.8*3169.929339/1e5
pC=.000420*(1-pW)
def load(name):
    with open(HERE/name) as f:return list(csv.DictReader(f))
def ok(x):
    return x['converged']=='1' and x['stable']=='1' and x['water'] in ['none','bound']
def group(x):
    return x['pair'],x['start'].replace('Z','A').replace('J','I'),int(x['wet'])
def minima(raw,bath):
    M={}
    for x in raw:
        if not ok(x) or x['bath']!=bath: continue
        key=group(x)
        if key not in M or (float(x['energy_eV']),x['key'])<(float(M[key]['energy_eV']),M[key]['key']):
            M[key]=x
    return {k:(x['key'],float(x['energy_eV'])*ev,0.) for k,x in M.items()}
def dft(data,method):
    out={}
    for x in data:
        if not ok(x):continue
        name='Eh' if method=='SVP' else 'full_energy'
        if not x[name]:continue
        cp=0.
        if method=='TZVP_CP' and x['wet']=='1':
            if not (x.get('core_correction') and x.get('guest_correction')):continue
            cp=E0*(float(x['core_correction'])+float(x['guest_correction']))
        out[group(x)]=(x['key'],float(x[name])*E0+cp,cp)
    return out
def cycle(v):
    A,X,B,Y,H,C=v
    return dict(carbon_dry=A-B-C,water_B=Y-B-H,water_C=X-A-H,
                carbon_hydrated=X-Y-C,coupling=X+ B-Y-A,total=X-B-H-C)
def quartet(D):
    for (s,f,w) in sorted(D):
        if f not in ['A','I'] or w!=0:continue
        keys=[(s,f,0),(s,f,1),(s,'B',0),(s,'B',1),('reference','water',0),('reference','CO2',0)]
        if all(k in D for k in keys):
            yield s,f,[D[k] for k in keys]
def energies(method,D):
    for pair,channel,rows in quartet(D):
        n,v,c=zip(*rows)
        terms=cycle(v)
        assert abs(terms['carbon_dry']+terms['water_C']-terms['water_B']-terms['carbon_hydrated'])<1e-6
        yield dict(pair=pair,channel=channel,method=method,**terms,CP_empty=c[3],CP_loaded=c[1],
                bare=n[2],hydrated=n[3],carbon=n[0],both=n[1])
def correction(freq,gas,floor):
    # Low-mode floor changes entropy only. Signed imaginary modes are labelled below.
    q=[abs(v)*.011962656564 for v in freq]
    if min(q)<1e-9:raise ValueError('zero internal mode')
    H=sum(z*(.5+1./expm1(beta*z)) for z in q)
    if gas in ('water','CO2'):
        H+=(4 if gas=='water' else 3.5)/beta
        S=(.188835 if gas=='water' else .213785)
    else:
        zeta=[max(z,.011962656564*floor)*beta for z in q]
        S=R*sum(z/expm1(z)-log1p(-exp(-z)) for z in zeta)
    return H,H-T*S
def thermal(D,W,method,level):
    for pair,ch,rows in quartet(D):
        n,v,c=zip(*rows)
        if any((key,level) not in W for key in n):continue
        freq=[W[key,level] for key in n]
        low=min(min(z) for z in freq)
        for floor in (30,60,100,150):
            modes=[correction(w,gas,floor) for w,gas in zip(freq,['','','','','water','CO2'])]
            h=cycle([a+b[0] for a,b in zip(v,modes)])
            g=cycle([a+b[1] for a,b in zip(v,modes)])
            yield dict(pair=pair,channel=ch,method=method,modes=level,entropy_floor=floor,
                  min_cm_inv=low,imaginary=sum(w<0 for f in freq for w in f),
                  **{'H_'+k:z for k,z in h.items()},**{'G_'+k:z for k,z in g.items()})
def populations(table):
    with open(HERE.parent/'sites'/'grafts.csv') as f:
        M={t['pair']:float(t['accessible']) for t in csv.DictReader(f)
           if t['carrier']=='B90' and t['scenario']=='proposal'}
    keys=sorted(set((r['pair'],r['method'],r['modes'],r['entropy_floor']) for r in table))
    for s,m,l,f in keys:
        ro=[r for r in table if (r['pair'],r['method'],r['modes'],r['entropy_floor'])==(s,m,l,f)]
        if len(ro)!=(1 if s[-1]=='T' else 2):continue
        if min(r['min_cm_inv'] for r in ro)<-30:continue
        C=sum(exp(-beta*r['G_carbon_dry']) for r in ro)*pC
        W=exp(-beta*ro[0]['G_water_B'])*pW
        CW=sum(exp(-beta*r['G_total']) for r in ro)*pC*pW
        Z=1+C+W+CW
        N=M[s[-1]]
        row=dict(pair=s,method=m,level=l,entropy_floor=f,sites=N,imaginary=max(r['imaginary'] for r in ro),
            dry=N*C/(1+C),wet=N*(C+CW)/Z,water=N*(W+CW)/Z,water_if_base=W/(1+W),
            water_if_C=CW/(C+CW),apparent_G_C=-log((C+CW)/(1+W)/pC)/beta)
        for target,need,maxw in [(7269,2.511459652,.4799048421),(218,2.361344975,1.616980805)]:
            factor=(need/(N-need))*(1+W)/(C+CW)
            row['extra_C_kJ_'+str(target)]=log(factor)/beta
            row['water_at_C_'+str(target)]=need*row['water_if_C']+(N-need)*row['water_if_base']
        yield row
if __name__=='__main__':
    S=load('search.csv');D=load('levels.csv')
    W={(r['key'],int(r['level'])):list(map(float,r['cm_inv'].split())) for r in load('modes.csv')}
    ro={'GFN2_gas':minima(S,'gas'),'GFN2_toluene':minima(S,'tol')}
    ro.update({m:dft(D,m) for m in ('SVP','TZVP','TZVP_CP')})
    new=load('refined.csv')
    assert all(ok(x) and min(W[x['key'],12])>0 for x in new)
    keys={x['origin'] for x in new}
    chosen=[x for x in D if x['key'] not in keys]+new
    ro['TZVP_min_CP']={k:v for k,v in dft(chosen,'TZVP_CP').items()
                       if k[0]=='reference' or k[0] in {x['pair'] for x in new}}
    save('association.csv',[x for m,d in ro.items() for x in energies(m,d)])
    table=[x for m in ('GFN2_gas','TZVP','TZVP_CP') for l in ([0] if m=='GFN2_gas' else [0,3,12])
           for x in thermal(ro[m],W,m,l)]
    table.extend(thermal(ro['TZVP_min_CP'],W,'TZVP_min_CP',12))
    save('thermal.csv',table)
    save('weights.csv',populations(table))
