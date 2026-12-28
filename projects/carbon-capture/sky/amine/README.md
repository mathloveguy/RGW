# The reference resin in ordinary air

[Atmospheric benchmark](../physics/README.md) · [Model and data rights](MODEL.md) · [Weather plan](TRIAL.md) · [Accounting](ACCOUNTING.md) · [Timed comparison](../thermal/README.md)

Capture CO₂ from outdoor air on an amine resin. Remove residual air while cold. Heat the sealed cartridge, then extract moist gas. Route the first, relatively high-pressure gas to a separate cooler and the tail to a lower-pressure line. Let water condense before compressing to a common pressure. This idea is testable on a familiar resin. No plant or cartridge was operated here.

## How to read the results

* [Training search](DESIGN.md). 102,400 model evaluations over 1,024 operating points, 25 weather cells and four material interaction hypotheses. The lowest engineering and stretch subtotals are $74.79 and $13.45/t with adaptive pressure choice. Test fixed hardware separately.
* [Fixed comparison](settings.csv). A 12 mm bed uses 3, 18/3 or 35/12/3 kPa absolute. A 10 mm bed uses 10, 35/10 or 50/25/10. Each scheme uses the same vent slices within each bed. The third line requires changing both existing levels as well. [Water and pressure](purity.csv) and [heat matching](HEAT.md) can each be decisive.
* [Calendar weights](annual.csv). 36,239 eligible hours across five records, two beds and four interaction models. The 289,912 evaluations treat each hour as a repeating steady climate. See [exclusions](exclusions.csv) and [site support](sites.csv). Failed hours incur no start cost here. Records with zero qualified output cannot justify a bid. Mean recovery covers on-stream feed. Use closure-adjusted columns for solver accuracy.
* [Warm withdrawal](SHIFT.md) and [chronological trial](SEQUENCE.md). Cheaper lower-temperature heat could change the value of early release. The [causal test](../dispatch/README.md) charges all starts. The [finite thermal model](../thermal/README.md) lets residual loading and temperature respond to the valve.

## One reference balance

Daejeon 2024 station weather, gridded pressure, expanded window, model 1, design A. In 6,070 accepted hours the engineering case produces 102.81 kg CO₂ per dry kg per normalized year. Prices include pure-CO₂ compression work to 15 MPa. Full drying, impurities, standby, installation, storage and other services lack quotes.

| Item | Three-pressure engineering case | USD per gross tonne |
|---|---:|---:|
| Air fan, vacuum and dense compression | 50.47 + 53.85 + 88.56 kWh/t | 5.79 |
| Heat after assigned recovery | 8.633 GJ/t | 30.21 |
| Media | $7.64/kg over two years | 37.16 |
| Face | $30/m² annualized at 7.5% | 3.83 |
| Subtotal |  | **76.99** |

The second pressure level saves $3.63/t under idealized routing. Changing from two to three saves another **$0.54/t**. At 1.703 m² per actual t/y the latter advantage allows only $4.26/m² additional installation with zero added operating expense. Test two against one first. Under stretch assumptions the three-level configuration still costs $14.43/t before omissions. Even with free heat, within model 1 the smallest power, face and media sum across the stretch annual scenarios exceeds $5/t.

The [utility ledger](balance.csv) leaves **0.381 t per gross tonne** after the historical electricity plus boiler emissions sensitivity, versus 0.923 t with illustrative low-emission supplies. Media, capital, leaks, transport and durable storage would change both. Neither measures net removal.

## Rebuild

Work from this directory. Provided fitted coefficients bypass the raw archive. For optional refitting see [sources and terms](MODEL.md), then run `python3 -B fit.py /path/to/je3c00401_si_002.zip` and `python3 -B joint.py`. Preserve the original records before refitting. Use an absolute temporary directory R. Time series can take hours. The first block suffices for the central equilibrium assay.

```sh
R=$(mktemp -d)
for name in lock assay exchange sweep stages timeline
do
    c++ -O3 -std=c++17 "$name.cpp" -o "$R/$name" || exit 1
done
"$R/lock" select > settings.csv
"$R/assay"
"$R/exchange" > ramps.csv
python3 -B gas.py
python3 -B pinch.py

python3 -B design.py "$R/train"
"$R/sweep" < "$R/train" > "$R/grid.csv"
python3 -B score.py "$R/grid.csv"
python3 -B stagegrid.py | "$R/stages" > "$R/shift.csv"
python3 -B shift.py "$R/shift.csv"

python3 -B transfer.py inputs "$R/hours"
"$R/lock" < "$R/hours" > "$R/hourly.csv"
python3 -B transfer.py score "$R/hourly.csv"
python3 -B footprint.py

python3 -B sequence.py inputs "$R"
"$R/timeline" "$R/seasons" < "$R/schedules" > campaigns.csv
python3 -B sequence.py score campaigns.csv
```

The last input preparation also produces the seasons for [target materials](../target/CALENDAR.md) and [causal control](../dispatch/README.md). Use the finite-rate models for the proposed test.
