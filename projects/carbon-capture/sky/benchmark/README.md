# Humid air benchmark for recipe 7258

**No water-repelling material in the checked reports demonstrated both targets.** [Recipe 7258](../target/spec.csv) asks for 2.136 mmol CO₂/g with at most 0.515 mmol H₂O/g at 25 °C, 80% RH and 420 ppm dry CO₂, a ratio of 4.145. A molecular triamine exceeded the [silica comparison](../target/AFFINITY.md) of 0.20 on a different measurement basis. Its best paired ratio here was **0.50**, still a factor of **8.2** short. It actually absorbs enough water to partially dissolve.

The experiments below use humidified nominal 400 ppm CO₂ in N₂. They approximate atmospheric concentration but omit oxygen. Values are molar loadings in mmol/g. Ratios use measured amounts directly. No extrapolation to 25 °C and 80% RH is applied.

| Material | °C / RH | CO₂ | Water | CO₂/water | Measurement |
|---|---|---:|---:|---:|---|
| TEPA(50) on Mg₂(dobpdc) | 25 / 70% | 3.9 | ≈15.3 | ≈0.25 | Humid fixed bed |
| PEI30 on MIL-101(Cr) | 25 / 70% | ≈0.94 | 41.7 | ≈0.023 | Humid fixed bed |
| Same support with PEI30 and glycerin | 25 / 70% | ≈0.56 | 26 | ≈0.022 | Humid fixed bed |
| TriH at 50 sccm, Table S3 | 20 / 80% | 6.4 | 12.7 | 0.50 | CO₂ uptake and water recovered afterward |
| TriH at 200 sccm, Table S5 | 20 / 80% | 8.9 | 22.7 | 0.39 | Same paired method |

- [Song et al., Industrial Chemistry & Materials, Figs. 2 and 4a](https://doi.org/10.1039/D5IM00002E) give first-cycle CO₂ and the 70% RH red fixed-bed water point (read to about ±0.5 mmol/g). The study separately plots pure-water gravimetry at 30 °C. Both values used here concern humid fixed beds at 25 °C. Cycle identity of the water point is unspecified. Hydration helps the amine take up CO₂.
- [Song et al., Separation and Purification Technology, §2.5.3 and Fig. 5](https://www.sciencedirect.com/science/article/pii/S1383586625042248) integrated both outlet signals against blanks. The [last bars in panel a](https://ars.els-cdn.com/content/image/1-s2.0-S1383586625042248-gr5.jpg) give CO₂ to about ±0.03 mmol/g. The text gives the water numbers. Filling pores with glycerin reduced water at this condition but also lost enough CO₂ to erase the ratio benefit.
- [Huang et al., JACS, Figs. 6–7](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=958798) and [supplement, §1.9 and Tables S3–S6](https://doi.org/10.1021/jacs.4c18643.s001) used full breakthrough integrals and subsequent N₂ desorption. Table S3 used 1,000 minutes of exposure. The 200 sccm run reached 90% of inlet at the outlet after 3.05 hours. Water condensed in the line before re-evaporating. Its integrated quantity is a proxy for retained water, with uncertain timing. In a separate ten-cycle 420 ppm simulated-air test, Table S6 totals 33.9 mmol/g CO₂ and 128.3 mmol/g H₂O released (ratio 0.264). Its caption says 60% RH while §1.9.3, Fig. S49 and the main text say 80%. Leave those cycles outside the 80% comparison.
- [Chen et al., ACS Applied Materials & Interfaces](https://doi.org/10.1021/acsami.6c04052) report about 3.06 mmol/g CO₂ and a 70% water decrease versus an uncoated MOF. [Supplement p. 2](https://doi.org/10.1021/acsami.6c04052.s001) describes indoor air compressed then regulated to 200 kPa upstream. I could not verify the paired absolute water uptake or test RH for the loaded, polystyrene-coated material. Its result cannot supply this ratio.

## What would close the gap?

For an inert support with unchanged active material at mass fraction `x`, the two targets require `2.136/C ≤ x ≤ 0.51534/W`. Even TriH's favorable Table S3 pair needs **at least 33.4% active mass for carbon and at most 4.1% for water**. At fixed CO₂ uptake that requires suppressing at least 87.8% of the water before dilution could work. Water enables TriH capture, so the fixed-carbon assumption is generous. A distinct experiment suggested by Figs. S41–S42 would meter a 70 °C drying stage separately from 110 °C CO₂ release. The reported N₂ sweep tests leave the cost of drying, sweep separation and sorbent volatilization open.

Run `python3 -B compare.py > comparison.csv` for the [arithmetic](comparison.csv). Extra digits show calculation precision only. The decisive missing measurement is simultaneous uptake of both gases on the same dry-mass basis in shaped, hydrophobic material at the exact target conditions, followed by measured recovery.
