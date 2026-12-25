# Reports on gas power counted as coal

**Neither report has been submitted (22 December 2026).** The EIA email is on hold: do not send it unless the owner asks. The Electricity Maps issue is left for the owner to submit. Update this line if either goes out. The evidence is in the [main note](README.md).

## 1. Issue for Electricity Maps

Use its "Data Issue" form.

**Title:** [Data Issue]: Gas-converted units still counted as coal in PACE, PSCO and JEA (EIA source labels)

**When did this happen?** Confirmed for January–September 2026, the latest hourly EPA data. October–December cannot be tested until EPA publishes the fourth quarter, and JEA's reported coal fell sharply from mid-October for a reason not yet known ([24 December status check](../STATUS_1224.md)), so check before calling it ongoing.

**What zones are affected?** US-NW-PACE, US-NW-PSCO, US-FLA-JEA. Also US-NW-NEVP before 31 July 2026.

**What is the problem?**

<!-- issue:start -->
EIA's hourly generation by fuel (EIA-930), which these zones use, still puts some gas-burning units in the coal column. The error comes from the source, not from your parser.

| Zone | Units burning gas | Gas inside "coal", Jan–Aug 2026 | Share of "coal" |
|---|---|---|---|
| US-NW-PACE | Jim Bridger 1–2, Naughton 1–3 | 3.50 TWh | 23% |
| US-NW-PSCO | Pawnee 1, Cherokee 4 | 1.83 TWh | 30% |
| US-FLA-JEA | Northside 3 | 1.35 TWh | 50% |
| US-NW-NEVP | North Valmy 1–2 | 0.93 TWh (Jan–Jul) | 65% |

**Evidence.** I compared hourly EIA coal generation with the hourly output EPA measured at each unit. For July–September 2026, reported coal rises by 0.82–1.00 MWh per MWh from these units (Naughton 3 is lower, at 0.35). For ordinary gas plants I tested in PACE, PSCO and NEVP it is 0.00–0.05. NEVP's label was corrected around 31 July 2026, and the effect there then drops to zero.

Your capacity data already treats Pawnee as gas. In the PSCO config, coal falls by 552.3 MW and gas rises by 552.3 MW from January 2026, which is Pawnee's size. Its generation still arrives as coal.

**Possible effect.** At the coal factors in your zone configs, I calculate that direct fossil CO₂ would be about 8–15% too high in these zones. I have not compared this with your published values.

**Possible fixes.** Ask EIA or the grid operators to correct the labels, or move these units' output from coal to gas for the affected dates.

#6370 (PSCO coal above installed capacity) looks like a different problem. EIA lists the Comanche coal plant under WACM, but its output appears in PSCO.

Method and script: https://github.com/mathloveguy/rgw/tree/d3ef8d9379a7e4610a0a2a54454870466ff32789/projects/grid-computation/hourly-fuel-labels

This analysis was done with AI assistance and has not been independently reviewed.
<!-- issue:end -->

## 2. Email to EIA

EIA's [Form EIA-930 instructions](https://www.eia.gov/survey/form/eia_930/instructions.pdf) give eia4usa@eia.gov as the contact. We read the address in a search result because EIA's site is blocked here.

**Subject:** EIA-930: gas-burning units still reported as coal in PACE, PSCO and JEA

<!-- email:start -->
Hello,

Form EIA-930 hourly net generation still appears to count several gas-burning units as coal:

- PACE: Jim Bridger 1-2 and Naughton 1-2, and at least part of Naughton 3 (about 3.50 TWh, January-August 2026)
- PSCO: Pawnee 1 and Cherokee 4 (about 1.83 TWh)
- JEA: Northside 3 (about 1.35 TWh)

I compared hourly EIA-930 coal generation with the hourly output EPA measured at each unit. In July-September 2026, reported coal rises by 0.82 to 1.00 MWh for each MWh these units produce (0.35 for Naughton 3). For ordinary gas plants I tested in PACE and PSCO the figure is 0.05. EIA-923 fuel data also show gas burned at these plants.

NEVP appears to have corrected the same problem for North Valmy 1-2 around July 31, 2026, but its January-July 2026 data still count that output as coal.

Could you ask these balancing authorities to check the energy source they report for these units, and to resubmit past data if it is wrong? People use the hourly fuel data to estimate power-sector emissions, so the label matters.

I used public copies of the EIA and EPA data from the PUDL project. The analysis was done with AI assistance and has not been independently reviewed. I can send the script and results if they would help.

Thank you.
<!-- email:end -->

## 3. Email to EIA about California

**Not submitted (25 December 2026). Do not send it unless the owner asks.** First read EIA's data notes for December 2025, which this session could not open. If they already explain the change, drop the email. The evidence is in the [California note](CALIFORNIA_GAS.md).

**Subject:** EIA-930: CISO natural gas before December 16, 2025 appears to include battery charging and geothermal

<!-- email:start -->
Hello,

Hourly natural gas generation for CISO in Form EIA-930 changed sharply between December 15 and 16, 2025. At midday (11 a.m.-3 p.m. Pacific) it fell from 13.1 GW to 4.2 GW. EPA smokestack data for the same hours show 4.3 GW and 3.5 GW.

Before that date, reported gas rose by about 1.07 MWh for each MWh batteries charged in 2025. After it, there is no such link. Geothermal also first appears as its own column on December 16. For January-November 2025, reported gas adds up to 73.3 TWh, while EIA-923 shows 53.3 TWh at the same grid's plants.

Was there a change in reporting or processing on that date? If so, could the earlier hours be corrected, or a note added that they are not comparable? Someone comparing 2025 with 2026 would otherwise see a drop in midday gas that is mostly a change in accounting.

I used public copies of the EIA and EPA data from the PUDL project. The analysis was done with AI assistance and has not been independently reviewed. I can send the script and results if they would help.

Thank you.
<!-- email:end -->
