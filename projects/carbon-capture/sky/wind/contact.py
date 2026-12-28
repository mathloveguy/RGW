"""A contact-only wind, area and fan comparison. See README.md."""
from collections import defaultdict
import csv
from dataclasses import dataclass
from math import cos, exp, fsum, pi, radians, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
R = 8.314462618
DRY_CO2 = 420e-6
RECOVERY = .745
MU = 1.80e-5  # Pa s, fixed air viscosity for the screen
GAP = .004    # m, full sheet separation
HOURS = 8760*.90/8784  # operating hours per calendar hour sampled
CP = .5       # stagnation head fraction on the wind normal to the panel
K = 1.5       # combined inlet, exit and other dynamic loss, assumed
RE_MAX = 1500.
ETA = .70
CRF = .075
LENGTHS = (.03, .05, .08, .12, .16, .20, .25, .32, .40, .50, .64, .80, 1.)


def bisect(f, lo, hi):
    """Root of a decreasing function on a known bracket."""
    assert f(lo) >= 0 >= f(hi)
    for _ in range(54):
        mid = (lo+hi)/2
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2


def mode(bi):
    # Even power series on z = 2y/gap - 1. First root precedes the first
    # zero of the solution in 0 <= z < 1. Bi = k_wall gap / D.
    def coefficients(lam):
        a = [1.]
        for j in range(30):
            previous = a[j-1] if j else 0.
            a.append(.375*lam*(previous-a[j])/((2*j+2)*(2*j+1)))
        return a

    def bc(lam):
        a = coefficients(lam)
        if bi is None:
            return fsum(a)
        return fsum(t*(2*j+bi/2) for j,t in enumerate(a))

    lam = bisect(bc, 0., 9.)
    a = coefficients(lam)
    def moment(j):
        return 3/((2*j+1)*(2*j+3))
    amplitude = fsum(t*moment(j) for j,t in enumerate(a))**2
    amplitude /= fsum(t*s*moment(i+j) for i,t in enumerate(a) for j,s in enumerate(a))
    # Min-max bound on the second symmetric eigenvalue, see note.
    tail = ((3 if bi is None else 2)*pi)**2/1.5
    def survival(theta, upper):
        first = amplitude*exp(-lam*theta)
        return first+((1-amplitude)*exp(-tail*theta) if upper else 0.)
    def threshold(upper):
        return bisect(lambda t: survival(t, upper)-(1-RECOVERY), 0., 10.)
    lo, hi = threshold(False), threshold(True)
    assert 0 < amplitude < 1 and lam*lo > .5
    assert (1+2*lam*lo)*(1-RECOVERY) < 1.
    return lam, amplitude, tail, lo, hi


MODES = {b: mode(b) for b in (None, 1.)}


def vapor(t):
    return 611.2*exp(17.62*t/(243.12+t))


@dataclass(frozen=True)
class Air:
    wind: float
    azimuth: float
    temp: float
    wet: float
    rh: float
    co2: float             # kg CO2 per inlet m3
    rho: float             # kg moist air per inlet m3
    diffusion: float
    dry_moles: float
    inlet_water: float     # mole ratios per mole dry gas
    outlet_water: float


def weather():
    sites = defaultdict(list)
    with (HERE/'hours.csv').open() as f:
        for r in csv.DictReader(f):
            t, tw, p = float(r['dry_C']), float(r['wet_C']), float(r['hPa'])*100
            e = vapor(float(r['dew_C']))
            dry = (p-e)/(R*(t+273.15))
            rho = dry*.028965 + e*.01801528/(R*(t+273.15))
            diffusion = 1.38e-5*(101325/p)*((t+273.15)/273.15)**1.81
            sites[r['station']].append(Air(float(r['m_s']), float(r['wind_from_deg']), t, tw,
                float(r['RH_pct']), dry*DRY_CO2*.0440095, rho, diffusion, dry,
                e/(p-e), vapor(tw)/(p-vapor(tw))))
    return sites


def normal(a, angle):
    if angle is None:
        return a.wind
    return 0. if a.azimuth < 0 else a.wind*abs(cos(radians(a.azimuth-angle)))


def head(a, angle):
    return .5*a.rho*CP*normal(a, angle)**2


def limits(site, obs, angle):
    """Area bounds for perfect walls and at least 74.5% uptake in every hour."""
    lo = MODES[None][3]
    face = sheet = 0.
    for a in obs:
        flux = 3600*HOURS*a.co2*RECOVERY
        face += flux*a.wind*sqrt(a.rho*a.diffusion/(24*MU*lo))
        sheet += flux*a.diffusion/(2*GAP*lo)
    return dict(station=site, valid_hours=len(obs), nonoperating_data_hours=8784-len(obs),
                calm_hours=sum(a.wind == 0 for a in obs), variable_hours=sum(a.azimuth<0 for a in obs),
                wind_m_s=fsum(a.wind for a in obs)/len(obs), normal_deg=angle,
                normal_m_s=fsum(normal(a,angle) for a in obs)/len(obs),
                min_face_m2_per_Mt_y=1.e9/face, min_sheet_m2_per_Mt_y=1.e9/sheet,
                max_USD_m2_perfect_30=1.13*sheet/(1000*CRF))


def simulate(site, obs, angle, length, bi, policy):
    lam, amp, tail, lo, hi = MODES[bi]
    fan = policy in ('fan','assist')
    # Every rate is per m2 open face, with all sheets active.
    captured = incoming = air = energy = wet_gain = wet_output = 0.
    cold = humid = high = low_pe = drop = 0.
    blowing = on = 0
    resistance = 12*MU*length/GAP**2
    for a in obs:
        if policy == 'mild' and not (5 <= a.temp <= 35 and 20 <= a.rh <= 80):
            continue
        ceiling = min(a.diffusion*length/(GAP**2*hi), RE_MAX*MU/(2*GAP*a.rho))
        pressure = 0. if policy == 'fan' else head(a, angle)
        if policy == 'weak':
            pressure *= .2    # Cp = 0.1
        if policy == 'screen':
            # Linear parasitic resistance of 5 Pa per m/s at the face.
            resistance = 12*MU*length/GAP**2+5.
        b = .5*K*a.rho
        if fan:
            velocity = ceiling
        else:
            velocity = min(ceiling,2*pressure/(resistance+sqrt(resistance**2+4*b*pressure)))
        if velocity < 1.e-10:
            continue
        on += 1
        need = velocity*(resistance+b*velocity)
        extra = max(0., need-pressure) if fan else 0.
        blowing += int(extra > 0)
        theta = a.diffusion*length/(velocity*GAP**2)
        uptake = 1-amp*exp(-lam*theta)-(1-amp)*exp(-tail*theta)
        assert uptake+1.e-10 >= RECOVERY and (fan or need <= pressure+1.e-8)
        volume = velocity*3600*HOURS
        air += volume
        mass = volume*a.co2*uptake
        incoming += volume*a.co2
        captured += mass
        energy += extra*volume/(ETA*3.6e6)
        drop += need*volume
        cold += mass*(a.temp<0)
        humid += mass*(a.rh>=80)
        high += mass*(a.temp>35)
        low_pe += mass*(velocity*length/a.diffusion<100)
        if a.wet >= 0:
            # Separate stress for a free water surface. Assumed saturated
            # outlet at wet bulb, no credit for condensation or recovery.
            gain = max(0.,a.outlet_water*(1-DRY_CO2*uptake)-a.inlet_water)
            wet_gain += volume*a.dry_moles*gain*.01801528
            wet_output += mass
    face = 1.e9/captured
    area = face*2*length/GAP
    kwh = 1000*energy/captured
    return dict(station=site, policy=policy, Bi='perfect' if bi is None else bi,
                length_mm=1000*length, hours_flow=on, hours_fan=blowing,
                pass_fraction=captured/incoming, air_m3_t=1000*air/captured,
                face_m2_per_Mt_y=face, sheet_m2_per_Mt_y=area, mean_Pa=drop/air,
                kg_y_m2_sheet=1.e9/area, fan_kWh_t=kwh, fan_USD_t_30=.03*kwh,
                cap_USD_m2_30=(1.13-.03*kwh)*1.e6/(CRF*area),
                cap_USD_m2_60=(1.24-.06*kwh)*1.e6/(CRF*area),
                freezing_fraction=cold/captured, RH80_fraction=humid/captured,
                above35_fraction=high/captured, Pe_below100_fraction=low_pe/captured,
                wet_applicable=wet_output/captured, wet_stress_m3_t=wet_gain/wet_output)


def write(name, rows):
    with (HERE/name).open('w', newline='') as f:
        out = csv.DictWriter(f, list(rows[0]), lineterminator='\n')
        out.writeheader()
        for row in rows:
            out.writerow({k:round(v,9) if isinstance(v,float) else v for k,v in row.items()})


def run():
    sky, choices, tested, bins, costs = [], [], [], [], []
    for site, obs in weather().items():
        angle = max(range(0,180,5), key=lambda x: fsum(normal(a,x) for a in obs))
        sky.append(limits(site,obs,angle))
        for left, right in [(0,.01),(.01,2),(2,4),(4,6),(6,100)]:
            batch = [a for a in obs if left <= a.wind < right]
            bins.append(dict(station=site, lower_m_s=left, upper_exclusive_m_s=right,
                             count=len(batch), RH80=sum(a.rh>=80 for a in batch),
                             below0C=sum(a.temp<0 for a in batch)))
        for bi in MODES:
            sweep = [simulate(site,obs,angle,L,bi,'wind') for L in LENGTHS]
            tested.extend(sweep)
            wind = min(sweep,key=lambda r:r['face_m2_per_Mt_y'])
            choices.append(wind)
            for policy in ('fan','assist','mild','weak','screen'):
                r = simulate(site,obs,angle,wind['length_mm']/1000,bi,policy)
                choices.append(r)
                if policy in ('fan','assist'):
                    sheets_saved = wind['sheet_m2_per_Mt_y']-r['sheet_m2_per_Mt_y']
                    assert sheets_saved > 0
                    costs.append(dict(station=site, policy=policy, Bi=r['Bi'],
                        avoided_sheet_m2_per_Mt_y=sheets_saved,
                        power_USD_per_y_30=r['fan_USD_t_30']*1.e6,
                        switch_USD_m2_30=r['fan_USD_t_30']*1.e6/(CRF*sheets_saved),
                        switch_USD_m2_60=r['fan_USD_t_30']*2.e6/(CRF*sheets_saved)))
    write('boundary.csv',costs)
    write('limits.csv',sky)
    write('wind_bins.csv',bins)
    write('lengths.csv',tested)
    write('comparison.csv',choices)
    for bi, params in MODES.items():
        print('Bi',bi,'eigenvalue, amplitude, tail rate, lower and upper threshold',params)


if __name__ == '__main__':
    run()
