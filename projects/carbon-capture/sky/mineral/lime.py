"""Outdoor lime uptake and countercurrent channel screens. Python 3 standard library."""
import csv
from math import isclose, log, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
CO2, OXIDE, WATER = 44.0095, 56.077, 18.015
HYDRATE = OXIDE + WATER
CAO_PRICE, HYDRATE_PRICE = 117.70, 141.80  # 2016 USGS, sold high-calcium
R, CRF, HOURS = 0.745, 0.075, 8760 * 0.90
T, P = 293.15, 101325
V = 1000 / CO2 * 8314.462618 * T / (P * 0.0004 * R)  # m3/t gross air CO2
SEC = 3600 * HOURS
TARGET = 113 * 0.01
MU, D, SH, ETA = 1.81e-5, 1.6e-5, 7.54, 0.70
# Initial porosity, tortuosity, maximum molar conversion. Criado & Abanades Figs 3–4.
MEDIA = {"ordinary": (0.71, 1.29, 0.60), "high_area": (0.80, 1.15, 0.90)}


def write(name, rows):
    with (HERE / (name + ".csv")).open("w", newline="", encoding="utf-8") as file:
        out = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
        out.writeheader()
        for row in rows:
            out.writerow({k: f"{v:.9g}" if isinstance(v, float) else v for k, v in row.items()})


def outdoor():
    # Erans et al. Noncyclic DAC-OUT. Assume full reported tray area, pure CaO.
    h, x, loading = 264, 0.50, 1 / (0.45 * 0.35)
    uptake = loading * x * CO2 / OXIDE
    annual = uptake * HOURS / h
    capital = TARGET * annual / 1000 / CRF
    inventory = CAO_PRICE * loading / 1000
    return dict(CaO_kg_m2=loading, hours=h, X=x, CO2_kg_m2_pass=uptake,
                CO2_kg_m2_y=annual, tray_km2_per_Mt_y=1000 / annual,
                all_cap_USD_m2=capital, initial_quicklime_USD_m2=inventory,
                after_fill_USD_m2=capital - inventory,
                initial_fill_USD_t=inventory * CRF * 1000 / annual,
                once_through_USD_t=CAO_PRICE * OXIDE / (CO2 * x))


def channel(medium, support, face, renewal, min_hours=0, electric=30, price_fill=True):
    """Minimize support, face, renewal, fan and optionally initial inventory. See README."""
    e, tort, X = MEDIA[medium]
    q = 29.9 * CO2 * (1 - e) * X  # kg of CO2 per m3 of used coating
    De = D * (e - X * (1 - e) * (29.9 / 27.1 - 1)) / tort
    r = log(1 / (1 - R))
    A, B = 2 * r / (SH * D), (1 - (1 - R) * r / R) / De
    a = CRF * support * V / SEC
    b = 6 * MU * V * electric / (1000 * ETA * 3.6e6)
    c = CRF * face * V / SEC
    g = 1000 * renewal / q
    # x = d/h. Fixing x leaves two independent minimizations in u and d.
    # Add the initial, non-salvaged inventory charge as i * Y where Y = M*d**2.
    i = a * HYDRATE_PRICE * HYDRATE * q / (1000 * support * CO2 * X) if price_fill else 0
    lo, hi = 1e-8, 1e4
    for _ in range(64):
        x = sqrt(lo * hi)
        M = A / x + B
        # Increasing derivative in sqrt(Y). The inventory term shortens the dwell.
        lower, upper = 0, sqrt(g / a)
        if i:
            for _ in range(48):
                z = (lower + upper) / 2
                if (a - g / z**2) * sqrt(M) + 2*i*z > 0:
                    upper = z
                else:
                    lower = z
        Y = max(upper**2, min_hours * 3600 * 1000 / (q * V))
        d = sqrt(Y / M)
        u = (c * (1 + 2 * x) / (2 * b * (A + B * x))) ** (1 / 3)
        slope = -(a * sqrt(Y) + g / sqrt(Y)) * A / (2 * x ** 2 * sqrt(M)) + b * u ** 2 * B + 2 * c / u
        if slope > 0:
            hi = x
        else:
            lo = x
    h = d / x
    S = A * h + B * d  # exposed wall area / volumetric flow, s/m
    L = S * u * h / 2
    dp = 12 * MU * u * L / h ** 2
    fan = V * dp / (ETA * 3.6e6)
    hours = q * d * S * V / (1000 * 3600)
    if not price_fill:
        assert isclose(hours, max(min_hours, HOURS * renewal / (CRF * support)))
    cost = a * S + c * (1 + 2 * x) / u + g / d + fan * electric / 1000
    fill = i * Y
    if price_fill:
        assert isclose(fill, CRF * HYDRATE_PRICE * HYDRATE / (CO2 * X) * hours / HOURS)
    budget = {30: TARGET, 60: 1.24}[electric] - cost - fill
    return dict(medium=medium, X=X, support_USD_m2=support, face_USD_m2=face,
                renewal_USD_m2=renewal, floor_h=min_hours, power_USD_MWh=electric,
                layer_mm=d*1000, gap_mm=h*1000, velocity_m_s=u, length_m=L,
                Re=2 * 1.204 * u * h / MU, pressure_Pa=dp, residence_h=hours,
                walls_km2_per_Mt_y=S * V / SEC, renew_m2_s_per_Mt_y=1e9 / (SEC * q * d),
                uptake_kg_m2_pass=q * d, initial_hydrate_kg_m2=q * d * HYDRATE / (CO2 * X),
                fan_kWh_t=fan, support_USD_t=a*S, face_USD_t=c*(1+2*x)/u,
                renewal_USD_t=g/d, fan_USD_t=fan * electric / 1000,
                contact_USD_t=cost, initial_fill_USD_t=fill,
                left_after_fill_USD_t=budget, max_makeup_pct=100 * max(0, budget) * CO2 * X / (HYDRATE_PRICE * HYDRATE),
                max_other_power_kWh_t=1000 * max(0, budget) / electric)


def release(heat, electric):
    fuel = heat * 0.30 / 5.25
    compressor = 132 * (1 + fuel)
    return dict(gas_GJ_t=heat, power_USD_MWh=electric, fuel_CO2_t_t=fuel,
                gas_bill_USD_t=heat * 3.50, compressor_kWh_t=compressor,
                compression_USD_t=electric * compressor / 1000,
                energy_subtotal_USD_t=heat * 3.50 + electric * compressor / 1000)


if __name__ == "__main__":
    write("outdoor", [outdoor()])
    rows = []
    for medium in MEDIA:
        for prices in ((1, 100, 0.0001), (0.25, 25, 0.0001)):
            rows.append(channel(medium, *prices, price_fill=False))
            for dwell in (0, 72, 168):
                rows.append(channel(medium, *prices, min_hours=dwell))
    rows.append(channel("high_area", 0.25, 25, 0.0001, electric=60))
    write("channels", rows)
    write("release", [release(heat, price) for price in (30, 60) for heat in (0, 5.5)])
