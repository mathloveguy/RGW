# Independent Audit Log — `projects/maritime-fuels/`

**Auditor:** Independent read-only `research` subagent (`Maritime Fuels & Emissions Auditor`, `c3035bcc-d9a4-4469-85b7-b70e0ef8e317`, 2026-12-30).  
**Initial Findings:** `0 CRITICAL, 3 HIGH, 6 MEDIUM, 6 LOW`.  
**Resolution Status:** **All `3 HIGH`, `6 MEDIUM`, and `6 LOW` findings addressed and verified** (`verify_all.py`: **`84 / 84` passed, `0` failures**).

| ID | Severity | Finding | Action Taken | Status |
|---|---|---|---|---|
| **F-01** | HIGH | Claimed `e-NH₃ 0.02%` (`61.2/61.9 g/kWh`) "matches `e-MeOH` (`33.5/34.3 g/kWh`)". | Corrected `README.md`, `LAB_ROADMAP.md`, and `shipping_fuels.py`: with `5%` MGO pilot both emit `61.9` vs `34.3 g/kWh` (`+80%` higher); beating `e-MeOH` (`5%` MGO) requires both `≤0.023%` N-to-`N₂O-N` AND zero-carbon pilot fuel. | **Fixed** |
| **F-02** | HIGH | `LNG` TTW `CO₂` double-counted unburned `3.1% CH₄` slip (`+13.1 g/kWh`) and misattributed `3.1%` to IMO 4th. | Excluded `ch4_slip_frac` from `co2_ttw_main` (`LNG_OTTO`: `699.2 g/kWh`, `+6.4% GWP₁₀₀`, `+44.8% GWP₂₀`); cited FuelEU Maritime (`EU 2023/1805`) for `3.1%` (noting IMO 4th used `3.5%`). | **Fixed** |
| **F-03** | HIGH | `verify_all.py` blind spots (`38` checks omitted `e-MeOH`, `LNG_HPDI`, battery recomputation, `CH₄` carbon balance, ratios, `$/tCO₂e`). | Hardened `verify_all.py` to **`84 / 84` checks** covering all 10 fuels, battery CSV recomputation, `CH₄` balance, `e-NH₃` vs `e-MeOH`, and ledger checks. | **Fixed** |
| **F-04** | MEDIUM | `ULCC_BULK_15MW` misnamed and ~`1.67×` higher than Kamsarmax avg power. | Replaced with `KAMSARMAX_BULK_9MW` (`80k DWT, 9.0 MW, 14 kn`): `34.0%` DWT at `5,500 nm`, `64.9%` at `10,500 nm`. | **Fixed** |
| **F-05** | MEDIUM | `TCRE` applied to short-lived `CH₄` on `LNG_LPDF_TRAP`. | Blanked `tcre_warming_avoided_c` for `LNG_LPDF_TRAP` (`CH₄` SLCP). | **Fixed** |
| **F-06** | MEDIUM | `LH₂` tank ratio drift (`4.3×` vs `4.5×` vs `6.17×`). | Distinguished `4.3×` neat fluid ratio vs `6.17×` tanked system ratio across docstring, notes, and README. | **Fixed** |
| **F-07–F-09** | MEDIUM | Pilot FuelEU MGO factor (`75.1+14.4`), Pilbara best-site label, dead `voyage_nm`/`days` code, `LH₂` Type C mass caveat. | Updated pilot MGO to FuelEU `75.1+14.4 g/MJ`, labeled Pilbara best-site lower bound, removed dead vars, added `Type C` tank mass range note. | **Fixed** |
| **F-10–F-15** | LOW | `9999.0` sentinel, string check `"NH3" in f.name`, `LNG_HPDI` negative cost note, IMO 4th scope, MMMCZCS/WinGD context. | Blank sentinel for net-worse fuels, explicit `n_frac_mass` field, all notes synced. | **Fixed** |
