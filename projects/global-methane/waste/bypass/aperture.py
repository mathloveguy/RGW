"""Dry-air entry loss of a single smooth circular witness hole.

Axisymmetric steady incompressible Navier-Stokes. Coordinates (r,z) in
diameters. Speed unit is mean bore velocity. Pressure unit is mu*U/D.
This is an idealized port sensitivity, not a certified product flow curve.
"""
import argparse
import csv
from dataclasses import dataclass
import math
from pathlib import Path
from time import perf_counter
import numpy as np
from scipy.sparse import bmat
from scipy.sparse.linalg import spsolve
from skfem import MeshTri, Basis, ElementVector, ElementTriP1, ElementTriP2, BilinearForm, asm
from skfem.helpers import sym_grad, ddot, div, dot, grad, mul

RHO=1.2
MU=1.81e-5
AREA=20*math.pi*.25  # mm^2 in a 120 mm witness
QA=math.pi/4         # nondimensional flow for a bore of diameter one


@BilinearForm
def viscous(u,v,w):
    r=w.x[0]
    return 2*(r*ddot(sym_grad(u),sym_grad(v))+u[0]*v[0]/r)


@BilinearForm
def divergence(u,p,w):
    return -p*(div(u)*w.x[0]+u[0])


@BilinearForm
def transport(u,v,w):
    # Directional derivative of the antisymmetric form. Equal end profiles
    # fix both fluxes. End test functions vanish during the Newton step.
    vel=w.vel
    return .5*w.x[0]*(dot(mul(grad(u),vel)+mul(grad(vel),u),v)
                      -dot(mul(grad(v),u),vel)-dot(mul(grad(v),vel),u))


def grading(length,h,factor):
    if length<=0:
        return np.empty(0)
    v=np.cumsum(h*factor**np.arange(250))
    n=np.searchsorted(v,length)+1
    return v[:n]*(length/v[n-1])


@dataclass(frozen=True)
class Domain:
    diameter: float = 1.     # mm
    bore: float = 3.35       # mm
    radius: float = 2.       # D
    incoming: float = 5.     # D
    outgoing: float = 20.    # D
    bevel: float = 0.        # axial length in D of each 45 degree flare
    resolution: int = 6      # cells over bore radius

    def mesh(self):
        n=self.resolution
        h=.5/n
        t=self.bore/self.diameter
        # Align both shoulders with grid nodes. Keep the free jet axis
        # resolved long after radial diffusion in the outlet has begun.
        r=np.r_[np.linspace(0,.5,n+1),.5+grading(self.radius-.5,h,1+1.4/n)]
        b=self.bevel
        if not (0<=2*b<t and b<=self.radius-.5):
            raise ValueError("Invalid chamfer")
        throat=np.linspace(b,t-b,1+math.ceil((t-2*b)/h))
        if b:
            lip=np.linspace(0,b,1+max(2,math.ceil(b/h)))[:-1]
            throat=np.r_[lip,throat,t-lip[::-1]]
        z=np.r_[-grading(self.incoming,h,1+1.5/n)[::-1],
                throat,t+grading(self.outgoing,h,1+.8/n)]
        m=MeshTri.init_tensor(r,z)
        if self.radius>.5:
            m=m.remove_elements(m.elements_satisfying(
                lambda x:(x[0]>.5)&(x[1]>0)&(x[1]<t)))
        if b:
            r,z=m.p
            delta=np.maximum(0.,b-np.maximum(0.,np.minimum(z,t-z)))
            taper=np.where(r<=.5,2*r,(self.radius-r)/(self.radius-.5))
            m=MeshTri(np.array([r+delta*taper,z]),m.t)
            assert np.isclose(m.p[0].max(),self.radius)
        return m


class Flow:
    def __init__(self, dom):
        self.dom=dom
        mesh=dom.mesh()
        self.u=u=Basis(mesh,ElementVector(ElementTriP2()),intorder=6)
        self.p=p=Basis(mesh,ElementTriP1(),intorder=6)
        self.K=asm(viscous,u)
        self.B=asm(divergence,u,p)
        self.base=base=bmat([[self.K,self.B.T],[self.B,None]],format="csr")
        # No penetration on the symmetry axis. All other boundary velocities
        # are prescribed. Ends have identical fully developed profiles.
        bd=u.get_dofs().all()
        ir,iz=u.split_indices()
        axis=np.intersect1d(bd,iz[np.isclose(u.doflocs[0,iz],0)])
        axis=axis[~(np.isclose(u.doflocs[1,axis],mesh.p[1].min())|
                    np.isclose(u.doflocs[1,axis],mesh.p[1].max()))]
        fixed=np.setdiff1d(bd,axis)
        end=np.intersect1d(fixed,iz)
        end=end[np.isclose(u.doflocs[1,end],mesh.p[1].min())|
                np.isclose(u.doflocs[1,end],mesh.p[1].max())]
        radius=dom.radius
        self.state=y=np.zeros(u.N+p.N)
        y[end]=.5/radius**2*(1-(u.doflocs[0,end]/radius)**2)
        # Remove one pressure DOF to set a datum. All velocity boundary
        # data satisfy the integral compatibility condition.
        ref=np.argmax(mesh.p[1])
        self.free=free=np.setdiff1d(np.arange(len(y)),np.r_[fixed,u.N+ref])
        y[free]=spsolve(base[free][:,free],(-base@y)[free])
        self.re=0.
        self.ends=(mesh.p[1].min(),mesh.p[1].max())

    def residual(self,y,re,tangent=True):
        n=self.u.N
        N=asm(transport,self.u,vel=self.u.interpolate(y[:n]))
        r=self.base@y
        # A homogeneous quadratic has Df(u)[u] = 2 f(u).
        r[:n]+=re*.5*(N@y[:n])
        jac=bmat([[self.K+re*N,self.B.T],[self.B,None]],format="csr") if tangent else None
        return r[self.free],jac

    def solve(self,re,maxiter=18):
        y=self.state.copy()
        ix=self.free
        for it in range(maxiter):
            r,J=self.residual(y,re)
            norm=np.linalg.norm(r)
            if norm<2.e-8:
                self.state,self.re=y,re
                return norm,it
            dy=spsolve(J[ix][:,ix],-r)
            # Allow one initial full step. A residual check catches bad
            # extrapolation to high flow on every subsequent iteration.
            if it==0:
                y[ix]+=dy
            else:
                for j in range(10):
                    test=y.copy()
                    test[ix]+=(.5**j)*dy
                    if np.linalg.norm(self.residual(test,re,False)[0])<norm:
                        y=test
                        break
                else:
                    break
        raise ArithmeticError(f"No convergence at Re = {re:g}")

    def diagnostics(self):
        vel=self.state[:self.u.N]
        pres=self.state[self.u.N:]
        energy=2*np.pi*(vel @ (self.K@vel))/QA
        mass=np.max(np.abs(self.B@vel))
        # Integrate radius times linear pressure exactly along each end.
        def mean(z):
            ids=np.where(np.isclose(self.p.doflocs[1],z))[0]
            ids=ids[np.argsort(self.p.doflocs[0,ids])]
            x=self.p.doflocs[0,ids]
            a=pres[ids]
            return np.sum(np.diff(x)*((2*x[:-1]+x[1:])*a[:-1]+
                         (x[:-1]+2*x[1:])*a[1:]))/(3*self.dom.radius**2)
        pdrop=mean(self.ends[0])-mean(self.ends[1])
        return energy,pdrop,mass


def ramp(f,target,depth=0):
    # Continue from the last converged state. Keep failures in the record.
    saved=f.re
    try:
        residual,it=f.solve(target)
        return residual,it
    except ArithmeticError:
        if depth==3:
            raise
        r0,n0=ramp(f,(target+saved)/2,depth+1)
        r1,n1=ramp(f,target,depth+1)
        return max(r0,r1),n0+n1


def series(dom):
    f=Flow(dom)
    e,p,mass=f.diagnostics()
    if abs(e-p)>1 or mass>1.e-8:
        raise ArithmeticError("Initial Stokes state failed")
    for flux in (.0625,.125,.25,.375,.50):
        speed=1000*.12*flux/AREA
        D=dom.diameter/1000
        Re=RHO*speed*D/MU
        basic = dict(d_mm=dom.diameter,bevel_D=dom.bevel,n=dom.resolution,
                     upstream_D=dom.incoming,downstream_D=dom.outgoing,radius_D=dom.radius,
                     dofs=len(f.state),air_lps_m=flux,speed=speed,Re=Re)
        try:
            res,it=ramp(f,Re)
        except ArithmeticError:
            yield dict(**basic,work_pa="",ends_pa="",ratio="",steps="",residual="",mass="",
                       status="failed")
            continue
        energy,p,mass=f.diagnostics()
        unit=MU*speed/D
        ratio=abs(p-energy)/energy
        yield dict(**basic,work_pa=energy*unit,ends_pa=p*unit,ratio=ratio,steps=it,
                   residual=res,mass=mass,status="sensitive" if ratio>.05 else "ok")


def sweep(path,levels):
    start=perf_counter()
    seen=set()
    if path.exists():
        with path.open() as f:
            for row in csv.DictReader(f):
                if not row.get("status"):
                    raise ValueError("Partial result")
                seen.add(tuple(float(row[q]) for q in ["d_mm","bevel_D","n","upstream_D",
                                  "downstream_D","radius_D","air_lps_m"]))
    count=0
    with path.open("a",newline="") as out:
        for n in levels:
            for r,u,v in ((2.,5.,20.), (2.,7.,40.), (3.,7.,40.)):
                if n==4 and r>2:
                    continue
                for d in (1.,2.):
                    for b in (0.,.25):
                        if all((d,b,n,u,v,r,t) in seen for t in (.0625,.125,.25,.375,.5)):
                            continue
                        dom=Domain(diameter=d,bevel=b,radius=r,incoming=u,outgoing=v,resolution=n)
                        for row in series(dom):
                            flux=row["air_lps_m"]
                            if (d,b,n,u,v,r,flux) in seen:
                                continue
                            if count==0:
                                writer=csv.DictWriter(out,fieldnames=list(row),lineterminator="\n")
                                if not out.tell():
                                    writer.writeheader()
                            writer.writerow({k:x if isinstance(x,(int,str)) else f"{x:.9g}"
                                             for k,x in row.items()})
                            out.flush()
                            count+=1
                            if flux==.5 or row["status"]=="failed":
                                print(count,n,r,v,d,b,row["status"],round(perf_counter()-start,1),
                                      flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    p.add_argument("levels",type=int,nargs="+")
    a=p.parse_args()
    sweep(a.out,a.levels)
