# Potent gases: where a rule text leaves a strong greenhouse gas unpriced or miscounted

25 December 2026. AI checks of public rule texts and data, without independent review. Nothing here has been sent to any ministry, company or researcher. These are readings of rules and published figures. None is a measured emission cut.

**The question for each gas is the same.** Does the rule that is supposed to price or limit the gas actually reward a cut, and is the gas counted the way it is emitted? The model case is [N₂O in Chongqing](../industrial-n2o/CHONGQING.md), where allowances equal emissions. Each first reading below had a second AI check the same day, except where marked. One headline was replaced and one was narrowed.

| Gas and place | What the note finds | Size, Mt CO₂e a year | After the second check | Next dated step |
|---|---|---:|---|---|
| [PFCs from aluminium, China](ALUMINIUM_PFC.md) | The national carbon market computes CF₄ and C₂F₆ as metal output times a constant. A smelter that ended every anode effect would report the same figure | Counted about 6.5; plausibly 25–55 | Headline held. A single estimate became a range, and one quotation was fixed | Next yearly allocation plan, probably consulted in mid-2027 |
| [Coal mine gas, China](COAL_GAS.md) | Drained gas of 8–30% methane in streams under 10 m³ of pure methane a minute is neither banned by the new standard nor creditable | Not sized. The ministry's 50 for the whole standard rests on "if half" | Narrowed: a general duty in the 2026 environmental code may cover this gas | Standard binds existing mines on 1 April 2027 ([test planned](../methane-repairs/coal-watch/)) |
| [HFC-23, China](HFC23.md) | The 2025 standard credits destroyed gas as burner inlet flow times a rate that may be the design value | Excess seen from the air over eastern China: about 69 ± 10 | **First headline replaced**, along with a claim about downtime | Parties are encouraged to share data by 1 March 2027. We found no route for public submissions |
| [HFC-23 burners in permit reports, China](HFC23_PERMITS.md) | Quarterly permit reports for 20 sites show month by month whether named burners were on. One plant reports its HFC-23 burner off in five months of nine; storage, sale or transfer could account for the gas | At most about 0.07–0.21 thousand t, against a gap of about 4.7 | Held at source; title and framing made fairer ([check](HFC23_PERMITS_VERIFY.md)) | A verifier could match the months against storage and sales ledgers. Nothing for us to send |
| [SF₆, China](SF6.md) | No loophole of that kind. The 2025 credit method is cautious and small. Venting and leaks carry no carbon price | Official 101–103; credits could reach about 1 | **Negative result held** ([check](SF6_VERIFY.md)). Three small drafting flaws found | National control plan, no date found |
| [NF₃, Korea](KOREA_NF3.md) | A 2026 amendment made NF₃ a legal greenhouse gas and excluded it from the carbon market and company targets, with no end date | Inventory 1.7 for 2021; air study 10.5 ± 1.6 | Second check pending | Company statements due 31 March 2027; sector targets 30 June 2027 |

| [Gases lost in chemical feedstock use, world](FEEDSTOCK.md), [air tests in Europe](FEEDSTOCK_EU.md) | The ozone treaty's panels now assume a loss of 3.6% of production, not 0.5%. The one plant measured from the air (Dordrecht, 2022) lost about 0.25%. The November 2026 meeting decided nothing, China's detailed measures cover carbon tetrachloride and HFC-23 only, and the EU must assess feedstock uses by 31 December 2027 | About 105–200, direct warming only: about 100 rests on what the air shows, the rest on whether HCFC-22 plants lose 3.6% or nearer 0.25% | [Second AI check](FEEDSTOCK_VERIFY.md) done and applied. The Dordrecht paper itself was not read; its public data give 51–59 t against the published 62. Scientists and two campaign groups already press this at the treaty | Treaty meeting 25–29 October 2027; EU assessment due 31 December 2027 |
| [HFC-23, Korea](KOREA_HFC23.md) | The treaty entry of zero covers only the one factory, which sells its by-product. Korea's own UN figures show 184 t emitted by users in 2022, against 230 ± 20 t seen in the air in 2023 | Unexplained remainder about 0.9 (0.4–1.4), not established | **Mostly negative.** Not second-checked | None. An information request is drafted, unsent |

**Only the HFC-23 gap and the feedstock losses are clearly above 0.1% of world emissions** (about 58 Mt), and others already work on both. The aluminium gap may be half that size. SF₆ is large but has no single rule to fix. The Korean gap is small on a world scale. It matters because the repository's owner can comment on Korean rules directly.

## What a later session can do

1. **Aluminium.** When the 2027 allocation plan is put out for comment, ask for a measured option for PFCs. The clause numbers and the arithmetic are ready in the note.
2. **Coal gas.** Run the [planned comparison](../methane-repairs/coal-watch/) of satellite detections before and after 1 April 2027.
3. **HFC-23.** Ask whether formula 11 uses a measured or a design destruction rate in practice. The verification guidance due under the standard would show it.
4. **NF₃.** Read the 2026 company statements when they appear. Check whether the fourth allocation plan treats NF₃ as reported but unallocated.
5. **Feedstock losses.** Watch for the European Commission's assessment of feedstock uses (due by 31 December 2027) and compare reported with implied losses in the US and EU plant data, which were not opened.

Scripts: each note names its own (`aluminium_pfc.py`, `coal_gas.py`, `hfc23.py`, `sf6.py`, `korea_nf3.py`, `korea_hfc23.py`, `feedstock.py`). Run them with `python3 -I`.
