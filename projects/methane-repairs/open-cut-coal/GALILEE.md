# Can a model predict a well it has never seen?

**The choice of test changes the measured error.** In a public Queensland dataset the same depth and distance model gives a root mean squared error of 1.44 m³/t for withheld intervals and 1.75 m³/t for withheld wells. Holding out bands of longitude raises this to 2.25 m³/t. A test of a proposed new hole should withhold entire locations, choose distances relevant to the mine plan and examine individual seams.

This example concerns **dry ash-free desorbable gas** in deep exploration wells. It illustrates a method for [question 2 of the Australian borehole paper](https://storage.googleapis.com/files-au-climate/climate-au/p/prj40a2397da99ab900780b4/page/fil40ab85fc09974ea6c3830_Discussion_paper_minimum_number_of_boreholes.pdf#page=5). The absolute errors, distances and gas properties have no demonstrated transfer to shallow open-cut mines. For a surface mine where a later hole changed depth coverage, see [Maules Creek](MAULES.md).

## Controlled comparison

The [Galilee Upper Permian gas data](https://data.gov.au/data/dataset/959e8bf5-ec0f-4588-99cd-3524df683e97) contain 317 rows labelled Betts Creek Beds in the Upper Permian coal measures. Require an exact well match after replacing underscores in the location list with spaces, both depth endpoints, midpoint and a dry ash-free value. This keeps 248 intervals in 25 wells. The main comparison excludes rows with comments, leaving **153 intervals in 16 wells** at measured depths of **539–1,375 m**. Nearest neighbour distances span 16.54–111.44 km. Comments include both methodological cautions and harmless notes. The broader selection tests this filter.

In every fold fit a linear depth trend by least squares on training intervals only. Add the training mean residual of the same well if available. At unseen wells interpolate the training well mean residuals by inverse squared great-circle distance. Give each test well equal weight, divided evenly over its intervals. This simple comparator ignores seam boundaries, gas composition, fault structure, sampling support and well selection.

| Test assignment | Same well in training¹ | Mean error | Mean absolute error | Root mean squared error |
|---|---:|---:|---:|---:|
| Random intervals, 16 folds | 87.5% | +0.117 | 0.929 | 1.442 |
| One whole well per fold | 0% | +0.624 | 1.397 | 1.754 |
| Random intervals, four folds | 85.0% | +0.050 | 0.959 | 1.500 |
| Four bands of longitude | 0% | +0.909 | 1.855 | 2.252 |

¹ Fraction of test **weight** for which another interval from that well is in training. Errors are predicted minus measured, in m³/t. Each random comparison preserves grouped fold sizes. Values are means of 20 shuffles with seed 917. The random RMSE ranges 1.3424–1.6561 and 1.3265–1.7031 describe permutations only.

* The 16-fold depth-only result moves from 2.151 to 2.319 m³/t. Using location still helps when the test well is unseen. The estimated benefit changes with the split.
* Keeping all 248 located intervals moves the model with interpolation from 1.153 to 1.547 m³/t for 25 folds and from 1.174 to 2.074 for four. This includes heterogeneous sample support and laboratory cautions.
* Withholding whole longitude groups is a deliberately difficult extrapolation test. Random intervals can be relevant to filling a gap **in an existing well**. None of these splits estimates bias across a production volume by itself.

## Decision use

Before opening later results, define target strata, planned extraction volumes, scores and extrapolations. Compare distances to training wells in validation and future extraction areas. See [Milà et al. (2022)](https://doi.org/10.1111/2041-210X.13851) for distance matching. A purposive location can challenge a geological assumption without representing the mine. For an area-wide accuracy claim specify how validation locations were drawn. [Wadoux et al. (2021)](https://doi.org/10.1016/j.ecolmodel.2021.109692) discuss probability sampling for that purpose.

## Reproduction and credit

Download the [original archive](https://data.gov.au/data/dataset/959e8bf5-ec0f-4588-99cd-3524df683e97/resource/2c5b3cbc-e44f-40dc-addf-259a7616540a/download/81130c47-15e0-4e0d-873c-9e008a874819.zip) as `gal.zip`. Use Python 3.11+ with the standard library, from this directory.

```sh
out=$(mktemp -d)
python3 galilee.py gal.zip > "$out/scores.csv"
diff -u galilee.csv "$out/scores.csv"
```

[The script](galilee.py) checks the archive hash, reads the cached worksheet values and emits [the summary](galilee.csv). Bioregional Assessment Programme, *Galilee Upper Permian coal measures gas contents from WCR*. © Commonwealth of Australia (Bioregional Assessment Programme) and Geological Survey of Queensland, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The derived comparison selects, models and aggregates values. No raw workbook is redistributed.
