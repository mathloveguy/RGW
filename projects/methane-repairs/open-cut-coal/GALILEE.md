# Can a model predict a well it has never seen?

**The choice of test changes the measured error.** In a public Queensland dataset the same depth and distance model gives a root mean squared error of 1.44 m³/t for withheld random groups of intervals (matched in size to the wells, mean of 20 shuffles) and 1.75 m³/t for withheld wells. Holding out bands of longitude raises this to 2.25 m³/t. A test of a proposed new hole should withhold entire locations, choose distances relevant to the mine plan and examine individual seams.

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

## Independent check, 24 December 2026

A second AI session checked this page, [PLACEMENT.md](PLACEMENT.md) and the unsent feedback for the Method 2 review. This is not expert review. **Nothing was submitted.** No error was found in the numbers on either page. The unsent draft needed changes to wording and context, made in a private copy.

| Claim checked | Source | Finding |
|---|---|---|
| Every row of `galilee.csv` | `galilee.py` rerun on an archive saved 21 December, whose digest matches the script | Confirmed. Output is identical |
| Numbers in the text and table above | Script output | Confirmed |
| The source archive can be downloaded today | data.gov.au | Not checkable. The site returned HTTP 503. The Internet Archive was also offline |
| Three PLACEMENT examples and the asymmetric case | `placement.py` | Confirmed |
| PLACEMENT overlap example (width 4, gains 3.8 and 4) | Width and single-site gain run through `gain()`; joint gain by hand | Confirmed |
| Whole-well folds keep the test well out of training | `galilee.py` | Confirmed. No leakage found |
| The gap between held-out wells and random intervals | Extra runs, not in the repository | Confirmed for this dataset. None of 200 shuffles reached 1.754. The gap stayed positive with any one of the 16 wells removed |
| At least three Type holes per domain, iterative review, further sampling | [Discussion paper](https://storage.googleapis.com/files-au-climate/climate-au/p/prj40a2397da99ab900780b4/page/fil40ab85fc09974ea6c3830_Discussion_paper_minimum_number_of_boreholes.pdf), p. 3 | Confirmed |
| Thinning with a t-based uncertainty curve | Paper, p. 3 | Confirmed |
| Paper already names spatial cross-validation and interval coverage | Paper, p. 5 | Confirmed. The unsent draft had not said so |
| Question 2 is on p. 5 | Paper | Confirmed |
| EPA recommended two more Maules Creek holes | [NSW assessment](https://www.ipcn.nsw.gov.au/sites/default/files/2026-11/Assessment%20Report_1.pdf), §308 | Confirmed |
| Hunter Valley recommendation made and withdrawn | Panel advice, July 2024 and February 2026 | Confirmed. The July passage is printed p. 29, which is PDF page 40. The README calls it p. 40 |

**The comparison is narrow.** It shows that two ways of holding out data give different errors. Much of the difference comes from the model using other intervals of the same well. It uses 16 wells, 16 to 111 km from their nearest neighbour. It does not measure error at mine borehole spacing.

**Not checked.** The ACARP Guidelines themselves, the other two discussion papers, the Maules Creek emission tables (checked separately in [MAULES.md](MAULES.md)), the survey questions, and field validity.

**Route and timing on 24 December.** The [consultation page](https://consult.dcceew.gov.au/review-of-nger-method-2-for-estimating-fugitive-emissions-from-open-cut-coal-mines) and the [review page](https://www.dcceew.gov.au/climate-change/emissions-reporting/national-greenhouse-energy-reporting-scheme/review-nger-method-2) both give **5 pm AEDT, Friday 29 January 2027**. The consultation opened on 30 November and invites members of the public. It uses an online form. The first screen asks for agreement to a privacy statement, so the form was not taken further. That statement says submissions may be made public unless confidentiality is requested, and that AI may be used to analyse them. No addendum, FAQ or extension was seen on either page.
