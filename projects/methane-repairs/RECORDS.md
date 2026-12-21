# What do public facility and operating-state records explain about satellite methane persistence and multi-sector triage?

**Public facility and operating-state records explain large persistence differences within and across sectors, overturn naive assumptions about U.S. landfill and coal super-emitters, and show that Coal (`1B1a`) and Landfills (`6A`) carry ~58–67% of recurring multi-pass super-emitter methane flux.**

Cross-matching Carbon Mapper's public Tanager satellite catalog (`19,918` global CH₄ plumes, `4,271` U.S., `2024-09-19` to `2026-11-16`, zero duplicate `plume_id`s) against federal and state public registries (EPA GHGRP RY2023, EPA LMOP Sept 2024, EPA CMOP 2023, MSHA live coal mines + 2024–2026 quarterly production, EPA ECHO Clean Air Act O&G permits across 7 basins, NACEI/HIFLD midstream infrastructure, and NM EMNRD OCD incident mirror gaseous releases) yields two decisive results verified by [`records.py`](records.py):

1. **Question A — Operating-state and facility records clarify persistence and nondetection strength across all three sectors:**
   - **Underground Coal Mining (`1B1a`):** Expanding exact-STAC polygon scoring nationwide (`n = 61` scored 150 m vents across 6 states through `2026-11-11`, triple the `n = 19` in [`triage.py`](triage.py)) gives **67.2%** (`41/61`) next-clear-pass and **69.1%** (`67/97`) all-later-clear-pass recurrence. Within 15 km (the physical footprint of underground longwall bleeder shafts relative to portal coordinates; naive `≤1 km` matching misses `89–94%` of vents), **96.8%** (`120/124`, vs `21.6%` 50 km shifted control) match **31 active MSHA underground mines**, **99.2%** (`123/124`) sit within 15 km of an MSHA Section 103(i) gassy mine, and **92.7%** (`115/124`, vs `18.3%` control) match **26 EPA GHGRP Subpart FF mines** (with `0` surface-only mines at `≤15 km`). The lone lower-persistence state at 150 m (`Virginia`, `5/14 = 35.7%`) reflects a **656-day (21.6-month) median clear-pass gap** (range `407–762 d`, up to `25.0 months` from `2024-10-08` to `2026-11-09`) during which longwall bleeder shafts advance; at the **unique GHGRP Subpart FF mine level**, recurrence is **88.2–100.0%** on the next clear pass (`15/17` portal coverage, `17/19` any-vent coverage, `17/17` vent-centroid) and **100.0%** (`17/17` to `19/19`) on any later clear pass. A clear satellite nondetection is therefore moderate-to-strong evidence (`BF ≤ 3.0–9.5×`) only when the *entire* active shaft footprint of the mine is checked.
   - **Landfills / Solid Waste (`6A`):** Nationwide exact-STAC scoring covers all `1,220` U.S. landfill plumes through `2026-11-11` (`707` 150 m hotspots, `100%` covered on `d0`; `n = 321` scored). Within `2 km` (typical MSW landfill extent), **95.8%** (`677/707`, vs `2.1%` 5.5 km shifted control) match **252 unique EPA LMOP landfills**. Relative to the `2,323`-landfill LMOP universe, super-emitting landfills are overwhelmingly **Open** (`97.2%` vs `54.2%`, $p = 1.0\times 10^{-59}$), **large** (median waste-in-place `14.29M` vs `3.04M` tons), **GHGRP-linked** (`96.4%` vs `57.3%`, $p = 7.1\times 10^{-51}$), and **already equipped with active LFG collection** (`89.7%` vs `52.3%`, $p = 7.1\times 10^{-41}$). Within scored landfills, having an LFG system (`21.9%` vs `21.4%`), an operational LFG energy project (`23.3%`), or `≥75%` GHGRP reported collection efficiency (`20.5%` vs `22.1%`) does **not** reduce 150 m hotspot recurrence. Crucially, because working-face/cell plumes migrate 300–1,500 m between passes, **150 m clustering understates landfill persistence 3.5×**: next-clear-pass recurrence jumps from **22.1%** (`71/321`, `BF ≤ 1.28×`) at 150 m to **78.5%** (`84/107`, `BF ≤ 4.65×`; **79.6%** on Open landfills; **77.6%** across all `277` later clear passes) at the **unique LMOP facility level** — whereas expanding Permian Oil & Gas from 150 m to 2,000 m raises next-pass recurrence only from `11.6%` to `18.2%`. A 150 m nondetection on an open landfill is therefore weak; only a whole-facility clear pass reaches `BF ≤ 4.6–4.9×`.
   - **Oil & Gas (`1B2`, `n = 922` exact 7 U.S. basins):** Three independent public registries confirm that fixed midstream infrastructure recurs **~2.2–2.6× more often** than upstream wellpads/separators:
     1. **EPA GHGRP RY2023 Direct Point O&G** (`W-PROC`, `W-NGTC`, `W-UNSTG/LNG`, `Y`; `0.0%` 5 km shifted control at `250–500 m`): **30.0%** (`6/20`, $p = 0.0250$) at `≤250 m`, **26.0%** (`13/50`, $p = 0.0054$) at `≤500 m`, and **24.3%** (`18/74`, $p = 0.0022$) at `≤1,000 m` vs `11.0–11.6%` non-GHGRP upstream, driven primarily by **`W-PROC` gas processing plants** (`26.2–33.3%` next pass; `22.4–23.2%` all later passes).
     2. **EPA ECHO Clean Air Act (`33,250` O&G facilities across all 7 basins)**: at `≤250 m` (`11.5%` observed vs `1.4%` shifted control), midstream `Gas Processing + Compressor/Gathering` recur on **36.1%** (`22/61`) of any later clear pass (`18.0%` next pass) vs **0.0%** (`0/19`) for permitted `Wellpad / Tank Battery` ($p = 0.0010$ any later; $p = 0.0225$ at `≤500 m`).
     3. **NM EMNRD OCD incident mirror (`n = 181` NM Permian sources with `d0 ≤ 2026-06-29`)**: using static 2024–2026 facility `Spill_Source` attribution, `Midstream` (`Gas Plant / Compressor / Pipeline / Valve`) recurs at **16.3%** (`≤250 m`, $p = 0.0382$) and **21.1%** (`≤500 m`, $p = 0.0140$) vs `Upstream` (`Producing Well / Separator / Flow Line`) at **0.0%** (`0/27`) and **2.8%** (`1/36`) (restricting to incident dates `≤ d0`, including the day of detection, preserves the ~2–3× ratio — `13.3%` vs `4.8%` at `≤250 m`, `20.9%` vs `9.4%` at `≤500 m` — but loses significance due to smaller `n`, $p = 0.22$–$0.39$). Moreover, **13.3–18.2%** of NM Permian detections coincide within `±3 days` with a nearby release record (**11–24×** above 3 km shifted controls, `0.6–1.7%`), a spatial association that also reflects facility siting (`64,810/65,901 = 98.3%` of records have incident type Flare; next-pass recurrence with vs without a `±3 d` record at `≤250 m`, `1/24 = 4.2%` vs `23/157 = 14.6%`, is underpowered at $p = 0.21$). Even at the highest-recurrence O&G subtype (`W-PROC`), one clear nondetection yields only `BF ≤ 1.35–1.50×`, and at upstream wellpads `BF ≤ 1.12×`.

2. **Question B — Coal and Landfills dominate recurring multi-pass flux, are overwhelmingly already in GHGRP yet lack VAM or full-cover capture, and beat single-pass O&G triage by ~10–14× causally:**
   - **Recurring flux share (consistent across all three scales on an apples-to-apples emission basis):** On **pooled exact-STAC pass-normalized continuing flux** (`n = 1,304`, putting all three sectors on the identical `plume-csv` `emission_auto` field), **Coal (`66.49 t/h`, 37.3%) + Landfills (`51.87 t/h`, 29.1%) = 66.4%** (`118.36 / 178.19 t/h`) zero-filled — and **66.7%** (`133.78 / 200.67 t/h`) with sector-median imputation — vs **Oil & Gas (`59.83 t/h`, 33.6% zero-fill; `66.89 t/h`, 33.3% imputed; reference STAC `cm:emission` = `67.75 t/h`)**. Just `61` U.S. coal vents exceed the pass-normalized continuing flux of all `922` 7-basin O&G sources. Even strictly inside the 7 O&G-centric basins on identical STAC scenes (`cm:emission`), `19` Appalachian coal vents carry `33.4%` (`36.70 t/h`, `1,932 kg/h` per vent = `26×` O&G's `73.5 kg/h`). Across the **full U.S. Tanager catalog** (`4,271` plumes), **Coal (29.7%) + Landfills (28.6%) = 58.3%** of recurring post-`d0` flux (`57.7–59.3%` across 50–300 m radii and missing-emission imputation) vs **39.2%** for O&G; across the **global catalog** (`19,918` plumes), **Coal (32.3%) + Landfills (25.0%) = 57.3%** (`53.9–59.5%` across sensitivities) vs **41.6%** for O&G.
   - **Regulatory coverage, capture gaps, and GHGRP calibration:** Among top persistent sources (`≥3` detection days), **95.2%** (`60/63`, `≤15 km`; `74.6%` `≤10 km`) of U.S. coal vents already report to EPA GHGRP Subpart FF, yet only **1 of 28** active U.S. coal mines in EPA CMOP operates VAM oxidation (`2/63 = 3.2%` of persistent vents within 15 km; `54.0%` have borehole drained-gas recovery). Among top persistent U.S. landfill hotspots (`n = 108`), **97.2%** (`105/108`) report to EPA GHGRP (spatial `≤2 km` or LMOP `GHGRP ID`), yet **93.3%** (`97/104` LMOP-matched) **already have an LFG collection system** (only `6.7%` lack one). Decoding GHGRP RY2023 CO₂e at verified AR4 GWP₁₀₀ = `25`, facility-level satellite pass-normalized CH₄ recovers **0.73–0.89×** of GHGRP RY2023 reported CH₄ across Subpart FF coal mines (`0.89×` vent-centroid `n=17`, `0.76×` portal `n=17`, `0.73×` any-vent `n=19`; medians `0.99–1.03×`; imputed `0.76–0.94×` — an independent physical cross-check) and **1.28×** across `88` Subpart HH/TT landfills (`611.2k` vs `476.4k t CH₄/yr`; **1.15×** using only max-single-plume/day; **1.57×** sum / **1.29×** max-single when imputing the `27/181 = 14.9%` blank hit-days; `43/88` exceed `1×` and `29/88` exceed `2×`), even before diffuse cover emissions below POD50.
   - **Strictly causal (zero-lookahead) triage yield (apples-to-apples CSV `emission_auto`):** Evaluated strictly on the next clear pass after a real-time dispatch decision, a 1st-detection notice on a **U.S. Coal vent** yields **`1,082 kg/h`** zero-fill / **`1,167 kg/h`** imputed (**14.4× / 14.1×** single-pass O&G's `74.9 / 82.6 kg/h`), an **Open LMOP Landfill (facility-level)** yields **`783 / 853 kg/h`** (**10.5× / 10.3×**), a **GHGRP `W-PROC` gas plant** yields **`177 / 189 kg/h`** (**2.4× / 2.3×**), and a **2nd-detection-confirmed O&G repeater** yields **`153 / 175 kg/h`** (**2.0× / 2.1×**), whereas single-pass `≥1,000 kg/h` O&G yields only **`126 / 129 kg/h`** (**1.7× / 1.6×**). In hindsight across the `n = 1,304` exact-STAC pool (`178.19 t/h` CSV basis), the top 100 persistent sources (`34` Coal, `32` Landfills, `34` O&G) carry **77.9%** (`138.84 t/h`, `21.4×` average single-pass O&G) of all continuing flux.

AI-authored analysis of public satellite and U.S. regulatory datasets accessed 17 December 2026 (7-basin STAC cache from 15 December 2026). Not independently peer-reviewed. All quantities reflect catalog/registry matches and modeled flux rates; no verified repairs, regulatory adoption, or avoided methane emissions are inferred. Checker: [`records.py`](records.py).

---

## 1. Data sources, integrity checks, and methodological controls

| Dataset | Source & vintage (accessed 2026-12-17) | Records / unique IDs | Coordinate / GWP / audit check |
|---|---|---:|---|
| Carbon Mapper 7-basin STAC (`l2b` scenes + `l4a` plumes, `v3..v3g`) | [Carbon Mapper STAC API](https://api.carbonmapper.org/api/v1/stac/) (cached 2026-12-15; window `≤2026-11-11`) | `922` scored `1B2` (`700` Permian, `42` SJV, `180` other) | Exact match to [`REFLIGHT.md`](REFLIGHT.md) and [`triage.py`](triage.py); `2,000/2,000` `1B2` plumes join 1-to-1 by `plume_id` to CSV (`13/111` blank next-pass CSV hits vs `0/111` in STAC `cm:emission`) |
| Carbon Mapper global Tanager CH₄ plume CSV | [`/api/v1/catalog/plume-csv`](https://api.carbonmapper.org/api/v1/catalog/plume-csv?plume_gas=CH4&instrument=tan) (`2024-09-19..2026-11-16`) | `19,918` global (`4,271` U.S.); `0` duplicate `plume_id`s | Missing/zero `emission_auto`: U.S. `1B2` `16.4%`, `1B1a` `16.2%`, `6A` `29.0%` (Global `17.7%`, `20.2%`, `30.4%`) |
| Nationwide U.S. Coal & Landfill STAC scenes (`l2b-ch4-mfa-v3..v3g`) | Carbon Mapper STAC search across extra U.S. coal boxes + `101` U.S. landfill cells (`≤2026-11-11`) | `1,160` unique landfill scenes + `203` raw extra coal scenes | Covers `121/124` U.S. coal `d0`s (`414` plumes `≤2026-11-11`) and `707/707` U.S. landfill `d0`s (`1,220` plumes `≤2026-11-11`) |
| EPA GHGRP RY2023 Direct Point Emitters + Envirofacts FF/HH | [EPA GHGRP Data Sets](https://www.epa.gov/ghgreporting/data-sets) (`ghgp_data_2023.xlsx`), [Envirofacts API](https://data.epa.gov/efservice/) | `6,470` unique point facilities (`0` duplicates); `58` FF (100% w/ MSHA ID), `1,125` HH info, `845` HH GCS | Verified verbatim in workbook XML: **AR4 GWP₁₀₀ = `25`** (used solely to decode GHGRP CO₂e → t CH₄/yr); basin HQ sheets (`W-ONSH`, `W-GB`) excluded from point spatial joins |
| EPA LMOP Database | [EPA LMOP Landfill Technical Data](https://www.epa.gov/lmop/landfill-technical-data) (`2024-09`) | `2,641` unique landfills (`2,323` with coords), `488` operational LFG energy projects | `0` duplicate `Landfill ID`s; `0` Western-Hemisphere sign errors (Guam `+144.7°E` preserved in Eastern Hemisphere) |
| EPA CMOP CMM & VAM Projects | [EPA CMOP ArcGIS FeatureServer](https://services.arcgis.com/cJ9YHowT8TU7DUyn/arcgis/rest/services/Current_Projects_and_Opportunities_Data_QC/FeatureServer/0) (RY2022–2023) | `63` mines (`28` active, `34` abandoned, `1` non-producing) | Only `1` of `28` active U.S. mines operates VAM oxidation |
| MSHA Coal Mines + Quarterly Production | [MSHA Open Data](https://arlweb.msha.gov/OpenGovernmentData/DataSets/Mines.zip) (`Mines.zip`, `MinesProdQuarterly.zip`, live 2026) | `24,050` coal mines with coords (`123` Active UG); `592` producing in 2024–2026 | `0` positive-W sign errors among coal coords; includes Section 103(i) gassy tiers |
| EPA ECHO Clean Air Act O&G + NACEI/HIFLD Midstream | [EPA ECHO Air REST](https://echodata.epa.gov/echo/air_rest_services.get_facilities) (`NAICS 2111/4862/4861/32411`), [NACEI MapServer](https://geoappext.nrcan.gc.ca/arcgis/rest/services/NACEI/energy_infrastructure_of_north_america_en/MapServer), HIFLD/EIA mirrors | `33,250` ECHO Air O&G facilities across all 7 basins; `1,278` NACEI + `478` EIA-757 proc plants; `2,302` comp stations | Deduplicated by `SourceID`; 5 km shifted controls verify spatial specificity |
| NM EMNRD OCD gaseous releases, mixed sources | Public ArcGIS mirror ([FracTracker / EMNRD OCD](https://services.arcgis.com/jDGuO8tYggdCCnUJ/arcgis/rest/services/New_Mexico_Gaseous_Oil_and_Gas_Releases/FeatureServer/0), `2024-08-01..2026-06-29`) | `65,901` releases in NM Permian box (`0` dupes; `64,810 = 98.3%` classified as Flare by `Incident_Type`) | Direct `gis.emnrd.nm.gov` timed out; temporal join strictly cut at `d0 ≤ 2026-06-29` (`n = 181`) |

**Why exact STAC polygons and apples-to-apples emission fields are mandatory:**
1. *Exact STAC polygons vs `/scenes/annotated` bounds:* Carbon Mapper's REST `/scenes/annotated` endpoint returns axis-aligned `bounds` rather than rotated swath polygons, which adds phantom passes outside the diagonal swath and halves apparent 7-basin `1B2` next-pass recurrence (`69/1,135 = 6.1%` vs exact STAC polygons `111/922 = 12.0%`). All pass-level recurrence and null-detect scores therefore use **exact STAC swath polygons** (`l2b-ch4-mfa-v3..v3g`, `cloud < 25%`, identical `≤2026-11-11` window, `d0 ≤ 2026-08-31`).
2. *STAC `cm:emission` vs CSV `emission_auto`:* STAC `l4a` `cm:emission` has `0%` missing values on the 7-basin `1B2` plumes, whereas `/catalog/plume-csv` leaves `emission_auto` blank on `16–30%` of plumes (including `13/111` of 7-basin `1B2` next-pass hits). Cross-sector pooled flux and causal triage tables (§3.1 & §3.3) therefore evaluate **all three sectors strictly on the identical CSV `emission_auto` field** (both zero-fill and sector-median imputed), while listing the `0%`-blank STAC `cm:emission` O&G baseline alongside for continuity with [`triage.py`](triage.py).

---

## 2. Question A: Do public records explain persistence and nondetection strength?

### 2.1 Coal Mining (`1B1a`): Underground longwall footprint & multi-year shaft advance

Across the entire United States through `2026-11-11`, Tanager recorded `414` coal CH₄ plumes clustering into `124` 150 m vents across 8 states (`PA`, `AL`, `WV`, `VA`, `IL`, `IN`, plus 1 each in `CO`, `WA`). Using exact STAC swath polygons (`d0` covered on `121/124`), `n = 61` vents have `d0 ≤ 2026-08-31` and at least one later clear pass:

| Region / aggregation (exact STAC, `≤2026-11-11`) | Scored | Med gap (d) | Med POD50 (kg/h) | Next clear pass | Max 1-pass BF | All later clear passes |
|---|---:|---:|---:|---:|---:|---:|
| **All U.S. Coal vents (150 m)** | **61** | — | — | **41/61 (67.2%)** | **3.05×** | **67/97 (69.1%)** |
| Alabama (Black Warrior) | 21 | 113 | 1,024 | 14/21 (66.7%) | 3.00× | 39/54 (72.2%) |
| Virginia (SW VA) | 14 | **656** | 293 | 5/14 (35.7%) | 1.56× | 5/15 (33.3%) |
| West Virginia | 10 | 268 | 678 | 7/10 (70.0%) | 3.33× | 7/10 (70.0%) |
| Pennsylvania | 10 | 268 | 905 | 9/10 (90.0%) | 10.00× | 9/11 (81.8%) |
| Illinois + Indiana | 6 | 280–314 | 964–1,704 | 6/6 (100.0%) | — | 7/7 (100.0%) |
| **Unique GHGRP FF Mines (`≤15 km`, portal cov.)** | **17** | — | — | **15/17 (88.2%)** | **8.50×** | **26/29 (89.7%)** |
| **Unique GHGRP FF Mines (`≤15 km`, any-vent cov.)** | **19** | — | — | **17/19 (89.5%)** | **9.50×** | **34/41 (82.9%)** |
| **Unique GHGRP FF Mines (`≤15 km`, centroid cov.)** | **17** | — | — | **17/17 (100.0%)** | — | **30/30 (100.0%)** |

- **Spatial-matching sensitivity & shifted controls (`n = 124` vents vs 50 km random shift, 20 trials):** Because underground longwall bleeder/exhaust shafts sit `2–15 km` from the registered MSHA/GHGRP portal, tight matching misses most vents (`≤1 km`: GHGRP FF `6.5%` vs `0.2%` control, MSHA Active UG `11.3%` vs `0.1%`; `≤2 km`: `11.3%` vs `0.5%`, `16.9%` vs `0.8%`; `≤5 km`: `26.6%` vs `2.9%`, `40.3%` vs `3.8%`; `≤10 km`: `66.9%` [`24` mines] vs `9.2%`, `80.6%` [`31` mines] vs `12.0%`). At **`≤15 km`**, **92.7%** (`115/124`, `26` unique mines, vs `18.3%` control = **5.1×**) match **EPA GHGRP Subpart FF**, **96.8%** (`120/124`, `31` unique mines, vs `21.6%` control = **4.5×**) match **MSHA Active Underground mines**, and **99.2%** (`123/124`) sit within 15 km of an **MSHA Section 103(i) gassy mine**, while **0** (`2` at `≤10 km`) trace to surface-only mines.
- **Why Virginia recurred 35.7% at 150 m:** Across Virginia's `16` vents (`14` scored), `15/16` sit within 15 km of `4` active MSHA underground mines and `11/16` within 15 km of `1` EPA GHGRP Subpart FF mine (`5/16` are `>15 km` from a Subpart FF portal). Scored VA vents had next-clear-pass gaps of **`407–762` days** (median **`656` days = `21.6` months**; max **`762` days = `25.0` months** from `2024-10-08` to `2026-11-09`), during which active longwall panels advance and retire/relocate bleeder shafts. At the **mine level**, **100%** (`17/17` to `19/19` nationwide across all three coverage definitions) emitted again on a later clear pass.

### 2.2 Landfills (`6A`): The LFG-capture paradox and 150 m vs facility-level persistence

Across all `1,220` U.S. landfill plumes through `2026-11-11` (`707` 150 m hotspots, `100%` covered on `d0` by exact STAC scenes), `n = 321` are scored (`d0 ≤ 2026-08-31` with `≥1` later clear pass). Spatial matching against EPA LMOP rises cleanly across the `0.5–2 km` footprint of an MSW landfill while shifted `5.5 km` controls stay near zero: `≤500 m` `31.8%` vs `0.0%`; `≤1,000 m` `70.2%` vs `0.4%`; `≤1,500 m` `88.1%` vs `0.6%`; **`≤2,000 m` `95.8%` (`677/707` across `252` unique landfills) vs `2.1%` control (46× enrichment)**; `≤3,000 m` `98.6%` vs `4.5%`.

- **LMOP universe enrichment (`252` matched super-emitting landfills vs `2,323` LMOP universe with coordinates):**
  - **Open operational status:** `245/252` (**97.2%**) vs `1,260/2,323` (`54.2%`), Fisher $p = 1.00\times 10^{-59}$.
  - **LFG Collection System In Place (`Yes`):** `226/252` (**89.7%**) vs `1,214/2,323` (`52.3%`), Fisher $p = 7.09\times 10^{-41}$.
  - **EPA GHGRP ID linked in LMOP:** `243/252` (**96.4%**) vs `1,330/2,323` (`57.3%`), Fisher $p = 7.06\times 10^{-51}$.
  - **Operational LFG Energy Project:** `153/252` (**60.7%**) vs `488/2,323` (`21.0%`), Fisher $p = 4.11\times 10^{-49}$.
  - **Median Waste-in-Place (WIP):** **`14.29M` tons** (`n = 247`) vs **`3.04M` tons** (`n = 1,971`), **4.7× larger**.

| Landfill cohort (`≤2 km` LMOP / GHGRP, exact STAC) | Scored | Next clear pass | Max 1-pass BF | Any later | All later clear passes |
|---|---:|---:|---:|---:|---:|
| **All U.S. Landfills — 150 m hotspot level** | **321** | **71/321 (22.1%)** | **1.28×** | **119/321 (37.1%)** | **171/857 (20.0%)** |
| └ Open (`150 m`) / Closed (`150 m`) | 302 / 4 | 21.9% / 25.0% | 1.28× / 1.33× | 37.4% / 25.0% | 19.9% / 14.3% |
| └ LFG=Yes (`150 m`) / LFG=No or Shutdown (`150 m`) | 292 / 14 | 21.9% / 21.4% | 1.28× / 1.27× | 37.7% / 28.6% | 19.4% / 31.2% |
| └ Operational LFG Energy Proj / Flare-only (`150 m`) | 202 / 90 | 23.3% / 18.9% | 1.30× / 1.23× | 37.6% / 37.8% | 18.7% / 21.2% |
| └ GHGRP Coll. Eff. `<75%` / `≥75%` (`150 m`) | 131 / 166 | 22.1% / 20.5% | 1.28× / 1.26× | 38.2% / 35.5% | 21.4% / 17.2% |
| **Unique LMOP Landfills — Facility level (`≤2 km`)** | **107** | **84/107 (78.5%)** | **4.65×** | **90/107 (84.1%)** | **215/277 (77.6%)** |
| └ Open landfills (facility level) | 103 | **82/103 (79.6%)** | **4.90×** | **88/103 (85.4%)** | **211/271 (77.9%)** |
| └ Closed landfills (facility level) | 4 | 2/4 (50.0%) | 2.00× | 2/4 (50.0%) | 4/6 (66.7%) |
| └ LFG=Yes / LFG=No or Shutdown (facility level) | 97 / 10 | **81.4%** / 50.0% | **5.39×** / 2.00× | **87.6%** / 50.0% | **79.8%** / 54.2% |
| *Spatial control: Permian `1B2` O&G (`150 m` → `2,000 m`)* | *700 → 489* | *11.6% → 18.2%* | *1.13× → 1.22×* | *20.3% → 32.3%* | *10.8% → 19.4%* |

- **Key interpretation:** U.S. landfill super-emitters are *not* primarily unregulated dumps without collection — nearly 90% of matched landfills already run LFG collection systems (and `LFG=Yes` sites recur *more* often at facility level, `81.4%` vs `50.0%`, because federal NSPS/EG rules mandate GCCS on the largest waste-generating facilities whose open working faces and intermediate covers emit continuously above Tanager's POD50). Because plumes shift across cells within a single `0.5–2 km` landfill, 150 m clustering drops apparent persistence from **78.5% to 22.1%** (a `+56.4 pp` jump, vs only `+6.6 pp` for the `150 m → 2,000 m` Permian O&G control).

### 2.3 Oil & Gas (`1B2`, `n = 922` exact 7 basins): Fixed midstream vs transient upstream & NM incident records

| Registry & subtype (exact 7-basin `1B2` STAC, `n = 922`) | Radius (ctrl match) | Scored | Next clear pass | Max 1-pass BF | Any later | All later passes | Fisher $p$ (next) |
|---|---|---:|---:|---:|---:|---:|---:|
| **GHGRP Direct Point O&G** vs Non-GHGRP | `≤250 m` (`0.0%` ctrl) | 20 vs 902 | **30.0%** vs 11.6% | 1.43× vs 1.13× | 45.0% vs 20.0% | 23.5% vs 10.2% | **0.0250** |
| **GHGRP Direct Point O&G** vs Non-GHGRP | `≤500 m` (`0.0%` ctrl) | 50 vs 872 | **26.0%** vs 11.2% | 1.35× vs 1.13× | 40.0% vs 19.4% | 23.5% vs 9.8% | **0.0054** |
| └ `W-PROC` Gas Processing Plants (`≤500 m`) | `≤500 m` | 44 | **27.3%** (12/44) | 1.38× | 40.9% (18/44) | 23.2% (35/151) | — |
| └ `W-NGTC` Transm. Compression (`≤500 m`) | `≤500 m` | 5 | 20.0% (1/5) | 1.25× | 20.0% (1/5) | 25.0% (2/8) | — |
| **GHGRP Direct Point O&G** vs Non-GHGRP | `≤1,000 m` (`0.9%` ctrl) | 74 vs 848 | **24.3%** vs 11.0% | 1.32× vs 1.12× | 36.5% vs 19.1% | 22.3% vs 9.6% | **0.0022** |
| **Pooled Gas Processing** (GHGRP+NACEI+EIA) vs Other | `≤500 m` | 58 vs 838 | **24.1%** vs 11.1% | 1.32× vs 1.12× | 39.7% vs 19.2% | 21.1% vs 9.8% | **0.0060** |
| **EPA ECHO Air** Midstream (`Proc+Comp`) vs `Wellpad/CTB` | `≤250 m` (`1.4%` ctrl) | 61 vs 19 | **18.0%** vs **0.0%** | 1.22× vs 1.00× | **36.1%** vs **0.0%** | 15.0% vs 0.0% | 0.0581 (`any` **0.0010**) |
| **EPA ECHO Air** Midstream (`Proc+Comp`) vs `Wellpad/CTB` | `≤500 m` (`5.5%` ctrl) | 84 vs 36 | 16.7% vs 8.3% | 1.20× vs 1.09× | **31.0%** vs 11.1% | 13.9% vs 5.6% | 0.2697 (`any` **0.0225**) |
| **NM OCD incident mirror** Midstream vs Upstream (static 2024–26) | `≤250 m` (`7.7%` ctrl) | 43 vs 27 | **16.3%** vs **0.0%** | 1.19× vs 1.00× | 23.3% vs 7.4% | 13.3% vs 2.3% | **0.0382** |
| **NM OCD incident mirror** Midstream vs Upstream (static 2024–26) | `≤500 m` (`20.4%` ctrl) | 57 vs 36 | **21.1%** vs **2.8%** | 1.27× vs 1.03× | 29.8% vs 8.3% | 15.8% vs 3.0% | **0.0140** |
| **NM OCD incident mirror** Midstream vs Upstream (static 2024–26) | `≤1,000 m` (`52.5%` ctrl) | 62 vs 58 | **22.6%** vs 8.6% | 1.29× vs 1.09× | 30.6% vs 15.5% | 15.5% vs 5.7% | **0.0460** |
| └ *Sensitivity: incident date through `d0`, NM OCD `Spill_Source`* | `≤250 / 500 / 1,000 m` | 30v21 / 43v32 / 51v46 | 13.3v4.8% / 20.9v9.4% / 21.6v8.7% | — | — | — | 0.39 / 0.22 / 0.10 |
| **NM OCD Concurrent `±3d`** vs No `±3d` (`n = 181`) | `≤250 m` (`0.6%` ctrl) | 24 vs 157 | 4.2% vs 14.6% | 1.04× vs 1.17× | — | — | 0.2085 (n.s.) |

- **Operating-state takeaway for O&G:** Three independent federal and state registries agree that fixed midstream plants (especially GHGRP `W-PROC` gas processing plants and gathering/compressor stations) recur **2.2–2.6×** more often than upstream wellpads/separators. In NM Permian, `13.3%` (`≤250 m`, vs `0.6%` shifted control = **24×**) and `18.2%` (`≤500 m`, vs `1.7%` = **11×**) of first detections coincide within `±3 days` with a nearby release record in a mirror that includes C129, C141 and OCD Spills. The original comparison moves off site. A [same-location comparison](new-mexico/) using refreshed passes found 20 of 185 points with same-day gas reports, against 7.125 on average after shifting the dates. The ±3-day contrast is 24 versus 16. Timing supports a log check. It cannot tell which equipment emitted the methane or whether a flare was operating. Static `Spill_Source` classifies fixed site infrastructure using the full `2024-08-01..2026-06-29` window. Restricting to incident dates through `d0` preserves the ~2.2–2.8× midstream excess across all three radii with smaller `n` ($p = 0.10$–$0.39$). Even at the most persistent O&G subtype (`W-PROC`), one clear nondetection yields `BF ≤ 1.35–1.50×` — still weak without dated operating-state and repair logs.

---

## 3. Question B: Multi-sector recurring flux, GHGRP/capture gaps, and triage

### 3.1 Recurring and pass-normalized flux shares (7-basin, nationwide U.S., and global)

| Corpus & metric | Oil & Gas (`1B2`) | Coal Mining (`1B1a`) | Landfills (`6A`) | Coal + Landfills |
|---|---:|---:|---:|---:|
| **7 U.S. Basins (identical STAC scenes, STAC `cm:emission`, `109.85 t/h`)** | `67.75 t/h` (61.7%; `n=922`, `73.5 kg/h/src`) | **`36.70 t/h` (33.4%; `n=19`, `1,932 kg/h/src`)** | `4.11 t/h` (3.7%; `n=31`, `133 kg/h/src`) | **37.1%** *(from 50 vs 922 srcs)* |
| **Pooled U.S. Exact-STAC — CSV `emission_auto`, zero-fill (`178.19 t/h`)** | `59.83 t/h` (33.6%; `n=922`, `64.9 kg/h/src`) | **`66.49 t/h` (37.3%; `n=61`, `1,090 kg/h/src`)** | **`51.87 t/h` (29.1%; `n=321`, `162 kg/h/src`)** | **`118.36 t/h` (66.4%)** |
| **Pooled U.S. Exact-STAC — CSV `emission_auto`, imputed (`200.67 t/h`)** | `66.89 t/h` (33.3%; `n=922`, `72.6 kg/h/src`) | **`71.94 t/h` (35.8%; `n=61`, `1,179 kg/h/src`)** | **`61.84 t/h` (30.8%; `n=321`, `193 kg/h/src`)** | **`133.78 t/h` (66.7%)** |
| **Full U.S. Tanager (`4,271` plumes) — Total flux (`3,017 t/h`)** | 55.1% (`1,685` srcs) | 15.9% (`124` srcs) | 26.2% (`718` srcs) | 42.1% |
| **Full U.S. Tanager — Post-`d0` recurring flux (`1,144 t/h`, `150 m`)** | **39.2%** (`380` `≥2d`) | **29.7%** (`78` `≥2d`) | **28.6%** (`256` `≥2d`) | **58.3%** |
| └ Sensitivity: `r = 50 m` / `r = 300 m` | 40.2% / 38.4% | 40.7% / 25.7% | 17.3% / 33.6% | **58.0% / 59.3%** |
| └ Sensitivity: quantified-only / sector-median impute | 39.8% / 39.1% | 31.4% / 28.4% | 26.3% / 30.1% | **57.7% / 58.5%** |
| **Global Tanager (`19,918` plumes) — Total flux (`18,932 t/h`)** | 46.4% (`4,585` srcs) | 25.3% (`1,225` srcs) | 26.2% (`2,805` srcs) | 51.5% |
| **Global Tanager — Post-`d0` recurring flux (`10,956 t/h`, `150 m`)** | **41.6%** (`1,448` `≥2d`) | **32.3%** (`761` `≥2d`) | **25.0%** (`1,308` `≥2d`) | **57.3%** |
| └ Sensitivity: `r = 50 m` / `r = 300 m` | 45.2% / 39.9% | 37.2% / 30.1% | 16.7% / 28.9% | **53.9% / 59.0%** |
| └ Sensitivity: quantified-only / sector-median impute | 42.3% / 39.3% | 33.0% / 32.2% | 23.6% / 27.4% | **56.7% / 59.5%** |

*Note:* Non-core sectors (`4B` Livestock, `1A1`, `6B`, `Other`) account for the remaining `~1–2.5%` of total and recurring flux (included in denominators). Full U.S./Global raw `post_d0` sums are not scene-revisit-normalized, which is why the exact-STAC pass-normalized rows (`37.1%` within the 7 O&G boxes; `66.4–66.7%` pooled nationwide) are decisive: coal mines receive *fewer* clear passes (median `1.0` vs `2.0` for O&G) and worse POD50, so pass-rate normalization increases coal's continuing flux share rather than shrinking it.

### 3.2 Top persistent Coal & Landfill coverage, capture gaps, and GHGRP calibration

- **Top persistent U.S. Coal (`≥3` det days, `n = 63` vents):** **74.6%** (`47/63`) within 10 km and **95.2%** (`60/63`) within 15 km report to **EPA GHGRP Subpart FF**. While **54.0%** (`34/63`) sit near mines with borehole drained-gas recovery in EPA CMOP, only **3.2%** (`2/63`; `1` of `28` active CMOP mines nationwide) have **active VAM oxidation** — meaning **~97% of top persistent U.S. coal vents emit unabated ventilation air methane**.
- **Top persistent U.S. Landfills (`≥3` det days, `n = 108` hotspots):** **96.3%** (`104/108`) match EPA LMOP `≤2 km` (`94/104` Open), and **97.2%** (`105/108`) report to **EPA GHGRP** (`79.6%` via spatial `≤2 km`, `97.2%` including LMOP's `GHGRP ID` crosswalk). Yet **93.3%** (`97/104`) **already have an LFG collection system** (only `7/104 = 6.7%` lack one or are shut down).
- **Satellite pass-normalized CH₄ vs EPA GHGRP RY2023 (GHGRP decoded via verified AR4 GWP₁₀₀ = `25` → `t CH₄/yr`; satellite rate `kg/h × 8.76 = t CH₄/yr`; CO₂e equivalents shown using exact IPCC AR6 Table 7.15 fossil vs non-fossil GWPs):**
  - **Subpart FF Coal (facility-level; IPCC AR6 fossil GWP₁₀₀ = `29.8`, GWP₂₀ = `82.5`):**
    - `vent_centroid` (`n = 17`, `1/30` blank hit-days): Satellite `626,732 t CH₄/yr` (`18.68 MtCO₂e` AR6-100 / `51.71 MtCO₂e` AR6-20) vs GHGRP `701,814 t CH₄/yr` → **0.89×** (median `1.03×`; imputed `662,627` → **0.94×**).
    - `ghgrp_portal` (`n = 17`, `1/26` blank hit-days): Satellite `577,821 t CH₄/yr` (`17.22 MtCO₂e` AR6-100 / `47.67 MtCO₂e` AR6-20) vs GHGRP `761,796 t CH₄/yr` → **0.76×** (median `0.99×`; imputed `613,413` → **0.81×**).
    - `any_vent_covered` (`n = 19`, `1/34` blank hit-days): Satellite `593,533 t CH₄/yr` (`17.69 MtCO₂e` AR6-100 / `48.97 MtCO₂e` AR6-20) vs GHGRP `816,209 t CH₄/yr` → **0.73×** (median `0.99×`; imputed `619,734` → **0.76×**).
  - **Subpart HH/TT Landfills (`n = 88`, facility-level; `27/181 = 14.9%` blank hit-days; IPCC AR6 non-fossil GWP₁₀₀ = `27.0`, GWP₂₀ = `79.7`):**
    - `sum, zero-fill`: Satellite `611,211 t CH₄/yr` (`16.50 MtCO₂e` AR6-100 / `48.71 MtCO₂e` AR6-20) vs GHGRP `476,446 t CH₄/yr` → **1.28×** (median `0.99×`; `43/88 = 48.9%` exceed `1×` and `29/88 = 33.0%` exceed `2×`).
    - Sensitivities: `max-single-plume/day` zero-fill = `548,938 t CH₄/yr` (**1.15×**); `sum` sector-median imputed = `748,378 t CH₄/yr` (**1.57×**); `max-single-plume/day` imputed = `612,880 t CH₄/yr` (**1.29×**).

### 3.3 Persistence-prioritized multi-sector triage vs single-pass O&G notices

| Strictly causal dispatch rule (zero lookahead; apples-to-apples CSV `emission_auto` on next clear pass) | Eligible `n` | `P(plume)` next pass | `E[q_next]` zero-fill (kg/h) | `E[q_next]` imputed (kg/h) | Yield vs O&G (zero / imp.) |
|---|---:|---:|---:|---:|---:|
| 1. Single-pass O&G (`1B2`, all 1st detections) | 922 | 12.0% | 74.9 | 82.6 | **1.0× / 1.0×** |
| 2. Single-pass O&G `≥1,000 kg/h` (1st detections) | 179 | 14.5% | 125.6 | 128.6 | **1.7× / 1.6×** |
| 3. 2nd-detection-confirmed O&G repeat (after `d2`) | 220 | 25.9% | 152.8 | 174.9 | **2.0× / 2.1×** |
| 4. GHGRP `W-PROC` Gas Processing Plant (`≤500 m`, 1st det) | 44 | 27.3% | 176.5 | 188.8 | **2.4× / 2.3×** |
| 5. Nationwide U.S. Landfill (`6A`, 150 m hotspot, 1st det) | 321 | 22.1% | 161.1 | 191.6 | **2.1× / 2.3×** |
| 6. **Open LMOP Landfill (`6A`, facility-level, 1st det)** | **103** | **79.6%** | **783.3** | **853.0** | **10.5× / 10.3×** |
| 7. **Nationwide U.S. Coal Vent (`1B1a`, 1st det)** | **61** | **67.2%** | **1,081.9** | **1,167.0** | **14.4× / 14.1×** |

*Reference O&G `STAC cm:emission` (`0%` blank): all `1B2` = `89.5`, `≥1,000 kg/h` = `135.1`, `d2` repeat = `171.6`, `W-PROC ≤500 m` = `198.9 kg/h`.*

- **Hindsight flux concentration (`n = 1,304` pooled exact-STAC sources, apples-to-apples CSV `178.19 t/h`):** The top `50` persistent sources (`27` Coal, `12` Landfills, `11` O&G) carry **58.3%** (`103.93 t/h`, **32.0×** average single-pass O&G `3.24 t/h`); the top `100` (`34` Coal, `32` Landfills, `34` O&G) carry **77.9%** (`138.84 t/h`, **21.4×**); the top `200` (`36` Coal, `65` Landfills, `99` O&G) carry **95.2%** (`169.68 t/h`, **13.1×**). By contrast, dispatching on the `50` largest single-pass `q0` O&G detections yields only `1.71 t/h` (`1.0%` of total continuing flux).

---

## 4. How far this evidence goes (caveats and epistemic boundaries)

- **Reporting-year & diurnal mismatch:** EPA GHGRP RY2023 and EPA LMOP (Sept 2024) precede Tanager observations (`Sept 2024 – Nov 2026`) by 1–2 years; mines or landfills that opened, closed, expanded GCCS, or changed ventilation after 2023 may differ. Tanager also samples daytime clear skies only, so annualizing `kg/h × 8,760` assumes no diurnal bias; for landfills, selection on sites with a detected super-emitter plume in 2024–2026 means the `1.15–1.57×` satellite-to-GHGRP ratio applies to *detected super-emitting landfills*, not the entire U.S. landfill population.
- **Unobserved O&G basins in exact-STAC pool:** The pooled exact-STAC comparison (`66.4–66.7%` Coal+Landfills) pairs *7 major U.S. O&G basins* (`n = 922`) against *nationwide* Coal (`n = 61`) and Landfills (`n = 321`). The full U.S. catalog (`4,271` plumes, all 50 states, `58.3%` Coal+Landfills) confirms that adding non-7-basin O&G (`WY`, `UT`, `ND`, etc.) reduces the Coal+Landfill recurring share by ~8 pp while leaving Coal+Landfills dominant.
- **Abatement cost & engineering differences:** High continuing flux per source does not imply equal abatement cost or speed. Fixing an intermittent O&G thief hatch or unlit flare can cost thousands of dollars, whereas oxidizing dilute coal ventilation air methane (VAM, typically `0.2–1.0%` CH₄) or redesigning active-face landfill gas capture requires larger capital and regulatory incentives. Triage prioritizes *where continuing flux sits*; cost-per-tonne abatement choices require site-specific engineering and policy instruments.
- **NM incident mirror and ECHO classification:** Because `gis.emnrd.nm.gov` timed out during acquisition, NM incident matching used FracTracker's public ArcGIS mirror (`max date 2026-06-29`, strictly enforced as cutoff). Static `Spill_Source` attribution uses all `2024-08-01..2026-06-29` incident records to classify fixed equipment. The subset with incident dates on or before `d0` includes that day and could include later filings. It shows the same directional ratio (`2.2–2.8×`) with reduced sample size (`p = 0.10–0.39`). EPA ECHO O&G subtype buckets rely on facility name + NAICS/SIC patterns, which is why convergence with **EPA GHGRP Direct Point subparts (`W-PROC`, `W-NGTC`)** and **NM OCD `Spill_Source`** provides the decisive check.
- **No avoided emissions or verified repairs inferred:** All figures reflect satellite detection statistics and regulatory crosswalks; none imply verified repairs or climate benefits without ground verification and operating-state confirmation.

---

## 5. Reproduce

With the 7-basin STAC JSONs from [`REFLIGHT.md`](REFLIGHT.md#reproduce) saved in `OBS_DIR` and a scratch cache directory `DATA_DIR`, run:

```bash
python3 -B projects/methane-repairs/records.py \
  --obs-dir OBS_DIR \
  --data-dir DATA_DIR \
  --fetch
```

Omit `--fetch` on subsequent runs (~10 s runtime; requires only Python standard library, `numpy`, `scipy`, and `requests` for `--fetch`). Prints aggregate statistics only, with zero coordinates or facility/operator names.

[Back to methane repairs](README.md)
