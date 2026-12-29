# A testable moisture-swing material model

[Decisions](README.md) · [Equilibrium](contact.py) · [Hourly balance](fibre.py) · [Results](fibre.csv) · [Sensitivity](timing.csv)

## What has been measured

Use commercial Fiban A1, a polypropylene fibre with styrene and divinylbenzene grafts bearing fixed quaternary ammonium groups. In the carbonate form, a dry capture mechanism is conversion of one CO₃²⁻ to two bicarbonates by CO₂ and water. The local state of water at the charged sites can change the equilibrium. The measured 1.68 equivalents of charge per kg correspond to 0.84 mol carbonate/kg.

Follow [Guzzo, Wade and Schulze, Chemical Engineering Journal 514 (2025), §§2–4, Tables 1, 3, 4](https://pure.mpg.de/rest/items/item_3654004_3/component/file_3654631/content#page=6) for the reference medium. Their pretreatment used a 1 M NaCl flush then 0.5 M Na₂CO₃ exchange. Record dry mass, exchange capacity, retained salt and rinse history on a new sample. Their 3.35 g in 9.0 cm³ implies 372.22 kg/m³. The reported 58.6% void is estimated from polymer density. Microscopy indicated 30–45 µm fibres. A gas flow of 85 mL/min in a 1.07 cm ID tube implies about 0.01575 m/s. This is a velocity comparator only. Transfer from a 10 cm long packed bed to a 1 mm sheet is unverified.

[Supporting information, Tables S5–S6](https://ars.els-cdn.com/content/image/1-s2.0-S1385894725038586-mmc1.docx) · [Local transcription](../../../sky/moisture/fiban.csv) · [Prior thermodynamic check](../../../sky/physics/HUMIDITY.md)

The published measurements include CO₂ **uptake** steps in humidified nitrogen. At 25 °C and 15% RH, the 409 ppm point is 0.8168 mol/kg. At nominal 80% RH the last measurements are 0.364 at 57,527 ppm (25 °C) and 0.3382 at 57,364 ppm (45 °C). One wet condition is labelled 76% in the experimental design. Follow the nominal 80% fits, and measure the actual local RH in any replication. The paper's final hot, humid purge used zero feed CO₂. No discharge at several kPa CO₂ is established. The following reconstruction is conditional on reversibility, composition transfer to air and a common dry mass basis.

## A joint response that can be falsified

In mol/kg with p in Pa, use the rounded Toth and GAB fits of the [paper](https://doi.org/10.1016/j.cej.2025.163024). Let a be fractional RH and F the integrated carbon response. B is a potential whose derivative in ln a is the zero-CO₂ GAB loading.

    q(p) = Q b p / [1 + (b p)ⁿ]^(1/n)
    F(p) = ∫₀ᵖ q(s) d ln s
    B(a) = m ln[(1 + (b′ − 1) k a)/(1 − k a)]

| °C | Dry Q, b, n at a = 0.15 | Wet Q, b, n at a = 0.80 | GAB m, b′, k |
|---:|---|---|---|
| 25 | 0.82, 3.30, 1.00 | 0.40, 0.70, 0.38 | 6.1, 8.2, 0.76 |
| 45 | 0.65, 3.30, 0.82 | 0.40, 0.20, 0.41 | 4.9, 5.27, 0.55 |

Take u = ln(p/1 Pa), v = ln(a/0.15), H = ln(0.80/0.15). A common stable equilibrium potential Ψ in these coordinates has gradients equal to the CO₂ and water inventories, and is convex. This follows by maximizing u c + v w minus the scaled free energy over admissible states with conserved background composition. On humidity branch j the potential is B(aⱼ) + Fⱼ(p), up to one shared constant. A supporting plane at the dry state (pᵈ, 0.15) evaluated at the wet state (P, 0.80) requires

    wᵈ ≤ [B(0.80) − B(0.15) + Fw(P) − Fd(pᵈ) − qd(pᵈ) ln(P/pᵈ)] / H.

At pᵈ = 42 and P = 5,000 Pa, the water ceilings are **3.3512** at 25 °C and **1.0648** at 45 °C. The zero-CO₂ fits at 15% RH give 3.5347 and 1.7171. This difference can be tested directly. The [integration](support.csv) uses 32 log units at 0.001 spacing by midpoint rule. The Toth extrapolation below the lowest CO₂ points materially affects the result. A [second test](CUTS.md) dispenses with that extrapolation.

For an explicit completion, choose dry wᵈ = 0.90 or 0.55 times the 15% zero-CO₂ loading at 25 or 45 °C, respectively. This assigns 3.1812 and 0.9444 mol/kg and increases the water that must be circulated. For 0 < p ≤ 5,000 Pa and 0.15 ≤ a < 1, set

    Ψ(u,v) = max{ B(a) + Fw(p), B(0.15) + wᵈ v + Fd(p) }.

Both functions are convex in (u,v). At zero CO₂, B dominates since its initial slope exceeds wᵈ. At 15% RH the dry term wins because qd ≥ qw for positive p. In these fits Q, b and n are each larger on the dry branch and q increases in all three parameters. At 80% the wet term wins throughout the stated pressure range. The maximum Fd − Fw occurs at 5,000 Pa, where the [dry support check](support.csv) leaves 0.157 and 0.091 mol water/kg of margin. The gap only grows at higher humidity. A linear combination of the two potentials interpolates between the temperature knots and preserves convexity at fixed temperature. It does not enforce the calorimetric properties of the actual material.

This construction predicts a sharp [transition](transition.csv) at **57.34% or 53.62% RH** at 42 Pa CO₂, at 25 or 45 °C respectively. The branch change displaces about 10.20 or 8.24 waters per carbon released locally. A smooth measured response or shifted transition can reject this completion even when the two endpoint fits survive. The form is a witness for mutual consistency and a falsifiable hypothesis. The chosen dry water values, jump, temperature interpolation and kinetics are all unmeasured.

**Evidence against a simple closure.** In §4.4 the order of wetting and CO₂ addition changed the measured water response, and little displacement was apparent near 150 ppm at 25 °C and 15% RH. A second [joint potential](WETPATH.md) incorporates the large measured wet water displacement. The difference in operating cost between the two illustrates why water and carbon must be measured together on the intended cycle.

## Chronology and material balances

The [common panel](../../globe/PLAN.md) supplies paired T, RH and total pressure for 8,760 UTC hours per year. A slot requires a dry hour at 25–45 °C, RH ≤13%, then immediately a wet hour at 25–45 °C. Wet water comes from purchased liquid. The inlet margin allows two percentage points before the 15% material state. Local saturation gradients could still prevent that state. No CO₂ gain is assigned for drying below 15%. The first available slot wins, both hours are consumed, and all waiting time counts against annual productivity. This maximizes equal-length non-overlapping slot count for a known trace. It assumes short-term forecast knowledge and no changeover time.

Let x = 420 ppm dry, P be local total pressure and pₛ(T) [saturation pressure](../salt.py). Use depleted dry p = 0.20 x (P − 0.15 pₛ) for end loading. This often extrapolates below the first 25 °C data point of 123 ppm. Wet equilibrium is the larger of the 5 kPa fit and the interpolation of the final wet observations. Capture 80% of the dry feed carbon and approach each equilibrium endpoint by α = 0.90. In mol/kg with c₀ = 0 initially and retained carbon carried to the next event,

    c_loaded = c₀ + α(qd − c₀)
    gross = α(c_loaded − qw)
    c_next = c_loaded − gross
    dry inlet carbon = (c_loaded − c₀)/0.80
    Y = gross − 5000 V/(R Twet).

Trapped CO₂ is lost on reopening. An initial empty carbon inventory prevents startup credit. For the 1 mm flat layer V = 0.586/372.22 m³/kg. Final residual carbon stays in the bed. Charge new liquid for wet minus dry uptake plus stranded headspace vapour, and return overhead condensate. The first flat dry step draws its initial water from inlet air. [The replay](replay.py) checks both annual inventory balances. For gas quality count every residual air molecule after reducing dry inert partial pressure to 1 kPa. Each dry discharge must be ≥99.5% CO₂ in the collected batch. Annual Y divided by incoming CO₂ must reach 74.5%. Bulk purity does not guarantee instantaneous purity or removal of trace gases.

With liquid drainage during wet isothermal compression and 25 °C for the [final pure-fluid step](../../../sky/physics/fluids.csv), the electricity sensitivity in kWh/t is

    [61.991 + 15.6466(Twet/298.15){ln(101325/pC) + (pw/pC) ln(pₛ/pw)}]/0.70.

The flat case uses pC = 5,000 Pa and pw = 0.80 pₛ. The vapour term represents compression to saturation and continuous condensation thereafter, granting final water polishing. Charge 5 Pa at 65% fan efficiency on the actual humid gas volume and P V(1 − s + s ln s)/0.50 J/kg per air evacuation, s = residual air pressure/P. The latter pure-air proxy omits desorbed water and carbon losses during pumpdown. A separate [geometry calculation](PLEAT.md) changes pressure, void volume and inlet flow together.

Use [electricity at $85.10/MWh](../../energy/README.md), water at $1/m³, dry media at $0.30/kg every five years and $5/m² of inlet face charged at 7.5% annual capital recovery plus 2% maintenance. Water and hardware rates are optimistic comparisons. The material price is a test budget, not a quote for this fibre. Land, pressure shells, labour, heat service, active cooling, disposal, polishing, losses and storage must be assessed separately.

## What limits transfer

[Timing sensitivity](timing.csv) uses the same first-fit chronology for longer dry slots. Every dry hour must meet the weather limits. Flow and equilibrium are evaluated at the last dry hour and flow is spread over the duration. These variants test scheduling, not transient mass transfer. In 2025 the inventory criterion accepts 13, 9 and 1 points at one, four and sixteen hours of uptake, respectively. Riyadh falls from 1,315 to 460 to 52 cycles and the flat component cost rises from $115.75 to $284.50 to $2,078.78/t. Allowing 15% inlet RH gives 1,615 cycles there but removes the local humidity margin.

A one-hour 90% approach requires a lumped first-order rate ≥0.000640/s if the equilibrium is fixed from the start. Water moving through a bed and competing for sites can invalidate this approximation. For an initial thermal check use 45 kJ/mol water desorbed and 60 kJ/mol CO₂ captured, with gas heat capacities 29.1 and 33.6 J/mol/K. Compare adiabatic bulk exit temperature to the minimum needed for 80% RH at exit moisture. Even this permissive condition fails in 284 Riyadh dry hours. Air locally equilibrated at 15% can be much harder to maintain. See [heated operation](PREHEAT.md) for a distinct isothermal heat service sensitivity.
