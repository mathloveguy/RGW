"""Tighten GFN2 pair geometries and project one free axial rotation at the two pins."""
import sys,json,time
from pathlib import Path
from vertical import xyz,HERE
from evaluate import load
from packed import check
import numpy as np
from ase.io import read,write
from ase.constraints import FixAtoms
from ase.optimize import BFGS
from tblite.ase import TBLite
from modes import calc,const,atomic_mass,c
def axes(s,h,right):
    rel=s.positions-s.positions[0]
    u=rel[right]
    keep=np.ones(len(s),dtype=bool)
    keep[[0,right]]=False
    root=np.sqrt(s.get_masses()[keep]).reshape(-1,1)
    spin=(root*np.cross(u,rel[keep])).ravel()[None,:]
    assert np.linalg.norm(spin)>1.
    Q=np.linalg.svd(spin,full_matrices=True)[2][1:]
    active=np.repeat(keep,3)
    H=h[np.ix_(active,active)]/np.outer(np.repeat(root,3),np.repeat(root,3))
    w=np.linalg.eigvalsh(Q@H@Q.T)
    scale=(const['Hartree energy'][0]/(const['Bohr radius'][0]**2*atomic_mass))**.5/(2*np.pi*c*100)
    return np.sign(w)*np.sqrt(abs(w))*scale
def job(r,dst,resume=None):
    t=time.time()
    key=r['key']
    file=dst/(key+'.json')
    if file.exists():return
    s=read(xyz(r),format='xyz')
    if resume:
        if not (resume/(key+'.json')).exists():return
        previous=json.loads((resume/(key+'.json')).read_text())
        if previous['converged'] and previous.get('minimum',-1)>0:return
        s=read(resume/(key+'.xyz'),format='xyz')
    initial=s.copy();right=int(r['right'])
    s.set_constraint(FixAtoms(indices=[0,right]))
    s.calc=TBLite(method='GFN2-xTB',accuracy=.02,verbosity=0,max_iterations=420)
    opt=BFGS(s,logfile=str(dst/(key+'.log')),maxstep=.08)
    if resume:
        from relax import init
        v=s.copy()
        v.set_constraint()
        h=init(v)
        for pin in (0,right):
            sl=slice(3*pin,3*pin+3)
            h[sl,:]=0.;h[:,sl]=0.;h[sl,sl]=np.eye(3)
        opt.H0=h
    ok=opt.run(fmax=.0015,steps=500 if '--long' in sys.argv else 200)
    val=dict(key=key,converged=int(ok),steps=opt.nsteps,energy_eV=s.get_potential_energy(),
        force=float(np.linalg.norm(s.get_forces(),axis=1).max()),right=right)
    val.update(check(s,initial,int(r['carbon']),int(r['wet'])))
    s.set_constraint()
    write(dst/(key+'.xyz'),s,format='xyz')
    if ok:
        w=axes(s,calc(s,0),right)
        assert len(w)==3*len(s)-7
        val['cm_inv']=' '.join(format(x,'.9g') for x in w)
        val['minimum']=float(min(w))
    file.write_text(json.dumps(val))
    print(key,ok,opt.nsteps,val.get('minimum'),round(time.time()-t),flush=True)
if __name__=='__main__':
    dst=Path(sys.argv[1]);dst.mkdir(exist_ok=True,parents=True)
    for r in load('selected.csv'):
        if r['pair']=='G' and float(r['gap'])==5.:job(r,dst,Path(sys.argv[2]) if len(sys.argv)>2 else None)
