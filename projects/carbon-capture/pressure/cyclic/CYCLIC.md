# Vessel life at 66 bar

**No reviewed source validates 695,741 full pressure swings at the proposed wet thermal duty.** The 24 shells each see 23,191 cycles/year at 85% availability. A media change at 210,000 cycles comes after 9.055 years and leaves the vessel cycle count unchanged. The 30-year estimate assumes one excursion from 1 to 66 bar absolute and back per cycle. Pressure equalization steps, start-ups and actual metal temperatures require separate assessment.

## Evidence at comparable pressures

* [Honeywell UOP, pp. 1–2](https://uop.honeywell.com/content/dam/uop/en-us/documents/industry-solutions/refining/hydrogen-purification/honeywell-uop-psa-history-TechPaper.pdf?download=true#page=2) describes hydrogen adsorbers with carbon steel shells designed for fatigue. Feed pressures typically span 10–40 bar gauge, reaching 67 at the extreme. Feed pressure establishes neither the full swing nor the ability to generate high-pressure CO₂ from low-pressure gas.
* [Kadarno et al., Tables 1 and 5](https://iopscience.iop.org/article/10.1088/1742-6596/1198/4/042015/pdf#page=5) model a wet gas molecular sieve dryer at 67 and 57.7 bar absolute, 60 and 280 °C. Their highest calculated fatigue usage was 0.795 for 10,950 daily cycles over 30 years. Our case requires **63.5 times as many cycles and 7.0 times the pressure range**, with a smaller bed temperature swing. These ratios cannot scale damage or establish actual service life.
* [EIGA 210/23 §§7, 9](https://www.eiga.eu/uploads/documents/DOC210.pdf#page=13) reports 50,000–100,000 cycles/year for hydrogen units and identifies weld fatigue and corrosion. [Kwon and Lee, 2022](https://www.h2-tech.com/articles/2022/q3-2022/maintenance-and-reliability/case-studies-evaluation-of-the-soundness-and-remaining-life-of-psa-vessels-with-weld-defects/) assessed 12 vessels with weld defects. At 100 cycles/day their predicted **remaining** lives ranged from 302 days to about five years. The analysis excluded thermal transients. These results do not measure failure rates for new vessels.
* [Hua et al.](https://www.sciencedirect.com/science/article/pii/S1750583614002886) observed localized corrosion on X65 steel in water-saturated CO₂ at 80 bar, 35 and 50 °C after 48 h. Different steel and fluid conditions preclude a life estimate. A defensible quote requires the actual wall temperature, water exposure and pressure histories, a qualified cyclic-service assessment and inspection access costs.

## Replacement sensitivity

Hold the [24-shell cases](../VESSEL.md) fixed. The $5.53729/t starting cost includes $6/kg media at years 0, 10 and 20. Add $1.17618/t for the reference fleet or $0.29229/t for the aggressive 101D discount. Both exclude switching. These are alternative lifetime assumptions, without credit for salvaged parts.

| Assumed shell life in cycles | Renewal years | Extra $/t reference | Extra $/t discounted fleet | Maximum initial fleet $m at $5.84/t |
|---:|:---|---:|---:|---:|
| 210,000 | 9.06, 18.11, 27.17 | 0.802 | 0.199 | 1.437 |
| 350,000 | 15.09 | 0.291 | 0.072 | 1.938 |
| 500,000 | 21.56 | 0.193 | 0.048 | 2.077 |
| 700,000 | None | 0 | 0 | 2.417 |

Even with **no shell renewal**, limiting only media to 210,000 cycles adds $0.04626/t over the ten-year purchases. The discounted fleet then costs **$5.87584/t** including the baseline, or $5.85668/t with a generous prorated residual credit on the last fill. If both require renewal at 210,000 cycles, the subtotal reaches $6.07510/t without credit. These scenarios imply no measured lifetime.

## Inspection and media loss

[UOP and Western Refining, AFPM Question 8](https://www.afpm.org/print/pdf/node/40862#page=1) report 20–30 years of operation in some hydrogen units, customer inspection intervals of 2–5 years, and potential unloading for internal access. One operator recommends replacing all unloaded media. These observations motivate cost cases only.

[SoCalGas SCG-209-E, Table 1g-1](https://www.socalgas.com/sites/default/files/SCG-209-E_CLEAN_Errata_Rebuttal_Testimony_of_Travis_Sera_and_Avideh_Razavideh_Gas_Integrity_Management_Programs.pdf#page=53) estimates $3,143 per vessel for inspection, data and quality checks, based on storage experience. Assume the filing's constant 2021 dollars and reprice to $3,353 with [BLS engineering services PPI](https://fred.stlouisfed.org/data/WPU453201), 132.340 / 124.055. This analogy omits repairs and separate engineering oversight. No matching adsorber quote was found.

* For all 24 vessels every five or two years, gross inspection costs are $0.01383 or $0.03987/t. The discounted case can absorb only $2,526 or $876 **extra per vessel visit**. Existing maintenance allowances are $0.03557/t discounted and $0.14315/t reference. Count only expenses exceeding available coverage.
* Full media loss at five-year visits would add purchases at years 5, 15 and 25 for **$0.24720/t**. With all inspection labor covered, losing 4.2% of a fill at each of those visits consumes the discounted case's $0.01042/t headroom. This assumes years 10 and 20 still replace entire fills. Two-year full replacements instead add $0.99881/t.

[Run the calculation](lifecycle.py) with `python3 -B lifecycle.py > lifecycle.csv`. Each [row](lifecycle.csv) stands alone. Price initial installation once at 8.84% plus 3.106% annual burden. Discount later outlays at 6.56% real, annualize over 30 years at 7.7054% and divide by 954,035 original kiln tonnes captured per year. Repurchase shells at installed cost with no duplicate annual burden, removal, downtime or dismantling charges. The optional terminal credit discounts unused life of the final replacement to year zero. Negative signed budgets mean other costs alone exceed $5.84/t.
