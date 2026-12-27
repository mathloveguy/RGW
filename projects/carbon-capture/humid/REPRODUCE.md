# Reproduce the humid capture calculations

[Decision](README.md) · [Inputs and units](COST.md) · [Model files](model/) · [Tables](results/)

Run from this directory with Python 3.10 or later. The bundled property tables make the main calculations standard-library only. The model imports the [parent price basis](../screen.py), which reads its own [work](../work.csv) and [release](../release.csv) tables. The local [time-dependent release](results/release.csv) is a separate calculation.

## Quick checks

```sh
python3 -B model/audit.py
python3 -B model/checks.py
python3 -B model/geometry.py
```

The audit reads the supplied outputs, checks selected mass and cost identities, re-solves two coadsorption discharges and reconstructs costs at 28 and 55 bar. The checks also print inlet humidity, dry breakthrough, purge, pressure package and solid replacement controls.

## Regenerate results

These commands overwrite their corresponding tables. Allow roughly two to three hours on one CPU for the full sequence. The 1,080-case steady grid alone took about 54 minutes on the development machine. The groups below can be run separately against the saved inputs.

```sh
python3 -B model/sweep.py --grid
python3 -B model/stress.py
python3 -B model/release.py
python3 -B model/header.py
python3 -B model/heated.py
python3 -B model/report.py

python3 -B model/linked.py
python3 -B model/coupled.py
python3 -B model/pinch.py
python3 -B model/interface.py
python3 -B model/interface.py --long
python3 -B model/interface.py --warm
python3 -B model/verify_wet.py
python3 -B model/cascade.py
python3 -B model/cascade.py --low

python3 -B model/drying.py
python3 -B model/search.py
python3 -B model/optimize.py
python3 -B model/resistance.py
python3 -B model/budget.py
python3 -B model/bound.py
python3 -B model/shared.py
python3 -B model/temperatures.py
python3 -B model/trade.py
python3 -B model/margin.py
python3 -B model/audit.py
```

* [Steady ranking](results/ranked.csv) groups [closed roots](results/grid.csv) by cost basis, temperature and effective returned gas. The [rate-limited heater](results/heated.csv) uses actual gas volume and a fixed-bed costing model. Compare those columns within their own designs.
* [Wet associations](results/linked.csv) vary initial water inventory, not feed water fraction. [Repeated adsorption](results/coupled.csv) uses wet inlet fractions. In each table, blank fields are unavailable. A missing cut is a failed search from that start. An unresolved run failed to converge within tolerance. Leave failed rows out of the cost ranking.
* [Thermal and membrane sensitivities](results/sensitivity.csv) and [temperature search](results/temperatures.csv) and [shared cooling budget](results/margin.csv) use hypothetical solids, distinct from the first two groups. Price and heat use original CO₂ tonnes. Pressure is absolute bar, temperature columns °C, loadings mol/kg, UA kW/K, specific conductance W/kg/K, areas m² and inventory kg. Conductance per bed volume is W/m³/K.
* For the separate property checks in an environment with CoolProp 7.2.0, run `python3 -B model/gas.py`, `python3 -B model/states.py` and `python3 -B model/sensible.py`. The first two regenerate [gas.csv](results/gas.csv) and [states.csv](results/states.csv). The last prints enthalpy differences used in [utilities.py](model/utilities.py) and a pure-gas fugacity check.
