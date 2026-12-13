# Which methane reductions can be tied to a repair?

**P2 · Yemen · MARS source YEM_S_004.** The public archive contains detections 31, 32 and 33 calendar days after a temporary production halt. The operator subsequently closed the well indefinitely. A case register should preserve the failed repair attempt separately from the shutdown.

## What the public record supports

| Date | Evidence |
|---|---|
| January 2022 onward | Retrospective imagery shows emissions by January 2022. The actual start is unknown. UNEP reports tracking the source through its Methane Alert and Response System (MARS) from September 2024. |
| 17 December 2024 | UNEP notified SEPOC. The operator traced the leak to a well casing. |
| 9 March 2025 | Production temporarily stopped. SEPOC attempted repairs. The public account gives no precise restart time. |
| 9–10 April | The archive records Landsat plumes on both days. This rules out uninterrupted cessation since 9 March. The intervening weeks cannot be counted as continuous leakage either. |
| 11 April | The archive records a Sentinel-2C plume at 07:16:41 UTC. UNEP's case sheet lists 11 April as the reported mitigation date. The order within the day is unknown. |
| 13 April | UNEP reports the decision to shut down indefinitely and same-day satellite confirmation. The technical study dates the shutdown to 13 April. Exact ordering within each day is unresolved. |

Compare [UNEP's performance report, p. 16](https://wedocs.unep.org/server/api/core/bitstreams/48c9c986-d316-4fa0-8210-5e32e647ed12/content#page=18), the [15 July 2025 case sheet](https://wedocs.unep.org/handle/20.500.11822/48239) and the [MARS team's study, Yemen and Fig. S14](https://arxiv.org/html/2511.21777v2). The reports share evidence. This is an AI-assisted source comparison without independent image processing.

## Checking the conflicting dates

The sheet identifies Landsat 9 on 10 April as the last detection. In the public archive the 9 and 10 April tiles start with `LC09` and `LC08` respectively ([USGS identifier format](https://www.usgs.gov/faqs/how-can-i-tell-difference-between-landsat-collections-data-and-landsat-data-i-have-downloaded)). The 11 April tile starts with `S2C`. Both the plume table and the source summary put the last detection on 11 April. The record shows insertion on 12 May 2025, before the sheet date, and an update on 17 February 2026. The archive cannot establish what the sheet's authors saw.

Download the [MARS sources and plumes CSV ZIP](https://methanedata.unep.org/download-dataset). Run `python3 projects/methane-repairs/check_case.py PATH_TO_ZIP`. The [check](check_case.py) filters both tables, reconciles 149 distinct plume IDs with the count and verifies the latest timestamp and ID. The 13 December 2026 KST download had SHA-256 `c9b5556d92f7548a9b6aeb4528ddd72645ef52e18a06e9deb344f82ec4dcdf79`. Updated archives may differ. These filtered observations and date differences derive from UNEP's International Methane Emissions Observatory, [MARS data and definitions](https://methanedata.unep.org/dict-mars-plumes), [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). No raw archive is distributed here.

## How a missing observation changes the decision

Hide the recurrence evidence. A March intervention followed by a mid-April nondetection would fit either an immediately successful repair or a leak that stopped only with shutdown. Restore any of the three April detections and the immediate, lasting repair explanation fails. A nondetection can only constrain emissions within that observation's sensitivity and coverage.

**Record operating state at each verification time** (comparable production, reduced production, shut down or unknown). The [IEA and UNEP guidance, steps 3–5 and Annexes C–D](https://www.iea.org/files/349fc95b-64f8-4cb4-ba69-db99afc764fd/RespondingtoSatelliteNotificationsfromtheMethaneAlertandResponseSystem.pdf#page=33) already requests action dates and verification details. Pairing each check with operating state would distinguish a repair tested in service from a quiet site after closure. Keep missing coverage separate from a usable nondetection.

The study's roughly 19,000 tonnes of CH₄ describe the year **before** mitigation. Estimating avoided methane would require the likely leak duration without action, residual emissions and any displaced production. RGW had no role in this intervention.

**Operating-state comparison.** A [Los Angeles operator report](VALLEY.md) supplies separate offline and standby rates. Changing that single input moves the implied reduction by eight percentage points. The regulator confirmed repairs, but comparable throughput at each check remains unknown.

**Duty cycle.** A [paired field trial](DUTY.md) supplies dates, operating hours and measurement limits. For one engine the estimated direction at Phase II hours changes with the sampling rule. Different rods and uncertain running effects prevent a causal repair estimate.

**Follow-up flights.** In California's June 2023 [airborne survey](REFLIGHT.md), 11–13 of 23 oil and gas sources seen at Elk Hills on 12 June had no plume two days later, before any operator was notified. One post-repair flight without a plume therefore raises the odds of a stopped leak by about 2, and at most 3 in the variants tested. CARB's incident tables list 72 operator-confirmed, mitigable leaks (Type A) in 2021 and 2023. Of 63 repairs dated on or after CARB's notice, only 26 came before the campaign's last flight day. Two more predate the notice.

**Satellite events.** CARB's public [satellite dashboard](REFLIGHT.md#what-carbs-satellite-records-show) lists 55 oil and gas plume events from 42 sources between May 2025 and November 2026. Operators reported 24 repairs, and in 17 other resolved events reported no leak above the threshold, permitted venting or temporary activity. Carbon Mapper's public scene catalog supplies the passes: every event falls on a Tanager scene covering its source. After the 22 reported repairs, clear scenes covered those sources 114 times and showed a plume twice. Events without a repair were followed by a plume about as rarely, 1 of 19 against 3 of 24, so the quiet after a repair is mostly the base rate. The one persistent source showed plumes on 9 of 10 clear passes after its first event. One source was reported repaired three times in five weeks, and each of the first two repairs was followed by a plume on the very next pass. In the Permian Basin, where no federal notice was sent, 88% of Tanager sources likewise showed no plume on the next clear pass, as did 86% in five other basins. In the Permian a plume recurred on 35% of next passes that came within a week, against 15–19% after longer gaps. Counting only each source's first detection gives 23% against 11%. New Mexico and Texas sources in the Permian box recur alike. CARB's and Carbon Mapper's avoided-emission figures imply that repaired leaks would otherwise have continued at their detected rates for about 11–38 days.

**Next check.** Find a follow-up record that pairs each flight or satellite pass with confirmed coverage of the source, its earlier repeat rate and its operating state. For satellites, the public pass record now exists, and a basin without notices shows the same next-pass quiet ([`recurrence.py`](recurrence.py)). The missing parts are operating state and equipment-level attribution. California has too few never-notified sources for a within-state comparison: CARB listed 53 of 59 Tanager oil and gas plumes in the San Joaquin box. A sharper test would compare recurrence before and after a notice program starts in one basin, or match operator-reported repair dates to passes. Colorado announced operator notices from Carbon Mapper's data on 8 December 2026, and New Mexico's proposed notice rule went to hearing on 1 December 2026. Passes in 2027 against the [2025–2026 record](REFLIGHT.md#a-basin-without-notices), with Texas as a comparison, would give that test. The Denver–Julesburg box so far has only 12 scored sources. A source with several pre-repair surveys and a dated repair would show how persistent confirmed leaks are. A missing plume row gives no evidence of usable coverage. Avoid identifying new facilities or contacting anyone.

[Back to RGW projects](../GLOBAL.md)
