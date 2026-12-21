# DTE large loads and residential rates

**U-22168 · 20 December 2026 · AI arithmetic check.** Ask DTE for the bridge from Bilyeu workpaper KB-1 to Machi workpaper PM-1, including gross amounts, large-customer recoveries, remaining amounts, eligible sales and each class allocation by year. The sign of the modeled residential effect of adding Google depends on that bridge.

## Follow the dollars

Use 2027–46 at 7% with 2027 as year zero. Positive means adding load **and** associated resources. [Manning Q148–149](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=277) also changes efficiency and reoptimizes. No Google-only case isolates the reverse order.

| Comparison | Present value in $million |
|---|---:|
| Both versus neither, portfolio requirement in [A-2.4 p127](https://openmpsc.com/files/86/a00cs00002JuLXIAA3.pdf#page=127), removal signs reversed | +10,190 |
| Separate renewable compliance terms, [A-19 pp403–406](https://openmpsc.com/files/af/a00cs00002JvQppAAF.pdf#page=403) lines 8 and 33, counted once | −4,955 |
| Sum of all four class projections, lines 43 less 3 | +5,232 |
| Residential | −1,552 |
| Commercial | −1,041 |
| Industrial, including large loads | +7,838 |
| Other | −13 |

The $3 million residual is consistent with independently rounded annual cells. Residential sales match across cases. The residential projection rises by $175 million PV during 2027–31. For 2028, A-19.4 p407 lines 15, 18, 21, 28 and 46 imply $64 more electricity expense at 7,388 kWh and a 0.27 percentage point higher energy burden below 150% of the federal poverty level. These are stylized estimates. [Machi Q13–21](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=999) uses a 2.36% growth proxy, excludes several future rate components and disclaims proposed rate allocations. The filed −4.1% in A-19 line 65 compares average rates against the **updated 2022 plan**, a separate comparison.

## Google with OACS already included

A-2.4 adds $6,159 million. Residential production rises $643 million after allocation (A-19 line 31 × 36 less 30 × 35). Renewable compliance offsets $766 million (33 × 38), yielding −$123 million, matching lines 43 less 18. Holding all else fixed, break-even requires about **84%** of that offset. Alternatively, increasing the assumed 32.24% residential production share by **0.334 percentage points** from 2029 alone erases the decrease.

[Bilyeu Q55](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=689) describes amounts for other customers after estimated large-load recoveries. [Machi Q17](https://openmpsc.com/files/e3/a00cs00002Jut14AAB.pdf#page=1003) uses total projected sales. In 2029, [A-7.2 p229 line 28](https://openmpsc.com/files/af/a00cs00002JvQppAAF.pdf#page=229) confirms 15,556 / 57,171 GWh = 27.21%, including 18,182 GWh of large loads. Excluding those sales gives 39.90%. Applying this alternate denominator annually to line 33 alone increases the offset by $351 million PV. This sensitivity cannot establish an allocation error. The workpaper bridge would clarify who receives the adjustment. No inference about billed amounts, required builds or emissions follows.

## What the parallel renewable filing establishes

In DTE's [amended renewable energy plan, U-22057 A-26 pp. 81–82](https://openmpsc.com/files/86/a00cs00002JsghWAAR.pdf#page=81), lines 12 and 13 give exactly the same annual total with and without Google, $50,163m summed over 2026–45. The amount assigned to other customers falls from $40,062m to $34,771m. The **$5,291m** undiscounted difference comes from allocation within this exhibit. OACS changes the total as well. Lines 17–18 show a further $3,916m benefit to other customers from OACS with Google absent. [Bilyeu Q65](https://openmpsc.com/files/86/a00cs00002JsghWAAR.pdf#page=57) identifies these as amounts remaining after allocation. The amounts overlap the main rate analysis. Do not add them to it.

We checked the common 2027–45 years. Multiply A-26 line 12 by one minus large-load sales divided by bundled retail sales **including distributed generation outflows** ([A-21 p. 196](https://openmpsc.com/files/86/a00cs00002JsghWAAR.pdf#page=196), e and l). The result reproduces line 16 within $1m in all 19 years. Using column j before outflows misses that tolerance in 2032–45. A-21's large-load, residential and unadjusted retail sales match IRP A-7.2. In [Q42](https://openmpsc.com/files/86/a00cs00002JsghWAAR.pdf#page=48), the reference to A-22 column e appears misplaced. A-22 covers customer choice.

| Same years, 7% discount, $million | REP A-26 | IRP A-19 | IRP minus REP |
|---|---:|---:|---:|
| Google, lines 20 vs 33 | −2,728.65 | −2,746.51 | −17.86 |
| OACS, lines 21 vs 8 | −2,032.54 | −2,068.94 | −36.40 |

A-19's OACS amount differs by $9m in 2033. Rounding to whole millions alone cannot account for that. Reconcile vintages and eligible sales before using the alternative residential denominator above. The filings disclose no direct climate effect of this accounting difference.

## Reproduce

Use the [DTE retrieval instructions](DTE_CAPTURE.md#reproduction-and-scope) for U-22168 filings 0013 and 0015, plus the [amended plan](https://openmpsc.com/files/86/a00cs00002JsghWAAR.pdf) as `U-22057-0001.pdf` (SHA-256 `86b4dcebf2d4ccfde0b7bd9c293da765c9f98f221ee8803606e850e6aea4ecc9`). Run `pdftotext -layout NAME.pdf NAME.txt` on each and `python3 dte_rates.py INPUT_DIR`. Add `--annual > dte_rates.csv` for the [annual table](dte_rates.csv). Joint columns compare both versus neither. Google columns compare both versus OACS alone. Dollar columns are annual millions before discounting.
