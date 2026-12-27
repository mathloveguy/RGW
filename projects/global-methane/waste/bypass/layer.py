"""Two-dimensional finite-volume test of a transverse bypass strip.

Each strip is a finite-width cross-machine conductance in parallel to the
existing sheet. Both use the SAME finite tube apertures. This tests the ideal
local laminate contact limit. No new through holes or second gas manifold.
"""
from dataclasses import dataclass
import math
import numpy as np
from scipy.linalg import solveh_banded
from scipy.sparse.linalg import spsolve
from scipy.sparse import diags
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from flow import A,B,C, AIR_WEIGHT, Q3, W,L,Layout,Physics,Damage,graph,inverse


@dataclass(frozen=True)
class Grid:
    half: int = 2  # intervals from tube to edge of its catchment
    rows: int = 122


@dataclass(frozen=True)
class Challenge:
    feed: float = 3.05  # L/s for a whole strip
    spot: float = 0.    # fraction of all inflow redistributed to a patch
    x: float = 0.
    y: float = .50      # normalized patch location
    sx: float = .4      # standard deviation, m
    sy: float = 2.
    # Effective blockage of fabric along a transverse seam. The pipes
    # spanning the seam remain open unless explicit tube damage is given.
    seam: float = .5
    retain: float = 1.
    # A short additional transverse fabric at the blind end, sharing
    # pressure with the original carrier. No longitudinal enhancement.
    apron: float = 0.
    added_theta: float = 0.
    shield: bool = False   # fitted sleeves obscure all normal intake there


def positions(g):
    if hasattr(g,"spans"):
        return g.spans
    result=[]
    for f in g.webs():
        left=min(max(0.,L*f-g.band/2),L-g.band)
        result.append((left,left+g.band))
    return result


def laplace(a,b,k,N,stride):
    """Symmetric band storage in streamwise order. Node N is ground."""
    band=np.zeros((1+stride,N))
    band[0]=(np.bincount(a,k,N+1)+np.bincount(b,k,N+1))[:N]
    mask=(b<N)
    # All stored pairs use a<b. There is exactly one off-diagonal per pair.
    aa=a[mask]
    band[b[mask]-aa,aa]=-k[mask]
    return band


def input_rate(x,y,wx,wy,feed):
    if not (0<=feed.spot<=1 and feed.feed>0 and feed.sx>0 and feed.sy>0):
        raise ValueError("Invalid feed")
    area=np.outer(wy,wx)
    source=(1-feed.spot)*area/area.sum()
    if feed.spot:
        z2=(y/y[-1]-feed.y)**2*(y[-1]/feed.sy)**2
        r2=(x/W-feed.x)**2*(W/feed.sx)**2
        patch=area*np.exp(-.5*(z2[:,None]+r2))
        source+=feed.spot*patch/patch.sum()
    return source*feed.feed


def band_widths(plan,y,shut):
    cells=np.r_[0,(y[1:]+y[:-1])*.5,y[-1]]
    wt=np.zeros_like(y)
    if not shut:
        for a,b in positions(plan):
            wt+=(np.minimum(cells[1:],b)-np.maximum(cells[:-1],a)).clip(min=0.)
        if np.any(wt>np.diff(cells)+1e-8):
            raise ValueError("Overlapping webs")
        assert np.isclose(wt.sum(),sum(b-a for a,b in positions(plan)))
    return wt


@dataclass
class Report:
    peak: float
    outlet: float
    tap: float
    tube: float
    gradient: float
    residual: float
    error: float
    steps: int
    sheet: np.ndarray
    tube_p: np.ndarray
    power: float
    transfer: float = 0.   # largest local port transfer, L/s/m
    lateral: float = 0.    # largest local cross-channel flow, L/s/m
    flows: tuple = ()     # signed outlet rates, active order only


def solve_grid(plan, damage=Damage(), phy=Physics(), feed=Challenge(), grid=Grid(),
               check_sparse=False, centers=None, separate=None, boundary=None, length=L, back=None, branch=None):
    """Open tubes, no subgrade gas bypass, sealed perimeter except stub outlets."""
    if length<=0 or (length!=L and not hasattr(plan,'spans')):
        raise ValueError('Need physical spans for a partial roll')
    lanes=plan.n
    if min(grid.rows,grid.half,phy.retain,phy.area,phy.lining,phy.theta)<=0:
        raise ValueError("Invalid resolution or medium")
    N=grid.rows+1
    nx=2*grid.half*lanes+1
    stride=nx+lanes
    # Closed transverse channels exchange with the tubes only. Insert their
    # internal nodes at the nearest axial stations. Retain the reference
    # numbering for the open, fully contacting geonet case.
    isolated=separate is not None and not damage.bridge_lost
    paths=positions(plan) if isolated else []
    rows=np.array([round((a+b)*grid.rows/(2*length)) for a,b in paths],dtype=int)
    if len(np.unique(rows))!=len(rows):
        raise ValueError("Resolve the transverse rows separately")
    n=N*stride+len(rows)*lanes
    x,y=np.linspace(0,W,nx),np.linspace(0,length,N)
    gap=np.full(lanes-1,W/lanes)
    if centers is not None:
        centers=np.asarray(centers,dtype=float)
        if (centers.shape!=(lanes,) or not np.isfinite(centers).all()
                or centers[0]<=0 or centers[-1]>=W or np.any(np.diff(centers)<=0)):
            raise ValueError("Need distinct increasing tube centers inside the roll")
        # Preserve the number of unknowns per inter-tube gap. Pair each
        # pipe with its actual position and integrate its Voronoi cell.
        x=np.interp(x,np.r_[0,x[grid.half::2*grid.half],W],np.r_[0,centers,W])
        gap=np.diff(centers)
    dx,dy=np.diff(x),y[1]
    wt_x=np.diff(np.r_[0,(x[1:]+x[:-1])*.5,W])
    wt_y=np.full(N,dy)
    wt_y[[0,-1]]*=.5
    band=band_widths(plan,y,damage.bridge_lost or isolated)
    z=np.arange(N*stride).reshape(N,stride)
    padding=np.zeros(N,dtype=int)
    padding[rows]=lanes
    z+=(np.cumsum(padding)-padding)[:,None]
    sheet,tubes=z[:,:nx],z[:,nx:]
    load=np.zeros(n+1)
    load[sheet]=input_rate(x,y,wt_x,wt_y,feed)
    if boundary is not None:
        conduct=np.zeros(n+1)
        conduct[sheet]=boundary.conductance(wt_x,wt_y)
    active=np.ones((N-1,lanes),bool)
    ports=np.ones(lanes,bool)
    for j,f in [(j,damage.at) for j in damage.lanes]+list(damage.extra):
        if j<0 or j>=lanes or f>1:
            raise ValueError("Bad blockage")
        if f<0:
            ports[j]=False
        else:
            active[min(int(f*grid.rows),grid.rows-1),j]=False
    mid=getattr(plan,"pickup",0.)
    if not math.isclose(mid*grid.rows,round(mid*grid.rows)):
        raise ValueError("Grid must resolve the outlet row")
    feedpoints=tubes[round(mid*grid.rows),ports]
    if plan.mode=="dual":
        keep=np.ones(lanes,dtype=bool)
        keep[list(getattr(damage,"far",()))]=False
        feedpoints=np.r_[feedpoints,tubes[-1,keep]]
    direct=len(feedpoints)
    if branch is not None:
        br=round(grid.rows*branch.at)
        if not 0<br<grid.rows or abs(br-grid.rows*branch.at)>1.e-8 or plan.mode=="dual":
            raise ValueError("Need an internal node for each branch")
        feedpoints=np.r_[feedpoints,tubes[br,list(branch.opened)]]
    no=len(feedpoints)
    if not no:
        raise ValueError("No pressure reference")
    if back is not None:
        back=np.asarray(back,dtype=float)
        if back.shape!=(no,) or not np.isfinite(back).all() or (back<0).any():
            raise ValueError("Invalid receiver pressures")
    nl=int(active.sum())
    # Optional physical cross-pipe. Its losses are independent of the web.
    ia,ib,turns=[],[],[]
    added=np.zeros(active.shape)
    if not damage.bridge_lost:
        options=(plan.routed() if hasattr(plan,"routed") else
                 ((f,i,i+1,d*gap[i]*lanes/W) for f,i,d in plan.bridges()))
        for f,i,j,length in options:
            r=round(f*grid.rows)
            ia.append(tubes[r,i])
            ib.append(tubes[r,j])
            turns.append(length)
            added[min(r,grid.rows-1),[i,j]]=phy.through_mult
    li=phy.length_mult*np.r_[np.full(no,.2),np.full(nl,dy),turns]
    joints=np.r_[np.full(no,phy.connector_mult),added[active],np.full(len(turns),phy.cross_mult)]
    if branch is not None:
        # Extra losses in the two straight segments straddling the
        # window. The non-collecting 64 mm duct consumes tube length.
        extra=np.zeros(active.shape)
        extra[br-1:br+1]=.5
        li[no:no+nl]+=phy.length_mult*branch.width*extra[active]
        joints[no:no+nl]+=branch.run_k*extra[active]
        joints[direct:no]+=branch.orifice/C
    tube_a=np.r_[feedpoints,tubes[:-1][active],np.array(ia,dtype=int)]
    tube_b=np.r_[np.full(no,n),tubes[1:][active],np.array(ib,dtype=int)]
    # Ordered flow paths are tubes, shared perforations, y fabric, x laminate.
    taps=sheet[:,grid.half::2*grid.half]
    open_width=wt_y
    if feed.shield:
        open_width=wt_y-band_widths(plan,y,False)
    opened=open_width>1.e-9
    a=np.r_[tube_a,taps[opened].ravel(),sheet[:-1].ravel(),sheet[:,:-1].ravel()]
    b=np.r_[tube_b,tubes[opened].ravel(),sheet[1:].ravel(),sheet[:,1:].ravel()]
    nt=len(li)
    normal=nt+opened.sum()*lanes
    a0=normal
    ext=None
    if paths:
        ext=separate.connect(tubes,rows,paths,gap,damage,grid)
        a=np.r_[a[:normal],ext.a,a[normal:]]
        b=np.r_[b[:normal],ext.b,b[normal:]]
        a0+=len(ext.a)
    a1=a0+grid.rows*nx
    # At q L/s through Cd*A square mm the equivalent open-area speed is 1000 q/A.
    visc=np.repeat(phy.lining/open_width[opened],lanes)
    orifice=np.repeat(.6e6/(phy.area*open_width[opened])**2,lanes)
    permeance=1000*phy.theta/AIR_WEIGHT
    ky=np.tile(permeance*wt_x/dy,(N-1,1))
    ky[min(int(feed.seam*grid.rows),grid.rows-1)]*=feed.retain
    gx=(permeance*wt_y[:,None]/dx).ravel()
    if feed.apron or feed.added_theta:
        if not (0<=feed.apron<=length and feed.added_theta>=0):
            raise ValueError("Invalid second textile")
        limits=np.r_[0,(y[1:]+y[:-1])*.5,length]
        contact=np.diff(np.maximum(limits,length-feed.apron))
        gx+=(1000*feed.added_theta/AIR_WEIGHT*contact[:,None]/dx).ravel()
    cross=np.repeat(band*phy.retain,nx-1)
    idx=np.flatnonzero(cross>0.)
    unit=1/(dx[idx%(nx-1)]*AIR_WEIGHT)
    k=np.zeros(len(a))
    k[a0:a1]=ky.ravel()
    k[a1:]=gx
    p=np.zeros(n+1)
    q=np.empty_like(k)
    peak_i=0.
    floating=np.empty(0,dtype=int)
    if not opened.all():
        # A fully shielded, crushed, isolated stub has neither flow nor a
        # unique pressure. Choose a datum without adding a leak to the sheet.
        connectivity=coo_matrix((np.ones(len(a)),(a,b)),shape=(n+1,n+1))
        count,ids=connected_components(connectivity,directed=False)
        if count>1:
            if np.any(ids[sheet]!=ids[n]):
                raise ValueError("A source has no path to collection")
            floating=np.unique(ids,return_index=True)[1]
            floating=floating[ids[floating]!=ids[n]]
    if check_sparse:
        assert np.all(a<b) and np.unique(a*(n+1)+b).size==a.size
    for it in range(48):
        delta=p[a]-p[b]
        if back is not None:
            delta[:no]-=back
        q[:nt],k[:nt]=inverse(delta[:nt],li,joints)
        jump=delta[nt:normal]
        root=np.sqrt(visc**2+4*orifice*abs(jump))
        q[nt:normal]=2*jump/(visc+root)
        k[nt:normal]=1/root
        if ext:
            drop=delta[normal:a0]
            rt=np.sqrt(ext.lin**2+4*ext.sq*abs(drop))
            q[normal:a0]=2*drop/(ext.lin+rt)
            k[normal:a0]=1/rt
        q[a0:a1]=k[a0:a1]*delta[a0:a1]
        q[a1:]=gx*delta[a1:]
        if len(idx):
            v=delta[a1+idx]
            i=abs(v)*unit
            peak_i=float(i.max())
            pwr=np.sqrt(np.maximum(i,3.))
            rate=np.where(i<=3,Q3*i/3,(1.05e-8*pwr-3.81e-9)*1000/1.48e-5)
            slope=np.where(i<=3,Q3/3,1.05e-8*1000/(2*1.48e-5*pwr))
            q[a1+idx]+=np.copysign(cross[idx]*rate,v)
            k[a1+idx]=gx[idx]+cross[idx]*slope*unit
        r=(np.bincount(a,q,n+1)-np.bincount(b,q,n+1)-load)[:-1]
        if boundary is not None:
            flux=conduct*(p-boundary.reference)
            r+=flux[:-1]
        resid=max(abs(r.min()),abs(r.max()))
        if resid<2.e-10*feed.feed:
            break
        matrix=laplace(a,b,k,n,stride+lanes if ext else stride)
        if len(floating):
            matrix[0,floating]+=1.
        if boundary is not None:
            matrix[0]+=conduct[:-1]
        step=solveh_banded(matrix,r,lower=True,check_finite=False,overwrite_ab=True)
        if check_sparse:
            M=graph(a,b,k,n)
            if len(floating):
                M+=diags(np.bincount(floating,minlength=n).astype(float))
            if boundary is not None:
                M+=diags(conduct[:-1])
            check=spsolve(M,r)
            np.testing.assert_allclose(step,check,atol=1.e-6,rtol=1.e-6)
        p[:-1]-=step
    else:
        raise ArithmeticError("Nodal mass balance did not converge")
    net=load if boundary is None else load-flux
    error=abs((q[:no].sum()-net.sum())/feed.feed)
    dissipated=delta@q
    dissipation=dissipated+(back@q[:no] if back is not None else 0.)
    if (error>1.e-6 or p.min()<-1e-7 or
            abs(dissipation-p@net)>max(1.e-7,dissipation*1.e-6)):
        raise ArithmeticError("Block failed flow or work balance")
    if boundary is not None:
        boundary.track(a,b,q,load,flux)
    transfer=lateral=0.
    if ext:
        unit_flow=abs(q[normal:a0])/ext.width
        transfer=float(unit_flow[:ext.count].max())
        lateral=float(unit_flow[ext.count:].max())
    return Report(float(p[sheet].max()),float(q[:no].max()),float(abs(jump).max()),
                  float(abs(q[:nt]).max()),peak_i,resid,error,it,p[sheet],p[tubes],
                  float(dissipation*.001),transfer,lateral,tuple(q[:no]))


if __name__=="__main__":
    from time import perf_counter
    for g in (Layout(12),Layout(8,"tail",.5,.6),Layout(8,"spaced",1.,.8),Layout(7,"dual")):
        for mesh in (Grid(1,60),Grid(2,120),Grid(3,240)):
            t=perf_counter()
            ans=solve_grid(g,Damage((0,)),grid=mesh,check_sparse=mesh.rows==60)
            print(g.n,g.mode,mesh,round(ans.peak,3),round(ans.tap,2),ans.steps,
                  round(perf_counter()-t,3),flush=True)
