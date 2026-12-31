# Global Clean-Iron Trade Corridors

**Status:** AI-modeled supply-chain analysis ([`iron_trade.py`](iron_trade.py)), outputting [`trade_corridors.csv`](results/trade_corridors.csv) (`68` rows). Combines solved 2035 and 2026 LP outputs from [`regional_lcos.csv`](results/regional_lcos.csv) with Capesize/Panamax bulk freight, NH₃ shipping/cracking, cold-charge remelting, `1.5%` handling/re-oxidation loss, and bunker fuel CO₂. No vendor quotes or contracted freight tariffs.

## 1. Delivered Liquid Crude Steel Cost in Pohang & Rotterdam (`2035 Era, PILBARA_62, $0/t CO₂`)

*All architectures share an **equal ocean-bunker CO₂ boundary** (including VLSFO shipping emissions for imported iron ore and coking coal on `BF_BOF_NEW`, `DOM_*`, and `IMPORT_GREEN_NH3_ESF`, and `1.015×` freight for the 1.5% loss on `TRADE_*`).*

| Architecture | Origin | Pohang ($/t) | Pohang CO₂ (t/t) | Rotterdam ($/t) | Rotterdam CO₂ (t/t) |
|---|---|---:|---:|---:|---:|
| **`BF_BOF_NEW` (reference)** | Domestic | $518.2 | 2.027 | $532.3 | 2.180 |
| Domestic `H2_DRI_ESF_FB` | Local RE¹ | $642.6 | 0.287 | $801.0 | 0.187 |
| Domestic `ALK_EW_DIR_EAF` | Local RE¹ | $617.2 | 0.104 | $734.4 | 0.033 |
| Domestic `ACID_EW_DRAIN_EAF` | Local RE¹ | $643.3 | 0.079 | $807.5 | 0.025 |
| Domestic `MOE` | Local RE¹ | $1,162.4 | 0.115 | $2,230.1 | 0.019 |
| Imported Green `NH₃` → ESF | Pilbara | $675.9 | 0.298 | $696.8 | 0.433 |
| **Trade: `H2_DRI_ESF_FB` (HBI)** | **Pilbara** | $572.3 | 0.265 | $586.5 | 0.332 |
| **Trade: `ALK_EW_DIR_EAF` (plate)** | **Pilbara** | **$506.7** | **0.083** | **$520.9** | **0.150** |
| **Trade: `ACID_EW_DRAIN_EAF` (plate)** | **Pilbara** | **$516.5** | **0.058** | **$530.8** | **0.125** |
| Trade: `MOE` (cold pig iron) | Pilbara | $1,111.0 | 0.093 | $1,125.2 | 0.160 |

¹ *Pohang domestic uses exact Korea-Pohang ERA5 LP (plus Pilbara ore shipping CO₂). Rotterdam domestic uses `Sweden_SE1` islanded ERA5 (no regulated hydro, domestic Kiruna ore) as a conservative high-latitude EU proxy; `BF_BOF_NEW` uses landed ore `$100/t` (Pohang) / `$104/t` (Rotterdam) and seaborne HCC `$220/t` / `$235/t`. Upstream coal-mine fugitive CH₄ is excluded from `BF_BOF_NEW`. Green methanol bunker sensitivity adds `+$7/t` (Pohang) or `+$12/t` (Rotterdam) and cuts shipping CO₂ by `92%`.*

## 2. Three Strategic Trade Findings

1. **Decoupled solid electro-iron trade beats unsubsidized new-build `BF-BOF` in both East Asia and Europe at `$0/t CO₂` (2035 era).**
   - Pilbara → Pohang `ALK_EW_DIR_EAF` iron plate lands at **`$506.7/t`** (`−$11.5/t` vs Pohang `BF_BOF_NEW`, `−$110.5/t` vs domestic Korean EW, **`−95.9%`** CO₂).
   - Pilbara → Pohang `ACID_EW_DRAIN_EAF` plate lands at **`$516.5/t`** (`−$1.7/t` vs `BF_BOF_NEW`, **`−97.1%`** CO₂).
   - Pilbara → Rotterdam `ALK_EW_DIR_EAF` plate lands at **`$520.9/t`** (`−$11.4/t` vs EU `BF_BOF_NEW`, **`−93.1%`** CO₂).
   - Against brownfield *relined* `BF-BOF` (`$466.7/t` Pohang, `$480.8/t` Rotterdam), Pilbara `ALK_EW` plate requires an implied breakeven carbon price of **`~$21/t CO₂`** (far below current EU ETS prices!).
2. **Importing green `NH₃` for local ironmaking loses decisively (`+$110–$169/t`) to importing solid reduced iron.**
   - Haber–Bosch synthesis, cryogenic ocean freight, consistent `12%` round-trip H₂ loss, and port cracking add **`$100–$114/t`** of pure chemical/logistics overhead before steelmaking starts (`$675.9/t` Pohang, `$696.8/t` Rotterdam).
   - Solid metallic iron avoids all ammonia chemistry and ships inside standard Capesize/Panamax bulk carriers (`$20.3/t` Pilbara→Pohang, `$34.5/t` Pilbara→Rotterdam) using existing iron-ore port infrastructure.
3. **Why `EW` iron plate ships cheaper than `H₂-HBI` or `MOE` pig iron:**
   - `ALK_EW`/`ACID_EW` plate is *already cold* at the mine-site tankhouse, so shipping it avoids hot-briquetting (`$18/t`) and cold-HBI reheat (`125 kWh/t`); only `0.50 MWh/t` EAF melting moves to the destination (`+$23.5/t` net power delta + `$8/t` bundling + `1.5%` loss).
   - `MOE` produces molten metal that must be cast cold (`$12/t`) and fully remelted in a destination EAF (`0.48 MWh/t + $35/t` conv.), compounding its upstream cost penalty.

## 3. Reproduction

```bash
python3 projects/primary-iron/iron_trade.py
```
