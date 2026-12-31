# Zero-Carbon Maritime Shipping Fuels (`maritime-fuels`)

> **Status:** Complete, independently AI-audited ([`AUDIT.md`](AUDIT.md), all `3 HIGH`, `6 MEDIUM`, and `6 LOW` findings resolved), and verified (**`84 / 84` checks passed, `0` failures** in [`verify_all.py`](verify_all.py)). Links directly to verified 2035 **best-site** green `NH₃` LP cost from [`../nitrogen-cycle/`](../nitrogen-cycle/) (`Pilbara FLEX_HB_TANK = $590.60/t + $40/t` port/bunker adder = `$630.60/t`; compare Pohang `$768.7/t`, Sweden SE1 `$827.3/t`). Model results only — not realized fleet cuts or commercial charter quotes.

## Why This Matters

Global shipping emits **`~1.05 Gt CO₂e/yr`** (IMO Fourth GHG Study 2020: `1,076 Mt CO₂e` total; `740 Mt CO₂` international voyage-based; `32.55 Gt CO₂e` cumulative 2030–2060 at steady BAU). Choosing the wrong transitional fuel locks in decades of ships with **negative** climate savings.

## Headline Findings ([`results/marine_fuels.csv`](results/marine_fuels.csv))

1. **The hidden `e-NH₃` `N₂O` cliff is **`0.45%`** fuel-N — NOT `2.0%`:** Because `NH₃` is `82.2%` nitrogen by mass and `N₂O` has `AR6 GWP₁₀₀ = 273` (`44/28` mass conversion), **every `0.1%` of fuel-N emitted as `N₂O-N` adds `+138.0 g CO₂e₁₀₀/kWh_shaft` (`21%` of VLSFO's `657.0 g/kWh`)**.
   - At **`0.5%` N-to-`N₂O`**, `e-NH₃` + `5%` MGO pilot hits **`724.4 g/kWh` (`+10.3%` WORSE than VLSFO; `−2.21 Gt CO₂e` net harm 2030–2060)**. At **`2.0%`**, **`2,794.9 g/kWh` (`4.25×` VLSFO)**.
   - At **`0.1%` SCR**, **`172.3 g/kWh` (`−73.8%`, `$301.3/t CO₂e`, `15.88 Gt` avoided)**.
   - Even at **`0.02%` ultra-SCR** with `5%` MGO pilot, `e-NH₃` emits **`61.9 g/kWh` (`−90.6%`, `$248.7/t CO₂e`, `19.50 Gt` avoided) — still `+80%` above `e-MeOH`'s `34.3 g/kWh`**. Beating `e-MeOH` (`5%` MGO pilot) requires **both** `≤ 0.023%` N-to-`N₂O-N` **and** a zero-carbon pilot fuel (`29.1 g/kWh`).
2. **LNG dual-fuel LPDF (`3.1% CH₄` slip, FuelEU Maritime default; IMO 4th used `3.5%`) is worse than VLSFO on *both* `GWP₁₀₀` (`+6.4%`, `699.2 g/kWh`) and `GWP₂₀` (`+44.8%`, `951.1 g/kWh`)** (unburned `CH₄` excluded from TTW `CO₂`; `−1.38 Gt CO₂e` cumulative `CO₂e₁₀₀` gap 2030–2060). High-pressure HPDI (`0.2%` slip) avoids `17.3%` (`543.1 g/kWh`, **`−$79.6/t CO₂e`** solely from `$650/t` LNG < `$700/t` VLSFO).
3. **`e-MeOH` is the cleaner, smaller-tank drop-in winner where `CO₂` is cheap:** At `$60/t` biogenic/point-source `CO₂`, `e-MeOH` delivers **`34.3 g/kWh` (`−94.8%`, `$272.8/t CO₂e`)** in **`2.28×` VLSFO tank volume** (vs. `3.76×` for `e-NH₃`, **`6.17×` tanked / `4.3×` neat fluid for `LH₂`**). At `$200/t` DAC `CO₂`, `e-MeOH` rises to **`$385.6/t CO₂e`** (`$363.1/MWh_shaft`, `20.40 Gt` avoided).
4. **Battery propulsion serves short-sea (`20–800 nm`) and hits a mass/cost wall on oceans** ([`results/battery_range_wall.csv`](results/battery_range_wall.csv)): `20–50 nm` coastal ferries need **`5.1–12.8%` DWT** (`$0.5–$1.3M`), `100–800 nm` feeders **`2.4–18.9%` DWT**, while a realistic `80,000 DWT` **Kamsarmax bulk carrier (`9.0 MW` avg, `14 kn`)** needs **`34.0%` DWT (`$554.6M`) at `5,500 nm`** and **`64.9%` DWT (`$1,058.8M`) at `10,500 nm`** (excluding battery volume & displacement feedback).

## Directory & Reproduction

| File | Role |
|---|---|
| [`shipping_fuels.py`](shipping_fuels.py) | `10`-fuel thermodynamic/slip model, `KAMSARMAX_BULK_9MW` battery wall, 2030–2060 ledger |
| [`verify_all.py`](verify_all.py) | Automated verification suite (**`84 / 84` passed, `0` failures**) |
| [`AUDIT.md`](AUDIT.md) | Independent adversarial audit log & resolution record |
| [`LAB_ROADMAP.md`](LAB_ROADMAP.md) | 3 falsifiable gates (`N₂O` slip `≤0.02%`, port safety, `e-MeOH` `CO₂` parity) |

```bash
python3 projects/maritime-fuels/shipping_fuels.py && python3 projects/maritime-fuels/verify_all.py
```
