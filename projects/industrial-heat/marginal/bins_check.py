"""Do monthly bins change the CEMS-based results of cems_mef.py?

Repeats the CEMS footprints with 12 months x 24 hours of bins instead of two
seasons, for both regressions (hourly changes and levels), on Cambium 2025
prices and, for MISO and NYISO, on observed prices (observed_dispatch.py).

Run from the repository root, with the inputs of observed_inputs.csv in DIR,
the Cambium cache in DIR/cambium and the derived price files in DIR. Name
regions after the folder to run only those:
    cd DIR && python3 .../marginal/bins_check.py .../marginal [REGION ...]
"""
import sys
from datetime import datetime, timedelta
import numpy as np
sys.path.insert(0, sys.argv[1])
from cems_mef import read_campd
from fetch_cambium import load
from storage import dispatch, replace
from cambium_test import plants
from observed_dispatch import prices

def tables(tot):
    ch, lv = {}, {}
    for t, (g, e) in tot.items():
        lv.setdefault((t.month, t.hour), []).append((g, e))
        p = tot.get(t - timedelta(hours=1))
        if p is not None:
            ch.setdefault((t.month, t.hour), []).append((g - p[0], e - p[1]))
    f = lambda b: {k: np.polyfit(*np.array(v).T, 1)[0] * 1000 for k, v in b.items()}
    return f(ch), f(lv)

def hourly(tab):
    s = datetime(2023, 1, 1)
    return np.array([tab[((s + timedelta(hours=h)).month, h % 24)] for h in range(8760)])

base = plants(2025, 5.0)["E"]
MISO, NYISO = "miso_hubs_2025.csv", "nyiso_zones_2025.csv"
cases = [("SERTP", ["ga", "al"], {"AL": 1}, None), ("MISO South", ["la", "ar"], {}, (MISO, "LOUISIANA.HUB", -1)),
         ("PJM East", ["pa", "nj", "md", "de"], {}, None), ("MISO Central", ["in"], {}, (MISO, "INDIANA.HUB", 0)),
         ("NYISO", ["ny"], {}, (NYISO, "N.Y.C.", 0)), ("FRCC", ["fl"], {}, None),
         ("ISONE", ["ct", "ma", "me", "nh", "ri", "vt"], {}, None), ("PJM West", ["oh", "wv"], {}, None)]
only = sys.argv[2:]
for region, st, shift, hub in cases:
    if only and region not in only:
        continue
    tot, _, _ = read_campd([f"emissions-hourly-2025-{s}.csv" for s in st], shift)
    ch, lv = tables(tot)
    rates = {"changes": hourly(ch), "levels": hourly(lv)}
    srcs = [("Cambium price", np.array(load("cambium", region, 2025, "energy_cost_enduse")))]
    if hub: srcs.append((hub[1], prices(hub[0], hub[1], 2025, hub[2])))
    for name, price in srcs:
        off = dispatch(replace(base, store=0.0), price, rates); on = dispatch(base, price, rates)
        e = off["model"].blocks["e"]; extra = (on["x"][e].sum() / off["x"][e].sum() - 1) * 100
        out = []
        for k in rates:
            ref = sum(off["ranges"][k]) / 2; lo, hi = on["ranges"][k]
            out.append(f"{k} {(lo-ref)/ref*100:+.2f}..{(hi-ref)/ref*100:+.2f}%")
        print(f"{region} [{name}] monthly bins: extra {extra:+.2f}%; " + "; ".join(out))
