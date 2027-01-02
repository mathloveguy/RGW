# Second Icelandic design: cold-air cells and turbine steam. Is it at 20 %?

> **Later finding (2 January 2027):** of the 59,000 t a year of air capture in the Hellisheidi draft permit, 44,000 are named for another company's two plants; about 15,000 are open. No cost figure here changes ([source audit](../evidence/verification_s20/README.md)).
>
> **Later finding (2 January 2027):** this note's script lacks corrections since made to the fourth design: the packed surface (about 1.33 times more is needed; $11 on its figure (c)), 30 plants before the stable state instead of 100 (about $13) and the cooling-tower air of an average station instead of the largest (about $8). It was not re-run: its figures are too low, and its verdict, a miss, is unaffected ([fourth design](../iceland4_s20/README.md)).

AI model results from desk work, 2 January 2027. Nothing was measured, nobody was contacted, no expert has reviewed this. **A paper case.**

**No. The steady-state expected cost is $307 a net tonne, 33.4 % of today's $919; the target is $184.** It is $27 above the [first design](../iceland_s20/README.md) ($280), which remains the closer one. Even if everything works it costs $198 (21.6 %).

2025 US dollars per net tonne from air; class A (basalt); capital at 7.5 %; no credits. Tags: [S] source opened, [U] search summary, [N] sibling note, [D] computed by [`iceland2_s20.py`](iceland2_s20.py), [A] judged.

| Iceland, C0 $919, target $184 | First design | This design | Share of C0 |
|---|---:|---:|---:|
| (a) Floor: physics and commodity prices [N] | 24 | 24 | 2.6 % |
| (b) Steady, if it works | 174 | 198 | 21.6 % |
| **(c) Steady-state expected** (80 % range) | **280** (219-365) | **307** (243-397) | **33.4 %** |
| (d) Counting the road there | 338 | 341 | 37.1 % |
| First plant, expected (context) | 840 | 919 | 100 % |

It passes on neither (c) nor (d).

**Which plant:** after 100 plants of 0.1 Mt, capital 8 % cheaper per doubling [N]. Iceland's geothermal power could serve only a few (see Supply); the learning must happen elsewhere, unpriced. With one plant's learning (c) is $384. (d) uses a 51 % chance that the state is never reached [A, N] and the same $374 fallback.

## The design ([design_first.txt](design_first.txt))

- **Air:** outdoor air at 5 C through our own packed cells with 1 M potassium sarcosinate. No plume, no duct; twice the wet surface, and about twice the fan energy [D on A].
- **Release:** stripper at 120 C on live turbine steam at 9 bar, not on brine, which already heats district water. Hellisheidi's documented steam is 9 bar and 2 bar (120 C) [S, [record](https://pangea.stanford.edu/ERE/db/IGAstandard/record_detail.php?id=7242)]. Each MWh of live steam gives up 0.22 MWh of power [D on S, Theistareykir].
- **Heat, 3.2 MWh a tonne:** a published model of capture from air gives 10.7 GJ at 123 C [S, [Kiani 2020](https://www.frontiersin.org/articles/10.3389/fenrg.2020.00092/full)]. It is for 30 % MEA, not sarcosinate.
- **All risk spreads** (output, sorbent 1 / 4 / 20 kg, storage, clogging) as in the first design ([inputs.csv](inputs.csv)): the same absorbent, cells and wells, and no new evidence.

## Budget and gap ([budget.csv](budget.csv))

| Line | Allowed [A] | If it works | Expected | Over | Against first |
|---|---:|---:|---:|---:|---:|
| Equipment capital | 55 | 57 | 85 | 30 | +2 |
| Upkeep | 18 | 21 | 31 | 13 | +1 |
| Staff | 17 | 17 | 26 | 9 | 0 |
| Sorbent and packing | 26 | 28 | 52 | 26 | +7 |
| Electricity | 15 | 18 | 23 | 9 | +7 |
| Heat | 22 | 31 | 44 | 22 | +11 |
| Storage and wells | 24 | 19 | 33 | 9 | 0 |
| Monitoring, host fee | 7 | 7 | 12 | 5 | 0 |
| **Total** | **184** | **198** | **307** | **123** | **+27** |

Dropping the duct does not pay for the colder surface, extra fan power and live steam. The step from (b) to (c), $109, is the first design's ($106).

## What is left

**No single line, made free, reaches $184** ([tests.csv](tests.csv)): no release plant $257, free heat $263, free air cells $266, no sorbent loss $268, free storage $272. Even a free plant does not. After 10,000 plants it is $265; with 0.3 Mt units too, a case composed after the miss, $240.

Release at 115 C on 2 bar steam would give $301, by the weak model below.

## Moves rejected ([screening.csv](screening.csv))

All rest on judged transfer units or kinetics, **not on measurement**.

- **Absorbent in the station's cooling loop:** about 7 % of the CO2, 27,000 t a year gross for all of Hellisheidi, losing 29 kg a tonne to drift [D on A]. Only Hellisheidi was sized.
- **Extra absorbing layer in the tower cells:** about 15 %, 195 kWh of extra fan power a tonne, and a 303 MW station at risk.
- **Carbonate:** about 18 times the surface of 1 M hydroxide [D on A].
- **Turbine exhaust steam, about 46 C:** about 50 MWh a tonne [D on A].
- **Solid sorbent with steam:** the fallback, $374 [N].
- **Rock as the regenerator:** untried. It would circulate 2.4 t of sodium carbonate per tonne; each 5 % lost underground costs about $36.

## Where this could be wrong

- **Drift:** 0.001 % of circulating liquid is a modern eliminator's level [U]. The EPA's general factor for cooling towers, 0.02 % [S], would give $354.
- **Heat** rests on one published point for another absorbent. The fitted model gives 4.2 MWh at 110 C, but a modest change in its fitted constant changes that about eightfold; it cannot settle either design's heat.
- **Half an amine unit** as release plant [A]: at 70 %, $327. At 5 % learning, $333.
- **The author's narrower spreads:** output 70 / 90 / 96 % with spare machines (from the Quest flue-gas unit [U]), loss built from parts at 3 kg, half-shared wells with less clogging. Together $277. None is shown for outdoor cells, and most injected water is too hot to share.

## Supply ([supply.csv](supply.csv))

Nothing is available at 20 %. At these costs, giving up 10 % of geothermal power [A] would allow about 310,000 net t a year in Iceland (140,000 at Hellisheidi) and 170,000 at Olkaria, where this design gives $446 (49.6 %) ([kenya_context.csv](kenya_context.csv)). The draft permit read allows 59,000 t a year of air capture at Hellisheidi, apparently for existing plants [N]. One unit needs 193 kg/s of cold water.

## To be shown before any stable state

Sorbent loss near 4 kg over two winters; heat of 3.2 MWh or less with sarcosinate; about 85 % yearly output outdoors; live-steam terms with a station; wells taking the water for ten years; plant price on the learning path.

## Changed after the author's first result

The author's first (b), (c), (d) were $171, $248, $312. Release then moved from 110 to 120 C, where the published heat belongs (3.2 MWh), giving $181, $257, $317.

Not modeled: icing, silica, effects on the station. Several documents would not open ([sources.csv](sources.csv)). Run `python3 -I iceland2_s20.py` (seed 20261231). Also [sizing.csv](sizing.csv), [spread.csv](spread.csv), [ratios.csv](ratios.csv), [ledger.csv](ledger.csv).

## Independent check (2 January 2027, second AI session)

**Confirmed:** identical reruns; the 10.7 GJ source (30 % MEA, 123 C, 2 bar, 50 % capture); 9 and 2 bar steam; (d)'s arithmetic. The design file records the order and the temperature change; file times cannot prove it preceded computing.

**Changed** ((b), (c), (d) from $181, $257, $317 to $198, $307, $341):
- fan energy raised for the doubled surface;
- live 9 bar steam: no 125 C port is documented;
- spare machines removed, and output, sorbent, storage and clogging set to the first design's spreads (judgment; the author's are tests).
