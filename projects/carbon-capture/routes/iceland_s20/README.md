# Air capture beside geothermal plants on basalt: can an established plant cost 20 % of today's?

> **Later finding (2 January 2027):** of the 59,000 t a year of air capture in the Hellisheidi draft permit, 44,000 are named for another company's two plants; about 15,000 are open. No cost figure here changes ([source audit](../evidence/verification_s20/README.md)).
>
> **Later finding (2 January 2027):** this note's script lacks corrections since made to the fourth design: the packed surface (about 1.33 times more is needed; $11 on its figure (c)), 30 plants before the stable state instead of 100 (about $13) and the cooling-tower air of an average station instead of the largest (about $8). It was not re-run: its figures are too low, and its verdict, a miss, is unaffected ([fourth design](../iceland4_s20/README.md)).

AI model results from desk work, 2 January 2027. Nothing was measured, nobody was contacted, no expert has reviewed this. **Every design here is a paper case.**

**No: the design has a steady-state expected cost of $280 a net tonne in Iceland (30.5 % of today's $919) and $340 in the Kenyan Rift (37.8 % of $898).** The target is $184 and $180. If everything works it costs $174 (18.9 %) and $211 (23.5 %); Iceland's is under 20 %, but that figure does not decide.

2025 US dollars per net tonne from air; class A (basalt); capital at 7.5 %; no credits. Tags: [S] source opened, [U] search summary, [N] sibling note, [D] computed by [`iceland_s20.py`](iceland_s20.py) (untagged too), [A] judged.

## The four figures

| | Iceland | Kenya |
|---|---:|---:|
| Today's cost C0; 20 % of it | 919; 184 | 898; 180 |
| (a) Floor: physics and commodity prices | 24 (2.6 %) | 32 (3.6 %) |
| (b) Steady, if it works | 174 (18.9 %) | 211 (23.5 %) |
| **(c) Steady-state expected** (80 % range) | **280 (30.5 %)** (219-365) | **340 (37.8 %)** (271-435) |
| (d) Counting the road there | 338 (36.8 %) | 428 (47.7 %) |
| First plant, expected (context) | 840 | 962 |

Neither place passes on (c) or (d). Against the low end of C0 ($627; $428), (c) is 45 % and 79 %.

**(b) is the favorable case:** 90 % output, no closures or credit shortfall, 4 kg of sorbent (the (c) mean is over 8), 2.8 MWh of heat, an average site.

**Which plant:** after 100 plants of 0.1 Mt, capital 8 % cheaper per doubling (2-15 %) [N, [buydown_e20](../buydown_e20/README.md)]. These places cannot hold them; the learning must happen elsewhere, unpriced. With one plant's learning (c) is $349 and $417; after 10,000, still 26 % in Iceland.

**(d)** is 38 % (c) and 62 % a fallback, dry amine racks on brine ($374; $482): the chance from sibling notes that the stable state never comes [N, A]. The fallback's own failure is not counted, so (d) leans low. (c) keeps some not-yet-established spread; with all gates below met it is still $216 and $269.

## The design, stated before computing ([design_first.txt](design_first.txt))

- **Air:** warm, saturated air from the station's wet cooling tower, **moved by our own fans** (126 kWh a tonne) through packing wetted with 1 M potassium sarcosinate, about twice as fast at 25 C as at 5 C [D on S]. One plant needs about half of Hellisheidi's tower air, scaled from an Olkaria unit [D on S, A]; no Icelandic tower air flow was found. The station's own geothermal gas must be kept out.
- **Release:** a stripper near 110 C on 120 C separated water; 2.8 MWh of heat a tonne [N]. Solvent loss 4 kg ([spec_t3](../spec_t3/README.md)); heat use from [geo_basalt_t3](../geo_basalt_t3/README.md).
- **Storage:** gas dissolved in injection water at 21 bar, 61 t a tonne by the Hellisheidi draft permit [S]; at 1 bar, $252 for storage against $22.
- **Release plant price:** amine capture equipment [S, [IEAGHG](https://publications.ieaghg.org/technicalreports/2024-03%20Techno-Economic%20Assessment%20of%20Small-Scale%20Carbon%20Capture%20for%20Industrial%20and%20Power%20Systems.pdf)], half counted [A], raised 1.9 times for heat duty: $402 per yearly tonne today. At 70 %, (c) is $298.

**The plume is not worth having.** The tower air, about 10,000 cubic metres a second, must be ducted: we count $50 per yearly tonne [A]; at $175, (c) is $302 and $365. Cold outdoor air without a duct gives $278 (water loss and icing not priced).

## Budget and gap (Iceland; Kenya in [budget.csv](budget.csv))

| Line | Today | Allowed at 20 % [A] | If it works | Steady expected | Over |
|---|---:|---:|---:|---:|---:|
| Equipment capital | 414 | 55 | 57 | 84 | 28 |
| Upkeep | 198 (with staff) | 18 | 20 | 31 | 12 |
| Staff | | 17 | 17 | 26 | 9 |
| Sorbent and packing | 223 | 26 | 22 | 45 | 20 |
| Electricity | 35 | 15 | 13 | 16 | 2 |
| Heat | 30 | 22 | 18 | 33 | 11 |
| Storage and wells | 13 | 24 | 19 | 33 | 9 |
| Monitoring, host fee | 6 | 7 | 7 | 12 | 5 |
| **Total** | **919** | **184** | **174** | **280** | **96** |

The gap is mainly equipment with upkeep ($40) and sorbent ($20); mean output is 78 % of nameplate, not 90 %.

## Risks in (c) ([inputs.csv](inputs.csv), mostly [A])

Output 55 / 85 / 94 % of nameplate; solvent loss 1 / 4 / 20 kg; heat 2 / 2.8 / 6 MWh at $2 / 6 / 16; power price; credit shortfall 0 / 3 / 15 %; site up to 1.5 times; clogging (30 % chance); closure at half life (8 %); host fee; mature equipment price 0.75 / 1 / 1.6.

## What would make it pass ([tests.csv](tests.csv))

**No single demonstrated number does.** In Iceland, 1 kg of sorbent alone gives $246, free heat $247; the whole plant would have to be 84 % cheaper. In Kenya even a free plant misses.

Combinations composed **after** the miss, Iceland: all gates met $216; plus one 0.17 Mt unit $202 (21.9 %); plus heat of 1.5 MWh $189 (20.6 %); plus 1 kg of sorbent $175 (19.1 %). **Not a pass.** The last needs every gate, 84 % of the station's tower air, steam from its turbines, and heat at the edge of what sarcosinate needs before any water boils (1.44 MWh, [combo_t3](../combo_t3/README.md) [D on U]). Kenya gives $218.

**Gates before any stable state:** (1) solvent loss under 7 kg over two Icelandic winters; (2) measured heat under 3.5 MWh (laboratory summaries disagree, 5 against 21 GJ [U]); (3) yearly output of 75-93 %; (4) 20,000 t a year per well for ten years; (5) plant price within 15 % of the learning path; (6) credited within 7 % of removed. The gated case also assumes 3 % closures, 15 % clogging, sites within 1.2 times.

## Supply

Nothing is available at 20 %. At the costs above:

- **The separated water is not spare.** At Hellisheidi the 120 C water already heats district water [S, [record](https://pangea.stanford.edu/ERE/db/IGAstandard/record_detail.php?id=7242)], and a 110 C stripper can use only its top 5 C or so: about 16,000 net t a year. More needs steam from the turbines, priced at roughly the power lost (32 MW of heat a plant).
- **Tower air** then limits one large field to about 130,000 net t in Iceland and 177,000 in Kenya (114,000 on Olkaria's 150 C water alone). The brine flows rest on a search summary and an assumption.
- **Permits:** the draft read allows 59,000 t a year of air capture at Hellisheidi [S], apparently for plants already there.

A 0.05 Mt unit costs $312. No world figure is claimed ([supply.csv](supply.csv)).

## What exists

Two Icelandic plants with dry amine filters, not this design: Orca about $3,900-4,900 a tonne as delivered (one audited quarter), Mammoth $11,000-28,000 (company tonnes) [N, [baseline_t3](../baseline_t3/README.md)].

## Limits

- **Kenyan power**, $114 per MWh, **rests on no tariff schedule** (the regulator's pages did not open). A news report [S] gives a KSh 10 per kWh zone rate ($78; (c) $319) and a KSh 4.70 pass-through on general bills, not linked to it; reports conflict on a KSh 5 rate near Olkaria. At $205, (c) is $368.
- Judgment carries release share, solvent loss, duct, cell price and output spread. At 5 % learning (c) is $303.
- Not modeled: sulfur gas in tower air, excess water taken up by the solution, silica scaling, effects on the host.

Run `python3 -I iceland_s20.py` (seed 20261231). Also [sizing.csv](sizing.csv), [ratios.csv](ratios.csv), [ledger.csv](ledger.csv), [plants_curve.csv](plants_curve.csv), [sources.csv](sources.csv).

**Changed after the author's first result:** compression unit error ((c) $266 to $271, $315 to $330); supply relabeled; tests added.

## Independent check (2 January 2027, second AI session)

**Confirmed:** identical reruns; compression (67 kWh); 61 t of water; IEAGHG values; 120 C water; (d)'s arithmetic.

**Changed** (before to after):
- Duct added at $50 [A]: (b) 167 to 174 and 203 to 211; (c) 271 to 280 and 330 to 340; (d) 335 to 338 and 424 to 428. The 19.7 % combination is now 20.6 %.
- Supply: the brine limit had cooled water 35 C into a 110 C stripper. Iceland 112,000 t to 16,000 on water alone, 130,000 with turbine steam; Kenya 180,000 stands only with some steam.

Neither change alters the verdict. Not confirmed: tower air flow, brine flow, release share, any Kenyan tariff schedule.

2 January 2027, later (same checker): the [second design](../iceland2_s20/README.md) suggested 4.2 MWh of heat at 110 C, giving (c) $314. **Not adopted; the figures above stand.** That model is fitted to one published point for another absorbent (30 % MEA, 10.7 GJ at 123 C) and swings about eightfold with the fitted constant. Our 2.8 MWh is itself judged: no heat figure for sarcosinate at 110 C was found, and the 4.2 case lies inside the 2-6 range. The $278 cold-air figure above also omits the extra fan energy for twice the surface.
