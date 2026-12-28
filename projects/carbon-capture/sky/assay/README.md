# Can a wet uptake measurement distinguish the two targets?

[Supply calculation](sizing.py) · [Limits](limits.csv) · [Material hypotheses](../materials/README.md) · [Protocol](../proposal/README.md)

**Separate the uptake-rate measurement from the 10 g pressure test.** Even capturing every entering CO₂ molecule, a 10 g sample supplied at 7.56 actual L/min needs at least 101 minutes to reach half the 7269 target loading from zero, or 95 minutes for 218. The assumed intrinsic half-times are 5.29 and 9.45 minutes. The coupon flow cannot resolve them from bulk uptake time alone.

## Why smaller samples help only part of the problem

Take 25 °C, 100 kPa, 80% RH, 420 ppm CO₂ in the dry gas. Per actual litre the inlet contains 0.016513 mmol CO₂ and 1.023 mmol water vapor, from [the vapor pressure relation](../amine/vapor.py) and the ideal gas law. Let m be dry grams, C and W the equilibrium loadings in mmol/g, F actual L/min, c inlet CO₂ in mmol/L, k the intrinsic first-order rate per minute and δ the tolerated fractional initial depletion. For a step from empty to a constant boundary concentration, the initial absorption rate is k C m. A necessary flow condition for that approximation is

    F ≥ k C m / (δ c).

It assumes perfectly contacted inlet with no diffusion limitation, negligible gas holdup and no prior inventory. It does not guarantee that depletion, temperature excursions, channeling or pressure loss are acceptable. At that minimum flow over n half-times, the incoming CO₂ is C m n ln(2)/δ. The signal of interest, net carbon divided by incoming dry gas, is at most

    x δ (1 − 2^(−n)) / (n ln 2),

where x is the dry inlet fraction. It is independent of sample mass and intrinsic rate. More flow further dilutes the signal. The equivalent wet-basis water signal is bounded by x (1 − y) δ (W/C) / (n ln 2) if the net water inventory rises by at most its full equilibrium loading, where y is the inlet water mole fraction. Pre-humidifying the sample can make the signal smaller still. These are flow-normalized integrals. A difference in two displayed concentrations without a flow correction need not equal them.

## Measurement budget

Use a 50 mg supported sample, δ = 0.10 and n = 5. The five half-times are a rate window only. Even an ideal first-order response reaches just 96.875% at the end. Extend the equilibrium determination until separately measured stability and mass closure support it.

| Target | Minimum actual L/min | Window, min | Dry CO₂ signal | Maximum wet water signal | Error for 10% of that water |
|---|---:|---:|---:|---:|---:|
| 7269 | 9.96 | 26.47 | 11.74 ppm | 2.26 ppm | 0.226 ppm |
| 218 | 5.24 | 47.26 | 11.74 ppm | 8.09 ppm | 0.809 ppm |
| 6532 | 2.57 | 53.93 | 11.74 ppm | 27.97 ppm | 2.797 ppm |

These water allowances refer to combined molar-balance error expressed per mole of wet feed. They are **not** single-sensor accuracy limits or percent RH. With water making up about 2.54% of the feed, a roughly 9 parts-per-million *relative* discrepancy in the two integrated water throughputs consumes the first allowance. A small specimen reduces flow, cost and hazard. It does not improve that fractional subtraction.

The equilibrium 7269 target corresponds to 5.526 mg of CO₂ and 0.432 mg water on 50 mg dry medium. If water is inferred by subtracting carbon mass from total mass gain, even a perfect balance requires relative CO₂ error below 0.782% to resolve 10% of the water. A real instrument also has drift, buoyancy, temperature, sample loss and blank errors. On 218 the corresponding amounts are 5.196 mg CO₂, 1.457 mg water and 2.80%. This makes 218 an attractive first discrimination test if its extra energy and uncertain lifetime can be tolerated.

## First measurement to request

1. Record independent dry mass, support fraction, initial conditioning, oxygen content, humidity and the complete pressure, temperature and delay history. Establish a traceable gas and water inventory blank with an inert specimen of comparable displacement. Resolve tubing condensation, entrainment, buoyancy and outlet analyzer delay. Keep **both** species on the same specimen.
2. Identify a rate from several inlet steps with the flow and sample mass varied. Verify that the corrected rate ceases to change when external transport is relaxed. Fit an energy balance simultaneously. Repeat with wet air, on reversal, and with time-varying measured inlet data. If supply dominates, report an apparent rate for that apparatus.
3. Measure equilibrium loading independently of the short transient. Reconcile absolute water and carbon uptake against separately integrated release, condensate, retained inventory and gravimetric change. A purge may carry carbon and water. Include its entire inventory and a matched blank. Do not subtract calibrated dry uptake measured on a different lot.
4. Use conservatively bounded simultaneous results in the [screen](screen.py) below. The economic hypothesis still needs fitted affinity, heat, rate, aging, pressure and cost measurements. Stop before the vacuum test if accounting or safety is unresolved.

### Offline material screen

Copy [the blank input](samples.csv) into a separate run directory. Each row represents a separately prepared specimen and a unique sample ID. Keep one material and one clearly identified lot per group. Use mol/kg on a dry, complete-medium basis and minutes for the fitted time. Supply lower and upper bounds after blank, condition and measurement uncertainty. Conditions must be reviewed against the 25 °C, 80% RH, 100 kPa, 420 ppm dry target with oxygen. Enter YES in reviewed only after confirming comparable conditions, independent species closure and an identifiable intrinsic rate. The program cannot verify the review.

```sh
python3 -B sizing.py
python3 -B screen.py /absolute/run/samples.csv /absolute/run/new_screen.csv
```

The screen compares every specimen in a group using unrounded properties from [the response table](../materials/joint.csv). At least two separately prepared specimens are required here as a minimum replication check. A group clearing C, W and half-time receives a request to fit the rest of the response. A clear miss flags a difference from the exact target at this condition. Mixed and overlapping intervals or incomplete review give a hold. This does not exclude a different successful material response.
