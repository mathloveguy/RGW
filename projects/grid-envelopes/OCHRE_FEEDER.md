# R21 · A heat-pump load model changes the feeder limit

The real and reactive ZIP coefficients are interchanged in the [tested OCHRE equipment calculation](../grid-computation/oss-audits/OCHRE_CHECK.md). On a controlled IEEE feeder model this **raises** the apparent uniform loading limit by about **21%** with a 0.95 pu floor, but **lowers** it by about **3%** with a 0.90 pu floor. The second limit switches from undervoltage to overvoltage.

The follow-ups allow [one mixed customer](OCHRE_SINGLE.md) or [a shared pump budget](OCHRE_POOL.md). Across [all 1,440 minutes](OCHRE_DAY.md), 09:28 limits mixed demand, two minutes after the aggregate peak.

| Voltage band (pu) | Mapping | Every dispatch passes at | One dispatch fails at | Violating voltage (pu) |
|---|---|---:|---:|---|
| 0.95–1.10 | Labeled | 1.4596 | 1.4598 | 639B ≤ 0.949998508 |
| | Swapped | 1.7700 | 1.7709 | 899B ≤ 0.949998789 |
| | Nominal | 1.4252 | 1.4253 | 639B ≤ 0.949997044 |
| 0.90–1.10 | Labeled | 2.1760 | 2.1781 | 639B ≤ 0.899997105 |
| | Swapped | 2.1100 | 2.1104 | 839A ≥ 1.100000227 |
| | Nominal | 1.7861 | 1.7862 | 839A ≥ 1.100003080 |

The numbers in the middle columns multiply each customer’s real demand at rated voltage. Each customer independently uses any fraction from zero to one. The permitted sets are nested in the multiplier. All passes cover 55 continuous fractions and 2,718 phase positions on the solution branch connected to zero demand.

## Controlled comparison

Use the [IEEE European LV feeder](EUROPEAN.md) at 09:26, 57,358 W total base profile, a source of 1.05 pu and nominal phase voltage $416/\sqrt3$ V. Replace every load by a scaled [ASHP Heater row](https://github.com/NatLabRockies/OCHRE/blob/92a78e4161eeb26a0a35b96169a37f6f5229a3a0/ochre/defaults/ZIP%20Parameters.csv) at 0.84 lagging power factor. For voltage magnitude $r$ in pu the labeled multipliers on real and reactive demand are

$$
F_P=0.72r^2-0.98r+1.26,\qquad F_Q=14.78r^2-23.71r+9.93.
$$

Swapped exchanges the polynomials. Nominal uses 1 for both, representing the electrical calculation when voltage is absent. Earlier [residential calculations](eu_measured.py) used the labels. Their separate [continuous ASHP certificate](EUROPEAN.md#measured-residential-zip-and-customer-power-factors) used 0.95 rated power factor. The [dwelling experiment](../grid-computation/oss-audits/OCHRE_VOLTAGE.md) separately tests whether voltage actually reaches equipment. This comparison holds equipment states fixed and models a homogeneous feeder. It gives no estimate of the prevalence of such loads, measured grid performance or avoided emissions.

**Same dispatch, opposite decisions.** Turn on all B loads only. At 1.60, the labeled model reaches 0.942890 pu. Swapped stays in 0.957304–1.089241 pu. At 2.15, the labeled model stays in 0.904916–1.098743 pu. Swapped reaches 1.100802 pu. Nominal fails both respective bands.

## A partial load beats every binary corner

Fix the labeled model at **1.465** with a 0.95 pu floor. With LOAD29 off or full, all 54 other fractions can vary freely and all voltages pass. These two faces cover every one of the $2^{55}$ on/off corners. Now keep A and B full except LOAD29 and leave C off.

| LOAD29 fraction | Voltage at 639B (pu) |
|---:|---:|
| 0 | [0.950147772, 0.950147774] |
| 0.36 | **[0.949643663, 0.949643666]** |
| 1 | [0.951068270, 0.951068272] |

A separate 40-digit solve using [the earlier parser](eu_replay.py) and [complex iteration](eu_measured.py) gave 0.949643664360 pu at the interior point, with residual below $3\times10^{-38}$ V. The other endpoints agree too. An endpoint-only sensitivity screen therefore cannot certify this case.

## How to verify the ranges

[The checker](ochre_feeder.py) uses the [integer support calculation](VOLTVAR_GLOBAL.md) and [conditional voltage bounds](VOLTVAR_DAY.md). Its matrix uses the exact squared base $416^2/3$. In local phase coordinates let $V=r e$ with unit complex direction $e$. For normalized demand $g$ including the chosen fraction, the injected current is

$$
j=g e(-F_P(r)+i\tau F_Q(r))/r,\qquad \tau=\sqrt{184}/21.
$$

1. Each pair $(V,j)$ is separately affine in $g$, $e$ and $(r,1/r)$. Use the two endpoints of $g$. Enclose the direction arc by the endpoints and intersection of their tangents. Enclose the reciprocal graph over $[a,b]$ by the endpoints and $(2ab/(a+b),2/(a+b))$. Products of these vertex sets suffice for the linear upper bounds.
2. The real Jacobian of $e(Zr+I+P/r)$ is $Z I_2+(I/r)(I_2-ee^T)+(P/r^2)(I_2-2ee^T)$. Combine the two vectors with the signs and rotation above. Lift $s=1/r$ and $t=\tan(\arg V)$ to $(s,s^2)$ and $(t,t^2)$. For either square on $[a,b]$ the extra tangent vertex is $((a+b)/2,ab)$. After multiplication by $1+t^2$ each numerator is separately affine. The denominator stays positive throughout the lifted triangle. Vertex ratios give outward bounds for the weighted contraction test. The largest contraction bound in the six passing boxes was 0.334 rounded up.
3. For each possible voltage violation, a linear bound either excludes it or shrinks the port box under that condition. If necessary, bisect a remaining voltage coordinate and check both halves including the midpoint. No unresolved branch counts as a pass. For the two LOAD29 faces first certify the full root box, then restrict its current and contract the box. No uniqueness claim is made outside the certified box.
4. Coordinates use $10^{13}$ units per pu. Scale voltages relative to the source and currents by $1/8$ together just for the support kernel. Round the violation threshold down. The direction error is below five units per component and the code bounds the sum of absolute scalar amplitudes before the power-factor multiplier by 12. Its rounding adds at most another 13 units before division by eight. Including integer truncations leaves less than the kernel allowance of 32. Check the integer range before scaling bounds back. LP solutions only propose multipliers.

An independent AI check of the first six wider brackets tested 9,240 Jacobian entries with exact rationals and identified the need for the rescaling guard. All reported runs include it. The narrower brackets, subdivision and two-face result were checked locally.

From the repository root, use the [pinned archive and C++17 environment](VOLTVAR_GLOBAL.md#reproduce), plus mpmath. The full run checks all brackets, both faces, and the selected points. Use `--points-only` for just the witnesses.

~~~sh
python3 projects/grid-envelopes/ochre_feeder.py "$IEEE" --crosscheck
~~~

The upper witnesses are in `TESTS`. Start at full load on the listed phases and zero elsewhere. Substitute the listed customer fractions in thousandths. The effective multiplier at a port is rounded down to a millionth.
