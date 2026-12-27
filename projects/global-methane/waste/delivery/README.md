# Can an external sensor confirm that a pump moved liquid?

**Reject a stand-alone discharge alarm.** A three-second vibration signature improved recognition on a single clean-water bench. On the other mounting, one direction of transfer caught only **5.2%** of high-flow observations. Even on its own bench it missed every window at a nominal 1,725 L/h. There were no stopped-flow trials, so sensitivity to a failed pump is unknown.

The proposed maintenance use is a second observation alongside a cycle log such as the [QED Xact Count](https://www.qedenv.com/media/akgdbqrs/95416-xact-count-cycle-counter-manual.pdf#page=3). A pulse and a confirmed volume are different observations. The [drawdown comparison](../drawdown/) gives no basis to turn a restored liquid flow into methane revenue. Do not connect this prototype to equipment, a safety system, or a dispatch queue.

## What actually ran

[Streaming C++](signature.hpp) · [Host replay](replay.cpp) · [Per-flow scores](results/held.csv) · [Matched RMS](results/rms.csv) · [Excluded files](results/exceptions.csv)

Same test rates, training split, valid frames and weights. Each cell is the percent correct in the low / high band. Invalid windows count against performance.

| Test bench | Rates below / above cutoffs | Local RMS | Local signature | Signature trained on the other bench |
|---|---:|---:|---:|---:|
| Micro | 18 / 19 | 96.89 / 79.72 | 97.65 / 84.79 | 98.76 / 5.20 |
| Macro | 4 / 5 | 46.80 / 95.84 | 96.34 / 98.88 | 19.83 / 99.76 |

* Local testing withholds every recording at the tested nominal flow. Cross-testing trains on the other bench only. Use 0 < low ≤ 400 and 1,600 ≤ high ≤ 3,200 L/h. All 135 qualifying recordings, including the former anchor rates, enter the matched comparison. Average over frames within recording, recordings within flow, then flow settings within class. These are exploratory cuts and feature choices on two known benches. The many frames share hardware.
* At 100 Hz, accumulate the squared change in each axis at lags 1, 2, 3, 4, 5, 6, 8 and 12 samples using a circular buffer. Divide by twice the pair count, then apply log(1+x). Fit a linear discriminant with equal class weights and 25% diagonal shrinkage. Compare with a single log(1+RMS) feature using pooled energy after removing three axis means per second. This comparison isolates the extra features.
* The earlier [two-anchor test](results/rates.csv) chooses a single rising feature from two named files and excludes both calibration rates. A 2-of-3 vote on disjoint one-second blocks leaves ambiguous calls unclassified. It called 42.66% of macro low-flow windows high and identified only 52.23% of micro high-flow windows. Its single-threshold total-energy comparator and transfer test use those same anchor exclusions.
* The parser verifies integral microsecond stamps, three acceleration fields in 0.01 m/s² units and complete blocks. Discard a full 3 s decision on an invalid block. The 5–15 ms timing, 970–1,010 ms span per 100 readings and absolute acceleration below 30 m/s² are replay filters. The 32-bit clock difference wraps by design. There is no inference on partial tails.

## Source and reproduction

Francisco Villa, Cherlly Sánchez, Marcela Vallejo, Juan S. Botero-Valencia and Edilson Delgado-Trejos, [Data 6, 100 (2021)](https://doi.org/10.3390/data6090100), [OSF 4VKFW](https://doi.org/10.17605/OSF.IO/4VKFW), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We extracted the [catalog](series.csv), checked the files and generated new summaries. The authors measured fixed cold-water rates with a BNO055 on flow-meter test plumbing, including PVC pipes and brass unions. The paper reports 80 rates. The filenames encode 61 distinct micro and 59 macro settings. We use the latter labels only when the first line agrees. Nine header conflicts and seven byte duplicates leave 366 of 382 files. No raw traces are bundled.

Use Python 3.12 with NumPy, curl and a C++17 compiler. Run from this folder. Use a fresh scratch directory. Downloads total 261,673,491 bytes and can resume.

```sh
python3 -B -m unittest -q
work=$(mktemp -d)
c++ -std=c++17 -O2 -Wall -Wextra -pedantic replay.cpp -o "$work/replay"
python3 fetch.py "$work/raw" --catalog series.csv
python3 audit.py "$work/raw" "$work/replay" "$work/cache" "$work/results"
python3 signature.py "$work/raw" "$work/replay" "$work/cache" "$work/results"
"$work/replay" "$work/raw/micro/1725a.txt" history "$work/cache/micro.weights"
```

The last command checks streaming inference using a full-fit debugging profile. Its last column codes invalid, low and high as 1, 2 and 4. Never score that training profile as a holdout. On M200A and 1725a, all 168 complete replay decisions matched the Python arithmetic for each classifier. The tests also exercise malformed input, clipping, resets, rollover, timing gaps and both classifiers.

**Next physical test.** Use guarded clean-water rigs, blind the evaluator to the weighed discharge, withhold whole mounts and compare with the existing cycle log. Include stop, partial delivery, nearby equipment running, sensor remounting and a known-volume reference. Report missed events, false investigations per shift and net crew time against the existing log. Require an independent repeat before considering service use. No methane savings are assigned.
