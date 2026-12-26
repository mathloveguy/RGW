# What is an extra unit of captured gas worth?

**Do not sign a fixed fee on the strength of a collection increase.** For an existing gas plant, pay for additional delivered energy after ordinary repairs, subject to separate confirmation that total methane emissions fell. A second test at operating electricity sites finds little room for additional generation. Neither test establishes new global abatement.

## Oklahoma City gas sales

[Britton and Bingham, LoCI and Aria, printed pp. 3, 6–7, 10–11 and 13](https://locicontrols.com/hubfs/PDFs/Technical%20Papers/Aria%20Energy%20Technical%20Paper.pdf?hsLang=en#page=7). The authors selected 50 high-flow wells out of 129. The paper reports 55% more methane flow over a winter. Figure 1's printed averages give 937.8 / 615.2 − 1 = 52.4%. Eight wells were added just before deployment. Seasonal changes, pressure, faster repairs and pre-existing flaring can change sales independently of extra methane capture.

Reprice the **delivered** energy in Figure 2. Remove $20 of RIN credits from the authors' $23/MMBtu example. Retain $3 gas, the operator's 70% share and 50 × $6,000 annual service. These historical prices are illustrative. No labor, downtime or additional credits. No added processing, installation or drilling charges either. Treat the graph as average daily MMBtu at weekly positions. The time denominator is not explicit. Confirm against custody records before underwriting.

| Comparison to same season one year earlier | Extra MMBtu/day | Annualized margin at $3 | Gas price needed | Maximum service per well-year |
|---|---:|---:|---:|---:|
| Mid-October through January, 16 points | 395 | +$2,733 | $2.97 | $6,055 |
| Later February points, 4 | 336 | −$42,720 | $3.50 | $5,146 |
| All 20 | 383 | −$6,358 | $3.07 | $5,873 |

Annualizing each short window is a sensitivity. Margin = mean daily difference × 365 × $3 × 0.70 − $300,000. Break-even is 391.4 MMBtu/day. Each line read five pixels differently in opposing directions changes the difference by 15.1 MMBtu/day and margin by about $11,500/year. The winter sign is unresolved. The later weeks are a retrospective check at the same site. Their margin remains negative under that reading error. A separate manual reading gave 394 and 332 MMBtu/day. Neither sign proves annual returns or the contribution of automation. A **20% margin on retained sales** in the later period would cap annual service plus all other incremental costs at about $4,116 per well even if every additional sale were attributable.

## California electricity sales

[LoCI reports](https://locicontrols.com/recology) 211,000 MMBtu more gas and 4,002 t methane recovered at two Recology sites in 2025 against its baseline. A cross-check of existing **next** capacity uses [EIA-860](https://www.eia.gov/electricity/data/eia860/) operating generators and [EIA-923](https://www.eia.gov/electricity/data/eia923/) final 2025 generation. Summer and winter capacities agree.

| Plant | MW | Electric fuel MMBtu | Net MWh | Extra MWh at rating all year |
|---|---:|---:|---:|---:|
| G2 Energy Ostrom Road, 57133 | 3.3 | 297,592 | 27,715 | 1,193 |
| G2 Energy Hay Rd, 58320 | 1.5 | 132,953 | 12,769 | 371 |

At each plant multiply 8,760 hours by its rating, subtract observed net generation and apply the plant's average MMBtu/MWh. This generous flat-capacity model leaves **16,673 MMBtu**, just 7.9% of another increment the size of the vendor's claim. The calculation neither challenges the prior increase nor measures emissions. It assumes full availability at reported ratings and unchanged efficiency. Check actual load curves, export rights and downtime. Even at a hypothetical $60/MWh net energy value, the incremental room is worth just $93,840/year across both plants. Seek a contracted thermal customer before increasing recovery beyond that outlet. Gas redirected from flaring can earn money with no extra methane destruction.

## Reproduction

Use Python 3 and Poppler pdfimages. Save the linked technical paper as trial.pdf and the final annual files as eia8602025.zip and f923_2025.zip together outside the repository. Run `python3 audit.py /path/to/files`. It verifies file hashes and reads the embedded plot on PDF page 8, without republishing the source image. At 20 weekly x positions, take the median colored pixel ordinate of each trace. Use green for 2017–18, gray for prior October–December 2016, and blue for prior January–February 2017. The 600 and 1,600 gridlines are at rows 854 and 190. A 664-pixel gap equals 1,000 MMBtu. The script matches EIA plant codes, checks fuel types and uses 860 columns R/S and 923 columns CQ/CR. This is an AI audit of public material, without operator confirmation.
