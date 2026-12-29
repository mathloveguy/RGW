"""Generate capped diamine hypotheses, fully relax them, and retain the actual proton topology."""
from pathlib import Path
from itertools import combinations
import hashlib,math,os,sys,json,csv,time
import numpy as np
from ase import Atoms
from ase.optimize import BFGS
from ase.io import write
from rdkit import Chem
from rdkit.Chem import AllChem
from tblite.ase import TBLite

def graph(s):
    name=s[-1]
    mid={'E':'CC','P':'CCC','G':'CC(C)(C)C','T':'CCC'}[name]
    cap='c1ccccc1C' if s.startswith('B') else 'C'
    tertiary=name=='T'
    a=cap+('N(C)' if tertiary else 'N')+mid
    b=cap+('[NH+](C)' if tertiary else '[NH2+]')+mid
    d={'B':a+'N','A':a+'NC(=O)O','Z':b+'NC(=O)[O-]'}
    if not tertiary:
        d.update(I=cap+'N(C(=O)O)'+mid+'N',J=cap+'N(C(=O)[O-])'+mid+'[NH3+]')
    return d
def seed(s):
    return int(hashlib.sha256(s.encode()).hexdigest()[:7],16)
def structures(s,state,limit):
    smiles=graph(s)[state]
    mol=Chem.AddHs(Chem.MolFromSmiles(smiles))
    opts=AllChem.ETKDGv3()
    opts.randomSeed=seed(s+state)
    opts.numThreads=1
    ids=AllChem.EmbedMultipleConfs(mol,numConfs=32,params=opts)
    result=AllChem.MMFFOptimizeMoleculeConfs(mol,numThreads=1,maxIters=600)
    idx=sorted(ids,key=lambda i:(result[i][0],result[i][1]))
    syms=[a.GetSymbol() for a in mol.GetAtoms()]
    assert idx and result[idx[0]][0]>=0
    heavy=[i for i,q in enumerate(syms) if q!='H']
    rows=[]
    # Prefer independent internal distances, then fill remaining starts by energy.
    for gap in (.15,-1.):
        for i in idx:
            xyz=mol.GetConformer(i).GetPositions().copy()
            r=np.array([np.linalg.norm(xyz[i]-xyz[j]) for i,j in combinations(heavy,2)])
            if any(k==i or np.max(abs(q-r))<=gap for k,q,_ in rows):continue
            rows.append((i,r,xyz))
            if len(rows)>=limit:break
        if len(rows)>=limit:break
    for k,(_,__,xyz) in enumerate(rows):
        yield Atoms(syms,positions=xyz)
def unit(r):
    return r/np.linalg.norm(r)
def hydrate(at,start,tag):
    rng=np.random.default_rng(seed(tag))
    centers=[i for i,a in enumerate(at) if a.symbol in ('O','N')]
    # Interleave the two N atoms and the carbon dioxide oxygens.
    centers=sorted(centers,key=lambda i: at[i].symbol)
    a=centers[start%len(centers)]
    xyz=at.positions
    candidates=[]
    for _ in range(144):
        v=unit(rng.normal(size=3))
        n=unit(np.cross(v,rng.normal(size=3)))
        o=xyz[a]+2.88*v
        theta=math.radians(104.5)
        if start%2:
            h1=o-.962*v
            h2=o+.962*(-math.cos(theta)*v+math.sin(theta)*n)
        else:
            h1=o+.962*(math.cos(theta/2)*v+math.sin(theta/2)*n)
            h2=o+.962*(math.cos(theta/2)*v-math.sin(theta/2)*n)
        X=np.array([o,h1,h2])
        rr=np.linalg.norm(X[:,None]-xyz[None],axis=-1)
        sep=np.array([[1.65 if q.symbol=='H' else 2.45 for q in at],
                      *[[1.35 if q.symbol=='H' else 1.65 for q in at]]*2])
        score=np.sum(np.maximum(0,sep-rr)**2)*100-np.sum((2.8/np.maximum(rr[0,centers],1.7))**6)-.6*np.sum((1.75/np.maximum(rr[1:,centers],1.25))**6)
        candidates.append((score,X))
    return at+Atoms('OH2',positions=min(candidates,key=lambda it:it[0])[1])
def describe(at,wet,initial):
    syms=np.array(at.get_chemical_symbols())
    D=at.get_all_distances()
    H=np.where(syms=='H')[0]
    heavy=np.where(syms!='H')[0]
    N=np.where(syms=='N')[0]
    O=np.where(syms=='O')[0]
    co=O[:-1] if wet else O
    def edges(r):
        return {(i,j) for i,j in combinations(heavy,2) if r[i,j]<1.85}
    intact=edges(D)==edges(initial.get_all_distances())
    attached=heavy[D[np.ix_(H,heavy)].argmin(1)]
    h=[int(np.sum(attached==i)) for i in [*N,*O]]
    if np.max(D[H,attached])>1.32:intact=False
    hn=sum(h[2:2+len(co)])
    nearest=0.
    water='none'
    if wet:
        nearest=float(min(D[O[-1],np.r_[N,co]]))
        water='separate' if nearest>3.65 else ('bound' if h[-1]==2 else 'transfer')
    mode='base' if len(co)==0 else {0:'ion',1:'acid'}.get(hn,'other')
    return dict(stable=int(intact),form=mode,water=water,water_sep=nearest,N_sep=float(D[N[0],N[1]]),H_counts='-'.join(map(str,h)))
def relax(at,bath):
    at.calc=TBLite(method='GFN2-xTB',verbosity=0,accuracy=.35,max_iterations=360,
                   solvation=('alpb','toluene') if bath=='tol' else None)
    opt=BFGS(at,logfile=None,maxstep=.16)
    ok=opt.run(fmax=.025,steps=240)
    return dict(converged=int(ok),steps=opt.nsteps,energy_eV=at.get_potential_energy(),
                fmax=float(np.linalg.norm(at.get_forces(),axis=1).max()))
def evaluate(task):
    folder,s,state,bath,n=task
    if s=='reference':
        init=[Atoms('OCO',positions=[[-1.16,0,0],[0,0,0],[1.16,0,0]])] if state=='CO2' else [Atoms('OH2',positions=[[0,0,0],[.956,0,0],[-.239,.925,0]])]
    else:init=list(structures(s,state,n))
    for wet in ([0] if s=='reference' else [0,1]):
        for i,x in enumerate(init):
            key=f'{s}_{state}_{wet}_{bath}_{i}'
            output=folder/(key+'.json')
            if output.exists():continue
            t=time.time()
            z=dict(key=key,pair=s,smiles=graph(s)[state] if s!='reference' else state,
                   start=state,wet=wet,bath=bath,seed_id=i)
            try:
                at=hydrate(x,i,key.split('_'+bath+'_')[0]+str(i)) if wet else x.copy()
                before=at.copy()
                z.update(relax(at,bath))
                if s!='reference':z.update(describe(at,wet,before))
                else:z.update(stable=1,water='none',form=state)
                write(folder/(key+'.xyz'),at,format='xyz')
            except Exception as e:z.update(converged=0,stable=0,error=str(e)[:180])
            z['elapsed']=round(time.time()-t,3)
            output.write_text(json.dumps(z))
    return (s,state,bath)
if __name__=='__main__':
    import multiprocessing as mp
    f=Path(sys.argv[1]);f.mkdir(exist_ok=True,parents=True)
    n=int(sys.argv[2])
    todo=[(f,s,state,bath,n) for s in sys.argv[4:] for state in (graph(s) if s!='reference' else ['CO2','water']) for bath in ['gas','tol']]
    with mp.get_context('spawn').Pool(int(sys.argv[3])) as pool:
        for t in pool.imap_unordered(evaluate,todo):print(*t,flush=True)
