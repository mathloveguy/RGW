"""Independent 3D small-strain elastic check for a grooved trailing edge.

Full integration, 27-node rectangular bricks. A strip is assembled between
two stations across the width. Schur complements retain both end faces and
the entire line of contact. Assemble repeated strips by joining faces, with
the overhang traction-free where the step in thickness occurs. No plate
kinematics, Bernoulli assumption or special-purpose FE library is required.
"""
from dataclasses import dataclass
from functools import lru_cache
import numpy as np
from scipy.linalg import cho_factor, cho_solve
from plate import WIDTH, ANGLE, MODULUS, NU, THICKNESS


@lru_cache(maxsize=1)
def rule():
    x, w = np.polynomial.legendre.leggauss(3)
    value = np.column_stack((x*(x-1)/2, 1-x*x, x*(x+1)/2))
    deriv = np.column_stack((x-.5, -2*x, x+.5))

    def tensor(a, b, c):
        return np.kron(np.kron(a, b), c)

    grad = np.stack([tensor(deriv, value, value), tensor(value, deriv, value),
                     tensor(value, value, deriv)], axis=2)
    return grad, tensor(w, w, w)


@lru_cache(maxsize=24)
def brick(dx, dy, dz, E=MODULUS, nu=NU):
    # Local order x, y, z, component, with the final index varying fastest.
    dims = np.array([dx, dy, dz])
    ref, weights = rule()
    grad = ref * (2/dims)
    V = weights * (dx*dy*dz/8)
    mu, la = E/(2*(1+nu)), E*nu/((1+nu)*(1-2*nu))
    # U[i,a,j,b] = integral dN_i/dx_a * dN_j/dx_b
    d = grad.reshape(27, 81)
    U = (d.T @ (V[:, None]*d)).reshape(27, 3, 27, 3)
    K = la*U + mu*U.swapaxes(1, 3) + mu*np.einsum("iaja,bc->ibjc", U, np.eye(3))
    return K.reshape(81, 81), grad, V


def reduce(K, n):
    """Return reduced stiffness and displacements of eliminated nodes per retained DOF."""
    A, B, D = K[:n, :n], K[:n, n:], K[n:, n:]
    restore = -cho_solve(cho_factor(D, check_finite=False), B.T, check_finite=False)
    C = A + B @ restore
    return (C + C.T)/2, restore


@dataclass
class Block:
    intervals: int
    left: int
    right: int
    K: np.ndarray
    restore: np.ndarray
    children: tuple = ()

    @property
    def n(self):
        return len(self.K)

    def edge(self):
        return np.r_[0:3, self.left:self.n-self.right, self.n-self.right:self.n-self.right+3]

    def join(self, other):
        a, b = self, other
        n = a.n-a.right + b.n-b.left + 3
        total = n + max(a.right, b.left) - 3
        split = a.n-a.right
        common = np.r_[split:split+3, n:total]
        ia = np.r_[0:split, common[:a.right]]
        ib = np.r_[common[:b.left], split+3:n]
        K = np.zeros((total, total))
        K[np.ix_(ia, ia)] += a.K
        K[np.ix_(ib, ib)] += b.K
        reduced, T = reduce(K, n)
        return Block(a.intervals+b.intervals, a.left, b.right, reduced, T,
                     ((a, ia), (b, ib)))

    def fields(self, displacement):
        """Rebuild each strip in x order at a given boundary displacement."""
        all_u = np.r_[displacement, self.restore @ displacement]
        if not self.children:
            yield all_u
        for child, idx in self.children:
            yield from child.fields(all_u[idx])


def stack(ny, nz):
    """A strip comprises ny by nz bricks. Hold y=0 fixed.

    Each end face is ordered by z, then decreasing y. The bottom contact
    corner thus occupies the first triplet, including at thickness steps.
    """
    plane = 2*ny * (2*nz+1) * 3
    raw = np.arange(3*plane).reshape(3, 2*nz+1, 2*ny, 3)
    # Move all but first triplet of middle plane to end of vector.
    indices = np.r_[0:plane+3, 2*plane:3*plane, plane+3:2*plane]
    nodes = np.full((3, 2*ny+1, 2*nz+1, 3), -1, dtype=int)
    nodes[:, 1:] = np.argsort(indices)[raw].transpose(0, 2, 1, 3)[:, ::-1]
    return plane, nodes


def strip(dx, length, ny, layers, E, nu):
    plane, nodes = stack(ny, len(layers))
    K = np.zeros((plane*3, plane*3))
    dy = length/ny
    for j, dz in enumerate(layers):
        k, _, _ = brick(dx, dy, dz, E, nu)
        for i in range(ny):
            u = nodes[:, 2*i:2*i+3, 2*j:2*j+3].ravel()
            ix = np.where(u >= 0)[0]
            K[np.ix_(u[ix], u[ix])] += k[np.ix_(ix, ix)]
    K, T = reduce(K, 2*plane+3)
    return Block(2, plane, plane, K, T)


@dataclass
class Assembly:
    root: Block
    ys: int
    dx: float
    length: float
    layers: list
    E: float
    nu: float

    def boundary(self, angle=ANGLE, drag=0.):
        """Force and observation on the coplanar, lower downstream edge."""
        n = self.root.intervals+1
        x = np.linspace(0, self.dx*(n-1)/2, n)
        wt = np.resize([2.,4.], n)
        wt[[0,-1]] = 1.
        wt *= self.dx/6
        tip = self.root.edge().reshape(n,3)
        assert np.isclose(wt.sum(), x[-1]) and len(np.unique(tip)) == 3*n
        c, s = np.cos(np.deg2rad(angle)), np.sin(np.deg2rad(angle))
        normal = np.array([0., -s, c])
        traction = normal + drag*np.array([0., c, s])
        force = np.zeros((self.root.n, n))
        force[tip, np.arange(n)[:, None]] = traction
        u = cho_solve(cho_factor(self.root.K), force)
        C = np.einsum("ijk,j->ik", u[tip], normal)
        if drag == 0:
            if np.max(abs(C-C.T)) > 1e-7:
                raise ArithmeticError("Reciprocity failed")
            C = (C+C.T)/2
        return x, wt, C, u

    def strains(self, u):
        """Gauss-point strain tensors and volume weights for one displacement."""
        dy = self.length/self.ys
        for l, (layers, dis) in enumerate(zip(self.layers, self.root.fields(u), strict=True)):
            _, nodes = stack(self.ys, len(layers))
            field = np.r_[dis, 0.][nodes]
            for j, dz in enumerate(layers):
                _, G, volume = brick(self.dx, dy, dz, self.E, self.nu)
                A = np.stack([field[:, 2*i:2*i+3, 2*j:2*j+3].reshape(27, 3)
                              for i in range(self.ys)])
                grad = np.einsum("qij,eik->eqjk", G, A, optimize=True)
                yield l, j, .5*(grad + grad.swapaxes(2,3)), volume


def assemble(plan, dx=1., ny=8, nz=(1,1), E=MODULUS, nu=NU, thickness=THICKNESS,
             floor_error=0., width=WIDTH, pattern=None):
    """Uniform or grooved sheet with the same flat face for all strips.

    nz gives the number of elements through the floor, then the rib portion.
    A plain comparator uses their sum. Profile entries are thicknesses,
    with shared z levels from the lower face up to the common height.
    """
    if plan.lip or not np.isclose(width/dx, round(width/dx)) or min(nz)<1:
        raise ValueError("This model requires lengthwise uniform strips")
    if plan.pitch and not np.isclose(plan.groove/2/dx, round(plan.groove/2/dx)):
        raise ValueError("Resolve both edges of grooves")
    samples = (np.arange(round(width/dx))+.5)*dx
    if pattern is None:
        pattern = plan.thin(samples, np.zeros_like(samples))
    if len(pattern) != len(samples):
        raise ValueError("Bad width profile")
    if np.any(pattern):
        floor = plan.floor + floor_error
        if not 0 < floor < thickness:
            raise ValueError("Floor thickness out of range")
        web = (floor/nz[0],)*nz[0]
        full = web + ((thickness-floor)/nz[1],)*nz[1]
    else:
        web = full = (thickness/sum(nz),)*sum(nz)
    layers = [web if thin else full for thin in pattern]

    @lru_cache(maxsize=None)
    def build(seq):
        if len(seq) == 1:
            return strip(dx, plan.length, ny, seq[0], E, nu)
        mid = len(seq)//2
        return build(seq[:mid]).join(build(seq[mid:]))

    root = build(tuple(layers))
    build.cache_clear()
    return Assembly(root, ny, dx, plan.length, layers, E, nu)


if __name__ == "__main__":
    from plate import Plan, contact
    from time import perf_counter
    for plan in (Plan(18), Plan(18, 8,4,.25)):
        start = perf_counter()
        a = assemble(plan)
        x, wt, C, U = a.boundary()
        f, gap, travel = contact(C+np.diag(1/(3*wt)), .2*np.sin(x*2*np.pi/32), .10*WIDTH)
        print(plan.code, "s", round(perf_counter()-start,2), "mean gap", np.average(gap,weights=wt),
              "peak", max(f/wt), "travel", travel, "symmetry", np.max(abs(C-C[::-1,::-1])))
        max_strain, vol, work = 0, 0, 0
        for _, _, strain, dv in a.strains(U @ f):
            vol += len(strain)*sum(dv)
            work += np.sum(MODULUS/(1+NU) * dv * (np.sum(strain**2, axis=(2,3))
                           + NU/(1-2*NU)*np.trace(strain,axis1=2,axis2=3)**2))
            max_strain = max(max_strain,np.max(abs(np.linalg.eigvalsh(strain))))
        print("peak |strain|", max_strain, "vol", vol, "work",work, "expected", f @ C @ f)
