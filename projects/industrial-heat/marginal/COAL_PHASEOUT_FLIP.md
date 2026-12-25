# Coal-phaseout electrification timing rule (`2026–2035`): five coal-trapped grids

**P5 · Parametric accounting counterfactuals turning P5's 2025 coal-trap diagnostics into exact coal-retirement crossover fractions (`x*`), `AvgCI`/`MEF`/`COP_be` flip thresholds, and investment timing sequences across `DE-LU` (`EUR`), `PL` (`PLN`), `AU VIC1` (`AUD` ex-GST), `MISO MEC.ALTW` (`USD`), and `JP Shikoku` (`JPY` ex-10% tax) — strictly native currencies, zero FX pooling, zero new downloads, zero PJM data.**

> **Scope caveat:** These are **stylized parametric accounting counterfactuals** (`0% → 100%` coal replaced linearly by `VRE` at `0 kg/MWh` or `CCGT` at `376–400 kg/MWh` on historical `2025` hourly profiles), **NOT** full power-sector capacity-expansion or LMP re-equilibration models. Real grids retiring coal add BESS, transmission, demand response, and curtailment rules rather than leaving `6,000–7,200 h/yr` of raw negative residual load.

Four findings dominate:

1. **Waste-heat `HTHP 40 → 90 °C` (`COP = 3.50`) is CO₂-negative *today* (`x* = 0%`) in *all `5/5`* coal-trapped grids under the four average-mix metrics used here (`Avg_VRE`, `VRE_comp`, strict `VRE_surp`, `CCGT_phys`).** Current (`x = 0%`) strict `VRE_surp` cuts are: **`MISO −26.1%`, `AU VIC1 −18.2%`, `DE-LU −15.0%`, `JP Shikoku −10.7%`, and `PL −2.4%`** (expanding to `−53%..−95%` at `100%` coal exit). This does not extend to hours when a coal plant supplies the power (`+13%` to `+44%`), to `CZ` (`+17.1%`, [`MED_CEE.md`](MED_CEE.md)) or to other factors for `PL` (`+2.9%` to `+11.0%`, [`PL_DK.md`](PL_DK.md)); see [`CLAIMS_CHECK.md`](CLAIMS_CHECK.md).
2. **Relying on `AvgCI` mis-times deployment by `50–100 pp` of coal retirement — especially in `DE-LU`.** `DE-LU` `Avg_VRE` flags *every* technology (including `E-boiler 2.0/8`) as `"0% (now)"`, whereas strict **`VRE_surp`** (remaining positive-net-load hours stay on gas/oil + remaining coal!) requires **`56.7%` exit for `WH40→120`, `60.7%` for `HP60a(.42)`, `83.8%` for `HP90a(.50)`, `96.5%` for `HP90a(.42)`, and `>100%` for `E-boiler 2.0/8` (`+0.9%` at `100%` VRE replacement, `+2.2%` at `100%` CCGT!).**
3. **Island / high-surplus grids (`AU VIC1`, `JP Shikoku`) flip *dramatically earlier* than continental fossil-balanced grids (`DE-LU`, `MISO`) under `Coal → VRE`.** Retiring coal 1:1 into VRE expands `nl_new ≤ 0` surplus hours from **`2,077 → 6,087 h/yr` (`VIC1`)** and **`745 → 7,202 h/yr` (`Shikoku`)**, collapsing strict `VRE_surp` intensity to `138.0` and `79.6 kg/MWh` and flipping *all `6/6` techs* by **`71.9%` (`VIC1`)** and **`65.7%` (`Shikoku`)**. By contrast, `MISO`'s BA-wide `nl_new` stays `> 0` (`601` nodal `≤$0` hrs unchanged) and `DE-LU` reaches only `771` surplus hrs (`394.4 kg/MWh`), keeping `E-boiler 2.0/8` trapped (`>100%`) in both grids — and in `MISO` (`+40.8%@100`!). *(Notice `JP Shikoku` `E-b 2.0/8` flips at `63.2%`, *before* `HP90a(.42)` at `65.7%`, because high `60.1%` gas backup restricts e-boiler operation to the cheapest midday surplus hours!)*
4. **Replacing coal with `CCGT` leaves `E-boiler 2.0/8` trapped (`>100%`) in `4/5` grids — and `EU ETS` power-price drops *backfire* on e-boilers!** Under `Coal → CCGT` (`376–400 kg/MWh`), `E-b 2.0/8` (`η = 0.99`) stays net CO₂-positive at `x = 100%` in `DE-LU (+2.2%)`, `PL (+2.5%)`, `JP Shikoku (+11.1%)`, and `MISO (+40.8%)` — flipping **only in `AU VIC1` (`80.6%`, `−18.8%@100`)** thanks to `2,077` baseline surplus hrs (`23.7%` of year). Worse, in `DE-LU` and `PL`, passing a `100%` coal→CCGT **`EU ETS €73.43/t` carbon-cost drop** into spot prices (`−€44.30/MWh` / `−PLN 175.09/MWh`) crashes `E-b 2.0/8` gas share (`69.0% → 15.5%` / `79.1% → 43.7%`) and **spikes `CCGT` emissions to `+50.5%` (`DE-LU`) and `+30.4%` (`PL`)**!

All figures are AI-checked modeled LP/MILP simulations on public `2025` caches; they do not represent power-system forecasts, site bills, human expert review, adoption, or realized emissions.

---

## 1. Coal-exit path snapshots (`x = 0% → 100%`)

`COP_be = mean(MEF) / GasEF_th` (`GasEF_th = 224.0` `DE-LU`/`PL`, `229.0` `VIC1`, `223.5` `MISO`, `218.6` `Shikoku`).

| Grid (`Cur`, Coal% @ EF → CCGT) | `x = 0%` `Avg` / `VRE_surp` (`COP_be`, `surp`) | `x = 50%` `VRE_surp` (`surp`) / `CCGT_phys` | `x = 100%` `VRE_surp` (`COP_be`, `surp`) / `CCGT_phys` (`COP_be`) |
|---|---|---|---|
| **`DE-LU`** (`EUR`, `21.8%` @ `1,032 → 385`) | `311.7` / `713.8` (`3.19`, `669 h`) | `617.9` (`699 h`) / `545.2` | `394.4` (`1.76`, `771 h`) / `375.3` (`1.68`) |
| **`PL`** (`PLN`, `53.0%` @ `971 → 385`) | `586.2` / `792.4` (`3.54`, `356 h`) | `709.0` (`356 h`) / `581.0` | `358.8` (`1.60`, `614 h`) / `369.6` (`1.65`) |
| **`AU VIC1`** (`AUD`, `61.0%` @ `1,150 → 390`) | `724.3` / `860.6` (`3.76`, `2,077 h`) | `800.4` (`2,441 h`) / `581.8` | `138.0` (`0.60`, `6,087 h`) / `303.0` (`1.32`) |
| **`MISO MEC.ALTW`** (`USD`, `29.3%` @ `950 → 400`) | `417.5` / `605.6` (`2.71`, `601 h`) | `524.1` (`601 h`) / `489.1` | `372.6` (`1.67`, `601 h`) / `372.6` (`1.67`) |
| **`JP Shikoku`** (`JPY`, `46.8%` @ `864 → 376`) | `446.6` / `730.6` (`3.34`, `745 h`) | `607.0` (`1,689 h`) / `551.4` | `79.6` (`0.36`, `7,202 h`) / `361.5` (`1.65`) |

*(Full `0/25/50/75/100%` tables and `Pure Spot` sensitivity rows in `/tmp/rgw_heat/coal_flip/run_out.txt`.)*

---

## 2. Exact coal-retirement flip fractions `x*` (`Basis A Fix50 + pwl_90`, fixed 2025 prices)

Format: `x*_AvgVRE` / **`x*_VREsrp`** / `x*_CCGT` (`[dVRE_surp@0% → @100%]`, `dCCGT@100%`).

| Grid | `WH40→90` (`3.50`) | `WH40→120` (`2.55`) | `HP60a(.42)` | `HP90a(.50)` | `HP90a(.42)` | **`E-b 2.0/8`** (`0.99`) |
|---|---|---|---|---|---|---|
| **`DE-LU`** (`COP`) | **`0%`** / **`0%`** / **`0%`** (`−15.0% → −53.2%`) | `0%` / **`56.7%`** / `34.4%` (`+19.0% → −34.1%`) | `0%` / **`60.7%`** / `38.3%` (`+20.7% → −31.3%`) | `0%` / **`83.8%`** / `65.1%` (`+40.3% → −18.6%`) | `0%` / **`96.5%`** / `87.2%` (`+56.1% → −4.7%`) | `0%` / **`>100%`** / **`>100%`** (`+29.9% → +0.9%`, `CCGT +2.2%`) |
| **`PL`** (`COP`) | **`0%`** / **`0%`** / **`0%`** (`−2.4% → −56.8%`) | `0%` / **`79.4%`** / `49.5%` (`+35.1% → −39.6%`) | `0.0%` / **`82.3%`** / `54.8%` (`+37.6% → −34.4%`) | `13.6%` / **`90.5%`** / `73.0%` (`+52.9% → −23.3%`) | `20.2%` / **`94.2%`** / `85.3%` (`+46.3% → −11.7%`) | `49.2%` / **`97.1%`** / **`>100%`** (`+28.8% → −3.3%`, `CCGT +2.5%`) |
| **`AU VIC1`** | **`0%`** / **`0%`** / **`0%`** (`−18.2% → −92.9%`) | `20.5%` / **`53.9%`** / `20.0%` (`+14.5% → −89.1%`) | `17.0%` / **`48.7%`** / `14.1%` (`+9.7% → −88.3%`) | `30.2%` / **`64.6%`** / `40.2%` (`+33.0% → −85.3%`) | `39.9%` / **`70.3%`** / `59.2%` (`+53.6% → −78.9%`) | `66.9%` / **`71.9%`** / **`80.6%`** (`+78.1% → −67.3%`, `CCGT −18.8%`) |
| **`MISO`** (`MEC.ALTW`) | **`0%`** / **`0%`** / **`0%`** (`−26.1% → −54.2%`) | `0%` / **`11.8%`** / `6.7%` (`+2.6% → −36.3%`) | `0%` / **`48.1%`** / `32.8%` (`+14.2% → −29.0%`) | `0%` / **`76.7%`** / `63.4%` (`+31.3% → −18.1%`) | `11.7%` / **`97.3%`** / `95.0%` (`+53.9% → −2.8%`) | `65.9%` / **`>100%`** / **`>100%`** (`+114.1% → +40.8%`, `CCGT +40.8%`) |
| **`JP Shikoku`** | **`0%`** / **`0%`** / **`0%`** (`−10.7% → −95.1%`) | `0%` / **`45.9%`** / `43.0%` (`+24.8% → −92.7%`) | `0%` / **`37.8%`** / `29.1%` (`+14.3% → −92.9%`) | `0%` / **`55.7%`** / `61.2%` (`+41.6% → −90.3%`) | `3.4%` / **`65.7%`** / `83.6%` (`+69.0% → −86.1%`) | `34.6%` / **`63.2%`** / **`>100%`** (`+59.1% → −35.4%`, `CCGT +11.1%`) |

*(Mean air-source `COP`s — `DE-LU`: `HP60a 2.48, HP90a(.42/.50) 1.76/2.10`; `PL`: `2.42, 1.74/2.07`; `VIC1`: `2.64, 1.84/2.19`; `MISO`: `2.41, 1.72/2.05`; `Shikoku`: `2.81, 1.90/2.27`. `Pure Spot` without levies/network shifts `x*_VREsrp` by `−1.2 to +2.6 pp` for HTHPs and `+1.6 to +14.5 pp` for `E-b 2.0/8` across grids that flip within `≤100%`.)*

---

## 3. Recommended investment timing sequence (strict `VRE_surp` rule)

- **Passes this CO₂ test now (`x = 0%`, all 5 grids; not a cost test, and dearer than gas in `MISO` and `VIC1` per [`NA_APAC_SECTOR_MACC.md`](NA_APAC_SECTOR_MACC.md)):** `WH 40 → 90 °C` (`COP ≥ 3.5`), plus `WH 40 → 120 °C` in `MISO` once coal drops `12%` (only `+2.6%` today).
- **Early coal exit (`~38%–61%` VRE replacement):** `HP60a(.42)` & `WH40→120` in `JP Shikoku` (`38–46%`), `MISO` (`48%` `HP60a`), `AU VIC1` (`49–54%`), and `DE-LU` (`57–61%`).
- **Late / deep coal exit (`~65%–97%` VRE replacement):** `HP90a` air-source across *all* five grids (`VIC1 65–70%`, `Shikoku 56–66%`, `MISO 77–97%`, `DE-LU 84–97%`, `PL 91–94%`).
- **Wait for near-complete exit or pair with curtailment-only dispatch (`E-b 2.0/8`):** Viable on `VRE_surp` at **`63%` (`Shikoku`)**, **`72%` (`VIC1`)**, and **`97%` (`PL`)** — **never on `CCGT` alone** except `VIC1` (`81%`). In **`DE-LU`** and **`MISO`**, uncurtailed `E-b 2.0/8` stays CO₂-positive even at `100%` coal retirement unless restricted to surplus/VRE-only hours or paired with real-time carbon pricing.

### Dispatch-signal re-optimization check (`Fix50 + pwl_90`)

| Grid | `VRE_reprice x=100%` `HP90a(.42)` | `VRE_reprice x=100%` `E-b 2.0/8` | `EU ETS` drop (`x=100%` `Coal→CCGT`) |
|---|---|---|---|
| **`DE-LU`** | `Gas 20.2%`, `−4.8%` (vs `−4.7%`) | `Gas 69.0%`, `+0.6%` (vs `+0.9%`) | `−€44.30/MWh` → `HP90a Gas 4.6% (−6.2%)`; **`E-b Gas 15.5% (+50.5%!)`** |
| **`PL`** | `Gas 44.1%`, `−12.0%` (vs `−11.7%`) | `Gas 76.8%`, `−5.6%` (vs `−3.3%`) | `−PLN 175.09/MWh` → `HP90a Gas 6.9% (−5.2%)`; **`E-b Gas 43.7% (+30.4%!)`** |
| **`AU VIC1`** | `Gas 10.4%`, `−85.5%` (vs `−78.9%`) | `Gas 10.4%`, `−88.4%` (vs `−67.3%`) | n/a (no national power ETS) |
| **`MISO`** | `Gas 8.4%`, `−2.8%` (unchanged) | `Gas 25.8%`, `+40.8%` (unchanged) | n/a |
| **`JP Shikoku`** | `Gas 2.1%`, `−91.6%` (vs `−86.1%`) | `Gas 4.3%`, `−93.5%` (vs `−35.4%`) | n/a |

---

## 4. Verification, reproduce & limits

- **Checks:** `max|rebill − LP| = 0.000010` (native units), `max_sim = 0.00e+00`, heat & cyclic TES closure `< 1e-5` across every solve. Zero new downloads; zero FX pooling; zero PJM data.

```bash
python3 -u projects/industrial-heat/marginal/coal_phaseout_flip.py
```

**Limits and remaining uncertainties:**
- **Accounting counterfactual ≠ power-sector equilibrium:** Fixing 2025 hourly prices/demand and scaling coal 1:1 into VRE creates extreme unbuffered surplus (`6,087 h VIC1`, `7,202 h Shikoku`) without modeling BESS, interconnectors, retirement of baseload heat/CHP must-run, or rebound demand.
- **Spatial & tariff proxies:** `MISO` uses BA-wide `EIA-930` coal/gas/wind/nuclear stack (so `nl_new > 0` holds all `8,760 h`, leaving only `601` nodal `MEC.ALTW ≤$0` surplus hrs) rather than `MN+IA` sub-regional CEMS displacement; `JP Shikoku` uses `CY2025` (`Yonden` direct + `Kyuden HV` wheeling proxy); `DE-LU` and `PL` `ETS_drop` assumes `100%` pass-through on coal-dominant (`>30%` fossil) hours without raising gas prices. Epistemic status: **AI-check parametric counterfactual simulation only** (no site bills, vendor quotes, human expert review, adoption, or realized emissions).

[Back to marginal-rate test](README.md) · [E-boiler steam](EBOILER_STEAM.md) · [Industrial heat](../README.md)
