# EPA's methane proposal misnames a source and sets site costs against well profits; neither slip is shown to change its choice

25 December 2026. AI check of [91 FR 68234](https://www.govinfo.gov/content/pkg/FR-2026-10-29/pdf/2026-22082.pdf), without independent review. The comment period closed on 18 December. Nothing has been sent. Claims from [US_WINDOWS.md](../../US_WINDOWS.md); arithmetic in [check.py](check.py).

| Claim | Verdict |
|---|---|
| 1. 1.0 million tons credited to Omara | **Wrong attribution, confirmed.** No effect found on the rule's numbers |
| 3. Site costs against well profits | **Mismatch in the preamble.** Small if sites average 1.03 wells; unknown for large sites |
| 2. 0% of sites above 40 tons | **Not settled.** Possible only under an assumption the preamble does not state |

## 1. The 1.0 million tons is DOE's, not Omara's

p. 68306: "Omara et al. estimate that natural gas producing marginal wells account for the majority of methane emissions from marginal wells at 640,000 ± 80,000 ton/yr … and oil producing marginal wells emit 360,000 ± 50,000 ton/yr".

- The footnote says "Id.", meaning the [DOE study](https://doi.org/10.2172/1865859). The two parts sum to the 1,000,000 ± 140,000 the page credits to DOE.
- [Omara et al.](https://doi.org/10.1038/s41467-022-29709-3) report **4 million metric tonnes a year (95% interval 3–6) from low-production well sites** (15 boe a day or less), 54% (37–75%) of 7.6 million from all well sites. That is about **4.4 times** DOE's figure, if "ton" means short tons.
- "About 50 percent" for Omara is right, but agreeing shares hide disagreeing totals: DOE's national figure is about 2.1 million tons (inferred from a chart read only in search results).

**Consequence: none found.** The preamble uses 1.0 million tons only in this profile section. The cost test uses model plants. EPA itself says DOE's figures are below its model well. The technical support document (TSD) was not opened.

The same page puts EPA's earlier estimate of the marginal share at "approximately 60 percent"; the [impact analysis](https://www.epa.gov/system/files/documents/2026-10/san-12726-ong-reconsideration-2-nprm-ria.pdf) (RIA §2.2) says 47–53%. Scopes may differ.

## 3. Costs are per site, profits per well

- p. 68302 gives annual profit for "the average marginal gas well ($11,793)" and oil well ($43,064). Table 8 (p. 68311) says "Wells"; the RIA deducts $3,000 operating cost per **well**.
- Tables 9, 24 and 26 give costs per **site** and divide them by those profits.
- A marginal site is all marginal wells totalling 15 boe a day or less. It can hold several; the preamble gives no number for its model plants.

Omara find 1.03 wells per low-production site. EPA's rejections rest on large gas sites in the 6 boe-or-less group (implied profit $4,378):

| Cost as % of profit | As published | 1.03 wells | 2 wells |
|---|---:|---:|---:|
| Alternative 2 (proposed) | 61.6 | 59.8 | 30.8 |
| Alternative 3 (rejected, "greater than 90") | 94.3 | 91.5 | 47.1 |
| Alternative 4 (rejected, "greater than 125") | 126.5 | 122.8 | 63.3 |
| p. 68315 total ("over 120") | 124.5 | 120.8 | 62.2 |

**At 1.03 only "greater than 125" fails, narrowly.** "Greater than 90" holds up to 1.047 wells. Large sites can include multi-well sites, so their average may be higher; then every percentage falls in proportion. The order of the alternatives does not change, and EPA states no fixed pass mark. **Settled by:** wells per large model site in the Marginal Well TSD.

**Two related slips:**

- Table 9 divides the same $89,393 sales-line cost by $43,064 in one row (208%) and by $171,732, the higher-producing wells' profit, in the next (52%). Both use the higher-producing site's 55.73 tons, so 52% is the consistent figure.
- Table 8's profits differ from RIA Tables 2-7 to 2-9 (low-price gas $7,916 against $8,500). Using the RIA's $4,500 for the 6-or-less group gives 91.7% and 123.1%.

## 2. The 0% share

p. 68309 puts associated gas at 10.9 tons on average, "over 100 tpy" at 15 boe a day. p. 68324 puts 10% of marginal sites above 20 tons unsold and **0%** above 40. Table 9's note gives 55.7 tons for the 6–15 group, which holds 15% of marginal oil wells (RIA Table 2-2).

So 0% requires that essentially none above 40 tons is unsold, although 50% of oil sites are assumed unsold. That is possible if every large producer has a sales line, but it is not shown. The four alternatives use the 20-ton line, so it does not move their ranking. **Settled by:** the TSD's weighting basis.

## What a late comment could usefully say, if anything

**Not worth filing alone.** Within a broader filing: credit 640,000 + 360,000 to DOE and report Omara's 4 million tonnes; state profits per site, with wells per model site; use one profit basis in Table 9 and reconcile Table 8 with the RIA; show why no site above 40 tons is unsold.

## Strongest counter-argument

Low-production sites mostly have one well, and a common divisor does not reorder EPA's alternatives.

## How it was checked

- **Read:** the govinfo text and PDF around pp. 68302–68333 (tables as images); RIA §2 and Table 1-2; Omara's main text through PubMed Central (nature.com returned an error; supplements not read).
- **Read only in search results:** DOE study figures and chart. Filed comments: an [18-state attorneys general letter](https://oag.ca.gov/system/files/attachments/press-docs/2026-12-18-final-methane-recon-cmts-w-appendix.pdf) reportedly attacks the marginal-well profitability analysis, and one individual comment reportedly asks for the model-site assumptions. No summary showed these points; no EDF coalition text was found. **That does not show nobody raised them.**
- **Calculated:** check.py; well counts are illustrations.
- **Unknown:** the TSD; wells per large model site; what the filings say in full.
