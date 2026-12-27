# Could water prevent release?

[Decision](README.md) · [Data](DATA.md) · [Pressure](CYCLE.md) · [Paired dryers](TANDEM.md)

**Yes in some models. One mixed mass measurement is insufficient to infer the pressure.** The following are deliberately different hypotheses about water association. None has been validated at 140 °C in a wet pressurized bed.

## A controlled comparison

Take the same rich charge as in the 9 bar, 600 s hold case, with 1.63984 mol CO₂ and 1.39989 mol water per kg solid and 2.125 L/kg gas space. Here the thought experiment heats a closed charge to 140 °C first and only then withdraws equilibrium gas at 140 °C down to the indicated backpressure. This isolates the equilibrium uncertainty from ramp kinetics. The retained water can exceed fresh water per cycle.

| Water model | Total pressure before flow | CO₂ delivered to 9 bar | CO₂ delivered to 10.5 bar |
|---|---:|---:|---:|
| Independent sites | 16.42 bar | 0.731 mol/kg | 0.590 mol/kg |
| Associated, 35 kJ/mol | 7.14 | 0 | 0 |
| Associated, 47 kJ/mol | 8.67 | 0 | 0 |
| Associated, 60 kJ/mol | 12.47 | 0.713 | 0.476 |

The last three match the same [15% CO₂ humid-minus-dry mass, 99.8 g/kg at 40 °C](DATA.md#evidence-for-dmpnmg₂dobpdc). In each, the modeled water loading is 5.539 mol/kg and accounts for nearly all the gain. This partition is a hypothesis. A higher association heat at fixed cold equilibrium causes a larger fall in affinity on heating. The high-pressure release is an equilibrium calculation for a particular charge, not a sustainable working capacity.

**A withheld check fails.** In [Milner SI Figs. S32–33](https://ndownloader.figshare.com/files/9320071#page=32) the approximate humid-minus-dry mass differences at 40 °C are 84 g/kg in 5% CO₂ and 180 g/kg in nominal pure CO₂. The m = 3, ν = 2 model gives about 102 and 100. A thermal ramp may lag equilibrium. Do not select a binding energy or assign a probability of success from these fits.

## Model and checks

[linked.py](model/linked.py) preserves both dry CO₂ branches and the unary water curve. In the first CO₂ branch only, replace pC by pC exp(δ), where

    b(T) = b40 exp[H/R (1/T − 1/313.15)]
    δ = (m/ν) ln[1 + (b pW)^ν]
    θ = (b pW)^ν / [1 + (b pW)^ν].

Add m θ times that branch's CO₂ loading to water uptake. This yields the same cross derivative of CO₂ with log water pressure as water with log CO₂ pressure. The model does not assert a measured complex stoichiometry. Fit b40 at 0.15 bar CO₂ and 0.013 bar water. At m = 3 and ν = 2, b40 = 137.06/bar. Vary shape, binding and starting moisture in [518 fixed-charge calculations](results/linked.csv).

Add ideal gas holdup to both loadings. Solve for closed partial pressures by nested bisection. During blowdown dNC/dNW = pC/pW. Differentiate the two inventory equations and integrate in total pressure by fourth-order Runge–Kutta, refining at water curve corners. Check the outlet integral against the two end inventories to 0.00001 mol/kg. A separate AI calculation without the derivative method reproduced both the 47 and 60 kJ/mol controls by finite gas withdrawals.

## Repeat with the wet inlet

[coupled.py](model/coupled.py) couples both species during adsorption. Associated water relaxes with chemical CO₂. Only unassociated water uses the assumed separate rate. Heat the resulting mixed charge and use the same equilibrium withdrawal as above, returning all residual inventory to the next cold cycle. Start empty. Require both species to change by less than 0.00005 mol/kg, also less than 0.05% of CO₂ and 0.2% of water delivered. Of [76 runs](results/coupled.csv), 36 met those tolerances, 33 lost the cut and 7 remained unresolved by 420 cycles. Numerical iterations do not predict material lifetime.

| Feed moisture | Header | 47 kJ/mol, m = 3, ν = 2 | 60 kJ/mol, same shape |
|---|---:|---|---|
| 5.95% | 9 bar | Lost cut | 0.766 mol/kg, pCO₂ ≥ 7.29 bar |
| 5.95% | 10.5 bar | Lost cut | Unresolved |
| 0.925% | 9 bar | 0.774 mol/kg, pCO₂ ≥ 8.67 bar | 0.767 mol/kg, pCO₂ ≥ 8.70 bar |
| 0.925% | 10.5 bar | 0.578 mol/kg, pCO₂ ≥ 10.16 bar | 0.664 mol/kg, pCO₂ ≥ 10.17 bar |

The second moisture level holds the dry kiln ratio fixed after upstream drying. Doubling resolution at 10.5 bar gives 0.584 and 0.673 mol/kg. The untreated feed has no robust 10.5 bar result. Even an outlet that opens early can stop meeting the adsorption target after residual water builds up. The [full flow balance](TANDEM.md) tests whether that drying and delivery can coexist.

## Starting condition changes the result

The proposed [tandem membranes](TANDEM.md) need a sufficiently dry residual gas. At product pressure P and water target u, incoming sweep water fraction must be below P u / 1.4. At the other membrane's wet end the precooler discharge water fraction must be below z minus product membrane water transferred per mol CO₂, ignoring CO₂ loss. [pinch.py](model/pinch.py) computes both conditions. For example, the 0.925% bed inlet at 10.5 bar and H = 47 kJ/mol leaves about 2,294 ppmv water in the exhaust. It could not make a 200 ppmv product by this mechanism. At 350 ppmv the feed must be precooled below about 17.2 °C. These [48 tests](results/pinch.csv) are necessary driving-force checks only.

[interface.py](model/interface.py) updates both membrane areas, bed inlet composition and required capture, including crossover and CO₂ lost in condensate. Requiring a fresh start at every new target gave no converged match in [14 cases](results/interface.csv) or [six longer-contact variations](results/long.csv). A different initial condition changes the answer. First solve for 95% gross uptake at the selected inlet moisture. Keep both residual inventories, then adjust the bed capture and inlet composition to offset conditioning losses. [Twelve of 14](results/warm.csv) reached a periodic solution. The two failures had too much water in the sweep. This continuation is numerical. It assumes the conditioned feed can be established during startup and excludes startup losses.

For a margin over numerical tolerances, [verify_wet.py](model/verify_wet.py) requires **95.02%** net recovery and continues for another 25 cycles with fixed feed and calculated membrane losses. Six [checks](results/verify_wet.csv) include a water-side resistance stress and doubled resolution. Count delivered CO₂ after each cycle's inventory change, not just CO₂ taken up.

| 10.5 bar delivery, 96 cells, H = 60 kJ/mol | Precool to 15 °C | Precool to 20 °C |
|---|---:|---:|
| Water at bed after membrane | 0.925% | 1.30% |
| Minimum net recovery over 25 further cycles | 95.0199% | 95.0199% |
| Minimum flowing CO₂ partial pressure | 10.17 bar | 10.03 bar |
| CO₂ delivered from bed | 0.629 mol/kg | 0.671 mol/kg |
| Assumed final water target | 350 ppmv | 425 ppmv |
| Reaction duty, perfect sensible recovery | 3.432 GJ/t | 3.371 GJ/t |
| Paid reaction heat + compression electricity | $11.81/t | $11.54/t |

For 20 °C precooling, the coarser calculation gives 0.662 mol/kg, 10.03 bar and $11.64/t. The fine case uses 15,271 m² of feed membrane and 1,344 m² on the product. At 425 ppmv water, only **75 ppmv** remains for every other impurity. The bed's nitrogen and oxygen are still assumed to disappear without CO₂ loss. The pressure result relies on hot equilibrium withdrawal, the assumed isotherms and no gas-side resistance in this table. It does not establish purity or thermal delivery in hardware. For this candidate the modeled energy bill already rules out investing in a larger pilot for the $5.84 target.
