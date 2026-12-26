# At South Korea's adipic acid plant the N₂O cut outlasted the UN credits: by our subtraction of two official tables, about 33,300 tonnes a year in 2004–2005 became 3–11 in 2019–2024

25 December 2026. AI check of public sources, without independent review. Nothing has been sent to anyone. **[S] means read only in search results.**

**The cut lasted, but a carbon rule was already in place when the credits ended.** Korea's inventory keeps adipic acid confidential, because there is one producer (the Onsan plant, now BASF's [S]), and reports it inside another line, together with caprolactam. That line fell from 37,870 tonnes of N₂O in 2004 to 1,478 in 2013 and 3 in 2024. From 2006 to 2007 adipic acid fell by about 25,800 tonnes, more than the line's whole fall of 24,000, because the rest of the line rose. Almost all of the fall after 2013 is the rest of the line, which we read as caprolactam: 1,475 tonnes in 2013, 260 in 2023 and none in 2024. We have not found why it ended (closure, lower output, abatement or a reporting change). The inventory report says the site is designated under Korea's emissions trading scheme ("배출권거래제 대상업체"), which began in 2015, and that the site's own emission statements are its source.

**A subtraction isolates adipic acid.** A second official table, on older guidelines, counts nitric plus adipic acid, and nitric acid is published alone. The difference is about 33,300 tonnes a year in 2004–2005 (8.8 Mt CO₂e at a warming value of 265, used in all our own conversions), 27,163 in 2006, 1,329 in 2007, 62–241 in 2008–2012 and 3–35 in 2013–2024. So the cut came in the first credit years, before the trading scheme. It uses only published tables, but it rebuilds a figure the inventory withholds, so we give it as a cross-check, not as an official number.

| Year | Official line containing it, t N₂O | Adipic alone, t (our subtraction) | Company total, t CO₂e |
|---|---:|---:|---:|
| 2004 | 37,870 | 36,429 | – |
| 2007 | 5,172 | 1,329 | – |
| 2013 | 1,478 | 4 | 95,514 |
| 2014 | 1,348 | 35 | – |
| 2019 | 494 | 3 | 74,290 |
| 2024 | **3** | 3 | 71,387 |

**Two checks need no subtraction.** The official line, which also holds caprolactam, caps adipic acid directly: at most 465 tonnes in 2021, the first full year after the credits, and 3 in 2024. And the operating company's whole 2025 total was 60,058 t CO₂e: what 840 tonnes of untreated acid would cause.

**Share destroyed: at least 98%** if 2025 output was 50,000 tonnes or more. Nameplate was 151,475 tonnes [S].

## The credits [S]

UN project 0099 ran from September 2006, was renewed to August 2020, and expected 9.7 Mt a year. Credits for 2013 onwards total only 3.2 million.

## What keeps the unit running

**Probably liability, not payment.** Without the unit, at 2004–2005 output, the plant would emit about 8.8 Mt more a year: some 260 billion won of allowances at 29,750 won [S]. We found no rule requiring it.

[Korea's cancellation rule](../korea-ets/CANCELLATION.md) should barely matter: if allocation follows recent emissions, the 2006 cut is already in it. Untested: whether extra emissions would bring [extra allowances](../ALLOCATION_RULES.md).

## What this does not show

- **Not that cuts last unaided.** Strongest alternative reading: Korea's trading scheme kept the unit running. It began in 2015, before the credits ended (August 2020 [S]); we did not confirm the year the site entered it. Verdigris had no successor.
- These are company reports, not measurements. Unreported bypass would not appear.

**One document would settle it:** the plant's verified emission statements (명세서) for 2012–2025, showing output and N₂O formed, destroyed and bypassed.

## How it was checked

- **Read in the original:** inventory tables, [2026](https://www.gir.go.kr/home/board/read.do?menuId=36&boardId=91&boardMasterId=2) and [2025](https://www.gir.go.kr/home/board/read.do?menuId=36&boardId=88&boardMasterId=2); [2025 report](https://www.gir.go.kr/home/board/read.do?menuId=36&boardId=90&boardMasterId=2), section 4.3.3; [company totals](https://www.gir.go.kr/home/index.do?menuId=37).
- **Search only:** [UN registry](https://cdm.unfccc.int/Projects/DB/DNV-CUK1127672024.44/view) (bot check), ownership, nameplate.
- **Calculated:** [`korea_adipic.py`](korea_adipic.py), [data](korea_adipic.csv). The subtraction gives zero in 1990 and matches the official line in 2024. For 2021–2023 it uses the previous edition's nitric figures.
- **Reread by the session's lead:** the inventory spreadsheet's rows for the chemical industry (adipic acid is marked "IE, C"), the report's sentence on the site (section 4.3.3.3) and the company list's 2025 row. The lead also reread the chemical-industry row of the older-guideline spreadsheet and repeated the subtraction for 1990, 2004, 2013 and 2024. For 1990 it gives zero: the two tables carry the same nitric acid figure, which supports subtracting one from the other.
- **Not found:** recent output, yearly credits, reported destruction rate, whether allocation uses past emissions or a benchmark, conversion to Korean offsets.

**Cold read, 26 December 2026.** An AI in the role of the plant's emission-statement engineer reproduced the page's figures with the script and found the title crediting the plant with a fall that is partly another product's: by our subtraction adipic acid was already about 4 tonnes in 2013, and almost all of the combined line's later fall (1,478 to 3 tonnes) is the remainder, which we read as caprolactam. It also found the chronology wrong (the trading scheme of 2015 overlapped the credits, which ran to August 2020 [S]) and the years 2006–2012, when the cut happened, left out. All three are corrected above after the lead ran the script and read each year's row. Open, not applied: the UN project's expected 9.7 Mt a year may use another warming value than our 265, so it cannot be set directly against 8.8 Mt; "at least 98%" in 2025 rests on an assumed output and 270 kg formed per tonne, neither stated beside it; and the company column joins two legal entities (Solvay Korea to 2018, BASF Performance Polyamides Korea from 2019) whose Korean names are not on the page. A short second AI check then found three wording faults in these corrections (one understated the 2006–2007 fall, one picked a favorable year for the cap, one stated the site's entry into the trading scheme more firmly than the page's evidence); all are corrected. Official sources were not reopened, and the corrections made after the second check were not checked again.
