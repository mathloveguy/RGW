"""Which pressure is specified? Diagnostic only, no change to the priced duty."""
from common import read, write
from fluid import cp, Z, THOT, cold


def points():
    dp=float(read('complete')[-1]['product_drop'])
    x=1/(1+Z)
    state=cp.AbstractState('HEOS','CO2&Water')
    state.specify_phase(cp.iphase_gas)
    state.set_mole_fractions([x,1-x])
    for tag,p in [('bed_total',66.),('exit_total',66.+dp),('exit_CO2',66./x+dp)]:
        state.update(cp.PT_INPUTS,1.e5*p,THOT)
        rho=state.rhomolar()*x/1000
        yield dict(basis=tag,bed_absolute_bar=p,exit_total_bar=p-dp,
                   exit_CO2_partial_bar=(p-dp)*x,bed_CO2_fugacity=state.fugacity(0)/1e5,
                   bed_CO2_mol_L=rho,hot_original_mol_kg=2.125*rho,
                   original_needed_mol_kg=2.42+2.125*(rho-cold()))


if __name__=='__main__':
    write('outlet_basis',points())
