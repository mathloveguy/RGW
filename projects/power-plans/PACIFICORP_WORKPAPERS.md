# PacifiCorp 2027 IRP Draft & December 15, 2026 Workpapers Audit

**20 December follow-up.** [Annual dispatch results](PACIFICORP_DISPATCH.md) qualify the comparisons below. Only the MN dispatch has the reported increase for No New Gas. It is also the only dispatch with 328 MW more existing wind in Base MN. Treat the ranks as properties of the published files until the utility reconciles fleet definitions, short gas conversions and unserved energy. See [unit records](PACIFICORP_UNITS.md) and [questions for January](PACIFICORP_FEEDBACK.md).

**Primary sources checked (17 December 2026 UTC):**
- [2027 IRP Volume I Draft (30 Nov 2026)](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf) (`SHA-256 7cfda9da499144ed585949ff5a65459b3cad536d00e8676333077f4b444cfe20`)
- [2027 IRP Volume III Draft (30 Nov 2026)](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_III_Draft.pdf) (`SHA-256 85fc630b0d6ac66a917e5c426bc559846425f888aebdcec8ca7327120e3348de`)
- [2027 IRP Draft Workpapers.zip](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/studies-support/2027%20IRP%20Draft%20Workpapers.zip) (uploaded 15 Dec 2026; `585,999,876` bytes, 283 `.xlsb` files plus three directories, 115 in `LT/` and 168 in `ST/`; CDN origin mirrors vary on `Last-Modified` timestamp on 15 Dec 2026, e.g., `00:05:48` / `05:43:11 GMT`)

**Status of filings & upcoming public window:** On 15 December 2026 — one day after the 14 December check in [README.md](README.md) — PacifiCorp uploaded the full 2027 Draft IRP Workpapers archive on its [support page](https://www.pacificorp.com/energy/integrated-resource-plan/support.html). The draft PDFs themselves remain the 30 November 2026 release, and the [public input page](https://www.pacificorp.com/energy/integrated-resource-plan/public-input-process.html) still lists PIM #11 (18 November 2026) as the latest posted deck. Remaining public input meetings are tentatively scheduled for **6–7 January** and **17–18 February 2027**, ahead of the **31 March 2027** final 2027 IRP filing across six states (UT, OR, WA, WY, ID, CA).

**Reproduce:** Run `python3 projects/power-plans/pacificorp_audit.py` (stdlib only). With the extracted ST `.xlsb` files, run `python3 projects/power-plans/pacificorp_audit.py --verify-xlsb <st_dir> --phase1-dir <phase1_dir>` to verify all 70 workpapers directly from binary BIFF12 records (`< 1e-3 $M`, `< 0.05 t CO₂`, and Excel `NPV(0.0633, ...)` identity to `< 1e-6`).

---

## 1. Resolution of P1's open weighting question (Vol I Table 9.1 & p. 187 Note 8)

All 12 rows and 5 numeric columns of [Volume I, Table 9.1 (p. 182)](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=200) match the `Cost Summary` and `Emissions_Summary` (`Co2`, short tons) tabs of the 15 December Phase III ST workpapers to exact rounding. Every NPV cell in `Cost Summary` uses **exact year-end discounting (`t = 1..20`) at `r = 6.33%`** (`max |calc - Excel NPV| < 1e-6`).

Applying that identical year-end `6.33%` discount factor to the exact 2027–2046 annual `Co2` series gives `Base MN` present-value emissions of **277.3195 million weighted short tons** (out of 484.4799 million raw short tons) and **reproduces all six rounded figures on [Volume I, p. 187](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=205) exactly**:

| Portfolio (dispatched under MN) | ΔST ($M) | ΔTot PVRR ($M) | Raw CO₂ cut | PV CO₂ cut (6.33%) | Vol I p. 187 prose | $/t ST (PV) | $/t ST (raw) | $/t Tot PVRR (PV) | $/t Tot PVRR (raw) |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|
| **Base HH** | 3,225.52 | 2,986.13 | 30.91% | **26.88%** | `~27%`, `$43/t` | **$43.27** | $21.54 | $40.05 | $19.94 |
| **Base SC** | 2,222.21 | 2,098.72 | 29.57% | **26.02%** | `~26%`, `$31/t` | **$30.80** | **$15.51** | **$29.09** | **$14.65** |
| **BDG GCV** | 1,345.27 | 1,281.78 | 6.46% | **5.28%** | `5%`, `$92/t` | **$91.90** | $42.97 | $87.56 | $40.94 |
| **BDG Retire** | 1,150.00 | 961.43 | 5.37% | 3.88% | *(omitted)* | $106.84 | $44.22 | $89.32 | $36.97 |
| **MN Hunter Retire** | 2,118.07 | n/a | 5.11% | 4.44% | *(omitted)* | $172.04 | $85.58 | n/a | n/a |

Key implications verified from the workpapers:
1. **Exact SC / HH reduction share:** `Base SC` delivers **95.66%** of `Base HH`'s undiscounted CO₂ reduction (143.24 vs 149.73 million short tons) and **96.79%** of its PV-weighted reduction (72.15 vs 74.55 million weighted tons — confirming [denominator.py](denominator.py)'s 92.89%–98.28% bound).
2. **Double upward bias in PacifiCorp's headline `$/ton`:** First, discounting physical CO₂ tons at `6.33%/yr` nearly **doubles** reported abatement cost (`$30.80/t` vs **`$15.51/t`** undiscounted ST for `SC`) while shrinking reported percentage cuts (`29.57% -> 26.02%`) because coal displacement grows over time. Second, Figure 9.5 divides **unadjusted ST PVRR** rather than PacifiCorp's own "most comprehensive" **Risk-Adjusted + End-Effects PVRR**, omitting the net **`−$123.49M` adjustment bridge** for `Base SC`: `SC` carries **`−$382.45M` lower stochastic risk adjustment** (`$740.22M` vs `Base MN`'s `$1,122.67M`, the highest of any portfolio) partially offset by **`+$258.96M` higher end effects** (`$6,560.18M` vs `$6,301.21M`), bringing `ΔST = +$2,222.21M` down to `ΔTot PVRR = +$2,098.72M` (**`$29.09/t` PV** and **`$14.65/t` undiscounted**). Similarly, `Base HH`'s net bridge is `−$239.39M` (`−$454.87M` risk adjustment `+ $215.48M` end effects, `$3,225.52M -> $2,986.13M`).
3. **Missing table on p. 187:** Volume I p. 187 states *"The data to the right of the graph includes both the emission in millions of tons and the emission reduction cost relative to the Base MN portfolio, in dollars-per-ton, for each study that has lower emissions than the Base MN portfolio,"* but the graphic prints only the legend, omitting `BDG Retire` and `MN Hunter Retire`.

---

## 2. Full 11 × 5 price-policy matrix: why Base SC wins regret & expected cost

Volume I Table 9.1 ranks portfolios only under **`MN` (`$0/ton` CO₂ for all 20 years)**. Pages 189–192 (`Figures 9.6–9.9`) plot unadjusted ST costs across the remaining four price-policy scenarios (`LN`, `HH`, `MM`, `SC`) without printing tables, mean costs, or regret, and dismiss `Base SC` on p. 192 because *"there is no portfolio that is meaningfully better in both PVRR under SC and unadjusted PVRR under MN than the Base MN portfolio."* That Pareto-dominance test is circular by construction: because `Base MN` was optimized directly for `MN` (`$0/ton` CO₂), no carbon-hedged portfolio can beat it under `$0/ton` CO₂.

Extracting all 55 official ST Cost Summaries (11 eligible Phase III portfolios × 5 dispatches; `Base MM-CA` uses official Table 9.1 / Figures 9.6–9.9 LT run `348291` / MN dispatch `348921`, distinct from an earlier draft `LT 345581` with `$11.72M` ENS also present in the ZIP) yields the exact cross-scenario unadjusted ST cost matrix (`$M` NPV; note that the workpapers only compute stochastic risk and end effects for the `MN` dispatch):

| Eligible portfolio | LN (`$0`) | MN (`$0`) | MM (`$19–63/t`) | HH (`$65–83/t`) | SC (`$100–200/t`) | 5-scen mean | 5-scen max regret | 4-scen mean (no SC) | 4-scen max regret (no SC) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Base SC** | 34,781.0 | 37,280.9 | **42,359.4** | **46,776.9** | **58,000.1** | **43,839.6** | **2,222.2** | 40,299.5 | **2,222.2** |
| **Base HH** | 36,016.3 | 38,284.2 | 43,078.7 | 47,409.4 | 58,377.1 | 44,633.1 | 3,225.5 | 41,197.1 | 3,225.5 |
| **Base MN (preferred)** | 33,018.0 | **35,058.6** | 43,125.9 | 49,352.1 | 63,518.7 | 44,814.7 | 5,518.6 | **40,138.7** | 2,575.3 |
| **Base MM-CA** | 33,039.2 | 35,480.7 | 43,124.8 | 49,333.3 | 63,477.8 | 44,891.1 | 5,477.8 | 40,244.5 | 2,556.4 |
| **No New Gas** | 33,003.0 | 35,553.5 | 43,207.7 | 49,365.5 | 63,362.7 | 44,898.5 | 5,362.6 | 40,282.4 | 2,588.6 |
| **Base LN** | **32,927.4** | 35,433.0 | 43,135.1 | 49,481.8 | 63,917.1 | 44,978.9 | 5,917.0 | 40,244.3 | 2,705.0 |
| **BDG GCV** | 33,379.1 | 36,403.9 | 43,559.9 | 49,489.6 | 62,887.1 | 45,143.9 | 4,887.1 | 40,708.1 | 2,712.7 |
| **BDG Retire** | 33,402.4 | 36,208.6 | 43,427.6 | 49,506.2 | 63,197.0 | 45,148.4 | 5,197.0 | 40,636.2 | 2,729.4 |
| **MN Hunter Retire** | 34,442.5 | 37,176.7 | 44,579.2 | 50,614.7 | 64,504.1 | 46,263.4 | 6,504.0 | 41,703.3 | 3,837.8 |
| **No Future Tech** | 34,739.8 | 37,611.6 | 45,861.5 | 52,395.6 | 67,054.6 | 47,532.6 | 9,054.6 | 42,652.1 | 5,618.7 |
| **No KU1** | 35,347.5 | 38,224.1 | 46,330.5 | 52,755.9 | 67,178.8 | 47,967.4 | 9,178.8 | 43,164.5 | 5,979.0 |

*The last row and MN Hunter Retire [share the same new resources](PACIFICORP_SAME_BUILD.md), so treat both costs with care.*

*(Implied CO₂ dispatch prices extracted from `Emission Cost / Co2`: `LN` and `MN` `$0/t`; `MM` `$0` in 2027–29 then `$18.6/t` in 2030 rising to `$63.0/t` in 2042–46; `HH` `$0` in 2027–29 then `$64.6/t` in 2030 rising to `$83.0/t` in 2045–46; `SC` `$99.7/t` in 2027 rising to `$199.9/t` in 2045–46.)*

Four decision-relevant results follow directly from PacifiCorp's own workpapers:
1. **`Base SC` beats `Base MN` in 3 of 5 price-policy futures** — including by **`-$766.6M` under `MM`** (PacifiCorp's medium gas / medium carbon scenario, where `SC` also beats `Base MM-CA` by `-$765.4M`), **`-$2,575.3M` under `HH`**, and **`-$5,518.6M` under `SC`**.
2. **`Base SC` wins both 5-scenario equal-weight mean cost (`-$975.0M` cheaper than `Base MN`) and minimax regret (`$2,222.2M` vs `$5,518.6M`, 59.7% lower).**
3. **Even excluding the `SC` scenario altogether (`{LN, MN, MM, HH}` only)**, `Base SC` still **wins minimax regret (`$2,222.2M` vs `Base MN`'s `$2,575.3M`)** and sits within **`+$160.8M` (`+0.40%`)** of `Base MN`'s 4-scenario mean cost.
4. **`Base SC` strictly dominates `Base HH` in all 5 of 5 scenarios** (`-$1,235.3M` in `LN`, `-$1,003.3M` in `MN`, `-$719.3M` in `MM`, `-$632.6M` in `HH`, `-$377.0M` in `SC`) while carrying **77% lower MN ENS cost** (`$3.38M` vs `$14.46M`, `8.10` vs `36.77` GWh).

---

## 3. Coal extensions, resource mix shifts, and deferred `All Coal Retire`

- **Base MN retains majority-owned coal units through the model horizon.** [Volume I, Table 1.3 (p. 14)](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=32) and [pp. 206–207](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=224) exit only 304 MW of minority-owned coal (Craig 1–2, Hayden 1–2, Colstrip 3–4), extend **Dave Johnston 3 on coal from 2028 to `2046+` (+18+ years)**, drop the 2025 IRP Update's 2029 gas conversions at **Dave Johnston 1 and 2** to keep both running on coal through `2046+` (versus 2040/2044 gas-converted retirements), drop CCS at **Jim Bridger 3–4** while keeping coal through `2046+`, and keep **Naughton 1** (which starts 2027 already gas-converted) operating through `2046+` (versus 2040 retirement in the 2025 IRP Update). Volume I Table 9.13 and p. 221 confirm `Base MN` and `All Coal End-of-Life` are identical.
- **Base SC energy mix.** Under MN dispatch, `Base SC` ceases `1,208 MW` of coal ([Vol III, p. 131](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_III_Draft.pdf#page=133)), cutting 20-year coal generation by **33.5%** (`-118,006 GWh`, saving **`$2,628.2M`** in coal generator NPV) and replacing it primarily with **wind (`+80,962 GWh`, `2,736 MW` vs `308 MW` new wind)**, **geothermal/other (`+23,566 GWh`, `742 MW` vs `498 MW` geothermal)**, **solar (`+9,739 GWh`)**, **DSM-EE (`+4,082 GWh`)**, and higher utilization of existing coal-to-gas conversions (`+7,598 GWh`), while actually reducing battery build costs (`$1,363.4M` vs `$1,730.3M`) and keeping ENS within `+$0.96M` (`+1.23 GWh` over 20 years).
- **No New Gas under MN dispatch (+1.36%).** While `Base MN` only adds `400 MW` of new CCCT gas (342 MW in the final year 2046), banning new gas in Phase III trimmed little gas capacity while shifting dispatch slightly back onto existing coal (`+4,324 GWh`) and existing gas (`+5,175 GWh`) and reducing wind (`-8,080 GWh`).
- **Deferred `All Coal Retire` (`System-CoalRetire`) in Phase I workpapers:** Although [Volume I, p. 219](https://www.pacificorp.com/content/dam/pcorp/documents/en/pacificorp/energy/integrated-resource-plan/2027-irp/2027_IRP_Volume_I_Draft.pdf#page=237) defers `All Coal Retire` to the 31 March 2027 final filing, the 15 December ZIP includes its **Phase I (`System` P0–P4)** LT and ST runs. Compared against matched Phase I `System MN` runs (before Phase II/III state situs policies, stochastic risk, and end effects — so **not directly comparable to Table 9.1**), `AllCoalRetire` in Phase P4 cuts 2027–46 CO₂ by **178.5 million short tons (`-36.7%` raw / `-31.0%` PV)** at `+$2,765.7M` ST cost (`$15.49/t` raw, `$32.37/t` PV) with lower ENS (`$0.003M` vs `$0.592M`). Inspecting P4 `Generator_by_Category` shows `Coal` drops `−195.49 TWh` (`−3,364 MW` by 2046; `−$5,415.0M` NPV coal costs) while total gas generation rises `+119.77 TWh` (`+$4,353.0M` NPV gas costs): **82.5% of that extra gas generation comes from `New Gas` (`+80.92 TWh`, `+1,262 MW`, `+$4.238B` nominal fuel) and existing `Gas` (`+17.86 TWh`, `+$1.448B` nominal fuel)**, whereas **`Coal-Gas Conversions` supply 17.5% (`+20.99 TWh`, `+1,208 MW`, `+$1.637B` nominal fuel)** alongside `+47.26 TWh` new solar (`+1,195 MW`) and `+35.93 TWh` new geothermal (`+374 MW`).

## Limits & uncertainties

All figures above are **PacifiCorp's own modeled PLEXOS outputs**, audited by AI code; they do not establish real-world utility procurement changes or avoided emissions. Two modeling gaps remain open until the **31 March 2027** final filing: (1) PacifiCorp has not yet published stochastic risk adjustments or end effects for non-`MN` price-policy dispatches, and (2) the Phase III results for `All Coal Retire` are absent from this release.
