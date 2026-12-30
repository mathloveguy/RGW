# Oxide looping with ambient weathering: a blind rebuild, checked

**Desk work by one AI session, then checked and corrected by a second:** no experiment, vendor quote or expert review. The blind figures were frozen in [frozen.csv](frozen.csv) at 05:10 KST on 31 December 2026, before any study file was opened.

`python3 -B replication.py` writes [results.csv](results.csv), [comparison.csv](comparison.csv) and [ledger.csv](ledger.csv) (checked figures). Sources: [sources.csv](sources.csv). Units: 2025 USD per net tonne of CO2 removed from air and stored (class A), 1 Mt a year, 7.5% capital charge. Tags: [S] read in an opened source, [N] from a sibling note, [D] derived, [A] assumed, [U] unverified.

## Answer

| $ per net tonne [D on S, N, A, U] | Documented | Central | Best |
|---|---:|---:|---:|
| **Calcium hydroxide, gas oxy-fired kiln: checked** | **1,018** | **421** | **186** |
| frozen, then rebuild's reconciliation | 944, 916 | 360, 339 | 173, 153 |
| Magnesia, gas oxy-fired kiln: checked | 8,840 (in effect fails) | 681 | 222 |
| frozen, then reconciled | 8,069, 7,973 | 623, 601 | 169, 162 |
| Calcium hydroxide, electric kiln: checked | no net removal | 740 | 197 |
| frozen, then reconciled | no net removal | 634, 619 | 180, 162 |

Documented: measured or early-plant inputs. Best: every input favorable together. **No case falls below the study's lowest waste-free machine ($165), and none reaches $100, $50 or $5.** Free ground, land, spreading and dust control would still leave the best calcium case at $156 [D].

**Sentence for the summary:**

> "Spreading lime or magnesia in thin layers to take up CO2 and re-firing it in a capturing kiln is no cheaper than the other machines: about $420 per net tonne centrally and $186 at best on paper (calcium), because the kiln, its heat and storage remain and the layers carbonate slowly; the published $46-159 leaves out compression, storage, monitoring and owner's costs, and assumes a rate 13 or more times the best measured in a comparable bed."

**What decides it** (checked central, calcium): kiln capital $99, plus upkeep and tax on it; 89 km2 of prepared ground, $76 with land; moving 5 t of solid per tonne, $26 [A]; and 7.1 GJ of heat, with gas $32 and power $30.

## What the measurements say

- **Magnesia at 10 cm does not do what the low cost assumes.** [McQueen et al. 2020](https://www.nature.com/articles/s41467-020-16510-3) assume 90% carbonation in a year, 160 kg CO2/m2 a year [S], from brucite dissolution kinetics, not a layer test. A [10 cm bed tilled daily](https://goldschmidtabstracts.info/2022/11408.pdf) in the laboratory gave 2.2 (dry), 3.9 (wet) and 12.5 (optimal moisture) kg/m2 a year over five months, limited by CO2 supply [S, conference abstract]. That is 13-73 times slower [D].
- **That bed made dypingite, not magnesite** [S]. Its water adds about 2 GJ per tonne of CO2, and it can hold at most 0.8 CO2 per magnesium [D], below McQueen's 90%.
- **Calcium hydroxide is faster, but only when thin.** Covered outdoor trays at about 81% humidity [leveled off near 75% in six days at 2 mm, reached 50% in seven at 5 mm, and barely 30% at 10 mm](https://vbn.aau.dk/ws/files/814641115/1-s2.0-S2212982025002392-main.pdf) [S]. Below 70% humidity uptake slows markedly [S]. Capacity held over nine laboratory cycles [S].

## What a best case may claim

- **75% carbonated, not 90%.** 85-90% was seen only for high-surface grades [S, not reopened].
- **44 days per 1 cm layer,** extrapolating the 10 mm tray by the square root of time [D on S]: 24 kg/m2 a year. This needs tray humidity all year and no weather loss.
- **Central: 73 days,** 14 kg/m2, with 60% of the year moist [A]. The frozen central (51 days, 21 kg/m2) was almost the ideal tray. Lime columns extrapolate to 8-9 [N, [thin-lime note](../reconcile_lime/README.md)].
- **Partial carbonation costs heat and handling.** Unreacted hydroxide is heated and dehydrated again. Going from 90% to 75% raises best-case gas use from 5.4 to 6.1 GJ and solids moved from 4.3 to 5.1 t. At 30% the kiln needs about 15 GJ per tonne at central efficiency [D].

## Kiln heat and plant

The least heat for calcium carbonate is 4.05 GJ per tonne of CO2 [S, D]. With sensible heat, unreacted hydroxide, heat recovery and losses, my separate balance gives 6.3 (best) and 7.3 (central), against the model's 6.1 and 7.1 including make-up stone [D on U heat data]. The [published plant](https://www.jefftk.com/keith2018.pdf) uses 5.25 on dry, easily fluidized pellets that enter at 300 C [S]. Drying rain-wet solids is not charged.

The model includes every kiln-side block of that plant, including the "other equipment" that two earlier models missed. It had scaled them by CO2 flow only; the calciner and oxygen unit now follow heat duty. Best-case kiln-side capital is then $50, against $45 for the same blocks of the published plant, before owner's costs [D].

## The published low figure

McQueen's lower bound is $46 per tonne captured from air [S]; it reproduces at $45.5. Adding what it leaves out [D, A]:

| Added | $ per t from air | Running total |
|---|---:|---:|
| Compression, power and capital | 15 | 60 |
| Transport and storage at $14.5 | 21 | 82 |
| Make-up mineral at the paper's own tonnage and price | 7 | 88 |
| Ground lines scaled to the best measured rate (12.5 kg/m2) | 11 | **100** |
| Scaled further to 5 kg/m2 [A] | 19 | **118** |

The first version gave $128. It took 1.88 t of CO2 handled per tonne from air, from the rounded 0.12 and 0.064 Gt in the paper's Table 2. The supplement's flow sheet says 67.5% of the CO2 is from air, so 1.48 [S, D]. Price years are mixed. Monitoring, owner's costs, construction interest, tax, pad and net correction are still missing.

**Make-up line: confirmed as an inconsistency.** The [supplement](https://static-content.springer.com/esm/art%3A10.1038%2Fs41467-020-16510-3/MediaObjects/41467_2020_16510_MOESM1_ESM.pdf) shows 2,500 t a year per plot, or 8.8 Mt over 3,504 plots [S, D]. The operating table charges $9M and $53M for 8.7 and 53 Mt, about $1 a tonne in both cases, while the capital table implies $50 and $210 [D]. At those prices the omission is about $7 (lower) and $60 (upper) per tonne. The supplement does not explain it.

## Against the study

The study quotes [McQueen's $46-159](../../minerals/README.md) and carries [100-540, midpoint 232](../../frontier/README.md) from a published range [N]. At 1 Mt I support neither the 100 nor the 232.

- **Setting the low figure aside was right.**
- **"No machine without scarce waste reaches $100 on inputs we can defend": holds.**
- **"About $250, range $165-390": unchanged.**

## Limits

Handling, pad, dust and loss inputs are [A]; I found no loss measurement. A $5/m2 pad raises best to $203; 3% loss gives $191. The kiln is scaled from a pellet-fed design to a fine, part-hydrated feed that no one has priced. The 2025 price index is partly assumed [N]. Uncertainty is at least 1.5 times either way, so $186 is not clearly above $165. An outdoor layer test (mass gain and loss over a season, several thicknesses) would help most.

## Independent check (31 Dec 2026, second AI session)

**Confirmed:** all CSVs reproduced byte for byte before editing; `frozen.csv` matches and is unchanged; the ledger header matches and no row is at or below $5. Reopened: McQueen (with supplement), the published plant's performance tables, the magnesia abstract and the tray paper.

**Why the best cases of $153-162 do not stand.** They used 5% owner's costs and 5% construction interest, where the machine notes use 20% and 8.45%. On that basis alone, $153 becomes $171. The measured 75% conversion, heat-scaled kiln and $3 handling [A; surveyed farm spreading is nearer $6 a tonne, D on N] take it to $186. Keeping 5% and 5% gives $167.

**After capture.** The model's compress-and-inject cost is $14 / 25 / 32 per tonne stored (best / central / documented); the [checked note](../ancillary/README.md) gives $17-33. Using that note adds about $4 to best and $9 to central. I left this out of the headline because the $165-390 range rests on similar older figures. Uncaptured kiln CO2 (2-10%), upstream gas and power emissions are counted. Net factors are 0.93 best and 0.78 central (power at 0.02 and 0.20 t CO2/MWh). The published plant's 0.9 at 8.81 GJ scales to 0.93 at best-case gas use [D].

**Magnesia best is weak:** 50% conversion in a year is [A]; the bed had reached only a few percent in five months.

**Not checked:** the plant's capital table was not re-read, but the values match those in the [machine note](../reconcile_machine/README.md); the diffusion-law paper, passivation paper and stone prices were not reopened.
