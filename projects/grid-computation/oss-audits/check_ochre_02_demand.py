"""OCHRE-02: count lockout steps where OCHRE's own ideal heating demand is positive but the unit is off.

    python3 check_ochre_02_demand.py     (pip install ochre-nrel "pyarrow<19"; under a minute)
"""
import datetime as dt, os, sys, types
from collections import Counter
try:
    import tkinter  # noqa: F401  OCHRE imports its GUI on load
except ImportError:
    for m in ("tkinter", "tkinter.filedialog", "tkinter.messagebox", "tkinter.ttk"):
        sys.modules[m] = types.ModuleType(m)
    for m in ("filedialog", "messagebox", "ttk"):
        setattr(sys.modules["tkinter"], m, sys.modules["tkinter." + m])
from ochre import Dwelling
from ochre.Equipment.HVAC import ASHPHeater
from ochre.utils import default_input_path

original = ASHPHeater.update_internal_control


def simulate(home, schedule, start, days, lockout=None):
    log = []

    def spy(self):
        mode = original(self)
        if self.use_ideal_capacity and self.hp_lockout_temp is not None \
                and self.current_schedule["Ambient Dry Bulb (C)"] < self.hp_lockout_temp:
            log.append((mode, self.capacity_ideal))
        return mode

    ASHPHeater.update_internal_control = spy
    kw = {} if lockout is None else {"Equipment": {"HVAC Heating": {"Heat Pump Lockout Temperature (C)": lockout}}}
    d = Dwelling(start_time=start, time_res=dt.timedelta(minutes=10), duration=dt.timedelta(days=days),
                 hpxml_file=os.path.join(default_input_path, "Input Files", home),
                 hpxml_schedule_file=os.path.join(default_input_path, "Input Files", schedule),
                 weather_file=os.path.join(default_input_path, "Weather", "USA_CO_Denver.Intl.AP.725650_TMY3.epw"),
                 verbosity=7, metrics_verbosity=7, save_results=False, seed=0, **kw)
    unmet = d.simulate()[1]["Unmet Heating Load (C-hours)"]
    heater = d.get_equipment_by_end_use("HVAC Heating")
    n = Counter((m, "demand" if c > 0 else "no demand") for m, c in log)
    missed = sorted(c for m, c in log if m == "Off" and c > 0)
    print(f"{home}, lockout {heater.hp_lockout_temp:.2f} C, {days} days: {len(log)} lockout steps, {dict(n)}")
    if missed:
        print(f"   missed demand: median {missed[len(missed) // 2] / 1000:.2f} kW, total {sum(missed) / 6000:.1f} kWh"
              f"; unmet heating {unmet:.2f} C-h")


simulate("BEopt_example.xml", "BEopt_example_schedule.csv", dt.datetime(2018, 12, 30), 2)
simulate("bldg0112631-up11.xml", "bldg0112631_schedule.csv", dt.datetime(2018, 1, 1), 14, -1.1111111111111112)
