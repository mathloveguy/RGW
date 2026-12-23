"""Recompute figures in Climate Action Reserve verification reports for nitric acid plants from the parameters the same reports list.

python report_check.py

Part 1 recalculates project emissions: N2O concentration (mg/m3) x gas flow (m3/hour) x hours x 265. Part 2 shows how much N2O the catalyst destroyed in
each run, from the concentration with and without it. Yazoo City reports for 2017-2022 and El Dorado Nitrogen reports for
2016-2019 give only the credits, so those runs are missing. Numbers were copied by hand from the reports; the first field is the registry's file number.
"""
REPORTS = [  # file, plant, period, runs of (outlet concentration, flow, hours), project emissions reported in tonnes CO2e
    (112959, "Coffeyville, Kansas", "Feb-Oct 2025", [(581.3, 47209.1, 1889.2), (784.0, 42929.9, 3193.4)], 42221),
    (126413, "Coffeyville, Kansas", "Oct 2025-Mar 2026", [(994.8, 54208.2, 87.3), (1056.5, 52758.6, 2622.4)], 39926),
    (134705, "Yazoo City, Mississippi", "Jul 2024-Nov 2025", [(604, 78708, 3238), (804, 81429, 3583.5), (606, 83358, 3002)], 143156),
    (106053, "Louisiana, Missouri", "Dec 2024-Apr 2025", [(32.94, 127745.8, 3060.9)], 1996),
    (117244, "Louisiana, Missouri", "Apr-Nov 2025", [(32.95, 117472.2, 4367.6)], 4481),
    (129299, "Louisiana, Missouri", "Nov 2025-Jul 2026", [(349.5, 128063.5, 2690.0), (424.3, 124046.0, 2946.6)], 7302)]
print("Project emissions, tonnes CO2e: recalculated against reported")
for file, plant, period, runs, reported in REPORTS:
    t = sum(c * f * h for c, f, h in runs) * 1e-9 * 265
    print(f"  {file} {plant}, {period}: {t:,.0f} against {reported:,} ({t / reported:.2f} times)")

RUNS = {  # concentration without the catalyst, then each run's start and concentration with it
    "Verdigris, Oklahoma (766)": (3147, [("Jan 2012", 515.84), ("Jun 2012", 827.27), ("Oct 2012", 863.4), ("Feb 2013", 1023.25), ("Jun 2013", 1170.74)]),
    "Yazoo City, Mississippi (768)": (2080, [("Jul 2012", 567.64), ("Feb 2013", 676.55), ("Jul 2013", 916.34), ("Oct 2013", 758.82), ("Mar 2014", 803.53),
                                            ("Jun 2014", 760.24), ("Nov 2014", 879.73), ("May 2015", 993.34), ("Dec 2015", 945.92), ("May 2016", 930.97),
                                            ("Nov 2016", 1186.01), ("Jul 2024", 604), ("second run", 804), ("third run, to Nov 2025", 606)]),
    "El Dorado Nitrogen, Baytown, Texas (639)": (2136, [("Jul 2010", 467), ("Oct 2010", 501), ("Mar 2011", 560), ("Aug 2011", 255), ("Apr 2012", 284), ("Nov 2012", 297.84),
                                        ("Jun 2013", 295.43), ("Oct 2013", 336.53), ("Apr 2014", 352.08), ("Feb 2015", 412.82), ("Aug 2015", 375),
                                        ("Mar 2021", 364.82), ("Nov 2021", 425.23), ("Apr 2022", 297.77), ("Oct 2022", 233.17), ("May 2023", 285.99),
                                        ("Oct 2023", 244.53), ("Jun 2025, second unit added", 25.13)])}
print("\nYazoo City around a catalyst change (file 100507), project against baseline emissions")
for start, base, left in (("May 2022", 131569, 60821), ("Oct 2022, new catalyst", 154741, 33580), ("Mar 2023", 148938, 39132)):
    print(f"  {start}: {1 - left / base:.0%} destroyed")
print("\nEl Dorado Nitrogen where reports give emissions instead of concentrations, project against baseline emissions")
for period, base, left in (("Mar-Sep 2019", 529772, 127762), ("Sep 2019-Jun 2020", 573736, 106532), ("Jun-Dec 2020", 376643, 152242), ("Dec 2020-Mar 2021", 237913, 44059),
                           ("Feb-Oct 2024", 432829, 53190), ("Oct 2024-Jun 2025, second unit added November", 392731, 12411)):
    print(f"  {period}: {1 - left / base:.0%} destroyed")
print("\nShare of N2O destroyed by run")
for plant, (without, runs) in RUNS.items():
    print(f"  {plant}: " + "; ".join(f"{start} {1 - c / without:.0%}" for start, c in runs))
