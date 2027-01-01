# Passive mine tailings, rebuilt blind

> **Later findings (1 January 2027):** a coarse expected cost now exists for the idle Mount Keith tailings, $706-728 a net tonne, possibly several times too low ([pruned_e20](../../pruned_e20/README.md)).

**Rebuild by one AI session, corrected by a second, 31 December 2026. Desk work only:** no measurement, no expert review. The first model was frozen ([frozen.csv](frozen.csv), 05:03 KST) before the study under `routes/` was opened. Costs are 2025 USD per net tonne of additional CO2 removed from air; storage is carbonate (class A). Tags: [S] opened source, [D] computed in [replication.py](replication.py), [A] assumed, [U] unverified.

## Findings

1. **No variant reaches $5, $10 or $20 at a known mine's brucite grade.** Corrected best cases are $33 (thinner lifts), $44 (tilling) and $33 (enzyme or microbes) [D on A]. Each needs an operating mine and a gain nobody has measured there.
2. **The study's $11.6, $8.7 and $8.8 do not hold.** Its tilling figures ($400 central, $41 best) do.
3. **Tailings supply nothing documented at $20 or less.** The named mine is idle, so no new lifts are being laid.

**Sentence for the summary:** Changing how brucite-bearing tailings are laid, tilled or dosed has no measured mine-scale gain that can be costed; on paper it costs about $33-44 per net tonne at best and $350 or more in the middle, and documented supply at $20 or less is zero.

## Comparison (large mine, $ per net tonne)

| Variant | Case | Frozen | Study | Reconciled [D on A] |
|---|---|---:|---:|---:|
| (a) thinner lifts, rotation | worst | over 10,000 | over 1,000 | over 1,000 |
| | central | 865 | 222 | 350 (220-865) |
| | best | 38 | 11.6 (8.7 at 5 % brucite) | 33 (26-66) |
| (b) tilling | worst | over 10,000 | about 6,000 or no gain | no useful removal |
| | central | 412 | 400 | 420 (830 with a hired dozer) |
| | best | 23 | 41 | 44 (to 130) |
| (c) enzyme or microbes | worst | none | none | no removal |
| | central | 671 | 288 | none shown; 290-990 if the assumed gain is real |
| | best | 20 | 8.8 | 33, paper only |

Reasons are in [comparison.csv](comparison.csv); corrected inputs and sensitivities in [check.csv](check.csv).

## What has been measured

- **Baseline.** Mount Keith takes up about 2.4 kg CO2/m2/y over 16.6 km2, or 39,800 t/y ([Power 2014](https://www.mdpi.com/2075-163X/4/2/399), [Power 2020](https://www.remineralize.org/wp-content/uploads/2022/01/Power-et-al-2020.pdf)) [S]. It is a field-calibrated estimate and earns no credit.
- **Share of brucite reacted: sources conflict.** All the brucite at 2.5 % would bind 166,000 t/y [S, D], so today's share is 24 %. [Slides](https://www.mriwa.wa.gov.au/wp-content/uploads/2025/06/Oskierski-Tech-MRIWA.pdf) citing Wilson 2014 say about 55 % [S, second-hand], which implies 1.1 % brucite [D].
- **Slower deposition.** The authors' reasoning is that burial cuts off air. Power 2020 recommends a larger footprint or thinner flows [S]. The slides quote Wilson's model: over 80 % reacts if deposition falls from 50 to 25 cm a year. From 55 %, that adds about 18,000 t/y, and at most 33,000 [D]. No field test of the change was found.
- **Tilling.** Churned [Baptiste cells](https://fpxnickel.com/blog/2021/06/09/fpx-nickel-reports-expanded-field-tests-demonstrating-the-baptiste-deposit-has-unique-potential-to-become-the-nickel-industrys-first-large-scale-carbon-neutral-operation/) (37 kg, 12 cm, outdoors) took up 5.8 against 2.5 g/kg in 83 days [S, company]. That is 21-28 t/ha/y of gain if it lasted all year [D on A]. Laboratory boxes show an early doubling, then [faster drying](https://www.remineralize.org/wp-content/uploads/2022/01/Direct-Measurement-of-CO2-Drawdown-In-Min-Wastes.pdf) [S]. Company claims for the Mount Keith trial conflict and have no published data ([evidence note](../../evidence/tailings/README.md)).
- **Enzyme or microbes.** Carbonic anhydrase sped brucite carbonation by up to 240 % in slurry fed 10 % CO2 ([Power 2016](https://doi.org/10.1021/acs.est.5b04779)) [S, abstract via PubMed]. The one field plot found, 11 weeks at [Woodsreef](https://eprints.whiterose.ac.uk/137279/1/minerals-07-00191-v2.pdf), used acid first and found limited carbonation, held back by water and carbon supply [S].

**Ruling on gains.** Documented: zero for all three at a mine. Central: 11,000 t/y for (a) and 20 t/ha/y for (b) [A]; none for (c). Best: a doubling of passive uptake for (a) and (c) [A], and 28 t/ha/y for (b).

## What the change costs

- **(a)** I found no quotation for thinner lifts. The low value is one mine plan's tailings-operation line, $0.024 per tonne of tailings; the central is $0.09 ([deposition note](../../minerals/deposition/README.md)). In a [copper-mine study](https://papers.acg.uwa.edu.au/d/702_28_Scola/28_Scola.pdf), cell deposition cost $25.2M a year against about $11.5M for a thickened alternative [S]. At the central gain, $0.09 is $90 per gross tonne of CO2 before water and overhead [D]. Doubling the area costs $240-750 with Wilson's gain [D].
- **(b)** The best case assumes $25 per hectare per pass and 20 passes. A farm rate ($46.5) gives $63; weekly passes at that rate, closer to the test, give $130; a hired swamp dozer is $185-230 a pass. Fresh beaches must first be firmed by lighter machines (evidence note) [S]. How often is unknown.
- **(c)** The best case is 1 kg/ha, six times a year, at $20/kg [A]. That is about 4 mg/L in the top 10 cm of pore water, against 2,500 mg/L in a [bench capture test](https://www.osti.gov/servlets/purl/1222645) [S, D], a different use. No price per kilogram was found.

## Monitoring and registry at one mine

The [ancillary note](../ancillary/README.md) gives $8-17 per tonne at 100,000 t/y. These cases deliver 25,000-35,000 t/y. With a $0.3M fixed programme [A], one $62 sample per hectare a year and a $6 fee, the best cases carry $17-22 [D]. The frozen $3 fee applies at about 1 Mt/y. The $6 published at 100,000 t may still be low here. **The fee alone exceeds $5.**

[Isometric's protocol for open-air mineralization](https://registry.isometric.com/protocol/open-system-ex-situ-mineralization/1.1) [S] accepts active and closed, partly saturated facilities. It requires:

- a project-specific counterfactual, measured before and throughout the project at the same density as the treated area. Where a control plot is used, about 2.5 % of the area is recommended, run as usual;
- records, sampling and full-depth profiles for each new deposit, and reporting where deposition rates differ between control and treated areas;
- measurement: models alone are "not sufficient for Crediting".

For (a), the treatment is itself a change in deposition rate. A mine would therefore have to keep a representative zone on the old schedule [inference]. Wilson's model could guide a project but could not be credited.

## Documented supply

An idle mine with a modeled gain is not documented supply, for three reasons:

- thinner lifts need new tailings, and Mount Keith has received none since 2024. Tilling it could reach only a one-off surface stock, about 19 t/ha in 10 cm at 2 % brucite [D];
- the 55,000 t/y is a model result with 2.5 cm lifts that no opened source supports. It exceeds all the unreacted brucite if the 55 % share is right;
- at the study's own gain, the corrected best is $26.

**The frontier note should say:** "Documented supply at $20 or less: none on central values; on best values only, 0.04 Mt/y at one ash deposit ($17.8 best, $135 central, not rebuilt). Mount Keith tailings are removed: idle, with an unmeasured gain."

Later finding, 31 Dec 2026: the ash deposit has since been [rebuilt and checked](../ash/README.md): no useful removal on documented values, about $370 central (200-420) at about 6,000 t/y, and about $36 best (28-67) at up to 30,000 t/y, hypothetical. Documented supply at $20 or less is therefore zero on best as well as central values, and the frontier note now says so.

## What $5 and $10 would need

- With 35,000 t/y, $5 allows $175,000 a year for everything, less than the assumed fixed monitoring programme [D].
- The company estimate for churning (60 tons per acre a year, [Trellis](https://trellis.net/article/mining-waste-carbon-removal/)) [S, claim] gives $13 at best costs, not the frozen $9.8 [D]. With passive uptake it needs 172 t/ha/y; all the brucite delivered at 2.5 % binds about 100 [D]. It should not be used.

**Potential, not supply:** brucite in the world's roughly 419 Mt/y of ultramafic residues ([IEAGHG 2022](https://publications.ieaghg.org/technicalreports/2022-10%20Mineral%20Carbonation%20using%20Mine%20Tailings%20%E2%80%93%20A%20Strategic%20Overview%20of%20Potential%20and%20Opportunities.pdf)) [S] might add 0.1-2.5 Mt CO2/y on assumed shares [D on A].

## Independent check (31 Dec 2026, second AI session)

**Confirmed.** All CSVs reproduced byte for byte before edits; frozen values match; the ledger has the 15-column header and no row at or below $5.

**Corrected (old to new).**

- Best (a) 14-38 to 33; (b) 41 (23-50) to 44; (c) about 20 to 33. Central (a) about 220 to 350; (c) 290-670 to "none shown".
- **The Wilson reading.** The post-freeze run ($38 best, $213-308 central) took 80 % of 2.5 % brucite but subtracted a baseline that the same slides call 55 %. The gain falls from 76,000 (net, best) to 18,000-33,000 t/y (gross). Doubling the area raises uptake 1.45 times, not "much stronger" than the study's twofold.
- **Enzyme area error.** The model treated 70 % of the area and credited all of it. On frozen inputs, best 20 becomes 27 and central 671 becomes 973.
- Registry fee $3 to $6 (best); sampling added.

`frozen.csv` is unchanged. Superseded `results.csv` rows are labeled.

**Not checked.** Wilson 2014 returned 403 (full text and an abstract page) and was not pursued. Harrison 2013 was not opened. Costs of dam safety, asbestos, dust and delayed credit remain unpriced; each would raise the totals.

## Later findings that affect this note (31 Dec 2026)

Cross-note audit. The files above are unchanged.

- (1 Jan 2027 session) **Heat activation, later note.** [serpentine_e20](../../serpentine_e20/README.md) examines heat-activated serpentine left in ordinary air at the Bell Mine: checked: expected about $1,650 to $2,030 a net tonne (two sets of judged inputs), floor $96, against a contract price of $492 (corrected, 1 January 2027, from a provisional $1,530).
