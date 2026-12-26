# Do repeated methane observations coincide with unused power outlets?

**For noncommercial mitigation research, check JED in Florida first.** Of [107 US engine–landfill pairs](../outlets/README.md), 20 have at least two nearby, spatially clustered detections a week apart. Four also clear an illustrative economic hurdle after reserving historical power output and already flared gas. Only JED still clears it at half the assumed gas increase and lower uptime. None clears all those tests at $50/MWh. No plume rate is converted to annual methane, usable gas or sales.

**Data by Carbon Mapper®**. The observational findings here and [derived](checks.csv) [tables](pairs.csv) are offered under the same [Carbon Mapper terms, sections 3.1–3.4](https://carbonmapper.org/terms), including attribution, noncommercial use, mitigation purpose and share-alike. Keep these findings out of paid products and commercial prospect lists. The separate [outlet model](../outlets/) works without satellite data.

## Four checks in order of downside price threshold

| Nearby EPA landfill / EIA plant | Detection days within 1 km | Selected close pair, UTC | Distance between origins | Stress MWh/year | Required net price per MWh |
|---|---:|---|---:|---:|---:|
| JED, FL / 60701 | 7 | 2025-10-22 and 2026-07-21 | 56 m | 2,663 | $53.78 |
| Brevard Central, FL / 61777 | 21 | 2025-03-07 and 2026-08-20 | 8 m | 1,031 | $83.51 |
| Osceola, FL / 61780 | 2 | 2026-01-28 and 2026-03-23 | 60 m | 929 | $88.84 |
| Colonie, NY / 56324 | 3 | 2025-12-08 and 2026-05-18 | 44 m | 622 | $115.37 |

Days count any qualifying nearby observation. Display the pair with the latest second date and then smallest separation. Dates reflect the catalog vintage. The last observation at a location does not establish current emissions, cause, operator responsibility or whether the emissions are recoverable. At Brevard, a [Florida public notice](https://classifieds.gannettclassifieds.com/marketplace/bre/advert/public-notice-of-intent-to-issue-air-permits-retail_1545635) describes electricity and renewable natural gas routes. Treat changes in allocation between them as a competing explanation before valuing spare generation.

### JED test to run before considering equipment

- [Florida permit, PDF p. 9](https://www.epa.gov/system/files/documents/2025-01/0970079-019-av-final-tv-permit-renewal_signed.pdf#page=9) records mandatory gas collection and control since 2008. Baseline the required work, ordinary repairs, approved investments and future expansion. [The accompanying statement, PDF p. 7](https://www.epa.gov/system/files/documents/2025-01/0970079-019-av-sob.pdf#page=7) reports six installed engines and electricity sold to Orlando Utilities Commission. [LMS](https://www.lms.com.au/projects/) describes a partnership with Waste Connections and 9.6 MW installed. Use only commissioned equipment.
- [OUC's 2025 report, printed p. 23](https://www.ouc.com/wp-content/uploads/2026/02/2025-Financial-Statistical-Report.pdf#page=31) lists a 9 MW Holopaw landfill power purchase agreement with 38,280 MWh for the year ending September 2025. [OUC's 2026 plan, PDF p. 13](https://www.floridapsc.com/pscfiles/website-files/PDF/Utilities/Electricgas/TenYearSitePlans/2026/Orlando%20Utilities%20Commission.pdf#page=13) identifies Holopaw JED. Calendar-year EIA output of 37,070 MWh and fiscal purchases need settlement reconciliation. Even substituting the highest of OUC's five fiscal values, 45,567 MWh, the 80% uptime case leaves 8.4 MW × 8,760 h × 0.80 − 45,567 − 8,185 of prior flare potential = **5,115 MWh/year** of modeled room.
- The 5% gain hypothesis on the 2022 collected flow yields 2,662.56 MWh/year. At $75/MWh, $35/MWh variable cost and $50,000/year all fixed including capital, the annual margin is **+$56,502**. At $50 it is **−$10,062**. Neither price is a verified contract rate. At $75 require more than 1,250 incremental paid MWh/year, equivalent to about 287 t CH₄/year delivered to the engine. That is a sales requirement, with no estimate of climate benefit.
- **Falsification.** Reconcile dated plume observations with contemporaneous work orders, collection and flare meters, engine outages, alternative gas uses, permit work, power prices and incremental dispatch rights. Reject if the source was already addressed, outside the site, diffuse without a recoverable route, or within the baseline. Require a separate drop in measured whole-site methane after downstream losses. Do not finance from satellite detections alone.

## Audit and reproduction

The [Carbon Mapper catalog](https://api.carbonmapper.org/api/v1/catalog/plume-csv?plume_gas=CH4&instrument=tan) snapshot has 20,166 distinct Tanager methane plumes, including 1,241 US Solid Waste (6A) rows through 2026-11-18. Require exactly one candidate within 2 km across all 2,323 geocoded EPA LMOP entries. Exclude 137 ambiguous rows nationwide. Keep origins within 1 km of the candidate, requiring at least one pair at most 150 m apart and separated by at least seven days. This is a proximity screen without parcel boundaries, ground attribution, clear-overpass denominators or corrections for targeting.

- Reducing origin separation to 75 m or extending the time gap to 30 days leaves the same four positive counts at the higher historical output. Tightening distance to the registry point to 500 m leaves three. Shifting the catalog approximately 5.56 km north or south gives zero recurrent matches. This checks gross spatial alignment only.
- In a retrospective time split, require two eligible plume records already public and unmodified since 2026-04-30, then an observation after that date within 150 m of an earlier endpoint. Seven sites pass, two clear the higher-output hurdle and one clears the $75 stress case. The financial data were selected retrospectively. No prospective prediction or persistence rate follows.
- The first financial test uses 2025 output, 10% hypothetical extra collection and 93% uptime. Next substitute the higher output of 2022 and 2025. Stress reduces extra collection to 5% and uptime to 80%. All tests reserve the entire reported 2022 flare flow before incremental sales and use the assumptions above. Charge no carbon or renewable credits. The [site data](pairs.csv) cover only sites passing the higher-output case. No quantity is credited to a worldwide emissions target.

Run from this folder after preparing the four [public inputs](../outlets/README.md#reproduce). Obtain the dated catalog separately under its terms. The research snapshot has SHA-256 `b32c273ae77c266d4686425298cff5c9177dcbb6d78602ca287308ea48ca7dce`. It is not bundled. A live export may differ. Use `--updated` for a newly checked catalog vintage and retain its digest, dates and results separately.

```sh
python3 -B match.py "$work" "$work/cm_tan_global_plumes.csv" "$work/observations"
cmp checks.csv "$work/observations/checks.csv"
cmp pairs.csv "$work/observations/pairs.csv"
```
