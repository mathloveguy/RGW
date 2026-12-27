"""Short-term elastic indentation of a slotted twin-wall witness under a rigid rod.

Only for ranking clean bench coupons. Units N, mm, MPa. Full-integration
trilinear hexahedra, bilateral flat support in z, a periodic half flute, and
a frictionless circular bearing linearized at the undeformed nodes. Also
probe elastic bifurcation of the preloaded rib. Neither contact strength
nor stability under field loads is certified. See TEST.md.
"""
import argparse
import csv
import math
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from time import perf_counter
import numpy as np
from scipy.sparse import coo_matrix, csr_matrix, kron, eye
from scipy.sparse.linalg import splu, eigsh, LinearOperator
from flute import P, gauge

R=12.5
CORNERS=np.array(list(product([0,1],repeat=3)))
SIGNS=CORNERS*2.-1
GAUSS=SIGNS/np.sqrt(3.)
IDENTITY=np.eye(3)


def grid(points,intervals):
    return np.concatenate([[points[0]]]+[np.linspace(a,b,m+1)[1:]
                         for a,b,m in zip(points[:-1],points[1:],intervals,strict=True)])


@dataclass(frozen=True)
class Section:
    height: int=5
    depth: float=2.5
    half: float=4.
    # Rib thickness multiplier. Adjust the face thickness so that the
    # total PP mass per uncut area remains fixed.
    ratio: float=1.
    resolution: int=1
    length: float=14.

    def build(self):
        h,b,n=self.height,self.half,self.resolution
        t0=gauge(h)
        rib=t0*self.ratio
        skin=(2*t0+(h-2*t0)*t0/P-h*rib/P)/(2*(1-rib/P))
        floor=h-self.depth
        if not 0<skin<floor<h-skin or not 0<rib<P or not 0<b<R:
            raise ValueError("Invalid rebate")
        x=grid([0,b,b+.6,b+2.,b+4.,self.length],[5*n,4*n,4*n,4*n,4*n])
        y=grid([0,rib/2,P/2],[n,4*n])
        z=grid([0,skin,floor,h-skin,h],[n,5*n,5*n,n])
        xx=np.stack(np.meshgrid(x,y,z,indexing="ij"),axis=-1)
        ijk=np.arange(xx[...,0].size).reshape(xx.shape[:-1])
        mask=np.array(xx.shape[:-1])-1
        ind=np.stack([ijk[i:i+mask[0],j:j+mask[1],k:k+mask[2]].ravel()
                      for i,j,k in CORNERS],axis=-1)
        nodes=xx.reshape(-1,3)
        a,c,d=nodes[ind].mean(axis=1).T
        keep=(d<skin)|((c<rib/2)&((a>b)|(d<floor)))|((a>b)&(d>h-skin))
        ix,conn=np.unique(ind[keep],return_inverse=True)
        return nodes[ix],conn.reshape(-1,8),rib,skin


def gradients(width):
    # derivatives of the trilinear basis with respect to physical mm
    g=np.empty((8,8,3))
    for d in range(3):
        u,v=(d+1)%3,(d+2)%3
        g[:,:,d]=(.25*SIGNS[:,d][None,:]*(1+np.outer(GAUSS[:,u],SIGNS[:,u]))
                                *(1+np.outer(GAUSS[:,v],SIGNS[:,v])))/width[d]
    return g


def elastic(grad,weight,E,nu):
    lam,mu=E*nu/((1+nu)*(1-2*nu)),E/(2+2*nu)
    # K[ai,bj] = integral lambda Na,i Nb,j + mu Na,j Nb,i +
    #            mu delta_ij Na,k Nb,k
    z=grad.reshape(8,24)
    c=(z.T@z).reshape(8,3,8,3)
    k=lam*c+mu*c.transpose(0,3,2,1)
    k+=mu*np.einsum("akbk,ij->aibj",c,IDENTITY)
    return k.reshape(24,24)*weight


def system(spec,E=620.,nu=.38):
    xyz,c,tw,ts=spec.build()
    sizes=xyz[c[:,-1]]-xyz[c[:,0]]
    ext,inverse=np.unique(np.round(sizes,10),axis=0,return_inverse=True)
    grad=np.array([gradients(r) for r in ext])
    wt=ext.prod(axis=1)/8
    tiles=np.array([elastic(g,w,E,nu) for g,w in zip(grad,wt)])
    # The repetitive rib grid has few distinct element shapes.
    dofs=(3*c[:,:,None]+np.arange(3)).reshape(len(c),24)
    row=np.repeat(dofs,24,axis=1).ravel()
    col=np.tile(dofs,(1,24)).ravel()
    K=coo_matrix((tiles[inverse].ravel(),(row,col)),shape=(3*len(xyz),)*2).tocsc()
    return Cell(spec,xyz,c,grad[inverse],wt[inverse],K,tw,ts,E,nu)


def contact(H,dist,total):
    # Primal active set on nonnegative vertical forces with a fixed sum.
    # Start with one touching node and add the most penetrated node.
    n=len(dist)
    f=np.zeros(n)
    j=int(np.argmin(dist))
    f[j]=total
    active=np.zeros(n,bool)
    active[j]=True
    for _ in range(10*n):
        ii=np.where(active)[0]
        sub=H[np.ix_(ii,ii)]
        a,b=np.linalg.solve(sub,np.column_stack([-dist[ii],np.ones(len(ii))])).T
        delta=(total-a.sum())/b.sum()
        candidate=a+b*delta
        if min(candidate)<-1.e-10:
            d=candidate-f[ii]
            z=np.flatnonzero(d<0)
            alpha=-f[ii[z]]/d[z]
            ix=alpha.argmin()
            f[ii]+=alpha[ix]*d
            hit=ii[z[ix]]
            active[hit]=False
            f[hit]=0.
            continue
        f[ii]=candidate
        gap=dist+H@f-delta
        if min(gap)>=-1.e-9:
            if abs(f.sum()-total)>1.e-7 or np.max(abs(f*gap))>1.e-8:
                raise ArithmeticError("Bearing contact residual")
            return f,float(delta),gap
        active[np.argmin(gap)]=True
    raise ArithmeticError("Contact did not converge")


def geometric(sigma,grad,wt,c,n):
    # Incremental gradient work int sigma_ij du_k,i du_k,j dV.
    A=np.einsum("egai,egij,egbj,e->eab",grad,sigma,grad,wt,optimize=True)
    row=np.repeat(c,8,axis=1).ravel()
    col=np.tile(c,(1,8)).ravel()
    return kron(coo_matrix((A.ravel(),(row,col)),shape=(n,n)),eye(3),format="csc")


def factor(K,G,free):
    # Reciprocal of the largest positive eigenvalue of -G x = v K x.
    # Freezing loads and ignoring favorable contact-restoring stiffness
    # gives a sensitivity to unsupported local modes only.
    A=K[free,:][:,free]
    B=-G[free,:][:,free]
    lu=splu(A)
    op=LinearOperator(A.shape,matvec=lu.solve)
    z=eigsh(B,k=1,M=A,Minv=op,which="LA",return_eigenvectors=False,
            v0=np.random.default_rng(31).standard_normal(len(free)),tol=2.e-5)[0]
    if z<=0:
        raise ArithmeticError("No compressive mode found")
    return float(1/z)


@dataclass
class Cell:
    spec: Section
    xyz: np.ndarray
    c: np.ndarray
    grad: np.ndarray
    wt: np.ndarray
    K: object
    tw: float
    ts: float
    E: float
    nu: float

    def free(self,left=True,right=True,slip=True):
        x,y,z=self.xyz.T
        fixed=np.zeros(self.xyz.shape,bool)
        fixed[x==0,0]=True
        fixed[z==0,2]=True
        if not slip:
            fixed[z==0,:]=True
        for edge,even in [(0,left),(P/2,right)]:
            ii=np.isclose(y,edge)
            if even:
                fixed[ii,1]=True
            else:
                fixed[ii,0]=fixed[ii,2]=True
        if slip and not (left or right):
            # Remove the rigid transverse translation at the far base.
            fixed[(x==max(x))&(y==0)&(z==0),1]=True
        return np.flatnonzero(~fixed.ravel())

    def prepare(self,slip=True,shoe=0.):
        H=self.spec.height
        b=self.spec.half
        x,y,z=self.xyz.T
        self.free_dof=f=self.free(slip=slip)
        self.slip=slip
        self.shoe=shoe
        # Only the upper shoulders contact the rigid tool. Flag every
        # outcome with nonpositive gallery clearance as invalid.
        ix=np.flatnonzero((z==H)&(x<=b+2.))
        if shoe:
            ix=ix[x[ix]<=b+shoe]
        s=x[ix]
        slope=s/np.sqrt(R**2-s*s)
        self.dist=np.sqrt(R*R-b*b)-np.sqrt(R*R-s*s)
        if shoe:
            # Alternative platen with flat, rigid shoulders on each side.
            slope[:]=0.
            self.dist[:]=0.
        J=coo_matrix((np.r_[slope,-np.ones(len(s))],
                      (np.r_[3*ix,3*ix+2],np.tile(np.arange(len(s)),2))),
                     shape=(len(x)*3,len(s))).tocsr()
        self.J=J[f,:].toarray()
        self.lu=splu(self.K[f,:][:,f])
        # Bound memory even on the finer check.
        self.H=np.column_stack([self.J.T@self.lu.solve(block)
                 for block in np.array_split(self.J,math.ceil(len(ix)/10),axis=1)])
        assert np.max(abs(self.H-self.H.T))<1.e-7
        self.ix=ix

    def displacement(self,total):
        f,d,gap=contact(self.H,self.dist,total)
        u=np.zeros(len(self.xyz)*3)
        j=self.free_dof
        u[j]=self.lu.solve(self.J@f)
        r=self.K@u
        err=np.linalg.norm(r[j]-self.J@f)
        if err>1.e-6 or abs((self.J@f)@u[j]-u@r)>1.e-6:
            raise ArithmeticError("Force or work mismatch")
        return u.reshape(-1,3),d,f,err

    def test(self,pressure,stability=True):
        total=pressure*.001*(2*R)*P/4
        u,d,forces,resid=self.displacement(total)
        F=np.einsum("egik,eij->egjk",self.grad,u[self.c],optimize=True)
        strain=.5*(F+np.swapaxes(F,-1,-2))
        tr=np.trace(strain,axis1=-1,axis2=-2)
        lam=self.E*self.nu/((1+self.nu)*(1-2*self.nu))
        sigma=self.E/(1+self.nu)*strain+lam*tr[:,:,None,None]*IDENTITY
        dev=sigma-np.trace(sigma,axis1=-1,axis2=-2)[:,:,None,None]*IDENTITY/3
        vm=np.sqrt(1.5*(dev**2).sum(axis=(-1,-2)))
        wt=np.repeat(self.wt,8)
        ix=np.argsort(vm.ravel())
        p99=vm.ravel()[ix[np.searchsorted(np.cumsum(wt[ix]),.99*wt.sum())]]
        modes={}
        if stability:
            G=geometric(sigma,self.grad,self.wt,self.c,len(self.xyz))
            for left,right in product((True,False),repeat=2):
                code="factor_"+("e" if left else "o")+("e" if right else "o")
                modes[code]=factor(self.K,G,self.free(left,right,self.slip))
        # Sag to first shoulder contact, plus computed elastic indentation.
        # Include rib-top motion for the under-rod clearance.
        p=self.spec
        x,y,z=self.xyz.T
        rib=(x<=p.half)&np.isclose(z,p.height-p.depth)&(y<=self.tw/2)
        # A seated rod can settle by the radial clearance, 0.15 mm.
        # Compare rigid bearing lands. The real split ring can also flex.
        sag=(R-np.sqrt(R*R-p.half**2)) if not self.shoe else -.85
        opening=p.depth-sag-d+R-np.sqrt(R*R-(x[rib]+u[rib,0])**2)-u[rib,2]
        return dict(n=len(u),rib=self.tw,skin=self.ts,contact_nodes=int((forces>1.e-7).sum()),
                    descent=d,clear=min(opening),vm99=p99,vm_max=vm.max(),
                    over34=(wt@(vm.ravel()>34))/sum(wt),max_strain=abs(strain).max(),
                    equilibrium=resid,**modes)


def runs(fine=False):
    if fine:
        for h in (4,5):
            for shoe in (0.,2.):
                yield Section(height=h,resolution=3),620.,True,shoe,48.
    else:
        for h in (4,5,6):
            for ratio in (.7,1.,1.3):
                for n in (1,2):
                    for shoe in (0.,2.):
                        s=Section(height=h,ratio=ratio,resolution=n)
                        yield s,620.,True,shoe,48.
            for shoe in (0.,2.):
                for E,slip,p in ((620.,False,48.),(1450.,True,48.),
                                 (620.,True,12.),(620.,True,24.)):
                    yield Section(height=h,resolution=2),E,slip,shoe,p
                for depth in (1.5,2.,3.):
                    yield Section(height=h,depth=depth,resolution=2),620.,True,shoe,48.


def measure(spec,E,slip,shoe,p):
    cell=system(spec,E)
    cell.prepare(slip,shoe)
    return dict(**vars(spec),E=E,slip=int(slip),foot=shoe,pressure=p,**cell.test(p))


def write(path,fine=False):
    keys=list(vars(Section()))+["E","slip","foot","pressure"]
    seen=set()
    if path.exists():
        with path.open() as f:
            for row in csv.DictReader(f):
                if not row.get("factor_oo"):
                    raise ValueError("Partial entry")
                seen.add(tuple(float(row[k]) for k in keys))
    start=perf_counter()
    with path.open("a",newline="") as f:
        writer=None
        for s,E,slip,shoe,p in runs(fine):
            key=tuple(vars(s).values())+(E,slip,shoe,p)
            if key in seen:
                continue
            row=measure(s,E,slip,shoe,p)
            if writer is None:
                writer=csv.DictWriter(f,fieldnames=list(row),lineterminator="\n")
                if not f.tell():
                    writer.writeheader()
            writer.writerow({k:x if isinstance(x,int) else f"{x:.9g}" for k,x in row.items()})
            seen.add(key)
            f.flush()
            print(len(seen),s.height,s.resolution,shoe,p,round(row["vm_max"],2),
                  round(row["factor_oe"],3),round(perf_counter()-start,2),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    p.add_argument("--fine",action="store_true")
    a=p.parse_args()
    write(a.out,a.fine)
