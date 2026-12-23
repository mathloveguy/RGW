# Ontario (`IESO Class A 5CP`) & New England (`ISO-NE`) 2024–2025 industrial heat-pump & thermal-storage audit

[Post-renewal follow-up](ontario/README.md) uses October and November 2026 day-ahead prices plus settlement adjustments. The post-April 2025 hourly gap in this earlier comparison remains open.

**P5 · Zero-auth public data across two cold-climate, low-coal North American grids — strictly native currency per grid (`CAD` ex-HST for Ontario, `USD` for New England; zero FX pooling, zero PJM data, zero CAPTCHA/login bypass).**

- **Ontario (`IESO`, `reports-public.ieso.ca`, EST year-round, zero coal since 2014):** Complete `CY2024` (`8,784` exact hrs: `HOEP`, `Demand`, `GenOutputbyFuelHourly`) + `Jan–Apr 2025` pre-MRP `HOEP` (`2,880` hrs ending right before the **May 1, 2025 Market Renewal Program `MRP` transition**) + complete `CY2025` `Demand` (`8,759` hrs; solely `2025-05-01 HE1` cutover interpolated), `GenOutputbyFuelHourly` (`8,760` hrs), and official **Final `2025` `5CP` peaks (`PUB_ICIPeakTracker_2025.xml`)**. *Because `reports-public.ieso.ca` retains only a rolling 90-day window of post-May-1-2025 `MRP` `OZP` XMLs (`2026-09-21..2026-12-20`), no May–Dec 2025 prices are fabricated.*
- **New England (`ISO-NE`, `iso-ne.com/histRpts`, exact `8,760` physical `America/New_York` hrs):** Complete `CY2025` `DA` and `RT` final LMPs across `.Z.NEMASSBOST` (Boston), `.H.INTERNAL_HUB`, `.Z.MAINE` (wind), `.Z.CONNECTICUT`, and `.Z.NEWHAMPSHIRE`, paired with `EIA-930 2025 ISNE`, `Eversource Greater Boston G-3`, `ISO-NE FCA 16 SENE`, and `EIA 2025 MA` industrial gas (`$14.88/Mcf`).

Four decisive empirical findings emerge:

1. **Ontario `Class A 5CP` Global Adjustment is the world's steepest coincident-peak cliff — `25.1×` (to `29.6×`) harsher per missed hour than `top200_nl`.**
   - Under `2024` settled total GA (`CAD 8.007B`, distinct-day top-5 `116,234 MW`), **`Class A 5CP`** equals **`CAD 344,425/MW-yr` (`CAD 68,885/MW` per CP hour)** — saving **`CAD 164,375/yr`** (`65.5%`, `6.3–12.7 yr` PB) pure `5CP` on `Const 2.5` (`CAD 145,332` w/ `Toronto Hydro GS 50–999` NCP; `Toronto 90 °C`: **`CAD 150,033–158,855/yr`, `4.7–7.9 yr`**). At `2025`'s lower `~CAD 5.27B` pool (`122,975.00 MW` Final XML), `5CP` is **`CAD 214,271/MW-yr`** (`CAD 112,313/yr`); at Edgecom's blended **`CAD 405,000/MW-yr`** benchmark, **`CAD 188,604/yr`** (`4.1–6.5 yr` at `90 °C`).
   - **One single missed `5CP` hour (`0.80 MW` vs `0.00 MW`) costs `−CAD 55,108`** (`2024` pool; `−CAD 34,283` at `2025` pool; `−CAD 64,800` at `CAD 405k`), vs **`−CAD 2,192`** on revenue-neutral `top200_nl` (`2024` `rev = CAD 220,798`) — **`25.1×` smaller** (`29.6×` vs `CAD 405k`)!
   - **Ex-ante `2024 → 2025` `5CP` alert test (`PUB_ICIPeakTracker_2025.xml` Final Top 5):** Because summer 2025 ran hotter than 2024 (`max ON 24,862` vs `23,852 MW`), even the `2024 top-5 h` threshold (`τ = 23,356 MW`) expanded to **`66` alert hours** in Jun–Aug 2025 (`top-15 h → 114 h`, `top-30 h → 168 h`, `top-60 h → 224 h`), catching **`5/5` (`100%`)** of Final `5CP` hours (filtering realized `2025` `on_dem`, an upper bound vs day-ahead demand forecasts) — though sitting at `0.00 MW` across `66` hot-afternoon hours exceeds a single `8 MWh` TES tank (`8–10 h` duration)!
   - By contrast, **`Class B GA` (`CAD 70.10/MWh` 2024 avg) + `Toronto Hydro GS 50–999` (`EB-2023-0195`: `CAD 10.5170/kVA/30 d` + `CAD 2.8543/kW/30 d` + `CAD 14.00/MWh`)** slashes all-electric savings **`96.8%`** (`CAD 197,179 → CAD 6,363/yr`, **`161.5–327.3 yr` PB**).
2. **Canada's April 1, 2025 federal carbon-charge repeal (`15.25 → 0.00 ¢/m³`) breaks Ontario's hybrid spark spread despite an ultra-clean grid.**
   - Ontario generated **`0%` coal** (`2024`: `156.59 TWh`, `AvgCI = 65.0 kg/MWh` [hourly mean `63.0`], `dNL = 191.9`, `dFoss = 400.0` → **`COP_be = 0.29 / 0.88 / 1.83 < COP90 = 2.077`**; `2025`: `162.43 TWh`, gas rose `+26.5%` to `32.19 TWh`, `AvgCI = 79.3 kg/MWh`). `Jan–Apr 2025` pre-MRP `HOEP` jumped **`+79.5%` YoY** vs `Jan–Apr 2024` (`CAD 31.75 → 56.99/MWh`, `2,904` vs `2,880` hrs) and **`+77.1%`** vs full-year `CY2024` (`CAD 32.19/MWh`, `1.56% ≤ $0`).
   - Repealing the `15.25 ¢/m³` federal fuel charge cut **`Enbridge Rate 110`** (`Dawn`-direct indicative, `HHV 38.8 MJ/m³`, `η_HHV = 0.81`) **`−56.3%`** (`CAD 31.00 → 13.54/MWh_th`). At `post-Apr-1 (0 ¢/m³)`, **both `class_b_th` and `class_a_5cp_24` stay `100.0%` gas (`CAD 0` saved)**, and even `top200_nl_ga` saves just **`CAD 3,108/yr` (`89.1%` gas, `433–997 yr` PB)**. Under **`Pre-Apr-1 / Ontario EPS CAD 80/t`**, `top200_nl_ga` unlocks **`CAD 102,107/yr` (`3.8%` gas, `AvgCI −84.4%`, `Foss −9.3%`, `dNL −53.6%`, `CP0 −54.0%`, `13.2–30.3 yr`)**; under **`2026 EPS CAD 95/t`**, **`CAD 130,137/yr` (`1.8%` gas, `10.3–23.8 yr`)**.
3. **New England `ISO-NE` (`Boston`) delivers the fastest U.S. hybrid payback in P5 — `3.2–7.3 yr` — cutting every CO₂ metric.**
   - Driven by **`EIA 2025 MA` industrial gas = `$14.88/Mcf` (`$60.45/MWh_th`, `$529,505/yr`; Dec `$18.44/Mcf = $74.91/MWh_th`)** against a nearly coal-free grid (`EIA-930 2025 ISNE`: `115.28 TWh` demand, `0.24%` coal, `52.1%` gas, `23.8%` nuclear of demand [`0.28%` coal of `100.30 TWh` counted gen]; `AvgCI = 251.4 kg/MWh` → `COP_be AvgCI 1.12 / dNL 1.15 / Foss 1.85 < COP90 = 2.087`), **Boston `90 °C` hybrid** saves **`$150,404/yr` (`+28.4%`, `25.2%` gas, `6.5–15.1 yr`) even under unreformed `Eversource G-3 ($27.51/kW-mo) + FCA 16 ($2.639/kW-mo)`**, and **`$309,635–$310,752/yr` (`+58.5%–58.7%`, `14.2%–14.5%` gas, `3.2–7.3 yr` PB)** under `g3_fca_top200_nl` / `isone_fca16_40h` — cutting **`AvgCI −42.9%`, `Foss −10.5%`, `dNL −35.4%`, `CP0 −36.1%`**.
   - On all-electric `.Z.NEMASSBOST` (`0.8/8`), `Eversource G-3 + FCA 16` cuts savings **`88.3%`** (`$172,256 → $20,120/yr` const, `37.3–75.5 yr`; Boston `90 °C`: `$42,038` vs **`$217,189/yr`, `2.5–4.0 yr`**). On real **`2025 DA → RT`**, `ISO-NE` zones retain only **`64.3%–64.6%`** of `RT` arbitrage.
4. **MILP exclusivity checks:** `ON 2024 HOEP` (`78` bins): `diff = +CAD 0.00` (`neg_dis = 0.0`); `ISO-NE .Z.MAINE RT` (`125` bins): `+$1.66` (`2.0 MWh_th`); `.Z.NEMASSBOST RT` (`74` bins): `+$0.00` (`0.0 MWh_th`).

All figures are AI-checked modeled HiGHS LP/MILP dispatches on a synthetic flat `1.0 MW_th` load using public 2024–2025 data and published/indicative tariffs (no metered site bills, vendor quotes, human expert review, or realized emissions reductions; **zero PJM data used**).

---

## 1. Data sources & SHA-256 verification

| Dataset | Source & coverage | Size (bytes) | SHA-256 (prefix) | Verification |
|---|---|---:|---|---|
| `PUB_Demand_{2024,2025}.csv` | IESO EST (`8,784` / `8,759` hrs; `2025-05-01 HE1` interpolated) | `225,205 / 224,565` | `aae5bcedb4c6 / 24d5dfabd885` | Matches `ICIPeakTracker` peak day |
| `PUB_GenOutputbyFuelHourly_{2024,2025}.xml` | IESO EST (`8,784` / `8,760` hrs, `0` coal) | `7.11M / 7.92M` | `16cfd15b7f5b / a41cca8cc7a8` | `156.59 / 162.43 TWh` |
| `PUB_PriceHOEPPredispOR_{2024,2025}.csv` | IESO EST (`8,784` full `2024`; `2,880` Jan–Apr `2025`) | `464,835 / 155,593` | `4eca43f20bc0 / 27004c1feff1` | Exact end at MRP launch (`2025-05-01`) |
| `PUB_ICIPeakTracker_2025.xml` / `GA_202512.xml` | IESO Final `5CP` & Dec 2025 `Class B` (`−2.92 CAD/MWh`) | `11,701 / 919` | `24cc85c563cc / 67955132953b` | `122,975.00 MW` Final sum |
| `isone_{da,rt}_2025.csv` | `iso-ne.com/histRpts` (5 hubs/zones, `43,800` rows ea.) | `2.45M / 2.45M` | `ef453036a831 / 2a4beb1f2d13` | `0` errors; DST `02`/`02X` verified |
| `EIA930_BALANCE_2025_{Jan_Jun,Jul_Dec}.csv` | EIA Grid Monitor (`ISNE` UTC−1h → EST) | `47.57M / 48.26M` | `fac4bb991dfa / 1146158b9724` | **Exact match** to [`observed_inputs.csv`](observed_inputs.csv) |
| `era5_{toronto_2024,boston_2024_2025}.json` | Open-Meteo ERA5 (`UTC` → EST / `America/New_York`) | `210,491 / 210,504` | `ad096c6b66a6 / 12acfb57250f` | `0` NaNs; exact `2024` / `2025` |

*Official Final `2025` `5CP` (`PUB_ICIPeakTracker_2025.xml`, May 2025–Apr 2026 Base Period, 1-peak-hour/day ICI rule): `2025-06-24 HE19 (24,862.49 MW)`, `2025-08-11 HE18 (24,788.59)`, `2025-06-23 HE19 (24,712.22)`, `2025-07-24 HE17 (24,400.85)`, `2025-07-28 HE16 (24,210.85)`.*

---

## 2. Ontario `IESO` `CY2024` dispatch, `5CP` fragility & Apr 1 carbon repeal (`CAD` ex-HST)

*Indicative P5 `CAD` CAPEX (`~1.37×` USD, never pooled with USD): HP `CAD 480 / 1,535 / kW_th`, TES `CAD 68.5/kWh_th`, `7% / 15 yr`. `Toronto 90 °C` exact 2024: `T = 10.4 °C (−16.9..31.0)`, `COP90 = 2.077 (min 1.575)`.*

| Tariff (`0.8 MW / 8 MWh`, `95%` RTE) | `b0` (`CAD`) | `b1` (`CAD`) | Saved (`CAD / %`) | `pk` (`MW`) | `AvgCI` | `Foss` | `dNL` | `CP0` | Payback (yr) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `Const 2.5` `hoep_only` | `113,090` | `86,485` | `26,604` (`23.5%`) | `0.80` | `−13.63%` | `+2.32%` | `+4.49%` | `+3.97%` | `38.6–78.3` |
| `Const 2.5` `class_b_th` (`CAD 70.10/MWh`) | `473,657` | `467,294` | `6,363` (`1.3%`) | `0.44` | `−1.38%` | `+0.42%` | `+1.01%` | `+0.99%` | `161.5–327.3` |
| `Const 2.5` `class_a_5cp_24_th` (`CAD 344k`) | `365,124` | `219,792` | `145,332` (`39.8%`) | `0.44` | `−1.64%` | `+0.57%` | `+1.24%` | `+1.21%` | `7.1–14.3` |
| `Const 2.5` `class_a_5cp_24_only` | `250,860` | `86,485` | `164,375` (`65.5%`) | `0.80` | `−13.63%` | `+2.32%` | `+4.49%` | `+3.97%` | `6.3–12.7` |
| `Const 2.5` `class_a_5cp_25pool` (`CAD 214k`) | `198,798` | `86,485` | `112,313` (`56.5%`) | `0.80` | `−13.63%` | `+2.32%` | `+4.49%` | `+3.97%` | `9.2–18.5` |
| `Const 2.5` `class_a_5cp_405k` | `275,090` | `86,485` | `188,604` (`68.6%`) | `0.80` | `−13.63%` | `+2.32%` | `+4.49%` | `+3.97%` | `5.5–11.0` |
| **`Const 2.5` `top200_nl_ga_th`** (`CAD 2,536`) | `365,124` | `167,945` | **`197,179` (`54.0%`)** | `0.80` | `−13.58%` | `+2.19%` | `+4.30%` | `+3.78%` | **`5.2–10.6`** |
| `Toronto 90 °C` `class_b_th` | `586,347` | `569,335` | `17,012` (`2.9%`) | `0.59` | `−1.30%` | `+0.37%` | `+0.94%` | `+0.92%` | `43.8–69.4` |
| `Toronto 90 °C` `class_a_5cp_24_th` | `418,307` | `268,274` | `150,033` (`35.9%`) | `0.59` | `−1.46%` | `+0.50%` | `+1.14%` | `+1.11%` | `5.0–7.9` |
| **`Toronto 90 °C` `top200_nl_ga_th`** (`CAD 2,740`) | `418,307` | `204,780` | **`213,527` (`51.0%`)** | `0.80` | `−9.58%` | `+1.87%` | `+3.63%` | `+3.30%` | **`3.5–5.5`** |

**Hybrid `90 °C` vs `Enbridge Rate 110` (`EF = 218.36 kg/MWh_th`, `CAD` ex-HST; *Dawn-direct indicative*):**

| Carbon regime (`CAD/MWh_th`) | Tariff | Saved (`CAD / %`) | Gas share | `AvgCI` | `Foss` | `dNL` | `CP0` | Full-retrofit PB (yr) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `Post-Apr 1 (0 ¢/m³)` (`13.54`) | `class_b_th` / `class_a_5cp_24` | `0` (`0.0%`) | `100.0%` | `0.0%` | `0.0%` | `0.0%` | `0.0%` | `∞` |
| `Post-Apr 1 (0 ¢/m³)` (`13.54`) | `top200_nl_ga` | `3,108` (`+2.6%`) | `89.1%` | `−10.5%` | `−1.2%` | `−6.3%` | `−6.7%` | `432.9–996.9` |
| `Pre-Apr 1 / EPS $80` (`31.00`) | `class_b_th` | `0` (`0.0%`) | `100.0%` | `0.0%` | `0.0%` | `0.0%` | `0.0%` | `∞` |
| `Pre-Apr 1 / EPS $80` (`31.00`) | `class_a_5cp_24` | `18,915` (`+6.9%`) | `28.4%` | `−62.5%` | `−10.4%` | `−41.8%` | `−42.0%` | `71.1–163.8` |
| **`Pre-Apr 1 / EPS $80` (`31.00`)** | **`top200_nl_ga`** | **`102,107` (`+37.5%`)** | `3.8%` | **`−84.4%`** | **`−9.3%`** | **`−53.6%`** | **`−54.0%`** | **`13.2–30.3`** |
| `2026 EPS $95/t` (`34.28`) | `class_a_5cp_24` | `40,709` (`+13.5%`) | `18.5%` | `−70.8%` | `−10.5%` | `−46.9%` | `−47.1%` | `33.1–76.1` |
| **`2026 EPS $95/t` (`34.28`)** | **`top200_nl_ga`** | **`130,137` (`+43.2%`)** | `1.8%` | **`−86.0%`** | **`−9.2%`** | **`−54.7%`** | **`−55.1%`** | **`10.3–23.8`** |

---

## 3. New England `ISO-NE` `CY2025` dispatch, `DA → RT` & hybrid `90 °C` (`USD`)

*All-electric wholesale `rt_only` (`0.8/8`, `Const 2.5`): `.Z.NEMASSBOST` `RT $66.66` (`74 ≤ $0`, min `−$65.92`, `DA $68.67`, `$50,147`, `DA@RT 64.4%`); `.H.INTERNAL_HUB` `$65.88` (`74`, `$49,396`, `64.5%`); `.Z.MAINE` `$63.65` (`125 ≤ $0`, min `−$63.64`, `$49,926`, `64.4%`); `.Z.CONNECTICUT` `$64.41` (`74`, `$48,045`, `64.3%`); `.Z.NEWHAMPSHIRE` `$66.36` (`74`, `$50,037`, `64.6%`).*

| Zone / COP / Tariff (`0.8/8`, `95%` RTE) | `b0` (`$`) | `b1` (`$`) | Saved (`$ / %`) | Gas % / `pk` | `AvgCI` | `Foss` | `dNL` | `CP0` | Payback (yr) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `NEMASSBOST` `Const 2.5` `eversource_g3+fca` | `378,275` | `358,155` | `20,120` (`5.3%`) | `0.49 MW` | `−0.10%` | `+0.38%` | `+0.98%` | `+0.94%` | `37.3–75.5` |
| `NEMASSBOST` `Const 2.5` `isone_fca16_40h` | `246,227` | `183,543` | `62,684` (`25.5%`) | `0.80 MW` | `−2.15%` | `+1.58%` | `+6.36%` | `+5.62%` | `12.0–24.2` |
| **`NEMASSBOST` `Const 2.5` `g3_fca_top200_nl`** | `378,275` | `206,019` | **`172,256` (`45.5%`)** | `0.80 MW` | `−2.18%` | `+1.59%` | `+6.35%` | `+5.61%` | **`4.4–8.8`** |
| `NEMASSBOST` `Boston 90 °C` `eversource_g3+fca` | `490,878` | `448,841` | `42,038` (`8.6%`) | `0.67 MW` | `−0.26%` | `+0.31%` | `+0.99%` | `+0.90%` | `13.0–20.5` |
| **`NEMASSBOST` `Boston 90 °C` `g3_fca_top200_nl`** | `490,878` | `273,689` | **`217,189` (`44.2%`)** | `0.80 MW` | `−1.69%` | `+1.20%` | `+5.16%` | `+4.70%` | **`2.5–4.0`** |
| `MAINE` `Const 2.5` `eversource_g3+fca` / `top200` | `367.7k` | `348.1k / 195.8k` | `19,665 / 171,997` | `0.48 / 0.80` | `−0.07% / −2.11%` | `+0.37% / +1.60%` | `+0.96% / +6.22%` | `+0.92% / +5.02%` | `38.1–77.3` / `4.4–8.8` |
| **`Hybrid Boston 90 °C` `eversource_g3+fca`** | `529,505` | `379,101` | **`150,404` (`+28.4%`)** | `25.2%` gas | **`−37.3%`** | **`−11.7%`** | **`−33.4%`** | **`−33.8%`** | **`6.5–15.1`** |
| **`Hybrid Boston 90 °C` `isone_fca16_40h`** | `529,505` | `218,753` | **`310,752` (`+58.7%`)** | `14.2%` gas | **`−43.0%`** | **`−10.6%`** | **`−35.6%`** | **`−36.4%`** | **`3.2–7.3`** |
| **`Hybrid Boston 90 °C` `g3_fca_top200_nl`** | `529,505` | `219,870` | **`309,635` (`+58.5%`)** | `14.5%` gas | **`−42.9%`** | **`−10.5%`** | **`−35.4%`** | **`−36.1%`** | **`3.2–7.3`** |

*Note: `Boston 90 °C` (`ERA5 2025`): `T = 10.5 °C (−16.8..38.8)`, `COP90 = 2.087 (min 1.576)`. All direct re-billing checks pass with `err = $0.000` / `CAD 0.000`.*

---

## 4. Reproduce & limits

```bash
python3 projects/industrial-heat/marginal/ca_isone_dispatch.py
```

**Limits and remaining uncertainties:**
- **Epistemic status:** AI-checked modeled HiGHS LP/MILP dispatches on public 2024–2025 data and published/indicative tariffs; no metered site bills, vendor quotes, human expert review, or realized emissions reductions; **zero PJM data used**.
- **Ontario `MRP` retention gap & tariff approximations:** `reports-public.ieso.ca` keeps only 90 days of post-May-1-2025 `OZP` XMLs, so Ontario dispatch uses full `CY2024` `HOEP` (`8,784` hrs) plus `Jan–Apr 2025` `HOEP` (`2,880` hrs) and Final `2025` `5CP` peaks (`PUB_ICIPeakTracker_2025.xml`). `Enbridge Rate 110` (`EB-2025-0244`, Oct 1 2025) uses indicative *Dawn-direct* delivery including the temporary Q4 **`−2.3917 ¢/m³`** gas-supply cost-adjustment rider (`+CAD 2.74/MWh_th` excl. rider; `Western Canada` transport `5.2492 ¢/m³` adds `+CAD 4.94/MWh_th`) and requires **`≥ 40%` load factor / `≥ 1,865 m³/day`**. `Class A` eligibility generally requires `≥ 500 kW` (mfg/greenhouse) or `≥ 1 MW`; `0.4–0.8 MW` represents a host-plant incremental load. `2024` `5CP` pool (`CAD 8.007B`) and `2025` (`~CAD 5.27B`) reflect published annual totals rather than monthly settlement ledgers. `2025` `Class B` avg = `CAD 45.65/MWh` (`Feb = 3.00` approx).
- **New England simplifications:** `EIA-930 2025 ISNE` omits `coal`/`oil` during mild/summer periods (`1,680` / `1,655` hrs zeroed) and uses net EFs (`400/750/950 kg/MWh`); `Eversource G-3` (`$27.51/kW-mo`) excludes small volumetric delivery/rider fees and fixed `$370/mo` customer fee (cancels in savings); **`FCA 16` (`$2.639/kW-mo`) covers `Jun 2025–May 2026` (`FCA 15` `Jan–May 2025` was `$3.980/kW-mo` SENE, `$2.611` ROP, `$2.477` NNE)**; `MAINE` applies `Boston G-3` rates strictly for tariff-design comparison; `top200_nl` assumes oracle foresight (see [`CAUSAL_DISPATCH.md`](CAUSAL_DISPATCH.md) for causal retention and dual-fuel free-riding caveats).

[Back to marginal-rate test](README.md) · [Industrial heat](../README.md)