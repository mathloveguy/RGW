"""Replay the synthetic 24-hour heat example with a cyclic storage boundary.

Inputs match the first RGW planning demonstration (a local draft, not in this
repository), which started and ended each day empty: 1 MW_th demand, COP 2.5,
0.8 MW_e import, 8 MWh_th storage, 98% in and out, 0.1% hourly loss, gas at
$50/MWh fuel, 90%, 0.20 t/MWh fuel. Hours 0-11 cost $20/MWh at 0.70 t/MWh;
hours 12-23 cost $90/MWh at 0.10 t/MWh. All synthetic.

The LP solutions are certified by storage.check, and the capped optima are
reproduced in exact arithmetic from the substitution each one uses.
Run from the repository root: python3 projects/industrial-heat/marginal/toy_cyclic.py
"""
import sys
from fractions import Fraction as F
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from storage import Plant, check, dispatch  # noqa: E402

PRICE = np.r_[np.full(12, 20.0), np.full(12, 90.0)]
RATE = np.r_[np.full(12, 700.0), np.full(12, 100.0)]  # kg/MWh_e
GAS_KG = 24 / 0.9 * 200  # gas only: 5,333.3 kg
CAP = 0.7 * GAS_KG       # the example's 30% cut


def solve(cyclic):
    p = Plant(cop=2.5, import_cap=0.8, gas=True, gas_eff=0.9, gas_price=50.0,
              gas_ef=200.0, store=8.0, retention=0.999, cyclic=cyclic)
    free = dispatch(p, PRICE, {"co2": RATE})
    m = free["model"]
    ev = m.emission_vector(RATE)
    x, cert = m.solve(m.cost_vector(PRICE), A_ub=ev[None, :], b_ub=[CAP])
    check(cert, cert["primal"])
    b = m.blocks
    return dict(cost=free["cost"], co2=free["ranges"]["co2"],
                capped_cost=cert["primal"], capped_co2=float(ev @ x),
                capped_gas_heat=0.9 * float(x[b["g"]].sum()),
                capped_charge=float(x[b["c"]].sum()),
                charge_hours=[int(t) for t in np.flatnonzero(x[b["c"]] > 1e-9)],
                discharge_hours=[int(t) for t in np.flatnonzero(x[b["d"]] > 1e-9)])


def exact():
    """Closed forms of the two capped optima, relative to the no-storage
    heat pump (cost $528, 3,840 kg)."""
    need = F(3840) - F(7, 10) * F(24) / F(9, 10) * 200   # 320/3 kg
    dirty, clean = F(700) / F(5, 2), F(100) / F(5, 2)    # kg per MWh_th
    gas = F(200) / F(9, 10)
    # Zero boundary: replace dirty-hour heat pump heat with gas heat.
    h = need / (dirty - gas)
    zero = 528 + h * (F(50) / F(9, 10) - F(20) / F(5, 2))
    # Cyclic: charge in hour 23 (clean), hold one hour, discharge in hour 0.
    eta = F(98, 100) * F(999, 1000) * F(98, 100)
    c = need / (dirty * eta - clean)
    cyc = 528 + c * (F(90) / F(5, 2) - eta * F(20) / F(5, 2))
    return zero, h, cyc, c


def main():
    zero, cyc = solve(False), solve(True)
    z_cost, z_gas, c_cost, c_charge = exact()
    assert abs(zero["capped_cost"] - float(z_cost)) < 1e-6
    assert abs(zero["capped_gas_heat"] - float(z_gas)) < 1e-6
    assert abs(cyc["capped_cost"] - float(c_cost)) < 1e-6
    assert abs(cyc["capped_charge"] - float(c_charge)) < 1e-6
    assert cyc["capped_gas_heat"] < 1e-9
    assert abs(zero["cost"] - cyc["cost"]) < 1e-9
    for name, r in (("empty at start and end", zero), ("cyclic", cyc)):
        lo, hi = r["co2"]
        print(f"{name}: cost-only ${r['cost']:.3f}, {lo/1e3:.6f}-{hi/1e3:.6f} t;"
              f" 30% cap ${r['capped_cost']:.4f}, gas heat"
              f" {r['capped_gas_heat']:.6f} MWh_th, stored"
              f" {r['capped_charge']:.6f} MWh_th in hours {r['charge_hours']},"
              f" out in {r['discharge_hours']}")
    print(f"exact capped costs: {float(z_cost):.4f} and {float(c_cost):.4f};"
          f" cyclic saves {float(z_cost - c_cost):.4f}"
          f" ({float((z_cost - c_cost) / z_cost):.2%})")


if __name__ == "__main__":
    main()
