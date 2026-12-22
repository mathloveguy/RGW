"""Separate OCHRE-01's two defects on the imported package: dropped voltage input, swapped ZIP vectors.

    python3 check_ochre_01_split.py     (pip install ochre-nrel "pyarrow<19"; about 20 s)
"""
import datetime as dt, os, sys, types
import numpy as np
try:
    import tkinter  # noqa: F401  OCHRE imports its GUI on load
except ImportError:
    for m in ("tkinter", "tkinter.filedialog", "tkinter.messagebox", "tkinter.ttk"):
        sys.modules[m] = types.ModuleType(m)
    sys.modules["tkinter"].filedialog = sys.modules["tkinter.filedialog"]
    sys.modules["tkinter"].messagebox = sys.modules["tkinter.messagebox"]
    sys.modules["tkinter"].ttk = sys.modules["tkinter.ttk"]
from ochre import Dwelling
from ochre.Equipment import Equipment
from ochre.utils import default_input_path

orig_inputs, orig_zip = Equipment.update_inputs, Equipment.run_zip


def forward(self, schedule_inputs=None):
    orig_inputs(self, schedule_inputs)
    if self.is_electric and schedule_inputs and "Voltage (-)" in schedule_inputs:
        self.current_schedule["Voltage (-)"] = schedule_inputs["Voltage (-)"]


def unswapped(self, v, v0=1):
    data = self.zip_data
    if data:
        self.zip_data = (data[1], data[0], data[2])
    orig_zip(self, v, v0)
    self.zip_data = data


def run(v, month):
    files = [os.path.join(default_input_path, *p) for p in (
        ("Input Files", "bldg0112631-up11.xml"), ("Input Files", "bldg0112631_schedule.csv"),
        ("Weather", "USA_CO_Denver.Intl.AP.725650_TMY3.epw"))]
    d = Dwelling(start_time=dt.datetime(2018, month, 15), time_res=dt.timedelta(minutes=10),
                 duration=dt.timedelta(days=1), hpxml_file=files[0], hpxml_schedule_file=files[1],
                 weather_file=files[2], verbosity=8, metrics_verbosity=8, save_results=False, seed=0)
    for _ in d.sim_times:
        d.update(schedule_inputs={"Voltage (-)": v})
    m = d.finalize()[1]
    return m["Total Electric Energy (kWh)"], m["Total Reactive Energy (kVARh)"]


for name, f, z in (("unchanged", orig_inputs, orig_zip), ("voltage forwarded only", forward, orig_zip),
                   ("both fixed", forward, unswapped)):
    Equipment.update_inputs, Equipment.run_zip = f, z
    for month in (1, 7):
        (p1, q1), (p, q) = run(1.0, month), run(0.95, month)
        print(f"{name:22s} month {month}: 1.00 pu {p1:7.3f} kWh {q1:7.3f} kvarh | 0.95 pu {p:7.3f} kWh ({p/p1-1:+.1%}) {q:7.3f} kvarh ({q/q1-1:+.1%})", flush=True)
