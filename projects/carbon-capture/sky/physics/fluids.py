"""Rebuild the small pure-fluid reference table with CoolProp 7.2.0, HEOS."""
from pathlib import Path
import csv
from math import exp, log
import CoolProp as cp
from CoolProp.CoolProp import PropsSI as prop

HERE = Path(__file__).resolve().parent
ATM = 101325.
FINAL = 15e6


def integral(t):
    """Check one isotherm by integrating specific volume, splitting at saturation."""
    sat = prop('P','T',t,'Q',0,'CO2')
    eos = cp.AbstractState('HEOS','CO2')
    total = 0.
    for start,end in [(ATM,sat),(sat,FINAL)]:
        # Midpoints avoid the liquid-vapor density jump at coexistence.
        h = log(end/start)/4096
        for i in range(4096):
            p = start*exp((i+.5)*h)
            eos.update(cp.PT_INPUTS,p,t)
            total += h*p/eos.rhomass()
    return total/3600.


def rows():
    for c in [5,10,15,20,25,30,35,40,45]:
        t = c+273.15
        g = lambda p: prop('G','T',t,'P',p,'CO2')
        kwh = (g(FINAL)-g(ATM))/3600
        pw = prop('P','T',t,'Q',0,'Water')
        latent = (prop('H','T',t,'Q',1,'Water')-prop('H','T',t,'Q',0,'Water'))/1000
        if c==25:
            check = integral(t)
            print('25 C Gibbs and v dp, kWh/t',kwh,check)
            assert abs(kwh-check)<1.e-4
        yield [c, round(kwh,9),round(pw,6),round(latent,6)]


if __name__=='__main__':
    print('CoolProp',cp.__version__)
    with (HERE/'fluids.csv').open('w') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['C','CO2_1atm_to_15MPa_kWh_t','H2O_sat_Pa','H2O_latent_kJ_kg'])
        writer.writerows(rows())
