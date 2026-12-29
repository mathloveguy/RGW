"""Reverse starting geometries by deletion from each low-energy adduct."""
from branches import *
from strip import remove
from ase.io import read
def rows(src):
    return [json.loads(f.read_text()) for f in sorted(src.glob('*.json'))]
def usable(r):
    return r['converged'] and r['intact'] and r['bound']
def winners(data):
    best={}
    for z in data:
        if not usable(z):continue
        k=z['pair'],z['wet'],z['carbon']
        if k not in best or z['energy_eV']<best[k]['energy_eV']:best[k]=z
    return best
def test(src,out):
    out.mkdir(exist_ok=True,parents=True)
    best=winners(rows(src))
    assert len(best)==12
    for (s,h,n),r in best.items():
        key=r['key']
        assert r['ion_count']==0
        a=read(src/(key+'.xyz'),format='xyz')
        for unit,j in [('left',0),('right',1),('water',2)]:
            if j<2 and r['start'][j]=='B':continue
            if j==2 and h==0:continue
            at,b=remove(a,r['right'],h,unit)
            assert at[r['left']].symbol=='C' and at[b].symbol=='C'
            label=key+'_'+unit
            state=list(r['start'])
            if j<2:state[j]='B'
            state=''.join(state)
            info=dict(pair=s,smiles=chem(s,state)[0],left=r['left'],right=b,start=state,carbon=n-int(j<2),
                      wet=h-int(j==2),seed=-1,parent=key,removed=unit)
            step(out,label,at,info)
if __name__=='__main__':test(Path(sys.argv[1]),Path(sys.argv[2]))
