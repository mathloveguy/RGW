"""Outdoor-air solid DAC checks. Literature inputs and assumptions in README.md."""
import csv
from math import ceil, exp, log
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = .008314462618  # kJ/(mol K)
MW = 44.0095       # g/mol
TARGET = 113*.01   # USD per t from air, Keith case C, 2016 basis
RECOVERY = .745
V = R*1000*273.15/101.325    # L/mol, 0 C and 1 atm for standard flow
UPTIME = .9
MIN_YEAR = 365*24*60*UPTIME


def standard(flow, minutes):
    return flow*.001*minutes/V


def room(q, cycles, eta=1.):
    # USD per kg of lifetime media, assigning the entire target to one purchase
    return q*eta*cycles*MW/1e6*TARGET


def feed_rows():
    # Zhou et al., COF-1000, outdoor. q is a campaign average uptake.
    kg = 4e-6
    q = 1.44
    captured = kg*q
    for ppm in (400, 420):
        incident = standard(50, 30)*ppm*1e-6
        fraction = captured/incident
        for eta in (1., .9):
            # Additional stress: require net delivery of 74.5% even after losses.
            minimum = RECOVERY/eta
            stages = ceil(log(1-minimum)/log(1-fraction))
            gap = 30 * captured*eta/(incident*RECOVERY)
            online = 4
            offline = ceil((40+13)/gap)
            period = (online+offline)*gap
            rotations = MIN_YEAR/period
            ceiling = room(q, 5*rotations, eta)
            air = (1e6/MW)*(R*298.15/101.325)/(ppm*1e-6*RECOVERY)   # actual m3/t
            power = (TARGET-TARGET/ceiling)/.03
            fan_head = power*3.6e6*.70/air
            assert eta*(1-(1-fraction)**stages) >= RECOVERY
            assert abs(captured*eta-incident*RECOVERY*gap/30) < 1e-16
            yield dict(ppm=ppm,delivery_fraction=eta,feed_umol=incident*1e6,
                       capture_umol=captured*1e6,single_pass=fraction,
                       min_mass_mg_30min=incident*minimum/q*1e6,
                       avg_q_for_four_30min=incident*minimum/(4*kg),
                       constant_fraction_stages=stages,
                       mean_exit_ppm_fixed_flow=ppm*(1-minimum),
                       rotation_step_min=gap,online=online,offline=offline,
                       air_minutes=online*gap,cycle_min=period,
                       annual_cycles=rotations,max_USD_kg_five_year=ceiling,
                       USD_t_at_1_USD_kg_five_year=TARGET/ceiling,
                       air_m3_t=air,remaining_kWh_t=power,fan_only_cap_Pa=fan_head)


def thermal_rows():
    # COF-999 only. Use single-component adsorption heats as hypothetical averages.
    inventory = 90/18.01528   # mol water/kg dry solid
    cp = 1.5                  # assumed kJ/(kg K), inactive mass omitted
    q = 1.28                  # outdoor campaign average mol CO2 per kg
    co2 = 53/MW
    for recovery in (0., .8):
        solid = cp*35*(1-recovery)
        for fraction in (0., .05, .25, 1.):
            water = 49*inventory*fraction/(MW*q)
            total = co2+water+solid/(MW*q)
            yield dict(sensible_recovery=recovery,cycled_fraction=fraction,
                       CO2_GJ_t=co2,water_GJ_t=water,solid_GJ_t=solid/(MW*q),
                       total_GJ_t=total,heat_USD_t_at_3_5=3.5*total,
                       max_heat_USD_GJ=TARGET/total,
                       max_water_mol_kg_to_beat_dry=solid*(2.05/.96-1)/49)


def save(filename, rows):
    rows = list(rows)
    with (HERE/filename).open('w',newline='') as stream:
        out = csv.DictWriter(stream,rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows({k:round(v,8) for k,v in r.items()} for r in rows)


if __name__ == '__main__':
    save('contact.csv',feed_rows())
    save('thermal.csv',thermal_rows())
    print('COF-1000 daily g CO2/g media from paper and from cycle',
          22.1*MW/1000, 1.44*1440/93*MW/1000)
    for name, q, n, period in [('COF-999', 1.28, 100, 20*1440/100),
                               ('COF-1000', 1.44, 50, 93)]:
        print(name, 'max USD/kg observed cycles, 5y, cycles needed at $1/kg',
              room(q,n), room(q,5*MIN_YEAR/period), ceil(1/room(q,1)))
    # COF-999 outdoor nitrogen purge. All uptake to a single pooled dry gas.
    recovered = 73e-6*1.28
    sweep = standard(50,90)
    print('mean dry ppm, N2/CO2 mol/mol', 1e6*recovered/(sweep+recovered),sweep/recovered)
    print('seconds of 50 sccm N2 at 95% CO2', 60*(1/.95-1)*recovered/standard(50,1))
    print('COF-999 crossover as proportion of water inventory',
          1.5*35*(2.05/.96-1)/(49*90/18.01528))
    # Fixed-loading dry extrapolation, no pressure-drop or nonideal corrections.
    lift = R/(1/298.15-1/333.15)
    for ppm in (400,420):
        p = ppm*1e-6*exp(53/lift)  # bar on an assumed 1 bar air basis
        work = 1000*R*298.15*log(.95/p)/(3.6*MW)  # only CO2, hot receiver to 1 bar
        print(ppm,'ppm: dry fCO2 mbar, max 95% total mbar, kWh/t, USD/t',
              p*1000,p*1000/.95, work, .03*work)
