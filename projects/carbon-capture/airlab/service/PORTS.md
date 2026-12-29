# Can local air slots pay for their own seals?

**Request a combined bid per square metre of active face.** On the Marseille 2025 engineering case, the 98 °C design allocates $125.36M to air headers and dampers while allowing the fans to serve 79.05% of simultaneous demand. Serving every panel at once raises this item to $158.59M. The [underlying NETL account](../costbase/rev_installed.csv) is 15.4. Obtain a price for the same functions including pressure boundaries, actuation, access, controls, local distribution, installation and commissioning. The proposed replacement is an unpriced design. No savings in this note enter the principal ranking.

[Pressure and pitch](gap.csv) · [Site ceilings](ports.csv) · [Code](ports.py)

## What would need to fit

Split the existing 2 mm communicating volume between the two faces, giving one 1 mm plenum on each. Use repeated 5 mm slots on a 50 mm pitch supplied from outside the isolated volume. Flow travels at most L = 25 mm sideways. Assume the full gas area remains available. A permeable support, a moving seal inside this volume, or extra dead space can invalidate that assumption.

With uniform normal flow u = 0.09423 m/s, the lateral flow per unit width decreases as u(L − x). Integrating parallel-plate resistance gives 6μuL²/g³ per side for clearance g. The largest lateral velocity is uL/g. Apply a separate assumed loss coefficient of 1.5 to each lateral and port velocity head per side. The two sides together require 24.62 Pa at μ = 18.448 µPa s and density 1.20 kg/m³. The entrance Reynolds number based on twice the gap is 306. At 19.7 µPa s and 1.35 kg/m³ the estimate rises to 26.96 Pa. Charge an extra 30 Pa on top of existing filter and header losses. The largest pitches in the table are warning cases where laminar flow can break down. These estimates cannot establish uniform feeding of the bed.

Use 3.093 kg per m² open area. Include all installed area, with spares, when pricing both faces together. Add an assumed 50 J per active m² per cycle for motion. This small electrical allowance presumes movement after equalization and a passive hold. The pressure load can approach 100 kN/m². Support deformation, cycling and sealing need dedicated mechanical design. No coupon is authorized for an unsafe pressure differential.

At 98 °C Marseille the remaining dry-air margin on the worst event corresponds to 54.6 mL at 100 kPa and 25 °C per m². With 600 s exposure, that is 5.46 mL/min for both faces and all plumbing, before deductions for other ingress. A square metre has 40 m of slot length counting both sides. Allocate at most 0.137 mL/min per metre if this is the only leak source. Scaling down a 100 × 100 mm two-pitch coupon gives only 0.0546 mL/min for both faces. A longer event cuts the rate allowance. Extra dead volume and leakage compete for the same purity budget. Retest with a blank chamber at each pressure before charging sorbent.

## The purchase decision

Rebuild both options for coincident intake and include downstream changes to fans, parasitics, working capital, maintenance and closure. Hold the DA3 heat-pump design, cold condenser, chemical response, availability and dry aging stress fixed. In this one comparison a **hypothetical** installed $500/m² for both faces changes the full-intake Marseille gate cost from $1,068.81 to $911.11/t. The model buys 24.47 additional kWh/t. At most $916.89/m² beats the original, less demanding $1,000.57/t case. At most $238.74/m² delivers a 20% saving against full intake. Even zero purchase cost leaves about $804/t. Replacement of these seals beyond the original maintenance allowance would reduce the ceiling. The new assembly has no separate verified life cycle inventory.

Across qualifying 98 °C cases the $500/m² input lowers matched engineering gate costs by a median 13.90% but raises the cost-down estimates by 1.52%. The corresponding median parity bids are $1,232 and $452/m². This is why the hardware comparison is a bid threshold. A negative ceiling in the table means that no nonnegative installed price can meet that target within this model. Run `python3 -B ports.py` after the regional service calculation.
