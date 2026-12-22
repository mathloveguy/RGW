"""PANDAPIPES-02: one 1 km district-heating pipe, omitted text_k against an explicit ambient temperature.

    python3 check_pandapipes_02_single_pipe.py     (needs pandapipes)
"""
import pandapipes as pp


def run(**kw):
    net = pp.create_empty_network(fluid="water")
    a, b = (pp.create_junction(net, 5, 358.15) for _ in range(2))
    pp.create_ext_grid(net, a, p_bar=5, t_k=358.15)
    pp.create_sink(net, b, 1.0)  # 1 kg/s
    pp.create_pipe(net, a, b, "ISOPLUS_DRE100_STD", 1.0, **kw)
    pp.pipeflow(net, mode="sequential", ambient_temperature=283.15)
    t = net.res_junction.t_k.iloc[1]
    return t, float(net.fluid.get_heat_capacity((358.15 + t) / 2)) * (358.15 - t) / 1e3


print("pandapipes", pp.__version__, "- supply 85 C, ambient 10 C")
for name, kw in (("omitted", {}), ("text_k=None", {"text_k": None}),
                 ("text_k=283.15", {"text_k": 283.15}), ("text_k=0", {"text_k": 0})):
    t, q = run(**kw)
    print(f"{name:14s} outlet {t - 273.15:6.2f} C   heat loss {q:6.2f} kW")
