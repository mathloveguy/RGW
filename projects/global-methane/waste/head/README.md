# Can an existing drop pay for dissolved methane recovery?

**Get a single-pressure bid first.** Two pressure levels could reduce the peak volume that a gas extraction system must handle. In a fixed-feed calculation, this raises transfer from 82.20% to 84.59%. The improvement pays only **$1,023/year** before extra service. A $1,000 annual service premium leaves $140 for extra installed equipment over ten years. Reserving just 0.2 m of hydraulic head reverses the choice. No measured performance, novelty or commercial viability is claimed.

## Physical proposal

Use a site with surplus hydraulic head, a methane-rich stream **before** it loses its dissolved gas, and an existing energy user. Compare one separation pressure against two successively lower pressures along the hydraulic grade. The first pressure removes some gas with little expansion. The smaller remainder faces the larger expansion. A generator on the available fall supplies the extraction load through the plant bus. No gas is deliberately entrained in the turbine. The site needs no additional water lift in this model.

An elevated siphon can lower static pressure locally. Its rise is recovered on descent and provides **no net energy**. For example, the second modeled pressure corresponds to 8.38 m of ideal static lift above the local upstream free surface, despite just 2 m of usable level difference. Reject layouts without the clearance and hydraulic continuity. [Savannah River's siphon study](https://sti.srs.gov/fulltext/tr2000066/tr2000066.html) describes gas accumulation interrupting flow. [An existing wastewater vacuum tower](https://conferences.aquaenviro.co.uk/wp-content/uploads/sites/7/2015/07/Drapiewski-J.-Glan-Agua-Paper.pdf#page=3) uses vacuum pumps and sometimes hydraulic assistance. Extraction still requires real work. This is an analytical design comparison, not a gas operating procedure.

**Field checks on separate components**

* [A Korean treatment plant turbine study](https://www.sciencedirect.com/science/article/pii/S0196890415005567) reports 4.30 m net head, 0.35 m³/s design flow, 80.3% peak overall electric efficiency and 68.1 MWh in a year. Its outfall supplies no evidence of methane at the same location. Here 65% efficiency and 2 m spare head yield 3.54 Wh/m³. Two assumed 0.25 m losses leave **2.657 Wh/m³**. The flash calculation consumes 2.656 Wh/m³, leaving virtually no allowance for unexpected losses or other gas equipment.
* [Lee et al.](https://doi.org/10.1016/j.watres.2020.115965) observed about 94% methane removal in a different vacuum system. [A subsequent pilot comparison](https://pmc.ncbi.nlm.nih.gov/articles/PMC9841518/) quotes 6.9 Wh/m³ for vacuum degassing. At that consumption our energy balance would need **4.40 m** including two 0.25 m losses. Liquid disappearance alone does not establish metered recovery. [Nelting et al.](https://abes-dn.org.br/pdf/ESA_NT_V1n2_compressed.pdf#page=52) report a vacuum pump consuming 20–40% of recovered electrical potential. Our low predicted fraction requires independent validation before pricing.
* [Existing domestic effluent measurements](https://doi.org/10.2166/wst.2011.695) motivate 20 mg/L methane. Dissolved molecular CO₂ of 100 mg/L and N₂ of 4 mg/L are assumptions. They set the extra gas volume and strongly affect the result. [Ordinary gravity sewer influent](https://pubmed.ncbi.nlm.nih.gov/28472696/) around 1 mg/L has no modeled outlet match for those co-gases.

## Comparison at 3.3 million m³/year

[Editable scenarios](cases.csv) · [All results](results.csv) · [Calculator](head.py)

| Mode | Inlet CH₄ transferred | Compression Wh/m³ | Gas suction m³ per m³ water | Net power value in Wh/m³ | Conditional additional CH₄ reduction t/year |
|---|---:|---:|---:|---:|---:|
| Atmospheric cover | 14.73% | 0 | 0.006 | 11.37 | −10.37 |
| One pressure, drop only | 81.39% | 3.10 | 0.169 | 61.70 | 32.30 |
| Cover then vacuum | 74.84% | 2.65 | 0.157 | 56.45 | 28.11 |
| **One pressure, grid assistance allowed** | **82.20%** | **3.25** | **0.179** | **62.20** | **32.82** |
| Split pressures, aggregate grade | 84.59% | 2.66 | 0.150 | 64.26 | 34.35 |
| Split pressures, each stream meets grade | 84.51% | 2.65 | 0.147 | 64.21 | 34.31 |

The grid-assisted reference may exceed the site's hydro power. At equal grid value, account for the turbine's output in the alternative too. Each net power figure is additional to the **same drop used for electricity alone**. Subtract compression and generation lost to added hydraulic losses. Do not add free turbine revenue again. No credit for displaced blower costs, existing odor control, heat, subsidies or carbon. Assume the existing generator, turbine and connection have spare capacity. If new facilities are needed, deduct their incremental cost including interconnection, conditioning and verification.

At $0.15/kWh, $0.003/m³ plus $5,000/year service, 10% real capital cost and ten years, the strongest single-pressure option supports $97,626 installed and the split $103,911 at equal service cost. At $1,000 extra annual service, the split limit falls to $97,766. The second stream has just 59.52% dry CH₄ in the pooled model. Requiring the illustrative 60% threshold individually and reoptimizing reduces the premium to **−$42**. A prequalified buyer must confirm any acceptable pooled stream. Purity alone does not establish saleability. The 0.18 suction-volume ratio and 60% grade are scenario constraints, not standards. Each case is an independent design, not a controller.

* With 0.20 m head reserve and $1,000 annual premium, the split budget is **$4,841 below** the best rival. At half the assumed compressor efficiency the disadvantage grows to $22,616. With only 60% contact it is $7,297. At a higher co-gas load, requiring each stage to meet the grade changes a $12,017 advantage into a $3,970 disadvantage. At 65% required grade that feed fails all options.
* The 66 t annual inlet inventory loses 30% to prior oxidation or retention under the reference. Charge all post-project uncollected methane as emitted, and 3% loss on the collected branch. This intentionally conservative rule explains the negative cover result. If 80% already disappears before release the split avoids only **1.35 t/year**. If a funded single-pressure system already exists, the split's increment is only **1.53 t/year** at the modeled duty.
* Giving all [574 billion m³/year projected worldwide in 2050](https://onlinelibrary.wiley.com/doi/full/10.1111/1477-8947.12187) this unusually rich feed, usable head and performance would avoid 5.98 Mt CH₄/year against the 70% escape case. This is a deliberately generous coverage assumption. The route overlaps [other dissolved methane recovery](../water/README.md). Verified contribution to the 16.27 Mt gap is zero.

## Calculation and checks

Use standard Python 3.10+. Each CSV row is one fixed-composition trial. Enter molecular CO₂, not total inorganic carbon. Use the concurrent flow, spare head after existing losses and marginal tariff. Require site measurements before using an annualized result.

```sh
python3 -B head.py cases.csv > results.csv
python3 -B -m unittest -q
python3 -B bench.py synthetic.csv
```

At 25 °C use [NIST methane](https://webbook.nist.gov/cgi/cbook.cgi?ID=C74828&Mask=10), [CO₂](https://webbook.nist.gov/cgi/cbook.cgi?ID=C124389&Mask=10) and [N₂](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7727379&Mask=10) Henry constants 1.4, 34 and 0.65 mol/m³/bar and [water vapor](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Type=ANTOINE) at 0.0317 bar. Approximate water density as 1,000 kg/m³. For inlet amounts nᵢ mol per m³ and dry pressure q, solve Σ nᵢ/(g + Hᵢq) = 1 for positive dry gas moles g, or release zero if undersaturated. Multiply each vapor amount g nᵢ/(g + Hᵢq) by contacted fraction f. Pass the remaining liquid inventory to the next stage. Give one-pressure models combined exposure 1 − (1 − f)² against two stages each with f = 0.85. This bypass assumption is unvalidated. The model excludes reactions, replenishment from carbonates, dissolved air ingress, fouling and dynamic gas transport.

For each stage, actual extracted dry moles n require suction volume nRT/q in SI units and ideal isothermal work nRT ln(q₀/q) with vapor condensing, where q₀ is atmospheric dry pressure. Divide by an assumed 50% overall efficiency. Sum both suction volumes, not just the methane. Account for additional outlet pressure, parasitic demand and buyer limits separately. Search 0.18–0.99 bar absolute on a 0.01 bar grid and refine locally to 0.001 bar. The coarse grid alone gives a $729 premium at $1,000 additional service versus $140 after refinement. There is no verified continuous optimum. Tests cover the analytic single-gas solution, component balances, independent pressure integration, energy and financial checks.

Give destroyed CH₄ 50 MJ/kg lower heating value, 85% utilization for electricity and 35% electric yield. Assume 97% destruction on both usable and other gas. Alternative capital ceilings are discounted operating savings. Compare against doing nothing, atmospheric cover, single pressure with or without grid help and cover plus one vacuum stage, assuming equal base installed costs. The premium compares operating value only. Obtain installed quotes for every actual alternative. The economic calculation is separate from a net climate assessment.

## First experiment with only clean water and ambient air

Use an open, gravity-fed clean-water teaching rig with an existing low-head generator. Compare its original water path with two added open, vented hydraulic restrictions representing the proposed extra losses. Keep flow matched. Record delivered water volume, time, free-surface difference, additional measured losses and net generator output in [water.csv](water.csv). Exclude any recirculation pump from the test interval. Compare the alternatives at several flows. Check whether extra losses consume at most 25% of the fall and measured bus energy reaches 65% of remaining water energy. Reject energy readings above the hydraulic input. A scaled clean-water result cannot establish full-size efficiency, gas extraction, grade or methane destruction.

[Artificial readings](synthetic.csv) exercise the checks. In the first row, 12 L over 60 s and a 0.40 m drop less 0.08 m of losses give 0.628 W hydraulic power. A synthetic 0.420 W at the bus clears both conditions. Two other rows fail. No physical experiment has been run. No gas or wastewater test is proposed here.
