# What the Michigan capacity sales establish

**Use the prices to test [Thetford](CONSUMERS.md). Obtain both sides of settlement before assigning any resale value.** The January 2025–September 2026 FERC Electric Quarterly Reports (EQR) show 42 Consumers Energy (CE) and 1,982 DTE Electric seller transactions classified as CAPACITY. All list MISO as the purchaser. They establish a price check. They do not identify a future buyer or disclose the regional shortfall a new plant would prevent.

| Delivery period observed | CE reported MW | DTE reported MW | Both, $/MW-day |
|---|---:|---:|---:|
| Jun–Aug 2025 | 7,440.3 | 10,314.0 | 666.50 |
| Sep–Nov 2025 | 6,636.1 | 8,932.6 | 91.60 |
| Dec 2025–Feb 2026 | 6,646.9 | 9,460.0 | 33.20 |
| Mar–May 2026 | 6,595.8 | 9,019.9 | 69.88 |
| Jun–Aug 2026 | 7,863.4 | 10,490.9 | 424.30 |
| Sep 2026 | 6,947.3 | 9,540.7 | 33.92 |

Each covered month from June 2025 agrees to cents with the published [2025/26 rest-of-market prices](https://cdn.misoenergy.org/2024%20State%20of%20the%20Market%20Report704622.pdf#page=105) and [2026/27 Zone 7 prices](https://cdn.misoenergy.org/2026%20PRA%20Results%20Posting%2020260522%20-%20Corrections754715.pdf#page=13). The winter and spring 2026/27 values in the sensitivity come from the auction alone. In July 2026 DTE's four Monroe locations report 2,637.7 MW including 1,377.9 at units 1 and 2. The corresponding July 2025 amounts are 2,530.1 and 1,314.7 MW. Some other months omit one of these locations. An absent record is not evidence of physical unavailability.

**Example.** CE's MECS July 2026 record has 243,743.7 MW-days. Divide by 31 to obtain 7,862.7 MW, then add 0.7 at WEC. The gross charge is $103,429,659.21. Dividing by the combined 243,765.4 MW-days recovers $424.30, even though the rate field shows $424. The standardized quantity field multiplies these already aggregated MW-days by days again. DTE reports MW at $/MW-month, so use the quantity as MW and divide charges by MW times days. The calculations retain the two billing conventions and use the transaction dates for calendar months. They make no inference about continuous hourly dispatch.

**Settlement boundary.** [MISO's training material, pp. 15–16](https://cdn.misoenergy.org/20251111%20PRA%20Instructional%20Seminar%20Materials726863.pdf#page=15) credits committed zonal resource credits and charges load's final planning reserve margin requirement. Its settlement code `RT_RAA` reports a net amount. The EQR seller side alone gives $540.51m for CE and $746.90m for DTE in calendar 2025. In CE's Form 1, the entries specifically named MISO report $1,442,191 in resale demand revenue (schedule 310) and $15,119,181 in purchased-power demand charges (326). These categories need a reconciliation. Neither their difference nor the EQR total can be treated as profit, avoided cost or the incremental benefit on A-23. Ask for obligations, transfers, bilateral contracts, seasonal credits actually retained or sold, adjustments and rate credits, by portfolio.

## Reproduction

Run `python3 michigan_sales.py` for [the monthly data](michigan_sales.csv). For the full seller extraction use Python, PyArrow (26.0.1 here), curl and an empty local folder. Download [schedule 310](https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/stable/ferc1_xbrl/sales_for_resale_account_447_310_duration.parquet) and [schedule 326](https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/stable/ferc1_xbrl/purchased_power_326_duration.parquet) to the same folder, preserving names.

```sh
python3 michigan_eqr.py /path/to/data 2025q1 2025q2 2025q3 2025q4 2026q1 2026q2 2026q3
python3 michigan_sales.py --sales /path/to/data --form1 /path/to/data --save /path/to/output
```

The [PUDL public distribution](https://docs.catalyst.coop/pudl/en/latest/data_access.html) mirrors FERC records. The extractor reads byte ranges from its public quarterly transaction files, selects C000191 and C000415 as sellers and the exact product CAPACITY. It does not search filings by counterparts or other product codes. [Snapshot hashes](michigan_market.sha256) cover the seven selected quarterly CSVs and two source Parquets. If any change, review amendments or formatting changes first. December 20, 2026 internal analysis.
