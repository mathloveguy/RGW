# Reuse two headers or separate every level?

[Valve cost basis](SWITCHING.md) · [Time and flow model](model/header_use.py) · [Results](results/header_use.csv) · [Adaptive contacts](CONTACTS.md)

**At eight transfer levels the two-header case costs $0.875/t with instantaneous switching or $0.950/t with four seconds allowed per change.** These are gas switching subtotals under the dated catalog assumptions. No transfer sequence has been shown to sustain 66 bar recovery at product purity.

## Count complete opening and closing cycles

Each module has three main flow paths. Add one branch per extra header on each module. For k equalization levels, assume each bed is donor k times and receiver k times per bed cycle.

* Two independent shared headers, each connecting one pair at a time, require two branches per module and k cycles per branch. Use `legs=2, events=k` in [switching.py](model/switching.py).
* A dedicated bidirectional header per level requires k branches and two cycles per branch. Use `legs=k, events=2`. Isolation between levels, pressure matching, mixing and pipe inventories have no separate charge.

At 23,191 bed cycles per year, eight levels require 185,531 cycles/year from each shared branch versus 46,383 per dedicated branch. [Emerson, pp. 3–4](https://www.emerson.com/is/content/emerson/en/final-control/pressure-management/common-applications/psa/documents/brochure-fisher-control-valves-for-high-cycle-applications-en-124052.pdf#page=4) reports one million cycles tested for PSA assemblies. Use this as a favorable replacement interval. The [refinery field case](https://www.emerson.com/is/content/emerson/es/final-control/pressure-management/common-applications/psa/documents/case-study-valve-maintenance-requirements-reduced-in-psa-units-by-using-fisher-valves-en-141166.pdf#page=2) records 200,000 cycles over 24 months on five valves. Neither source verifies this CO₂ service, size and cycling combination. The solid and valve lives need separate evidence.

Discount later valve and actuator purchases at 6.56% on the exact cycle dates before year 30. No reinstall charge or downtime. For comparison, a [maintenance alternative](results/service.csv) substitutes the legacy refinery's $3,333 service every 100,000 cycles, including labor, priced at September 2018 and adjusted by [558.306/436.600](https://fred.stlouisfed.org/data/WPU11490202). Replace both routine mechanical maintenance and unit renewal, retaining taxes and insurance. With the original 8-inch transfer branches this gives $0.789/t at one event or $1.156/t at eight events.

## Account for gas expansion

For a constant-volume bed with no concurrent sorption, transfer dN = V dρ moles as molar density changes. Gas volume at the receiving bed face integrates to V ln(ρ₂/ρ₁). The donor volume is smaller during spontaneous pressure equalization. Use a fixed-temperature ideal gas ladder spanning density ratio H = 66, with k equal increments g = (H−1)/(k+1) on each side. Receiver densities rise from 1 to H−g. The total nominal receiving volume rate is therefore 0.712 ln(H−g) m³/s, independent of how the intervals are timed. This covers transfer between beds only. It excludes the final residual and the last boost to full pressure.

With 24 beds and two headers, mean time per transfer is 96.32/k seconds on each header. Divide the total rate equally between both and increase by the inverse of the remaining open-time fraction. [Valmet, p. 2](https://www.valmet.com/globalassets/sharepoint/imported/2730_01_01en.pdf#page=2) discusses PSA actuation times of two seconds or less. Test a four-second unavailable interval per transfer for closing then opening. At 25 levels this assumption leaves no transfer time. At 24 levels only 0.013 s remains.

| Levels | Two shared, no dead time | Two shared, 4 s | Dedicated, 4 s |
|---:|---:|---:|---:|
| 2 | $0.774 | $0.774 | $0.798 |
| 4 | $0.804 | $0.859 | $0.878 |
| 8 | $0.875 | $0.950 | $1.066 |
| 12 | $0.947 | $1.156 | $1.222 |
| 20 | $1.083 | $2.929 | $1.587 |

The dedicated calculation sizes each path to its own logarithmic increment and grants it a full 48.16 s slot. More than four simultaneous pairs on average would exceed all bed time outside the two mass-transfer contacts, even if transfers overlap sensible heating and cooling. Such rows are marked `overlap_needed` and understate equipment or scheduling needs. All rates assume perfectly even flow and omit compression, thermal transients and choking. The timing checks do not predict pressure recovery.
