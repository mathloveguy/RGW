"""November 2022 USD per captured tonne of original kiln CO2. See COST.md."""
import csv
from dataclasses import dataclass
from math import log
from paths import HERE
import sys

sys.path.insert(0, str(HERE.parent.parent))
from screen import ANNUAL, CCF, ELEC, ETA, FLOW, HEAT, M, STEAM, WORK  # noqa: E402

TARGET = 5.84
WACC = .0656
RECOVERY = WACC/(1-(1+WACC)**-30)
SURFACE = 7e6 / 40759 * 418.100 / 264.392      # USD/m2
U_HIGH = 152e6 / (24*40759)                  # W/m2/K
UNIT = SURFACE * 1000/U_HIGH                 # USD per kW/K
PPI_COMP = 347.150/254.8
DRYER = 1.5e6 * 169.327/143.5
K = FLOW * 1e6 / (M * 3600)                 # mol/s
ANNUITY = CCF/ANNUAL
with (HERE/'gas.csv').open() as f:
    GAS = {int(row['bar']): row for row in csv.DictReader(f)}
POWER = {k: float(v['work_kWh_t_30C'])/ETA for k,v in GAS.items()}
assert all(abs(POWER[p]*ETA-w) < 1e-6 for p,w in WORK.items())


@dataclass(frozen=True)
class Prices:
    name: str = 'low'
    compressor: float = 550.          # August 2019 USD/kW
    package: float = 2.
    dryer: float = DRYER
    glycol: float = .62
    install: float = 1.18
    u: float = U_HIGH                 # W/m2/K
    oil: bool = False
    solid: float = 6.                 # USD/kg
    life: int = 2                     # calendar years

    @property
    def unit(self):
        return SURFACE*1000/self.u

    @property
    def link(self):
        return 4. if self.oil else 1.

    @property
    def replenishment(self):
        return sum((1+WACC)**(-k) for k in range(self.life, 30, self.life))


LOW = Prices()
STUDY = Prices('two_leg', 1087., 3., install=2.04*1.41, u=54., oil=True, solid=30.)


def pressure(bar, s):
    gross_kw = POWER[bar] * FLOW
    installed = gross_kw*1.10*s.compressor*PPI_COMP*s.package
    return dict(power=POWER[bar]*ELEC, compression=installed*ANNUITY,
                dryer=s.dryer*s.package*ANNUITY, glycol=s.glycol)


def charge(inventory, s):
    first = inventory*s.solid*RECOVERY/ANNUAL
    return dict(initial=first, replacement=first*s.replenishment)


def recovery_cost(ua, s):
    purchase = ua*s.link*s.unit*ANNUITY
    return dict(fabricated=purchase, installation=purchase*(s.install-1))


def original(s=LOW, z=0., r=.90, q=2.42, duration=360., bar=9, hc=71.5):
    """Partial cost at the earlier hypothetical working capacity and speed."""
    heat = (hc + z*47 + (1-r)*150/q)/M
    gas = pressure(bar,s)
    mass_rate = K/q
    ua = mass_rate*1.5*r/(1-r)
    parts = dict(**gas, heat=max(0,heat-STEAM)*HEAT, **recovery_cost(ua,s),
                 **charge(mass_rate*duration, s))
    return dict(parts, subtotal=sum(parts.values()), ua=ua, kg=mass_rate*duration, duty=heat)


def read(path='grid.csv'):
    with (HERE/path).open() as f:
        for row in csv.DictReader(f):
            if row['status'] != 'closed':
                continue
            yield {k: v if k in ('case','status','prices') else float(v) for k,v in row.items()}


def components(x, r, s):
    """Thermal and inventory requirements of an idealized continuous equivalent."""
    q, temp, cold = x['q'], x['temp'], x['average']
    cp = 1.5 + .075*x['retained']
    mass_rate = K/q
    cap = cp*mass_rate
    # Hot void that returns to cold solid is cycled again but never sold.
    nc = x['void']*x['pc']/(.08314462618*(temp+273.15))
    nw = x['void']*x['pw']/(.08314462618*(temp+273.15))
    refill = mass_rate*(nc*71.5+nw*47)
    react = K*(71.5+x['z']*47)+refill
    dt = (1-r)*(temp-cold)
    approach = 151.04-temp
    heat = (react+cap*dt)*.0036/FLOW  # GJ/t
    ua_rec = cap*r/(1-r)
    ua_hot = react/approach + cap*log(1+dt/approach)
    ua_cool = cap*log((cold+dt-30)/10) + refill/10
    ua_kg = x['ua']/320/1000
    ads = x['seconds']*mass_rate
    ua_ads = ads*ua_kg
    # Simultaneous contact inventory. Two solid sides in each recuperator.
    inv = ads + (ua_hot+ua_cool+(4 if s.oil else 2)*ua_rec)/ua_kg
    real = dict(**pressure(x['bar'],s), heat=max(0,heat-STEAM)*HEAT,
                **recovery_cost(ua_rec,s), **charge(inv,s),
                heater=ua_hot*s.unit*s.install*ANNUITY,
                cooler=(ua_cool+ua_ads)*s.unit*s.install*ANNUITY)
    return dict(real, subtotal=sum(real.values()), r=r, ua=ua_rec, kg=inv, duty=heat,
                cycle_s=inv/mass_rate, heater_ua=ua_hot, cooling_ua=ua_cool+ua_ads)


def optimum(x, s):
    """Enumerate 0 to 99% plus a fine local search to 0.01 percentage point."""
    center = min(range(100), key=lambda i: components(x, i/100, s)['subtotal'])
    return min((components(x,i/10000,s) for i in range(max(0,center*100-100),
               min(10000,center*100+101))), key=lambda t:t['subtotal'])
