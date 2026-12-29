"""Probe the lowest-curvature direction using a full finite-difference Hessian."""
from moving_grid import gradient
from pathlib import Path
from ase.io import read,write
from ase.calculators.calculator import Calculator,all_changes
from ase.optimize import BFGS
from ase.units import Hartree,Bohr
from geometry import describe
import sys,json
import numpy as np
class Grid2(Calculator):
    implemented_properties=['energy','forces']
    def __init__(self):
        super().__init__()
        self.guess=None
    def calculate(self,atoms=None,properties=('energy','forces'),system_changes=all_changes):
        super().calculate(atoms,properties,system_changes)
        u,self.guess,e=gradient(atoms,self.guess)
        self.results={'energy':Hartree*e,'forces':-u.reshape(-1,3)*Hartree/Bohr}
def direction(a,H):
    root=np.sqrt(a.get_masses()).reshape(-1,1)
    r=a.positions-a.get_center_of_mass()
    b=np.array([(root*np.broadcast_to(e,r.shape)).ravel() for e in np.eye(3)]+
               [(root*np.cross(e,r)).ravel() for e in np.eye(3)])
    _,_,v=np.linalg.svd(b,full_matrices=True)
    Q=v[6:]
    m=np.repeat(root.ravel(),3)
    w,z=np.linalg.eigh(Q@(H/np.outer(m,m))@Q.T)
    dr=(Q.T@z[:,0]/m).reshape((-1,3))
    if dr.ravel()[np.argmax(abs(dr.ravel()))]<0:dr*=-1
    return dr/np.linalg.norm(dr,axis=1).max()
def follow(root,key):
    src=root/'density'
    work=root/'follow'
    work.mkdir(exist_ok=True)
    info=json.loads((src/(key+'.json')).read_text())
    a=read(src/(key+'.xyz'),format='xyz')
    report=json.loads((root/'modes'/(key+'_L12.json')).read_text())
    if report['inverse_cm'][0]>=-30:return
    ch=root/'modes'/'differences'/key
    H=np.array([json.loads(f.read_text())['row'] for f in sorted(ch.glob('axis*.json'))])
    H=.5*(H+H.T)
    d=direction(a,H)
    w,v=np.linalg.eigh(H*Hartree/Bohr**2)
    h0=(v*np.maximum(abs(w),.15))@v.T
    base=Grid2()
    a.calc=base
    initial=a.get_potential_energy()/Hartree
    for sign in [1,-1]:
        label=key+('u' if sign>0 else 'd')
        path=work/(label+'.json')
        if path.exists():continue
        s=a.copy()
        s.positions+=sign*.17*d
        s.calc=Grid2()
        s.calc.guess=base.guess
        first=s.get_potential_energy()/Hartree
        opt=BFGS(s,logfile=str(work/(label+'.log')),maxstep=.09)
        opt.H0=h0.copy()
        ok=opt.run(fmax=.006,steps=50)
        res={k:info[k] for k in ('pair','start','wet')}
        res.update(describe(s,info['wet'],a))
        res.update(key=label,origin=key,old=initial,trial=first,sign=sign,mode=report['inverse_cm'][0],
                   steps=opt.nsteps,converged=int(ok),force_eV_A=float(np.linalg.norm(s.get_forces(),axis=1).max()),
                   Eh=s.get_potential_energy()/Hartree)
        write(work/(label+'.xyz'),s,format='xyz')
        path.write_text(json.dumps(res));print(res,flush=True)
if __name__=='__main__':
    for key in sys.argv[2:]:follow(Path(sys.argv[1]),key)
