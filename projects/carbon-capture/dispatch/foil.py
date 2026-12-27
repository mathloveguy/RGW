"""Screen a two-sided Al carrier for the first three package designs."""
import argparse
import csv
from itertools import islice
from math import sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
RHO, CP, K = 2700., 935., 229.  # kg/m3, J/(kg K), W/(m K), see FOIL.md
USD_KG = 2350.716363636364 / 1000
RHO_ACTIVE, CP_ACTIVE = 1000., 1500.


def enthalpy(T):
    """NIST solid Al Shomate integral in kJ/kg, arbitrary reference."""
    t = T / 1000
    return (28.08920*t - 5.414849*t**2/2 + 8.560423*t**3/3
            + 3.427370*t**4/4 + 0.277375/t) / 0.0269815386


def screen(row, gauge_um):
    kg, area, ua, thermal = (float(row[k]) for k in
                             ('kg', 'support_m2', 'installed_UA', 'thermal'))
    depth = kg / (2 * area * RHO_ACTIVE)
    t = gauge_um * 1e-6
    volume = area * t
    mass = RHO * volume
    metal = USD_KG * mass
    budget = 150 * ua
    u = 1000 * ua / area  # W/(m2 K) for both faces combined
    run = sqrt(2 * K * t / u)
    lines = area / (2 * run)
    return dict(case=row['case'], gauge_um=gauge_um, active_kg=kg,
                diameter_um=2*sqrt(5)*depth*1e6, support_m2=area,
                metal_m3=volume, support_L_kg=1000*volume/kg, metal_kg=mass,
                extra_MJ_K=mass*CP/1e6, ballast=mass*CP/(kg*CP_ACTIVE),
                metal_USD=metal, raw_share=metal/budget,
                equivalent_USD_t=thermal*metal/budget,
                u_W_m2K=u, max_run_mm=1000*run, mean_run_mm=1000*run*sqrt(1.5),
                run_10pct_mm=1000*run*sqrt(.1), ideal_sink_km=lines/1000,
                residual_USD_m=(budget-metal)/lines)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('package', type=Path, nargs='?', default=HERE/'package.csv')
    args = cli.parse_args()
    for temp in (27., 34.):
        average = 1000*(enthalpy(418.15)-enthalpy(273.15+temp))/(145-temp)
        print(f'Cp from {temp:g} to 145 C = {average:.3f} J/(kg K)')
    with args.package.open(newline='') as src:
        rows = [screen(row, g) for row in islice(csv.DictReader(src), 3)
                for g in (6, 12, 20)]
    with (HERE/'foil.csv').open('w', newline='') as dest:
        out = csv.DictWriter(dest, fieldnames=rows[0], lineterminator='\n')
        out.writeheader()
        out.writerows({k:round(v, 10) if isinstance(v, float) else v
                       for k,v in row.items()} for row in rows)
