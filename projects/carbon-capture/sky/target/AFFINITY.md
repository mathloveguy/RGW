# The affinity window for a new sorbent

[Two-pressure calculator](interval.py) · [Outputs](intervals.csv) · [Joint-model caution](../amine/MODEL.md)

Changing the strength of adsorption changes both loading **and** unloading. For an ideal family of sites we can give a laboratory an interval that must be nonempty before it optimizes the binding energy.

Let the equilibrium fraction be

    θ(T,p) = zⁿ/(1+zⁿ),    z = p exp[b + H(1/T−1/T₀)/R].

Here H is the heat of binding per mole, n is an effective steepness and b is a log affinity in mutually consistent pressure units. Take cold and hot partial pressures p and q, absolute temperatures T < U, and a desired difference f of the total sites. Assume the same reversible, isolated carbon equilibrium at both states. Set

    D = (H/R)(1/T−1/U) − ln(q/p).

**For D ≥ 0, the largest swing attainable by tuning b is tanh(nD/4).** Indeed, the two logistic arguments differ by nD. The difference of logistic values is the integral of the logistic density over that interval. This density is even and decreases away from zero. Centering the interval at zero maximizes the integral. For D ≤ 0 no positive swing is possible. Consequently,

    H ≥ R [ln(q/p) + 4 atanh(f)/n] / (1/T−1/U).

At the limiting H the required half-pressure at the cold temperature is p exp[−2 atanh(f)/n]. This is a useful measurement target. A broader affinity distribution averages the individual swings. Identically bounded populations cannot beat their common ceiling simply by broadening the distribution.

## A quantitative request for materials teams

At 25 °C, 42 Pa CO₂, heating to 110 °C to release at a constant **101.325 kPa CO₂ partial pressure** and cycling 75% of sites gives:

| Steepness | Least H in kJ/mol | Cold half-pressure, Pa | Corresponding binding heat, GJ/t |
|---:|---:|---:|---:|
| 1 | 130.52 | 6.00 | 2.97 |
| 2 | 108.77 | 15.87 | 2.47 |
| 4 | 97.90 | 25.82 | 2.22 |
| 8 | 92.47 | 32.93 | 2.10 |

This is the heat associated with binding in that family. Recuperation, heat pumping, sensible heat, water and compression still require a process balance. The calculation does not constrain a variable-pressure discharge to the same H. Above all, **75% of adsorption sites and 75% of admitted carbon are different quantities**. The first is a materials criterion. The second is a gas balance. Along a real bed the relevant cold pressure ranges from the inlet to an outlet near 10.7 Pa at 74.5% recovery. The table grants inlet pressure everywhere. The data file includes a depleted-air alternative.

A sharp step could partly reduce the binding penalty, but the humidity tolerance of that step is pivotal. [A cooperative adsorption study at humid DAC conditions](https://pubmed.ncbi.nlm.nih.gov/39513449/) reports humidity-dependent induction and proposes loss of step behavior with high water loading. [Ziemiański et al., pp. 42962–42963](https://www.dora.lib4ri.ch/empa/islandora/object/empa%3A42151/datastream/PDF/Ziemia%C5%84ski-2025-Hydrophobic_silica_gels_and_aerogels-%28published_version%29.pdf#page=10) report CO₂/water molar ratios of about 0.16 for the benchmark resin and 0.20 for their best silica at 80% RH. Their water measurement was separate. Such ratios cannot certify simultaneous high CO₂ capacity, low water, fast kinetics and low cost. Require mixed-gas measurements of both species before relying on an engineered reduction in water uptake.
