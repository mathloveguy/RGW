"""Optional end-state enthalpy increments for service cooling, kJ per mole."""
import CoolProp
from CoolProp.CoolProp import PropsSI


def h(name,t,p):
    return PropsSI('Hmolar','T',273.15+t,'P',p*1e5,name)/1000


if __name__=='__main__':
    state=CoolProp.AbstractState('HEOS','CO2')
    def phi(p,t):
        state.update(CoolProp.PT_INPUTS,p*1.e5,273.15+t)
        return state.fugacity(0)/(p*1.e5)
    print('grid minimum phi, bar, C',min((phi(p,t),p,t)
          for p in range(1,71) for t in range(90,152)))
    for gas in ['CO2','Nitrogen','Oxygen','Water']:
        p = .005 if gas=='Water' else .1
        print(gas, '160 to 40',h(gas,160,p)-h(gas,40,p))
    print('CO2, 40 gas to 30 delivery',h('CO2',40,.1)-h('CO2',30,152.7))
    print('water, 40 vapor to 30 liquid',h('Water',40,.005)-h('Water',30,1.))
    for t in (20,25,30):
        print('water, 40 vapor to drain at',t,h('Water',40,.005)-h('Water',t,1.))
        print('water, 30 vapor to drain at',t,h('Water',30,.005)-h('Water',t,1.))
