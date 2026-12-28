# Which heat recovery scheme can beat $5?

[Finite heating](../thermal/README.md) · [Thermal inputs](inputs.csv) · [Results by condition](cases.csv) · [Combined costs](frontier.csv) · [Earlier heat pump study](../heatpump/README.md)

**Use the measured heat rate as well as the bed temperature.** With the same release trajectory, a bed cooling through a finite heat exchanger may need to give up all its heat near room temperature. Even lossless storage cannot upgrade that heat without work. This qualification changes which pressure schedule deserves a second test.

## Two outcomes on the 3 × 3 climate grid

Take 420 ppm outdoor air, 15/25/35 °C, 20/50/80% RH, 100 kPa. Keep calendar time equal in each of the nine states. Within each arm weight unit costs by credited production. Use the 3 s finite heating and cooling paths on a cased 10 g specimen with reference conductance G = 0.30 W/K. A uses the reference interaction law 1 and hot coefficient 0.010/s. Synthetic 7269 uses half-rate uptake and 0.003/s hot kinetics. Single and split use the low outlet throughout or the high header for the first 60% of withdrawal. Keep the achieved trajectory and increase available plate conductance, using the extra area to reduce the temperature differences. No time, mass or capital penalty is assigned to that change. The calculations omit final conditioning, manifolds, the heat network, storage and all other unpriced services.

**Reference A.** The split configuration needs 1,621 kWh/t at a constant thermal supply temperature. Varying supply with demand lowers this to 1,527. Heat recovery and upgrading reduce it to **1,323** at the reference conductance. Re-solving without the exhaust recovery option costs 166 kWh/t or **$4.97/t at $30/MWh**. For an isolated exhaust retrofit, that is at most $66 per actual t/y of additional capital at 7.5%, before any standby, pumping, fouling or maintenance. The single pressure case reaches 1,579 kWh/t after recovery. The split has value because it raises the dew point of a water-rich early flow.

**Synthetic 7269.** Use the same heat model and a heat pump delivering 50% of Carnot COP. The face plus media alone cost $0.678/t single and $0.742/t split on the hypothetical stretch terms. Exhaust integration is worth only **3.7 and 5.5 kWh/t**, respectively, at G = 0.30. Here the priority is heat transfer at the plate. In the conservative temperature discretization, the change from 0.30 to 0.60 W/K on the single line saves 147 kWh/t. At $12/MWh the $1.77/t gross improvement buys at most $23.57 per annual tonne of installed capacity. Increasing conductance must preserve the wall heat capacity, dead volume, contacting geometry, pressure drop and cycle time. Include the penalty for changes when quoting a design.

| Plate G, W/K per 10 g | Single, kWh/t | Split, kWh/t | Single at $12/MWh | Split at $12/MWh |
|---|---:|---:|---:|---:|
| 0.30 | 728–753 | 785–816 | $9.42–9.72 | $10.16–10.54 |
| 0.60 | 584–606 | 600–628 | $7.68–7.95 | $7.94–8.28 |
| 1.20 | 519–540 | 518–545 | $6.90–7.16 | $6.95–7.28 |
| 3.00 | 480–502 | 469–495 | $6.44–6.70 | $6.37–6.69 |
| Infinite | 456–477 | 438–464 | $6.15–6.40 | $6.00–6.31 |

The intervals bracket temperature bin placement **inside the idealized network**, with all other assumptions fixed. They do not cover parameter uncertainty. At G = 0.30 the intervals separate. At high conductance the preferred configuration is not resolved by these intervals. Even with unbounded conductance, the most favorable split subtotal needs electricity at or below **$9.72/MWh** to reach $5. At $12/MWh even *reversible* heat pumps miss $5 for both schedules at G ≤ 1.20. At G = 3 and reversible pumping the split gives $4.76–4.93/t. Such equipment has no demonstrated cost or feasibility. At ideal conductance and reversible pumping the best split still costs at least $4.56/t on these trajectories. This does not rule out different materials or pressure, temperature or time profiles.

## Derivation

Write positive power into the bed as P, negative out. On the lumped model, a uniform external boundary satisfying the observed instantaneous rate must have temperature

    B = T_bed + P/G.

At the reference G the cooling law gives P = −G (T_bed − T_ambient). Thus B is ambient throughout cooling. The bed's initial high temperature alone does not imply a useful hot reservoir. Additional G, longer time or a changed trajectory is required for high-grade recovery. This screen keeps time fixed and assumes a uniform interface at each step. A plate with independently controlled subareas would require a new model.

Build two sets of duties in kJ per kg dry medium, one for every heating interval and one for every cooling interval. Use end-of-step bed temperatures throughout, as in the implicit solver. Recover additional heat from each withdrawn parcel separately at its header pressure. Integrate its sensible and liquid water contribution with [the gas enthalpy function](../amine/pinch.py) down to max(25 °C, ambient + 5 K). Leave a further 5 K approach at the exhaust interface. No compressor discharge heat, adsorption heat, drain reuse or latent heat credit below that temperature. Count each cooling source at most once. No charge for rejection of unused heat, liquid storage or circulation.

For a source at absolute temperature S and sink at D, let

    e = min(1, max(0, 1 − S/D) / η).

The fraction e is electrical input per unit delivered. A passive link uses zero work and a resistance heater caps it at 1. Ambient at T_air − 5 K is unlimited. There is one lift per link, no intermediate work recovery, and no restrictions on storage duration or the number of ideal supply temperatures. Work below the assumed fraction of Carnot, auxiliaries, transients and degradation require a fresh quote. For source budgets b and demands d choose delivered quantities x ≥ 0 to minimize

    Σ eᵢⱼ xᵢⱼ,   Σᵢ xᵢⱼ = dⱼ,   Σⱼ (1 − eᵢⱼ) xᵢⱼ ≤ bᵢ.

Charging the source the full delivered energy would count electrical work twice. [The solver](link.py) checks primal feasibility, dual signs, the reduced costs yⱼ + (1 − eᵢⱼ) zᵢ ≤ eᵢⱼ, and the gap against d·y + b·z. The unlimited source has z = 0.

**Bounding discretization.** Moving a source up or a sink down reduces e. This may require *more* source heat per delivered joule. To reproduce an old link with e_old using e_new ≤ e_old, send the fraction (1−e_old)/(1−e_new) through the new link and the rest through resistance. Source use and work are unchanged. The degenerate all-resistive case is immediate. Therefore relaxing grades cannot raise the optimum. Round sources up and sinks down for an optimistic bound and reverse the rounding for the other bound. Use 2 K bins, upper and lower parcel endpoints no more than 1 K apart, and negligible floating-point rounding at bin edges. This argument bounds the chosen grade model, not the within-step temperature gradient or the effect of a new reactor.

## Rebuild

Run `python3 -B link.py` with SciPy and NumPy for the LP using the supplied [grade table](duties.csv). For a new set of trajectories, from this directory with absolute scratch directory R, run

```sh
mkdir -p "$R/profile"
python3 -B ../thermal/plan.py | python3 -B profile.py > "$R/matches"
c++ -std=c++17 -O3 ../thermal/bedtest.cpp -o "$R/match"
"$R/match" "$R/profile" < "$R/matches" > "$R/selected.csv"
python3 -B profile.py "$R"
python3 -B link.py
```

All heat and electricity totals are physically distinct from the [forecast market calculation](../market/README.md). Do not combine their savings.
