"""Optional property regeneration with CoolProp 7.2.0, pure CO2."""
import csv
from paths import HERE
import CoolProp
from CoolProp.CoolProp import PropsSI
from front import saturation



def table():
    co = 'CO2'
    t = 303.15
    g = PropsSI("G", "T", t, "P", 15.27e6, co)
    fluid = CoolProp.AbstractState('HEOS', co)
    assert PropsSI("P", "T", t, "Q", 0, co) > 70e5
    for bar in range(1, 71):
        w = (g - PropsSI("G", "T", t, "P", bar*1e5, co))/3600
        fluid.update(CoolProp.PT_INPUTS, bar*1e5, 413.15)
        yield bar, w, fluid.fugacity(0)/1e5, fluid.rhomolar()/1e3


if __name__ == '__main__':
    print("CoolProp", CoolProp.__version__)
    for t in (303.15, 313.15, 373.15, 408.15, 413.15, 418.15):
        p = PropsSI('P', 'T', t, 'Q', 0, 'Water')/1e5
        assert abs(saturation(t)/p-1) < .0001
        print(t, p, saturation(t))
    with (HERE/'gas.csv').open('w', newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['bar', 'work_kWh_t_30C', 'fugacity_bar_140C', 'mol_L_140C'])
        for bar, *values in table():
            out.writerow([bar]+[f'{v:.8f}' for v in values])
