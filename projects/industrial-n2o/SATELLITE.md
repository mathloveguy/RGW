# Satellite passes at two large Chinese adipic acid sites argue against treatment of most N₂O at those hours, but cannot give a yearly total

25 December 2026, corrected 26 December. AI check of a preprint and public figures, without independent review. Nothing has been sent to anyone.

**The paper's yearly figure is three single passes multiplied by 8,760 hours.** Balasus and Cusworth of Carbon Mapper ([arXiv 2610.07542v1](https://arxiv.org/abs/2610.07542), 6 October 2026, not peer reviewed) report N₂O of "over half a million tonnes per year" (p. 1) from Taiyuan, Dezhou and Chongqing. The text gives "an annualized sum of 0.68 million tonnes per year" (p. 3). That is 185 million tonnes of CO₂e, or 0.32% of world emissions. Chongqing is 72% of it. The paper states no uncertainty for the sum. Its own ranges give 0.50–0.85 million tonnes if the errors are independent, before counting how output varies over the year.

**A second route, using production, gives a lower but still large figure.** Reported output (assumed for Taiyuan), minus the treatment companies describe, leaves 0.31–0.53 million tonnes of N₂O. None is counted at Taiyuan: its [permit](PERMITS.md) names a destruction outlet, whose operation and coverage are unknown, and counting it in full would lower the range by at most 0.04. That is 84–144 million tonnes of CO₂e, or 0.14–0.25% of world emissions. It is not a floor, because more may be destroyed than the public record shows.

**Carbon Mapper's public catalogue answers one doubt in part and sharpens another.** The Chongqing pass reported is the one with least cloud of four public Tanager-1 passes there. That may explain the single date, but not fully: cloud is given for the whole scene, and the catalogue shows a CO₂ plume beside the plant on all four dates, with rates withheld for three. We do not know whether N₂O was retrieved on those three. Wind models disagree about that hour by a factor of nearly four, and in direction. That spread is not an error range, but it is wider than the one the paper gives (35.9–75.0): 27–103 tonnes an hour at the three 10 m winds, assuming the rate is proportional to the wind.

**A second group reports plumes at Dezhou on six passes (added 25 December 2026; abstract only).** A [preprint](https://doi.org/10.2139/ssrn.7605304) by Huang and six others, posted on SSRN about 13 October 2026, analysed 60 cloud-free EMIT and EnMAP scenes in China, the United States and Uzbekistan. Its abstract reports plumes from five industrial sites, four with rates of 3.73–17.48 tonnes an hour, and "persistent N₂O emissions across six satellite overpasses spanning nearly 14 months" at "a facility in Dezhou, China", with a mean of 13.6 tonnes an hour and uncertainties of 14–23%. The abstract names no plant or date. The mean lies inside the 12–16 tonnes an hour that the Dezhou plant could form (table below), and below the first preprint's 19.2–19.6. We could not open the paper, so we do not know its winds, its dates or whether Chongqing is among the five.

## What the paper reports

| Site | Date | Instrument | N₂O, tonnes an hour (95% range) | Page |
|---|---|---|---:|---|
| Taiyuan | 26 July 2026 | Tanager-1 | 2.15 (1.06–3.22) | 3 |
| Dezhou | 9 August 2026 | Tanager-1 | 19.6 (17.7–21.2) | 3 |
| Chongqing | 1 September 2026 | Tanager-1 | 55.6 (35.9–75.0) | 3 |
| Chongqing | 28 April 2024 | EMIT | 59.9 (54.7–66.3) | 4 |
| Taiyuan | Average of 9 days, March 2025–June 2026 | EMIT | 1.93, no range | 3, S3 |
| Dezhou | Average of 4 days, June 2025–May 2026 | EMIT | 19.2, no range | 3, S3 |
| Pingdingshan, two sources | 4 passes, 2025–2026 | Tanager-1 | Seen or not seen, no rate | 4, S5 |

All 27 records, with coordinates and each EMIT date, are in [satellite_passes.csv](satellite_passes.csv).

**On treatment the paper says little.** For Dezhou and Chongqing the rates "imply that emissions abatement is limited considering their expected adipic acid production rates" (p. 3). It gives no production figures and draws no conclusion for Taiyuan. At Pingdingshan, changing detections "could represent changing production or implementation of emission abatement technology" (p. 4), so that site is left out of the total.

## Limits of the method

- **Retrieval.** A matched filter on light at 2,050–2,350 nm, followed by plume mass × wind speed ÷ plume length. The method was tested blind for methane. The authors "anticipate" that it carries over to N₂O (p. 2). They report no N₂O release test and no N₂O detection limit.
- **Ranges.** They cover image noise and the spread of the ERA5 wind ensemble only, not errors in the method.
- **Sampling.** EMIT scenes were chosen as cloud-free. Both instruments need sunlight. The paper discusses neither bias, nor how many passes were searched or plume-free at the three sites. The public catalogue [gives part of the answer](#what-the-public-catalogue-adds).
- **The EMIT averages are weak support.** Their plume mask starts from the brightest 5% of each averaged picture (p. S2), so it would return some rate even without a plume. No range is given.
- **Wind at Chongqing. We think this is the weakest point.** The ERA5 arrows roughly match the plumes at Dezhou (within 10°) and Taiyuan (within 20°). At Chongqing they differ by 40–50° for Tanager-1 and about 90° for EMIT. The paper does not mention this. Both plumes head southwest although the two arrows differ, so local terrain may be steering the air; we have not checked a terrain map. Light, meandering wind is another explanation. Other weather models [disagree with ERA5](#what-the-public-catalogue-adds) there. The wind speed may be wrong too, but this does not show that it is, or in which direction. The rate scales with speed, and both Chongqing rates could share the error.

**The arithmetic roughly holds up.** We turned the published pictures back into gas columns and repeated the calculation. This gave 1.9–2.7 tonnes an hour for Taiyuan and 17–19 for Dezhou. Chongqing came to 39–49 for Tanager-1 and 56–59 for EMIT. Both are probably low, because the brightest areas exceed the colour scale. This does not test the retrieval or the wind.

## Could the plants make this much?

The paper names cities, not companies. The match of each site to a company's capacity is ours: Chongqing Huafeng Chemical (重庆华峰化工有限公司; Huafon and Huafeng are both 华峰), Hualu Hengsheng in Dezhou (山东华鲁恒升化工股份有限公司) and, in Taiyuan, 阳煤集团太原化工新材料有限公司.

| Site | Output basis, tonnes of acid a year | N₂O formed if none is treated, tonnes an hour | Paper's central rate |
|---|---|---:|---:|
| Chongqing | 1.355 million capacity, 100.8% used in 2025 | 34–47 | 55.6 |
| Dezhou | 526,600 capacity, 89.96% used in 2025 | 12–16 | 19.6 |
| Taiyuan | 140,000 capacity, use unknown (50–100% assumed) | 1.8–4.8 | 2.15 |

Formation is taken as 220–300 kg per tonne of acid. On the EMIT date in 2024 Chongqing could form 32–44 tonnes an hour (1.287 million tonnes made that year), against the paper's 59.9. **The two large central rates are above the average the plants should form with no treatment.** At Dezhou even the low end is above it, though within the 18.0 for full capacity. At Chongqing the Tanager-1 range (35.9–75.0) includes most of what the plant could form, so that pass is consistent with no treatment; the EMIT range (54.7–66.3) is above everything the plant could form. Hourly output can exceed the yearly average, but high measurements or unusually busy days may explain part of the gap. Taiyuan fits partial treatment or reduced output.

**The plants' permit reports give a partial view of the same months.** At Chongqing in September 2026 one N₂O outlet reported NOx (0.12 t), one reported none detected, and a third, whose service we infer, was marked not running ([details](TREATMENT.md)). At Taiyuan the N₂O treatment outlet reported a little NOx in July 2026 (0.004 t). At Dezhou all three oxidation outlets, for which the permit names no N₂O treatment, reported NOx in August 2026. Two incinerators of a sister company that may burn some of the Chongqing gas also reported NOx in September. NOx shows neither how much N₂O was destroyed nor what happened in the hour of the pass ([data](permits_quarterly.csv)).

**The paper's central yearly total is about a tenth above the most the three plants could form.** At full capacity all year, on our match of sites to companies and at 300 kg a tonne, they would form at most 0.61 million tonnes of N₂O, against its 0.68. The gap is within the range of its rates (0.50–0.85). All of China's 2025 output, 2.57 million tonnes, would form 0.57–0.77 million tonnes, and plants elsewhere [make acid too](CHINA_ADIPIC.md).

| Yearly scenario, three sites | N₂O, thousand tonnes | Mt CO₂e at 265 (AR5) | Mt CO₂e at 273 (AR6) | Share of world |
|---|---:|---:|---:|---:|
| A. Measured rate all year | 479–871 | 127–231 | 131–238 | 0.22–0.41% |
| B. Central rate for 64–100% of hours | 434–678 | 115–180 | 118–185 | 0.20–0.32% |
| C. All N₂O formed, none treated | 420–594 | 111–157 | 115–162 | 0.20–0.28% |
| D. C minus stated treatment | 307–527 | 81–140 | 84–144 | 0.14–0.25% |

Shares use 273 and 58.4 (±5.5) billion tonnes of CO₂e for 2025, including land-use CO₂, from the UNEP [Emissions Gap Report 2026](https://pure.iiasa.ac.at/id/eprint/22017/1/Emissions-Gap-Report-2026.pdf) (read only in search results). A adds up all the low ends and all the high ends. B and C also run from low to high; D subtracts 92,400 tonnes at Chongqing if each of the two sets treats [180,000 tonnes of acid](HUAFENG.md), and 20,530 [at Dezhou](DEZHOU.md). If the two sets share one 180,000-tonne plant, it is 46,200. D's low end takes the 92,400 and its high end the 46,200. Chongqing alone then keeps 57–87 (two sets) or 69–99 (one) million tonnes of CO₂e at 273, or 55–84 and 67–96 at 265; the ranges quoted elsewhere in this folder, 55–87 and 67–99, take 265 at the low end and 273 at the high end. **A few passes cannot give a yearly total.** Scenario D is the safer basis for argument, because it does not rest on the satellite. Its main weakness is unverified company figures.

**The parent company's first set of totals would fit little treatment; its later figure would not.** Huafon Group gave its direct emissions as 66.7, 80.4 and 88.4 million tonnes of CO₂e for 2021–2023, then 4.0 million for 2023 in its next report, without explaining the change. The 84.5 million gap is close to the plant's untreated N₂O counted the city's way (83.1 million). That match is [our inference](HUAFENG.md), not evidence of misreporting.

## What more passes could show

| N₂O left, tonnes an hour | Chongqing | Dezhou | Taiyuan |
|---|---:|---:|---:|
| Nothing treated | 34–47 | 12–16 | 1.8–4.8 |
| 90% treated | 3.4–4.7 | 1.2–1.6 | 0.2–0.5 |
| Possible limit of 5 kg per tonne | 0.78 | 0.27 | 0.04–0.08 |
| 99% treated | 0.34–0.47 | 0.12–0.16 | 0.02–0.05 |

The lowest rate the paper reports is about 2 tonnes an hour. From the noise in its pictures, we put the smallest rate this method can measure at roughly 1–4 tonnes an hour, depending on wind. A plume can be visible below that.

- **Can show:** that a large plant has gone from venting nearly everything to treating nearly everything. At Chongqing that is a fall from about 40 to under 1. One clear pass in steady wind should usually show it for that hour. On an otherwise fully treated plant, one unit switched off would add about 5 tonnes an hour, just above our rough floor of 1–4, so it may show.
- **Cannot show:** 90% against 99% treatment at Dezhou or Taiyuan, or compliance with a 5 kg limit anywhere (a level discussed in [our routes note](ROUTES.md), not a rule in force that we know of). For a 5 kg limit, detection must reach well below 0.8, 0.3 and 0.05 tonnes an hour at the three sites.
- **Cannot show a yearly average without many passes.** If ten random clear passes were all low, venting could still fill 26% of the time (95% confidence). Bringing that to 5% takes 59 passes. This assumes independent passes that never miss venting and can fall at any hour; a Bayesian reading gives 17–24% for ten. Passes are daytime only, and if each misses venting three times in ten, 5% takes 85. The paper found one usable EMIT scene at Chongqing.
- **A missing plume is not proof of treatment.** The plant may be idle. Output on the day is needed too.

So passes can **test a claim of full treatment at a large plant**. Continuous stack monitors must prove compliance. Every pass, including those with no plume, should be published beside daily output and monitor data.

## What the public catalogue adds

[Carbon Mapper's catalogue](https://api.carbonmapper.org/api/v1/docs) lists no N₂O, only methane and CO₂, but it lists scenes and winds. We read it on 25 December 2026, 10:48–10:51 UTC ([records](catalogue_plumes.csv)).

| Source | Public Tanager-1 passes (scene cloud) | In the paper | Public EMIT passes |
|---|---|---|---:|
| Chongqing | 4: 11 Aug (100%), 25 Aug (75%), **1 Sep (25%)**, 8 Sep 2026 (50%) | 1 Sep | 1 |
| Dezhou | 1: 9 Aug 2026 (0%) | Same | 2 |
| Taiyuan | 4: 15 Dec 2025 (25%), 17 Jan (25%), 11 May (50%), 26 Jul 2026 (25%) | 26 Jul | 5 |
| Pingdingshan, north / south | 9 / 8, July 2025 to November 2026 | 4 dates | 4 / 3 |

**These counts are minimums.** Cloudy passes without a plume seem to be left out, and EMIT is incomplete. The paper does not say how it chose Tanager-1 passes or claim to have used them all. It reports non-detections only at Pingdingshan, and does not mention Taiyuan's three other passes. Those three were taken in the instrument's standard mode, and the reported one in its maximum-sensitivity mode ([catalogue rows](catalogue_plumes.csv)); for a source this small, that may be the reason, although the paper reports plumes from three standard-mode passes at Pingdingshan, without rates.

**NASA's index lists more EMIT scenes than the paper names.** The [public index](https://cmr.earthdata.nasa.gov/search/granules.json?short_name=EMITL1BRAD&version=001&point=116.227,37.47) of EMIT radiance files needs no login. We read it on 25 December 2026 ([list](emit_scenes.csv)). Cloud figures are for the whole scene, not the plant. The two indexes disagree: the Chongqing scene of 28 April 2024 is 78% cloud here and 25% in Carbon Mapper's catalogue, whose values come in steps of 25. Neither describes the sky over the plant. The 50% line in the table is ours; the paper used scenes above it (60% and 51% at Taiyuan, 78% at Chongqing), so it did not apply a 50% limit to this figure.

| Site | EMIT scenes (dates) | Dates with at most 50% cloud | Dates the paper names | Low-cloud dates it does not name |
|---|---:|---:|---:|---|
| Chongqing | 3 (3) | 0 | 1: 28 April 2024 (78% cloud) | None. The other two are 19 February 2024 (88%) and 23 July 2024 (58%) |
| Dezhou | 13 (12) | 8 | 4, all June 2025 to May 2026 | 10 June 2024 (45%), **11 June 2024 (5%)**, 24 May 2025 (50%), 24 May 2026 (49%) |
| Taiyuan | 24 (22) | 10 | 9, all March 2025 to June 2026 | 30 January 2024 (43%), **25 June 2024 (18%)**, **2 April 2026 (10%)** |
| Pingdingshan, north / south | 22 (17) / 18 (17) | 8 / 6 | None by date | – |

- **The paper's EMIT averages start in 2025, although clear scenes exist from 2024.** It does not say whether those scenes showed no plume or were not examined. If clear scenes without a plume were left out, an average of detections overstates the yearly rate. If they showed plumes, the record is a year longer than reported. Or the authors may simply have limited the period or screened scenes more strictly.
- **At Chongqing EMIT cannot give a time series.** There are three scenes, all in 2024 and all more than half cloudy in NASA's index.

**The catalogue wind is a different product, apparently raised for height.** We reproduced it to four figures: the ECMWF 9 km model at 10 m, averaged over three hours, times 1.8617 for CO₂ from power or industrial combustion. The paper's winds match ERA5 at 10 m. So the 3.4-fold gap at Chongqing (6.08 against 1.77 m/s) is 1.86 for that factor and 1.85 for the model.

| Pass | Paper | ERA5, 10 / 100 m | ECMWF 9 km, 10 / 100 m | NOAA GFS, 10 / 100 m | N₂O rate at the 10 m winds, t/h | Can form, t/h |
|---|---:|---:|---:|---:|---:|---:|
| Chongqing, 1 Sep 2026 | 1.77 | 1.79 / 2.34, from 81° | 3.27 / 4.31, from 305° | 0.86 / 1.04, from 153° | 27–103 | 34–47 |
| Chongqing, EMIT, 28 Apr 2024 | 2.06 | 2.08 / 2.76, from 130° | 0.70 / 0.70, from 279° | 1.56 / 2.14, from 151° | 20–60 | 32–44 |
| Dezhou, 9 Aug 2026 | 4.08 | 4.06 / 5.26, from 50° | 4.40 / 5.80, from 47° | 5.81 / 7.16, from 56° | 20–28 | 12–16 |
| Taiyuan, 26 Jul 2026 | 1.38 | 1.36 / 1.66, from 103° | 1.94 / 2.38, from 90° | 3.39 / 3.96, from 60° | 2.1–5.3 | 1.8–4.8 |

- **At Dezhou the wind direction holds up; the rate may be high.** The models agree on direction, and its CO₂ plumes point within 20° of the wind. But the rate is 1.2–1.6 times what the plant should form on average, and most other winds would raise it further. The second preprint's mean (13.6) is lower, but it covers other passes at a facility it does not name. Our strip check (15) is lower too, but that check seems to read low: repeating the paper's whole-plume calculation gave 17–19.
- **At Chongqing no model fits.** On 1 September the CO₂ plume points east-northeast and the N₂O plume southwest. On all four dates the CO₂ plume is 51–128° off the catalogue wind. Terrain or near-calm air could explain this.
- **The CO₂ favors a slower wind than 6.08 m/s.** That plume starts about 0.2 km from Huafon's coal-fired heat and power plant ([location](https://www.gem.wiki/Baitao_cogen_power_station), search results only). Its boilers (search results only) would emit about 470 tonnes of CO₂ an hour at full load. The catalogue gives 975 ± 174; that becomes 524 at 3.27 m/s and 284 at 1.77. This is weak evidence: the boiler list may be out of date, and air pooling near the source inflates both gases.
- **Farther downwind the N₂O flow is about half as large.** In the paper's picture, our strips 0.5–3.5 km downwind carry about 30 tonnes an hour at its wind, below what the plant can form. Gas too dilute to detect farther out could also lower the strips, without a lower source rate. The check reads low elsewhere (Dezhou 15, Taiyuan 1.7), and gives 46–112 for the EMIT picture.
- **Release height is not known.** An older notice gives 70 m for the plant's nitric acid absorber stacks (search results only). Whether the N₂O leaves there is unclear. The plant's N₂O treatment outlets appear to be 22–25 m high, inferred from their NOx limits using a standard's table recalled from memory ([note](TREATMENT.md)); untreated gas may leave elsewhere. A wind near 100 m would raise the rates.

**Strongest counter-argument:** the paper used a standard, documented wind. The spread weakens its number more than its conclusion. At its central rate, only the slowest wind (27 tonnes an hour) leaves room for sizeable treatment on 1 September. But the low end of the paper's own range (35.9) and our strip check (about 30, from a check that seems to read low) would allow up to about a quarter and just over a third of the gas to be treated, if formation is at the top of our range. The April 2024 range (54.7–66.3) leaves no room for treatment at the paper's wind, but the slowest wind (20) would allow about 37–54%. So the passes argue against treatment of most of the gas, without excluding it at the slowest wind, and the September pass does not exclude the partial treatment the company describes.

**What a specialist would ask next, which we cannot check** (the physics is from an AI's background knowledge, not from the paper; the winds and plume directions are from this page). Many methods of this kind use an effective wind fitted to simulations. The paper, as we read it, uses the 10 m wind directly, so its rate scales with that wind for a fixed plume outline; with an effective wind it need not. In near-calm air (the 10 m winds in the table above are 0.9–3.3 m/s on 1 September 2026 and 0.7–2.1 m/s on 28 April 2024, depending on the model) gas pools and the steady-plume assumption fails, and a rate can then be wrong in either direction. N₂O is retrieved in a band where CO₂, methane and water also absorb, and a large CO₂ source sits beside the plant; at Chongqing the two plumes point in roughly opposite directions (about 145–155° apart), which argues against simple crosstalk.

**The radiance needed to repeat the measurement is not openly available for these sites.** Planet's open Tanager-1 radiance files (153 scenes from September 2024 to October 2025, footprints read from the file headers on 25 December 2026) include none in China and none over 14 adipic acid sites we tested worldwide. A second open batch of 52 scenes from February to June 2025 has no footprints in its file names and was not tested. EMIT radiance is public but needs a free NASA login, which this session does not have. An independent retrieval from EMIT is therefore possible for someone with that login.

### What only the authors can answer

1. Was N₂O retrieved on 11 and 25 August and 8 September 2026 at Chongqing, and on 15 December 2025, 17 January and 11 May 2026 at Taiyuan? What was seen?
2. How were Tanager-1 and EMIT scenes chosen, and how many over the three sites were judged unusable or free of N₂O? In particular, what do the EMIT scenes of 11 June 2024 at Dezhou and of 25 June 2024 and 2 April 2026 at Taiyuan show?
3. Why use ERA5 at 10 m for N₂O, when the catalogue uses the ECMWF 9 km model, raised for height, for CO₂ in the same scene? What rate does that model give?
4. What release height was assumed, and does the stated range allow for disagreement between wind models?
5. Do you have a view on why the CO₂ and N₂O plumes at Chongqing point in different directions on 1 September?
6. Could the N₂O maps and plume masks be shared, so that flow farther downwind can be checked?

## How it was checked

- **Read in full:** the 14-page PDF with its supporting information, tables and figures. arXiv listed only version 1 on 25 December 2026.
- **Rechecked:** a second AI session reread the paper, recomputed the tables and measured the plume directions from the pictures; it changed the title, the wind angles, the reading of the capacity check, the limits on the EMIT averages and pass statistics, and the sources for the world total, and found no wrong rate or date. Chongqing's 100.76% use in 2025 was read in the [annual report](https://static.cninfo.com.cn/finalpage/2026-03-28/1225042070.PDF), p. 12. China's 2.57 million tonnes is on p. 16.
- **Abstract only:** the second preprint, read in its Crossref record on 25 December 2026; the paper's host was out of reach.
- **Read only in search results:** UNEP's total; another [figure for China's output, about 2.7 million](https://english.news.cn/20261224/dbc29d00299445d2a7ff598a27651bc4/c.html), which would form 0.59–0.81; the 64% use of national capacity in 2023, and Taiyuan's [140,000 tonnes](https://finance.sina.com.cn/money/future/nyzx/2023-07-27/doc-imzeaywy6429557.shtml). We matched that plant to the Taiyuan site by its district and product. The paper does not name it.
- **Taken from other notes here:** Dezhou output, stated treatment and the 220 kg factor. The 300 kg factor is the IPCC default the paper cites.
- **Catalogue, scenes and images:** read through the public interface without a token; every scene footprint was checked to contain the source. Scenes appear about 30 days late. Among 1,093 Tanager-1 scenes over eastern China, none without a plume had more than 25% cloud. None of the paper's four Dezhou EMIT dates is listed. At Pingdingshan the paper also leaves out 2, 16 and 23 August 2026. Plume directions come from the plume image files. The 1.8617 factor also fits 6,309 of 7,076 satellite CO₂ plumes tagged as power or industrial combustion in the whole catalogue. Most others tagged differently have no factor. We found no public description of it. The interface's field notes describe the three-hour average; [Carbon Mapper's paper](https://amt.copernicus.org/articles/18/6933/2025/) names the 9 km model, and [a related study](https://doi.org/10.1029/2024JD042755) raises 10 m wind to stack height (both papers read only in search results).
- **EMIT scene list:** [`emit_scenes.py`](emit_scenes.py) reads NASA's index. It was added by the session's lead on 25 December 2026 and has had no second check. All 14 single EMIT dates that the paper names are in the index.
- **Winds:** ERA5 from [Google's public copy](https://storage.googleapis.com/gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3/.zattrs), nearest cell and hour; the ECMWF 9 km model from [Open-Meteo's public store](https://openmeteo.s3.amazonaws.com/), nearest cell, three-hour mean speed; GFS from [NOAA](https://noaa-gfs-bdp-pds.s3.amazonaws.com/), nearest cell, forecast from 00 UTC. ERA5 and the 9 km model both come from ECMWF, so they are not fully independent. Directions are for 10 m at the nearest hour.
- **Boilers, stacks and the power plant's location:** read only in search results of [Fuling district](http://www.fl.gov.cn/bm/sthjj/zwgk_46444/fdzdgknr_46446/zdhjyxpj/jsxmhpspqk/202311/W020231116531757539132.pdf) and [Huafon notices](https://www.cqqjsc.com/blog/archives/14151). Boiler CO₂ is our estimate: 1,760 tonnes of steam an hour at 0.27 tonnes each. The plant's own [2022 total](HUAFENG.md) averages 277 tonnes of CO₂e an hour. At Dezhou one CO₂ plume starts near a 2,500–2,700 MW Huaneng power station, so its rate is possible at any of these winds and tests nothing.
- **A cold read on 26 December.** An AI in the role of a co-author of the plume paper found both scripts right and six statements wrong or overstated, corrected after the lead checked each against the folder's data files: the page said only the slowest wind left room for sizeable treatment, when the paper's own low end for September 2026 allows up to a quarter; it called the yearly total too high when the gap is inside the paper's range; its cloud argument ignored CO₂ plumes published for all four Chongqing dates; "Dezhou holds up" was true of wind direction only; same-month permit records went unmentioned; and one range mixed two warming values. Taiyuan's instrument mode and the two indexes' cloud figures were added. The preprint itself was not re-read today. A second check of these corrections found one wrong figure and several arguments that had lost a caveat, now corrected, among them: the winds quoted for near-calm air; the "quarter", which belongs to the September pass only (the April range allows none at the paper's wind and 37–54% at the slowest); standard-mode detections at Pingdingshan; and our strip check, used both as evidence and as a check that reads low.
- **Calculated:** [`satellite.py`](satellite.py). Wind and plume angles were read off the figures, to about 10°. The noise is our reading of the pictures, which cut off negative values.
- **Unknown:** output on the days of the passes, how much gas was treated then, the release height, and the authors' plume masks and any passes not in the public catalogue.

```bash
python3 -I satellite.py                      # tables, scenarios and catalogue checks
python3 -I emit_scenes.py                    # EMIT scenes per site; add --fetch to query NASA again
pdfimages -png 2610.07542v1.pdf IMAGE_DIR/x  # then: python3 -I satellite.py IMAGE_DIR
```
