"""Pinned-pair diagnostic for G, including first water. This is not a porous-bed isotherm."""
from report import HERE,save,ev,load as mono,minima
from evaluate import load
from analysis import correction,E0,pC,pW,beta
from pathlib import Path
import sys,json,math,shutil,csv
def export(root):
    dst=HERE/'relaxed'
    dst.mkdir(exist_ok=True)
    raw=[];frequencies=[];levels=[]
    for r in load('selected.csv'):
        if r['pair']!='G' or float(r['gap'])!=5.:continue
        k=r['key']
        for folder in ('axes','tight','retry','focus'):
            f=root/folder/(k+'.json')
            if not f.exists():continue
            x=json.loads(f.read_text())
            raw.append(dict(stage=folder,**{j:x.get(j) for j in ('key','converged','steps','energy_eV','force','minimum')}))
            if x.get('minimum',-1)<=0:continue
            assert x['intact'] and x['bound']
            shutil.copyfile(f.with_suffix('.xyz'),dst/(k+'_xtb.xyz'))
            frequencies.append(dict(carbon=r['carbon'],wet=r['wet'],**x))
            break
        path=root/'pairKS'/(k+'.json')
        if not path.exists():continue
        x=json.loads(path.read_text())
        if x['converged'] and x['intact'] and x['bound']:
            shutil.copyfile(path.with_suffix('.xyz'),dst/(k+'_dft.xyz'))
            point=root/'pairTZ'/(k+'_full.json')
            if point.exists():
                for attr,v in json.loads(point.read_text()).items():x['TZ_'+attr]=v
        levels.append(x)
    assert len(frequencies)==6
    save('refinement.csv',raw);save('modes.csv',frequencies);save('relaxed.csv',levels)
def select():
    """Each row reports free fragment energies consistent with its own basis."""
    ref=[r for r in mono('levels.csv') if r['pair']=='reference']
    g=minima(mono('search.csv'),'gas')
    conf=load('modes.csv')
    label=lambda r:(int(r['carbon']),int(r['wet']))
    xt={label(r):float(r['energy_eV'])*ev for r in conf}
    xt.update({t:g['reference',t,0][1] for t in ['CO2','water']})
    yield 'xtb',xt
    for name,base,gas in [('SVP','energy','Eh'),('TZVP','TZ_energy','full_energy')]:
        states={label(r):float(r[base])*E0 for r in load('relaxed.csv')
                if r.get(base) and r['intact']==r['bound']==r['converged']=='1'}
        states.update({r['start']:E0*float(r[gas]) for r in ref})
        if all((n,0) in states for n in (0,2)):yield name,states
def modes():
    m={(int(r['carbon']),int(r['wet'])):list(map(float,r['cm_inv'].split())) for r in load('modes.csv')}
    m.update({r['key'].split('_')[1]:list(map(float,r['cm_inv'].split())) for r in mono('modes.csv')
              if r['level']=='0' and r['key'].startswith('reference')})
    assert all(min(a)>0 for a in m.values())
    return m
def evaluate(v,floor):
    h=modes()
    raw={k:x+correction(h[k],k if isinstance(k,str) else '',floor)[1] for k,x in v.items()}
    def prop(q):
        return {(n,w):q[n,w]-q[0,0]-n*q['CO2']-w*q['water'] for n in range(3) for w in range(2) if (n,w) in q}
    return prop(v),prop(raw)
def half(G,humidity,multiplicity,N,need):
    states=[k for k in G if humidity or not k[1]]
    # One representative state for each occupancy, explicitly vary the one-carbon weight.
    def uptake(extra):
        u={(n,w):(multiplicity if n==1 else 1.)*pC**n*pW**w*math.exp(beta*(n*extra-G[n,w])) for n,w in states}
        s=sum(u.values())
        return [N*.5*sum(k[i]*v for k,v in u.items())/s for i in (0,1)]
    a,b=-100.,150.
    assert uptake(a)[0]<need<uptake(b)[0]
    for _ in range(70):
        z=(a+b)/2
        if uptake(z)[0]<need:a=z
        else:b=z
    return *uptake(0.),b,uptake(b)[1]
def study():
    with (HERE.parent/'sites'/'grafts.csv').open() as f:
        N,=[float(x['accessible']) for x in csv.DictReader(f) if x['carrier']=='B90' and x['pair']=='G' and x['scenario']=='proposal']
    for key,v in select():
        for floor in [30,60,100,150]:
            e,g=evaluate(v,floor)
            d=dict(method=key,entropy_floor=floor,mean_E=e[2,0]/2,mean_G=g[2,0]/2,
                   pair_G_at_ambient=g[2,0]-2*math.log(pC)/beta)
            if (1,0) in e:
                d.update(E1=e[1,0],E2=e[2,0]-e[1,0],G1=g[1,0],G2=g[2,0]-g[1,0])
            if len(g)==6:
                d.update(water_free=g[0,1],water_first=g[1,1]-g[1,0],water_full=g[2,1]-g[2,0])
            for wet in ([0,1] if len(g)==6 else [0]):
                for mult in ([1,2] if (1,0) in e else [0]):
                    # Zero flags a two-state diagnostic, excluding singly occupied pairs.
                    for t,need in [(218,2.361344975),(7269,2.511459652)]:
                        c,w,delta,wstar=half(g,wet,mult,N,need)
                        yield dict(**d,wet=wet,single_weight=mult,sites=N,target=t,C=c,W=w,
                                   extra_per_C=delta,W_with_extra_C=wstar)
if __name__=='__main__':
    if len(sys.argv)>1:export(Path(sys.argv[1]))
    save('ladder.csv',study())
