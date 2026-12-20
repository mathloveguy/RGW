# Dual-fuel network-fee free-riding, revenue-neutral tariff design & grid-connection CAPEX audit (2025)

**P5 · Closing the two policy and engineering gaps exposed by [`EBOILER_STEAM.md`](EBOILER_STEAM.md): (1) testing exact ex-tax network-revenue recovery across 5 concrete tariff designs for all-electric and dual-fuel hybrid loads (`FR`, `DE-LU`, `ES`, `NL`, `IT-North`; strictly `EUR`, zero FX pooling, zero PJM data), and (2) quantifying the incremental substation/grid-connection reinforcement CAPEX break-even (`€/kW_e` above `0.8 MW_e`, `25 yr`, `7%` WACC) for oversized `2–4 MW_e` electric boilers versus `0.8–1.6 MW_e` HTHPs.**

Four findings govern how utilities can collect network revenue *without* triggering the `std100`/`MTA3` shutdown cliff — and why substation upgrade costs rarely overturn `E-boiler 2.0/8`'s `LCOH` lead against air-source `120 °C` HTHPs:

1. **Naive `top200_nl` (`α = 0`) creates severe network-revenue shortfalls even for *all-electric* loads (`−27%` to `−79%`) — and collects `€0` (`−100%`) from *every* dual-fuel hybrid across all 5 `EUR` grids.** Calibrating reference annual network revenue `R_ref` on a static flat `0.40 MW_e` (`1.0 MW_th / COP 2.5`, `3,504 MWh_e/yr`) benchmark customer, all-electric `HP 0.8/8` sheds peak-200 demand from `0.80 → 0.08–0.29 MW`, cutting network revenue to **`72.9%` (`FR`)**, **`44.7%` (`DE-LU`, `NL`)**, **`38.0%` (`ES`)**, and **`20.9%` (`IT-N`)** of `R_ref`. Both dual-fuel hybrids (`HP90a 0.8/8` and `E-b 2.0/8`) shift 100% onto gas during the 200 scarcity hours (`scPk = 0.00 MW`), paying **`0.0%` of `R_ref`** (`−€40k` to `−€216k/yr` shortfall per site).
2. **Customer-level Fixed Reservation + `top200_nl` (`Basis A`, `α = 0.50–0.75`) eliminates the shutdown cliff *and* keeps the full curtailment/CO₂ signal — whereas `per-kW_e` `Basis B` and `NCP_monthly` penalize flexibility.** Under `Basis A`, `α × R_ref` is non-distortionary: dual-fuel `Gas%`, `scPk = 0.00 MW`, and `ΔPhys%` are **identical** across `α = 0.00..1.00`, guaranteeing **`50%–75%` of `R_ref`** from dual-fuel hybrids and **`60.5%–86.5%` (`α=0.50`) / `80.2%–93.2%` (`α=0.75`)** from all-electric `HP 0.8/8`, while preserving peak shaving (`scPk = 0.08–0.29 MW`, unlike `α = 1.00` flat which lets all-electric loads hit `0.80 MW` in scarcity hours). By contrast, scaling the fixed fee by connected `MW_e` (`Basis B`, `α=0.50`) charges `E-b 2.0 MW` **`250%` of `R_ref`** (`2.5× HP 0.8 MW`), flipping `E-b 2.0/8` above `HP90a` in `FR` (`€59.1` vs `€56.1`), `NL` (`€91.9` vs `€76.4`), and `IT-N` (`€122.4` vs `€97.6`). **`NCP_monthly`** is the worst design: it over-collects **`124%–174%` in `FR`/`DE-LU`/`ES`/`NL` (`100.1%` in `IT-N`)** on all-electric `HP 0.8/8` while slashing `TES` CO₂ cuts (`FR −30.5% → −20.3%`, `ES −6.9% → −3.7%`, `NL −4.0% → +0.4%`, `IT-N → 0.0%`), and drives **`NL` `E-b 2.0/8` to `100%` gas (`0%` revenue)**.
3. **Volumetric exemptions (`Vol_neg_ex` / `Vol_nl20_ex`) avoid fixed charges and work *only* in high-clean-hour `FR` — failing on revenue recovery in `DE-LU`, `NL`, and `IT-N`.** On `FR` flat hybrids, `Vol_neg_ex` collects `112.3%` (`HP90a`) and `126.8%` (`E-b 2.0/8`) of `R_ref` (`Vol_nl20_ex`: `100.4%` / `94.7%`), yet raises gas share `+5–10 pp` (`−4 to −9 pp` less CO₂ cut) and leaves all-electric `scPk = 0.80 MW` unshaved. On `DE-LU`/`NL`/`IT-N` `E-b 2.0/8`, `Vol_neg_ex` recovers only **`38.6%` / `36.2%` / `0.0%`**, and `Vol_nl20_ex` plunges to **`4.5%` / `12.4%` / `0.0%`**. Real metered `VEA_62`/`VEA_33` loads confirm the same instability across load shapes (`FR` `76.5%–115.0%`; `DE-LU` `3.3%–65.2%`).
4. **Incremental substation/grid-connection CAPEX (`CRF(7%, 25 yr) = 0.085811`, `€100/kW_e = €0.98/MWh_th` per `MW_e`) rarely overturns `E-boiler 2.0/8` vs air-source `HP120a`, but flips `4.0/24` and `FR` waste-heat comparisons quickly.** Across `FR`, `DE-LU`, `ES`, and `NL` (both `spot` and `Fix50+t200`), **`E-b 2.0/8` (`+1.2 MW_e`) beats `HP120a` (`0.8 MW_e`) up to `+€955 to +€1,208/kW_e`** (`2.4×–3.0×` above heavy `€400/kW_e` upgrades; on `FR VEA_62`, **`E-b 2.0/24`** vs `HP120a 1.6/8` breaks even at `+€3,561/kW_e`!). Against `40 °C` waste-heat `HP120w`, `E-b 2.0/8` breaks even at **`+€325–€327/kW_e` (`FR`)**, **`+€870/kW_e` (`ES`)**, and **`<€0` (`DE-LU`/`NL`, `HP120w` wins outright)**; **`E-b 4.0/24` (`+3.2 MW_e`)** breaks even at **`+€342–€506/kW_e` vs `HP120a`** and **`+€93–€95/kW_e` (`FR`) / `+€261–€262/kW_e` (`ES`) vs `HP120w`**.

All figures are AI-checked modeled LP/MILP simulations on public 2025 datasets; they do not represent utility filings, vendor connection quotes, human expert review, or realized emissions (**zero PJM data**).

---

## 1. Reference network revenue `R_ref` (`0.40 MW_e` flat, `3,504 MWh_e/yr`, `EUR` ex-tax)

Pure network fees exclude electricity spot price and fixed energy taxes/levies (held identical across all 5 designs within each grid). Note `ES 6.1TD_exIEE` excludes the `5.11%` `IEE` tax multiplier (explaining slight bill differences vs `EBOILER_STEAM.md` §3A).

| Grid | Legacy tariff | `R_ref` (`€/yr`) | `R_ref` (`€/MW-yr`) | Fixed tax/levy (`€/MWh`) | Gas (`€/MWh_th`) | `MEF` |
|---|---|---:|---:|---:|---:|---|
| **`FR`** | `TURPE 7 LU` (ex-accise) | `58,121.80` | `145,304` | `0.50` (`accise EI`) | `69.60` | `CurtNL` |
| `DE-LU` | `std100` (`€100/kW-yr`) | `40,000.00` | `100,000` | `13.03` (`IND_LEVIES`) | `68.27` | `CurtPB` |
| `ES` | `6.1TD_exIEE` (seg 4) | `44,916.03` | `112,290` | `0.00` (ex-`IEE`) | `51.78` | `CurtF` |
| `NL` | `Liander MS` (ex-`EB`) | `107,318.40` | `268,296` | `3.21` (`EB S5 zakelijk`) | `75.48` | `CurtNL` |
| `IT-N` | `MTA3_exAcc` | `215,828.22` | `539,571` | `0.00` (`accisa >1.2 GWh`) | `55.27` | `CurtNL` |

---

## 2. Flat `1.0 MW_th`: network revenue recovery (`% of R_ref`), `scPk` & `ΔPhys%`

`dPhys%` compares all-electric `HP 0.8/8` against same-HP no-TES `spot`, and dual-fuel hybrids (`HP90a`, `E-b 2.0/8`) against the `1,962.2 tCO₂/yr` gas baseline. Full 9-design × 3-tech × 5-grid tables are in `/tmp/rgw_heat/rev_neut/run_out.txt`.

| Grid | Technology | `Legacy` `%Rref / ΔPhys` | `top200 (α=0)` `%Rref / scPk / ΔPhys` | **`Fix50+t200`** `%Rref / ΔPhys` | **`Fix75+t200`** `%Rref / ΔPhys` | `Fix100` `scPk` | `Vol_neg_ex` `%Rref / ΔPhys` | `Vol_nl20_ex` `%Rref / ΔPhys` | `NCP_mo` `%Rref / ΔPhys` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`FR`** | `All-el HP 0.8/8` | `111.9% / −28.8%` | `72.9% / 0.29 / −30.5%` | **`86.5% / −30.5%`** | `93.2% / −30.5%` | `0.80` | `94.1% / −30.4%` | `87.1% / −30.2%` | `138.0% / −20.3%` |
| `FR` | `Hyb HP90a 0.8/8` | `126.2% / −82.4%` | `0.0% / 0.00 / −86.7%` | **`50.0% / −86.7%`** | `75.0% / −86.7%` | `0.80` | `112.3% / −82.5%` | `100.4% / −81.7%` | `170.9% / −83.6%` |
| `FR` | `Hyb E-b 2.0/8` | `155.6% / −57.7%` | `0.0% / 0.00 / −67.9%` | **`50.0% / −67.9%`** | `75.0% / −67.9%` | `0.00` | `126.8% / −59.2%` | `94.7% / −59.0%` | `219.7% / −51.3%` |
| **`DE-LU`** | `All-el HP 0.8/8` | `182.4% / +1.2%` | `44.7% / 0.18 / +0.3%` | `72.4% / +0.3%` | `86.2% / +0.3%` | `0.80` | `95.1% / +0.3%` | `83.9% / +0.3%` | `174.1% / −0.2%` |
| `DE-LU` | `Hyb HP90a 0.8/8` | `200.0% / +55.7%` | `0.0% / 0.00 / +55.7%` | `50.0% / +55.7%` | `75.0% / +55.7%` | `0.00` | `82.1% / +40.8%` | `59.6% / +38.0%` | `170.2% / +50.2%` |
| `DE-LU` | `Hyb E-b 2.0/8` | `0.0% / 0.0%` | `0.0% / 0.00 / +33.1%` | `50.0% / +33.1%` | `75.0% / +33.1%` | `0.00` | `38.6% / +24.2%` | `4.5% / +28.6%` | `103.0% / +4.9%` |
| **`ES`** | `All-el HP 0.8/8` | `75.5% / −6.7%` | `38.0% / 0.15 / −6.9%` | **`69.0% / −6.9%`** | `84.5% / −6.9%` | `0.52` | `93.3% / −7.0%` | `79.8% / −6.9%` | `166.1% / −3.7%` |
| `ES` | `Hyb HP90a 0.8/8` | `62.5% / −20.3%` | `0.0% / 0.00 / −21.2%` | **`50.0% / −21.2%`** | `75.0% / −21.2%` | `0.00` | `84.7% / −20.5%` | `67.5% / −20.4%` | `175.7% / −21.0%` |
| `ES` | `Hyb E-b 2.0/8` | `75.4% / +7.9%` | `0.0% / 0.00 / +11.7%` | `50.0% / +11.7%` | `75.0% / +11.7%` | `0.00` | `95.5% / +6.5%` | `55.8% / +7.7%` | `138.3% / +2.8%` |
| **`NL`** | `All-el HP 0.8/8` | `127.2% / −3.9%` | `44.7% / 0.18 / −4.0%` | **`72.4% / −4.0%`** | `86.2% / −4.0%` | `0.80` | `94.9% / −4.0%` | `81.3% / −3.9%` | `123.8% / +0.4%` |
| `NL` | `Hyb HP90a 0.8/8` | `133.3% / −26.7%` | `0.0% / 0.00 / −28.3%` | **`50.0% / −28.3%`** | `75.0% / −28.3%` | `0.00` | `92.0% / −26.1%` | `61.2% / −25.5%` | `141.5% / −26.4%` |
| `NL` | `Hyb E-b 2.0/8` | `84.9% / −11.7%` | `0.0% / 0.00 / −13.6%` | **`50.0% / −13.6%`** | `75.0% / −13.6%` | `0.00` | `36.2% / −20.0%` | `12.4% / −16.9%` | `0.0% / 0.0%` |
| **`IT-N`** | `All-el HP 0.8/8` | `109.8% / −0.5%` | `20.9% / 0.08 / −0.4%` | `60.5% / −0.4%` | `80.2% / −0.4%` | `0.80` | `102.0% / −0.6%` | `81.9% / −0.6%` | `100.1% / 0.0%` |
| `IT-N` | `Hyb HP90a 0.8/8` | `0.0% / 0.0%` | `0.0% / 0.00 / −20.6%` | `50.0% / −20.6%` | `75.0% / −20.6%` | `0.46` | `5.7% / −4.0%` | `0.0% / −12.5%` | `0.0% / 0.0%` |
| `IT-N` | `Hyb E-b 2.0/8` | `0.0% / 0.0%` | `0.0% / 0.00 / −4.7%` | `50.0% / −4.7%` | `75.0% / −4.7%` | `0.00` | `0.0% / −0.2%` | `0.0% / −4.7%` | `0.0% / 0.0%` |

**`Basis B` check (`α = 0.50` fixed fee scaled per `MW_e` connected — `E-b 2.0` pays `250%` vs `HP 0.8` `100%` of `R_ref`):** `FR` `E-b` `LCOH €45.8 → €59.1` (`HP90a €52.8 → €56.1`); `DE-LU` `€63.1 → €72.2` (`€71.0 → €73.3`); `ES` `€38.8 → €49.1` (`€50.3 → €52.9`); `NL` `€67.4 → €91.9` (`€70.2 → €76.4`); `IT-N` `€73.1 → €122.4` (`€85.3 → €97.6`). `Gas%` is unchanged once built, so `Basis B` acts as a pure entry barrier against oversized e-boilers.

---

## 3. Real metered `VEA 2016` loads (`FR` & `DE-LU`, `tsv=0e4a6f0394eb`)

| Site & Technology | `Legacy` `%Rref / ΔPhys` | `top200` `%Rref / ΔPhys` | **`Fix50+t200`** `%Rref / ΔPhys` | `Vol_neg_ex` `%Rref / ΔPhys` | `Vol_nl20_ex` `%Rref / ΔPhys` | `NCP_mo` `%Rref / ΔPhys` |
|---|---:|---:|---:|---:|---:|---:|
| `FR` `VEA_62` `HP90a` | `101.7% / −57.1%` | `0.0% / −61.0%` | **`50.0% / −61.0%`** | `78.1% / −57.6%` | `76.5% / −56.8%` | `166.6% / −56.8%` |
| `FR` `VEA_62` `E-b 2.0/8` | `121.9% / −40.3%` | `0.0% / −50.1%` | **`50.0% / −50.1%`** | `92.7% / −43.0%` | `80.1% / −42.4%` | `124.7% / −23.6%` |
| `FR` `VEA_33` `HP90a` | `119.0% / −75.6%` | `0.0% / −81.5%` | **`50.0% / −81.5%`** | `105.5% / −76.0%` | `103.9% / −75.1%` | `183.1% / −79.1%` |
| `FR` `VEA_33` `E-b 2.0/8` | `136.9% / −49.0%` | `0.0% / −60.3%` | **`50.0% / −60.3%`** | `115.0% / −52.0%` | `97.6% / −51.2%` | `177.4% / −36.3%` |
| `DE-LU` `VEA_62` `HP90a` | `184.7% / +33.0%` | `0.0% / +34.4%` | `50.0% / +34.4%` | `50.6% / +24.1%` | `36.4% / +22.7%` | `127.7% / +22.5%` |
| `DE-LU` `VEA_62` `E-b 2.0/8` | `0.0% / 0.0%` | `0.0% / +22.2%` | `50.0% / +22.2%` | `24.9% / +15.1%` | `3.3% / +18.8%` | `38.8% / +1.6%` |
| `DE-LU` `VEA_33` `HP90a` | `200.0% / +45.3%` | `0.0% / +45.3%` | `50.0% / +45.3%` | `65.2% / +31.7%` | `49.4% / +29.6%` | `144.3% / +34.7%` |
| `DE-LU` `VEA_33` `E-b 2.0/8` | `0.0% / 0.0%` | `0.0% / +25.6%` | `50.0% / +25.6%` | `28.6% / +17.6%` | `3.8% / +21.6%` | `63.4% / +2.6%` |

---

## 4. Grid-connection reinforcement CAPEX break-even (`€/kW_e` above `0.8 MW_e`, `25 yr`, `7%` WACC)

`CRF(7%, 25 yr) = 0.085811` → `€100/kW_e = €8,581/MW-yr = €0.98/MWh_th` per incremental `MW_e` (`P5` pressurized TES `€50/kWh_th`, `25 yr`). `HP120a` (`η_L = 0.42`) and `HP120w` (`COP 2.55`) stay at `0.8 MW_e` (`€0` incremental connection).

| Grid (`Regime`) | `HP120a` / `HP120w` | **`E-b 2.0/8`** (`+1.2 MW_e`): `@0 / @100 / @200 / @400` | BE vs `120a` / `120w` | **`E-b 4.0/24`** (`+3.2 MW_e`): `@0 / @100 / @200 / @400` | BE vs `120a` / `120w` |
|---|---:|---:|---:|---:|---:|
| **`FR`** (`spot`) | `53.87 / 45.99` | `42.15 / 43.32 / 44.50 / 46.85` | **`+997 / +327`** | `43.01 / 46.14 / 49.28 / 55.55` | **`+346 / +95`** |
| `FR` (`Fix50+t200`) | `57.47 / 49.65` | `45.83 / 47.01 / 48.19 / 50.54` | **`+990 / +325`** | `46.75 / 49.89 / 53.02 / 59.29` | **`+342 / +93`** |
| **`DE-LU`** (`spot`) | `69.34 / 54.81` | `56.25 / 57.42 / 58.60 / 60.95` | **`+1,114 / −122`** | `53.89 / 57.03 / 60.16 / 66.43` | `+493 / +29` |
| `DE-LU` (`Fix50+t200`) | `76.13 / 62.31` | `63.10 / 64.28 / 65.45 / 67.81` | **`+1,108 / −67`** | `63.54 / 66.68 / 69.81 / 76.08` | `+402 / −39` |
| **`ES`** (`spot`) | `50.44 / 46.47` | `36.24 / 37.42 / 38.60 / 40.95` | **`+1,208 / +870`** | `38.27 / 41.41 / 44.54 / 50.81` | `+388 / +261` |
| `ES` (`Fix50+t200`) | `53.00 / 49.04` | `38.81 / 39.98 / 41.16 / 43.51` | **`+1,208 / +870`** | `40.84 / 43.97 / 47.11 / 53.38` | `+388 / +262` |
| **`NL`** (`spot`) | `71.02 / 53.89` | `59.80 / 60.97 / 62.15 / 64.50` | **`+955 / −503`** | `55.15 / 58.29 / 61.42 / 67.69` | `+506 / −40` |
| `NL` (`Fix50+t200`) | `78.84 / 61.35` | `67.44 / 68.62 / 69.79 / 72.14` | **`+970 / −518`** | `63.55 / 66.69 / 69.82 / 76.09` | `+488 / −70` |

*Variable-load check (`FR VEA_62 1-shift`, `Fix50+t200`):* `E-b 2.0/24` (`€57.98`) vs `HP120a 1.6/8` (`€71.93`, `+0.4 MW_e` delta) breaks even at **`+€3,561/kW_e`**; vs `HP120w 0.8/8` (`€60.07`, `+1.2 MW_e`) at **`+€178/kW_e`**.

---

## 5. Verification, reproduce & limits

- **Global LP checks:** `max_cal_err = €0.000000/yr`, `max|rebill − LP| = €0.000000/yr`, `max_sim = 0.00e+00`, heat/cyclic TES balance `< 1e-5`, exact bill decomposition `spot + tax + net_fee + gas == tot_bill` (`< €0.01/yr`).
- **Exact HiGHS MILP checks (`E-b 2.0/8`, `vol_neg_ex`, `≤0` effective-price bins, `mip_gap = 0.0e+00`):** `FR 211` bins (`€391,618.23`, `diff €0.00`), `DE-LU 115` bins (`€485,778.94`, `diff €0.00`), `ES 797` bins (`€302,459.57`, `diff €0.00`), `NL 252` bins (`€530,692.41`, `diff €0.00`), all `neg_dis = 0.0`, `sim = 0.0e+00`.

```bash
python3 projects/industrial-heat/marginal/tariff_revenue_neutral.py
```

**Limits and remaining uncertainties:**
- **Static calibration vs pool-level re-balancing:** `α`-fixed splits (`Basis A`) eliminate distortion *and* recover `α × R_ref` unconditionally, leaving `(1−α) × R_ref` exposed to demand migration on a 100%-flexible class. Real utilities would re-calibrate `α` dynamically (e.g. `α = 0.70–0.85` fixed or legacy-baseline Ratchet) or spread residual shortfall across remaining non-flexible customers; `Basis A` per-site fixed fees also require customer-class fairness rules so small sites do not subsidize large `2–4 MW_e` sites.
- **No upstream transmission expansion cost:** Section 4 tests local site substation/connection reinforcement (`€/kW_e` above `0.8 MW_e`), assuming zero system-wide feeder reinforcement since `E-b 2.0/8` sheds `100%` of `top200_nl` scarcity load under `Fix50+t200`. Under `Fix100` (`α=1`), peak-coincident feeder reinforcement could reappear.
- **Perfect foresight & cost-year basis:** Annual LP assumes oracle knowledge of the 200 scarcity hours (see `CAUSAL_DISPATCH.md` for ex-ante `2024→2025` retention); `ES` omits the `5.11%` `IEE` tax; `DEA` `FOM`/`VOM_other` remain in raw `2019/2020 EUR`; `IT-N CurtNL` reflects hydro/import slopes (`Foss 0.0% ≤ 222`). Epistemic status: **AI-check modeled simulation only** (no site bills, utility filings, vendor quotes, human expert review, or realized emissions).

[Back to marginal-rate test](README.md) · [E-boiler steam](EBOILER_STEAM.md) · [Industrial heat](../README.md)