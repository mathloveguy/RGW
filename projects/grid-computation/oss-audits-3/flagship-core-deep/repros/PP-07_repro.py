"""Reproducer for PP-07: perform_chi2_test/perform_rn_max_test pass calculate_voltage_angles as zero_injection."""
import sys

from pandapower.create import (
    create_buses,
    create_ext_grid,
    create_load,
    create_measurement,
    create_transformer3w,
)
from pandapower.estimation.state_estimation import StateEstimation
from pandapower.network import pandapowerNet
from pandapower.run import runpp


def build_net():
    net = pandapowerNet(name="pp07_aux")
    b0, b1, b2 = create_buses(net, 3, [110.0, 20.0, 10.0])
    create_ext_grid(net, b0, vm_pu=1.0)
    create_transformer3w(net, b0, b1, b2, std_type="63/25/38 MVA 110/20/10 kV")
    create_load(net, b1, p_mw=10.0, q_mvar=2.0)
    create_load(net, b2, p_mw=8.0, q_mvar=1.5)
    runpp(net)
    for b in [b0, b1, b2]:
        create_measurement(net, "v", "bus", float(net.res_bus.at[b, "vm_pu"]), 0.005, int(b))
        create_measurement(net, "p", "bus", float(net.res_bus.at[b, "p_mw"]), 0.1, int(b))
        create_measurement(net, "q", "bus", float(net.res_bus.at[b, "q_mvar"]), 0.1, int(b))
    create_measurement(net, "p", "trafo3w", float(net.res_trafo3w.at[0, "p_hv_mw"]), 0.1, 0, side="hv")
    create_measurement(net, "q", "trafo3w", float(net.res_trafo3w.at[0, "q_hv_mvar"]), 0.1, 0, side="hv")
    return net


def main() -> int:
    net = build_net()
    seen = []
    orig = StateEstimation.estimate

    def spy(self, *args, **kwargs):
        seen.append((args, kwargs))
        return orig(self, *args, **kwargs)

    StateEstimation.estimate = spy
    try:
        se_chi2 = StateEstimation(net)
        se_chi2.perform_chi2_test(calculate_voltage_angles=False)
        n_chi2 = len(se_chi2.solver.r)
        chi2_call = seen[-1]

        se_rn = StateEstimation(net)
        se_rn.perform_rn_max_test(calculate_voltage_angles=False)
        n_rn = len(se_rn.solver.r)
        rn_call = seen[-1]
    finally:
        StateEstimation.estimate = orig

    se_base = StateEstimation(net)
    se_base.estimate(zero_injection=None)
    n_base = len(se_base.solver.r)

    print(f"baseline len(r) (zero_injection=None): {n_base}")
    print(f"perform_chi2_test call={chi2_call}, len(r)={n_chi2}")
    print(f"perform_rn_max_test call={rn_call}, len(r)={n_rn}")

    if n_chi2 != n_base or n_rn != n_base:
        print("FAIL: boolean calculate_voltage_angles leaked into zero_injection, adding phantom measurements.")
        return 1
    print("PASS: no phantom zero-injection measurements injected.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
