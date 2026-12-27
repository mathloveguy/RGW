# Reproduce the dispatch comparison

[Results](README.md) · [Method](METHOD.md) · [Parent study](../README.md)

Run from this directory in a scratch copy. Commands regenerate their named tables. Python 3.10+, a C++17 compiler and the checked-in inputs suffice for the main replay. SciPy and NumPy are used for the optional searches and cold-storage linear program. The recorded run used Python 3.14 and SciPy 1.17.1. The [underlying pressure and water tables](../pressure/REPRODUCE.md) can be used as supplied. No web access is needed to recalculate from the checked-in weather inputs.

## The shortest checks

* Read [decision.csv](decision.csv) next to [package.csv](package.csv). Monetary columns are November 2022 US dollars per original kiln tonne captured unless a different unit is shown. `headroom` is the installed budget before omitted items, using the common annual burden. A failed screen can still have an attractive price.
* Run `python3 -B allocation_check.py duties.csv allocation.csv` for the independent numerical integration. Run `python3 -B delivery_check.py example_192.csv` for a Python replay of an early cold and hot cycle.
* For a quick column replay, compile the kernel below and run `python3 -B sweep_check.py "$lib" inputs.csv --index 1 --cells 12 --bits 20 --timed --margin .001`. This reproduces the second row of [sweep.csv](sweep.csv) at the two-zone split **before** chiller investment. The three rows there use indices 0 through 2. The full package also optimizes continuous heat allocation and chiller investment.

## Detailed replay

These commands take several minutes or longer. The kernel retains the old `bed` entry point and exposes the timed `trajectory` and `varying_feed` interfaces.

```sh
scratch=$(mktemp -d)
lib="$scratch/cycle.so"
c++ -std=c++17 -O3 -shared -fPIC ../pressure/model/fast.cpp -o "$lib"

python3 -B reproduce.py "$lib"
python3 -B assist_heat.py
python3 -B integrated.py "$lib"
python3 -B allocate_heat.py
python3 -B periods.py
python3 -B mixing.py "$lib" duties.csv inputs.csv > mixing.csv
python3 -B financed.py "$lib"
python3 -B package.py "$lib"
python3 -B foil.py
python3 -B pore_budget.py
python3 -B delay.py
python3 -B hybrid.py
python3 -B closure.py "$lib"
python3 -B precool.py "$lib"
python3 -B decision.py
python3 -B opportunity.py
python3 -B axial.py
python3 -B wash.py "$lib"
python3 -B lattice.py "$lib"
python3 -B lattice.py "$lib" --staged
python3 -B lattice.py "$lib" --rich
python3 -B lattice.py "$lib" --weekly
python3 -B lattice.py "$lib" --temperate
python3 -B junction.py
python3 -B stops.py "$lib"
python3 -B faces.py "$lib"
python3 -B distributor.py
python3 -B envelope.py
c++ -std=c++17 -O3 -shared -fPIC backflow.cpp -o "$scratch/gas.so"
python3 -B backflow.py "$scratch/gas.so"
python3 -B packing.py "$lib" "$scratch/gas.so"
python3 -B leakage.py "$scratch/gas.so"
python3 -B compact.py "$lib" --gas "$scratch/gas.so"
python3 -B compact.py "$lib" --gas "$scratch/gas.so" --redistribute
python3 -B compact.py "$lib" --gas "$scratch/gas.so" --trim
python3 -B compact.py "$lib" --gas "$scratch/gas.so" --season
python3 -B compact.py "$lib" --gas "$scratch/gas.so" --mild
python3 -B compact.py "$lib" --gas "$scratch/gas.so" --ends
python3 -B targets.py
python3 -B residual.py "$lib"
python3 -B reservoir.py
```

Use the saved input tables as the definition of each design point.

| Inputs | Outputs and scope |
|---|---|
| [designs.csv](designs.csv) | [Column](columns.csv), [price](prices.csv), [annual operation](annual.csv), [gas passages](geometry.csv) and [raw gas split](cascade.csv). The optimizer used different price fields across rows. `optimized` in the price table marks the heat path count for that search. |
| [inputs.csv](inputs.csv) | [Joint geometry](joint.csv), [unassisted duties](duties.csv), [heat and climate sensitivity](sensitivity.csv), [heat allocation](allocation.csv), [calendar pricing](periods.csv) and [mixed receivers](mixing.csv). These use the original feed dose without the later reserve. |
| [finance_inputs.csv](finance_inputs.csv) | [Reoptimized chiller cases](financed.csv) and [year and outage transfers](calendar_cost.csv). `fit` uses the `foil` point with 0.0004 L/kg additional total free volume. The other coordinates stay fixed. The derived rows in [package.csv](package.csv) use both the joint and financial input files at the same 0.1% dose reserve. |
| [Rinse input](rinse.csv) plus the two preceding files | [Rinse, reserve and stagnant pore sensitivities](wash.csv) at a 10 s delay. |
| [First bore array](lattice_input.csv), [12 zones](staged_input.csv), [3.8 mol/kg](rich_input.csv) and [three stops](weekly_input.csv) | [Zone comparison](lattice.csv), [staged](staged.csv), [higher capacity](rich.csv), [outage case](weekly.csv) and [junction limits](junction.csv). In these inputs the case field selects the same two thermal paths. The CLI switch sets the capacity and calendar. |
| [Wider passages](faces_input.csv) | [Face area, tube and wash costs](faces.csv) with 12 staged contacts and 3.8 mol/kg. |

The [few-contact cases](COMPACT.md) pair each input with a replay bearing the same name without the input suffix. Use [fixed cuts](compact_input.csv), [variable cuts](redistribute_input.csv), [local search](trim_input.csv), [three-stop search](season_input.csv), [temperature correction](mild_input.csv) and [end plates](ends_input.csv). The mild command resets a single temperature on the saved season design, preserves relative rise and writes its own inputs. [Cost thresholds](targets.csv), [fabrication limits](fabrication.csv), [patch sizes](patches.csv) and [residual heat](RESIDUAL.md) use these replays. All rows for the original season input fail the heat limit.

The [intermediate calendar](temperate_input.csv) also supplies [a 12-zone point](temperate.csv). [Minimum outage counts](STOPS.md) and [continuous bore transport](BACKFLOW.md) use the matching lattice or expanded point and its calculated outputs. Compile the separate gas solver before replaying the latter.

The [axial calculation](AXIAL.md) consumes the package, joint and finance tables. [Round bores](LATTICE.md) and [face constraints](FACES.md) use their own transport and area tests. The [pore test](PORES.md), [gas blending](DELAY.md), [dryer replay](CLOSURE.md), [carrier](FOIL.md) and [storage](STORAGE.md) describe the follow-up tables and their different assumptions. [Weather counts](../weather/README.md), [outage bins](../weather/CALENDAR.md) and the [hourly sequence](../weather/chronology.csv) can be rebuilt in the weather directory using `weather.py`, `outages.py` and `chronology.py` with NOAA access or a local `--raw` directory. The original downloaded station files are excluded.

## Optional search provenance

These are **not required** for the replays. Each command can take hours on one CPU. Seeds and design bounds are in the scripts. The two first searches used seeds 2812 and 7128. The joint search used 2412 and the financed searches used 1904. Keep the best saved points as the reproduction inputs. The intermediate optimizer traces are intentionally omitted.

```sh
python3 -B tune_dispatch.py "$lib" fixed thin warm aged thin_limit standard mean warm_aged cool broader
python3 -B tune_dispatch.py "$lib" season loop coolest reserve loop_cold loop_cool loop_thin loop_aged --rounds 36 --seed 7128
python3 -B integrated.py "$lib" --search year shift fluid long chiller fluid_shift
python3 -B financed.py "$lib" --search flat summer block transfer
python3 -B financed.py "$lib" --search foil bridge worn warm_foil --cells 3 --rounds 30
python3 -B financed.py "$lib" --search short medium fast --cells 2 --rounds 29
python3 -B financed.py "$lib" --search bundle bundle_loop bundle_year --cells 2 --rounds 35
python3 -B financed.py "$lib" --search deep --cells 3 --rounds 28
python3 -B wash.py "$lib" --search
python3 -B lattice.py "$lib" --search
python3 -B lattice.py "$lib" --search --staged
python3 -B lattice.py "$lib" --search --rich
python3 -B lattice.py "$lib" --search --weekly
python3 -B lattice.py "$lib" --search --temperate
python3 -B faces.py "$lib" --search
python3 -B compact.py "$lib" --search
python3 -B compact.py "$lib" --search --redistribute
python3 -B compact.py "$lib" --search --trim
python3 -B compact.py "$lib" --search --season
python3 -B compact.py "$lib" --search --ends
```

Each `evaluation` is a search call number, not a validation count. Different candidates can result from compiler or optimizer differences. Early searches also predate the final warm-flow allowance, peak-delivery charge and mean floor on cooling nameplate. The 12 cells per section, 960 time steps and 20 dose bits in the saved-point replay supersede the exploratory prices at 2–3 cells, 160–240 time steps and 14 bits. A point can move outside a constraint at the finer grid. The model searches neither all geometries nor all control policies. All derivations, calculations and reviews here are AI work.

The rinse and round-passage searches write their best inputs directly. Run them in a separate copy. The rinse search used seed 3792. The bore searches used 5829, 6721, 6832, 6840 and 3981 respectively, and the larger face layout used 7918. The compact search used 8652 with 2, 3 or 4 mixed contacts. Variable cuts used seed 9004 and 42 generations. The local, three-stop and end-plate searches all start from the saved variable cuts with seeds 1773, 4211 and 9967 respectively and 36 generations. The staged searches use one mixed zone per cut and 160 time steps. Their final replay retains one mixed zone per cut at 960 steps. The coupled membrane pass rounds time steps up to a multiple of the number of simultaneous feed contacts. The conditional cost is a saved-point calculation, not an optimizer convergence certificate.
