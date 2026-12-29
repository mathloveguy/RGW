"""Salt loading, thermochemistry, warm-face transfer and one electrochemical comparator."""
from math import exp, log
from common import B, CAPTURE, G, K, MC, MW, R, T, TARIFFS, X, write
from humidity import P0, FULL, MEDIUM
from solar import MADRID

SALT = .138205 # kg/mol anhydrous K2CO3
LOAD = {'7269': 2.511459652, '218': 2.361344975}

def sat(t):
    """IAPWS release, eq 1, pressure over liquid water in Pa."""
    x = 1 - t/647.096
    a = (-7.85951783, 1.84408259, -11.7866497, 22.6807411, -15.9618719, 1.80122502)
    return 22.064e6 * exp(647.096/t * sum(c*x**n for c,n in zip(a,(1,1.5,3,3.5,4,7.5))))

def mass():
    for name, W in MEDIUM.items():
        q = LOAD[name]
        for f in (1., .7, .51, .50, .15):
            yield dict(medium=name, conversion=f, min_dry_salt_fraction=q*SALT/f,
                       max_qCO2_at_70wt_mol_kg=.70*f/SALT,
                       water_equivalent_in_bicarbonate=q,
                       ratio_to_water_allowance=q/W,
                       water_if_rest_hydrate=q*(1+1.5*(1-f)/f))

def equilibrium():
    for cold in (.15, .40, .80):
        pw = cold * sat(T)
        for t in (65., 80., 95., 110.):
            hot = t+273.15
            for what, dh in [('hydrate', 40700.), ('dry stoichiometric', 141700.)]:
                thermal = dh/R * (1/T - 1/hot)
                if what == 'hydrate':
                    wh = sat(hot)
                    lift = thermal + .5*log(wh/pw)
                else:
                    lift = .5*(thermal + log(pw/P0))
                    wh = P0*exp(lift)
                heat = dh/(3600*MC)
                kwh = K * (FULL - lift)
                yield dict(branch=what, cold_RH=cold, hot_C=t, u=lift,
                           hot_CO2_max_kPa=P0*exp(lift)/1000,
                           H2O_kPa=wh/1000, steam_saturation=wh/sat(hot),
                           supersaturated_discard=int(wh>sat(hot)),
                           residual_kWh_t=kwh, least_electricity_USD_t=kwh*min(TARIFFS)/1000,
                           reaction_kWh_t=heat, reaction_USD_t_at_Madrid_rate=heat*MADRID/1000)

def warm(credit):
    lo, hi = T, T + 30.
    for _ in range(44):
        mid = .5*(lo + hi)
        if sat(mid) < 2*sat(T):
            lo = mid
        else:
            hi = mid
    rise = hi-T
    cp, rho = 29.1, 1.18
    y = X*CAPTURE
    volume = 1000*R*T/(MC*P0*CAPTURE)
    for r in (.5, 1., 1.2):
        z = 1-(1-CAPTURE)**r
        def duty(ntu):
            return cp*rise*z/(y*(1+z*ntu))
        for ntu in (0., 3., 6., 10., 30., 100.):
            gross = duty(ntu)
            net = max(0., gross-credit)
            out_rise = gross*y/cp
            dp = rho*9.81*15*out_rise/(T+out_rise)
            irradiance = P0*CAPTURE/(R*T)*net
            base = MADRID * net / (3600*MC*1000)
            left = B - base - min(TARIFFS)*G/1000
            fan_max = max(0.,left)*1000*3.6e6*.65 / (min(TARIFFS)*volume)
            for budget in (B, B-min(TARIFFS)*G/1000, 1.):
                target = credit + budget*3600*MC*1000/MADRID
                need = max(0., (duty(0)/target - 1)/z)
                yield dict(ratio=r, hot_C=hi-273.15, NTU=ntu, credit_kJ_mol=credit/1000,
                           exit_rise_K=out_rise, gross_GJ_t=gross/(MC*1.e6),
                           net_GJ_t=net/(MC*1.e6), heat_USD_t=base,
                           stack_Pa_15m=dp, v_max_at_1000_W_m2=1000/irradiance if irradiance > 0 else None,
                           margin_after_comp_USD_t=left, max_fan_Pa=fan_max, heat_budget_USD_t=budget,
                           required_NTU=need, required_effectiveness=need/(1+need))

def electric():
    cell = 2*96485.33*1.30/(.81*3600*MC)
    raw = 7.04+.475+.000530
    recovery = 776*.075/.9
    nonpower = 18.1
    for e in (30., *TARIFFS):
        yield dict(USD_MWh=e, cell_law_kWh_t=cell, cell_law_GJ_t=.0036*cell,
                   input_GJ_t=raw, recalculated_kWh_t=raw/.0036,
                   cell_only_USD_t=7.04/.0036*e/1000, compression_USD_t=.475/.0036*e/1000,
                   power_USD_t=raw/.0036*e/1000, annualized_capital_USD_t=recovery,
                   fixed_nonpower_USD_t=nonpower,
                   total_repriced_USD_t=recovery+nonpower+raw/.0036*e/1000)

if __name__ == '__main__':
    assert abs(sat(T)-3169.929339)<.5
    write('salt_mass.csv', mass())
    write('salt_pressure.csv', equilibrium())
    write('hot_face.csv', (x for credit in (141700.,40700.,0.) for x in warm(credit)))
    write('crystallizer.csv', electric())
