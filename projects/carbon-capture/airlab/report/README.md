# Reproduce the decision package

This is an ordinary-air study. All new numerical results are simulations, derivations, scenario comparisons, or reanalyses of public observations. The [brief](../Air-lab.pdf) links to the public research notes. For interactive cost and power edits, download [regions.html](../regions.html) and open it locally. Its computation and data are embedded. Local documentation links need the accompanying folders.

## Offline checks

Keep `airlab` next to [sky](../../sky/README.md). Prices, climate inputs and simulated trajectories are frozen in the repository. The standard-library postprocessing below works from the airlab directory. Run in a copy to preserve the original tables.

```sh
(cd globe && python3 -B money.py)
(cd service && python3 -B refrigeration.py same.csv ../compact/annual.csv && python3 -B robust.py && python3 -B ports.py)
python3 -B report/build.py
python3 -B molecular/analysis.py
python3 -B neighborhood/ladder.py
python3 -B ring/result.py
python3 -B ring/dft.py
```

The [synthetic assay](../bench/README.md) has separate blank templates for measured traces. Never mix the two sources. The regional calculator uses service/costs.csv for the matched kinetic and seal-water cases. It excludes off-spec receiver rows and disallows a priced result below 74.5% after finishing. Personal edits reprice operating conditions only. The comparison table retains the original price and grid values. A blank net unit price means nonpositive removal or an unqualified case.

Use ReportLab 5.2.0 for `python3 -B report/brief.py` with licensed Arial Unicode, Arial Bold, Georgia and Georgia Bold TTF files under RGW_FONTS or the default macOS Supplemental fonts directory. No font files are distributed separately. For [partial compression](../globe/DELIVERY.md), use `cd globe` and `python3 -B delivery.py` with CoolProp 8.2.0. The prices and results in the PDF are intentionally rounded. All threshold decisions should use the formulas and unrounded data.

## Evidence boundaries

* [Climate](../globe/README.md) records actual NASA POWER query URLs, vintages and transformations. [Energy prices](../worldpower/sources.md) have different dates and industrial definitions. [Grid](../worldgrid/NOTICE.md) includes attribution and modifications under CC BY 4.0. Weather and tariff coverage do not establish a physical installation.
* [Plant](../plant/METHOD.md), [cost benchmark](../costbase/README.md) and [manufacturing](../factory/README.md) define the cost boundary. Upper and lower scenarios vary several assumptions together. They are not probabilities. A different material or end product needs a new process simulation.
* [Globe](../globe/README.md) implements the original four-arm comparison. [Lift](../lift/README.md), [compact](../compact/README.md) and [service](../service/README.md) are later engineering changes. Every raw annual simulation can be regenerated using a C++17 compiler and the local sky sources. Some trajectories ran in parallel. Match on site, policy and model rather than CSV line order.
* [Molecular calculations](../molecular/README.md) list the [environment](../molecular/requirements.txt). The 1,732 starts, 24 selected quantum structures, 432 fixed-pair starts, 54 reverse starts, 198 shared-ring starts and nine completed shared-ring electronic checks have different levels of theory. Only reported states enter the respective comparisons. The hydrated G moving-grid frequency checks and additional pinned-pair DFT relaxations were incomplete at close. No incomplete Hessian, single-point fragment or unconverged geometry was used to assert a free energy or ambient capacity. The [paired-site inequality](../neighborhood/README.md) uses the dry endpoints alone, with lower-level vibrational corrections and a stated hydration model.
* No external submission, purchased measurement, real material, safety qualification, life-cycle certification, field trial or expert sign-off was performed. The results can reject assumptions and specify a laboratory or supplier question. Only a measured and repriced process could support a procurement decision.
