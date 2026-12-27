"""Optional hot gas property table for pricing delivery during depressurization."""
from common import write
import CoolProp.CoolProp as cp


def data():
    gas=cp.AbstractState('HEOS','CO2')
    for t in range(125,151):
        for p in range(1,15):
            gas.update(cp.PT_INPUTS,p*1.e5,t+273.15)
            yield dict(t=t,p=p,moles_L=gas.rhomolar()/1000)


if __name__=='__main__':
    write('low',data())
