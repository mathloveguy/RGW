# Central & Southern Europe expansion: `CZ` (`CZK`), `HU` (`HUF`) & `SI` (`EUR`, 2024–2025)

**P5 · Strict `CC BY 4.0` licensing gate across Southern & Central Europe (`energy-charts.info` Bundesnetzagentur | SMARD.de, zero cross-grid FX pooling, zero PJM data). `PT`, `GR`, `SK`, `FI`, and `NO1` all returned `"The data provided herein is for private and internal use only..."` (non-`CC BY 4.0`) and are explicitly excluded; `CZ` (`CZK`), `HU` (`HUF`), and `SI` (`EUR`) all assert `CC BY 4.0` and capture three landmark archetypes: lignite+nuclear (`CZ`), Europe's fastest solar boom (`HU`, `20.1%` solar!), and Europe's real-world 5-time-block dynamic capacity tariff (`SI`, `Agencija za energijo`).**

Five findings stand out:

1. **`SI` (`EUR`): Europe's real-world 5-time-block dynamic capacity tariff (`AGEN_5blk`) *already* unlocks profitable `E-boiler` & `WH40` electrification — *without* the `0%` dual-fuel free-riding of `naive_top200`!** Under `AGEN_5blk` (`Skupina 2 SN`, `€1.87985 / 1.05262 / 0.12837 / 0 / 0` per `kW-mo`, active 2025 `ZTro-1` `I.–III. stopnja` `trošarina` `€1.53/MWh` [`≤10 GWh/yr`], `R_ref = €50,722/yr`), **`E-b 2.0/8` beats gas (`€65.64` vs `€66.64`, `80.1%` gas, `67% R_ref`)**, **`Stack .5+1.5` sits just above gas (`€66.84`, `82% R_ref`)**, and **`WH40 (3.5)` slashes cost by `33.4%` (`€44.39`, `−18.3% Phys, −€542/t, 81% R_ref`)** — collecting **`67%–82%` `R_ref`** from every dual-fuel hybrid (vs `0%` under `naive_top200`!). Even the unreduced statutory `ZTro-1` `€3.05/MWh` baseline (`AGEN_stat3.05`) keeps `E-b 2.0/8` below gas (`€65.95`, `64% R_ref`; `IV. stopnja` `>10 GWh/yr` is `€1.80/MWh`).
2. **`CZ` (`CZK`): lignite+hard-coal baseload makes `PhysMEF = 941.3 kg/MWh` (`COP_be = 4.20`) — trapping *even* `WH40 (COP = 3.50)`!** `CZ` (`33.3%` coal, `42.4%` nuclear, `CB −863 MW` net exporter) exhibits a **`2.5×` `AvgCI` vs `PhysMEF` chasm** (`369.4` / `COP_be 1.65` vs `941.3` / `COP_be 4.20`). Under `Fix50+pwl90_c`, **`WH40 (3.5)` cuts `LCOH` by `26.3%` (`CZK 1,218.40` vs `1,652.90` gas) and cuts `AvgCI −54.6%`, *yet raises `PhysMEF` by `+17.1%`* (`+20.2%` under `ČEZ_VN`)**! Meanwhile `AE_HP 90C` reads `−5.0%` on `AvgCI` vs **`+144.2%`** on `PhysMEF`.
3. **`HU` (`HUF`): `20.1%` domestic solar drives `HP90a` down to `28.8%` gas — yet `AvgCI` (`144.9`, `COP_be 0.65`) masks a `493.5 kg/MWh` (`COP_be 2.20`) `PhysMEF` trap!** Hungary's solar boom (`+1,082 MW` mean net imports) keeps `EmpMEF` low domestically (`17–74 kg/MWh`). Under `TITÁSZ_KÖF` (`15,924 HUF/kW-yr`), `E-b 2.0/8` sits at `100.0%` gas; `Fix50+pwl90_c` drops `HP90a` to `28.8%` gas (`−52.5% AvgCI`, **`+13.5% Phys`**) and `E-b 2.0/8` to `73.7%` gas (`−18.8% AvgCI`, **`+21.8% Phys`**). Only **`WH40 (3.5)` (`HUF 18,885.63`, `−38.1% Phys`, `−90,071 HUF/t`)** and `AE_HP 2.5` (`−13.1% Phys`) cut `PhysMEF` emissions.
4. **Universal `naive_top200` free-riding & strictly causal `2024 → 2025` `Fix50 + pwl_90` performance:** Across *all three grids* (`CZ`, `HU`, `SI`), `naive_top200` collects **`0%` `R_ref` on `12/12` dual-fuel hybrids**, while `Fix50+pwl90_c` restores **`50%–53%`**. Causal `2024 → 2025` `pwl_90` (`α = 0.50`) achieves **`Stat = 115.2%` (`CZ`), `113.3%` (`HU`), `103.6%` (`SI`)**, **`≤0 Rev% = 0.00%` on all `3/3`**, and slashes `1hSpk` **`281×–286×`** vs `top200_cliff`!
5. **Exact HiGHS MILP checks & Q4 `15-min` SDAC shift:** All `3/3` grids transitioned to `15-min` SDAC prices in Q4 `2025` (`15,387` raw pts, `dts=[900, 3600]`). Pure-spot `E-b 2.0/8` MILPs (`208–248` binary bins) match `guardLP` to **`±0.00` native units** (`gap = 0.0e+00`, `sim = 0.0e+00`, `neg_dis = 0.0`).

All figures are AI-checked modeled LP/MILP simulations on public `2024–2025` open data; they do not represent site bills, vendor quotes, human expert review, adoption, or realized emissions (**zero PJM data**).

---

## 1. Provenance, licensing gate & 2025 grid diagnostics

- **Excluded (non-`CC BY 4.0`):** `PT`, `GR`, `SK`, `FI`, `NO1` (`"private and internal use only"`).
- **FX policy (zero cross-grid pooling):** `SI` native `EUR`. Single disclosed ECB `2025` annual avg rates solely convert `SMARD EUR/MWh` + `DEA EUR` CAPEX to native currency: `EUR/CZK = 24.688` (`CZ`), `EUR/HUF = 397.77` (`HU`).
- **SHA-256 (`15` JSONs in `/tmp/rgw_heat/med_cee/`):**
  - `CZ`: `ec_price_cz_{2024,2025}` (`613d323da630`, `7bbd4c08703f`), `ec_pp_cz_{2024,2025}` (`904a1f28a46c`, `0ce536eb3e51`), `era5_cz_prague` (`1c45069e76c8`).
  - `HU`: `ec_price_hu_{2024,2025}` (`129c5fdcb374`, `2557bfb5a319`), `ec_pp_hu_{2024,2025}` (`0040edede277`, `cdbd94e06246`), `era5_hu_budapest` (`4b6398b7e613`).
  - `SI`: `ec_price_si_{2024,2025}` (`57bd257f2b82`, `79c1d783a6bc`), `ec_pp_si_{2024,2025}` (`def96c0a7b0c`, `36e6d7cdf39e`), `era5_si_ljubljana` (`3e541ec3df7e`).

| Grid (`Cur`, `nl_NaN`) | Mean spot | `≤0 h` (`raw`) | `T_air` (`°C`) | Coal / Solar / Nuc (`CB`) | `AvgCI` (`COP_be`) | `PhysMEF` (`COP_be`) | `EmpMEF` bins (`kg/MWh`) |
|---|---:|---:|---:|---|---|---|---|
| **`CZ`** (`CZK`, `0`) | `2,390.47` | `392` (`419`) | `10.54` | `33.3% / 6.6% / 42.4%` (`−863 MW`) | `369.4` (`1.65`) | **`941.3` (`4.20`)** | `≤0: 274 · 0–60: 570 · 60–120: 422 · >120: 278` |
| **`HU`** (`HUF`, `0`) | `43,163.73` | `344` (`344`) | `12.70` | `4.5% / 20.1% / 44.8%` (`+1,082 MW`) | `144.9` (`0.65`) | `493.5` (`2.20`) | `≤0: 17 · 0–60: 35 · 60–120: 69 · >120: 74` |
| **`SI`** (`EUR`, `23`) | `104.64` | `330` (`331`) | `11.49` | `13.7% / 5.8% / 41.2%` (`−53 MW`) | `171.8` (`0.77`) | `657.6` (`2.94`) | `≤0: 25 · 0–60: 56 · 60–120: 169 · >120: 152` |

*(Causal `2024 → 2025` `pwl_90` `α=0.50`: `CZ Stat 115.2%`, `1hSpk CZK 1,806,710 → 6,312/MW [286×]`; `HU 113.3%`, `HUF 69,763,800 → 247,837/MW [281×]`; `SI 103.6%`, `€63,403 → €222/MW [286×]`. All `3/3` have `≤0 Rev% = 0.00%`.)*

---

## 2. Native-currency `1.0 MW_th` results (`EU ETS €73.43/t` gas base; `LCOH / Gas% / ΔPhys% / %R_ref`)

### 2A. Czechia (`CZ`, `CZK` ex-VAT · `Gas = 1,652.90/MWh_th` · `R_ref = 1,445,368/yr` · `COP_75=2.02`, `COP_90=1.75`)

| Tariff | `AE_HP 2.5` | `HP90a 0.8/8` | `WH40 (3.5)` | `E-b 2.0/8` | `Stack .5+1.5/4+4` |
|---|---|---|---|---|---|
| `ČEZ_VN` | `1,724.85 / 0% / +68.4%` (`160%`) | `2,038.17 / 72.5% / +27.6%` (`103%`) | `1,355.34 / 0.1% / +20.2%` (`114%`) | `1,812.35 / 100% / 0.0%` (`0%`) | `1,896.00 / 76.5% / +20.6%` (`50%`) |
| `naive_top200` | `1,502.71 / 0% / +67.2%` (`40%`) | `1,769.33 / 54.9% / +47.5%` (**`0%`**) | `1,124.34 / 0.5% / +17.6%` (**`0%`**) | `1,633.92 / 78.6% / +35.9%` (**`0%`**) | `1,680.39 / 58.9% / +49.1%` (**`0%`**) |
| **`fix50_pwl90_c`** | `1,553.06 / 0% / +67.2%` (`70%`) | `1,851.83 / 54.9% / +47.5%` (`50%`) | **`1,218.40 / 2.2% / +17.1%`** (`52%`) | `1,716.41 / 78.6% / +35.9%` (`50%`) | `1,762.95 / 59.0% / +49.0%` (`50%`) |

*(Non-ETS gas `CZK 1,246.82`: `E-b 2.0/8` `CZK 1,389.53`, `82.6%` gas. `Causal 24→25 AE_HP 2.5 top200_cliff(α=0.50)`: `Rev = 70.2%`. `AE_HP 90C`: `AvgCI −5.0%` vs **`PhysMEF +144.2%`**!)*

### 2B. Hungary (`HU`, `HUF` ex-VAT · `Gas = 26,575.58/MWh_th` · `R_ref = 55,811,040/yr` · `COP_75=2.09`, `COP_90=1.79`)

| Tariff | `AE_HP 2.5` | `HP90a 0.8/8` | `WH40 (3.5)` | `E-b 2.0/8` | `Stack .5+1.5/4+4` |
|---|---|---|---|---|---|
| `TITÁSZ_KÖF` | `26,838.24 / 0% / −13.2%` (`114%`) | `30,700.67 / 64.6% / +1.9%` (`63%`) | `21,039.20 / 0.3% / −38.4%` (`84%`) | `29,144.60 / 100% / 0.0%` (`0%`) | `29,951.45 / 78.8% / −0.3%` (`28%`) |
| `naive_top200` | `22,482.59 / 0% / −13.1%` (`45%`) | `25,197.31 / 28.6% / +13.5%` (**`0%`**) | `15,530.55 / 0.4% / −38.6%` (**`0%`**) | `24,002.86 / 73.7% / +21.8%` (**`0%`**) | `24,006.77 / 47.9% / +16.5%` (**`0%`**) |
| **`fix50_pwl90_c`** | **`23,602.73 / 0% / −13.1%`** (`62%`) | `28,385.77 / 28.8% / +13.5%` (`50%`) | **`18,885.63 / 1.6% / −38.1%`** (`51%`) | `27,188.42 / 73.7% / +21.8%` (`50%`) | `27,198.64 / 48.2% / +16.5%` (`50%`) |

*(Standing fee `HUF 216,504/yr` = `+HUF 24.72/MWh_th` disclosed separately. Non-ETS gas `HUF 20,032.93`: `E-b 2.0/8` `HUF 22,214.19`, `78.1%` gas. `Causal AE_HP 2.5 top200_cliff(α=0.50)`: `Rev = 72.4%`. `HP90a` `fix50`: `AvgCI −52.5%` vs `Phys +13.5%`.)*

### 2C. Slovenia (`SI`, `EUR` ex-VAT · `Gas = €66.64/MWh_th` · `R_ref = €50,722/yr` · `COP_75=2.05`, `COP_90=1.77`)

| Tariff | `AE_HP 2.5` | `HP90a 0.8/8` | `WH40 (3.5)` | `E-b 2.0/8` | `Stack .5+1.5/4+4` |
|---|---|---|---|---|---|
| **`AGEN_5blk`** (`€1.53` active) | **`56.36 / 0% / +15.7%`** (`110%`) | `69.88 / 45.1% / +9.7%` (`76%`) | **`44.39 / 0.1% / −18.3%`** (`81%`) | **`65.64 / 80.1% / +11.1%`** (`67%`) | `66.84 / 57.0% / +12.4%` (`82%`) |
| `AGEN_stat3.05` (`€3.05` base) | `56.98 / 0% / +15.7%` (`110%`) | `70.33 / 47.0% / +8.5%` (`74%`) | `44.83 / 0.1% / −18.3%` (`81%`) | `65.95 / 80.7% / +9.5%` (`64%`) | `67.27 / 58.0% / +10.6%` (`78%`) |
| `naive_top200` | `50.54 / 0% / +15.8%` (`12%`) | `64.65 / 29.7% / +25.3%` (**`0%`**) | `39.44 / 0.2% / −18.2%` (**`0%`**) | `61.07 / 75.2% / +18.3%` (**`0%`**) | `61.27 / 48.3% / +23.0%` (**`0%`**) |
| **`fix50_pwl90_c`** | `53.37 / 0% / +15.9%` (`61%`) | `67.55 / 29.9% / +25.2%` (`50%`) | `42.67 / 1.0% / −18.4%` (`53%`) | `63.96 / 75.2% / +18.3%` (`50%`) | `64.18 / 48.5% / +22.9%` (`50%`) |

*(Statutory `SI` taxes: `ZTro-1` active 2025 `I.–III. stopnja` `€1.53/MWh` [`≤10 GWh/yr`, covers `3.50 GWh/yr` flat]; unreduced baseline `€3.05/MWh`; `IV. stopnja` [`>10 GWh/yr`] `€1.80/MWh`. Non-ETS gas `€57.11/MWh_th` includes `okoljska dajatev` `€30.85/tCO₂` = `€5.61/MWh_Hs` ex-VAT per `Uradni list RS, št. 75/2024`, eff. 10 Sep 2024: `E-b 2.0/8` `€56.65`, `78.1%` gas. `Causal AE_HP 2.5 top200_cliff(α=0.50)`: `Rev = 56.1%`. `WH40 Ab_Phy`: `AGEN_5blk −€542/t`, `AGEN_stat3.05 −€531/t`, `naive_top200 −€666/t`, `fix50_pwl90_c −€582/t`.)*

---

## 3. Verification, reproduce & limits

- **Global checks:** `max|rebill − LP| = 0.000030` (native units), `max_sim = 0.00e+00`, heat & cyclic TES closure `< 1e-5`, zero LT→HT flow in `Stack`.
- **Exact HiGHS MILP (`E-b 2.0/8`, pure wholesale spot, all `net_mc ≤ 0` binary):** `CZ 248` bins (`CZK 11,346,346.13`, `diff +0.00`), `HU 214` bins (`HUF 186,801,443.26`, `diff +0.00`), `SI 208` bins (`€474,883.87`, `diff −0.00`); all `gap = 0.0e+00`, `sim = 0.0e+00`, `neg_dis = 0.0`.

```bash
python3 -u projects/industrial-heat/marginal/med_cee_dispatch.py
```

**Limits and remaining uncertainties:**
- **Exclusions & FX:** `PT`, `GR`, `SK`, `FI`, `NO1` excluded under `CC BY 4.0` gate; `CZ`/`HU` translate `2024` and `2025` `SMARD` prices using single `ECB 2025` averages (`24.688`/`397.77`) and omit small minor fees (`CZ OTE` ~`5–6 CZK/MWh`, `SI OVE+SPTE` capacity surcharge).
- **Cross-border & modeling simplifications:** `PhysMEF` tags domestic thermal stack (`385` fallback when thermal `<50 MW`) without separating neighbor import origins (`HU +1,082 MW`, `CZ −863 MW`). `TTF` + generic gas grid tolls proxy local industrial gas contracts; `SI` `AGEN_5blk` omits public holidays (weekdays vs weekends only) and models `dogovorjena moč` at exact optimal monthly maxima (no excess-power penalty). Epistemic status: **AI-check modeled simulation only** (no site bills, vendor quotes, human expert review, adoption, or realized emissions).

[Back to marginal-rate test](README.md) · [Coal-phaseout flip](COAL_PHASEOUT_FLIP.md) · [Industrial heat](../README.md)
