# A decision for an atmospheric capture laboratory

[Study overview](../README.md) · [Controlled comparison](PLAN.md) · [Data contract](DATA.md) · [Pressure predictions](../choice/README.md) · [Metrology budget](precision.csv) · [Material targets](../materials/README.md)

**Commission an instrument and material check first.** Two separate decisions matter. A new medium could change the attainable cost of direct air capture. A controlled test on an existing resin could reject the proposed mechanism for reducing vacuum work. The second cannot validate the first. Spending on a production skid is premature.

[Request a staged quotation](REQUEST.md) · [Blank bid form](quote.csv) · [Dual-species assay](../assay/README.md) · [COF-999](../assay/COF.md) · [Kinetic bounds](../assay/BOUNDS.md) · [Heat matching](../pinch/README.md)

## 1. Screen materials without building a plant

Use an atmospheric sorption laboratory with simultaneous CO₂ and water accounting, calorimetry and controlled air flow. Ask for blinded duplicates from independently prepared samples and concurrent reference material, including support and binder. Identify dry basis, lot, structure and bulk density. Obtain safety data and handling review first. A first pass uses 25 °C, 100 kPa, 420 ppm dry and 80% RH with oxygen present. Compare independent species integrals, blanks and remaining inventory. Validate with outdoor air sampled away from local sources. Retain air composition and pretreatment logs.

| Joint response | 7269, low water | 218, higher productivity |
|---|---:|---:|
| CO₂, at least mol/kg | 2.511 | 2.361 |
| Water, at most mol/kg | 0.480 | 1.617 |
| Intrinsic uptake half-time, at most min | 5.29 | 9.45 |
| CO₂ pressure at half loading, Pa | 6.97 | 9.71 |
| Magnitude of binding, kJ/mol | 107.2 | 114.5 |
| Bed depth and face speed | 7.86 mm, 0.078 m/s | 6.50 mm, 0.094 m/s |

Advance a candidate into the corresponding modeled scenario only if the measured joint response, with uncertainty, supports it. Otherwise retain the measured curve and rescore that material. Exceeding one of these numbers is insufficient. A stronger bond can increase regeneration work. The model's three temperatures (15, 25 and 35 °C) and three RH settings (20, 50 and 80%) supply the next matrix. Measure CO₂ release and water at reduced pressures and relevant hot temperatures, any change on reversal, actual heat flow, pressure drop, oxygen exposure and mass loss. Check both hot rates and the coupled water response with separate species measurements. Include the effect of any pre-drying. Obtain independent analysis of the raw transients before selecting a lifetime test.

Ask the vendor to specify **delivered cumulative CO₂ per original dry kg** under those exposures, power, guaranteed price per complete kg, loss during handling and replacement labor. A five-year claim here spans up to about 17,300 or 25,400 cycles respectively. For illustration at $4/MWh, $5/m² and $0.30/kg with $1/t reserved out of $5, require at least 5,548 or 8,505 equivalent constant-output cycles to cover the hardest history for each. These assumptions are severe. At $12/MWh the electrical loads alone already exceed $5/t. [History-specific price and warranty calculations](../materials/warranty.csv). A short stability run can reject a long-life assumption. It cannot establish one.

## 2. Check the pressure intervention on available resin

**Question.** If humid gas leaves during heating at a higher pressure, can condensation and smaller suction volumes lower measured power per accepted tonne even after counting heat, time and purge? Reference A is a paper-based model of Lewatit VP OC 1065 with an uncertain joint water law. Use a documented commercial lot for a physical test. The [pressure search](../choice/README.md) fixes O at 4.5 kPa absolute and H at 12 then 2 kPa. L is an optional larger single-pressure rival. Keep the pressure assignment separate from the hypothetical-material settings above.

**Ask for a blank and wet calibration before a campaign.** At 25 °C and 50% RH the faster-release model predicts 0.491 versus 0.513 g CO₂ per cycle, 27.98 versus 10.22 L cooled suction and 4,614 versus 4,682 J delivered heat. A comparable predicted improvement needs actual metered savings with the same air, flow capacity and accepted gas. With a 0.2% upper feed error, only 2.27 mg of adverse product correction can be allowed for the O recovery test. An additional 1.21 mL of dry ambient-equivalent gas can spoil O purity at the anchor. Check sign and magnitude by leak blank, tracer pulse, water-only recovery and certified receiver assay before filling the bed.

**Measure the power of the pressure change itself.** In the [precision calculation](precision.py), take relative credit uncertainty x, absolute one-arm energy error J, nominal tonnes per cycle m and modeled resistance-heating subtotal C after removing common compression. The conservative saving is

    (C_O − tariff_J J/m_O)/(1+x) − (C_H + tariff_J J/m_H)/(1−x).

This illustration keeps all other quantities at the model values. Do not use it in place of measured intervals. With x = 0.3%, 0.2% feed uncertainty and ±10 J per arm, the modeled savings lower endpoints are $1.67 and $3.14/t for slower and faster release. The slower case has just **40.7 J per cycle** of extra H overhead before the $1 rule is lost, about 22.6 mW over 1,800 s or 4.1 mW over the full cycle. At 0.5% credit error the recovery test already fails. Prefer shared, metered research equipment. If fixed loads dominate, report this as a bench limitation. A larger system requires a new predeclared comparison. Never subtract standby retrospectively.

| Requested capability | Evidence to request before authorizing the trial |
|---|---|
| Two isolated positions and identical gas paths | Matched cold and heated void volumes, pressure and loss maps, swelling, thermal inertia and test certificates |
| Controlled outdoor inlet | Dry-basis CO₂, wet flow, pressure, RH, temperature and pre/post calibration drift over one full cycle |
| Humid vacuum train | Wet suction curves, differential pressure, oxygen, carry-over, branch blanks, measured drains, standby, line-clearing losses and thermal response |
| Independent species accounting | Inlet and outlet integrals, vent and liquid losses, isolated receiver composition, inventory changes and time alignment |
| Real energy and elapsed time | Paired absolute error, synchronization, signed submeter boundary, separate conditioning and cooling records |

Require an institutional engineering and safety review before operation. The vessel, lines, valves, heat sources, containment, ventilation, relief, oxygen monitoring, condensate and emergency shutdown need a qualified local design covering loss of vacuum, air ingress, blocked paths and thermal faults. Without sign-off, stop at simulation and calibration planning. See the [NIOSH carbon dioxide entry](https://www.cdc.gov/niosh/npg/npgd0103.html) and [HSE pressure-system guidance](https://www.hse.gov.uk/pressure-systems/user.htm) for hazard background. Local rules and equipment limits control. The proposed test ends at the analytical receiver. No 15 MPa bench delivery is requested.

## 3. Commit the comparison before scoring

An independent team should freeze the [experimental plan](PLAN.md) and [file definitions](DATA.md). Reserve 24 matched 10 g cartridges, plus blanks and material characterization. Budget 72 scored cycles plus 72–144 conditioning cycles. At the modeled center and two simultaneous positions this implies roughly 200–305 hours of paired operation before ambient availability, setup, calibration, holds or repeats. Quote staff and facility time separately. No binding estimate of laboratory cost is available.

Require all 72 cycle records, purity and recovery limits on each, closure within the measurement envelope, valid assignments, and at least 10 of 12 independent blocks clearing $1/t conservative savings. Use the supplied [offline reducer](reduce.py). A pass supports only a new campaign with a different lot, broad humidity and the larger-flow control. A failure preserves the raw gas and energy evidence and stops the spending decision. Compare the added equipment allowance against [simultaneous wet suction demand](../manifold/README.md) before proposing a pilot.

## Deliverables for the sponsor

Return the signed analysis plan, all measurements with units and calibration bounds, every rejected attempt, wet performance maps and measured change in cumulative product and electricity. Include the [bid inputs](../materials/crossover.csv), cycle warranty, full system capital and operating quote with scope, useful uptime, electricity time profile and emissions. Reconcile atmospheric origin, certified conditioning, transport, storage, process emissions and uncertainty separately. Do not tender a 99% reduction without a matched, current, independently reviewed reference service.
