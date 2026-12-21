# Two shortwave infrared signals in the Oman scene

**Ask which component was reviewed.** A bright area about 192 m from the [assigned location](OMAN.md) was visible both before and after the reported 16 January 2024 relighting. Using a single label for the whole scene would lose this distinction.

We used the maximum of Landsat band 7 in the 31 January research image to select a second location, then checked it and the portal source in **74 separate Sentinel-2 images**. At each location take the maximum, over pixel centres within 60 m, of the smaller of the two shortwave infrared values (B11 and B12). This requires both bands to exceed the cut at the same pixel. The two circles do not intersect.

| Threshold after L2A scale and offset | Source, 37 earlier dates | Source, 37 later dates | Second location, earlier | Second location, later |
|---|---:|---:|---:|---:|
| Above 0.6 | 6 | 19 | 7 | 28 |
| **Above 0.8** | **1** | **1** | **3** | **26** |
| Above 1.0 | 1 | 1 | 3 | 25 |

On the **8 January** image, the portal reports a Sentinel-2 methane plume. The strong dual-band signal occurred only at the second of the two positions. It remained there on 13, 18, 23 and 28 January, straddling the reported action. There was no acquisition on the 16th or the 31st. The signal at the second point fell below the cut on 2 February. The [scene inventory](optical/separation.csv) retains every date.

The two location signals are not unique in this scene. Other pixels in the 2.02 km window also exceed 0.8 on 24 earlier and 27 later dates. Both discs contain valid nonzero band inputs on every acquisition. Requiring at least 80% of a disc to carry scene class 4 or 5 gives 1/35 earlier and 1/25 later at the source, 2/36 and 20/22 at the second point. We retain the broader screen because brightness can itself affect scene classification.

**Prior-year comparison.** To check a seasonal explanation, we added [35 acquisitions](optical/prior.csv) from 17 January through 16 July 2023 after seeing the preceding result. All have complete inputs. At the same 0.8 cut, the source exceeds on 0/35 dates and the second point on 1/35, compared with 1/37 and 26/37 in the 2024 follow-up. Elsewhere in the window at least one pixel exceeds on 29/35 prior dates. The second point's frequent bright signal is unusual even for that season in this limited comparison. One earlier season cannot control for other changes.

## Interpretation

Daytime shortwave infrared measurements can be sensitive to [high-temperature sources and reflected sunlight](https://www.mdpi.com/2072-4292/15/19/4760). The cutoffs are descriptive. The second point was selected for brightness during the follow-up period. Jointly bright pixels do not identify a flare, establish its operating status or measure methane. Registration, saturation, bright surfaces, atmospheric correction, season and multiple pieces of equipment can affect the result. The working question is whether the operational review associated the [31 January label](OMAN.md) with the component addressed on the 16th. The image comparison alone cannot answer it.

## Reproduce

Use the [Landsat chip](OMAN.md#resolve-and-reproduce) and [optical environment](optical/#recount-offline) with imagecodecs 2026.11.11. In the same shell, from this folder, run

```sh
out=$(mktemp -d)
python3 optical/separation.py /path/to/mars.zip "$meta/oman/s2.tif" "$out" "$out/separation.csv" --fetch
diff -u optical/separation.csv "$out/separation.csv"
python3 optical/separation.py /path/to/mars.zip "$meta/oman/s2.tif" "$out/prior" "$out/prior.csv" --fetch --prior
diff -u optical/prior.csv "$out/prior.csv"
```

The [reader](optical/separation.py) checks the two file digests and the projected grid, then samples the 20 m T40QCL data for 183 days on each side. The 0.8 cutoff is a strict comparison with raw digital number 9,000. The catalog may change. For offline replay reuse the cache, omit `--fetch` and provide a new output path.

Contains modified Copernicus Sentinel data 2023–2024 via [Element 84](https://registry.opendata.aws/sentinel-2-l2a-cogs/). Location comparisons are derived from [UNEP IMEO](https://methanedata.unep.org/dict-mars-plumes) and processed Landsat imagery in [MARS-S2L](https://doi.org/10.57967/hf/5879), under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
