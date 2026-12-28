# Can a nominally thin cartridge heat uniformly?

[Prescribed histories](../choice/README.md) · [Geometry](geometry.csv) · [Thermal checks](paths.csv) · [H trace](trace.csv) · [Calculation](profile.py)

**Instrument both the center and surface before accepting a lumped-temperature model.** A 12 mm air path with heating only through its two broad faces would not supply the reference conductance in the calculation below. Narrow, parallel heat-transfer surfaces along the air path could shorten the thermal path. They also occupy space, change the packing and introduce extra heat capacity. This is a diagnostic of the pilot assumptions.

## A measured scale

[Bos, Appendix B, Table B.2, pp. 263–264](https://ris.utwente.nl/ws/portalfiles/portal/118422552/Martin_Bos_Storage_of_renewable_electricity_in_methanol.pdf#page=282) fits heating experiments on packed Lewatit VP OC 1065 with stagnant gas. The effective bulk conductivities were 0.120–0.126 W/(m K) with temperatures starting at 20 °C and reaching 30–50 °C. The inferred solid value around 0.43 would overstate bed conductivity. The packing density there differs from the 476 kg/m³ dry assumption here. None is an effective value for a hot, humid, evacuated bed or a new material. Use 0.120 as a scale and separately halve or double it. Measure the actual bed at relevant pressure and water loading. The source was checked against the appendix table.

## Surface spacing and conductance

Use a 10 g dry coupon of active bulk volume V = 0.010/476 m³. Consider symmetric one-dimensional slabs with a clear thermal gap s between isothermal plates. For a steady spatially uniform heat sink P/V, the difference between the heated edge and position x measured from the midplane is P[(s/2)²−x²]/(2 k V). Its mean is P s²/(12 k V). A film of conductance h per unit active surface adds P s/(2 h V), since the total heated area is 2V/s. Thus

    1/G = (s²/(12 k) + s/(2 h))/V
    edge minus midplane = P s²/(8 k V).

With s = 12 mm and k = 0.120, even perfect surface contact gives only **0.210 W/K** against the modeled 0.30 W/K. For the illustrative h = 100 W/(m² K), use these limits. The second column is based only on G. The third additionally requires at most 2 K edge-to-center difference at full heating power. Two kelvin is an illustrative uniformity tolerance. It is not a safety limit.

| Bed | Largest gap for G | Largest gap for G and 2 K | Nominal 0.60 mm particles across | Heated area per face area | Solid plate thickness allowance |
|---|---:|---:|---:|---:|---:|
| A, 10 W and 0.30 W/K | 7.07 mm | 2.01 mm | 3.35 | 11.95 | 167 µm |
| 7269, 7 W and 0.60 W/K | 4.36 mm | 2.40 mm | 4.00 | 6.55 | 306 µm |
| 218, 7 W and 0.60 W/K | 4.36 mm | 2.40 mm | 4.00 | 5.41 | 369 µm |

For the last column assign the entire simulated wall budget, 2,400 J/(m² face K), to shared plates of assumed volumetric heat capacity 2.4 MJ/(m³ K). Their volume per frontal area equals thickness × bed depth / gap, ignoring end effects and fluid channels. At 2 mm, 100 µm plates occupy about 4.8% of the combined width. If the flow area is held fixed the outside footprint increases. Wall channels, shell, fluid and fittings all compete for thermal mass. With three or four particles across, bulk Ergun drag and bulk k are questionable. Require an assembled pressure-drop and tracer map. Refit with the actual geometry before valuing higher conductance.

## A transient countercheck

Prescribe the computed mean temperature and boundary power P(t) from the matched 0.5 s [O](../choice/time0.csv) and [H](../choice/time1.csv) simulations. Smear solid, wall and sorbate sensible heat to a constant C = 0.95 MJ/(m³ K), assume uniform internal heat consumption and initially uniform temperature. Subtract the spatial mean. For b = s/2, the fluctuation u follows C uₜ = k uₓₓ − P/V, with uₓ(0) = 0 and k uₓ(b) = P b/V. Expanding in cos(nπx/b) gives, for n ≥ 1,

    a'ₙ = −k(nπ/b)² aₙ/C + 2(−1)ⁿ P/(V C).

Integrate each constant interval analytically. Add its exact steady parabolic profile, then the remaining decaying terms through mode 36. At the slowest tested decay (12 mm, k = 0.060) the omitted transient tail is bounded at each interval end by 4 max|P| b² exp(−37² Δt/τ₁)/(V k π² × 36), with τ₁ = C b²/(kπ²), using Σₙ>₃₆ 1/n² ≤ 1/36. Within-step peaks and constitutive error are separate.

| H, 0.010/s at k = 0.120 | Maximum heating span | Maximum cooling span | Hottest bed edge | Required hottest source at h = 100 |
|---|---:|---:|---:|---:|
| 2 mm gap | 1.98 K | 4.79 K | 110.31 °C | 111.45 °C |
| 4 mm gap | 7.93 K | 17.38 K | 111.27 °C | 113.56 °C |
| 12 mm gap | 71.27 K | 97.69 K | 132.83 °C | 160.76 °C |

At 12 mm the imposed trajectory even asks for sub-ambient cooling. The extreme temperatures diagnose a contradiction with the presumed 118 °C source and 25 °C sink in this slab model. They are not predictions of what a controlled device will reach. Even the 2 mm case can locally exceed a 110 °C mean. Halving k doubles its peak heating span. Treat any required local-temperature limit as an independent constraint and rerun with a derated mean if necessary. Pressure and uptake are **not** recoupled here.

Run `python3 -B profile.py`. A useful first measurement is the paired edge and center step response of an assembled wet coupon under reviewed conditions, including cooling. Determine k, contact resistance and effective heat capacity separately. Resolve local oxygen and temperature excursions, then compare uptake with the independently fitted transport model. No operating authorization follows from the calculation.
