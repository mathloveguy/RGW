# Lime fired with its CO2 stored, then spread at sea: can it reach 20 % of today's cost?

AI desk work, 2 January 2027; no measurement, contact or expert review. **Paper cases, research only.**

**No, on figures that rest partly on judged inputs [A]: an established operation is expected to cost $651 a tonne in Iceland (71 % of today's machine there), $635 in Quebec (63 %) and $1,070 in Korea (111 %), against limits of $184, $202 and $194.** Even free CO2 storage would not make Korea pass.

2025 dollars per net tonne; capital at 7.5 %; no credits. Tags: [S] read in a source, [N] sibling note, [D] computed by [`limesea_s20.py`](limesea_s20.py), [A] judged. No input is [M], measured at sea or at a full-size plant.

## Results

The kiln's CO2 is stored, the lime is slaked and spread from a ship, and the sea takes CO2 from the air over years. The wait is charged at 7.5 % a year, as in [searock_s20](../searock_s20/README.md).

| Design | 20 % limit | (b) if it works | **(c) established, expected** | (d) counting the road | Credited t a year in (c) |
|---|---:|---:|---:|---:|---:|
| Iceland: electric kiln, basalt store, lime carried to waters west of Ireland | 184 | 380 (41 %) | **651 (71 %)** | 697 (76 %) | 147,000 |
| same, lime released at Iceland | 184 | 822 (89 %) | **1,110 (121 %)** | 1,190 (130 %) | 84,300 |
| Quebec: electric kiln at a tidewater quarry, CO2 shipped at $60 | 202 | 334 (33 %) | **635 (63 %)** | 711 (70 %) | 178,000 |
| Korea: idle cement kilns refitted for oxygen, storage at $60 | 194 | 558 (58 %) | **1,070 (111 %)** | 1,150 (118 %) | 189,000 |
| same, storage at $110 | 194 | 674 (70 %) | **1,300 (135 %)** | 1,380 (142 %) | 189,000 |

Sites make 0.5 Mt of lime a year (Korea 1 Mt). The floors, $83-179, are not costs. A first plant is expected at $926, $918 and $1,340 ([results.csv](results.csv)). (b) uses central values, loses 4 % of uptake to carbonate and sinking, and assumes that a verifier credits everything. Supply shown at or below 20 %: **0 t a year**.

**Why it fails.** A tonne of lime could take up 1.57 t of CO2 at one mole per mole of alkalinity. At realistic uptake, after emissions and the wait, it nets 0.57 t in Iceland, 0.74 in Quebec and 0.47 in Korea if it works, and 0.43, 0.52 and 0.28 credited in (c). Each tonne of lime costs $216-261 to make and spread ([lines.csv](lines.csv)).
In (b) Iceland overran every budget line, worst plant ($100 against 40), power ($91 against 45) and stone ($74 against 25) ([budget.csv](budget.csv)).

**What (c) adds to (b)** ([gap.csv](gap.csv); shares depend on order):

| Risk | Iceland | Quebec | Korea | Basis |
|---|---:|---:|---:|---|
| Uptake not credited | 98 | 84 | 310 | credit 70-98 %, mean 86 % [A] |
| Plant cost and upkeep | 65 | 63 | 54 | [D on S, A] |
| Closure by order, 2 % a year | 40 | 41 | 37 | [A] |
| Slower uptake | 28 | 23 | 110 | [S range, A] |
| Carbonate formed, lime sunk | 25 | 22 | 66 | [S range, A] |
| All others, net | 15 | 68 | -65 | faster spreading lowers it |

**No single change rescues it** ([sensitivity.csv](sensitivity.csv)). With uptake 0.80, all credited, nothing lost, no waiting charge, free storage and free ship, (c) is still $227, $227 and $237 (25, 22, 24 %: Iceland, Quebec, Korea).

## Main inputs

- **Uptake is modeled, never measured at sea.** An [August 2025 release](https://www.whoi.edu/press-room/news-release/oae-prelim) has published none per mole; a [fjord model](https://egusphere.copernicus.org/preprints/2026/egusphere-2026-2920/) gives 0.05-0.15 in the first days [S].
- **Iceland releases poorly.** A [preprint](https://egusphere.copernicus.org/preprints/2026/egusphere-2026-4781/egusphere-2026-4781.pdf) (about 20 years, by method) gives 0.20-0.45 there (one extreme 0.03), 0.40-0.65 for Ireland [S]; 0.36 and 0.60 used. Its releases are coastal, not the open water assumed here. Quebec and Korea use 0.70, from a global 0.65-0.80 [N].
- **Carbonate.** [Laboratory](https://bg.copernicus.org/articles/19/3537/2022/): none at +250 micromoles per kg, runaway at +500 [S]. Staying at +250 takes 140,000 t of water per tonne of lime [D]. Spreading: 30 t an hour in [one study](https://iopscience.iop.org/article/10.1088/1748-9326/ad5192), 180 for [assumed new ships](https://www.frontiersin.org/articles/10.3389/fclim.2021.575900/full) [S]; 60 used [A].
- **Kiln.** Electric, $182-614 per yearly tonne [D] from [two](https://orbi.uliege.be/bitstream/2268/348969/1/Mitraki%20et%20al__manuscript%20lime.pdf) [studies](https://iopscience.iop.org/article/10.1088/1748-9326/ad5192) [S] and assumed annuities [A]; 300 used [A]. Arc firing shown only at 2 MW [S]; no supplier's quote.
- **Power.** Iceland [$31.1 per MWh](https://ml-eu.globenewswire.com/Resource/Download/5edca2ba-2338-441e-af1a-7aada3d8a086) before transmission [S], 40 used [A]. Quebec [Rate L](https://www.regie-energie.qc.ca/fr/participants/dossiers/R-4307-2025/doc/R-4307-2025-B-0225-Dem-Piece-2026_04_07.pdf), 5.446 Canadian cents per kWh [S], about $41 [D]. Korea $128 [N].
- **Stone.** Iceland imports at EUR 20 [S]; [Quebec's quarry](https://www.wsp.com/en-us/projects/mcinnis-cement) with a wharf [S] priced at $10, Korea's at $8 [A].
- **Storage.** 0.99-2.3 t of kiln CO2 per net tonne in (b), 1.4-3.9 in (c). Iceland $18 [N, A], resting on a search summary. No permitted store in Quebec, none in Korea [N]. In Korea each storage dollar adds $2.3 to (b) and $3.9 to (c); free storage still leaves $418 and $825 ([need.csv](need.csv)).

## Law and the road

- **No route to an operating permit was found.** In October 2026 the sea-dumping treaty's parties adopted [frameworks for research](https://www.imo.org/en/mediacentre/pressbriefings/pages/imo-adopts-marine-geoengineering-frameworks-for-research-activities.aspx), and said more research is needed before anything beyond it can be considered [S]. That is not in itself a ban. Norway forbids marine geoengineering without a permit, and its text does not limit permits to research [N]. The laws of Iceland, Ireland, Canada and Korea were not read.
- **Before the stable state:** five sites with ten years of record [A]. The chance of never arriving is 0.82 in Iceland and 0.91 where a store must also be found [A]; it enters only (d), with $150 million for the road [A].
- **To show first:** uptake per mole in the open sea (or a model accepted in its place); no carbonate in a wake at 60 t an hour or more; a full-size electric kiln with capture; an operating permit route. None alone brings (c) near 20 %.

## Against earlier figures

Another session's unpublished rough figure for a gas kiln in Norway was $250 if it works, $330 expected (41 % of $799). This script gives **$381 and $666 (83 %)** ([reconcile.csv](reconcile.csv)). That figure added $60 storage to a published $195 (1.5 moles per mole, no wait or loss; the script gives $289 there, the other $39 untraced), then multiplied by an assumed 1.3; drawing each risk gives 1.75. Idea-stage guesses ($245-390 expected) took uptake 0.75 everywhere and did not charge the wait.

## Limits

- Taxes, land, owner's costs and sea-life harm are not priced, which favors the route.
- Credit, closure and odds are judgments; crediting everything still leaves $521-759.
- **Changed after the first result:** carbonate now keeps the CO2 it holds, and yearly averages follow output (corrections); fastest spreading rose from 100 to 180 t an hour after a source was read. (b)/(c) fell from 390/789 to 380/651 (Iceland), 342/749 to 334/635 (Quebec), 578/1,480 to 558/1,070 (Korea).
- [searock_s20](../searock_s20/README.md) (rock on the shelf, about 40 % at best) needs no kiln or store, but its rate is unproven.
- [sources.csv](sources.csv) lists sources, including those that would not open. 200,000 draws per case (fewer in side tables); `python3 -I limesea_s20.py` repeats.

## Independent check (2 January 2027, second AI session)

**The miss stands.** Two runs were byte-identical.

- **Changes after the first result.** Both corrections are right (the 0.41 carbonate loss holds if mixing losses apply to carbonate's replacement too). The faster spreading is an easing, but sourced, as an assumption for new ships; kept. At 100 t an hour, (c) would be $704, $678 and $1,200.
- **Sources opened.** Confirmed: the electric kiln's EUR 13.7 (read from Mitraki Fig. 5, capital only) and Kowalczyk's $31 per t lime; $31.1 power; the treaty statement. The preprint's ranges were wider than first written (Iceland "0.24-0.45", Ireland "0.54-0.64"); text corrected, values used unchanged. Rate L was not re-read (unreadable to the page reader); the $18 store was not traced past its search summary.
- **Too high?** No loss was found counted twice. Closure weights tonnes by undiscounted years; discounting them gives $639, $622 and $1,060. Left as is.
- **Permits.** "Only research has a route" claimed more than was read; now "no route was found".
- **Changed:** wording and two rows per main case in [sensitivity.csv](sensitivity.csv). No result moved.
