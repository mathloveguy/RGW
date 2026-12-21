# Blue Water's missing January

**DTE Electric · 20 December 2026 · [Carbon capture](DTE_DELIVERY.md) · [Monthly data](dte_history.csv) · [Annual filing](dte_form1.csv) · [Market totals](dte_eqr.csv)**

Blue Water contributes **+5,558,294 tons** of the proposed portfolio's **+6,749,730 tons** of additional direct fleet CO₂ in [revised DTE A-15](https://openmpsc.com/files/bb/a00cs00002UqezzAAB.pdf#page=80). Its sign varies, with higher emissions in 11 years and lower in nine. Request its annual and hourly net dispatch alongside purchases and exports for both portfolios. Improving capture elsewhere cannot by itself erase this difference with other plants fixed.

Before using a historical rate, align coverage. A naïve 2024 join yields 0.3774 metric t/MWh. Annual Form 1 gives **0.3420** and the matched February–December records give **0.3417**. The first figure is 10.34% above the annual comparison because it divides a full year of direct CO₂ by eleven months of generation.

| Period | EIA attributed net MWh | Form 1 net MWh | EPA calendar CO₂, metric t | Matched EPA/EIA t per net MWh |
|---|---:|---:|---:|---:|
| 2023 | 8,216,638 | 8,216,647 | 2,769,473 | 0.3371 |
| 2024 | 7,440,041 | 8,209,188 | 2,807,919 | 0.3417 |
| 2025 | 8,350,867 | 8,349,605 | 2,881,174 | 0.3450 |
| Jan–Sep 2026, provisional | 3,619,950 | — | 1,267,965 | 0.3503 |

**What happened in January 2024?** In [EIA-923 final 2024](https://www.eia.gov/electricity/data/eia923/archive/xls/f923_2024.zip), plant 62192, Page 1, both gas turbine and steam cycle rows show dots for January net generation and electric fuel. EPA reports 292,462.104 short tons CO₂ and 4,921,246.637 MMBtu. The annual net difference, 769,147 MWh, implies 6.398 MMBtu/net MWh if assigned entirely to that month. Adjacent years differ by +9 and −1,262 MWh. Keep the January cells blank.

**An independent reporting channel.** [FERC's reporting explanation, paragraph 97](https://www.ferc.gov/sites/default/files/2026-03/RM23-9-000.pdf#page=59) supports including negative real-time adjustments. Use the [2024 Q1 EQR file](https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/ferceqr/core_ferceqr__transactions/2024q1.parquet), DTE C000415 sales of ENERGY to MISO at `DECO.CC.BWEC` by transaction start in Eastern standard time. Retain signs and sum MWh directly.

| Month | Hourly MWh | Five-minute MWh | Combined MWh | Combined less comparison |
|---|---:|---:|---:|---:|
| Jan | 843,235.0 | −74,066.67 | 769,168.33 | +21.33 vs annual residual |
| Feb | 749,998.8 | −27,708.86 | 722,289.94 | +23.94 vs EIA |
| Mar | 564,235.4 | −19,748.57 | 544,486.83 | +318.83 vs EIA |

Market settlement and plant meters differ. The agreement corroborates scale and timing. It does not certify a replacement monthly observation. [State estimates](PLANT_GAPS.md) for Michigan sector 1 gas CT and CA already include 773,067.92 MWh in January. The annual emissions workbook carries the equivalent of 8,213,108.927 MWh under 99999 for these keys. Do not add the annual residual to the state total.

**Dispatch scale.** Summing EPA and Form 1 over 2023–25 yields 0.37634 short tons or 0.34141 metric tonnes per net MWh. If A-15 tons are short, the cumulative Blue Water difference is equivalent to about 14.77 TWh at that historical rate. If metric, 16.28 TWh. Future dispatch, heat rates and fuel mix may differ. This conversion cannot identify a causal generation increase or displaced emissions.

## Reproduction

Run `python3 -B dte_operations.py` for this check and the [Fermi analysis](DTE_NUCLEAR.md). For a rebuild use Python 3.14 with PyArrow 26.0.1, curl, [EIA-860 2025](https://www.eia.gov/electricity/data/eia860/) `eia8602025.zip`, [EIA-923](https://www.eia.gov/electricity/data/eia923/) `f923_2014.zip` through `f923_2026.zip` (September 2026 snapshot), [EPA CAMD](https://zenodo.org/records/24649313) `epacems-2023.zip` through `epacems-2026.zip`, and [FERC Form 1 schedule 402](https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/stable/ferc1_xbrl/steam_electric_generating_plant_statistics_large_plants_402_duration.parquet). Use original filenames. [Input pins](dte_sources.sha256) supplement [CAMD pins](michigan_cems.py). Set DATA to the input directory and OUT to an empty comparison directory.

```sh
python3 -B dte_history.py "$DATA" --save "$OUT"
python3 -B dte_eqr.py --save "$OUT"
python3 -B dte_operations.py --save "$OUT"
```

The [history script](dte_history.py) pairs EPA combustion units 11 and 12 with total net CT and CA output, including the steam cycle. It verifies complete hour keys. For Fermi select plant 1729 nuclear unit 2, exclude the peaker and retain negative months. Form 1 net generation excluding plant use is in kWh. The [EQR script](dte_eqr.py) uses the public object identifier and reads only selected Parquet ranges. The final command reads the included extracts beside the script. Compare rebuilt CSVs before substituting them.
