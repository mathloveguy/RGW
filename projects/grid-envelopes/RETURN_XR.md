# RETURN_XR: the return path of real low-voltage lines under Carson's equations

[Return path](RETURN_PATH.md) · [Reduced neutrals](REDUCED_NEUTRAL.md) · [Heavy return](HEAVY_RETURN.md) · [Checker](return_xr.py)

16 December 2026 · AI-authored model evaluation (Claude, Anthropic) with a standard-library checker. Not independently reviewed. No field measurements were used.

Status: the closed forms in §2 are exact algebra under the modified Carson equations (checked to $10^{-15}$). The line-type results in §3–§5 are floating-point evaluations of those formulas on cited conductor data; the margins are wide (largest return X/R 5.04 against the lowest proved threshold 13.29). Two items are floating-point searches of the full model and are labelled as such. Checker: [return_xr.py](return_xr.py) (standard library only, about 20 s, 11/11 checks).

This note is about which values of $a$ and $b$ in R16's model real line geometries produce. It says nothing about deployed feeders, adoption or emissions.

## Claim

R16 ([RETURN_PATH](RETURN_PATH.md), [PHASE_ORDER](PHASE_ORDER.md), [REDUCED_NEUTRAL](REDUCED_NEUTRAL.md), [HEAVY_RETURN](HEAVY_RETURN.md)) proves which corner binds as long as the return path's X/R stays below a threshold: 19.79 for $|b|\le|a|$, 15.78 for $|b|\le1.5|a|$ and 13.29 for $|b|\le2|a|$ (220 V, $B=1$ V; 20.77, 16.66 and 14.05 at 230 V). Above about 15 to 21 the import pattern flips ([REACTANCE](REACTANCE.md)). Its open question was whether real low-voltage return paths come anywhere near these values. Under the modified Carson equations (Kersting), with IEC 60228 conductor resistances:

1. **Closed forms.** For a transposed four-wire line with phase spacing $D_{pp}$ and phase-neutral spacing $D_{pn}$ (geometric means), $X_0=\omega\mu_0/2\pi$ per unit length:
   * neutral earthed only at the source: $a=r_p+iX_0\ln(D_{pp}/\mathrm{GMR}_p)$ and $b=r_n+iX_0\ln\!\big(D_{pn}^2/(D_{pp}\,\mathrm{GMR}_n)\big)$. The earth resistivity drops out, and the return X/R is $X_0\ln(D_{pn}^2/(D_{pp}\mathrm{GMR}_n))/r_n$;
   * neutral earthed continuously (multi-earthed): $a$ as above and $b=Z_m-Z_{pn}^2/Z_n$ (Kron reduction);
   * neutral earthed at both ends through electrodes of total resistance $R$ (per unit length of line): $b(R)=Z_m-Z_{pn}+(Z_n-Z_{pn})(Z_{pn}+R)/(Z_n+R)$, which runs from the multi-earthed value at $R=0$ to the source-only value as $R\to\infty$.
2. **Every standard line type sits far below the thresholds.** Over 4,720 configurations (four-core cables, aerial bundled cables and open-wire lines; IEC 60228 aluminium and copper from 16 to 300 mm²; full, half and quarter-section neutrals; 50 and 60 Hz; earth resistivity 10 to $10^4$ Ωm; both earthing cases and every electrode resistance between them) the return X/R lies between 0.054 and 5.04. Where $|b|\le2|a|$ (4,401 configurations) it is below R16's proved threshold for its band, so two imports and one export provably bind there. The other 319 are cables and bundles with half or quarter-section neutrals earthed only at the source ($2<|b|/|a|\le4.57$); there the corner reduction is proved up to $4|a|$ (HEAVY_RETURN), and the full model in floating point gives two imports and one export on every one of them. [HEAVY_PHASE_ORDER](HEAVY_PHASE_ORDER.md) has since proved both the corner reduction and this ordering for every transposed line up to $4.57|a|$ (16 December 2026).
3. **What it would take to reach the flip.** With the neutral earthed only at the source, a return X/R of 13.29 needs $D_{pn}^2/D_{pp}\ge36.7$ m even for a 400 mm² copper neutral; the widest open-wire layout here has 1.57 m. With a multi-earthed neutral placed anywhere up to twice the phase spacing and its resistance taken apart from its size, X/R reaches 13.29 only for a neutral resistance at or below 0.0437 Ω/km (lower than the 0.047 Ω/km of a 400 mm² copper conductor) or at or above 46.8 Ω/km, which is an earth return with no metallic neutral. That earth-only limit, $(4/\pi)\ln(D_e/D_{pp})$, does reach 13 to 17 for close spacings, but only with ideal electrodes: 0.1 Ω of electrode resistance per km of line already brings it from 13.4 to 4.4.

So in this model the reactive return paths behind R16's import flip do not occur on standard low-voltage lines; reaching them needs an essentially resistance-free return, such as many parallel metallic paths bonded to the neutral, which a single line model does not represent.

## 1. Model and sources

**Modified Carson equations.** Following Kersting, *Distribution System Modeling and Analysis* (CRC Press), chapter 4: per unit length,
$$z_{ii}=r_i+R_e+iX_0\ln\frac{D_e}{\mathrm{GMR}_i},\qquad z_{ij}=R_e+iX_0\ln\frac{D_e}{D_{ij}},$$
with $X_0=\omega\mu_0/2\pi=4\pi f\cdot10^{-4}$ Ω/km, $R_e=\omega\mu_0/8=\pi^2f\cdot10^{-4}$ Ω/km and $D_e=658.5\sqrt{\rho_e/f}$ m. At 60 Hz and 100 Ωm these are Kersting's 0.12134 Ω/mile, 0.09530 Ω/mile and $\ln(D_e/\text{ft})=7.934$ (check A3). Only the first Carson correction terms are kept, which is the usual approximation at power frequency.

**Transposition.** R16 needs a symmetric line, so the three phases share $Z_s=z_{ii}$, $Z_m$ (with $D_{pp}$ the geometric mean of the three phase spacings) and $Z_{pn}$ (with $D_{pn}$ the geometric mean of the phase-neutral spacings). Real low-voltage lines are rarely transposed; see §7.

**Conductors.** IEC 60228 class 2 maximum DC resistance at 20 °C, taken from a manufacturer's reproduction of the standard's table (Bayka, "Conductor resistance", https://www.bayka.de/en/service/technical-information/conductor-resistance): for example aluminium 0.868, 0.443, 0.253 and 0.125 Ω/km and copper 0.524, 0.268, 0.153 and 0.0754 Ω/km at 35, 70, 120 and 240 mm². The aluminium values match the IEEE European feeder's line codes used in [EU_RETURN](EU_RETURN.md). A conductor of $A$ mm² is a round compacted strand of radius $\sqrt{A/(0.9\pi)}$ mm with $\mathrm{GMR}=0.7788\,r$.

**Layouts.** Four-core cables: four touching round cores at the corners of a square, insulation 1 or 2 mm, phases 35–300 mm² with full, half or quarter-section neutrals. Aerial bundled cables: the same with 1.3 or 1.8 mm insulation, aluminium 25–150 mm², full or half neutral. Open-wire lines: four conductors in a vertical rack (neutral at the end or second) or at the corners of a square, spacing 0.2, 0.3, 0.4 or 0.6 m, 25–150 mm², full or half neutral. Each at 50 and 60 Hz; the multi-earthed case at 10, 100, 1000 and $10^4$ Ωm.

## 2. The closed forms

Write $\Sigma=\sum_jI_j$ and let $I_i$ flow from the prosumer into the line, as in RETURN_PATH. Conductor voltage drops are measured against the local earth at each end, as in Carson's formulation.

**Neutral earthed only at the source.** No current enters the earth, so the neutral carries $-\Sigma$. Phase $i$ drops $Z_sI_i+Z_m(\Sigma-I_i)-Z_{pn}\Sigma$ and the neutral drops $Z_{pn}\Sigma-Z_n\Sigma$, so the phase-to-neutral voltage changes by $(Z_s-Z_m)I_i+(Z_m+Z_n-2Z_{pn})\Sigma$, which is RETURN_PATH's $a$ and $b$. Inserting Carson's terms, $R_e$ and $\ln D_e$ cancel in both: $a=r_p+iX_0\ln(D_{pp}/\mathrm{GMR}_p)$ and $b=r_n+iX_0\big(\ln\frac{D_e}{D_{pp}}+\ln\frac{D_e}{\mathrm{GMR}_n}-2\ln\frac{D_e}{D_{pn}}\big)=r_n+iX_0\ln\frac{D_{pn}^2}{D_{pp}\mathrm{GMR}_n}$. Check A1 confirms both against a direct voltage-law computation with $I_n=-\Sigma$.

So for a source-earthed neutral the return X/R is the neutral loop's reactance over its resistance. For a cable, $D_{pn}\approx D_{pp}$ is a few centimetres and $\ln(D_{pn}^2/(D_{pp}\mathrm{GMR}_n))\approx\ln(D_{pp}/\mathrm{GMR}_n)$ is about 1.5, so X/R is roughly $0.1/r_n$ at 50 Hz, small for every standard neutral.

**Multi-earthed neutral.** With the neutral held at earth potential along the line, eliminating it (Kron reduction) gives the $3\times3$ matrix $Z-Z_{pn}^2/Z_n\,\mathbf1\mathbf1^T$, so $a=Z_s-Z_m$ is unchanged and $b=Z_m-Z_{pn}^2/Z_n$ (check A2). Here the soil matters. As $r_n\to0$, $b$ tends to a finite value with a large X/R (the earth and an ideal neutral in parallel); as $r_n\to\infty$, $b\to Z_m$ and the return X/R tends to $X_0\ln(D_e/D_{pp})/R_e=(4/\pi)\ln(D_e/D_{pp})$ (check C2).

**Electrodes at both ends.** Let the neutral be earthed at the source and at the far end through electrodes of total resistance $R$, written per unit length of line. The earth current is $I_e=\Sigma+I_n$ and the neutral's drop is $-R I_e$, so $-R(\Sigma+I_n)=Z_{pn}\Sigma+Z_nI_n$, that is $I_n=-\frac{Z_{pn}+R}{Z_n+R}\Sigma$. The phase-to-neutral change is $aI_i+\big(Z_m-Z_{pn}+(Z_n-Z_{pn})\frac{Z_{pn}+R}{Z_n+R}\big)\Sigma$. At $R=0$ this is the multi-earthed $b$ and as $R\to\infty$ the source-only $b$ (check B2 confirms both ends). As a Möbius function of $R$ it traces a circular arc between them, so the check scans the whole arc rather than only its ends.

## 3. Real line types

Floating-point evaluation over the 4,720 configurations of §1 (check B1):

| Line type | Neutral earthed | Return X/R | $\lvert b\rvert/\lvert a\rvert$ | Largest X/R at |
|---|---|---|---|---|
| Four-core cable | source only | 0.056 – 1.551 | 1.00 – 4.57 | Cu 300/300 mm², 60 Hz |
| Four-core cable | multi-earthed | 0.617 – 2.531 | 0.54 – 3.17 | Al 70/16 mm², 50 Hz, 10 Ωm |
| Aerial bundled cable | source only | 0.054 – 0.468 | 1.00 – 2.45 | Al 150/150 mm², 60 Hz |
| Aerial bundled cable | multi-earthed | 0.629 – 2.482 | 0.44 – 1.82 | Al 35/16 mm², 50 Hz, 10 Ωm |
| Open wire, rack | source only | 0.150 – 3.420 | 0.85 – 2.13 | Cu 150/150 mm², 60 Hz |
| Open wire, rack | multi-earthed | 1.277 – 5.039 | 0.24 – 1.16 | Cu 150/150 mm², 60 Hz, 100 Ωm |
| Open wire, square | source only | 0.158 – 2.905 | 1.00 – 2.12 | Cu 150/150 mm², 60 Hz |
| Open wire, square | multi-earthed | 1.365 – 4.087 | 0.27 – 1.15 | Cu 150/150 mm², 60 Hz, 10 Ωm |

Every electrode resistance between the two earthing cases stays in the same range: the largest X/R on any arc is 5.039 (check B2). The real part of $b$ is positive throughout, so R16's sign conditions hold.

Thin neutrals raise $|b|/|a|$ only when the neutral carries the whole return current: a quarter-section neutral earthed only at the source gives $|b|/|a|$ up to 4.57, close to the ratio $r_n/r_p$, which matches REDUCED_NEUTRAL's unchecked rule of thumb. Multi-earthing lets the earth share the return and keeps $|b|/|a|\le3.17$ on cables and $\le1.16$ on open wire.

## 4. What R16 then says about these lines

* **$|b|\le2|a|$ (4,401 configurations): proved.** Every return X/R is below the proved threshold for its band (check B3): two imports set the import limit and one export the export limit, by PHASE_ORDER and REDUCED_NEUTRAL (AI proofs, not yet independently reviewed). The margin is wide: the largest return X/R is 5.04, against a lowest threshold of 13.29.
* **$2|a|<|b|\le4|a|$ (299 configurations): corner reduction proved, ordering in floating point.** HEAVY_RETURN proves that a box is feasible exactly when its vertices pass the neutral test and that the voltage band never binds. Which vertex binds is not proved there; the full model at 220 and 230 V gives two imports and one export on every one of them (check B4, floating point).
* **$4|a|<|b|\le4.57|a|$ (20 configurations, all source-earthed cables with quarter-section neutrals): floating point only.** The same ordering holds (B4), and a search over operating points with $N\le B$ and $|t_i|\le0.0148$ (which contains every one-phase limit, at most 0.01466) finds phase voltages between 203.40 V ($s=220$ V) and 257.15 V ($s=240$ V), so the voltage band does not bind first (check B5, floating point). HEAVY_RETURN's counterexample at $5|a|$ used $b=(3+4i)|a|$; these cables have $\arg b$ between 3.7° and 13.5°.

In short, on every standard low-voltage line type in this model R1's patterns survive: one export binds and two imports bind.

## 5. Where large return X/R values would come from

* **Source-earthed neutral (check C1).** X/R $\ge13.29$ needs $\ln(D_{pn}^2/(D_{pp}\mathrm{GMR}_n))\ge13.29\,r_n/X_0$. Even for the lowest-resistance neutral in the table (copper 400 mm², 60 Hz) that means $D_{pn}^2/D_{pp}\ge36.7$ m: a neutral metres away from closely spaced phases. The widest open-wire layout here has 1.57 m.
* **Multi-earthed neutral (check C2).** Decoupling the neutral's resistance from its size (GMR of 16 to 400 mm²), placing it up to twice the phase spacing from 0.015–0.6 m phases, and sweeping 10 to $10^4$ Ωm at 50 and 60 Hz: for any resistance between 0.047 Ω/km (400 mm² copper) and 1.91 Ω/km (16 mm² aluminium) the return X/R stays below 12.60, and wherever $|b|\le2|a|$ R16's proved condition holds. X/R reaches 13.29 only for $r_n\le0.0437$ Ω/km or $r_n\ge46.8$ Ω/km.
* **Earth-only return.** With no metallic neutral, $b\to Z_m$ and the return X/R is $(4/\pi)\ln(D_e/D_{pp})$: at 50 Hz and 100 Ωm, 13.4 for 25 mm spacing and 10.2 for 0.3 m, rising to 16.3 and 13.2 at $10^4$ Ωm. This assumes ideal electrodes; with electrodes of total resistance $R$ per unit length, $b=Z_m+R$, and $R=0.1$ Ω/km already brings 13.4 down to 4.4 (and 1 Ω/km to 0.63).

So the reactive return paths that flip R16's import pattern need an essentially lossless return: a neutral much heavier than any standard conductor, or many parallel bonded metallic paths (water pipes, cable sheaths, structural steel). Those are outside a single four-wire line model and are the natural place to look for a counterexample in practice.

## 6. Sensitivity

The idealisations move the numbers a little and the conclusion not at all (check B6): with a GMR factor of 0.70 instead of 0.7788 (a 7-strand conductor is about 0.726), a fill factor of 0.8 or 1.0, and resistances 5% below the IEC maximum, the largest return X/R over the grid is 5.36. Operating temperature works the other way: at 70–90 °C conductor resistance is about 20–28% above its 20 °C value, which lowers every X/R. Using 20 °C maxima is therefore the high side for X/R.

## 7. How this was checked

[return_xr.py](return_xr.py) (standard library, about 20 s, 11/11):

* A1–A3: the source-earthed closed forms against the primitive impedances and a direct voltage-law computation (2,000 random lines, error $\le1.8\cdot10^{-15}$); the Kron form; Carson constants against Kersting's published values.
* B1–B6: the 4,720-configuration grid and its table; electrode arcs (162 resistances per configuration, including 0); R16's proved thresholds by $|b|/|a|$ band; the full-model ordering at 220 and 230 V on every configuration with $|b|>2|a|$ and 100 others (floating point); the voltage search for $|b|>4|a|$ (floating point, grid plus pattern search); the sensitivity sweep.
* C1–C2: the geometry needed for a source-earthed X/R of 13.29; the decoupled multi-earthed sweep, including the earth-only limit as an identity check.

## 8. Limitations

* A model evaluation, not measurements. The modified Carson equations keep only the first correction terms and assume a uniform earth.
* R16 needs a transposed line; real low-voltage lines and cables are mostly untransposed, so their phases see different mutual impedances. The geometric-mean spacings used here describe the transposed equivalent only. [UNTRANSPOSED](UNTRANSPOSED.md) shows that the asymmetry acts at first order on these same geometries: it, not the return X/R, decides which phases bind, and the transposed equivalent overstates the limit by 2–52%.
* Round conductors at the corners of a square stand in for sector-shaped cable cores; metallic sheaths, armour and screens bonded to the neutral are not modelled. They lower the return resistance and could raise the X/R of a multi-earthed return toward the regime in §5.
* Electrodes are lumped at the two ends. A neutral earthed at many customer installations is closer to the multi-earthed case.
* The full-model ordering for $|b|>2|a|$ and the voltage search for $|b|>4|a|$ are floating point and not certified.
* One customer per phase and equal phase impedances, as in R16.

## Handoff

* **Project folder:** `projects/grid-envelopes/` (this note and `return_xr.py`).
* **GLOBAL.md:** R16 evidence row and the Grid envelopes row updated in the same commit.
* **Next:** (1) measured zero-sequence or loop impedances of low-voltage feeders, especially cables with bonded sheaths or PEN conductors earthed at many customers, to test the model values here; (2) R16 for untransposed lines is now [UNTRANSPOSED](UNTRANSPOSED.md): real asymmetry does change the binding corner; (3) a proof of the ordering for $2|a|<|b|\le4.57|a|$ at small return angles, where every standard source-earthed cable with a reduced neutral lies (done for every return angle up to a return X/R of 8.0 in [HEAVY_PHASE_ORDER](HEAVY_PHASE_ORDER.md), which also proves the corner reduction and the voltage band for the 20 configurations above $4|a|$).
