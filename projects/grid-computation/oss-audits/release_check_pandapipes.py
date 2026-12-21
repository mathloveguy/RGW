#!/usr/bin/env python3
"""PANDAPIPES-02 against the released package (pandapipes 0.18.0 from PyPI).

One heated pipe, three ways of specifying its ambient temperature:

  a. create_pipe(..., std_type) with text_k omitted;
  b. create_pipe(..., std_type, text_k=<net ambient>) given explicitly;
  c. create_pipe_from_parameters(...) with the same diameters and heat transfer
     coefficient and text_k omitted.

The docstring of create_pipe says an omitted text_k "will be set equal to the
net ambient temperature". If that holds, a, b and c give the same heat loss.

Setup used on 21 December 2026 (Python 3.12):
    python3.12 -m venv venv && . venv/bin/activate && pip install pandapipes==0.18.0

Exit status 0 when (a) differs from (b) and (c), and (b) equals (c), as recorded.
"""
import sys

import numpy as np
import pandapipes as pp

AMBIENT_K = 283.15   # 10 degC soil
SUPPLY_K = 358.15    # 85 degC
MDOT = 1.0           # kg/s
LENGTH_KM = 1.0
STD = "ISOPLUS_DRE100_STD"


def one_pipe(kind):
    net = pp.create_empty_network(fluid="water")
    j0 = pp.create_junction(net, pn_bar=5.0, tfluid_k=SUPPLY_K)
    j1 = pp.create_junction(net, pn_bar=5.0, tfluid_k=SUPPLY_K)
    pp.create_ext_grid(net, j0, p_bar=5.0, t_k=SUPPLY_K)
    if kind == "a":
        pp.create_pipe(net, j0, j1, std_type=STD, length_km=LENGTH_KM)
    elif kind == "b":
        pp.create_pipe(net, j0, j1, std_type=STD, length_km=LENGTH_KM, text_k=AMBIENT_K)
    else:
        ref = pp.create_empty_network(fluid="water")
        a0 = pp.create_junction(ref, pn_bar=5.0, tfluid_k=SUPPLY_K)
        a1 = pp.create_junction(ref, pn_bar=5.0, tfluid_k=SUPPLY_K)
        pp.create_pipe(ref, a0, a1, std_type=STD, length_km=LENGTH_KM)
        row = ref.pipe.iloc[0]
        pp.create_pipe_from_parameters(
            net, j0, j1, length_km=LENGTH_KM,
            inner_diameter_mm=row.inner_diameter_mm, outer_diameter_mm=row.outer_diameter_mm,
            k_mm=row.k_mm, u_w_per_m2k=row.u_w_per_m2k)
    pp.create_sink(net, j1, mdot_kg_per_s=MDOT)
    pp.pipeflow(net, mode="sequential", ambient_temperature=AMBIENT_K)
    t_out = float(net.res_junction.t_k.iloc[1])
    cp = 4180.0  # J/(kg K), only to express the temperature drop as power
    return {
        "stored_text_k": net.pipe.text_k.iloc[0],
        "u_w_per_m2k": float(net.pipe.u_w_per_m2k.iloc[0]),
        "t_out_c": t_out - 273.15,
        "loss_kw_approx": MDOT * cp * (SUPPLY_K - t_out) / 1e3,
    }


def text_k_defaults():
    import ast
    import pandapipes.create as create
    tree = ast.parse(open(create.__file__).read())
    out = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in (
                "create_pipe", "create_pipes", "create_pipe_from_parameters", "create_pipes_from_parameters"):
            args = node.args.args
            defs = dict(zip([a.arg for a in args[len(args) - len(node.args.defaults):]], node.args.defaults))
            out[node.name] = ast.literal_eval(defs["text_k"])
    return out


def main():
    print(f"pandapipes {pp.__version__}")
    # Read defaults from the installed source: two constructors sit behind a
    # deprecation wrapper that hides their signature.
    defaults = text_k_defaults()
    sig = defaults.pop("create_pipe")
    sibs = defaults
    print(f"default text_k: create_pipe = {sig!r}; " + "; ".join(f"{k} = {v!r}" for k, v in sibs.items()))
    doc = pp.create_pipe.__doc__ or ""
    line = next((ln.strip() for ln in doc.splitlines() if ":type text_k:" in ln), "")
    print(f"create_pipe docstring: {line}")

    res = {k: one_pipe(k) for k in "abc"}
    labels = {"a": "create_pipe, text_k omitted",
              "b": f"create_pipe, text_k={AMBIENT_K}",
              "c": "create_pipe_from_parameters, text_k omitted"}
    print(f"\n{STD}, {LENGTH_KM} km, {MDOT} kg/s at {SUPPLY_K - 273.15:.0f} degC, "
          f"pipeflow(ambient_temperature={AMBIENT_K})")
    for k, r in res.items():
        print(f"  {k}. {labels[k]:<45} stored text_k = {r['stored_text_k']!s:<7} "
              f"u = {r['u_w_per_m2k']:.4f} W/m2K  outlet = {r['t_out_c']:.4f} degC  "
              f"loss ~ {r['loss_kw_approx']:.3f} kW")
    ratio = res["a"]["loss_kw_approx"] / res["b"]["loss_kw_approx"]
    print(f"  omitted / explicit loss ratio = {ratio:.4f}")

    ok = (sig == 0 and all(v is None for v in sibs.values())
          and not np.isclose(res["a"]["t_out_c"], res["b"]["t_out_c"], atol=1e-6)
          and np.isclose(res["b"]["t_out_c"], res["c"]["t_out_c"], atol=1e-9))
    print("\nrelease behaviour as recorded" if ok else "\nrelease behaviour differs from the record")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
