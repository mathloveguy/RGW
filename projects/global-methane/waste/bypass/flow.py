"""Steady clean-air bypass network for a protected gas-collection strip.

P is a positive rise above a common reference at the outlet. Flow is L/s,
length in m, pressure in Pa. This is neither a field design nor a predictor
of methane emissions or recovery. See the assumptions before use.
"""
from dataclasses import dataclass
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve

# Approximate experimental coordinates digitized from Bannour et al., Fig 8.
# Rows are q in L/s, pressure drop in Pa at 10 m and at 2 m (-1 if absent).
Q = np.array([.953,1.148,1.339,1.531,1.721,1.914,2.105,2.296])
P10 = np.array([112,162,233,351,457,584,727,958])
P2 = np.array([31,59,75,109,131,177])
# Low flow floor for a smooth circular passage at full internal diameter.
A = 128*1.81e-5/(np.pi*.0183**4)/1000
L = 30.5
W = 4.
WET = 6.50e-7
AIR_WEIGHT = 11.8


def fit(skip=None):
    ell = np.repeat([10.,2.],[len(P10),len(P2)])
    q = np.r_[Q, Q[:len(P2)]]
    p = np.r_[P10,P2]
    X = np.column_stack([ell*q**3,q**2])
    use = np.arange(len(q))!=skip
    return np.linalg.lstsq(X[use],(p-A*ell*q)[use],rcond=None)[0]


B,C = fit()


@dataclass(frozen=True)
class Layout:
    n: int
    mode: str = "blind"
    station: float = 1.0
    band: float = .5

    def __post_init__(self):
        if (self.n<2 or self.mode not in ("blind","arc","bar","pairs","dual","offset","two","web","web2","tail","loop","spaced")
                or not 0 < self.station <=1 or self.band<=0 or
                (self.mode in ("arc","pairs","offset") and self.n%2)):
            raise ValueError("Invalid roll layout")

    def bridges(self):
        n = self.n
        s = W/n
        if self.mode=="arc":
            return [(1.,i,np.pi*s/2) for i in range(0,n-1,2)]
        if self.mode=="bar":
            return [(self.station,i,s) for i in range(n-1)]
        if self.mode=="pairs":
            return [(self.station,i,s) for i in range(0,n-1,2)]
        if self.mode=="loop":
            return [(t,i,s) for t in (self.station,1.) for i in range(n-1)]
        if self.mode=="two":
            return [(t,i,s) for t in (1/3,2/3) for i in range(n-1)]
        if self.mode=="offset":
            return [(.4 if i%2==0 else .8,i,s) for i in range(n-1)]
        return []

    def webs(self):
        if self.mode=="web":
            return (self.station,)
        if self.mode=="tail":
            return (self.station,1.)
        if self.mode=="spaced":
            return (1/3,2/3,1.)
        if self.mode=="web2":
            return (1/3,2/3)
        return ()

    def materials(self):
        links = self.bridges()
        ports = self.n*(1+int(self.mode=="dual"))
        joints = len({(p,j) for p,i,_ in links for j in (i,i+1)})
        if self.mode=="arc":
            joints=0
        return dict(tube_m=self.n*L+sum(l for _,_,l in links), outlets=ports,
                    crossings=joints,web_m2=len(self.webs())*self.band*W,bends=len(links) if self.mode=="arc" else 0)


@dataclass(frozen=True)
class Damage:
    # Consecutive lane losses. A position of -1 closes an outlet stub.
    lanes: tuple = ()
    at: float = -1.
    # Extra longitudinal crushes (lane, relative station), optional flooded rail.
    extra: tuple = ()
    bridge_lost: bool = False


@dataclass(frozen=True)
class Physics:
    theta: float = WET
    length_mult: float = 1.
    connector_mult: float = 1.
    cross_mult: float = 1.
    through_mult: float = 0.
    # Unmeasured transfer through both interfaces around a lane. Each
    # aperture is an effective Cd*A per metre of transverse strip width.
    area: float = 100.
    lining: float = 4.
    retain: float = 1.


def edges(plan, M, damage, phy):
    """Inputs for separate paths in parallel through tubes and collecting fabric."""
    n = plan.n
    if M<2 or min(phy.theta,phy.length_mult)<=0 or min(phy.connector_mult,
            phy.cross_mult,phy.through_mult)<0:
        raise ValueError("Invalid mesh or non-positive resistance")
    grid = np.arange((M+1)*n).reshape(M+1,n)
    dz,dx=L/M,W/n
    z=np.linspace(0,L,M+1)
    wt=np.full(M+1,dz)
    wt[[0,M]]*=.5
    gain = 1000*phy.theta/AIR_WEIGHT
    fabric = np.r_[np.full(n*M,gain*dx/dz),np.repeat(gain*wt/dx,n-1)]
    ii = np.r_[grid[:-1,:].ravel(),grid[:,:-1].ravel()]
    jj = np.r_[grid[1:,:].ravel(),grid[:,1:].ravel()]
    axial = np.ones((M,n),dtype=bool)
    ports = np.ones(n,dtype=bool)
    for j,t in [(j,damage.at) for j in damage.lanes]+list(damage.extra):
        if not (0<=j<n) or t>1:
            raise ValueError("Invalid damaged section")
        if t<0:
            ports[j]=False
        else:
            axial[min(int(t*M),M-1),j]=False
    insertion = np.zeros((M,n))
    cross = []
    if not damage.bridge_lost:
        for t,j,length in plan.bridges():
            station = round(t*M)
            if not np.isclose(station,t*M):
                raise ValueError("Resolve all rail positions with the grid")
            cross.append((grid[station,j],grid[station,j+1],length))
            insertion[min(station,M-1),j:j+2]=phy.through_mult
    if not ports.any() and plan.mode!="dual":
        raise ValueError("No outlet")
    # Outlet stubs and turns have a finite length as well as a fitting loss.
    to = list(grid[0,ports])
    if plan.mode=="dual":
        to+=list(grid[-1,:])
    outcount = len(to)
    i=np.r_[to,grid[:-1,:][axial],[a for a,_,_ in cross]].astype(int)
    j=np.r_[np.full(outcount,grid.size),grid[1:,:][axial],[b for _,b,_ in cross]].astype(int)
    length=np.r_[np.full(outcount,.20),np.full(axial.sum(),dz),[ell for _,_,ell in cross]]
    fitting=np.r_[np.full(outcount,phy.connector_mult),insertion[axial],
                  np.full(len(cross),phy.cross_mult)]
    # Each web has its own transverse pressures. Exchange is limited
    # by an independent porous entry resistance at each crossing.
    sheets = [] if damage.bridge_lost else plan.webs()
    taps = []
    for t in sheets:
        h = round(M*t)
        if not np.isclose(M*t, h):
            raise ValueError("Resolve all web positions")
        taps.extend(grid[h])
    nr=len(taps)
    end=grid.size+nr
    mid=np.arange(grid.size,end).reshape(-1,n)
    j[j==grid.size]=end
    i=np.r_[i,np.asarray(taps,dtype=int)]
    j=np.r_[j,mid.ravel()]
    if phy.area<=0 or phy.retain<=0 or phy.lining<=0:
        raise ValueError("Need a positive contact model")
    # Full system node IDs, with ground last. Start with the tubes.
    rows=np.r_[i,mid[:,:-1].ravel(),ii]
    cols=np.r_[j,mid[:,1:].ravel(),jj]
    return (grid,wt,z,rows,cols,length*phy.length_mult,fitting,fabric,outcount,len(cross),nr)


def tube(q,length,fit):
    return length*(A*q+B*q**3)+fit*C*q*abs(q)


def inverse(dp,length,fit):
    """Invert the smooth monotone pipe law. Positive derivative on both sides."""
    a,b,c=A*length,B*length,C*fit
    norm=abs(dp)
    # Upper bound from the smallest of three individual roots.
    q=np.minimum(norm/a,np.cbrt(norm/b))
    q=np.minimum(q,np.sqrt(norm/np.maximum(c,1e-30)))
    for _ in range(12):
        f=q*(a+q*(c+b*q))-norm
        if abs(f).max()<1.e-9:
            break
        q-=f/(a+q*(2*c+3*b*q))
    else:
        raise ArithmeticError("Tube inversion did not converge")
    return np.copysign(q,dp),1/(a+q*(2*c+3*b*q))


def graph(a,b,k,n):
    mat=coo_matrix((np.r_[k,k,-k,-k],(np.r_[a,b,a,b],np.r_[a,b,b,a])),
                   shape=(n+1,n+1))
    return mat.tocsr()[:n,:n]


@dataclass
class Result:
    p: np.ndarray
    peak: float
    iterations: int
    err: float
    balance: float
    qmax: float
    cross: float
    out: np.ndarray
    max_gradient: float


Q3 = (1.05e-8*np.sqrt(3)-3.81e-9)/1.48e-5*1000  # L/s per m


def media(dp, nt, length, fitting, nr, fabric, plan, phy):
    # Order is tubes, normal transfers, lateral geonet flow, continuous textile.
    q,k=inverse(dp[:nt],length,fitting)
    max_i=0.
    if nr:
        delta=dp[nt:nt+nr]
        a=phy.lining/plan.band
        b=.5*1.2e6/(phy.area*plan.band)**2
        slope=np.sqrt(a*a+4*b*abs(delta))
        z=2*delta/(slope+a)
        q=np.r_[q,z]
        k=np.r_[k,1/slope]
        dz=dp[nt+nr:-len(fabric)]
        scale=plan.n/(AIR_WEIGHT*W)
        g=abs(dz)*scale
        max_i=float(max(g))
        # Ellithy & Zhao Eqs. 5-6. Join the lower curve at i=3.
        h=np.sqrt(np.maximum(g,3.))
        rate=np.where(g<=3,Q3/3*g,(1.05e-8*h-3.81e-9)*1000/1.48e-5)
        dk=np.where(g<=3,Q3/3,1.05e-8*1000/(2*h*1.48e-5))
        q=np.r_[q,np.copysign(rate*plan.band*phy.retain,dz)]
        k=np.r_[k,dk*scale*plan.band*phy.retain]
    return np.r_[q,dp[-len(fabric):]*fabric],np.r_[k,fabric],max_i


def solve(plan, total, damage=Damage(), phy=Physics(), M=30, profile=None):
    """Node pressure at each tube plus an envelope for the inter-tube rise.

    total is the prescribed clean-air feed over 4 x 30.5 m, L/s.
    profile, if supplied, is an array of nonnegative relative fluxes per cell.
    """
    grid,wt,z,a,b,length,fitting,fabric,N,ncross,nr=edges(plan,M,damage,phy)
    nt=len(length)
    n=grid.size+nr
    if total<=0 or not np.isfinite(total):
        raise ValueError("Need a positive flow")
    src=np.ones(grid.shape) if profile is None else np.asarray(profile,dtype=float)
    if src.shape!=grid.shape or src.min()<0 or not np.isfinite(src).all() or src.sum()==0:
        raise ValueError("Bad source map")
    load=src*wt[:,None]
    load*=total/load.sum()
    p=np.zeros(n+1)
    for step in range(40):
        dp=p[a]-p[b]
        q,k,max_i=media(dp,nt,length,fitting,nr,fabric,plan,phy)
        qt=q[:nt]
        r=(np.bincount(a,q,n+1)-np.bincount(b,q,n+1))[:-1]-np.r_[load.ravel(),np.zeros(nr)]
        err=abs(r).max()
        if err < 1e-9*total:
            break
        J=graph(a,b,k,n)
        p[:-1]-=spsolve(J,r)
    else:
        raise ArithmeticError("No network convergence")
    if p.min()<-1e-7 or abs(sum(q[:N])/total-1)>1e-6:
        raise ArithmeticError("Unphysical pressure or mass balance")
    pressure=p[:grid.size].reshape(grid.shape)
    # Local uniform feed over a half-pitch. Exact for equal lanes. Use
    # as a screen when the two neighboring tube pressures are different.
    pitch=W/plan.n
    rise=load/(wt[:,None]*pitch)*pitch**2/(8*1000*phy.theta/AIR_WEIGHT)
    return Result(pressure,float((pressure+rise).max()),step,float(err),
                  float(sum(q[:N])/total-1),float(abs(qt).max()),
                  float(max(abs(qt[-ncross:]))) if ncross else 0.,q[:N],max_i)


def blanket(total, length=L, width=W, both=False):
    """Continuous triaxial geonet reference at low air gradient.

    Integrate the uniform feed, decreasing linearly toward the blind end.
    Report only within the directly supported linear range of Equation 5.
    """
    th=5.1e-9/1.48e-5
    scale=2 if both else 1
    imax=(total/1000)/(width*th*scale)
    if imax>3:
        return np.nan
    return AIR_WEIGHT*imax*length/(2*scale)


if __name__=="__main__":
    print("loss coefficients",A,B,C)
    from time import perf_counter
    start=perf_counter()
    for q in (.15,1.,3.,8.):
        for n in (4,8,16):
            print(q,n,*[round(solve(Layout(n,m,t),q,Damage((0,))).peak,2)
                         for m,t in (("blind",1.),("arc",1.),("bar",.5),
                                     ("bar",1.),("two",1.),("dual",1.))])
        print("geonet",blanket(q),blanket(q,both=True))
    print("s",perf_counter()-start)
