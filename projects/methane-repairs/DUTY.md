# Can idle tests predict lower leakage over a working year?

**For one engine, the answer depends on which hours and readings count.** In the [2000 Southern Research Institute and EPA verification](https://archive.epa.gov/nrmrl/archive-etv/web/pdf/sriusepaghgvr08.pdf#page=28), the modified rod on Engine 802 leaked less natural gas at idle and more when running in each of three matched observations. The rods differed, so the comparison cannot establish a repair effect.

## Reconstruct the comparison

Use [Table 3-1](https://archive.epa.gov/nrmrl/archive-etv/web/pdf/sriusepaghgvr08.pdf#page=28) and [Table 3-2b](https://archive.epa.gov/nrmrl/archive-etv/web/pdf/sriusepaghgvr08.pdf#page=33). Match Phase II readings on date and recorded service hours of both sets of seals. The unit is standard cubic feet of **natural gas** per minute (scfm). Positive differences mean the test rod leaked less.

| Date | Service hours | Idle, control minus test | Running, control minus test |
|---|---:|---:|---:|
| 22 Sep 1999 | 1,527 | 0.318 − 0.025 = +0.293 | 0.35 − 0.45 = −0.10 |
| 7 Dec 1999 | 2,885 | 0.287 − 0.030 = +0.257 | 0.39 − 0.56 = −0.17 |
| 25 Jan 2000 | 3,597 | 0.349 − 0.014 = +0.335 | 0.35 − 0.46 = −0.11 |

For idle share $f$, the matched mean difference is $0.295f-(0.38/3)(1-f)$ scfm. It changes sign at 30.04% idle. Using all 13 idle and 11 running readings in Phase II gives +0.36008 and −0.12000 scfm, with a crossover at 25.00%. The two samples weight dates differently.

| Source of eligible hours | Idle | Running | Idle share | Matched, scfm | All Phase II readings, scfm |
|---|---:|---:|---:|---:|---:|
| Appendix B, 15 Jul 1999–27 Jan 2000 | 989.9 | 3,292.3 | 23.12% | −0.0292 | −0.0090 |
| Appendix B, Phase II from 21 Sep | 823.9 | 2,008.1 | 29.09% | −0.0040 | +0.0197 |
| Table 3-6, Feb 1999–Jan 2000 | 3,336.2 | 4,930.1 | 40.36% | +0.0435 | +0.0738 |

[Appendix B](https://archive.epa.gov/nrmrl/archive-etv/web/pdf/sriusepaghgvr08.pdf#page=63) reconciles to its printed totals after excluding testing, out-of-service hours and unassigned time. Engine 802 has all zeros on 9 August. [Table 3-6](https://archive.epa.gov/nrmrl/archive-etv/web/pdf/sriusepaghgvr08.pdf#page=39) covers a different period. We apply the same rate estimates to each mix as a sensitivity test. The rows overlap.

## What limits the result?

- [Table 2-2 and p. 2-11](https://archive.epa.gov/nrmrl/archive-etv/web/pdf/sriusepaghgvr08.pdf#page=23) give nominal detection limits of 0.01 and 0.12 scfm based on methane calibration. The three pairs exceed the applicable thresholds. A separate idle reading on 8 December is a half-limit substitution of 0.005. Varying it from zero to 0.010 changes the all-readings Phase II result by at most 0.00012 scfm.
- At Phase II hours, perturbing each printed rate by half its last place moves the matched result by up to 0.00738 scfm, enough to cross zero. If each difference was itself rounded from unrounded rates the bound is 0.00369, just short of crossing. Neither calculation includes instrument or sampling uncertainty.
- Idle and running conditions differ. Matching service hours cannot equalize pressure, throughput or rod condition. [The authors, p. 3-5](https://archive.epa.gov/nrmrl/archive-etv/web/pdf/sriusepaghgvr08.pdf#page=31) observed the opposite running result for Engine 801 and judged the apparent penalty for 802 inconclusive. Their Case 1 assigns no running penalty. We have no basis to replace that decision with a measured annual methane saving or loss.

Run [`python3 projects/methane-repairs/duty.py PATH_TO_EPA_PDF`](duty.py) with Poppler's `pdftotext` available. The script validates the archived PDF, extracts the rates, checks the matched rows and totals the schedule. This AI reanalysis concerns a paired technology trial. A repair study still needs dated return to service, matched operating conditions, a measurement limit and a credible alternative without intervention.
