# PANDAPIPES-02 · Ambient temperature in a single pipe

In pandapipes 0.19.0, omitting `text_k` from `create_pipe` gives a **0 K** environment. On a 1 km hot-water pipe this produces **88.454 kW** of modeled heat loss versus **17.533 kW** using the specified 283.15 K ambient. Passing `None` or 283.15 explicitly gives the latter result. Omitting it from `create_pipes`, `create_pipe_from_parameters` or `create_pipes_from_parameters` inherits ambient. The released signature defaults to zero while its docstring specifies `None`. [Release source](https://github.com/e2nIEE/pandapipes/blob/8886d90566e7346590a7c466a7be4008f81b0af0/src/pandapipes/create.py#L468-L489)

| Fresh one-section pipe | Effective ambient (K) | Outlet (K) | Heat loss (kW) |
|---|---:|---:|---:|
| Single standard-type constructor, omitted | 0 | 342.569390 | 88.453900 |
| Three sibling constructors, omitted | 283.15 | 351.052753 | 17.532983 |
| Any constructor, explicit `None` or 283.15 | 283.15 | 351.052753 | 17.532983 |
| Any constructor, explicit 0 | 0 | 342.569390 | 88.453900 |

The [checker](pandapipes_check.py) imports the release, inspects the created table and reads the effective temperature from the solver’s branch array. It solves two junctions with a 4 bar, 353.15 K supply and 2 kg/s sink. The pipe is `ISOPLUS_DRE100_STD` or its matched parameters. For a direct calculation, the water model uses a constant heat capacity of 4,180 J/(kg K). With conductance 0.2543 W/(m K) × 1,000 m, the analytic outlet is `Ta + (Tin − Ta) exp(−254.3/(2 × 4180))`. All 16 fresh-network cases match within 1e−8 K. Heat loss is mass flow times heat capacity times temperature drop. At zero conductance both ambient choices yield zero loss. [Pipe properties](https://github.com/e2nIEE/pandapipes/blob/8886d90566e7346590a7c466a7be4008f81b0af0/src/pandapipes/std_types/library/Pipe.csv#L243) · [Steady thermal equation](https://github.com/e2nIEE/pandapipes/blob/8886d90566e7346590a7c466a7be4008f81b0af0/src/pandapipes/pf/derivative_toolbox.py#L163-L167)

## Changing ambient on the same network

The one-line constructor correction makes all four fresh constructors agree. A second fault appears if the same one-section network is solved twice. For `text_k=None`, changing ambient from 283.15 to 303.15 K leaves the effective value at 283.15 K and the loss at **17.533 kW**. With pandas 2.3.3 and its default copy-on-write setting off, the initializer fills a view of the input column in place. The first solve replaces its missing value with 283.15. Setting `sections=2` makes the initializer repeat values into a separate array and both solves then use the requested ambient. [Pipe initialization](https://github.com/e2nIEE/pandapipes/blob/8886d90566e7346590a7c466a7be4008f81b0af0/src/pandapipes/component_models/pipe_component.py#L143-L178)

The [tested two-line patch](pandapipes_ambient.patch) changes the default to `None` and applies the ambient substitution to a new array. On the reused one-section network the second solve now gives **303.15 K** effective ambient, **351.651967 K** outlet and **12.523559 kW** loss. Explicit numeric overrides, including zero, remain effective across both solves. Existing input tables containing zeros need provenance to distinguish intentional values from the old default.

## Reproduce

From the repository root, use a fresh local virtual environment. The checks used Python 3.12.7, pandapower 3.3.3, numpy 2.5.5, scipy 1.16.3 and the sequential NumPy backend.

```sh
python3.12 -m venv /tmp/pandapipes-ambient
. /tmp/pandapipes-ambient/bin/activate
python -m pip install pandapipes==0.19.0 pandas==2.3.3 numpy==2.5.5 scipy==1.16.3
audit=projects/grid-computation/oss-audits
python "$audit/pandapipes_check.py" --stage release
site=$(python -c 'import sysconfig; print(sysconfig.get_path("purelib"))')
patch -p1 -d "$site" < "$audit/pandapipes_ambient.patch"
python "$audit/pandapipes_check.py" --stage fixed
```

Applying only the constructor hunk can be checked with `--stage default-only`. The [earlier 300 kW network](repro_pandapipes_02_create_pipe_text_k_zero_default.py) also reproduced its reported 140.24 versus 25.78 kW loss on this release. After both changes its two constructors gave 25.78 kW. Both examples are simulations. Neither quantifies plant fuel use or emissions. No upstream report or patch was submitted.
