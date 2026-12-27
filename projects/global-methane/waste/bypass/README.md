# Continuous collectors for waste methane recovery

[R3 drawings](output/pdf/R3.pdf) · [P4 drawings](output/pdf/P4.pdf) · [Through-window study](R3.md) · [Clean bench protocol](BENCH.md) · [Supplier questions](OFFER.md) · [Evidence](EVIDENCE.md) · [Replay](REPLAY.md)

**Prototype decision.** Request prices for a short open duct, two perforation patterns and three sheet layouts. Give gas revenue, grants and carbon credits a value of zero at this gate. Stop before a large build if an ordinary collector meets the same duty for less. No one has built or operated these assemblies. All reported pressures are calculations with clean air.

## What to compare

| Design | Change | Decision |
|---|---|---|
| [R3 continuous](continuous/R3-P4.step) | Four long U pieces cross two outer collectors without ending there. Four local holes per crossing let them discharge. A blocked discharge can leave a path along the tube. | Start with [one 400 mm tube in a 600 mm duct](continuous/W4-600.step) and the [staggered control](continuous/W4S-600.step). Check wet opening, alignment and loss of section. |
| [P4 nested](center/metric/P4-assembled.step) | The outer lanes form one loop and the inner lanes form another. Neither loop needs a fitting at its turn. Four ordinary flat loops serve 122 m² from one central row. | Test [2 m² of sheet](center/X500-P4.dxf) at the proposed spacing. Then compare complete turns with independent tubes at identical spacing. |
| [U4 adjacent](center/metric/U4-assembled.step) | The nearest two lanes form a loop on each side. It needs less tube than P4 and the same number of seals. | Price this first where damage is narrow. |
| [F6 Rev B](center/metric/F6-assembled.step) | Six lanes, two levels, six returns and four split supports. | Hold for a separate high-flow challenge. A simultaneous receiver loss breaks the pressure case. |
| [T9](output/pdf/T9.pdf) | Grooves in a fluted transverse insert distribute flow between nine longitudinal lanes. | Hold the 108-seat assembly. First test a heavier sheet and fewer connections. |

The solid models are **smooth envelopes** for fit review. They omit distributed collection holes, filters, structural supports and seals. R3 includes the receiver windows. All assemblies are for review with a qualified lab, with no waste, process gas or equipment in service.

## Why the design could matter

Three adjacent dual-ended panels can already share two interior collectors. Our [comparison](results/lineup.csv) charges this competitive design for **four rows**, compared with three in R3. Using separate short assemblies instead would cost extra turns. R3 keeps 366 m² mathematically connected after one row is unavailable, where an interrupted loop can strand 61 m². Its serious disadvantages are long pieces, accurate registration, weakened walls and the same 24 face seals as the four-row design.

| Same 366 m², uniform low duty | Rows | Tube before tails, m | Largest peak after loss of one whole row | Disconnected area in worst case |
|---|---:|---:|---:|---:|
| Three independent P4 panels | 3 | 393.20 | Incomplete | 122 m² |
| P4 at the two ends, separate dual runs inside | 3 | 375.07 | Incomplete | 61 m² |
| [R3 with revised P600 spacing](continuous/R3-P600.step) | 3 | 375.58 | 50.56 Pa | 0 m² |
| [R3 with P4 turns](results/continuous.csv) | 3 | 375.58 | 55.82 Pa | 0 m² |
| [R3 with U4 turns](continuous/R3-U4.step) | 3 | 372.78 | 51.69 Pa | 0 m² |
| [Four straight lanes at P600 spacing](results/matched.csv) | 4 | 366.00 | 25.37 Pa | 0 m² |
| Four straight lanes at equal 1 m pitch | 4 | 366.00 | 23.53 Pa | 0 m² |

R3 lengths include eight traversals of a 64 mm duct. The model assumes an open run past a closed outlet, effective window area of 60% of geometric area, and air transmissivity of 1.87 × 10⁻⁶ m²/s. Crushing all four paths can still isolate an entire terminal half. Removing the middle row and damaging two lanes together raises R3-P4 to **177.81 Pa**. Read [the failure study](R3.md) before quoting. The 100 Pa ceiling is an engineering comparison chosen for these tests.

The [P600 revision](R3.md#revised-p600-layout) shifts tube positions while preserving total blank length. Use it for the nested long-run quote. A middle outage plus two outer cuts still needs 161.57 Pa. At 30% effective area the adjacent U4 arrangement exceeds 100 Pa in a [refined paired fault](results/window_refine.csv).

## What would change the decision

1. The [window comparison](continuous/options.csv) improves the weakest geometric section modulus from 65.7% to 74.9% of the intact tube by staggering the holes. The available axial margin drops from 14.5 to 10 mm. Reject a pattern that cannot stay registered or that loses strength, wet opening or flow.
2. The [same-center comparison](results/ablation.csv) separates return routing from lane spacing. In one two-lane fault, P4 gives 53.16 Pa against 150.97 for adjacent loops at identical centers. For a [500 mm swath](results/swath.csv) with each design's own centers, adjacent loops win 30.77 to 53.16. Test both widths and the undamaged article before selecting a layout.
3. The potential private saving is an avoided collector row and its installation. [For a continuous strip](OFFER.md#where-the-row-saving-disappears) that saving may occur only once across many blocks. It must exceed the incremental tube, sealing, handling, inspection and lifetime consequences. No supplier bid, pressure trace, additional energy sale, avoided methane or patent conclusion is established.

**Next experiment.** Obtain the smooth coupons, the intended stock and a commercial control. Use the [short tests](BENCH.md) to reject bad materials before a long assembly. All designs contribute zero verified tonnes to the project target of 16.27 Mt CH₄ per year.
