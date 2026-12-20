# Zero-lookahead causal dispatch & forecast-error stress test across P5 grids

**P5 · Out-of-sample `2024 → 2025` causal audit across 9 grids (11 price zones, 4 native currencies — zero FX pooling, zero PJM data): `FR`, `DE-LU`, `ES`, `NL` (`EUR`), `AU SA1` (`AUD`), `ERCOT HB_WEST` / `HB_HOUSTON`, `NYISO N.Y.C.` / `NORTH`, `MISO MEC.ALTW` / `MINN.HUB` / `ILLINOIS.HUB` (`USD`), and `JP Kyushu` (`JPY`, `FY2024 → FY2025`).**

Reuses verified read-only 2024–2025 caches from prior P5 audits (`1.0 MW_th` flat process load, `0.8 MW_e` HP, `8.0 MWh_th` TES, `95%` RTE, `0.1%/h` standing loss, `Const COP = 2.5`, HiGHS LP prohibiting simultaneous cycling and discharging during price-floor hours when no peak alert is active). **Day-0 zero-leakage unit test passed:** perturbing `p[t >= 48 h]` by `+500` produces bit-identical committed Day-0 dispatch.

Four decisive empirical findings emerge:

1. **Pure rolling-horizon loss is negligible (`≤ 0.2%`) — real Day-Ahead vs Real-Time uncertainty costs `17–35%` of arbitrage savings.**
   - Across all 11 zones, **`Rolling 48 h` MPC** (commit today's 24 h, look ahead 48 h, zero future-week peeking) retains **`99.8%–100.0%`** of Oracle (`8,760 h`) wholesale energy-only savings and tracks CO₂ cuts within **`≤ 0.09 pp`**. Even **`Isolated 24 h`** (intraday-only, cyclic `s_0 = s_24 = 4 MWh_th`) retains **`90.3%–94.1%`**, showing **`6–10%`** of storage arbitrage comes from multi-day carryover (`FR 90.4%`, `JP Kyushu 90.3%`).
   - By contrast, on **observed 2025 `DA → RT`** pairs (`48 h` MPC committed on `DA`, settled financially at `RT`), **`NYISO N.Y.C.` retains `75.1%`**, **`NYISO NORTH` `64.8%`**, **`MISO MINN.HUB` `68.2%`**, **`MISO ILL.HUB` `76.8%`**, and **`ERCOT HB_HOU` `83.2%`** (`r(DA,RT) = 0.483–0.665`, `MAE = $10.37–$16.85/MWh`). `OrcDA@RT` matches `48hDA@RT` within `≤ 0.1 pp`, confirming the `17–35%` loss stems from genuine `DA→RT` forecast error rather than horizon length.
   - Under a **synthetic AR(1) forecast-error sweep** (`ρ = 0.7`, 5 seeds, `σ × std_2024`, zero 2025 scale leakage), calm European/Japanese markets retain **`98.5%–98.8%`** at `σ = 10%` and **`80.6%–82.8%`** at `σ = 50%`, whereas extreme-spike grids erode faster (`AU SA1`: `std_24 = 439.3 AUD`, `89.6% → 51.6%`, `C100 −27.2% → −5.9%`; `ERCOT HB_WEST`: `std_24 = $74.0`, `92.5% → 56.6%`, `CP0_450 −3.75% → +0.31%`).
2. **Additive `top200_nl` scarcity pricing works *without* oracle foresight — and exposes a real utility revenue-erosion caveat.**
   - Using a **strictly ex-ante 2024 threshold** (`τ_2024 = quantile(nl_2024, 1 − 200/N_2024)`, zero 2025 peeking) under `48 h` MPC, **`6/7` grids achieve `100.0%` recall** on 2025's actual top-200 residual-load hours (`FR 90.5%` precision, `DE-LU 76.3%`, `ES 73.0%`, `NL 70.4%`, `AU SA1 93.5%`, `ERCOT HB_WEST 92.2%`), retaining **`100.3%–112.0%`** of Oracle savings and full CO₂ cuts — **even with `±6%` AR(1) net-load forecast error (`99.8%–111.7%`)**.
   - **Inter-annual drift & revenue erosion:** Because 2025 residual load exceeded 2024's threshold on 6 grids, static `revE0` (no-TES baseline) **over-recovers `107.0%–142.0%`** (`JP Kyushu` FY25 fell below FY24 → **`127 h`, `63.5%` recall, `revE0 = 63.5%`, `81.2%` savings**). Causal **`Trail365`** (daily trailing 365-day quantile) tightens precision to **`81.0%–96.1%`** on the 6 grids (`98.5%–104.4%` savings) and nudges `JP Kyushu` to `140 h` (`70.0%` recall, `84.6%`). **Crucially**, an elastic `8 MWh` TES fleet dodges almost all triggered hours, collapsing realized **`revE1` to `0.0%–44.4%`** — proving pure `top200_nl` cannot carry `100%` of fixed network revenue on an all-flexible fleet without a wider scarcity window (`500–1,000 h`), annual true-up, or residual customer/volumetric fee.
3. **Demand-charge (`NCP` / `12-mo ratchet` / `5-class`) tariffs collapse catastrophically under realistic `48 h` MPC via two opposite failure modes.**
   - **Ratchet / peak overshoot (negative net savings!):** Without monthly/annual foresight, **`NYISO NYC ConEd SC-9 LT`** swings from Oracle **`+$15,244`** to **`−$2,764` (`−18.1%`)** (`+$6,697` energy vs `−$9,461` demand after a May `0.54 MW` spike); **`JP Kyushu HV r100` (`12-mo ratchet`)** swings from **`+¥1,574,591`** to **`−¥697,679` (`−44.3%`)** (June bumps `0.400 → 0.435 MW`, incurring `−¥695,618` across 12 months); **`FR TURPE 7 LU` (`5-class`)** collapses from **`+€52,943`** to **`−€253` (`−0.5%`)** (winter `Pointe` jumps `0.00 → 0.43 MW` while `HPB/HCB` stay frozen at `0.40 MW` vs Oracle `0.80 MW`).
   - **Peak-phobia (under-utilization):** On moderate **`NL Liander MS` (`€3.57/kW-mo`)**, Oracle hits `0.80 MW` in 8/12 months (`€61,946/yr`), whereas myopic `48 h` MPC sees the full monthly fee against just 2 days of spread, freezing monthly peaks at **`0.41–0.50 MW`** and forfeiting **`€49,348/yr` (`79.7%`!)**.
4. **Single-hour spike cliffs are `30.7×` larger on `ERCOT 4CP` than `top200_nl` — and `227%` lethal on Japan's `12-mo` ratchet.**
   - On **`ERCOT HB_WEST Oncor 4CP` (exact PUCT mean of 4 monthly peaks, `$75,130/MW-yr = $18,783/MW/CP`)**, ex-ante 2024 Jun–Sep alerts need `top-60 h/mo` (`305 h`) to hit `4/4` (`95.1%` savings); `top-5/15 h/mo` hit `2/4` (`60.7%–60.9%`), `top-30 h/mo` hits `3/4` (`79.6%`). **One single unpredicted `0.80 MW` spike during a `4CP` hour costs `$15,035` (`19.3%` of Oracle `$77,764`)**, vs **`$489` (`0.6%` of `$76,484`)** on `top200_nl` — **`30.7×` smaller**.
   - On **`MISO MEC.ALTW Ameren DS-3 12CP` (`$110.33/kW-yr`)**, missing 1 monthly peak (`Jul`) costs `8.3%` (`$90,922 → $83,411`); missing 3 shoulder-month peaks costs `24.0%` (`$69,072`). On **`JP Kyushu HV r100`**, one `0.80 MW` spike turns `+¥1,574,591` into **`−¥3,570,720` (`−226.8%`)**.

All results are AI-checked modeled HiGHS LP dispatches on a synthetic flat `1.0 MW_th` load using cached historical 2024–2025 data (no metered site bills, vendor quotes, human expert review, or realized emissions reductions; **zero PJM data used**).

---

## 1. Cached datasets (read-only SHA-256 verification) & pure horizon loss (Exp 1)

*All `2024` files: `8,784` physical hrs (`JP FY2024`: `8,760`). All `2025` files: `8,760` hrs. Occasional missing `nl` hours linearly interpolated (`FR`: `4`, `ES`: `36`, `ERCO`: `0` after CT alignment).*

| Zone (`Currency`) | Primary 2025 cache SHA-256 | Oracle (`8,760 h`) saved (CO₂ metric) | `Roll 168 h` (`%`, CO₂) | `Roll 48 h` (`%`, CO₂) | `Iso 24 h` (`%`, CO₂) |
|---|---|---:|---:|---:|---:|
| `FR` (`EUR`) | `87c17cfbee5f` (`ec_price_fr_2025`) | `64,924` (`−30.52% CurtNL`) | `99.8%` (`−30.43%`) | `99.8%` (`−30.43%`) | `90.4%` (`−27.10%`) |
| `DE-LU` (`EUR`) | `ceac50f930b3` (`smard_delu_24_25`) | `84,254` (`+2.28% CurtNL`) | `99.8%` (`+2.33%`) | `99.8%` (`+2.33%`) | `94.0%` (`+1.59%`) |
| `ES` (`EUR`) | `b5cb28fd249c` (`ree_spot_2025`) | `75,184` (`−6.93% CurtF`) | `100.0%` (`−6.93%`) | `100.0%` (`−6.93%`) | `93.7%` (`−6.92%`) |
| `NL` (`EUR`, `CC BY 4.0`) | `7a344f48a7ef` (`ec_nl_price_2025`) | `84,024` (`−3.87% CurtNL`) | `99.9%` (`−3.83%`) | `99.9%` (`−3.83%`) | `93.9%` (`−3.92%`) |
| `AU SA1` (`AUD`) | `b92d568c8d00` (`nem_cache.npz`) | `216,816` (`−27.24% C100`) | `99.9%` (`−27.21%`) | `99.9%` (`−27.21%`) | `94.1%` (`−25.89%`) |
| `ERCOT HB_WEST` (`USD`) | `d27154b2f2b3` (`RTMLZHBSPP_2025`) | `47,734` (`−3.75% CP0_450`) | `100.0%` (`−3.75%`) | `100.0%` (`−3.75%`) | `93.4%` (`−3.43%`) |
| `ERCOT HB_HOU` (`USD`) | `d27154b2f2b3` + `dam_2025_hou_pan` | `37,343` (`+0.97% CP0_450`) | `100.0%` (`+0.97%`) | `100.0%` (`+0.97%`) | `93.1%` (`+1.08%`) |
| `NYISO N.Y.C.` (`USD`) | `NYISO` zips + `NY CEMS 414.2` | `55,198` (`+0.83% CP0_chg`) | `99.9%` (`+0.83%`) | `99.9%` (`+0.83%`) | `92.3%` (`+1.45%`) |
| `NYISO NORTH` (`USD`) | `NYISO` zips + `NY CEMS 414.2` | `47,090` (`+0.42% CP0_chg`) | `99.9%` (`+0.43%`) | `99.9%` (`+0.42%`) | `92.1%` (`+1.02%`) |
| `MISO MEC.ALTW` (`USD`) | `a669d17a2aea` (`miso_rt_hubs_2025`) | `46,963` (`−2.41% CP0_chg`) | `100.0%` (`−2.41%`) | `100.0%` (`−2.41%`) | `92.6%` (`−2.54%`) |
| `JP Kyushu` (`JPY`) | `cf95e1aea783` (`spot_summary_2025`) | `7,987,931` (`+3.35% C100`) | `100.0%` (`+3.35%`) | `100.0%` (`+3.35%`) | `90.3%` (`+1.95%`) |

---

## 2. Observed `2025 DA → RT` mismatch (Exp 2a) & AR(1) price-error sweep (Exp 2b)

**Exp 2a — Real observed `2025 DA` commit settled at `2025 RT` (`USD`, `0.8/8`, `95%` RTE, `Const 2.5`):**

| Zone | `r(DA, RT)` | `MAE` (`$/MWh`) | `Orc RT` (`$`, CO₂) | `Orc DA@RT` (`%`) | `48 h RT` (`%`) | `48 h DA@RT` (`$`, `%`, CO₂) |
|---|---:|---:|---:|---:|---:|---:|
| `NYISO N.Y.C.` | `0.636` | `$16.85` | `$55,198` (`+0.83%`) | `75.2%` | `99.9%` | `$41,431` (`75.1%`, `+0.51%`) |
| `NYISO NORTH` | `0.665` | `$15.66` | `$47,090` (`+0.42%`) | `64.9%` | `99.9%` | `$30,518` (`64.8%`, `+0.22%`) |
| `MISO MINN.HUB` | `0.526` | `$16.35` | `$48,919` (`+2.22%`) | `68.2%` | `100.0%` | `$33,342` (`68.2%`, `+2.37%`) |
| `MISO ILL.HUB` | `0.565` | `$13.20` | `$42,490` (`+0.91%`) | `76.8%` | `100.0%` | `$32,622` (`76.8%`, `+1.21%`) |
| `ERCOT HB_HOU` | `0.483` | `$10.37` | `$37,343` (`+0.97%`) | `83.2%` | `100.0%` | `$31,076` (`83.2%`, `+0.97%`) |

**Exp 2b — Synthetic additive AR(1) forecast error** (`ρ = 0.7`, 5 seeds, `σ × std_2024`, `48 h` MPC; *clearly synthetic sensitivity where 2025 intraday/RT is not cached*):

| Zone (`std_2024`) | `σ = 0%` | `σ = 10%` | `σ = 25%` | `σ = 50%` |
|---|---:|---:|---:|---:|
| `FR` (`40.7 EUR`) | `99.8%` (`−30.43%`) | `98.6%` (`−29.97%`) | `93.4%` (`−28.12%`) | `80.8%` (`−24.20%`) |
| `DE-LU` (`52.7 EUR`) | `99.8%` (`+2.33%`) | `98.5%` (`+2.34%`) | `92.9%` (`+1.43%`) | `81.5%` (`−0.09%`) |
| `ES` (`45.9 EUR`) | `100.0%` (`−6.93%`) | `98.8%` (`−6.09%`) | `93.9%` (`−4.98%`) | `82.6%` (`−3.47%`) |
| `NL` (`49.5 EUR`) | `99.9%` (`−3.83%`) | `98.6%` (`−3.80%`) | `93.6%` (`−4.11%`) | `82.8%` (`−4.73%`) |
| `AU SA1` (`439.3 AUD`) | `99.9%` (`−27.21%`) | `89.6%` (`−21.16%`) | `68.6%` (`−12.24%`) | `51.6%` (`−5.88%`) |
| `ERCOT HB_WEST` (`74.0 USD`) | `100.0%` (`−3.75%`) | `92.5%` (`−2.69%`) | `75.9%` (`−1.13%`) | `56.6%` (`+0.31%`) |
| `JP Kyushu` (`5,193.9 JPY`) | `100.0%` (`+3.35%`) | `98.6%` (`+3.33%`) | `93.0%` (`+2.93%`) | `80.6%` (`+1.98%`) |

---

## 3. Zero-lookahead `top200_nl`: `2024 → 2025` ex-ante vs `Trail365` (Exp 3)

| Zone (`Currency`) | `n_trig` | Prec / Rec vs 2025 top-200 | `revE0` / `revE1` | `Oracle` saved (CO₂) | `Ex24 48 h` (`%`, CO₂) | `±3%` / `±6%` NL err | `Trail365` (`n`, P/R, `%`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `FR` (`EUR`) | `221` | `90.5% / 100.0%` | `110.5% / 44.4%` | `72,733` (`−30.27%`) | `100.3%` (`−30.18%`) | `100.1% / 99.8%` | `247 h`, `81.0%/100%`, `98.5%` |
| `DE-LU` (`EUR`) | `262` | `76.3% / 100.0%` | `131.0% / 28.9%` | `133,638` (`+2.17%`) | `112.0%` (`+2.19%`) | `111.9% / 111.7%` | `221 h`, `86.9%/96.0%`, `103.9%` |
| `ES` (`EUR`) | `274` | `73.0% / 100.0%` | `137.0% / 4.1%` | `97,906` (`−6.93%`) | `108.5%` (`−6.93%`) | `108.5% / 108.4%` | `239 h`, `83.7%/100%`, `104.4%` |
| `NL` (`EUR`) | `284` | `70.4% / 100.0%` | `142.0% / 24.0%` | `103,199` (`−4.10%`) | `108.4%` (`−4.08%`) | `108.3% / 107.9%` | `210 h`, `89.0%/93.5%`, `99.9%` |
| `AU SA1` (`AUD`) | `214` | `93.5% / 100.0%` | `107.0% / 0.2%` | `270,321` (`−27.24%`) | `101.2%` (`−27.21%`) | `100.9% / 100.8%` | `207 h`, `96.1%/99.5%`, `100.5%` |
| `ERCOT HB_WEST` (`USD`) | `217` | `92.2% / 100.0%` | `108.5% / 4.3%` | `76,484` (`−3.75%`) | `103.3%` (`−3.75%`) | `103.1% / 103.0%` | `207 h`, `96.1%/99.5%`, `101.4%` |
| `JP Kyushu` (`JPY`) | `127` | `100.0% / 63.5%` | `63.5% / 0.0%` | `15,438,114` (`+3.15%`) | `81.2%` (`+3.15%`) | `81.2% / 81.2%` | `140 h`, `100%/70.0%`, `84.6%` |

*Notes: (1) `Ex24` exceeds `100%` of Oracle on `FR`–`ERCOT` because `n_trig > 200` raises the unshifted `e0` baseline bill `b0_ex` (`revE0 > 100%`), creating extra avoided charges that TES sidesteps. (2) `rev_25` scope: `Exp 3` converts **capacity/demand charges only** into `top200_nl`, keeping volumetric network/levy charges (`NL_MS_VAR_MWH + EB_S4`, `DE WN_MS_HI` volumetric, `JP TD_HV_VOL + RE_LEVY`, and `FR` `TURPE 7 LU` volumetric `C` + `accise` while converting capacity `B` — reconciling `NL €103,199` here vs all-in `NL_IT.md €139,638`).*

---

## 4. Peak-tariff fragility showdown (Exp 4: `48 h` MPC & single `1 h` `0.80 MW` spike)

| Tariff structure (`Currency`) | `Oracle` saved (`err`) | Causal `48 h` MPC (`%`) | Single `1-hr 0.80 MW` spike (`%`) | Dominant failure mechanism |
|---|---:|---:|---:|---|
| **`ERCOT HB_WEST` `top200_nl`** (`USD`) | `$76,484` (`$0.000`) | *`103.3%` (`Ex24`)* | **`$75,994` (`99.4%`, `−$489`)** | Linear `0.5%`-scale exposure |
| `ERCOT HB_WEST` `Oncor 4CP` mean (`$75,130/MW-yr`) | `$77,764` (`$0.000`) | `60.9%` (`top-5h`, `2/4`), `79.6%` (`top-30h`, `3/4`), `95.1%` (`top-60h`, `4/4`) | **`$62,729` (`80.7%`, `−$15,035`)** | `30.7×` larger 1-hr cliff than `top200_nl` |
| `MISO MEC.ALTW` `Ameren DS-3 12CP` (`$110.33/kW-yr`) | `$90,922` (`$0.000`) | `$90,914` (`100.0%`, known `48 h/yr` window) | `$83,411` (`91.7%` 1-mo miss) / `$69,072` (`76.0%` 3-mo) | Shoulder-month miss forfeits full month |
| **`NYISO NYC` `ConEd SC-9 LT`** (`USD`) | `$15,244` (`$0.000`) | **`−$2,764` (`−18.1%`)** | **`−$1,238` (`−8.1%`)** | May `0.54 MW` overshoot (`+$6,697` E vs `−$9,461` dem) |
| **`NL` `Liander MS NCP`** (`EUR`)† | `€61,946` (`€0.000`) | **`€12,598` (`20.3%`)** | `€61,946` (`100.0%` — *July already `0.80 MW`*) | Peak-phobia freezes `48 h` peaks at `0.41–0.50 MW` |
| **`JP Kyushu` `HV r100` (`12-mo` ratchet)** (`JPY`) | `¥1,574,591` (`¥0.000`) | **`−¥697,679` (`−44.3%`)** | **`−¥3,570,720` (`−226.8%`)** | Jun `0.435 MW` locks `−¥695,618` across 12 mos |
| **`FR` `TURPE 7 LU` (`5-class`)** (`EUR`) | `€52,943` (`€0.000`) | **`−€253` (`−0.5%`)** | `€47,155` (`89.1%`, `Pointe` spike) | Winter `Pointe` jumps `0.00 → 0.43 MW`; `HPB/HCB` stuck `0.40` |

*†`NL Liander MS NCP` (`€61,946`) models the monthly `kW_max` NCP charge only (`€3.57/kW-mo`), omitting the `€2.29/kW-mo` contracted GTV (`0.40 MW × €27,480 = €10,992/yr`, reconciling `€50,954 + €10,992 = €61,946` vs `NL_IT.md:43`).*

---

## 5. Reproduce & limits

```bash
python3 projects/industrial-heat/marginal/causal_dispatch.py
```

**Limits and remaining uncertainties:**
- **Epistemic status:** AI-checked modeled HiGHS LP dispatches using cached 2024–2025 public data; no metered site bills, vendor quotes, human expert review, or realized emissions reductions; **zero PJM data used**.
- **Load & modeling simplifications:** Synthetic flat `1.0 MW_th` load, constant `COP = 2.5`, and `inject_spike` tests an unplanned `1 h` `0.80 MW` meter hit without re-optimizing adjacent hours. `MISO 12CP` lacks cached 2024 load, so `Exp 4` reports `1`- and `3`-month peak-miss sensitivities rather than ex-ante `2024→2025` alerts. `ERCOT 2025` uses a price-gated `450 kg/MWh` TX proxy (for CO₂-cut retention `%` only), and `ERCOT DAM HB_HOUSTON` deduplicates 2 Cartesian-joined DST fallback rows (`2025-11-02 02:00` → exact `8,760` CT hrs). `Rolling 48 h` `NCP`/ratchet MPC models a myopic operator seeing the monthly/ratchet charge once per `48 h` window (a calibrated multi-month peak-target controller would recover part of `NL`/`ConEd` value, though it still cannot prevent unplanned spikes or `12-mo` ratchet traps).
- **Synthetic vs observed error:** `Exp 2b` uses additive AR(1) noise scaled by `std_2024` (extreme-spike grids `AU SA1`/`ERCOT` exaggerate error relative to real pre-dispatch forecasts); `Exp 2a` uses actual published `DA` vs `RT` clearing prices.

[Back to marginal-rate test](README.md) · [Industrial heat](../README.md)