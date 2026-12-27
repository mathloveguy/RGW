"""Necessary gas volume to distribute uniform flow to equal-load parallel slits."""
from math import pi


def distance(packed, radii, reach, fraction):
    """Layer-cake lower bound in m. packed = minimum volume of active mass in m3."""
    factor = fraction * 4 * pi / (3 * packed)
    def covered(d):
        return factor * sum((d + r)**3 for r in radii)
    if covered(reach) >= 1:
        return 0.
    lo, hi = reach, (1 / factor)**(1/3)
    for _ in range(55):
        mid = (lo + hi) / 2
        if covered(mid) < 1:
            lo = mid
        else:
            hi = mid
    return lo - reach - factor / 4 * sum(
        (lo + r)**4 - (reach + r)**4 for r in radii)


def optimistic_distance(packed, n, reach, fraction):
    """Closed form for n ports, each as large as the 16 inch catalogue bore."""
    stop = (packed * 3 / (4 * pi * fraction * n))**(1/3)
    a = reach + .385 / 2
    return .75 * stop - a + a**4 / (4 * stop**3) if a < stop else 0.


def bounds(pulse, path_mm, depth, fraction):
    from switching import UPLIFT, purchase, FIXED
    # pressure/model/bores.py, select(q, True, 35) with the two peak flows.
    radii = [[d / 2000 for d in ds] for ds in
             [(385, 385, 303, 334), (385, 334, 334)]]
    flows = pulse['inlet'], pulse['peak_tail']
    packed = pulse['kg'] / pulse['units'] / 1000
    reach = path_mm / 1000 + depth
    length = [distance(packed, rs, reach, fraction) for rs in radii]
    flow_length = sum(q * s for q, s in zip(flows, length))
    # Minimal total inlet + outlet count with separate manifolds and at most
    # 0.005 L/kg assigned to both. Even tiny valves get the largest aperture.
    optimistic = [0.] + [optimistic_distance(packed, n, reach, fraction)
                          for n in range(1, 201)]
    for total in range(2, 201):
        least = min(flows[0] * optimistic[k] + flows[1] * optimistic[total-k]
                    for k in range(1, total))
        if least <= .005 * packed * 35:
            break
    else:
        raise ValueError('increase branch count search limit')
    price = sum(purchase('lean', 600, 2))  # cheapest permitted 6 to 16 inch pair
    return dict(path_mm=path_mm, sphere_fraction=fraction, inlet_m=length[0],
                residue_m=length[1], manifold_L_kg=flow_length / (35 * packed),
                min_speed_m_s=flow_length / (.005 * packed), min_ports=total,
                min_valve_USD_t=total * price * pulse['units'] * UPLIFT * FIXED)
