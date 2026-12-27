"""Optional single-vapor property regeneration. CoolProp 7.2.0. See PRESSURE.md."""
from common import write
from math import pi
import CoolProp.CoolProp as cp

Z = .0352
PCOLD = 1.
TCOLD = 307.15
THOT = 418.15


def cold():
    return cp.PropsSI('Dmolar','T',TCOLD,'P',PCOLD*1.e5,'CO2')/1000


def gas_cases():
    for name in ('HEOS','PR','SRK','ideal'):
        if name != 'ideal':
            gas = cp.AbstractState(name,'CO2&Water')
            gas.specify_phase(cp.iphase_gas)
        for wet in (0., Z/(1+Z), .1, .15):
            if name=='ideal':
                rho = 6600./(8.314462618*THOT)
                fw,fc = 66*wet,66*(1-wet)
            else:
                gas.set_mole_fractions([1-wet,wet])
                gas.update(cp.PT_INPUTS,66.e5,THOT)
                rho = gas.rhomolar()/1000
                fc,fw = [gas.fugacity(i)/1e5 for i in (0,1)]
            co = rho*(1-wet)
            first = 2.125*cold()
            need = co*2.125
            yield dict(model=name,water=wet,rho_mol_L=rho,CO2_mol_L=co,
                       fCO2_bar=fc,fH2O_bar=fw,hot_CO2=need,cold_CO2=first,
                       min_swing=need-first+2.42,max_L_kg=.58/(co-cold()))


def self_pressurization():
    # The initial 1 bar space is granted all CO2 and no inert gas purge is charged.
    lab = pi/4*((.25-2*.035)*2.54)**2*(5.25*2.54)/.63-1
    for v in (lab,2.125,1.,.425,.28,.25):
        high = cp.PropsSI('Dmolar','T',THOT,'P',66.e5,'CO2')/1000
        for q in (2.42,3.):
            r = q/v+cold()
            pressure = cp.PropsSI('P','Dmolar',1000*r,'T',THOT,'CO2')/1.e5
            yield dict(void_L_kg=v,bulk_kg_m3=1000/(1+v),desorbed_mol_kg=q,
                       max_bar=pressure,min_rich_for_2_42=2.42+(high-cold())*v,
                       max_delivery_66=max(0.,q-(high-cold())*v))


if __name__=='__main__':
    write('wet',gas_cases())
    write('closed',self_pressurization())
