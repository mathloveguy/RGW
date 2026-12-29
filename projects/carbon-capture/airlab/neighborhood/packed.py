"""Two tether fragments. Test a local source of cooperative stabilization."""
import sys,json,time
from pathlib import Path
import numpy as np
from functools import lru_cache
from ase.constraints import FixAtoms
from ase.io import write
from scipy.spatial.transform import Rotation
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'molecular'))
from geometry import seed,structures,hydrate,relax
@lru_cache(maxsize=18)
def starts(pair,kind):
    return list(structures(pair,kind,10))
def pose(pair,ab,i,d):
    # Odd seeds start charged. A mixed pair is also initialized at seeds 4 and 5.
    motif=''.join(({'A':'Z','I':'J','B':'B'}[k] if
                   ((i%2==1) if i<4 else j==i-4) else k) for j,k in enumerate(ab))
    a,b=[starts(pair,k)[(i*3+j*5)%10].copy() for j,k in enumerate(motif)]
    name=f'{pair}_{ab}_{i}_{d}'
    rng=np.random.default_rng(seed(name))
    n=432
    x=(a.positions-a.positions[0])@Rotation.random(n,random_state=rng).as_matrix()
    y=(b.positions-b.positions[0])@Rotation.random(n,random_state=rng).as_matrix()+[d,0.,0.]
    z=np.linalg.norm(x[:,:,None,:]-y[:,None,:,:],axis=3)
    def radius(at):
        return np.array([dict(H=.93,C=1.62,O=1.35,N=1.37)[j.symbol] for j in at])
    sep=radius(a)[:,None]+radius(b)[None,:]
    a0=(a.numbers[:,None]==1);b0=(b.numbers[None,:]==1)
    a1=(a.numbers[:,None]>=7);b1=(b.numbers[None,:]>=7)
    sep=np.where((a0&b1)|(b0&a1),1.66,sep)
    clash=np.sum(np.maximum(0,sep-z)**2,axis=(1,2))
    near=np.sum((a1&b1)*np.exp(-((z-2.89)/.7)**2),axis=(1,2))
    l=int(np.argmin(95*clash-near)) if i!=2 else int(np.argmin(clash))
    a.positions=x[l]; b.positions=y[l]
    return motif,a+b,len(a)
def check(current,before,nc,wet):
    Z=current.numbers
    heavy=np.where(Z!=1)[0]
    H=np.where(Z==1)[0]
    O=np.where(Z==8)[0]
    N=np.where(Z==7)[0]
    def edges(s):
        d=s.get_all_distances()[np.ix_(heavy,heavy)]
        return (d<1.85)
    stable=np.array_equal(edges(current),edges(before))
    r=current.get_all_distances()
    a=heavy[r[np.ix_(H,heavy)].argmin(axis=1)]
    if max(r[H,a])>1.32:stable=False
    no=int(sum(np.sum(a==j) for j in O[:2*nc]))
    bound=1
    if wet:
        bound=int(min(r[O[-1],np.r_[N,O[:-1]]])<=3.65 and np.sum(a==O[-1])==2)
    return dict(intact=int(stable),bound=bound,ion_count=nc-no,
                hydrogen='-'.join(str(int(np.sum(a==k))) for k in np.r_[N,O]))
def scan(out,pair,ab,i,d):
    stem=f'{pair}_{ab}_{i}_{d}'
    motif,b,n=pose(pair,ab,i,d)
    for wet in (0,1):
        key=stem+'_'+str(wet)
        dst=out/(key+'.json')
        if dst.exists(): continue
        t=time.time()
        s=b.copy() if wet==0 else hydrate(b,(i*3+1),key)
        s.set_constraint(FixAtoms(indices=[0,n]))
        old=s.copy()
        z=dict(key=key,pair=pair,positions=ab,start=motif,carbon=2-ab.count('B'),seed=i,
               gap=d,wet=wet,right=n)
        try:
            z.update(relax(s,'gas'))
            z.update(check(s,old,z['carbon'],wet))
            write(out/(key+'.xyz'),s,format='xyz')
        except Exception as e:
            z.update(converged=0,error=str(e)[:100])
        z['elapsed']=round(time.time()-t,2)
        dst.write_text(json.dumps(z))
        print(key,z['converged'],z.get('intact'),z.get('bound'),z['elapsed'],flush=True)
if __name__=='__main__':
    folder=Path(sys.argv[1]);folder.mkdir(exist_ok=True,parents=True)
    for d in [7.5,5.,10.]:
        for i in range(6):
            for s in sys.argv[2:]:
                for ab in ['BB','BA','BI','AA','AI','II']:
                    scan(folder,s,ab,i,d)
