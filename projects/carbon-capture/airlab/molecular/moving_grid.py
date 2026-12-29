"""Finite differences of relaxed-density gradients including grid response as a check on soft modes."""
from pathlib import Path
import time,json,sys
import numpy as np
from ase.io import read
from ase.units import Bohr
from relax import d4,mats,scf
from modes import modes
L=2
def gradient(at,guess=None):
    m=mats(at,'def2-svp')
    z=scf(m,L,guess,2.e-10)
    g=z.nuc_grad_method()
    g.auxbasis_response=True
    g.grid_response=True
    d=d4(m)
    return (g.kernel()+d['gradient']).ravel(),z.make_rdm1(),float(z.e_tot+d['energy'])
def step(src,dst,key,dx=.005,reverse=False,start=None):
    folder=dst/'differences'/key
    folder.mkdir(exist_ok=True,parents=True)
    path=dst/(key+f'_L{10+L}.json')
    if path.exists():return
    a=read(src/(key+'.xyz'),format='xyz')
    t=time.time()
    g,d0,e0=gradient(a)
    H=[];errors=[];slopes=[]
    print('initial',key,max(abs(g)),e0,flush=True)
    # A third worker can precompute a middle portion from a lower index backwards.
    if start is not None:assert reverse and 0<=start<g.size
    for i in (reversed(range(g.size if start is None else start+1)) if reverse else range(g.size)):
        # A second process may precompute the last rows while a forward job
        # handles another molecule. Leave the meeting point to the forward job.
        if reverse and i>=2 and (folder/f'axis_{i-2:03d}.json').exists():return
        file=folder/f'axis_{i:03d}.json'
        if not file.exists():
            b=a.copy()
            b.positions[i//3,i%3]-=dx
            u,_,low=gradient(b,d0)
            b.positions[i//3,i%3]+=2*dx
            v,_,high=gradient(b,d0)
            row=(v-u)*Bohr/(2*dx)
            curvature=(high+low-2*e0)*(Bohr/dx)**2
            slope=(high-low)*Bohr/(2*dx)
            val=dict(axis=i,row=list(map(float,row)),hess_error=curvature-row[i],force_error=slope-g[i])
            tmp=file.with_suffix('.tail' if reverse else '.part')
            tmp.write_text(json.dumps(val))
            tmp.replace(file)
        v=json.loads(file.read_text())
        H.append(v['row']);errors.append(abs(v['hess_error']));slopes.append(abs(v['force_error']))
        if i%6==0:print(key,i,time.time()-t,flush=True)
    if reverse:return
    H=np.array(H);w=modes(a,H)
    record=dict(key=key,level=10+L,inverse_cm=list(map(float,w)),
        max_hessian_asymmetry=float(abs(H-H.T).max()),max_curvature_error=max(errors),
        max_force_error=max(slopes),wall_s=round(time.time()-t,1))
    path.write_text(json.dumps(record))
    print(key,w[:6],record['max_hessian_asymmetry'],record['max_curvature_error'],record['max_force_error'],flush=True)
if __name__=='__main__':
    src,dst=map(Path,sys.argv[1:3])
    reverse='--tail' in sys.argv
    start=next((int(s.split('=')[1]) for s in sys.argv if s.startswith('--start=')),None)
    for p in (arg for arg in sys.argv[3:] if not arg.startswith('--')):
        for file in sorted(src.glob(p+'_*.json')):
            if json.loads(file.read_text()).get('converged'):step(src,dst,file.stem,reverse=reverse,start=start)
