# Capture inside somebody else's airstream: can a borrowed fan get to 3 %?

AI model results from desk work, 1 January 2027. Nothing was measured; nobody was contacted; no expert review.

**No examined design reaches 3 % of today's cost, expected or if it works; even the paper floors are at 10-13 % (data centre) and 18 % (cooling tower).** Like for like, a host changes the cost by about -4 % to +9 %; with the whole contactor and its fans free, 75-79 % of today's cost would remain. A host supplies air and some structure, but most of the cost is the plant that gets the CO2 back out of the sorbent, the sorbent itself, and storage.

2025 USD per net tonne, capital at 7.5 %, no credits or revenue, class A (1,000 years or more). All designs are **paper cases**: no host has agreed. Checked and corrected by a second AI session ([below](#independent-check-1-january-2027-second-ai-session)). Tags: [S] source read (several only as search summaries, see [sources.csv](sources.csv)), [N] sibling note, [D] computed, [A] assumed, [U] unverified.

## Who already moves the air

| Host and place | Air, t/s | CO2 passing, kt/y | Share a sorbent might take | What stops more |
|---|---:|---:|---|---|
| Working natural-draft wet tower, 2 GW heat | 33 | 680 | 5-10 % [A] | about 100 Pa of draft in all; caustic and drift in cooling water |
| Niederaussem towers after closure (3), own fans | 81 | 1,650 | 10-20 % [S model] | no longer a borrowed airstream |
| Crusoe-Tallgrass campus, Cheyenne, 1.8 GW | 116 | 2,370 | 20-50 % [A] | warm exhaust; bed resistance adds fan load |
| Kidd mine, Timmins, 930 m3/s [U] | 1.1 | 23 | 30-60 % [A] | tiny; dust and safety; closure listed for end 2026 |
| Matimba air-cooled condensers, 3,990 MW | 200 [A] | 4,100 | 5-20 % [A] | fans already limit output on hot days |
| One 3.3 m3/s building unit (Vaasa) | 0.004 | 0.08 | 10-50 % [A] | needs millions of units for scale |

Hosts also offer low-grade heat (towers 30-40 C, halls 45-60 C [A]), grid, land and staff; we assume they charge $0-30 a tonne [A]. Storage: Cheyenne is announced beside a CO2 hub; Niederaussem would use the North Sea; none was identified for Matimba or Kidd.

**Supply** [D on A; [supply.csv](supply.csv)]: data centres could yield about 28 Mt a year on 2024 use and 64 Mt on 2030 use (IEA electricity 415 and 945 TWh [S], all heat taken to leave in air, 35 % captured). Working wet towers, about 40 Mt. More than a niche, far short of billions of tonnes.

## Current cost and the two designs

**C0** is the study's first hydroxide plant *as designed* (90 % of nameplate, design energy) at local prices [D on N, A]: **$659 at Niederaussem** (low $433) and **$558 at Cheyenne** (low $332). Targets: $20 and $17 ($13 and $10 on the low C0). No documented plant stands at either place. Against the dearer amine plant as designed ($959 at Cheyenne) DC is 106 % if it works. Cheyenne's $558 ignores cold: [cold_wind_t3](../cold_wind_t3/README.md) puts a hydroxide plant in southwest Wyoming at $872, because cold air cuts its output.

Designs, the first two fixed before computing:

- **Tower (CT):** a closed station's tower shell holds a potassium hydroxide contactor with a calcium loop, own fans, 150,000 t/y, North Sea storage. A working tower was not used as the base: see the table.
- **Data centre (DC):** solid amine beds in the dry-cooler exhaust, heat from the coolant loop lifted by heat pump, storage at the neighbouring hub.

- **Data centre, hydroxide (DCH), added by the checker:** the C0 plant, 500,000 t/y, with its contactor in the warm exhaust; same saving and refit cost as the tower.

| | Floor (paper) | If it works (first plant, run as designed) | Expected |
|---|---:|---:|---:|
| CT, $/net t | 118 | 720 | 1,200 |
| CT, share of C0 (low C0) | 18 % (27 %) | 109 % (166 %) | 182 % (276 %) |
| DC, $/net t | 57 | 1,020 | 2,620 |
| DC, share of C0 (low C0) | 10 % (17 %) | 182 % (306 %) | 470 % (790 %) |
| DCH, $/net t | 72 | 535 | 893 |
| DCH, share of C0 (low C0) | 13 % (22 %) | 96 % (161 %) | 160 % (269 %) |

**Same technology, with and without the host** ([same_technology.csv](same_technology.csv)):

- CT costs **9 % more** than a stand-alone 500,000 t plant in Germany ($720 against $659). The reused shell saves a little; being limited to 150,000 t loses more. At equal size the saving is about 4 %. [Sager and others (2026)](https://www.tugraz.at/fileadmin/user_upload/Events/Eninnov/EnInnov2026/files/lf/165_LF_Sager.pdf) independently model 9-12 % against a new plant [S].
- DC costs **6 % more** than a stand-alone amine plant there ($1,020 against $959), because of our warm-air penalty; without that penalty DC is $839. The rest of its gap to C0 is the amine plant itself.
- DCH costs **4 % less** than the stand-alone hydroxide plant ($535 against $558).

## The cost tree

$ per net tonne ([cost_tree.csv](cost_tree.csv)); "allowed" splits the 3 % target by judgment.

| Line | C0 Cheyenne | Allowed | DC if it works | DC floor | CT if it works | CT floor |
|---|---:|---:|---:|---:|---:|---:|
| Capital | 326 | 5 | 372 | 13 | 363 | 27 |
| Upkeep, labor, tax | 156 | 2 | 178 | 3 | 174 | 7 |
| Heat, gas, electricity | 34 | 3 | 44 | 12 | 71 | 38 |
| Sorbent and chemicals | 9 | 1 | 374 | 11 | 9 | 1 |
| Compression, transport, storage | 29 | 4 | 30 | 16 | 94 | 44 |
| Monitoring, host charge | 4 | 1 | 17 | 2 | 9 | 2 |
| **Total** | **558** | **17** | **1,020** | **57** | **720** | **118** |

**Why the host removes so little.** In the study's reconciled mature-plant figures, contactor capital plus fan lines are about $31 of $249 for hydroxide and $62 of $371 for amine ([removable.csv](removable.csv)) [N]. In the first plant that is today's cost, the contactor weighs more: with its own upkeep and the fans it is $158 of STRATOS's $617, 26 % ([baseline_t3](../baseline_t3/README.md)). If a host gave all of it free, $421 would remain at Cheyenne (75 %) and $522 in Germany (79 %). A host does not give all of it: packing or sorbent, its vessel and its pressure drop remain ours.

**The two lines that stop it.**

- DC: the capture plant (capital and upkeep) and sorbent wear. At floor, capital plus upkeep ($16) and compression-storage ($16) each nearly fill the $17 target alone.
- CT: the regeneration plant (capital and upkeep, $537 of $720) and storage. At floor, storage ($44) and gas heat ($31) are each above the $20 target.

## Shortest list of changes to reach 3 %

All of these together, about $16 ([need3.csv](need3.csv)) [A]; none is in hand:

1. A whole capture plant installed for $40 per tonne-year (the study's first plant: $3,200), upkeep 2 %.
2. Sorbent use of 0.2 kg per tonne at $10 (now 3-14 kg at $15-50, worse in warm air).
3. No purchased heat, and 0.25 MWh of power at $15 (minimum separation work is about 0.13 MWh).
4. Compression, transport and storage together at $5: storage at the gate.
5. Monitoring at $1.

Items 1 and 4 are far beyond any evidence we know. Doing much less leaves DC at $48 (9 %: $100 per tonne-year capital, 0.5 kg sorbent, $10 storage, $20 power) and CT at $89 (14 %: $400 capital, free heat, $12 storage) ([levers.csv](levers.csv)).

## Has it been tried?

- **Noya** (cooling towers, California): retrofitted one tower, then moved to its own fan units beside injection wells; [MIT News](https://news.mit.edu/2023/mit-startup-noya-plans-pull-carbon-air-1101) ties the change to the tax-credit size threshold and reports no tower results [S]. A secondary account says it later shut down [U].
- **Soletair** (building ventilation, Finland): units installed; vendor figures of 47-50 kg a day at 3.3 m3/s; we found no measured results or cost [U].
- **Orbital** (UK data centre): [pilot announced](https://www.semafor.com/article/04/09/2025/data-center-in-uk-becomes-proving-ground-for-new-carbon-capture-technology-from-startup-orbital); its chief cites about $200 a tonne from early tests; no measurements [U].
- A geothermal cooling-tower preprint claiming about $100 refused access; not checked.

## What carries the result, and limits

Three judged inputs carry it: installed capital of the regeneration or sorbent plant (a quote or a built plant's accounts would settle it); sorbent life and uptake in warm exhaust, penalty 1.0-2.0 (a season of beds on a real exhaust); and CT's small-site scale penalty, which decides whether the tower helps or hurts. Failure odds are judgment too (15 % never runs; refusal 15 % CT, 20 % DC). Host pressure drop was not modeled hydraulically. Mine, condenser and building hosts were screened, not priced; no road-tunnel figure was found.

**Changed after the first result:** no cost input. Added the same-technology comparison, extra levers and need3; corrected the host table (working-tower air flow now derived from heat load; closed-tower share lowered from 30-65 % to 10-20 % to agree with Sager's tonnes).

Run `python3 -B airstream_t3.py`. Also [ratios.csv](ratios.csv), [context.csv](context.csv), [hosts.csv](hosts.csv), [ledger.csv](ledger.csv).

## Independent check (1 January 2027, second AI session)

**Confirmed.** Reruns byte-identical before and after the changes. Both C0 values are those of [common_c0.csv](../baseline_t3/common_c0.csv). Sager's paper was reopened: 11.7 % and 9.2 % saving for lignite and hard-coal sites, 2.3 Mt a year in all. The trial reports were not reopened.

**Was 146-285 % a real finding? Mostly not.** Three things were mixed:
1. *Performance.* The designs ran at likely output (50-70 % of nameplate) and C0 at design output. Now both run as designed: CT 962 → 720, DC 1,590 → 1,020. Expected figures are unchanged.
2. *Technology.* DC is an amine plant set against a hydroxide C0. The like-for-like row (DCH) is 535, or 96 %. It was added after seeing the results.
3. *Scale.* The tower's 150,000 t limit is real and makes it 9 % dearer than a full-size plant.

**What is real:** borrowing air is worth a few per cent, and at most about a quarter. The former "13-17 %" came from mature plants and left out the contactor's upkeep.

**Cold climate.** Against $872, DCH is 61 % if it works and 102 % expected, and DC 116 % and 300 %. Warm exhaust might really spare a hydroxide plant the winter loss. That is the one host benefit worth testing; exhaust temperature and the extra water it evaporates are not priced here.

**Floors** include $150-300 of plant per yearly tonne [A]; they are paper levels, not physics.
