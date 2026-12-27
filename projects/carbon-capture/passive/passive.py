"""Air-to-solution and solution-to-gas tests. See README.md for sources and limits."""
from math import exp, isclose, log, sqrt

M_CO2 = 44.0095  # kg/kmol
PRICE = 0.030  # 2016 USD/kWh
UTIL, CRF = 0.90, 0.075
TARGET = 113 / 20
COMPRESS = 132 * PRICE  # electricity per tonne processed
# Scale the mature compressor line from A by processed mass, assuming no fuel CO2.
DIRECT = 15.5 * CRF / (0.98 * 1.48 * UTIL)
ROOM = TARGET - COMPRESS - DIRECT


def pilot():
    # Flory et al. (2026), SI Fig. S15 right, nearest ~1 g/d.
    # Days 3 and 4 have no marker. Interval weighting is conditional.
    days = [(1, 66, 1), (2, 78, 10), (5, 126, 26), (6, 103, 18), (7, 154, 21)]
    rates = [pond - control for _, pond, control in days]
    gross, background, previous = 0, 0, 0
    for day, pond, control in days:
        gross += (day - previous)*pond
        background += (day - previous)*control
        previous = day
    print(f"Interval-mean assumption: {gross} - {background} = {gross-background} g")
    print(f"Target {TARGET:.3f}, compressor {COMPRESS:.3f} + {DIRECT:.3f}, left {ROOM:.3f} $/t")
    for g in (sum(rates) / len(rates), (gross - background)/previous, max(rates)):
        annual = g * 365 * UTIL / 1e6  # t/year per pilot equivalent
        print(f"{g:.1f} g/d repeated: {annual*1e3:.2f} kg/y, "
              f"{annual/4.2*1e3:.2f} kg/m2/y, "
              f"capital ceilings {(TARGET-COMPRESS)*annual/CRF:.3f} / "
              f"{ROOM*annual/CRF:.3f} $ per unit")
    for low in (160, 6.2):  # reported conveyor floors, plus release including compression
        print(f"SI S7 lower endpoints: {low+190:.1f} kWh/t, {(low+190)*PRICE:.3f} $/t")


def timing(w, wet=0.5):
    """Optimize net fitted loading divided by cycle hours at fixed wind, SI S3."""
    a = 7.337 - 3.874 * w ** (-0.6098)
    b = 0.588 + 1.285 * w ** (-0.7)

    def fraction(t):
        return 1 / (1 + exp(-a * (t - b)))

    def rate(t):
        return 0.670 * (fraction(t) - fraction(0)) / (t + wet)  # mol/kg/h

    # Derivative numerator has the sign of (t+wet)q'(t)-q(t). It increases to b,
    # decreases thereafter, and is negative at long times.
    lo, hi = b, 10.0
    for _ in range(50):
        t = (lo + hi) / 2
        g = fraction(t)
        if 0.670 * a * g * (1-g) > rate(t):
            lo = t
        else:
            hi = t
    yield_y = rate(t) * 8760 * UTIL * M_CO2 / 1e6  # t CO2/kg resin/year
    print(f"{w} m/s wet {wet:.3f} h: air {t:.3f} h, gain vs 3.5 h "
          f"{rate(t)/rate(3.5)-1:+.1%}, {yield_y*1e3:.2f} kg/kg/y, "
          f"5-year $1/kg renewal {1/(5*yield_y):.3f} $/t, "
          f"break-even life {1/(ROOM*yield_y):.2f} y")


def exchanger(volume, heat_price, area_price=190, cp=4.0, u=450):
    """SI S15-S19. m3/t, $/GJ, $/m2, MJ/m3/K, W/m2/K. Return $/t."""
    a = volume * cp * (95-30) / 1000 * heat_price
    b = volume * cp * 1e6 / (365*86400 * UTIL * u) * area_price * CRF
    d = min(1.0, sqrt(b/a))

    def subtotal(loss):
        return a*loss + b*(1/loss - 1)

    return 1-d, subtotal(d), subtotal(0.05)


R = 8.314462618
# Ellis, Tables 2 and 3. Local van 't Hoff approximation, nominal ionic strength 1.
K95 = 0.063 * exp(15800 * 4.184/R * (1/373.15 - 1/368.15))
PW = 0.97 * 84.608/101.325  # atm. NIST steam tables at 95 C times assumed activity
LATENT = 2269.5 * 0.01801528 / M_CO2  # GJ/t CO2 per mole steam/mole CO2
REACTION = (15800 - 9697) * 4.184 / (1000 * M_CO2)  # GJ/t, proxy to liquid H2O
NA, RICH = 1.2, 0.10  # mol sodium/kg solvent, carbonate fraction of sodium


def pc(x, k=K95, pw=PW):
    return 2*NA*k * (1-x)**2 / (pw*x)


def steam(lean, n):
    """Moles of water per mole of CO2 for n equal equilibrium withdrawals."""
    width = lean - RICH
    if n:
        return sum(PW/pc(RICH + width*i/n) for i in range(1, n+1))/n

    def integral(x):
        return 1/(1-x) + log(1-x)
    return PW**2/(2*NA*K95) * (integral(lean)-integral(RICH))/width


def endpoint(k):
    # Pressure falls monotonically with x. Stable smaller root for P = 1 atm.
    b = 2 + (1-PW)*PW/(2*NA*k)
    x = 2/(b + sqrt(b*b-4))
    assert isclose(PW + pc(x, k), 1.0)
    return x


def heat_ceiling():
    """Optimize heat recovery, withdrawal and final loading before other costs."""
    vol = 2e3/(M_CO2 * NA)
    price = PRICE / 0.0036
    x = endpoint(K95)
    dx = x-RICH
    avg = steam(x, 0)
    # Derivative test at the largest permissible x. See README for proof.
    marginal = price*LATENT*dx*(PW/pc(x)-avg)
    c = exchanger(vol, price)[1]
    assert marginal < c
    lo, hi = 0.0, price
    for _ in range(50):
        h = (lo+hi)/2
        eff, area_and_heat, _ = exchanger(vol/dx, h)
        if area_and_heat + h*(REACTION+LATENT*avg) > ROOM:
            hi = h
        else:
            lo = h
    print(f"Endpoint test {marginal:.3f} < {c:.3f}. "
          f"Heat ceiling {h:.5f} $/GJ, recovery {eff:.2%}")


def release():
    heat_price = PRICE / 0.0036  # electric immersion, $/GJ
    v_best = 2e3 / (M_CO2 * 1.2)
    kwh = v_best * 4 * 65 * 0.05 / 3.6
    eff, cost, fixed = exchanger(v_best, heat_price)
    print(f"SI favorable envelope: {v_best:.2f} m3/t, trim {kwh:.2f} kWh/t, "
          f"95% {fixed:.3f} to {eff:.2%} {cost:.3f} $/t")
    # Independent stoichiometric check on the volume per tonne of released CO2.
    assert isclose(v_best * 1200/2 * M_CO2, 1e6)
    print(f"K95 {K95:.5f}, Pw {PW:.4f} atm, cold rich pCO2 "
          f"{pc(RICH, 0.00026, 0.97*0.0313)*101.325:.2f} kPa, "
          f"reaction {REACTION:.3f} GJ/t")
    print("Atmospheric terminal x at 0.5x, 1x, 2x K95:",
          *(round(endpoint(scale*K95), 4) for scale in (0.5, 1, 2)))
    for lean in (0.25, endpoint(K95)):
        v = 2e3 / (M_CO2 * NA * (lean-RICH))  # 1000 kg water/m3 assumption
        _, hx, _ = exchanger(v, heat_price)
        for n in (1, 2, 4, 0):  # 0 denotes differential withdrawal
            latent = steam(lean, n) * LATENT
            partial = hx + heat_price*(REACTION+latent) + COMPRESS + DIRECT
            print(f"x {lean:.4f}, V {v:.1f}, P {PW+pc(lean):.3f}, "
                  f"{n or 'limit'} cuts, latent {latent:.3f} GJ/t, "
                  f"subtotal {partial:.2f} $/t")


if __name__ == "__main__":
    pilot()
    for wind in (0.7, 1.6, 5.0):
        timing(wind)
    timing(5.0, 1/3)
    release()
    heat_ceiling()
