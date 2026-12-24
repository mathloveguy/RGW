# What tariffs charge for charging heat storage at night

**It depends on the utility far more than on the technology. Across 16 published US tariffs, one extra kW drawn only at night costs from nothing to $34 a month. Four charge under $2, two of them only up to a limit. Three charge over $10: AEP Ohio, Southern California Edison and PG&E. Spread over eight hours a night, that is $0 to $141 per MWh before any energy charge. Gas heat costs about $16–34 per MWh ($4–8 per MMBtu, 80–85% boiler).**

This is AI work without expert review. It is not rate advice.

A factory could replace a gas boiler with an electric boiler and a heat store, and buy power only in cheap hours. Some tariffs bill only peak-window demand. Others bill the highest demand in any hour, so a night load pays too. The table assumes that the night load exceeds the site's daytime peak and adds nothing to on-peak demand. "Spread" divides the monthly charge by 243.3 hours (full power, eight hours, every night). Most rows are primary-voltage rates.

| Utility and sheet opened | Night cost, $/kW-month | Spread, $/MWh | Off-peak energy, $/MWh |
|---|---:|---:|---:|
| [Entergy Louisiana LPS-TOD-G](https://www.entergylouisiana.com/wp-content/uploads/ell_elec_lps-tod-g.pdf) | 0 ᵃ | 0 | 8.8, no fuel |
| [Salt River Project E-65](https://www.srpnet.com/assets/srpnet/pdf/price-plans/FY26/TCA%20Ratebooks/2025%20Ratebook%20E-65%20with%20TCA.pdf) | 0 ᵇ | 0 | 70.9 |
| [Ameren Missouri 11(M)](https://efis.psc.mo.gov/Document/Display/848433), rate-case copy, June 2025 | 0 ᵃ | 0 | 35.9, no fuel rider |
| [Florida Power & Light GSLDT-1](https://www.fpl.com/content/dam/fplgp/us/en/rates/pdf/bus-eff-feb-2025.pdf), February 2025 ᶜ | 0.80 | 3 | 47.8 |
| [We Energies Cp1](https://www.we-energies.com/olb/26/2026-01-we-electric-rates.pdf) | 2.40 | 10 | 66.4 |
| [Xcel, South Dakota E16](https://puc.sd.gov/commission/dockets/electric/2025/EL25-024/AttachB052926.pdf) | 2.40 | 10 | 43.9, base fuel |
| [Kentucky Utilities TODP](https://psc.ky.gov/tariffs/electric/Kentucky%20Utilities%20Company/Tariff.pdf) | 3.00 | 12 | 33.9, base fuel |
| [Dominion Virginia GS-4](https://www.dominionenergy.com/-/media/content/rates-and-tariffs/pdfs/virginia/large-business/schedule-gs4.pdf) | 3.28 | 13 | 3.5, no fuel |
| [Alabama Power BTAL](https://www.alabamapower.com/content/dam/alabama-power/pdfs-docs/Rates/btal.pdf) | 4.46 | 18 | 67.5 |
| [DTE D11](https://web.archive.org/web/20250202224923/https://www.michigan.gov/-/media/Project/Websites/mpsc/consumer/rate-books/electric/dte/dtee1cur.pdf), **outdated, December 2023** ᵈ | 6.15 | 25 | 32.6, base fuel |
| [Entergy Arkansas PST](https://www.entergyarkansas.com/wp-content/uploads/2024/11/eal_pst.pdf), January 2024 | 6.59 | 27 | 17.5 |
| [Georgia Power TOU-GSD-17](https://www.georgiapower.com/content/dam/georgia-power/pdfs/business-pdfs/tariffs/2025/tou-gsd-17.pdf) | 7.71 | 32 | 71.6 |
| [Duke Carolinas OPT-V](https://web.archive.org/web/20261101142302/https://www.duke-energy.com/-/media/pdfs/for-your-home/rates/electric-nc/ncscheduleoptv.pdf) | 9.35 | 38 | 35.9, base fuel |
| [AEP Ohio GS](https://web.archive.org/web/20261203004838/https://www.aepohio.com/lib/docs/ratesandtariffs/Ohio/December_2026_Ohio_Power_Tariff_Book.pdf) | 20.20 | 83 | 89.3 |
| [SCE TOU-8-RTP](https://www.sce.com/sites/default/files/custom-files/PDF_Files/ELECTRIC_SCHEDULES_TOU-8-RTP.pdf), **older rates, March 2024** | 23.00 | 95 | hourly price |
| [PG&E B-20](https://www.pge.com/tariffs/assets/pdf/tariffbook/ELEC_SCHEDS_B-20.pdf) | 34.28 | 141 | 110.0 |

ᵃ Free only up to a limit. Ameren bills half of off-peak demand, so night demand is free up to twice the billed peak and costs about $7.53 beyond it. Entergy Louisiana cuts an off-peak maximum by 80%, so the limit is about five times contract power.
ᵇ A site-specific facilities charge applies. Its size is unknown.
ᶜ Taken from this repository's earlier work. The tariff book refused access today.
ᵈ New rates were approved in February 2026.

Pages, dates, hours, ratchets and exclusions are in [night_charge.csv](night_charge.csv). [night_charge.py](night_charge.py) recomputes the derived columns.

## What this means for a site

- **Check energy as well as demand.** An electric boiler turns about 98–99% of its power into heat. Where the price includes at least base fuel, only Entergy Arkansas ($18 per MWh of heat) and DTE's old sheet ($33) fall within the gas range before demand charges. The night charge lifts them to about $45 and $59. Kentucky Utilities ($35) and Duke ($37) miss narrowly. Unread fuel adjustments, or Xcel's load-factor credit (to about $31), could change that.
- **A free night kW does not make power cheap.** Salt River charges no night demand, but its energy alone costs about $72 per MWh of heat.
- **One bad night can last a year.** Kentucky Utilities, Dominion's distribution charge, Alabama Power, DTE and Duke's base charge bill the highest demand of roughly the past 12 months. AEP Ohio carries forward 60%.
- **Voltage matters.** At transmission voltage the night cost falls to $6.63 at AEP Ohio, $0.86 on DTE's old sheet, $0.56 at Dominion and zero at We Energies.
- **Hours matter.** Duke's $9.35 falls to $1.11 if charging stays inside its discount hours, which are too short for eight hours a night.
- **Ask about options.** AEP Ohio lets sites that work mainly off-peak have transmission billed on weekday daytime demand. That would leave about $9.40.

## What a regulator could change

The sheets already contain working models: bill only peak-window demand (Salt River), count part of off-peak demand (Ameren, Entergy Louisiana), or charge a small rate for the excess (Xcel, Dominion). Local wires still cost money, so zero is not automatically fair. The question is whether a night load adds to the peak that the charge pays for.

## Two rows checked by hand

- **Entergy Arkansas:** ($7.22 × 4 + $6.27 × 8) ÷ 12 = $6.59, or $27.1/MWh. Energy is $4.16 plus $13.33 fuel. The total is $44.6, or $45.5 per MWh of heat.
- **Dominion:** distribution $2.717 plus off-peak generation $0.558 is $3.275, or $13.5/MWh.

## Limits

- Riders not read are missing, not zero. Dominion, Entergy Louisiana and Ameren energy prices exclude fuel, so they cannot be compared with gas. Dominion's per-kW riders are also missing. Percentage riders would raise the Georgia Power and Entergy Arkansas demand charges.
- Rates date from December 2023 to December 2026. Seasonal charges are averaged over 12 months. kVA is taken as kW.
- These are 16 convenient sheets, not a sample of US industry. Ameren's schedule bills at least 5 MW and Entergy Louisiana's 2.5 MW.

## Independent check, 25 December 2026

A second AI session compared 13 rows with the tariff text (all but FPL, SCE and PG&E) and reran the script. AEP Ohio was corrected: missed riders raise $20.01 to $20.20 and energy from $73.2 to $89.3. The other 12 night costs held. Unread riders and whether sheets are still in force were not checked. This is not expert review.

## Next

1. Replace the DTE sheet and add fuel riders for Dominion, Entergy Louisiana and Ameren.
2. Add Indiana Michigan Power. Its [2013 sheets](https://secure.in.gov/iurc/files/Indiana-Michigan-Power-Tariffs.pdf) ignored off-peak demand up to a limit; the 2026 book could not be read.
3. Add Texas delivery charges, Consumers Energy, Evergy, Rocky Mountain Power and a TVA distributor. Their standard industrial sheets could not be opened or found in time.
