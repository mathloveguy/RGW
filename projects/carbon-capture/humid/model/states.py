"""Optional supplementary pure CO2 table for the temperature search."""
import csv
import CoolProp
from cost import HERE


if __name__=='__main__':
    gas=CoolProp.AbstractState('HEOS','CO2')
    with (HERE/'states.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['temp','bar','fugacity','mol_L'])
        for t in range(125,151):
            for p in range(15,71):
                gas.update(CoolProp.PT_INPUTS,p*1.e5,273.15+t)
                w.writerow([t,p,round(gas.fugacity(0)/1.e5,8),round(gas.rhomolar()/1000,8)])
