# LV_IMPEDANCE_LITERATURE: availability of public measured 4x4 and 3x3 LV line impedance matrices

[Return X/R](RETURN_XR.md) · [EU return](EU_RETURN.md) · [Untransposed lines](UNTRANSPOSED.md) · [First-order window](FIRST_ORDER_WINDOW.md) · [First-order both](FIRST_ORDER_BOTH.md)

20 December 2026 · AI-authored public literature and datasheet check (Antigravity swarm, `r16-theory`). No laboratory or field measurements were taken. Not independently reviewed.

## Purpose and bottom line

Several R16 handoffs (`RETURN_XR`, `FIRST_ORDER_WINDOW`, `FIRST_ORDER_BOTH`) ask for **measured** 4x4 or untransposed 3x3 phase-impedance matrices of real low-voltage (LV) lines to test three model assumptions:
1. whether real LV return paths stay far below R16's reactive-return thresholds (return $X/R \le 5.04$ in `RETURN_XR` vs proved thresholds $\ge 13.29$), especially when metallic sheaths, armour, or bonded PEN paths are present;
2. whether real coupling ratios $|b|/|a|$ stay below $4.57$ (`RETURN_XR`) / $5.294$ (`BAND_THRESHOLD`) / $5.912$ (`SIGNED_THRESHOLD`); and
3. how often real untransposed geometries sit near the two-way or three-way $|c_S|$ ties that drive narrow first-order windows (`FIRST_ORDER_WINDOW`) or double failures (`FIRST_ORDER_BOTH`).

**Bottom line (negative finding on public data availability):** Public, machine-readable, **measured** 4x4 (or untransposed 3x3) LV phase-impedance matrices are **scarce**: we located no open benchmark dataset tabulating measured 4x4 matrices across a fleet of deployed LV lines. Almost all publicly circulated LV impedance tables are either:
* **symmetric sequence impedances** ($R_1, X_1, R_0, X_0$), which encode transposed equivalents and cannot test phase asymmetry or $|c_S|$ near-ties; or
* **analytical Carson / Kersting calculations** from nominal conductor geometries (the same model family already evaluated in `RETURN_XR` and `UNTRANSPOSED`).

We did locate one open-access laboratory/field validation paper on German LV cables (`Geis-Schroer et al., Energies 2021`, DOI `10.3390/en14051265`) whose Appendix A (`Table A1`) and `Table 7` report NAYY / NAYCWY line parameters and measured capacitances, though automated retrieval returned an HTML wrapper rather than the numerical table body; the values were extracted on 24 December 2026 (see §4 and [GEIS_SCHROER](GEIS_SCHROER.md)).

## 1. Public sources checked and comparison against RETURN_XR

Assuming a symmetric sequence table represents $V = su + aI + b\,\mathbf{1}\mathbf{1}^T I$ (as in `EU_RETURN`), we convert via $a = R_1 + jX_1$ and $b = ((R_0 - R_1) + j(X_0 - X_1))/3$. Note that **all** sources in the table below are **symmetric sequence** descriptions — they can check return $X/R$ and $|b|/|a|$ only, **not** untransposed asymmetry.

| Source | Epistemic type | Cable / feeder | $R_1$ ($\Omega$/km) | $X_1$ ($\Omega$/km) | $R_0$ ($\Omega$/km) | $X_0$ ($\Omega$/km) | Derived $\|b\|/\|a\|$ | Derived return $X/R$ | Phase $X/R$ |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| IEEE European LV Test Feeder v2 (from `EU_RETURN.md` §1) | Published benchmark sequence codes (Kron-reduced) | 4c_.06 to 4c_185 (4-core) | 0.089–0.469 | 0.0675–0.0750 | 0.319–1.581 | 0.0760–0.0930 | 0.487–0.805 | 0.009–0.039 | 0.159–0.758 |
| Nexans `TFXP 1 kV` 4x95A Al (XLPE/PVC, 50 Hz, 20 °C) | Manufacturer datasheet (`nexans.no`) | 4x95 mm² Al, equal neutral | 0.320 | 0.075 | 1.280 | 0.310 | 1.0024 | 0.2448 | 0.2344 |
| Nexans `TFXP 1 kV` 4x150A Al (XLPE/PVC, 50 Hz, 20 °C) | Manufacturer datasheet (`nexans.no`) | 4x150 mm² Al, equal neutral | 0.206 | 0.072 | 0.824 | 0.310 | 1.0116 | 0.3851 | 0.3495 |
| Nexans `TFXP 1 kV` 4x240A Al (XLPE/PVC, 50 Hz, 20 °C) | Manufacturer datasheet (`nexans.no`) | 4x240 mm² Al, equal neutral | 0.125 | 0.072 | 0.500 | 0.310 | 1.0263 | 0.6347 | 0.5760 |
| `RETURN_XR.md` §3 (4-core cable, source-only, 50–60 Hz) | Modified Carson model (full/half/quarter neutral) | 35–300 mm² Al/Cu | — | — | — | — | 1.00–4.57 | 0.056–1.551 | — |
| `RETURN_XR.md` §3 (4-core cable, multi-earthed, 50–60 Hz) | Modified Carson + Kron reduction (10–10⁴ Ωm) | 35–300 mm² Al/Cu | — | — | — | — | 0.54–3.17 | 0.617–2.531 | — |

### Reading the Nexans TFXP datasheet numbers honestly

* Notice the **exact algebraic pattern** in the Nexans `TFXP 1 kV` rows:
  * $R_0 = 4.000 \times R_1$ exactly for all three sizes (`1.280/0.320 = 4.000`, `0.824/0.206 = 4.000`, `0.500/0.125 = 4.000`), which corresponds to $R_n = R_p$ (`R_0 = R_1 + 3 R_n`) — i.e., **source-earthed full-neutral metallic return** with no earth parallel path assumed.
  * $X_0 = 0.31\ \Omega$/km is **identical** across 95, 150, and 240 mm².
  * Consequently, the Nexans values are **standard calculated/tabulated vendor values** rather than raw drum measurements, and they land squarely inside `RETURN_XR`'s source-only four-core cable band (`|b|/|a| = 1.0024–1.0263` vs `1.00–4.57`; return $X/R = 0.2448–0.6347$ vs `0.056–1.551`).
  * They provide an **independent sanity check** on the magnitude of $a$, $b$, and return $X/R$ for full-neutral 4-core Al cables, while confirming that **vendor datasheets generally omit $R_0, X_0$** altogether (or tabulate symmetric metallic-return approximations) and never give raw untransposed 4x4 entries.

* Note that the Nexans `TFXP 1 kV` datasheets (`4G95A`, `4G150A`, `4G240A`) were checked via web-search summaries pointing to `nexans.no` product pages (re-confirmed on 20 December 2026); the raw PDF datasheets were not downloaded and checksummed in this session. Treat them as indicative vendor table values until checked directly against the manufacturer PDF.

## 2. Other major standards and open network libraries checked

* **ENWL / UK Low Voltage Network Solutions (LVNS):** ENWL's public LV network modeling notes (`Table C1 – LV Network Cable Type Data`, `enwl.co.uk`) list $R', X', R_0', X_0', R_n', X_n', C', C_0'$. For 2-core and 4-core cables, the modeling notes state that neutral impedance is set equal to phase impedance and **phase-to-neutral mutual impedance ($R_{pn}', X_{pn}'$) is frequently set to zero** in simplified PowerFactory network models. Thus UK LVNS modeling assumptions are **less** detailed than `UNTRANSPOSED`'s 4x4 Carson model and cannot supply measured untransposed matrices.
* **IEEE European LV Test Feeder v2:** Already pinned by SHA-256 in `eu_case.py` and audited in `EU_RETURN.md`. Uses 10 Kron-reduced symmetric sequence line codes ($C_1 = C_0 = 0$) derived from utility tables rather than raw 4x4 measured matrices. Notice its four-core $X_0 - X_1$ is much smaller (`0.006–0.019 Ω/km`) than Nexans TFXP (`0.235–0.238 Ω/km`), giving return $X/R = 0.009–0.039$ vs Nexans `0.245–0.635` — consistent with the IEEE benchmark assuming a heavily bonded/multi-earthed/screened UK cable construction vs Nexans's source-only $R_0 = 4 R_1$, $X_0 = 0.31$ convention. (Even the larger Nexans value is still ~20.9x below the lowest reactive-return threshold of 13.29.)
* **William H. Kersting (*Distribution System Modeling and Analysis*):** Uses modified Carson equations with 6x6 primitive matrices for 3-phase concentric-neutral cables (reduced by Kron reduction to 3x3). This is the same analytical model family as `RETURN_XR` and `UNTRANSPOSED`, not independent measurement data.
* **IEC 60909 (-0 and -2):** Standardizes conservative short-circuit impedance approximations and tables for fault-rating safety margins (not exact operating-point 4x4 phase-impedance matrices).
* **CIGRE Technical Brochure 531 (2013, WG B1.30) and update WG B1.90:** TB 531 is the standard analytical framework for cable sequence impedances, earth-return coupling, and metallic sheaths (semi-empirical for pipe-type cables). CIGRE formed **WG B1.90** (*Cable Systems Electrical Characteristics – Update TB 531*) primarily to refine positive- and zero-sequence formulas for modern (especially three-core armoured submarine) cables where earlier formulas oversimplify magnetic armour and screen return paths — a related reminder of `RETURN_XR` §8's caveat that metallic sheaths and steel wire armour (not modeled in `RETURN_XR`) are the main unverified physical mechanism that could shift LV return $X/R$.

## 3. Targeted academic measurement literature found

1. **Geis-Schroer, J., Hubschneider, S., Held, L., Gielnik, F., Armbruster, M., Suriyah, M., & Leibfried, T. (2021).** *"Modeling of German Low Voltage Cables with Ground Return Path."* *Energies*, 14(5), 1265. DOI: `10.3390/en14051265` (open access, CC BY 4.0).
   * Directly addresses standard German LV cables: **NAYY** (four-core sector-shaped Al phase + neutral/PEN) and **NAYCWY** (sector-shaped Al phases + concentric Cu wire shield/PEN).
   * Combines field measurement data (phase, neutral, and ground currents) and laboratory cable-parameter measurements (using precision power analyzer ZES Zimmer LMG500) with analytical parameter calculations (Appendix A, `Table A1`) and measured capacitances (`Table 7`).
   * **Retrieval limitation:** Automated `curl` to MDPI's XML endpoint returned a 54 KB HTML page containing a Cloudflare Turnstile challenge (`Download the XML | MDPI`, saved locally in scratch), and `search_web` did not return the numeric matrix entries of `Table A1` or `Table 7`. We did not attempt to bypass the challenge and did **not** transcribe or infer any unretrieved numbers.
2. **German standard NAYY 4x150 / 4x240 catalogue values (e.g. `pandapower`, Nexans, TT Cables):** `NAYY 4x150` has $R_{20} = 0.206\ \Omega$/km, $X \approx 0.08\ \Omega$/km; `NAYY 4x240` has $R_{20} = 0.125\ \Omega$/km, $X \approx 0.08\ \Omega$/km. Literature models cite wide $R_0/R_1$ ranges (`~2–4` for metallic return, higher with earth-return soil paths) and $X_0 \approx 0.08–0.36\ \Omega$/km, matching the spread between multi-earthed/sheathed and source-only cable models in `RETURN_XR`.
3. **Laboratory multi-conductor short-open (SO) LCR/VNA extraction papers** (e.g., *Transactions of the Korean Institute of Electrical Engineers*, `tkiee.org`) and **smart-meter AMI impedance-estimation papers** (e.g., *IEEE Trans. Power Delivery*, *CIRED*, *arXiv*): describe measurement and estimation procedures for 4-wire LV impedance matrices, typically without publishing standardized multi-geometry raw 4x4 reference datasets.
4. **SWA (Steel Wire Armoured) 4-core LV cable schedules:** Commercial datasheets (e.g., Prysmian, Nexans, Cleveland Cable, Eland Cables, BS 5467/BS 6724 schedules) vary widely depending on whether zero-sequence current is assumed to return via the neutral core, the steel wire armour, or both in parallel — again requiring manufacturer engineering schedules rather than open measured 4x4 matrices.

## 4. What this means for R16 (and what remains open)

* **Nothing contradicts `RETURN_XR`'s return-$X/R$ conclusion:** Every public vendor/benchmark symmetric cable datum retrieved here has return $X/R \le 0.635$ (and $|b|/|a| \le 1.03$ for full-neutral 4-core cables), far below R16's proved thresholds ($\ge 13.29$ for $|b| \le 2|a|$).
* **The asymmetry and armoured/sheathed-return questions remain open against field data:** Because public sources publish either symmetric sequence values or analytical Carson calculations, this search did **not** obtain measured untransposed 4x4 matrices that could directly test:
  * how far real sector-shaped cores (`NAYY`, `NAYCWY`) and unequal overhead rack spacings deviate from `UNTRANSPOSED`'s round-conductor Carson matrices,
  * how often deployed LV lines sit near the 2-way (`FIRST_ORDER_WINDOW`) or 3-way (`FIRST_ORDER_BOTH`) $|c_S|$ ties, or
  * whether real bonded concentric Cu shields / SWA armour / parallel water-pipe earths shift return $X/R$ significantly above `RETURN_XR`'s `5.04` model ceiling (as flagged by CIGRE WG B1.90's update to TB 531).
* **Update, 24 December 2026: the Geis-Schroer paper has now been read, in [GEIS_SCHROER](GEIS_SCHROER.md).** The MDPI PDF downloaded normally. `Table A1` holds *calculated* resistances and self and mutual inductances for each conductor, not sequence impedances. The measured values appear only as plotted points in Figures 13, 15 and 16, which are vector graphics and could be read exactly. They give one complete measured 4x4 matrix, for a 100 m NAYY-J 4x150 cable, except that mutual resistances are not reported: return $X/R=0.336$ and $|b|/|a|=1.015$ with the return in the cable. Three-core NAYCWY cables with a concentric return come out at $X/R$ 0.014-0.027 from calculated or part-measured parameters. All are inside the proved region. The ground return itself was not measured as an impedance, so the bonded-shield, armour and parallel-pipe question above stays open for measured data.

## Sources

* IEEE PES Test Feeders — European LV Test Feeder v2 (pinned via `eu_case.py` / `EU_RETURN.md`).
* Geis-Schroer, J., Hubschneider, S., Held, L., Gielnik, F., Armbruster, M., Suriyah, M., & Leibfried, T. (2021). *Modeling of German Low Voltage Cables with Ground Return Path.* Energies 14(5), 1265. `https://doi.org/10.3390/en14051265` (accessed via search summary only; PDF tables not parsed).
* Nexans Norway `TFXP 1 kV` datasheets (`4G95A`, `4G150A`, `4G240A`), surfaced via search summary on `nexans.no` (raw PDFs not archived).
* ENWL Low Voltage Network Solutions (LVNS) modelling notes (`enwl.co.uk`, Table C1 description via search summary).
* CIGRE TB 531 (*Cable Systems Electrical Characteristics*, 2013, WG B1.30) and WG B1.90 scope summary (`e-cigre.org` / `cigre-usnc.org`, laying groundwork for TB 908).
* Kersting, W. H., *Distribution System Modeling and Analysis* (CRC Press), Ch. 4 (already cited in `RETURN_XR.md`).
