"""Static trailing edge of an unloaded-width, clamped flexible doctor blade.

Units N and mm. Each x is across the web and y is along the blade.
A Morley plate supplies edge compliance. A unilateral line contact solve
chooses an approach giving equal total vertical load. No fluid removal law.
"""
from dataclasses import dataclass
from functools import lru_cache
import numpy as np
from scipy.linalg import solve
from scipy.sparse.linalg import splu
from skfem import Basis, ElementTriMorley, MeshTri, BilinearForm, asm
from skfem.helpers import dd, ddot, trace

WIDTH = 96
ANGLE = 30.0
MODULUS = 1500.0
NU = .38
THICKNESS = 1.5
REFERENCE = .1


@dataclass(frozen=True)
class Plan:
    length: int = 24
    pitch: int = 0
    groove: int = 0
    floor: float = THICKNESS
    lip: int = 0

    def __post_init__(self):
        if (self.length <= self.lip or self.lip < 0 or self.groove < 0
                or self.pitch < 0 or self.floor <= 0 or self.floor > THICKNESS
                or (self.pitch and (WIDTH % self.pitch or not 0 < self.groove < self.pitch))
                or (not self.pitch and self.groove)):
            raise ValueError("Invalid geometry")

    def thin(self, x, y):
        if not self.pitch:
            return np.zeros_like(x, dtype=bool)
        phase = np.mod(x + .5 * self.pitch, self.pitch) - .5 * self.pitch
        return ((np.abs(phase) < self.groove / 2)
                & (x > self.groove / 2) & (x < WIDTH - self.groove / 2)
                & (y < self.length - self.lip))

    @property
    def code(self):
        if self.pitch:
            return f"L{self.length}-P{self.pitch}-G{self.groove}-T{self.floor:g}-B{self.lip}"
        return f"L{self.length}-plain"


@lru_cache(maxsize=2)
def mesh(length, step):
    nx, ny = round(WIDTH/step), round(length/step)
    if abs(nx*step-WIDTH) > 1e-8 or abs(ny*step-length) > 1e-8:
        raise ValueError("Mesh must tile the blade")
    m = MeshTri.init_tensor(np.linspace(0, WIDTH, nx+1), np.linspace(0, length, ny+1))
    b = Basis(m, ElementTriMorley(), intorder=2)
    clamp = b.get_dofs(lambda p: np.isclose(p[1], 0)).all()
    edge = b.get_dofs(lambda p: np.isclose(p[1], length)).nodal["u"]
    edge = edge[np.argsort(b.doflocs[0, edge])]
    keep = np.setdiff1d(np.arange(b.N), clamp)
    return b, keep, np.searchsorted(keep, edge), b.doflocs[0, edge]


@BilinearForm
def bending(u, v, w):
    return w.rigidity * ((1-w.nu)*ddot(dd(u), dd(v)) + w.nu*trace(dd(u))*trace(dd(v)))


def condense(plan, step=1., E=MODULUS, nu=NU, thickness=THICKNESS, depth_error=0.):
    """Return the normal line flexibility at the edge for unit point forces."""
    if plan.pitch and (not np.isclose((plan.groove/2/step) % 1, 0)
                       or not np.isclose((plan.pitch/step) % 1, 0)
                       or not np.isclose(plan.lip/step % 1, 0)):
        raise ValueError("Resolve the milled transitions with the grid")
    b, keep, edge, x = mesh(plan.length, step)
    xy = b.global_coordinates()
    t = np.where(plan.thin(*xy), plan.floor + depth_error, thickness)
    if t.min() <= 0:
        raise ValueError("Nonpositive thickness")
    D = E*t**3/(12*(1-nu**2))
    K = asm(bending, b, nu=nu, rigidity=D).tocsc()[keep][:, keep]
    lu = splu(K, permc_spec="MMD_AT_PLUS_A")
    response = np.empty((len(x), len(x)))
    for j in range(0, len(x), 12):
        ix = edge[j:j+12]
        load = np.zeros((len(keep), len(ix)), order="F")
        load[ix, np.arange(len(ix))] = 1
        response[:, j:j+len(ix)] = lu.solve(load)[edge, :]
    if np.max(abs(response - response.T)) > 1e-6:
        raise ArithmeticError("Compliance failed reciprocity")
    return x.copy(), (response + response.T)/2


def weights(x):
    return np.diff(np.r_[x[0], (x[1:]+x[:-1])/2, x[-1]])


def vertical(x, response, spring=3., angle=ANGLE, drag=0.):
    """Optional line compliance accounts for local indentation.

    A trailing edge dragged away from the holder sees upward transverse
    components from both normal and tangential contact. No membrane forces.
    """
    s, c = np.sin(np.deg2rad(angle)), np.cos(np.deg2rad(angle))
    if spring <= 0 or c*(c + drag*s) <= 0:
        raise ValueError("Outside trailing edge model")
    return response * (c * (c + drag*s)) + np.diag(1/(spring*weights(x)))


def contact(H, height, force, tol=1e-8):
    """Minimize f'Hf/2-height'f on the nonnegative simplex of sum force.

    Returns upward reactions, clearance and the global vertical advance.
    Bulk removal followed by a feasible line search to maintain f >= 0.
    """
    if force <= 0 or H.shape != (len(height), len(height)) or not np.isfinite(height).all():
        raise ValueError("Bad contact data")
    active = np.ones(len(height), dtype=bool)
    f = np.zeros(len(height))
    feasible = False
    for _ in range(6*len(height)+16):
        ids, = np.where(active)
        M = H[np.ix_(ids, ids)]
        rhs = np.column_stack([height[ids], np.ones(len(ids))])
        a, b = solve(M, rhs, assume_a="pos", check_finite=False).T
        advance = (force-a.sum()) / b.sum()
        candidate = a + advance*b
        negative = candidate < -tol
        if np.any(negative):
            if not feasible:
                active[ids[negative]] = False
            else:
                old = f[ids[negative]]
                steps = old/(old-candidate[negative])
                f[ids] += steps.min()*(candidate - f[ids])
                hit = ids[negative][steps.argmin()]
                active[hit] = False
                f[hit] = 0
            continue
        f[ids] = candidate
        feasible = True
        gap = H @ f - height - advance
        if gap.min() >= -tol:
            if (abs(f.sum() - force) > tol or f.min() < -tol
                    or np.max(abs(gap*f)) > tol):
                raise ArithmeticError("Failed contact check")
            return f, gap, advance
        active[gap.argmin()] = True
    raise ArithmeticError("No feasible contact solution")


if __name__ == "__main__":
    from time import perf_counter
    for g in [Plan(), Plan(24, 8, 4, .25, 0), Plan(24, 16, 4, .5, 1)]:
        for step in [1, .5]:
            start = perf_counter()
            x, C = condense(g, step)
            H = vertical(x, C)
            z = .2*np.sin(x*2*np.pi/32)
            f, gap, travel = contact(H, z, WIDTH*REFERENCE)
            print(g.code, step, f"time {perf_counter()-start:.2f}s",
                  f"gap>20um {np.average(gap>.02,weights=weights(x)):.2%}",
                  f"mean gap {np.average(gap,weights=weights(x)):.4f}",
                  f"peak {max(f/weights(x)):.3f}", f"approach {travel:.3f}")
