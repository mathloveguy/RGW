# All six CoCiP defects are real, but the main one changes contrail forcing by well under 1 %

25 December 2026. This is a second AI check of [FINDINGS.md](FINDINGS.md), made to refute it. No human expert has reviewed it. Nothing has been posted or sent.

**No finding was refuted; three needed narrower claims.** COCIP-01 is the only defect that reaches default CoCiP forcing. On two ERA5 dates it raised net energy forcing (EF) by 0.1–0.3 % overall. **It does not reach the public Contrails API code or pyNEATS**, because both open weather in a way that avoids it.

| Rank | ID | Verdict | Real-world consequence |
|---:|---|---|---|
| 1 | COCIP-01 | CONFIRMED WITH NARROWER CLAIM | Small error in default forcing, only with weather that is not dask-backed; mostly the tropics near FL390 |
| 2 | COCIP-03 | CONFIRMED | Plume width wrong by up to 7 times in the default mode of `DryAdvection`; no forcing |
| 3 | COCIP-02 | CONFIRMED | Experimental option: about half the overlap effect missing from `ef` |
| 4 | COCIP-06 | CONFIRMED | One wrong count in a summary table |
| 5 | COCIP-05 | CONFIRMED WITH NARROWER CLAIM | Undocumented input silently ignored |
| 6 | COCIP-04 | CONFIRMED WITH NARROWER CLAIM | Inconsistent constant; almost never triggered |

COCIP-03 has the largest error and COCIP-01 the widest reach. We rank by effect on climate results, which is a judgement.

## COCIP-01: real, but the headline sizes were not typical

**The model does drop the cirrus.** Schumann ([2012](https://gmd.copernicus.org/articles/5/543/2012/gmd-5-543-2012.pdf), section 2) defines the quantity as the "optical depth τc of cirrus above the contrail". Nothing there limits it to 40 hPa. Upstream tests assert *when* it is computed, not that its value may change. The upstream benchmark script itself sets `compute_tau_cirrus_in_model_init=True`, which avoids the defect.

**The trigger is "not dask-backed", not "in memory".** We opened one file six ways:

| How the weather is opened | Affected |
|---|---|
| pycontrails `open_metdataset()` or `xr.open_mfdataset` | No |
| `xr.open_zarr` with default chunks | No |
| `xr.open_dataset` with `chunks={}` | No |
| `xr.open_dataset` without `chunks` | **Yes** |
| `xr.open_zarr(chunks=None)` | **Yes** |
| Anything followed by `.load()` | **Yes** |

We tested the `xr` rows. The `open_metdataset()` entry comes from reading the ECMWF and GFS loaders, which all return chunked data. Chunk sizes do not matter.

**The levels supplied matter more than the defect.** Most tutorials request only 300, 250 and 200 hPa. High cirrus is then missing with or without the patch. In our thick-cirrus case, `tau_cirrus` was 0.75 with levels to 100 hPa, 0.54 with levels to 150 hPa and 0.00 with levels to 200 hPa, all without the defect.

**The area claim was misleading.** We reproduced the 14.7 % of tropical area at FL350 on 15 January 2019. That air is mostly too warm for persistent contrails:

| 15 Jan 2019, 12 UTC, 20°S–20°N | Area losing more than 0.1 | Area able to hold persistent contrails | Both |
|---|---:|---:|---:|
| FL350 | 14.7 % | 0.5 % | 0.01 % |
| FL370 | 14.7 % | 5.9 % | 1.1 % |
| FL390 | 6.4 % | 17.2 % | 4.2 % |
| FL410 | 1.4 % | 18.2 % | 1.1 % |

**Effect on forcing in ERA5 weather.** We ran `CocipGrid` from a 1° source grid at FL310 to FL410, one level at a time, default against whole column. Positive means the default is too high.

| Change in net EF | 15 Jan 2019 | 15 Jan, weather held fixed | 15 Jul 2019, weather held fixed |
|---|---:|---:|---:|
| All latitudes | +0.19 % | +0.30 % | +0.06 % |
| 20°S–20°N | +0.78 % | +0.96 % | +0.24 % |
| 20–30°N | −0.01 % | +0.00 % | +0.96 % |
| 30–60°N | −0.004 % | −0.009 % | +0.06 % |
| 30–60°S | −0.02 % | −0.02 % | −0.02 % |
| Tropics, FL390 only | +1.96 % | +3.40 % | +0.76 % |

**Single flights over tropical Asia can differ more.** We also ran 60 invented straight tracks in each of five regions with `Cocip`:

- North Atlantic, Europe and the United States changed by 0.02 % or less.
- Over tropical Asia, 7 of 52 contrail-forming flights changed by more than 5 %. The sum of absolute changes was 6.4 % in January and 2.5 % in July.
- The regional net total there is a small difference of warming and cooling, so its percentage change (−9 % and −13 %) means little.

**This is far from a fleet-level result.** It covers two dates, few aircraft types and no real traffic. July used one weather snapshot held for the whole run. A traffic-weighted effect is probably at or below the all-latitude figures, since much traffic is at 30–60°N, but we did not calculate it.

### Does it reach the Contrails API or pyNEATS?

**No, in the code we could read.** The defect exists in pycontrails 0.60.2 and 0.65.0, where we reproduced it. Neither product triggers it:

- **pyNEATS** (`main` at `f7502fe6`, `dev` at `681829f3`) opens its weather with `xr.open_zarr` or `open_mfdataset` and passes the full dataset to `Cocip`. We read this code but did not run pyNEATS. The same `open_zarr` call gave the correct value in both pinned pycontrails versions.
- **Contrails API.** The public [api-preprocessor](https://github.com/contrailcirrus/api-preprocessor) (`e1eb17a5`) states that it backs the `v1` routes. It uses `CocipGrid` from pycontrails 0.54.3 with `xr.open_zarr`. We read the same logic in 0.54.3 but could not run that version on Python 3.13. Whether production still runs this code is unknown.

**Both have a separate limit.** pyNEATS documents weather only up to 140 hPa. The API is said to use model levels 66–93 (read only in search results), which start near 134 hPa. Cirrus above those levels is missing by choice of input. The patch would not change that.

**Patch.** It gives the whole-column answer on ERA5 flights as well as in the repro. All existing tests pass unchanged. It uses more memory than now; we did not measure how much.

## COCIP-02: confirmed

**The reported `ef` holds half the effect.** It shows −1.51 % where the reported `rf_net` implies −3.03 %. The scaling factor of 1.5 has no effect. We found no text saying the lag is intended.

**A published result should be safe.** [Teoh et al. (2024)](https://acp.copernicus.org/articles/24/6071/2024/) report a 5 % overlap effect. Their supplement, section S4.3, derives it from net RF in post-processing, not from `ef`.

**Pinned value.** 621500.1e8 becomes 621498.1e8 J. The new value is right in our view: without overlap the total is 621502.1e8 J, and the effect doubles from 2.0e8 to 4.0e8 J as the defect predicts.

## COCIP-03: confirmed by independent kinematics

**Three separate methods agree against the current code.** We followed two air parcels in a linear shear for 18 combinations of direction and latitude. The result matched `Cocip`'s own angle routine in every case. The package's APCEMM helper, `normal_wind_shear`, uses the same correct formula. `DryAdvection` matched in none.

**Swapping the two names is not enough.** It fails away from the equator unless the direction is a multiple of 90°. The patch handles both errors.

**Pinned values.** The old widths (1018.5 and 763.9 m) are recorded output of the faulty code. The new ones (763.6 and 1026.3 m) are right.

**Scope.** APCEMM runs use only the advected position and direction, so they are not affected.

## COCIP-04: confirmed, close to harmless

The constant was changed in one model and missed in the other. The +63 % is real for a soot index of 1e11–1e12 per kg. Upstream's changelog puts conventional engines near 1e12 only at idle and descent. Report it as a consistency fix.

## COCIP-05: confirmed, but possibly unsupported use

The values are carried through every step and then ignored. The public `CocipGrid.eval` docstring lists the permitted overrides and omits these two. An error message would be an equally good fix.

## COCIP-06: confirmed

The count uses the wrong filter. The next line in the same table uses the right one.

**A further defect in the same function.** Line 960 of `output_formats.py` passes pressure in hPa to a function that needs Pa. `mean_contrail_ice_water_path` came out 100 times too small in our run. It has no patch and is mentioned in the COCIP-06 draft.

## Scripts, patches and tests

- **Repros:** all six exit 1 on the unpatched clone and 0 with their patch. None passes for the wrong reason. The COCIP-01 script uses 216 K air at 10°N and FL350, against a median near 229 K in ERA5. It proves the mechanism, not the size.
- **Tests:** nine upstream files gave 153 passed and 49 skipped, unpatched, with each patch and with all six. With the original tests restored, COCIP-02 fails one and COCIP-03 fails four, all on the pinned values above.
- **Skipped:** tests that need the licensed BADA package or the APCEMM program. They include every `Cocip`–`CocipGrid` parity test.

## Upstream duplicates

**None found, with limited certainty.** A fresh clone shows no commit after `33e42429`. The changelog has no matching fix, and four unmerged branches we inspected still contain the COCIP-01 and COCIP-03 code. Four web searches found no report. We could not query the issue tracker.

## How it was checked

- **Read in the source:** the code paths of all six findings, the pyNEATS weather and CoCiP steps, and the API preprocessor's handler.
- **Read in papers:** only the relevant passages of Schumann (2012) and Teoh et al. (2024).
- **Read only in search results:** the API's model levels, and the absence of duplicate issues.
- **Calculated:** all tables, on Python 3.13. ERA5 came from the public [ARCO archive](https://storage.googleapis.com/gcp-public-data-arco-era5/) (about 740 MB, levels 70–350 hPa, thinned to 1°). Contrails ran for up to 10 hours with 10-minute steps, one aircraft type and the humidity correction the API uses.
- **Scripts:** in [`support/verify/`](support/verify/). One unposted issue text per defect is in [`../drafts/`](../drafts/).
- **Not done:** one combined command was blocked by the session's permission check. It would have run pyNEATS itself. We did not retry it.
- **Unknown:** the traffic-weighted effect, how many users load weather into memory, and the maintainers' view.
