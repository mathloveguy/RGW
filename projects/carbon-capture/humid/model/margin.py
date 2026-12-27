"""Retune the illustrative shared-utility budget, allowing for returned CO2 and chilling."""
from temperatures import prepare, rate, Pinch, write
from utilities import account, AUX, COOLING_DUTY
from cost import TARGET, ANNUITY, charge
from burden import EXTRA
from temperatures import MASS, SPEC, DENSITY
from geometry import limits


def retune():
    for installed,frac in [(500.,0.),(300.,0.),(300.,.001),(300.,.002),(300.,.003),(300.,.004),(300.,.005),(300.,.01)]:
        best=None
        for p in range(15,71):
            z=.0352
            try:
                terms=prepare(p,z,12)
            except Pinch:
                continue
            for a in range(32,51):
                for t in range(125,151):
                    x=rate(p,z,a,t,terms,frac,installed,AUX/COOLING_DUTY)
                    if x and (best is None or x['shared']<best['shared']):
                        best=x
                        gross=terms[0]['gross']
                        inputs=dict(terms[0],partial=x['partial'],power=terms[3],heat_GJ_t=x['heat'])
        y=account(inputs,t=20.,carnot_fraction=1/3)
        delta=y['shared']-best['shared']
        kg=MASS*gross*best['seconds']
        solid=charge(kg,SPEC)
        purchase=best['UA']*installed/1.18
        thermal=purchase*1.18*ANNUITY
        area=limits(dict(best,inventory=kg,thermal=thermal),.56)['area_bound']
        yield dict(installed=installed,returned=frac,bar=best['bar'],cold=best['cold'],
                   hot=best['hot'],recovery=best['recovery'],shared=best['shared'],
                   budgeted=best['shared']+.25,room=TARGET-best['shared']-.25,
                   chill_delta=delta,with_chilling=y['shared']+.25,
                   room_after_chilling=TARGET-y['shared'],cold_GJ_t=y['cold_GJ_t'],
                   UA=best['UA'],purchase=purchase,thermal_cost=thermal*(1+EXTRA),
                   area=area,installed_per_m2=purchase*1.18/area,kg=kg,**solid,
                   cycles_10y=8760*.85*3600*10/best['seconds'],
                   gas_mol_kg=2.125*DENSITY[best['hot'],best['bar']])


if __name__=='__main__':
    write('margin.csv',retune())
