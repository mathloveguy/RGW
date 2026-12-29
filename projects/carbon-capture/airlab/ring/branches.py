"""A nonrigid, meta-disubstituted styrene repeat. No anchor constraint."""
from pathlib import Path
import sys,time,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'molecular'))
sys.path.insert(0,str(HERE.parent/'neighborhood'))
from geometry import graph,seed,hydrate,relax,Atoms,write,Chem,AllChem,np
from packed import check
def chem(s,order):
    a,b=[graph(s)[j] for j in order]
    # Replace each capped methyl's H by the bond to the shared ring.
    smiles=f'CC(C)c1cc({a})cc({b})c1'
    m=Chem.AddHs(Chem.MolFromSmiles(smiles))
    pins=[]
    for atom in m.GetAtoms():
        labels=[x.GetSymbol() for x in atom.GetNeighbors()]
        if atom.GetSymbol()=='C' and labels.count('H')==2 and 'N' in labels and any(n.GetIsAromatic() for n in atom.GetNeighbors()):
            pins.append(atom.GetIdx())
    assert len(pins)==2
    return smiles,m,pins
def proposals(s,order):
    smiles,m,pins=chem(s,order)
    pars=AllChem.ETKDGv3()
    pars.randomSeed=seed('meta'+s+order)
    pars.numThreads=1
    ids=AllChem.EmbedMultipleConfs(m,numConfs=48,params=pars)
    data=AllChem.MMFFOptimizeMoleculeConfs(m,numThreads=1,maxIters=800)
    idx=sorted(ids,key=lambda i:(data[i][0],data[i][1]))
    elements=[a.GetSymbol() for a in m.GetAtoms()]
    nit=[i for i,e in enumerate(elements) if e=='N']
    assert len(idx)>6 and len(nit)==4
    def distance(i):
        r=m.GetConformer(i).GetPositions()
        return min(np.linalg.norm(r[a]-r[b]) for a in nit[:2] for b in nit[2:])
    # Include an explicitly close-approach start among the low-energy alternatives.
    near=min(idx[1:16],key=distance)
    idx.remove(near);idx.insert(1,near)
    return smiles,pins,[Atoms(elements,positions=m.GetConformer(i).GetPositions()) for i in idx[:6]]
def step(dst,key,base,z):
    path=dst/(key+'.json')
    if path.exists():return
    t=time.time()
    z=dict(key=key,**z)
    at=base.copy()
    try:
        z.update(relax(at,'gas'))
        z.update(check(at,base,z['carbon'],z['wet']))
        z['gap']=at.get_distance(z['left'],z['right'])
        write(dst/(key+'.xyz'),at,format='xyz')
    except Exception as err:
        print(key,str(err)[:130],flush=True)
        z.update(converged=0,error='failed')
    path.write_text(json.dumps(z))
    print(key,z.get('converged'),z.get('intact'),z.get('energy_eV'),round(time.time()-t,1),flush=True)
def simulate(dst):
    dst.mkdir(exist_ok=True,parents=True)
    library={}
    for j in range(6):
        for order in ['BB','BA','AA','BZ','ZZ','BI','AI','II','BJ','JJ','AZ','ZI']:
            if order not in ('BB','BA','AA') and j>=3:continue
            for s in ('G','E'):
                if (s,order) not in library:library[s,order]=proposals(s,order)
                smiles,(a,b),starts=library[s,order]
                for wet in (0,1):
                    k=f'{s}_{order}_{j}_{wet}'
                    if (dst/(k+'.json')).exists():continue
                    u=starts[j]
                    if wet:u=hydrate(u,j+2*('Z' in order),k)
                    z=dict(pair=s,smiles=smiles,left=a,right=b,start=order,carbon=2-order.count('B'),wet=wet,seed=j)
                    step(dst,k,u,z)
if __name__=='__main__':simulate(Path(sys.argv[1]))
