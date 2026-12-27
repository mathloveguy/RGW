"""Cold, clean-air bench screens. Unsupported panel and ideal slot approximations."""
import math
from screen import BASE, assess

width, gap, wall = .018, .004, .0008
flange = .006
span = 15.24
pitch = .30
pressure_budget = 25
dry_mu = 1.8e-5
surface_tension = .072
density = .0423*.45359237/.3048**3


def demand(flux):
    # A deliberately demanding dry-air surrogate equivalent to gross inflow
    # across one lane. At 50% methane equivalent by volume, zero dilution.
    return flux/1000/86400 / (.9*density*.5) * pitch


def resistance(h):
    return 12*dry_mu/(width*h**3*(1-.63*h/width))


def distributed(flux, h, n_ends=2):
    length = span/n_ends
    return resistance(h)*demand(flux)*length**2/2


def min_gap(flux, cap):
    lo, hi = .0001, .009
    assert distributed(flux, hi) <= cap
    for _ in range(40):
        h = (lo+hi)/2
        if distributed(flux,h) > cap:
            lo = h
        else:
            hi = h
    return hi


if __name__ == "__main__":
    load = 2000
    elastic_modulus = 300e6
    sag = (5/32)*load*width**4/(elastic_modulus*wall**3)
    clearance = gap-sag
    density_sheet = 930
    strip_mass = (2*flange+2*(gap+wall/2)+width+wall)*wall*density_sheet
    print(f"Strip mass {strip_mass*1000:.1f} g/m, {strip_mass*2300*.3048**2/pitch:.1f} kg per sheet")
    print(f"Estimated deflection {1000*sag:.3f} mm, clear height {clearance*1000:.3f} mm")
    print(f"Relative conductance after compression {resistance(gap)/resistance(clearance):.3f}")
    for flux in (85,116,207):
        q = demand(flux)*span/2
        reynolds = 2*1.2*q/((gap+width)*dry_mu)
        loss = distributed(flux,clearance)
        print(f"Equivalent {flux} g/m2/day. Clean air per end {q*60000:.3f} L/min, Re {reynolds:.0f}")
        print(f"  Pa ideal {distributed(flux,gap):.2f}, under load {loss:.2f}, one end {distributed(flux,clearance,1):.2f}")
        print(f"  Minimum gap at {pressure_budget} Pa {min_gap(flux,pressure_budget)*1000:.3f} mm")
    retention = 2*surface_tension*(1/clearance+1/width)
    print(f"Water plug Pa per unit contact hysteresis {retention:.2f}, maximum delta cos {(pressure_budget-loss)/retention:.3f}")
    area = 5000*.3048**2
    print(f"Nominal void volume {area/pitch*width*gap*1000:.1f} L vs 10mm rain {area*10:.0f} L")
    print(f"Over 150 mm roll radius, upper strain proxy {(gap+wall)/.15:.2%}")
    high = assess(dict(BASE, ordinary_tarp_flux_g_m2_day=207, retained_net_usd_mmbtu=12))
    incremental = -high["vs_best_no_gas"]
    print(f"High case edge loss limit {1-(1-BASE['edge_loss_fraction'])*incremental/high['extra_energy_income']:.2%}")
    print(f"High case extra time limit beyond offer {high['annual_net']*60/(307*177.55):.2f} minutes/day")
    print(f"High case required repeats for 16.27 Mt {16.27e6/high['t_net']:,.0f}")
    print(f"At 1,000 high cases {high['t_net']*1000/16.27e6:.3%} of target")
