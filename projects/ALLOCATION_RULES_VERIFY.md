# Second check: the bound holds, but it limits swings between shortfall and surplus, and only limits applied after the year

25 December 2026. A second AI session tried to break [ALLOCATION_RULES.md](ALLOCATION_RULES.md). No independent expert review. Nothing has been sent to anyone.

**The algebra survives. Several sentences around it did not.**

| Claim | Verdict | Reason |
|---|---|---|
| Bound c(2 − f)/f, and the b(E), s(E) form | **CONFIRMED**, premise understated | Output may change. Needs both sides limited, on realised emissions. Later-year updating can add up to 2cE a year for a one-off cut |
| Title: "surplus small" | **WRONG** | A surplus cap alone implies no bound |
| Sharpness: λ ≤ c(2 − f)/f, one line, 0.15, 0.09 to 0.21 | **CONFIRMED** | Derived by hand: E* = 0.96 of the balance value |
| China "sits exactly on this frontier" | **OVERSTATED** | Only its average across ±20% does |
| "The limit, not the coefficient, binds" | **OVERSTATED** | True for a uniform reward over the band; a larger coefficient raises ρ near balance |
| f = 2c/(λ + c): 33%, 11.3%, 5.8%; 2K/D = 0.0025 | **CONFIRMED** | These are average rewards |
| "Surplus must reach λf" | **WRONG** | The swing from shortfall to surplus must reach it |
| "Hands back allowances as emissions fall gives less" | **WRONG** | Sign reversed |
| Chongqing, N₂O row | **CONFIRMED** | Matches the Chongqing note |
| Chongqing, all gases: "0 beyond the limit" | **WRONG** | The lower of 100,000 t and 20% binds. Under 20%, ρ is ±0.2 |
| China row | **OVERSTATED** | 0.15(2r − 1) does not apply to steel |
| Korea row | **CONFIRMED**, wording fixed | Lines are "75% or less", "50% or less". Assumes free allocation, coefficients of 1 |
| Emission-weighted mean ρ = 0.15 | **CONFIRMED** | The plan sets allowances equal to emissions, so Σ(1 − r)E = 0. Needs all plants inside the band and a fixed balance value |
| "Under-reporting pays exactly ρ" | **OVERSTATED** | One year only; not for recognised Korean cuts, later allocations or output fraud |
| Korea fix: 0.97 against 0.50; "tax bands" | **CONFIRMED**, incomplete | It recovers much less: a closed site keeps 26% |
| Chongqing fix "keeps the aim" | **WRONG** | Adding pressure changes the aim |
| "The request most likely to be granted" | **UNVERIFIED** | No support; removed |
| The two cited papers | **UNVERIFIED** content | Both exist (Crossref). Read only in search results |
| Bound not in prior literature | **UNVERIFIED** | Not found in searches |
| Script numbers | **CONFIRMED** | Rerun; all match. The random search only tests the algebra |

## Corrections made

All rows marked wrong or overstated are corrected in the note, including the title. Added: a paragraph on what the proof needs, the price caveat, and conditions for steel, power and Korea. The script now checks the Chongqing limits and the weighted mean.

## The strongest objection an economist would raise

**Nobody needs the premise.** A regulator can keep bills small with a benchmark plus a transfer fixed before the year. That keeps ρ = 1, and the bound says nothing about it. The bound bites only on limits applied to realised emissions.

A second objection: ρ is counted in allowances. Under a binding total, a low ρ for everyone can raise the price and restore part of the signal. China's intensity rule has no fixed total, but this note does not model the price.

## Prior work

All of this was **read only in search results**.

- [Böhringer and Lange](https://econpapers.repec.org/RePEc:zbw:zewdip:909) (working paper): efficient schemes differ between open and closed systems.
- [Rosendahl 2008](https://ideas.repec.org/a/eee/jeeman/v56y2008i1p69-82.html): updating weakens the incentive at a given price.
- [Sterner and Muller 2008](https://link.springer.com/doi/10.1007/s10584-007-9281-0): updating distorts abatement and output.
- [Goulder and co-authors](https://nber.org/papers/w26537): China's rate-based design implicitly subsidises output. The summaries did not mention the 20% limit.
- Searches in English and Chinese on surplus and shortfall limits, the ±3% rule and the 20% limit found no statement of a bound on the average reward.

## How it was checked

- **Derived by hand** before running the script: the bound, sharpness, thresholds, weighted mean and reporting claim.
- **Compared** with the notes on Chongqing, its routes, China's incentives, Korea and its check, and other markets. Legal texts were not reopened.
- **Run:** `python3 -I allocation_rules.py`, all checks passed.
- **Not reached:** the full Goulder paper (host not reachable) and any journal text.

## Third pass: the sector-average section

25 December 2026. A third AI session re-derived the section added after the second check, with its own numerical script.

| Claim | Verdict | Reason |
|---|---|---|
| W ≤ c∫r\|g′\|dr | **CONFIRMED**, premises added | One curve n(r) for all plants, fixed output and balance value, g by benchmark allocation, continuous, zero at ends. Steps in n are fine |
| "What a whole sector can be paid" | **WRONG** | With the balance value recomputed, the sector gains nothing; W averages plants acting alone |
| Peak formula, 2c·g(1), 0.8c/σ | **CONFIRMED** | Optimum switches at the mode, also if skewed |
| Only pass-or-fail reaches it | **OVERSTATED** | Needs a strictly single-peaked spread. A flat one gives c(2 − f)/f, matching the per-plant bound |
| Table | One entry **WRONG** | 10%, coefficient 0.30: 0.20, not 0.21 |
| "Could double" (5%) | **OVERSTATED** | 0.150 to 0.286 |
| "No coefficient and no shape above 0.12" (20%) | **OVERSTATED** | Bell only: flat 0.09, Laplace 0.21. Plant-by-plant targets can pay 1 |
| Under-reporting | **CONFIRMED**, near balance only | |
| Own effect 1 − share | **CONFIRMED** for plants in an all-in-band sector | Exactly 1 − w·r̄, where r̄ is the owner's emission-weighted r |
| Sector gains nothing | **CONFIRMED** | In net allowances, apart from rounding of the balance value |

**Changed:** the section's text and the 0.21 entry; conditions on the own-effect sentence; checks for the flat and Laplace cases in the script. INCENTIVES.md was not edited.
