"""Cost-optimal heat storage dispatch with a checked optimality certificate.

The LP delivers a fixed hourly heat demand from an electric heat source
(constant or hourly COP), an optional gas boiler and optional thermal storage
with charge, discharge and standing losses. The storage state can be cyclic,
so the last hour feeds the first, or start and end empty.

Every solution is checked without trusting the solver's status: primal
residuals are measured, and the equality duals are turned into a Lagrangian
lower bound over the variable box. A small gap between that bound and the
primal cost certifies optimality up to the gap (weak duality).

Cost optima are often not unique (Cambium prices have ties, e.g. the $0
floor), so emissions are reported as the exact range over all dispatches whose
cost is within a tiny tolerance of the optimum.
"""
from dataclasses import dataclass, replace
from math import fsum

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix


@dataclass(frozen=True)
class Plant:
    demand: object = 1.0          # MW_th, scalar or hourly array
    cop: object = 2.5             # heat out per electricity in, scalar or array
    import_cap: float = 0.8       # MW_e available to the electric heat source
    gas: bool = False             # gas boiler allowed
    gas_eff: float = 0.90         # heat out per fuel in
    gas_price: float = 0.0        # $/MWh fuel
    gas_ef: float = 0.0           # kg CO2e/MWh fuel
    store: float = 0.0            # MWh_th usable capacity, 0 = no storage
    charge: float = 1.0           # MW_th into storage
    discharge: float = 1.0        # MW_th out of storage
    eta_c: float = 0.98
    eta_d: float = 0.98
    retention: float = 0.999      # fraction of the state kept per hour
    cyclic: bool = True           # otherwise empty at start and end
    adder: float = 0.0            # $/MWh_e added to every hourly price


class Model:
    """Sparse LP: variables e, g, c, d, s, each of length T."""

    def __init__(self, plant, T):
        p = plant
        self.p, self.T = p, T
        D = np.broadcast_to(np.asarray(p.demand, float), (T,)).copy()
        cop = np.broadcast_to(np.asarray(p.cop, float), (T,)).copy()
        self.cop = cop
        e, g, c, d, s = (np.arange(k * T, (k + 1) * T) for k in range(5))
        self.blocks = dict(e=e, g=g, c=c, d=d, s=s)
        t = np.arange(T)
        rows, cols, vals = [], [], []

        def add(r, k, v):
            rows.append(r), cols.append(k), vals.append(np.broadcast_to(v, r.shape))

        # Heat balance: cop e + eta_g g - c + d = D.
        add(t, e, cop), add(t, g, p.gas_eff), add(t, c, -1.0), add(t, d, 1.0)
        # Storage: s_t - rho s_{t-1} - eta_c c_t + d_t / eta_d = 0.
        r = T + t
        add(r, s, 1.0), add(r, c, -p.eta_c), add(r, d, 1.0 / p.eta_d)
        prev = (t - 1) % T
        keep = t > 0 if not p.cyclic else np.ones(T, bool)
        add(r[keep], s[prev[keep]], -p.retention)
        self.A = coo_matrix((np.concatenate(vals),
                             (np.concatenate(rows), np.concatenate(cols))),
                            shape=(2 * T, 5 * T)).tocsr()
        self.b = np.r_[D, np.zeros(T)]
        has_store = p.store > 0
        ub = np.r_[np.full(T, p.import_cap),
                   np.full(T, D.max() / p.gas_eff if p.gas else 0.0),
                   np.full(T, p.charge if has_store else 0.0),
                   np.full(T, p.discharge if has_store else 0.0),
                   np.full(T, p.store)]
        if not p.cyclic:
            ub[s[-1]] = 0.0
        self.lb, self.ub = np.zeros(5 * T), ub

    def cost_vector(self, price):
        c = np.zeros(5 * self.T)
        c[self.blocks["e"]] = np.asarray(price, float) + self.p.adder
        c[self.blocks["g"]] = self.p.gas_price
        return c

    def emission_vector(self, rate):
        """rate in kg CO2e per MWh of electricity, hourly."""
        v = np.zeros(5 * self.T)
        v[self.blocks["e"]] = rate
        v[self.blocks["g"]] = self.p.gas_ef
        return v

    def solve(self, obj, A_ub=None, b_ub=None):
        # HiGHS's default feasibility tolerance (1e-7) equals check()'s limit,
        # so a solution on the boundary is re-solved with tighter tolerances.
        for options in ({}, dict(primal_feasibility_tolerance=1e-10,
                                 dual_feasibility_tolerance=1e-10)):
            res = linprog(obj, A_ub=A_ub, b_ub=b_ub, A_eq=self.A, b_eq=self.b,
                          bounds=np.c_[self.lb, self.ub], method="highs",
                          options=options)
            if res.status == 2:
                return None
            if res.status != 0:
                raise RuntimeError(res.message)
            z = None if A_ub is None else res.ineqlin.marginals
            cert = certify(obj, self.A, self.b, self.lb, self.ub, res.x,
                           res.eqlin.marginals, A_ub, b_ub, z)
            if cert["resid_eq"] < 1e-7 and cert["resid_box"] < 1e-7:
                break
        return res.x, cert


def certify(c, A, b, lb, ub, x, y, A_ub=None, b_ub=None, z=None):
    """Return primal residuals and the weak-duality gap for any multipliers.

    For y (equalities) and z <= 0 (rows of A_ub x <= b_ub), the minimum of the
    Lagrangian over the box lb <= x <= ub is a valid lower bound on the LP
    optimum. Nothing here relies on the solver having reached optimality.
    """
    red = c - A.T @ y
    dual = fsum(b * y)
    resid_ub = 0.0
    if A_ub is not None:
        z = np.minimum(np.asarray(z, float), 0.0)
        red = red - A_ub.T @ z
        dual += fsum(np.asarray(b_ub) * z)
        resid_ub = float(max(0.0, np.max(A_ub @ x - b_ub)))
    dual += fsum(np.where(red >= 0, lb * red, ub * red))
    primal = fsum(c * x)
    return dict(
        resid_eq=float(np.max(np.abs(A @ x - b))),
        resid_box=float(max(np.max(lb - x), np.max(x - ub), 0.0)),
        resid_ub=resid_ub, primal=primal, bound=dual, gap=primal - dual)


def check(cert, scale, tol=1e-6):
    """Require feasibility and a gap below tol relative to scale."""
    ok = (cert["resid_eq"] < 1e-7 and cert["resid_box"] < 1e-7
          and cert["resid_ub"] < 1e-6 * max(1.0, scale)
          and cert["gap"] <= tol * max(1.0, abs(scale)))
    if not ok:
        raise AssertionError(f"certificate failed: {cert}")
    return cert


def dispatch(plant, price, rates=None, slack=1e-7, level=None):
    """Cost-optimal dispatch and, per emissions series, its min-max range.

    rates: dict name -> hourly kg/MWh_e. The range covers every feasible
    dispatch with cost <= optimum * (1 + slack); each end is certified.
    level: if given, the final stored heat is fixed at this value, so a
    cyclic plant also starts there.
    """
    price = np.asarray(price, float)
    m = Model(plant, len(price))
    if level is not None:
        last = m.blocks["s"][-1]
        m.lb[last] = m.ub[last] = level
    cvec = m.cost_vector(price)
    x, cert = m.solve(cvec)
    cost = check(cert, abs(cert["primal"]))["primal"]
    out = dict(cost=cost, x=x, model=m, gap=cert["gap"], ranges={})
    cap = cost + slack * max(1.0, abs(cost))
    for name, rate in (rates or {}).items():
        ev = m.emission_vector(np.asarray(rate, float))
        ends = []
        for sign in (1.0, -1.0):
            xe, ce = m.solve(sign * ev, A_ub=cvec[None, :], b_ub=[cap])
            check(ce, abs(ce["primal"]))
            ends.append(fsum(ev * xe))
        out["ranges"][name] = (min(ends), max(ends))
    return out


def summary(out):
    m, x = out["model"], out["x"]
    bl = m.blocks
    return dict(cost=out["cost"], electricity=float(x[bl["e"]].sum()),
                gas_fuel=float(x[bl["g"]].sum()),
                stored_in=float(x[bl["c"]].sum()),
                max_state=float(x[bl["s"]].max()))


__all__ = ["Plant", "Model", "certify", "check", "dispatch", "summary", "replace"]
