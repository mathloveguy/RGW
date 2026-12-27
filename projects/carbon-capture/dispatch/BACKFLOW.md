# Can one uninterrupted passage replace all separators?

[Analytical condition](AXIAL.md) · [Calculation](backflow.py) · [Gas solver](backflow.cpp) · [Results](backflow.csv)

**The $5.379/t bed loses most of its recovery margin when the contacts are joined.** At the stipulated gas diffusivity a continuous passage at the same feed dose removes about 57% of CO₂ entering the bed. That is before final drying losses. The 12 isolated mixed contacts giving 95.03% net delivery are physically different. Treating them as numerical subdivisions of a simple bore would change the answer.

## A favorable redesign

Remove the interstage plates and allow the entire remaining gas volume after ports, manifold and any rinse stub to be divided anew between active pores and straight bores. Keep the design's effective uptake diameter, mass, temperature and time window. Use the [lower response-time bound](LATTICE.md) for a circular cell, favoring larger passages. Vary the pore share between 1% and 99% of this gas space and select a large diameter by interval search. Hold the previous port routing fixed even as the internal geometry changes.

For the low-cost case this grants a bore diameter of 0.787 µm. Put all 306 Pa of available passage pressure into nominal round-bore friction. Combining Δp = 32 μ u L/d² with Pe = u L/D gives Pe = 0.0205. The [necessary condition](AXIAL.md) for this dose is 1.174. Matching even that value by pressure alone asks for about 17.5 kPa in this linearized model. Grant the first 1,000 Pa free of additional charge and use 65.7 m³/s at 70% fan efficiency. The extra electricity would be **$0.81/t**, above the $0.46/t margin even before purchasing the fan. This is a scale estimate. Gas compression and isotherms need recalculation at such a pressure change.

## Solve for outlet concentration instead of imposing recovery

Use quasi-steady spatial fluxes at each cold time step with the model's proportional water uptake. In the [notation of the bound](AXIAL.md), the face after cell i has

    Jᵢ = [(B + Kᵢ) yᵢ − Kᵢ yᵢ₊₁] / [1 − (1+Z) yᵢ]
    Kᵢ = U / (Pe × center spacing in normalized length).

Impose the inlet flux F and set K to zero at the exit. This uses upstream convection and centered diffusion. Require each incoming minus outgoing flux to equal that cell's mass-weighted uptake divided by the time step's inlet dose. The same order-30 Hill response, temperature-dependent exponential update, heat limit, hot unloading and heel return apply. Solve the coupled balances with a tridiagonal Newton step and residual backtracking. Iterate whole cycles until the change in loading is below 10⁻⁷ mol/kg. Abort on failed convergence or carbon residual above 10⁻⁶. Rounded zeros in the table are finite numerical residuals.

* At the nominal pressure, 12 and 48 cells give 1.82492 and 1.82497 mol/kg against 3.06145 required. A separate reverse flux calculation, shooting from trial outlet concentration to match the inlet, also gave 1.82497 at 48 cells. The earlier analytical bound is conditional on the exit staying sufficiently lean to meet recovery. Once recovery is allowed to fall, uptake can exceed that conditional ceiling.
* Making dispersion negligible (Pe = 10⁷) at 12 cells restores 3.06245 mol/kg. At 96 cells the same dose gives only 2.97884. Physical mixing inside each of the twelve contacts matters even with no exchange upstream. The coarse result is not a converged plug-flow prediction.
* Reducing feed per kg by 10% would require 11.1% more solid at unchanged throughput. On a 48-cell grid a crossing near Pe = 92 is found by bisection. Keeping head fixed and raising only the radial solid diffusion coefficient to allow a bigger bore at the same uptake time would require a multiplier about 4,500 at that crossing. This is a sensitivity of the model. No monotonicity theorem, material or recalculated plant price follows.

All `original_*` fields, the analytical bound and the fan sensitivity refer to the original dose. The `resized` row reports the lower-dose result at nominal Pe and a separate crossing if bracketed. A cold-feed removal fraction is upstream of the membrane train and any product rinse. Use measured dispersion and pressure drop across a real coupon before applying this model to a plant.

For the widened and rinsed [face design](FACES.md), recovering the assigned link and face space raises the selected continuous diameter to 5.58 µm. The assigned pressure gives Pe = 1.058, below the necessary 1.205. The 48-cell calculation removes **63.8%** on the conditioned feed, before the rinse. Lowering the dose per kg by 10% puts the model crossing near Pe = 134. The corresponding solid coefficient multiplier of 126 is smaller than in the original bed but still unsubstantiated. In this test the original thermal rate ceiling and geometry outside the active passage are retained.
