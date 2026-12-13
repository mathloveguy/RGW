# Independent review: complete voltage cases and the rating lower bound

**Passed.** The frozen three-case certificate proves a necessary total common `RATE_A` increase of approximately **41.19294172755583 MVA** for the declared standard PGLib118 experiment. The exact fraction is reproduced in `audit_results.json` and `global_replay.json`; **41.19294172 MVA** is a conservative shortened lower bound. I found no mathematical, source-contract or nested-input binding defect in the reviewed packet.

This is a necessary aggregate rating increase, not an attainable design, an optimization optimum, a physical equipment recommendation or a renewable-output capacity. The separate constructive design has its own certificate and assumptions.

## The unchanged physical problem

The source is the pinned standard PGLib118 case, SHA256 `b1af0833849040c04babc3700631cff0d9afa66b79c5d3e13ae79bdf516cec78`. The only fixed capability change is generator row34 at bus76: `Qmax` rises from23 to33 MVAr. Common line-rating increments are nonnegative, and every remaining source constraint is retained. Original generator controls may vary freely within the allowed bounds in each contingency.

The certificate uses outages7,50 and184 at zero added active injection at bus78 and a common original P/Q demand fraction of `1/1000`. Serving the declared full parameter rectangle necessarily serves these points. In the frozen candidates, every nonzero weighted row belongs to outage7; the other two scenario contributions are exactly zero. Thus the numerical lower bound already follows from the selected outage7 point.

Only outage7 bus17's voltage is partitioned. Its entire original magnitude interval is covered:

| Conditional bus17 magnitude interval | Conditional necessary rating increase, approximate MVA |
|---|---:|
| `[47/50, 1]` | 41.386141247737164 |
| `[1, 103/100]` | 41.19294172755583 |
| `[103/100, 53/50]` | 44.080580545503594 |

The exact adjacent endpoints agree, the outer endpoints equal the source limits, and each interval has positive length. Any feasible outage7 state falls in at least one case. The valid unconditional result is the **minimum** of the three conditional bounds. The largest conditional number cannot be used as a global bound.

No corresponding voltage restriction is imposed on outages50 or184. A feasible design may have different bus17 voltages in different contingencies. Within outage7, only the diagonal voltage-product box `W17 = |V17|²` is narrowed; old cross-product boxes remain conservatively wide. The source bus table and every pre-existing inequality retain their original meaning.

## The new current and voltage rows

Let the applicable magnitude case be `[a,b]`, so `l=a²` and `u=b²`. At a branch terminal located at bus17, write `W=|V17|²`, `J=|I17|²`, base power `B`, original apparent-power rating `R`, and common increment `Δ`. The source pi circuit gives the exact identity `WJ=|S/B|²`, including transformer tap and charging effects.

The proof divides designs into `T = ΣΔ ≤ U` and `T > U`, with `U=61 MVA`. Within the first case, every increment lies in `[0,U]`. Therefore

\[
J\le K=\frac{(R+U)^2}{B^2l},\qquad
WJ\le\frac{R^2+(2R+U)\Delta}{B^2}.
\]

Combining the nonnegative product `(u−W)(K−J)` with the thermal inequality gives

\[
uJ+KW\le uK+\frac{R^2}{B^2}+\frac{2R+U}{B^2}\Delta.
\]

The exact gap is the sum of the thermal margin, `Δ(U−Δ)/B²`, and `(u−W)(K−J)`. Every term is nonnegative under the stated conditional bounds. The other new row divides the thermal secant by the effective lower bound `l`.

The checker applies these new row kinds only to outage7 terminals at bus17. Existing current/product rows continue to use their original source voltage limits. Independent Gaussian-rational circuit polarization reproduces the terminal-current polynomial without relying on the author's conductance/susceptance expansion.

Positive weighted inequalities and exact box minimization give `T≥L` when `T≤61`, provided each shared increment's aggregate coefficient lies in `[0,1]`. If `T>61`, the unconditional conclusion within that voltage case is still `T≥min(L,61)`. Thus61 is a proof case split, not an assumed global engineering budget. All three selected values are below61.

## Independent arithmetic and binding checks

The review independently reconstructed all **1,699 selected rows**, including the seven new conditional rows, and confirmed all **1,692 selected predecessor-row meanings** are unchanged. It also checked:

- 5,742 exact coordinate bounds, including all3,840 coordinates in the unrestricted other scenarios;
- 4,248 source-derived nodal control bounds;
- 1,047 principal-PSD rank-one identities;
- all36 eligible conditional circuit rows and162 exact boundary product/secant gap identities;
- every exact weighted right-hand side, box minimum, scenario contribution and shared rating coefficient.

All three leaf certificates and the aggregate replay match the frozen results exactly. The review verified the313 owned manifest members and captured323 input/dependency files before and after the work. The source parser and independently reviewed circuit helpers were retained and pinned.

Ten targeted malformed declarations reject: incomplete/duplicated/reordered covers, changed nested hashes, an uncovered conditional interval, wrong partition scenario, wrong terminal, a conditional row placed in another scenario, an untrusted effective-bound field, and shared rating weights exceeding one across scenarios.

Two additional mutation checks pass. In the more demanding test, the real nested checker consumes a byte-different but mathematically equivalent candidate, completes a valid conditional proof, and then the original outer bytes are restored. The aggregate still rejects because the child's consumed-candidate hash differs from the captured bytes. A persistent aggregate-manifest mutation also rejects. These tests do not replace the mathematical row audit; they bind that mathematics to the declared inputs.

## Frozen references and limits

The reviewed author manifest is `grid_theory/voltage_case_split/MANIFEST.json`, SHA256 `3ae632f4db7822c67c3f741cb6e59151dd9a192f0764540905dbe119b735c70d`. The case checker is `337be1a1e59f7a37e2a498c910e83ae615bc05c9ed259dfe8b636b321f7ed1bf`; the aggregate checker is `c8da88f27257f0bff02e60e6fd8f69926dbbd044bb31d8fff316dfbb5ecbd4b6`.

No author file was modified, no optimizer was launched, and no extra parameter search was performed. The result concerns a historical benchmark with benchmark-derived ratings. It makes no claim about operating-grid security, dynamic stability, equipment feasibility, cost or realized emissions reductions.
