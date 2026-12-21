# Which EMIT observations support USA_S_202?

**The 23 March 2025 observation has a close match in a separate analysis of the same satellite scene. The 27 June 2024 observation remains unresolved.** Neither result identifies equipment or establishes whether a repair succeeded.

The [UNEP IMEO MARS export](https://methanedata.unep.org/download-dataset) checked on 21 December 2026 lists two plumes for USA_S_202. Both rows give the same [source location](https://methanedata.unep.org/dict-mars-plumes). To check that association, we compared every [Carbon Mapper plume origin](https://carbonmapper.org/articles/product-guide) in the corresponding EMIT scene, then checked the nearest origin against every MARS plume in that scene.

| EMIT scene and MARS plume | From USA_S_202 to the closest Carbon Mapper origins | From the closest Carbon Mapper origin back to the two nearest MARS entries |
|---|---|---|
| [27 June 2024](https://cmr.earthdata.nasa.gov/search/granules.umm_json?short_name=EMITL1BRAD&readable_granule_name=EMIT_L1B_RAD_001_20240627T160532_2417911_013) · PB_0104 | [Origin A](https://api.carbonmapper.org/api/v1/catalog/plumes/annotated?plume_names=emi20240627t160532p11013-A) at 2,771 m was the only one | USA_S_310 (PB_0102) at 276 m, then USA_S_202 at 2,771 m |
| [23 March 2025](https://cmr.earthdata.nasa.gov/search/granules.umm_json?short_name=EMITL1BRAD&readable_granule_name=EMIT_L1B_RAD_001_20250323T212330_2508214_007) · PB_0248 | [Origin A](https://api.carbonmapper.org/api/v1/catalog/plumes/annotated?plume_names=emi20250323t212330p14007-A) at 104 m, then [B](https://api.carbonmapper.org/api/v1/catalog/plumes/annotated?plume_names=emi20250323t212330p14007-B) at 13,001 m | USA_S_202 at 104 m, then USA_S_021 (PB_0251) at 12,765 m |

Three MARS entries share the June scene. Assigning its sole Carbon Mapper origin to USA_S_202 would overlook a much closer candidate. The missing match provides no reason to discard or reassign PB_0104. March has eight MARS entries and ten Carbon Mapper origins. The two catalogues agree on the nearest match in both directions.

[NASA EMIT V002](https://doi.org/10.5067/EMIT/EMITL2BCH4PLM.002) lists no plume complex citing the June scene and twelve citing the March scene. [Complex 003861](https://cmr.earthdata.nasa.gov/search/granules.umm_json?concept_id=G4419937360-LPCLOUD) has a polygon vertex 123 m from USA_S_202. The closest vertex of any other March complex from that scene is 27,590 m away. A vertex describes the mapped plume boundary. It cannot locate the leak. NASA, [Carbon Mapper](https://amt.copernicus.org/articles/18/6933/2025/) and UNEP use the same overpass here, so count March once.

## What the October footnote establishes

The [UNEP response sheet](https://wedocs.unep.org/bitstreams/81eeb885-e721-4c6d-a862-5386033bcb1f/download) reports three observations and describes subsequent emissions **as of** 3 October 2025. That wording leaves the acquisition date open. The [nearest of four local Carbon Mapper origins that day](https://api.carbonmapper.org/api/v1/catalog/plumes/annotated?plume_names=tan20251003t184027c47s4001-V) was about 2,275 m away. The two-row export and this search leave the third observation unidentified.

## Reproduce the check

Run [origins.py](origins.py) with Python 3 and the standard library. The first command downloads six public inputs. Keep the private cache outside the repository because the responses include positions. The second command replays them offline.

```sh
python3 origins.py --cache "$HOME/.cache/rgw-emit-20261221" --fetch
python3 origins.py --cache "$HOME/.cache/rgw-emit-20261221"
```

The script checks acquisition time, orbit suffix and frame in Carbon Mapper identifiers, then looks for the full scene suffix in NASA's `SOURCE_SCENES`. It reports great-circle distances rounded to metres using a mean Earth radius of 6,371,008.8 m. The rounding does not describe geolocation accuracy. The October check filters the local catalogue to that UTC day. Catalogue revisions can change results. The original UNEP ZIP SHA-256 was `79df38b1481c02ba03f438fd6974ce09a3df4a3b2598747a2f49a29f76b9883a`.

## Credit and reuse

This noncommercial methane monitoring comparison selects observations and computes distances from public metadata. UNEP IMEO provides [Eye on Methane](https://methanedata.unep.org/) data. The [MARS dictionary](https://methanedata.unep.org/dict-mars-plumes) and download specify [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) for those data. Data provided by Carbon Mapper, Inc. Its [terms, sections 3.2–3.4](https://carbonmapper.org/terms) restrict use to noncommercial work serving the stated emissions reduction purpose and require attribution and equivalent terms for redistribution of its data and derivative products. NASA/JPL EMIT metadata are from [NASA Earthdata CMR](https://cmr.earthdata.nasa.gov/). Keep these source-specific terms with any reused results.
