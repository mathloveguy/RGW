# Save some review dates for later

**For a backlog capped at ten observation dates per location, test five early dates and five spread across the rest.** In a 2024 replay, reviewing only the first ten dates found 118 of the 140 locations with another positive label. It found a positive more than 90 days later at just 13 of the 88 locations with one. Splitting the same number of dates gave expected counts of **116.3 and 47.1**, respectively. If the sole objective is to find a late label, spreading all ten gives 59.2.

This is a way to select dates for a second look. It should never delay an alert or replace a required inspection. It needs an inventory of reviewable dates through a fixed cutoff. Positive labels concern images of a location, potentially covering multiple sources. A second label can be part of the same episode. There is no repair assumption.

## Replaying the first positive at each location

Use all 2024 oil and gas images marked clear in the [MARS-S2L](LABELS.md#reproduce) test split. Take the first labelled positive day in that calendar year as a starting point, skip the whole day and look through 31 December. Of 228 positive locations, 223 have at least one later clear date. The other five have no follow-up opportunity. All policies review 2,082 of 9,136 available location-days, even after finding a repeat. They review every included image on each chosen UTC date.

| Which dates to review | Locations with any repeat found, of 140 | With a repeat beyond 90 days found, of 88 | Images reviewed, of 10,094 |
|---|---:|---:|---:|
| First ten | 118 | 13 | 2,262 |
| Last ten | 60 | 48 | 2,333 |
| Ten drawn uniformly without replacement | 101.6 | 57.4 | 2,288.7 |
| Ten spaced over available dates | 103.4 | 59.2 | 2,288.7 |
| Five early, five spaced | **116.3** | **47.1** | **2,276.0** |

Randomized policies show exact expectations rounded for display. The same location can contribute to both outcomes. Among 18 locations with late positives but none in the first ten, the split finds an expected 7.1. The change from 118 to 116.3 is a net difference. Individual locations move in both directions.

**Which locations change?** An exact [paired calculation](allocation.py) shows that the split loses about **10.0** of the locations found by the first ten and gains **8.3** others. For positives beyond 90 days it loses **2.3** and gains **36.4**. Using independent shifts at different locations, the 5th, 50th and 95th percentiles are 112, 116 and 121 for any repeat and 41, 47 and 53 for a late repeat. Only **32.77%** of draws find at least as many locations with any repeat as the first ten while also improving the late count. Do not assume a reallocation will preserve every early finding.

For each location count the shifts giving neither outcome, an early-only hit or a late hit. Multiply their bivariate count polynomials across locations and divide by the product of their total counts. The coefficient of x^a y^b gives the probability of finding a locations with any repeat, including b with a late repeat. An early-only hit contributes x, a late hit contributes xy even if an earlier date was also positive. This distribution captures only random choice among fixed labelled dates. It gives no sampling uncertainty for a new year or estimates of actual emissions.

**Earlier-year check.** Apply the same split to the 2023 training partition, using only 2023 dates. Of 140 locations with follow-up, 94 have repeats and 54 have late positives. The split gives 86.1 and 36.5 versus 85 and 11 for first ten, at 1,245.3 versus 1,245 images. The two years share 572 clear-image locations, so this is a historical check with overlapping sites. These are curated records. Enrollment, missing days and intensity of review can concentrate positives near a starting date.

**How much is learned without a trigger?** The [complete comparison](budget.csv) uses 38,437 images at 1,253 locations, including sites with no positive labels. These cover 35,206 distinct location-days. Using up to ten dates each, first ten, last ten, uniform and spaced find 147, 88, 133.74 and 137.37 respectively of 228 positive locations. Simple random and spaced sampling each review 11,883.45 images in expectation. At 88 locations with just one positive date the two randomized methods tie at 33.15. A separate AI calculation using bit rotations reproduced the ten-date results. We chose the follow-up comparison after seeing the early/late difference. The five and five split and 90-day endpoint are exploratory.

## Would these dates be available for a new follow-up?

**Do not describe the replay as a live alert program.** Use the 1,823 test plume rows [matched to public products](OMAN.md) at 219 image locations. Of the 132 locations with at least two matched 2024 dates, **48** have their *last* matched observation strictly before the *earliest* database entry date for any of those rows. Even among the 110 repeat locations with at least one current notification flag, this occurs at 29. No ties at the cutoff affect these counts.

For 16 of the 219 locations a later observation has an earlier entry stamp than the first observed day. Starting at the stamp attached to the first observation would put all repeats before the start at 53 locations. At 32 locations the earliest entry falls after the calendar year. These comparisons use only the matched subset and [database stamps](TIMING.md). Operators, analysts or other sensors may have provided earlier evidence. The full image label replay and the matched plume subset have different denominators.

In a pilot, record when reviewers actually learned about a source. Distinguish re-reading prior images from acquiring new ones. Compare the first ten and the split using a locked inventory available to both, then have analysts who do not know the selection method adjudicate component matches and record elapsed review time. Keep emergency work outside the comparison.

## Why the spacing works, and when it fails

Number the available dates from 0 to n−1. Use k dates, capped at n. Draw one integer r uniformly from 0 to n−1 and select

```text
(r + floor(j n / k)) mod n      for j = 0, …, k−1.
```

These are **date ranks**. Long cloudy intervals can separate adjacent ranks. The equal marginals k/n imply the same expected image cost as a uniform sample. When m of n days are positive, a uniform sample finds one with probability 1 − C(n−m,k)/C(n,k). For spacing, count the shifts that map at least one selected offset to a positive rank and divide by n. The split checks the first five ranks and applies the same spacing to the remaining ranks.

For a fixed block of L consecutive positive ranks on a circle, chosen independently of the random shift, the hit probability is **min(1, kL/n)**. The gaps are floor(n/k) or ceil(n/k). For L at most the smaller gap, the L shifts that place each offset in the block are disjoint across offsets. For L at least the larger gap, every shift hits. These cases exhaust integer L. No design can improve the worst block on a circle since any k chosen ranks cover at most kL of the n possible starts. Averaging over starts gives the bound even for randomized designs.

Two limits matter. On a line with known L, the optimal worst-block guarantee is min(1, k/floor(n/L)). Disjoint length-L blocks give the upper bound. Randomly choose up to k of the ranks L−1, 2L−1, … below n, adding spare dates if needed. Each length-L block contains such a rank. For scattered positives, spacing can perform worse than simple random sampling. With n=20, k=10 and positives at ranks 0 and 2, spacing hits half the time. Simple random hits with probability 29/38. In the full 2024 table spacing improves over simple random at 100 locations, loses at 27 and ties at 1,126.

## Use with a local backlog

Prepare a private CSV containing `location,day,scene`, one row per available image strictly after a documented trigger, through a fixed cutoff. Use opaque IDs and UTC dates formatted YYYY-MM-DD. Dates with several images count once toward the budget. The [selector](review_dates.py) needs only Python's standard library and reads no outcome labels.

```sh
python3 review_dates.py /path/to/inventory.csv --seed 20261221 > /path/to/review.csv
```

Choose and record a seed before inspecting labels. Retain the original inventory and results with the cutoff. The default keeps the first five and spreads five. Use `--early 0` to spread all ten. With at most ten available dates all are retained. A later inventory can change the sample. Preserve earlier decisions and explicitly list added observations.

To reproduce the historical comparisons, use [the pinned inputs](LABELS.md#reproduce) and run

```sh
python3 budget.py /path/to/mars.zip "$meta" > "$meta/budget.csv"
diff -u budget.csv "$meta/budget.csv"
python3 reserve.py /path/to/mars.zip "$meta"
python3 allocation.py /path/to/mars.zip "$meta"
python3 reconcile.py /path/to/mars.zip "$meta"
```

[Full panel](budget.py) · [After a trigger](reserve.py) · [Paired distributions](allocation.py). Both follow-up scripts report the 2023 sensitivity. The last command checks the timing of the matched subset. Location days count each image location once per UTC date. Neither elapsed review hours nor emissions are estimated. The annotated data come from [UNEP IMEO and Mateo-García et al.](https://doi.org/10.57967/hf/5879). The derived aggregates are shared under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
