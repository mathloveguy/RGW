"""Numbers in REFUELEU.md. Run: python3 -I refueleu.py (standard library only, no network).

RUN holds the output of a run made on 25 December 2026 with PyNeats NEATSFuel, pycontrails
Emissions and CoCiP: `main` f7502fe (pycontrails 0.60.2) and `dev` 681829f (pycontrails 0.65.0).
Made-up weather: ice-supersaturated layer 200-275 hPa at RHi 1.1, 1.2, 1.3, steady 20 m/s wind,
no vertical motion, no natural cirrus, simple day-night sunlight. One 90-minute flight at 10,900 m
from 03:00 (contrails run into daylight) or 15:00 (contrails run into night). The script cannot
repeat that run; it recomputes the summaries, and the `main` correction for measured engines from
the formula in pycontrails 0.60.2 (models/emissions/nvpm.py, _template_saf_reduction).
"""
from math import exp

# (branch, aircraft, hydrogen wt%): (thrust setting, nvPM number per kg fuel,
#   contrail energy forcing in J for [1.1@03h, 1.1@15h, 1.2@03h, 1.2@15h, 1.3@03h, 1.3@15h])
RUN = {
    ('main', 'A320', 13.4): (0.51, 4.342e+14, [-1.91e+13, 2.29e+13, -1.60e+13, 3.72e+13, -1.29e+13, 4.61e+13]),
    ('main', 'A320', 13.79): (0.51, 3.191e+14, [-1.64e+13, 2.26e+13, -1.39e+13, 3.62e+13, -1.16e+13, 4.33e+13]),
    ('main', 'A320', 14.1): (0.51, 2.091e+14, [-1.36e+13, 2.08e+13, -1.16e+13, 3.42e+13, -1.12e+13, 3.73e+13]),
    ('main', 'A320', 14.5): (0.51, 1.221e+14, [-1.03e+13, 1.92e+13, -9.91e+12, 2.96e+13, -1.02e+13, 2.88e+13]),
    ('main', 'B738', 13.4): (0.47, 1.260e+15, [-2.81e+13, 2.47e+13, -2.63e+13, 3.99e+13, -2.12e+13, 5.01e+13]),
    ('main', 'B738', 13.79): (0.47, 1.260e+15, [-2.81e+13, 2.47e+13, -2.63e+13, 3.99e+13, -2.12e+13, 5.01e+13]),
    ('main', 'B738', 14.1): (0.47, 1.017e+15, [-2.59e+13, 2.50e+13, -2.44e+13, 3.92e+13, -1.92e+13, 4.96e+13]),
    ('main', 'B738', 14.5): (0.47, 7.470e+14, [-2.42e+13, 2.45e+13, -2.08e+13, 3.88e+13, -1.67e+13, 4.86e+13]),
    ('main', 'A20N', 13.4): (0.63, 1.516e+15, [-2.88e+13, 2.44e+13, -2.69e+13, 3.99e+13, -2.18e+13, 5.02e+13]),
    ('main', 'A20N', 13.79): (0.63, 1.516e+15, [-2.89e+13, 2.45e+13, -2.68e+13, 3.99e+13, -2.18e+13, 5.02e+13]),
    ('main', 'A20N', 14.1): (0.63, 1.299e+15, [-2.69e+13, 2.47e+13, -2.55e+13, 3.95e+13, -2.03e+13, 4.98e+13]),
    ('main', 'A20N', 14.5): (0.63, 1.058e+15, [-2.52e+13, 2.49e+13, -2.34e+13, 3.89e+13, -1.85e+13, 4.92e+13]),
    ('main', 'A333', 13.4): (0.52, 9.812e+14, [-5.71e+13, 4.39e+13, -4.81e+13, 6.85e+13, -3.89e+13, 8.55e+13]),
    ('main', 'A333', 13.79): (0.52, 7.132e+14, [-4.75e+13, 4.36e+13, -4.29e+13, 6.76e+13, -3.36e+13, 8.41e+13]),
    ('main', 'A333', 14.1): (0.52, 4.634e+14, [-4.18e+13, 4.36e+13, -3.49e+13, 6.62e+13, -2.75e+13, 8.19e+13]),
    ('main', 'A333', 14.5): (0.52, 2.673e+14, [-3.38e+13, 4.07e+13, -2.66e+13, 6.37e+13, -2.11e+13, 7.75e+13]),
    ('dev', 'A320', 13.4): (0.51, 1.242e+15, [-2.79e+13, 2.47e+13, -2.62e+13, 3.98e+13, -2.11e+13, 5.00e+13]),
    ('dev', 'A320', 13.79): (0.51, 1.005e+15, [-2.57e+13, 2.50e+13, -2.43e+13, 3.92e+13, -1.91e+13, 4.95e+13]),
    ('dev', 'A320', 14.1): (0.51, 8.500e+14, [-2.48e+13, 2.49e+13, -2.23e+13, 3.90e+13, -1.77e+13, 4.91e+13]),
    ('dev', 'A320', 14.5): (0.51, 6.844e+14, [-2.37e+13, 2.40e+13, -2.00e+13, 3.86e+13, -1.60e+13, 4.83e+13]),
    ('dev', 'B738', 13.4): (0.47, 4.778e+14, [-2.01e+13, 2.28e+13, -1.66e+13, 3.76e+13, -1.35e+13, 4.67e+13]),
    ('dev', 'B738', 13.79): (0.47, 4.080e+14, [-1.85e+13, 2.29e+13, -1.56e+13, 3.70e+13, -1.26e+13, 4.56e+13]),
    ('dev', 'B738', 14.1): (0.47, 3.625e+14, [-1.74e+13, 2.30e+13, -1.48e+13, 3.66e+13, -1.21e+13, 4.45e+13]),
    ('dev', 'B738', 14.5): (0.47, 3.140e+14, [-1.64e+13, 2.27e+13, -1.37e+13, 3.62e+13, -1.15e+13, 4.32e+13]),
    ('dev', 'A20N', 13.4): (0.63, 7.129e+14, [-2.28e+13, 2.33e+13, -1.92e+13, 3.80e+13, -1.54e+13, 4.79e+13]),
    ('dev', 'A20N', 13.79): (0.63, 6.363e+14, [-2.18e+13, 2.29e+13, -1.82e+13, 3.78e+13, -1.46e+13, 4.74e+13]),
    ('dev', 'A20N', 14.1): (0.63, 5.836e+14, [-2.09e+13, 2.28e+13, -1.73e+13, 3.76e+13, -1.40e+13, 4.70e+13]),
    ('dev', 'A20N', 14.5): (0.63, 5.243e+14, [-1.98e+13, 2.28e+13, -1.64e+13, 3.74e+13, -1.33e+13, 4.64e+13]),
    ('dev', 'A333', 13.4): (0.52, 9.707e+14, [-5.67e+13, 4.38e+13, -4.79e+13, 6.85e+13, -3.87e+13, 8.54e+13]),
    ('dev', 'A333', 13.79): (0.52, 7.861e+14, [-5.00e+13, 4.35e+13, -4.43e+13, 6.81e+13, -3.52e+13, 8.45e+13]),
    ('dev', 'A333', 14.1): (0.52, 6.700e+14, [-4.62e+13, 4.39e+13, -4.20e+13, 6.72e+13, -3.26e+13, 8.39e+13]),
    ('dev', 'A333', 14.5): (0.52, 5.509e+14, [-4.32e+13, 4.43e+13, -3.83e+13, 6.66e+13, -2.97e+13, 8.29e+13]),
}
BASE = 13.79  # default hydrogen content, neats_default_parameters.py


def pct(new, old):
    return 100 * (new / old - 1)


def main_measured_soot(h, thrust):
    """`main`, engines with measured soot: percent change in soot number against 13.8 wt%."""
    d = h - 13.8
    r = (-114.21 + 1.06 * thrust * 100) * d
    if d > 0.5:
        r *= exp(0.5 * (0.5 - d))
    return min(0.0, max(-90.0, r))


def h_mass(h_to_c):
    """Hydrogen mass percent from the H/C atomic ratio (neats_fuel.py)."""
    return 100 * h_to_c * 1.008 / (12.011 + h_to_c * 1.008)


print("Change against 13.79 wt% H: soot number | energy forcing: cooling cases, warming cases, net sum")
for (branch, ac, h), (thrust, ein, ef) in RUN.items():
    if h == BASE:
        continue
    _, ein0, ef0 = RUN[branch, ac, BASE]
    print(f"{branch:4s} {ac} H={h:5}: soot {pct(ein, ein0):+6.1f}% | "
          f"cooling {pct(sum(ef[0::2]), sum(ef0[0::2])):+6.1f}% "
          f"warming {pct(sum(ef[1::2]), sum(ef0[1::2])):+6.1f}% net {pct(sum(ef), sum(ef0)):+6.1f}%")

# The formula reproduces the run for the two measured-soot engines on `main`.
for ac in ("B738", "A20N"):
    for h in (14.1, 14.5):
        thrust, ein, _ = RUN["main", ac, h]
        assert abs(main_measured_soot(h, thrust) - pct(ein, RUN["main", ac, BASE][1])) < 1.0
    assert main_measured_soot(13.4, thrust) == 0.0

for r in (1.90, 1.92, 2.00):
    print(f"H/C {r:.2f} = {h_mass(r):.2f} wt% H")
