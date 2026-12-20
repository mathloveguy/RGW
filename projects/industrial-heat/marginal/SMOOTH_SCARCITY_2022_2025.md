# Zero-lookahead smooth scarcity tariff benchmark (`2022–2025`, `FR`, `DE-LU`, `ES`, `NL`)

**P5 · Fixing `MULTI_YEAR_ROBUSTNESS.md`'s `2022→2023` fixed-MW cliff collapse — 12 strictly causal `t−1 → t` capacity-scarcity tariffs tested across all 12 rolling transitions (`FR`, `DE-LU`, `ES`, `NL` × `2022→23`, `2023→24`, `2024→25`; strictly `EUR` ex-VAT, zero new fetches, zero FX pooling, zero PJM data) — every figure produced by [`smooth_scarcity_2022_2025.py`](smooth_scarcity_2022_2025.py).**

**Winning implementable tariff:** **`Basis A Fix50 + pwl_90`** — a 50% customer-level fixed reservation fee (`α = 0.50 × R_ref`) plus a **continuous piecewise-linear volumetric scarcity adder `s_t = k × max(0, NL_t − q_90(t−1))` (`€/MWh`)**, calibrated strictly on year `t−1` (`pwl_80` slightly dampens `±10%` structural net-load drift; `roll365_q200` eliminates drift entirely if regulators accept an `€80,580` 1-hr cliff).

Four headline findings emerge from the 12-transition scoreboard (`1.0 MW_th` flat load, `95%` RTE, `0.1%/h` standing loss, `α ∈ {0.50, 0.00}`):

1. **`Basis A Fix50 + pwl_90` eliminates cliff collapse, negative-price collisions, and single-hour spike ruin simultaneously.** Across all 12 transitions (`α = 0.50`), `pwl_90` lifts worst-case bill-saving retention **`9.6% → 93.6%`** (median **`113.5%`** vs `top200_cliff`'s `83.9%`), holds **`CurtNL` CO₂ retention at `100.1%`**, collects **`0.00%`** of scarcity revenue during `price ≤ €0` hours, slashes the single-hour unplanned `0.80 MW` spike penalty **`240×` (`€80,580 → €336`)**, guarantees **`50%`** minimum utility revenue on dual-fuel hybrids (`AllEl`: `50%–83%`, median `61%`), and keeps static flat `0.40 MW_e` within **`68%–118%`** (median `103%`).
2. **Widening a fixed-MW cliff (`top500_cliff`, `top1000_cliff`) *fails* — and causal rolling cliffs (`roll365_q200`, `roll90_q200`) fix drift *but retain the €80.6k single-hour cliff*.** `top500` (`SavRet 9.3% / 65.8%`) and `top1000` (`8.9% / 59.6%`) actually *worsen* median savings retention versus `top200_cliff` (`9.6% / 83.9%`). Daily-updated `roll365_q200` / `roll90_q200` fix `2022→23` drift cleanly (**`94.1%–99.7%`**, `100/100/100%` static flat even at `±10%` NL shift) — yet keep the exact same **`€80,580`** (`€161,160` at `α = 0`) single-hour spike penalty.
3. **Exponential scarcity (`exp_nl`) blows up under `+10%` load growth (`1,764%`!), while seasonal `tod_win` trades `4%` of CO₂ cut and `0.58%` `≤ €0` leakage for zero-data simplicity.** `exp(4·NL_norm)` swings `57%–209%` even at `0%` shift and explodes to **`147% / 470% / 1,764%`** of `R_ref` at `+10%` net-load growth (`€6,003` spike). Winter-weekday `tod_win` (`Nov–Mar`, `08–12 & 17–20`, `7 h/day`) locks static revenue at `100/100/100%` with a `€92` spike, yet loses **`3.9 pp`** of `CurtNL` retention (`96.1%`), collects **`0.58%`** of revenue during `price ≤ €0` hours, and drops flexible `AllEl` revenue to `50%–51%` (`0%` at `α = 0`).
4. **Honest trade-off on `pwl_90`:** Under `±10%` *permanent* net-load shifts without annual re-indexing, static `0.40 MW_e` revenue moves to `53%–77%` (`−10%` NL) or `105%–188%` (`+10%` NL; `pwl_80`: `59%–82%` / `103%–161%`) — manageable via standard annual utility revenue-cap true-ups (e.g., `CRCP`) or pairing `pwl_90` with a rolling 365-day `q_90` threshold. On `2024→2025` dual-fuel `HP90` hybrids, `pwl_90` gently trims `Gas%` displacement by `0.6–4.3 pp` vs `top200_cliff` (`FR 3.2% → 7.5%`, `NL 2.4% → 4.3%`) while nudging utility revenue up (`50% → 50%–53%`).

All figures are **AI-checked modeled LP/MILP dispatches** on public historical `2022–2025` data (no utility rate-case filings, metered site bills, human expert review, or realized emissions; **zero PJM data**).

---

## 1. 12-transition scoreboard (`FR`, `DE-LU`, `ES`, `NL` × `2022→23`, `2023→24`, `2024→25`)

*Zero-lookahead guarantee: `calibrate_on_prev()` receives ONLY year `t−1` arrays (`R_var = (1 − α) × R_ref` on flat `0.40 MW_e`); `roll365`/`roll90` update daily using strictly past hours. `top200/500/1000_cliff` `SavRet%` evaluates causal dispatch billed ex-post on the actual oracle top-K cliff (`R_ref`: `FR €58,121.80`, `DE-LU €111,964.00`, `ES €44,916.03` ex-`IEE`, `NL €107,318.40`; mean `R_ref = €80,580`).*

### `Basis A α = 0.50` (`50%` fixed reservation + `50%` scarcity)

| Tariff | `Stat0.4` `%Ref` (`min/med/max`) | `AllEl` `%Ref` (`min/med/max`) | `HP90h` `%Ref` (`min/med`) | `EB2h` `%Ref` (`min/med`) | `SavRet%` (`min/med`) | `CNL_ret` (mean) | `≤0 Rev%` (mean) | `1h Spk` (`€` mean) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `top200_cliff` | `100/100/100` | `50/74/89` | `50/50` | `50/50` | `9.6/83.9` | `100.0%` | `0.00%` | `€80,580` |
| `top500_cliff` | `100/100/100` | `56/80/98` | `50/50` | `50/50` | `9.3/65.8` | `100.2%` | `0.00%` | `€80,580` |
| `top1000_cliff` | `100/100/100` | `76/87/99` | `50/50` | `50/50` | `8.9/59.6` | `101.1%` | `0.00%` | `€80,580` |
| `roll365_q200` | `100/100/100` | `50/76/93` | `50/50` | `50/50` | `94.1/99.7` | `100.0%` | `0.00%` | `€80,580` |
| `roll90_q200` | `100/100/100` | `50/75/93` | `50/50` | `50/50` | `94.8/98.8` | `99.9%` | `0.00%` | `€80,580` |
| `pwl_80` | `76/102/115` | `51/65/91` | `50/52` | `50/50` | `92.3/109.3` | `99.9%` | `0.00%` | `€178` |
| **`pwl_90`** | **`68/103/118`** | **`50/61/83`** | **`50/50`** | **`50/50`** | **`93.6/113.5`** | **`100.1%`** | **`0.00%`** | **`€336`** |
| `pwl_95` | `62/104/125` | `50/60/71` | `50/50` | `50/50` | `94.0/117.2` | `100.0%` | `0.00%` | `€635` |
| `quad_80` | `71/103/117` | `51/61/83` | `50/51` | `50/50` | `92.8/112.8` | `100.0%` | `0.00%` | `€423` |
| `cubic_80` | `67/104/128` | `50/60/75` | `50/51` | `50/50` | `92.5/114.7` | `100.0%` | `0.00%` | `€804` |
| `exp_nl` | `57/108/209` | `50/56/61` | `50/51` | `50/50` | `91.3/121.3` | `99.9%` | `0.00%` | `€6,003` |
| `tod_win` | `100/100/100` | `50/50/51` | `50/50` | `50/50` | `97.4/123.8` | `96.1%` | `0.58%` | `€92` |

### `Basis A α = 0.00` (pure scarcity, `0%` fixed reservation — confirms why `Fix50` is mandatory)

At `α = 0.00`, `top200/500/1000_cliff` drop `SavRet` to **`−39.7% / −39.9% / −40.3%`** min and double the 1-hr spike to **`€161,160`**; `AllEl` revenue drops to **`0%–21%`** median under `pwl_90`/`quad_80`/`cubic_80`/`exp_nl` and **`0%`** under `tod_win`; `pwl_90` static flat spans `36%–136%` (`exp_nl`: `15%–318%`). Full table in `run_output.txt:29-42`.

---

## 2. `±5% / ±10%` structural net-load shift stress (`α = 0.50`, static `0.40 MW_e`, `% of R_ref`)

| Tariff | `−10%` NL | `−5%` NL | `0%` (actual) | `+5%` NL | `+10%` NL |
|---|---:|---:|---:|---:|---:|
| `top200_cliff` | `50/100/100` | `100/100/100` | `100/100/100` | `100/100/100` | `100/100/100` |
| `roll365_q200` | `100/100/100` | `100/100/100` | `100/100/100` | `100/100/100` | `100/100/100` |
| `pwl_80` | `59/74/82` | `66/86/97` | `76/102/115` | `89/120/137` | `103/142/161` |
| **`pwl_90`** | **`53/69/77`** | **`58/84/94`** | **`68/103/118`** | **`84/129/148`** | **`105/161/188`** |
| `pwl_95` | `50/62/74` | `54/77/95` | `62/104/125` | `80/144/168` | `109/194/224` |
| `quad_80` | `55/69/76` | `61/84/94` | `71/103/117` | `85/130/148` | `105/165/189` |
| `cubic_80` | `53/64/74` | `58/79/95` | `67/104/128` | `83/142/176` | `108/196/245` |
| `exp_nl` | `51/56/69` | `52/68/105` | `57/108/209` | `76/200/513` | **`147/470/1764`** |
| `tod_win` | `100/100/100` | `100/100/100` | `100/100/100` | `100/100/100` | `100/100/100` |

---

## 3. `2024→2025` detail (`α = 0.50`, `ERA5 90 °C` all-el & hybrid + `EB 2.0/8` Non-ETS)

| Grid | Tariff | `AllEl90` Saved | `CNL` | `HP90h` Saved | `Gas%` | `%Ref` | `CNL` | `EB2h` Saved | `Gas%` | `%Ref` | `CNL` |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **`FR`** | `top200_cliff` | `€75,110` | `−42.87%` | `€395,410` | `3.2%` | `50%` | `−92.2%` | `€275,673` | `28.9%` | `50%` | `−67.4%` |
| **`FR`** | `pwl_90` | `€87,107` | `−42.63%` | `€389,738` | `7.5%` | `53%` | `−88.4%` | `€275,673` | `28.9%` | `50%` | `−67.4%` |
| **`FR`** | `quad_80` | `€86,276` | `−42.64%` | `€387,145` | `8.0%` | `58%` | `−88.0%` | `€275,502` | `29.2%` | `50%` | `−67.1%` |
| **`DE-LU`** | `top200_cliff` | `€123,767` | `−4.38%` | `€191,445` | `9.6%` | `50%` | `−74.3%` | `€69,696` | `69.6%` | `50%` | `−25.6%` |
| **`DE-LU`** | `pwl_90` | `€148,559` | `−4.37%` | `€190,989` | `10.4%` | `50%` | `−73.7%` | `€69,696` | `69.6%` | `50%` | `−25.6%` |
| **`DE-LU`** | `quad_80` | `€146,737` | `−4.36%` | `€190,015` | `11.5%` | `51%` | `−72.9%` | `€69,696` | `69.6%` | `50%` | `−25.6%` |
| **`ES`** | `top200_cliff` | `€95,325` | `−12.19%` | `€275,571` | `6.1%` | `50%` | `−79.5%` | `€191,690` | `40.7%` | `50%` | `−45.2%` |
| **`ES`** | `pwl_90` | `€111,105` | `−12.09%` | `€275,177` | `6.7%` | `50%` | `−79.0%` | `€191,690` | `40.7%` | `50%` | `−45.2%` |
| **`ES`** | `quad_80` | `€109,545` | `−12.06%` | `€274,717` | `7.0%` | `51%` | `−78.8%` | `€191,690` | `40.7%` | `50%` | `−45.2%` |
| **`NL`** | `top200_cliff` | `€117,180` | `−4.10%` | `€310,096` | `2.4%` | `50%` | `−42.0%` | `€132,964` | `56.6%` | `50%` | `−12.8%` |
| **`NL`** | `pwl_90` | `€150,980` | `−4.16%` | `€307,757` | `4.3%` | `50%` | `−41.3%` | `€132,964` | `56.6%` | `50%` | `−12.8%` |
| **`NL`** | `quad_80` | `€150,987` | `−4.14%` | `€305,079` | `5.3%` | `52%` | `−41.0%` | `€132,950` | `56.6%` | `50%` | `−12.8%` |

*(Rows for `roll365_q200` and `tod_win` appear in `run_output.txt:64-83`.)*

---

## 4. Verification & limits

- **Self-checks (all asserted in code):** Strict zero-lookahead calibration (`calibrate_on_prev` takes ONLY `t−1` arrays; rolling quantiles update daily on strictly past hours), weak-duality gap `< 1e-5`, zero simultaneous cycling (`max_sim < 1e-6`), heat/TES balance `< 1e-6`, **`max |re-bill − LP| = €0.000000/yr`** across all solves.
- **Exact HiGHS MILP checks on `pwl_90` (`2024→25`, `0.8/8 Const 2.5`, `α = 0.50`):** `FR` (`211` `≤0` bin): `€170,509.58`, `DE-LU` (`115`): `€291,786.19`, `ES` (`797`): `€154,788.06`, `NL` (`252`): `€246,494.04` — all **`diff = €0.00`, `neg_dis = 0.0`, `sim = 0.0e+00`**.

```bash
python3 projects/industrial-heat/marginal/smooth_scarcity_2022_2025.py
```

**Limits:** (1) National/bidding-zone residual load proxies local DSO feeder congestion. (2) Volumetric `pwl_90` requires a live day-ahead `NL_t` broadcast (or `1-day`-lagged schedule) and annual revenue-cap true-up under permanent `±10%` net-load shifts; note `pwl_90` `SavRet` > `100%` reflects higher *bill* volatility when an operator faces a smooth adder vs `top200_cliff`'s ex-post `max()`. (3) `Fix50` equity/allocation across small vs large sites is a regulatory design choice (not optimized here). (4) Constant 2025 tariffs/excises, `ES 2022–23` Iberian gas cap (pool excl. `ajuste`), `η_L = 0.50`, AI-check simulation only (no utility filings, site bills, expert review, or realized emissions).

[Back to synthesis](SYNTHESIS.md) · [Industrial heat](../README.md)
