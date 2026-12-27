# Does average product purity hide an inert pulse?

In an ideal mixed-void model the three candidate cycles below pass a 500 ppmv combined water and inert limit on a flow-weighted average. Each exceeds 5,000 ppmv of inerts alone at the instant a new hot bed starts delivering. If product quality must hold continuously, a separate mixing calculation matters. If custody transfer uses a suitable average or existing downstream equipment already homogenizes the gas, the incremental cost may differ or disappear.

## A hot tracer scenario

Start with the same closed hot return and cold-end inventory as [the bed calculation](model.py). Assume all cold residual inerts stay in the void as the bed heats. Hold the wet CO₂ inventory at H = void volume times 2.0473877388 mol CO₂/L after the void fills, using the [66 bar, 145 °C model density](../pressure/results/wet.csv). Treat inerts as a passive dilute tracer. Assume immediate complete mixing inside each hot bed, no additional desorption of inerts and no backreaction on pressure, CO₂ flow or equilibrium. A real pressure-driven front may give another profile. No purge or product loss credit enters.

Let v(t) be cumulative CO₂ released by one bed beyond H, clipped at zero, in mol/kg active. Let I₀ be its end-of-cold inerts in the same units. Perfect mixing gives dI/dv = −I/H, so the bed discharges I₀[1−exp(−v/H)] mol/kg inerts. Stagger the beds by one slot of length cycle time divided by bed count. Sum the increments from ages t + j slots over all active hot holds for 0 ≤ t ≤ one slot. This covers exactly one bed's discharge. The residual I₀ exp(−v/H) returns to the cold step and is negligible here. The calculation checks CO₂ closure and the initial and final inert inventories against the saved duty and the cold trajectory.

At gross inert/CO₂ molar ratio r, constant dryer outlet water w ppmv and gross CO₂ multiplier G, assume inerts pass unchanged while 1/G of gross CO₂ reaches product. Sale inert ppmv is (10⁶−w)Gr/(1+Gr). Thus the limit on r is (500−w)/(999500 G). This holds the membrane response fixed through a varying flow. The cycle mean uses the replayed delivery. The small difference from the bed calculation's mean comes from using its design throughput q for the latter.

| Case | Cycle s | Water ppmv | Mean inert ppmv | Inert ppmv at onset |
|---|---:|---:|---:|---:|
| year | 1,295.136 | 100 | 378.47 | 5,205 |
| shift | 1,365.024 | 110 | 381.83 | 7,704 |
| fluid | 1,455.078 | 110 | 374.72 | 5,169 |

Onset is the right-hand rate ratio just as the new bed starts delivering, including the other hot beds' flows. It is a direct witness of breakthrough. The largest packet average depends on the grid and may undershoot this value.

## One or two ideal mixed stages

Place one or two continuously stirred receivers before the dryer. Preserve the instantaneous aggregate flow through all stages, including its peak. These receivers mix concentration only. Keep the compressor peak allowance, downstream flow checks and steam accumulator. A mean above the purity limit cannot be repaired by this operation.

Use cumulative gross CO₂ throughput as the independent coordinate. Each stage contains h mol CO₂ per kg active in one bed. Over a packet with constant inlet ratio r, scaled throughput u = Δv/h and initial stage ratios a and b, the exact outlets are

    a(u) = r + exp(−u)(a−r)
    b(u) = r + exp(−u)[b−r + u(a−r)].

Solve periodic initial values from the affine map across the slot. Check both endpoints of every packet and the second stage's interior extremum at 1−(b−r)/(a−r) when defined and inside the packet. The peak cannot increase with h. For h′ > h, the transfer function ratio (1+h s)/(1+h′ s) is the convex mixture of identity and the h′ first-order filter with identity weight h/h′. This averaging applies to each stage and to the periodic waveform. Bisection sizes h for the packet peak plus the error allowance below.

### Packet accuracy

Partition a slot into 1,800 equal time intervals and split again at first delivery. Between events the gross ratio is I₀/H times the flow-weighted average of exp(−vⱼ/H) over flowing beds. Each bed's rate qⱼ comes from capped exponential releases and satisfies −qⱼ/τ ≤ dqⱼ/dt ≤ 0, where τ is the common hot time constant. Let U be the sum of the mass-weighted cell rate caps in one bed. Differentiating the weighted average bounds the magnitude of the ratio slope by L = (I₀/H)(U/H + 1/τ). The first term bounds the change of the exponentials. The second bounds the weighting change since each exponential differs from its weighted mean by at most one.

The within-packet range is at most L Δt. The error e in **cumulative** inert moles from replacing the inlet by its packet mean vanishes at each endpoint. At fraction f of packet throughput its absolute value is at most f(1−f) Δv L Δt, by comparing the prefix and suffix averages. Use E = max(Δv) L max(Δt)/4. For a single exponential filter K with scale h, the outlet error K e′ equals (e−K e)/h, bounded by 2E/h. A second averaging stage cannot enlarge the bound. This allowance covers the throughput packets only. Rounded floating point, bed discretization and physical model uncertainty remain. The extra margin in these cases is below 0.07 ppmv.

## Shell sensitivity

| Case | Stages | Total hold t CO₂ | Hot gas m³ | Shells | Reference $/t | Low $/t |
|---|---:|---:|---:|---:|---:|---:|
| year | 1 | 19.88 | 220.6 | 1 | 0.1478 | 0.0367 |
| year | 2 | 5.87 | 65.2 | 2 | 0.0721 | 0.0179 |
| shift | 1 | 101.28 | 1,124.1 | 3 | 0.6750 | 0.1677 |
| shift | 2 | 16.81 | 186.5 | 2 | 0.1534 | 0.0381 |
| fluid | 1 | 28.80 | 319.6 | 1 | 0.1981 | 0.0492 |
| fluid | 2 | 7.25 | 80.5 | 2 | 0.0835 | 0.0208 |

Two equal stages reduce the shift case's modeled reference shell charge by $0.522/t. The design has just 8.17 ppmv of spare combined purity on average. A credible comparison needs actual dryer water and inert passage on the same waveform. The table gives incremental November 2022 USD per tonne of original kiln CO₂ captured, independent of the other process feasibility and cost screens.

Use the [vessel sensitivity](../pressure/VESSEL.md) at 66 bar absolute with 140 MPa stress index, aspect ratio 3, all cylindrical volume available and 18% setting. Choose the smallest equal parallel count per stage within the 1,000–920,000 lb per-shell vertical cost range, assuming equal flows and identical mixing. The reference correlation falls in cost per pound over this range. The low case multiplies it by 0.24851 using the favorable 101D analogy. Blank prices flag an unsupported weight or an infeasible mean. This is a mass-based cost analogy. The range provides no pressure, temperature, material, size or cyclic service qualification.

The model grants perfect mixing, no short circuit, thermal steady state, no added pressure loss, equal splitting and no extra equipment beyond the shells. It excludes headers, controls, motive head, mixing power, initial filling, startup or upset losses and downtime. Real series flow needs a pressure gradient. Pre-cooling or blending elsewhere changes the density, phase and cost basis. A tracer residence-time distribution and time-resolved product measurements would test the assumptions. These are model calculations only.

## Reproduce and reuse

Run in this directory using the integrated 22 °C supply cases with 12 cells per section and 960 cold steps.

```sh
scratch=$(mktemp -d)
c++ -std=c++17 -O3 -shared -fPIC ../pressure/model/fast.cpp -o "$scratch/fast.so"
python3 -B mixing.py "$scratch/fast.so" duties.csv inputs.csv > mixing.csv
```

[The script](mixing.py) accepts an existing compiled trajectory library. Set `--cells` to the input resolution, with 80 cold steps per cell in a section. Use `--steps` for hot time intervals per slot. After `model.load(library)`, call `p = mixing.incoming(duty_row, input_row, cells=12, steps=1800)` with matching `csv.DictReader` rows. The function returns one periodic slot starting at a new hot hold, with the initial fill included and zero-flow intervals omitted.

* `p.packets` contains ordered (ΔCO₂, Δinert) pairs in mol per kg active in **one bed**, before drying. On the cumulative CO₂ axis each packet has width ΔCO₂ and height Δinert/ΔCO₂. Repeat with period `p.total`. Multiply amounts by `p.unit` to obtain plant moles. `p.slot` gives elapsed seconds per full period.
* `p.ppm(r)` converts a gross ratio to sale inert ppmv. `p.limit` is the allowed gross ratio, `p.water_ppm` gives sale water, and `p.gross` gives G. `p.onset` is the gross rate ratio at withdrawal. `p.error` gives E in mol inerts per bed kg. The CSTR error proof does not give a pointwise error bound for a pure delay.
* `mixing.shells(m3, stages)` prices a total wet gas volume distributed over equal stages. In the output, `seconds` is total holdup divided by mean flow, and `guard_ppm` is the packet margin at the limit.
