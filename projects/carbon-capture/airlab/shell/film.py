"""Transient shell screen. Requires Python 3 and neighboring project CSVs."""
from pathlib import Path
from math import exp, log, log1p, sqrt
import csv
import sys

DIR = Path(__file__).resolve().parent
SKY = Path(sys.argv[1]).resolve() if __name__ == "__main__" and len(sys.argv)>1 else DIR / "../../sky"

def read(path):
    with open(path, newline="") as fp:
        return list(csv.DictReader(fp))

def save(name, rows):
    rows = list(rows)
    with open(DIR / name, "w", newline="") as fp:
        writer = csv.DictWriter(fp, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for r in rows:
            writer.writerow({k: format(v, ".9g") if isinstance(v, float) else v
                             for k, v in r.items()})

# Pa, mol, m, s, kg. Unary water reference at 298.15 K.
PS = 3169.929339
PW = PS*.8
PC = (100000-PW)*420e-6
# 10^-10 cm³ (0°C, 1 atm) cm / (cm² s cm Hg) to mol m / (m² s Pa)
BARRER = 1e-10*1e-6/.02241397*.01/(1e-4*(101325/76))
MW = .0440095
HEAT = float(read(DIR / "../energy/heat.csv")[0]["USD_GJ_heat"])
fit = read(SKY / "amine/layers.csv")[0]
CAP = float(fit["capacity_mol_kg"])
U = exp(float(fit["log_b1"]))*PS/1000
K = float(fit["extension"])
E = 3.938536755   # B90 E, proposal, before film
targets = {int(r["recipe"]):r for r in read(SKY / "materials/joint.csv")
           if r["recipe"] in {"218", "7269"}}
MU = .0002*220    # base sheet mass kg/m² of projected footprint
DENSITY = 1840.   # AF1600 kg/m³
# Hypothetical transfer from literature at 35 C. The second row is a round-number stress.
cases = {"AF_table":(527.,425.), "high_RH_proxy":(490.,470.)}

def water(a):
    return CAP*U*a/((1-K*a)*(1+(U-K)*a))

def activity(w):
    r = w/CAP
    b = U+(2*K-U)*r
    return 2*r/(b+sqrt(b*b+4*r*r*K*(U-K)))

def Ic(f, C, b):
    # Integral dq/(p_feed - p_core) to fraction f of the target Langmuir mass.
    return C*(f-b/PC*log1p(-f))/(PC+b)

def Iw(W, scale):
    # Integrate on the *finished kg* basis, using Simpson's rule.
    if W >= scale*water(.8):
        return float("inf")
    n = 128
    def g(i):
        return 1/(PW-PS*activity((W*i/n)/scale))
    return W/(3*n)*sum((1 if i in (0,n) else 4 if i%2 else 2)*g(i) for i in range(n+1))

def bound():
    for label, line in targets.items():
        C,W = float(line["CO2"]),float(line["H2O"])
        for x in (.5,.9):
            for b in (0.,.10,.25,.50,.90,.99):
                for residual in (0.,.50):
                    yield dict(target=label,carbon_fraction=x,water_pressure_ratio=b,
                               dormant_fraction_of_budget=residual,
                               min_CO2_H2O=x*C/W*PW/PC*(1-b)/(1-residual),
                               inside_fraction_needed_with_AF=max(0.,1-(527/425)*W*(1-residual)*PC/(x*C*PW)))
def rows():
    for label, line in targets.items():
        C,W = float(line["CO2"]),float(line["H2O"])
        t,b = 60*float(line["uptake_half_min"]),float(line["half_Pa"])
        for case, (permC,permW) in cases.items():
            for frac in (1.,.5,.25,.2,.05):
                i50,i90 = Ic(.5,C,b),Ic(.9,C,b)
                # t50 = i50 * d * (MU+2*rho*d)/(2*permC*BARRER)
                v = 2*permC*BARRER*t/i50
                d = 2*v/(MU+sqrt(MU**2+8*DENSITY*v))
                mass = MU+2*d*DENSITY
                base = MU/mass
                area = 2/mass
                assert abs(i50*d/(area*BARRER*permC)/t-1)<1.e-10
                assert E*base >= C*(1+b/PC)
                scale = base*frac
                eq = water(.8)*scale
                iw = Iw(W,scale)
                beta = activity(W/scale)/.8 if W<eq else None
                if beta is not None:
                    assert abs(water(.8*beta)*scale/W-1)<1.e-9
                    assert W/PW <= iw <= W/PW/(1-beta)
                # 44 kJ/mol water, only if cycled fully. No heat recovery.
                water_cost = 44*eq/(MW*C)/1000*HEAT
                def coating_budget(n):
                    return 5*n*C*MW/1000/area
                yield dict(target=label,source=case,core_water_multiplier=frac,
                           CO2_Barrer=permC,H2O_Barrer=permW,alpha=permC/permW,
                           max_thickness_nm=d*1.e9,area_m2_kg=area,
                           skin_mass_fraction=1-base,carbon_sites_available=E*base,
                           carbon_sites_needed=C*(1+b/PC),max_C_half_s=t,
                           time_C90_s=t*i90/i50,water_equilibrium=eq,
                           water_inside_RH_at_cap=None if beta is None else .8*beta,
                           time_W_cap_s=None if beta is None else iw*d/(area*permW*BARRER),
                           min_alpha_at_C50=i50/iw,min_alpha_at_C90=i90/iw,
                           min_alpha_hold_hour=i50/iw*3600/t,
                           max_H2O_Barrer_hour=permC*iw/i50*t/3600 if beta is not None else None,
                           core_fraction_max_eq=W/(water(.8)*base),
                           water_only_USD_t_full=water_cost,
                           film_USD_m2_max_5000=coating_budget(5000),
                           film_USD_m2_max_20000=coating_budget(20000))

if __name__ == "__main__":
    save("bound.csv",bound())
    save("sheet.csv",rows())
    print("CO2 Pa, H2O Pa, Barrer SI, water mol/kg at 80% RH, Kelvin nm")
    print(PC,PW,BARRER,water(.8),-2*.072*18.07e-6/(8.31446*298.15*log(.8))*1e9)
