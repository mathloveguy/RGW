"""Finite-rotation cross-check of the force-matched coupon fixture.

Requires building finite.cpp. All contact is against prescribed transverse
heights. Compression springs act vertically on the bottom line, indexed by
undeformed width. No fluid, friction law or rubbing against the shank.
"""
from pathlib import Path
from dataclasses import dataclass
from functools import lru_cache
import ctypes as ct
import numpy as np
from scipy.linalg import cho_factor, cho_solve
from plate import ANGLE, WIDTH, MODULUS, THICKNESS, NU, REFERENCE
from solid import rule


def load_kernel(path):
    lib = ct.CDLL(str(Path(path).resolve()))
    vec = np.ctypeslib.ndpointer(dtype=np.float64,flags="C_CONTIGUOUS")
    ids = np.ctypeslib.ndpointer(dtype=np.int32,flags="C_CONTIGUOUS")
    lib.state.argtypes = ([ct.c_int]*3 + [ids,ids,vec,vec,ct.c_double,ct.c_double]
                          + [vec,vec,vec,ct.c_int,vec])
    lib.state.restype = ct.c_int
    return lib


class Strip:
    def __init__(self, dx, dy, ny, layers):
        nz = len(layers)
        self.plane = 3*(2*nz+1)*2*ny
        table = np.arange(self.plane, dtype=np.int32).reshape(2*nz+1,2*ny,3)
        nodes = np.full((3, 2*ny+1, 2*nz+1), -1, dtype=np.int32)
        for i in range(3):
            nodes[i, 1:] = table[:,::-1,0].T//3 + i*self.plane//3
        self.indices = np.ascontiguousarray([
            nodes[:, 2*i:2*i+3, 2*j:2*j+3].ravel()
            for i in range(ny) for j in range(nz)], dtype=np.int32)
        self.groups = np.tile(np.arange(nz, dtype=np.int32), ny)
        G, V = rule()
        self.grad = np.ascontiguousarray([G * (2/np.array([dx,dy,z])) for z in layers])
        self.vol = np.ascontiguousarray([V*(dx*dy*z/8) for z in layers])

    def evaluate(self, lib, u, E, nu, tangent=True):
        if u.shape != (3,self.plane) or not np.isfinite(u).all():
            raise ValueError("Invalid state")
        dis = np.ascontiguousarray(u,dtype=np.float64)
        out = np.zeros_like(dis)
        A = np.zeros((u.size,u.size) if tangent else (1,1))
        diag = np.zeros(3)
        rc = lib.state(len(self.groups),u.size//3,len(self.grad),self.indices,
                       self.groups,self.grad,self.vol,E,nu,dis,out,A,int(tangent),diag)
        if rc:
            raise ArithmeticError(f"Element error {rc}")
        return out,A,diag


def approach(height, stiffness, target):
    """Solve sum(k max(0, d + h)) = target by deleting unloaded reactions."""
    active = np.ones_like(height, dtype=bool)
    if target<=0 or np.min(stiffness)<=0:
        raise ValueError("Need positive force and stiffness")
    while True:
        k = stiffness * active
        d = (target-k@height)/k.sum()
        new = height+d > 0
        if np.array_equal(active,new):
            return d, k*(height+d), k
        active = new


def eliminate(blocks, contact_k, normal):
    """Stream strip matrices from left to right. Keep one interface active.

    Each new strip brings its own two faces and midpoint. The shared face
    has the greater of both heights, with continuity only to the lower one.
    Solve for both the residual and a unit change in vertical advance.
    """
    past = []
    prev = np.empty((0, 2))
    count = len(contact_k)//2
    for i,(A, rhs, m) in enumerate(blocks):
        side = max(len(prev),m)
        n = side+2*m
        if side == m:
            system = np.zeros((n,n+2),order="F")
            system[:,:n] = A
            system[:,n:] = rhs
        else:
            system = np.zeros((n,n+2),order="F")
            free = np.r_[0:m,side:n]
            system[np.ix_(free,free)] = A
            system[free,n:] = rhs
        if len(prev):
            system[:len(prev),:len(prev)] += prev[:,:-2]
            system[:len(prev),n:] += prev[:,-2:]
        for j,pos in enumerate((0, side, side+m)):
            if j<2 or i==count-1:
                system[pos:pos+3,pos:pos+3] += contact_k[2*i+j]*np.outer(normal,normal)
        cut = side + m
        fr = cho_factor(system[:cut,:cut], lower=True, check_finite=False)
        bridge = cho_solve(fr, system[:cut,cut:], check_finite=False)
        prev = system[cut:,cut:] - system[cut:,:cut] @ bridge
        past.append((m,side,bridge))
    y = cho_solve(cho_factor(prev[:,:-2], check_finite=False), prev[:,-2:],check_finite=False)
    ans = np.zeros((2*count+1, max(row[0] for row in past), 2))
    ans[-1,:len(y)] = y
    for i in reversed(range(len(past))):
        m,side,b = past[i]
        sol = b[:,-2:] - b[:,:m] @ ans[2*i+2,:m]
        ans[2*i,:side] = sol[:side]
        ans[2*i+1,:m] = sol[side:]
    return ans


@dataclass
class Result:
    u: np.ndarray
    d: float
    force: np.ndarray
    gap: np.ndarray
    norm: float
    min_det: float
    peak_strain: float
    iterations: int
    energy: float


class Coupon:
    def __init__(self, lib, section, dx=1., ny=6, nz=(1,1), angle=ANGLE, E=MODULUS,
                 nu=NU, stock_error=0., floor_error=0.):
        self.lib = lib
        self.E, self.nu = float(E), float(nu)
        p = section.plan
        self.x = np.linspace(0., float(WIDTH), 2*round(WIDTH/dx)+1)
        if not np.isclose(self.x[2],dx) or p.lip or min(nz) < 1 or ny <= 0:
            raise ValueError("Invalid mesh")
        bottom = p.floor+floor_error
        t = section.stock+stock_error
        if p.pitch:
            if not (0 < bottom < t and all(np.isclose(round(n/dx), n/dx)
                        for n in (p.pitch,p.groove/2,section.trim))):
                raise ValueError("Require positive thicknesses and conforming mesh")
            thin = (bottom/nz[0],)*nz[0]
            full = thin + ((t-bottom)/nz[1],)*nz[1]
        else:
            thin = full = (t/sum(nz),)*sum(nz)
        xs = self.x[1::2]
        cut = p.thin(xs, np.zeros_like(xs)) | (np.minimum(xs,WIDTH-xs)<section.trim)
        options = {t:Strip(dx,p.length/ny,ny,t) for t in {thin,full}}
        self.cells = [options[thin] if small else options[full] for small in cut]
        self.shape = len(self.x), max(b.plane for b in self.cells)
        self.wt = np.resize([2.,4.],len(self.x))
        self.wt[[0,-1]] = 1
        self.wt *= dx/6
        self.normal = np.array([0.,-np.sin(np.deg2rad(angle)),np.cos(np.deg2rad(angle))])
        self.tangent = np.array([0.,self.normal[2],-self.normal[1]])

    def solve(self, z, load=REFERENCE, spring=3., drag=0., initial=None,
              tol=2.e-7, maxiter=45, trace=False):
        """Newton with line search on potential after eliminating global travel.

        drag is an assumed constant dead tangential line load in N/mm.
        It is independent of the vertical reactions. No Coulomb law.
        """
        target = load*WIDTH
        stiff = spring*self.wt
        applied = drag*self.wt
        u = np.zeros(self.shape) if initial is None else initial.copy()
        if u.shape != self.shape or np.shape(z) != self.x.shape or not np.isfinite(z).all():
            raise ValueError("Invalid profile or displacement")
        for it in range(maxiter):
            h = z - u[:,:3] @ self.normal
            d, f, k = approach(h,stiff,target)
            external = f[:,None]*self.normal + applied[:,None]*self.tangent
            coupling = k[:,None]*self.normal
            r = np.zeros_like(u)
            r[:,:3] = external
            info = []

            def blocks():
                for i, strip in enumerate(self.cells):
                    m = strip.plane
                    region = np.s_[2*i:2*i+3,:m]
                    g,A,diag = strip.evaluate(self.lib,u[region],self.E,self.nu)
                    r[region] -= g
                    info.append(diag)
                    rhs = np.zeros((3,m,2))
                    rhs[:,:,0] = -g
                    sel = 3 if i == len(self.cells)-1 else 2
                    rhs[:sel,:3,0] += external[2*i:2*i+sel]
                    rhs[:sel,:3,1] = coupling[2*i:2*i+sel]
                    yield A, rhs.reshape(3*m,2), m

            step = eliminate(blocks(), k, self.normal)
            energy,min_det,peak = np.array(info).T
            norm = np.linalg.norm(r)
            pot = energy.sum() + .5*(f**2/stiff).sum() - d*target - applied @ (u[:,:3]@self.tangent)
            if trace:
                print(it,"d",round(d,6),"R",f"{norm:.2e}","potential",round(pot,8),
                      "stretch",round(max(peak),6),flush=True)
            if min(min_det)<.5:
                raise ArithmeticError("Invalid deformation gradient")
            if norm<tol:
                return Result(u, d, f, np.maximum(-h-d,0), norm, min(min_det), max(peak),
                              it+1, pot)
            aa, bb = step[:,:,0], step[:,:,1]
            denom = k.sum() - np.sum(coupling*bb[:,:3])
            if denom<1e-9:
                raise ArithmeticError("No restoring force")
            increment = aa + bb*np.sum(coupling*aa[:,:3])/denom
            descent = np.sum(increment*r)
            if descent <= 0:
                raise ArithmeticError("Tangent failed descent")
            for shrink in range(17):
                scale = .5**shrink
                trial = u + increment*scale
                dd, ff, _ = approach(z-trial[:,:3]@self.normal,stiff,target)
                trialpot = .5*(ff**2/stiff).sum() - dd*target - applied @ (trial[:,:3]@self.tangent)
                for i, strip in enumerate(self.cells):
                    _,_,dif = strip.evaluate(self.lib,trial[2*i:2*i+3,:strip.plane],
                                             self.E,self.nu,False)
                    trialpot += dif[0]
                    if dif[1] < .5:
                        trialpot = np.inf
                        break
                if trialpot <= pot - .0001*descent*scale + 1e-12:
                    u = trial
                    break
            else:
                raise ArithmeticError("No acceptable step")
        raise ArithmeticError("Displacement did not converge")


if __name__ == "__main__":
    import sys
    from time import perf_counter
    from design import Spec, Plan
    lib = load_kernel(sys.argv[1])
    for spec in [Spec(Plan(21,6,4,.2),trim=2), Spec(Plan(8),.5)]:
        start = perf_counter()
        cell = Coupon(lib,spec,ny=6)
        state = cell.solve(.2*np.sin(cell.x*2*np.pi/16), trace=True)
        print(spec.key,"gap, um",np.average(state.gap,weights=cell.wt)*1000,
              "time",round(perf_counter()-start,2))
