"""Suction, power and dilution screens for hot cuts from a 10 g A coupon."""
import csv
from math import log
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "amine"
sys.dont_write_bytecode = True
sys.path.insert(0, str(BASE))
from vapor import psat

P, R, SPEED, BALLAST = 101.325, 8.314462618, 6.2, 12.0  # kPa, J/mol/K, m3/h, L/min
KG = .010


def load():
    with (BASE/"slices.csv").open() as f:
        return [r for r in csv.DictReader(f) if r['design']=='A' and r['model']=='1']


def line(cuts, p, temp):
    c, w, inert = (KG*sum(float(x[k]) for x in cuts)
                   for k in ("CO2_mol", "water_mol", "inert_mol"))
    t = temp+273.15
    sat = psat(t)
    g = c+inert
    r = w/g
    vapor = min(sat, p*r/(1+r))
    gas_water = g*vapor/(p-vapor)
    volume = g*R*t/(p-vapor)  # litres
    seconds = 3.6*volume/SPEED
    b = max(p, min(P, sat*(1+1/r)))
    joule = g*R*t*((1+r)*log(b/p)+log((P-sat)/(b-sat)))
    return dict(CO2_mmol=c*1e3, inert_mmol=inert*1e3, vapor_kPa=vapor,
                water_in_mg=w*18015.28, vapor_mg=gas_water*18015.28,
                suction_L=volume, peak_time_s=seconds,
                vapor_at_peak_g_h=gas_water*18.01528*3600/seconds,
                ideal_J=joule, ballast_mL=seconds*BALLAST*1e3/60)


def calculate():
    cuts = load()
    for t in (30, 25, 20):
        single = line(cuts, 3, t)
        early = line([c for c in cuts if float(c["minimum_kPa"])>=18], 18, t)
        late = line([c for c in cuts if float(c["minimum_kPa"])<18], 3, t)
        for name, row in (("one_3",single),("early_18",early),("late_3",late)):
            yield dict(condenser_C=t, line=name, **row)
        co2 = single["CO2_mmol"]
        inert = single["inert_mmol"]
        air = (co2*(1/.995-1)-inert)*R*298.15/100
        ballast = early["ballast_mL"]+late["ballast_mL"]
        dry = co2/(co2+inert+ballast*100/(R*298.15))
        delta = single["ideal_J"]-early["ideal_J"]-late["ideal_J"]
        el = delta/.60
        grams = co2*44.0095/1000
        print(f"{t} C, {grams:.5f} g CO2, ideal gap {delta:.3f} J or "
              f"{delta/(3.6*grams):.3f} kWh/t, at 60% {el:.3f} J, "
              f"{el/260:.4f} s at 260 W, {el/(45*60):.5f} W over 45 min")
        print(f"  air allowance {air:.5f} mL, split ballast {ballast:.2f} mL, "
              f"dry CO2 {100*dry:.3f}%, admissible ingress {12*air/ballast:.5f} L/min")
        print(f"  modeled suction per t one/split {single['suction_L']*1000/grams:.0f} / "
              f"{(early['suction_L']+late['suction_L'])*1000/grams:.0f} m3")


if __name__ == '__main__':
    data = list(calculate())
    with (HERE/"pump.csv").open('w', newline='') as f:
        out = csv.DictWriter(f, data[0].keys(), lineterminator='\n')
        out.writeheader()
        for row in data:
            out.writerow({k:round(v,7) if isinstance(v,float) else v for k,v in row.items()})
