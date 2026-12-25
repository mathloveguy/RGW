# China's carbon market gives aluminium smelters nothing for cutting PFCs: the gas is a fixed charge per tonne, probably four to eight times too low

25 December 2026. AI check of public sources, without independent review. Nothing has been sent to anyone.

**The national market covers CF₄ and C₂F₆ from aluminium, but computes them as metal output times a constant.** Anode effects, high-voltage or low-voltage, are not in the calculation. A smelter that eliminated every one would report the same PFC emissions, and its allowances would not change on that account.

## What the rules say

[Accounting guideline CETS—AG—04.01—V01—2024](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202409/W020240914705758174865.pdf), still on the ministry's [February 2026 list](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202602/W020260209600752141633.pdf):

| Clause | Chinese | English |
|---|---|---|
| 6.2.1, formula (3) | E阳极效应,j = EF_CF4 × Pj × GWP_CF4 × 10⁻³ + EF_C2F6 × Pj × GWP_C2F6 × 10⁻³ | Anode-effect emissions = factor × P × GWP, summed over both gases |
| 6.2.1 | Pj — 铝电解工序 j 阳极效应的活动数据，即铝液产量 | The "activity data" for anode effects is liquid aluminium output |
| 6.2.2.2 | 四氟化碳（CF4）排放因子采用缺省值 0.02 kgCF4/tAl，六氟化二碳（C2F6）排放因子采用缺省值 0.0011 kgC2F6/tAl | The factors **are** the defaults, 0.02 and 0.0011 kg per tonne |
| 6.2.2.3 | 取值 6630；11100 | GWP100 values from the IPCC's Fifth Assessment Report (AR5) |

The guideline has no option to measure PFCs, no slope or overvoltage method, no separate values by cell type and no mention of low-voltage effects. Its data tables (Annexes A and C) repeat the constants. The [verification guide](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202409/W020240914705759175761.pdf) (3.4.2.2) tells verifiers to confirm that the factors equal the defaults.

**The smelter-specific option was removed on purpose.** The [2023 reporting instructions](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202310/W020231018422354675108.pdf) (6.1.3.2) offered 0.034 and 0.0034, or CF₄ = 0.143 × anode-effect minutes per cell-day. That option used cell-control data, not gas measurements, and never affected allowances. The [note explaining the March 2024 draft](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202403/W020240315580980251084.pdf) says these factors were 由实测调整为采用缺省值 ("changed from measured to default values"). The ministry later [gave general reasons](https://www.mee.gov.cn/ywdt/zbft/202503/t20250326_1104767.shtml) for its steel, cement and aluminium guidelines: fewer parameters, less work and lower data-quality risk.

## How the gas enters allowances

2024 allowances equal verified emissions. For [2025](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk03/202511/W020251118634892868994.pdf), and unchanged for [2026](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk03/202609/W020260903551498752549.pdf):

- Allowances A = E × (1 + α), where E is the potroom's verified emissions: anode CO₂ plus the PFC constant. Electricity is excluded.
- α = 0.15 X, held at ±0.03 once X reaches ±20%. X = (balance intensity − own intensity) / balance intensity.
- The balance intensity is set so that the sector's allowances equal its emissions.

PFCs add the same 0.145 t CO₂e per tonne to every smelter, so cutting them changes neither E nor α. **This is Chongqing's [zero at the margin](../industrial-n2o/CHONGQING.md) by a different route.**

If PFCs were measured, a smelter inside the band would gain 0.15 × (2 × own/balance − 1) tonnes of allowances per tonne cut:

| Value of cutting 1 t CO₂e of PFC | Yuan (allowance 89.09, [18 December](https://www.cnfin.com/dz-lb/detail/20261218/4511142_1.html), search result) |
|---|---:|
| As written | **0** |
| If measured, smelter at the balance intensity | about 13 |
| If measured, smelter just under 20% worse than balance (the most possible) | about 19 |
| If measured, more than 20% worse / more than 20% better | about +3 / −3 |
| Full allowance price | 89 |

**Restoring measurement is necessary but weak.** PFC rates vary widely, so measurement would push many smelters past ±20%, where the reward almost vanishes. If all smelters cut together, the sector as a whole would gain nothing.

## Size

China made about 45.0 Mt of primary aluminium in 2025 (search result).

| Evidence | CF₄, kg per t Al | Mt CO₂e at 2025 output (AR5) |
|---|---:|---:|
| Market default | 0.020 | **6.5** |
| China's own [2018 national inventory](https://www.mee.gov.cn/xxgk/hjyw/202312/W020231229717236049262.pdf) (Tables 1-3 and 1-11), implied | 0.07 | 25 |
| 27 smelters, 2008–2013, [median used by the industry institute](https://international-aluminium.org/wp-content/uploads/2024/03/2019_anode_effect_survey_result_2020-2.pdf) (search result) | 0.100 | 32 |
| Same survey, mean, in [Kim et al. 2021](https://doi.org/10.1029/2021JD034888) | 0.161 | 55 |
| Smelters outside China, 2007–2019 (Kim et al.) | 0.057 | 20 |

**A defensible range for today is 25–55 Mt a year, a gap of roughly 20–50 Mt.** No recent national measurement narrows it.

**The atmosphere supports the upper part.** [An et al. 2024](https://doi.org/10.1073/pnas.2400168121) found 8.3 (7.7–8.9) Gg of CF₄ and 1.32 (1.24–1.40) Gg of C₂F₆ from all sources in China in 2021, or 70 Mt (78 with newer GWPs). The market default explains 9% of that CF₄. An et al. call aluminium the likely dominant CF₄ source but give no percentage. Kim et al. attribute 76% to it on average over 2008–2019. Their figures imply about 82% for 2017–2019. Our own split of the 2021 totals by gas ratio gives mostly 60–85%. Aluminium in 2021 was then about 0.10–0.20 kg per tonne, or 30–55 Mt, against 5.6 Mt by the default.

**What could be saved:** reaching the average outside China would avoid 5–35 Mt CO₂e a year at 2025 output. This is an illustration, not a forecast, and at most about 0.06% of annual global emissions, below RGW's 0.1% line.

## How others count it

- **IPCC 2019 Refinement** (search results): 0.161 is the default for modern large cells without fully automated anode-effect control, with an uncertainty of −85% to +476%. For older point-fed cells it is 0.016 plus 0.009 for low-voltage effects. The market's 0.02 is close to that better class, not to the class Kim et al. describe for China.
- **EU carbon market** (search results): slope or overvoltage method. The higher tier needs factors measured on site, including non-anode-effect emissions, repeated at least every three years.
- **China's [2025 provincial inventory guide](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk05/202601/W020260104720924663816.pdf)** prefers local survey data and allows 0.02 and 0.0011 only as a fallback.

## Strongest counter-arguments

1. **Smelters may have improved.** Kim et al. say so cautiously. China's [science daily](https://www.stdaily.com/web/gdxw/2026-10/19/content_597626.html) reported in October 2026 (search result) that a Chinalco-led process cut PFCs from 1.12 to under 0.26 t CO₂e per tonne, across over 6 Mt of capacity. That is the developers' claim. It also shows that some cuts happen without a carbon price, helped by small power savings.
2. **The atmosphere includes chips, displays and rare earths.** A 2025 [preprint](https://egusphere.copernicus.org/preprints/2025/egusphere-2025-5656/) (search result) sees China's mix shifting towards electronics. If electronics emitted much less C₂F₆ per CF₄ than assumed, aluminium's share could fall to about a third. That would still be over three times the default. The inventory figure does not depend on this question.
3. **A default is cheap and hard to game.** Self-reported anode-effect minutes can be manipulated and miss low-voltage gas. Allowance effects are small for every gas under this formula, so the lost incentive is modest today.

## Who decides and what comes next

The environment ministry's climate department decides. Its [March 2025 work plan](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk03/202503/W020250326367625819894.pdf) promises to move firms gradually to "high-quality measurement" (高质量实测) of parameters such as fuels and raw materials, and to explore online monitoring. From 2027 it foresees better allocation methods and tighter totals. That is the opening. The 2026 plan was drafted in July and issued in September, so a 2027 draft in mid-2027 is our inference. **We found no announced revision of the aluminium guideline.** A new national standard, GB/T 32151.4-2026, took effect in August 2026 (search result). We could not read its PFC clause, and the market uses its own guideline.

**Suggested next step:** ask the ministry to (1) explain why the market uses 0.02 when its own inventory implies 0.07; (2) allow a facility factor from periodic audited gas measurement, including low-voltage; and (3) credit PFC cuts at full value outside the ±3% formula. A return to anode-effect minutes alone would repeat the low-voltage blind spot.

## How it was checked

- **Second check:** another AI session rechecked this note against the originals on 25 December 2026. It confirmed the clauses, factors and zero reward. It replaced the single 47 Mt estimate with a range, added the national inventory, corrected the maximum reward (0.21 t per tonne cut, not 0.18) and removed a misattributed quotation about the reason for defaults.
- **Read in the original:** the guideline's aluminium, PFC and annex sections, the explanatory note, the 2026 list, the work plan, both allocation plans, An et al. (main text) and Kim et al. **Relevant parts:** verification guide, 2023 instructions, 2026 draft plan, ministry Q&A, provincial guide, 2017 and 2018 inventories.
- **Read only in search results:** everything so marked, including price and output.
- **From memory:** 2021 output (38.5 Mt) and anode CO₂ (about 1.47 t per tonne, used only for scale).
- **Calculated:** [`aluminium_pfc.py`](aluminium_pfc.py). The inventory factor divides 2,600 t of CF₄ from metals by 36.83 Mt of aluminium. It assumes that all of it is from aluminium. The inventory reuses an older factor, so it is not a recent measurement. For the 2020–2021 inventory, China told the UN's [expert review](https://unfccc.int/sites/default/files/resource/terr2024_CHN_a01.pdf) (7 October 2026, finding 4.I.8, p. 9) that the industry association compiled the factors from facility-level measurements of anode use and anode-effect parameters at representative plants; the review does not give the values (read by the session lead on 25 December 2026).
- **Unknown:** where 0.02 came from; current smelter emissions; whether voluntary credits could pay for PFC cuts; whether a revision is being drafted.
