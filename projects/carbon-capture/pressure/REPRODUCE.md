# Reproduce the pressure and lifetime tests

[Decision](README.md) · [Results](results/) · [Model](model/)

Run from this directory with Python 3.10 or later. Keep the sibling [humid model and property tables](../humid/REPRODUCE.md) and project root intact. Tables are bundled. No network, paid software, credential or owner file is required. Regeneration overwrites local outputs. Run in a copy if preserving the supplied tables.

## Fast checks with the standard library

```sh
python3 -B model/check.py
python3 -B model/verify_switching.py
python3 -B model/bores_check.py .
python3 -B model/ledger.py
```

These verify the named cost rows, gas inventory and energy cap, independent seven-module arithmetic, stored axial balances, pressure network pricing, storage and lifetime totals. The last command rewrites [ledger.csv](results/ledger.csv) from the priced duty and selected pulse. The independent numerical implementations are AI checks, without third-party engineering certification.

## Physical inputs and conventional equipment

```sh
python3 -B model/sorbate.py
python3 -B model/steepness.py
python3 -B model/dryer.py
python3 -B model/endurance.py > results/endurance.csv
python3 -B model/diagnostics.py
python3 -B model/vessel.py > results/vessel.csv
python3 -B model/wall.py ../humid/model > results/wall.csv
(cd cyclic && python3 -B lifecycle.py > lifecycle.csv)
for code in switching flow_check header_use thermal_paths pressure_path verify_switching lifetime laminate zones blowdown network
do
  python3 -B "model/$code.py"
done
```

[Endurance](ENDURANCE.md) describes the optional published image-level check. The [material](MATERIAL.md) and [dryer](SLOPE.md) scripts retain numerical readings and provenance. To regenerate thermodynamic inputs in a separate environment with CoolProp 7.2.0, run the following before the corresponding price commands.

```sh
python3 -B model/fluid.py
python3 -B model/outlet_basis.py
python3 -B model/density.py
python3 -B model/sorbate.py --heos
python3 -B model/dryer.py --heos
(cd transfer && python3 -B case.py && python3 -B final_check.py)
python3 -B model/pressure_path.py transfer 32
python3 -B model/network.py 64
python3 -B model/storage.py --water
```

The [transfer subdirectory](transfer/README.md) also documents the optional, longer gas network search. Transfer texts record intermediate comparisons. The cost with pressure hardware is in [network.csv](results/network.csv).

## Cost searches and axial checks

```sh
for code in grid explore preheat qualified candidate bores bed
do
  python3 -B "model/$code.py"
done
python3 -B model/replay.py > results/replay.txt
python3 -B model/envelope.py
```

The interval search includes over 50 million fine boxes and can take tens of minutes. Its independent replay omits the fine pass. All pressure inputs are absolute bar. Hot and cold values are °C, swing is mol/kg, mobile volume is L/kg, period is seconds, adsorbent mass is kg, conductance is kW/K and prices are November 2022 USD per original kiln tonne of captured CO₂. The dry power and hot density tables provide the basis for separate route comparisons.

## Rebuild the nine-bed design

Compile the small optional C++17 kernel to a temporary shared library. It takes input arrays from Python and runs the same finite-volume cold balance and rate-limited hot hold as the separate [Python model](model/bed.py). Use the commands in order. The final refinement may take several minutes. Selected trajectories are replayed in Python.

```sh
scratch=$(mktemp -d)
c++ -std=c++17 -O3 -shared -fPIC model/fast.cpp -o "$scratch/fast.so"
python3 -B model/retune.py "$scratch/fast.so"
python3 -B model/columns.py "$scratch/fast.so"
python3 -B model/peaks.py
python3 -B model/pace.py "$scratch/fast.so"
python3 -B model/pulse.py "$scratch/fast.so"
for code in storage complete calendar_test ledger inerts check
do
  python3 -B "model/$code.py"
done
```

The [pulse table](results/pulse.csv) uses the detailed 35 m/s branch comparison. The [storage](results/storage.csv), [equipment total](results/complete.csv) and [service years](results/calendar.csv) each contain two rows per pulse. Fraction 1 uses the whole storage enthalpy span and 0.5 retains half as allowance. The last row uses the finer grid and half the span. The final ledger retains no calendar limit before the 210,000-cycle change. The ten-year alternative remains visible in the same rows.

For independent reuse, use [quote.py](model/quote.py) to test prices and purchase dates. For different cycle durations or strength retention, rerun the physical calculation and reprice capacity. Do not change the denominator alone. These programs are cost and mass-balance research tools. They give no pressure rating or procedure for operating equipment.

A standalone copy of the project passed the fast checks. Rebuilding the fixed seven-bed column there changed the reported subtotal by at most about 10⁻¹⁰ dollars per tonne. A separate rebuild of the selected 240-cell nine-bed pulse matched the saved duty and price fields within numerical tolerance.
