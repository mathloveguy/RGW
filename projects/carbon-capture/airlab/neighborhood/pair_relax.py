"""Relax a constrained two-tether motif on the r2SCAN-D4 surface."""
import csv,json,sys,time
from pathlib import Path
from vertical import xyz,HERE
from packed import check
from relax import init,DftStep,read,write,BFGS,np,Hartree
from ase.constraints import FixAtoms
def job(row,dst):
    key=row['key']
    path=dst/(key+'.json')
    if path.exists():return
    t=time.time()
    n=int(row['right']);wet=int(row['wet']);nc=int(row['carbon'])
    start=read(xyz(row),format='xyz')
    checkfile=dst/(key+'.progress')
    geom=read(checkfile,format='xyz') if checkfile.exists() else start.copy()
    f=init(geom)
    for k in [0,n]:
        sl=slice(3*k,3*k+3)
        f[:,sl]=0.;f[sl,:]=0.;f[sl,sl]=np.eye(3)
    geom.set_constraint(FixAtoms(indices=[0,n]))
    geom.calc=DftStep()
    opt=BFGS(geom,logfile=str(dst/(key+'.log')),maxstep=.095)
    opt.H0=f
    def record():
        write(checkfile,geom,format='xyz')
    opt.attach(record,interval=3)
    ok=opt.run(fmax=.019,steps=60)
    end=geom.get_potential_energy()/Hartree
    output=dict(key=key,pair=row['pair'],gap=float(row['gap']),wet=wet,carbon=nc,
                right=n,converged=int(ok),energy=end,steps=opt.nsteps,
                force=float(np.linalg.norm(geom.get_forces(),axis=1).max()),
                fixed_force=float(np.linalg.norm(geom.get_forces(apply_constraint=False)[[0,n]],axis=1).max()))
    output.update(check(geom,start,nc,wet))
    assert abs(geom.get_distance(0,n)-float(row['gap']))<1.e-5
    write(dst/(key+'.xyz'),geom,format='xyz')
    print(output,round(time.time()-t),flush=True)
    path.write_text(json.dumps(output))
if __name__=='__main__':
    dst=Path(sys.argv[1]);dst.mkdir(exist_ok=True,parents=True)
    selection=list(csv.DictReader((HERE/'selected.csv').open()))
    # Argument G5:20 selects two carbons and zero water, with G caps 5 A apart.
    for label in sys.argv[2:]:
        s,idx=label.split(':')
        row,=[r for r in selection if r['pair']==s[0] and float(r['gap'])==float(s[1:]) and r['carbon']+r['wet']==idx]
        job(row,dst)
