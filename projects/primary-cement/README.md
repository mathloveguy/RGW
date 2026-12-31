# Zero-Carbon Primary Cement Without Carbon Capture

> **Status:** Complete, independently audited first-principles modeling pillar (`76 / 76` automated checks passing in [`verify_all.py`](verify_all.py), upgraded in Wave 2 with persistent `2021–2025` ERA5 cache & `FE_Ca = 0.75` sensitivity; see [`AUDIT.md`](AUDIT.md)). All repository numbers come from reproducible scripts and CSVs below. **Model results only** — not vendor quotes, commercial deployment, or verified emissions cuts.

## Research Question

Global cement produces **`~3.8 Gt/yr` cement and `~2.4 Gt CO₂/yr`** (USGS / GCP-CEM 2025: `~1.5 Gt/yr` $\text{CaCO}_3$ calcination + `~0.9 Gt/yr` kiln fuel). Without carbon capture (CCS), which chemical pathways actually eliminate calcination emissions **at planetary gigatonne scale**, what co-product markets cap them, and how cheaply can flexible electrochemical cement run on real hourly solar + wind?

## Headline Findings

1. **Kiln electrification alone leaves 62% of OPC CO₂ (`464.2 kg/t`)** while raising cost to `$119.18/t` (vs. `$71.19/t` `OPC_REF_91`).
2. **`LC³-50` + electric clay calciner hits parity *now* at `$0/t CO₂`** (`$71.96/t` at `$50/MWh`, `$67.07/t` at `$35/MWh`), cutting CO₂ **45% vs. pure OPC (`32%` vs. 0.74 global avg)** with 100% global kaolinitic clay supply — saving **`12.28–21.94 Gt CO₂`** over 2030–2060.
3. **Niche non-carbonate feedstocks hit hard planetary walls:**
   - **Wollastonite (`CaSiO₃`)** mining is only `1.2 Mt/yr` (`100 Mt` reserves) → caps Sublime-class wollastonite route at **`0.03%`** of global cement (`1.1 Mt/yr`).
   - **Anorthite (`CaAl₂Si₂O₈`)** yields `1.027 t/t` net exported $\text{Al}_2\text{O}_3$ (`1.075 t/t` gross) → **`26.93×` global alumina flood** at `3.8 Gt/yr`, capping standalone alumina-matched output at **`3.7%`** (`141.1 Mt/yr`).
   - **BF slag** caps at **`4.3%`** (`163.6 Mt/yr` @ `2.2 t/t`; `6.5%` if pure 38%-CaO slag @ `1.45 t/t`) and shrinks as blast-furnace steel decarbonizes.
   - **Abundant mafic rocks (basalt/gabbro) + precast Mg-carbonate** are required to unlock **`42.21 Gt CO₂` (`59.0%`)** over 2030–2060 (31 years inclusive; `8.9×` more than niche feedstocks alone!).
4. **Dry `Ca(OH)₂`/`Mg(OH)₂` silo buffering (`~1,400–2,500×` cheaper overnight than Li-ion BESS) eliminates 81–93% of batteries** on islanded 2023 ERA5 renewables (`−$145.3/t` Pilbara, `−$150.2/t` West Texas, `−$389.8/t` Sweden SE1), landing 2035 zero-credit cost at **`$200.15–$286.17/t`** (`2.8–4.0×` OPC). **Storage alone cannot close the gap** — zero-credit parity vs. matched-electricity `OPC_REF_91` hits **`0 / 60`** frontier cases (`3 / 60` with `$2/kg H₂` credit at `$15/MWh`, `$250/(t/yr)` CAPEX across `1.90–2.80 V`).

## Files & Reproduction

| File | Description |
|---|---|
| [`cement_chem.py`](cement_chem.py) | NIST/Robie-Hemingway thermochemistry, Faraday charge, co-product & raw-rock caps → `cement_thermochemistry.csv`, `cement_pathways.csv` |
| [`cement_frontier.py`](cement_frontier.py) | Co-product credit sensitivities, 60-point breakeven frontier, 2030–2060 CO₂ ledger → `cement_coproduct_sensitivity.csv`, `cement_frontier.csv`, `cement_global_ledger.csv` |
| [`cement_dispatch_lp.py`](cement_dispatch_lp.py) | 43 HiGHS LPs on real `2023` + `2021–2025` ERA5 hourly solar+wind (`7` sites, matched `12h` droughts, `FE_Ca=0.75`) → `cement_dispatch_lp.csv` |
| [`verify_all.py`](verify_all.py) | `76 / 76` independent conservation, stoichiometry, LP component re-sum & Wave 2 checks |
| [`THERMO_AND_SCALING.md`](THERMO_AND_SCALING.md) | Detailed thermochemistry, co-product flood & 2030–2060 ledger report |
| [`REGIONAL_DISPATCH.md`](REGIONAL_DISPATCH.md) | Detailed 7-site LP dispatch, silo ablation & resolution validation report |
| [`LAB_ROADMAP.md`](LAB_ROADMAP.md) | 3 falsifiable lab-to-pilot decision gates (basalt leaching, ASTM durability, LC³ clay assay) |

```bash
cd projects/primary-cement
python3 cement_chem.py
python3 cement_frontier.py
# (reuses persistent SHA-256 cached ERA5 JSONs at workspace/agy/nitrogen_cycle/weather_cache/)
python3 cement_dispatch_lp.py
python3 verify_all.py
```

## Next Independent Action
Run [Gate 1](LAB_ROADMAP.md#gate-1--direct-maficbasalt-electrochemical-dissolution-moving-beyond-wollastonite): 500-hour ambient pH-swing electrolyzer test on crushed unrefined basalt (`j ≥ 1,000 A/m²`) measuring real `V_cell`, `FE_Ca` vs. parasitic Fe/Mg/Al co-dissolution, and membrane scaling. In parallel, expand local kaolinitic clay assays (`R³` reactivity) for immediate `LC³-50` deployment.
