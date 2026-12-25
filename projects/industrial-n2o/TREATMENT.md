# Public records tie 11–38% of the plant's N₂O to known treatment units, but describe furnace routes that could take the total to about 87%

25 December 2026. AI check of public documents, without independent review. Nothing has been sent to anyone. **[S] means read only in search results.** The plant is Chongqing Huafeng Chemical ([output and filings](HUAFENG.md)).

**No public document we found states how much N₂O was destroyed in any year since 2022.** For 2025 the record supports this range:

- **11–13%** if one unit of the published size ran all year.
- **34–38%** if all three catalytic outlets on the plant's permit have units of that size and ran all year.
- **About 87%** if the tail gas of the two newest phases also went through furnaces, as approvals and a later impact report suggest [S].

**The last case would largely dissolve the concern, and we cannot rule it out.** It is not shown either: no document we read says those furnaces destroy N₂O or run on this gas. We previously missed this route. These are ceilings from design figures, not results.

**The document that would narrow this most** is the full [impact report](http://www.fl.gov.cn/bm/sthjj/zwgk_46444/fdzdgknr_46446/zdhjyxpj/jsxmhpspqk/202512/W020260130369958532357.pdf) for Tonghui Kesheng's N₂O plant (December 2025). Its engineering chapter should say where phase VI gas goes now, its flow and its N₂O content. The site could not be reached from this session.

## Lines and units over time

| Date | Acid capacity | Treatment or recovery |
|---|---|---|
| 2012–2019 | Phases I–III, 480 kt in 2019 [S] | A catalytic unit starts, probably November 2015 [S]. A gas company starts recovering N₂O for sale in 2017, 10 kt a year |
| 2020 | | Recovery reaches 20 kt [S]. December: an approval sends phase V and VI tail gas to a sister plant's incinerator [S] |
| 2021 | 755 kt | |
| 2022 | 955 kt | "Over 10,000 t" destroyed a year in 2020–2022 |
| 2023 | 1,355 kt with phase VI | 29 March: N₂O unit added to the permit. April: group counts two sets. October: project on unit D registered |
| 2024 | 1,355 kt | Outlets of both newer units monitored [S]. December: second 20 kt recovery line accepted [S] |
| 2025 | 1,355 kt | December: a third 20 kt recovery line awaits approval |

**The permit shows three N₂O outlets, not two.** On its map, DA051 (氮氧化物减排装置, "NOx reduction unit") is at phase I, DA110 at phase III and DA118 at phase V. The last two are named 氧化亚氮尾气分解消除装置 (N₂O tail-gas decomposition). That DA051 treats N₂O is our inference from the company's use of the name.

**No N₂O outlet is shown for phases II and VI.** Phase VI alone is 400 kt, 30% of capacity. The permit lists no N₂O limit, and its public pages give no flow, hours or line capacity. Phase IV appears to be an industrial-acid unit, so the district's "phase IV" N₂O unit [S] may be DA118. All units are in [`treatment_units.csv`](treatment_units.csv).

## The furnace route

Three documents, all [S], point the same way:

1. **The [2019 approval](http://www.fl.gov.cn/bm/fzggw/zwgk_45790/zfxxgkml/jczwgk_fzggw/zdjsxmly/pzjgxx/jsxmhjyxpjsp/202112/t20211208_10106255.html)** sends phase V absorber gas to a rotary kiln. Phase VI gas goes through the flue-gas system of a waste-alkali incinerator, which may mean after the flame.
2. **The [2020 approval](http://www.fl.gov.cn/bm/fzggw/zwgk_45790/zfxxgkml/jczwgk_fzggw/zdjsxmly/pzjgxx/jsxmhjyxpjsp/202112/t20211208_10107083.html)** of the sister company's nylon project says tail gas from the "nitrous acid recovery" step (亚硝酸回收) of phases V and VI is burned there, with a 50 m stack.
3. **The 2025 impact report** says the plant's gas otherwise needs high-temperature decomposition (高温分解), and returns its own residue to that nylon project's incinerator.

The sister company's permit, which we read, does list an incinerator with a 50 m stack, 1.4 m wide, at 140 °C. At 15–20 m/s it could carry 55,000–73,000 m³ an hour. The two phases' tail gas would be about 56,000 before any furnace gas, or 26,000 for phase VI alone. So phase VI fits, and both phases fit only tightly.

**Against this reading:** "nitrous acid recovery" gas may be a small side stream; an approval is not proof of operation; the approvals name no N₂O; and the company, which publicizes its catalytic units, does not mention a furnace route in the filings we read. The catalytic unit on phase V also suggests that phase V gas was not all being burned.

## Year by year

| Year | N₂O formed, kt | Documents claim destroyed | One unit | All catalytic outlets | Plus furnaces |
|---|---:|---|---:|---:|---:|
| 2021 | 203–225 | Over 10 kt (4–5%) | 21–23% | 21–23% | 56–57% |
| 2022 | 241–268 | Over 10 kt (4%) | 17–19% | 17–19% | 66% |
| 2023 | 282–314 | No figure | 15–16% | 29–33% (two) | 87% |
| 2024 | 347–386 | No figure | 12–13% | 36–40% (three) | 87% |
| 2025 | 369–410 | No figure | 11–13% | 34–38% (three) | 86–87% |
| 2026 | 366–406, assumed | No figure | 11–13% | 34–38% (three) | 86–87% |

Formation is 270–300 kg a tonne. A unit is taken at its appraised 46,200 t for 180,000 t of acid. Every column from "One unit" on assumes a full year's running. Real removal may be below even the one-unit case. The furnace column applies 98.5% to all phase V and VI gas and adds the units on phases I and III, never counting phase V twice. It infers that all growth since 2019 is phases V and VI. 2026 assumes output at capacity.

**China's own inventory gives an outside check for 2021.** The [report](HUAFENG.md#what-chinas-national-inventory-implies-for-2021) counts 457 kt released nationally. At 300 kg a tonne, only about 110 kt was destroyed in the whole country. Even if all of it was here, that is 49% of this plant's gas. This sits below the furnace ceiling, though the inventory's ±14% allows more.

## Does the gas flow fit?

**Yes, for one unit.** The ministry's [catalogue](https://www.mee.gov.cn/xxgk2018/xxgk/xxgk06/202502/W020250212331090431952.pdf) (PDF p. 56) gives over 11,000 m³ of raw gas an hour and 46,200 t a year. That implies 25–28% N₂O, plausible for this gas. The whole plant would need eight or nine such units, or 88,000–98,000 m³ an hour.

## Recovered gas

**Selling N₂O is not destroying it.** The buyers include chip and solar makers; the gas group also fills whipped-cream chargers. Food use releases the gas, and chip and solar makers destroy only part of it unless they treat their exhaust. Recovery capacity is 20 kt a year to 2024 and about 40 kt from 2025, or 10–11% of 2025 formation. Actual purchases are not published.

**The city's [guideline](SOURCES_CHECK.md) treats the two alike for the plant.** It deducts destruction as removal rate times running time (90% default for catalysts, 98% for heat). It also deducts N₂O sent outside the boundary as a raw material (section 6.4). So furnaces, units and sales together could cut the reported figure by 96–98% in 2025, while up to 40 kt was sold and may later be released.

## Against the three records

| Record | Treated share it needs | Fits |
|---|---|---|
| Group totals of 4.0 and 4.5 Mt (2023, 2024) | About 95%, if N₂O is counted | Not the catalytic units. Furnaces plus full sales reach 92–94%, just short |
| Earlier 88.4 Mt for 2023 | Close to none | None of the treated cases |
| Satellite passes, slowest wind | At most 36–55% treated in those hours | The catalytic cases; not a furnace route working normally |
| City total | 16% central, 70% generous, 84% at most | One unit centrally; three if generous; the furnace case only just misses |

**The satellite is the strongest evidence against the 87% case.** But it is two passes, with disputed winds.

## How it was checked

- **Read in the original, 25 December 2026, on [permit.mee.gov.cn](https://permit.mee.gov.cn/perxxgkinfo/syssb/xkgg/xkgg!licenseInformation.action):** the plant's [summary](https://permit.mee.gov.cn/perxxgkinfo/xkgkAction!xkgk.action?xkgk=getxxgkContent&dataid=aeb6647c72da48ef8c3cbeb0369de0fb) and [air](https://permit.mee.gov.cn/perxxgkinfo/xkgkAction!xkgk.action?xkgk=approveAtmosphere_xkzgk&dataid=aeb6647c72da48ef8c3cbeb0369de0fb) pages, and printed pp. 1–5 and 181–187 of its permit, including the map and change record. For the sister company (重庆华峰材料科技集团, which we take to be the renamed nylon company), the [summary](https://permit.mee.gov.cn/perxxgkinfo/xkgkAction!xkgk.action?xkgk=getxxgkContent&dataid=d15a23eb71bd4fddbbaf3722aef9e1d3) and air pages and 10 of 105 page images. For the two gas companies, the summary and air pages, and 5 of 44 page images for Kesheng. No verification step appeared. Most permit pages were not read.
- **Read in the original, same day, on www.cqthqt.cn:** [recovery since 2017](https://www.cqthqt.cn/newsdetail/4.html), the notices of [2023](https://www.cqthqt.cn/news/136.html) and [December 2025](https://www.cqthqt.cn/newsdetail/16.html), and the [charger plant](https://www.cqthqt.cn/news/138.html). Its full reports sit on a file-sharing site we did not open.
- **Filings:** as cited in [HUAFENG.md](HUAFENG.md).
- **Read only in search results:** everything marked [S], including all district documents. Summaries can misquote; the three furnace documents need reading in full.
- **Calculated:** [`treatment.py`](treatment.py).
- **Unknown:** real tonnes destroyed, running hours, the size of DA051 and DA118, the size of each old line, and what happens to phase II and VI gas.
