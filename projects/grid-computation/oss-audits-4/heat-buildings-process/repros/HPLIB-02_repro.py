"""Standalone reproducer for HPLIB-02:
hplib.simulate() and HeatPump.simulate() explicitly document pandas.Series
inputs (and merged PR #9 claimed Series support), yet check
`isinstance(..., np.ndarray)` everywhere, crashing with
ValueError: The truth value of a Series is ambiguous.

Target: FZJ-IEK3-VSA/hplib @ 125c2ef6c3fc38043368daac1352557fd2a90106
File: hplib/hplib.py:289-376,506-593
Exits 1 on unpatched HEAD, 0 when patched.
"""
import sys
import numpy as np
import pandas as pd
import hplib.hplib as hpl


def main() -> int:
    params = hpl.get_parameters("Generic_average", group_id=1, t_in=-7, t_out=52, p_th=10000)
    t_in = pd.Series([-7.0, 2.0, 7.0])
    t_sec = pd.Series([30.0, 30.0, 30.0])
    t_amb = pd.Series([-7.0, 2.0, 7.0])

    ref = hpl.simulate(t_in.to_numpy(), t_sec.to_numpy(), params, t_amb.to_numpy())
    fn_ok = False
    cls_ok = False
    try:
        res_fn = hpl.simulate(t_in, t_sec, params, t_amb)
        fn_ok = np.allclose(res_fn["COP"].iloc[0], ref["COP"].iloc[0]) and np.allclose(res_fn["P_th"].iloc[0], ref["P_th"].iloc[0])
        print(f"hpl.simulate(Series): OK, COP={np.round(res_fn['COP'].iloc[0], 3)}")
    except ValueError as exc:
        print(f"hpl.simulate(Series): CRASHED ValueError: {exc}")

    try:
        res_cls = hpl.HeatPump(params).simulate(t_in, t_sec, t_amb)
        cls_ok = np.allclose(res_cls["COP"], ref["COP"].iloc[0]) and np.allclose(res_cls["P_th"], ref["P_th"].iloc[0])
        print(f"HeatPump.simulate(Series): OK, COP={np.round(res_cls['COP'], 3)}")
    except ValueError as exc:
        print(f"HeatPump.simulate(Series): CRASHED ValueError: {exc}")

    ok = fn_ok and cls_ok
    print(f"PASS={ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
