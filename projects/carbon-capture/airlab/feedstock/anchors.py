"""Recreate price evidence and conditional mass checks. See README for the boundaries.

The records are transcribed from the public links in anchors.csv, not fetched
when run. Dollar amounts stay on each observation's own physical basis.
"""
from pathlib import Path
import csv

HERE = Path(__file__).resolve().parent
# Annual averages, except the explicitly dated 2026 seller indications.
CNY_PER_USD = {2017: 6.7569, 2018: 6.6090, 2022: 6.7290, 2025: 7.1875,
               "2026-08-19": 6.7361, "2026-09-22": 6.7084, "2026-12-19": 6.7030}
US_CPI = {2017: 245.120, 2018: 251.107, 2022: 292.655, 2024: 313.689, 2025: 321.943}
B90_CL = .213
M_CL = 35.45
M_VBC = 152.62
WHITE = "https://money.finance.sina.com.cn/corp/view/vCB_AllBulletinDetail.php?id=6536014&stockid=301092"
TOLL = "https://reportdocs.static.szse.cn/UpFiles/rasinfodisc/RAS_000175F41173583FE7EBBDA031F1A23F.pdf#page=162"
PROC = "https://static.cninfo.com.cn/finalpage/2026-10-21/1225614033.PDF"
EDA = "https://static.cninfo.com.cn/finalpage/2026-03-31/1225052488.PDF#page=13"
ACN = "https://dgtr.gov.in/sites/default/files/2025-04/FF_NCV_Aceto_21.03.2025.pdf#page=30"
VOLZA = "https://www.volza.com/p/"


def observations():
    rows = []

    def add(key, product, place, period, kind, amount, qty, unit, basis, source, currency="USD"):
        # Reference price per stated quantity. Some entries are unit prices per
        # metric tonne. "qty" is then 1,000 kg, not the total traded volume.
        if currency == "CNY":
            usd = amount / qty / CNY_PER_USD[period]
        elif currency == "EUR":
            assert period == 2022
            usd = amount / qty * 1.0534
        else:
            assert currency == "USD"
            usd = amount / qty
        year = int(str(period)[:4]) if str(period)[:4].isdigit() else None
        if isinstance(period, str) and not (len(period) == 10 and period[4] == "-"):
            year = None  # No CPI adjustment to fiscal or mixed years
        adj = usd * US_CPI[2025] / US_CPI[year] if year in US_CPI else ""
        rows.append(dict(key=key, product=product, geography=place, period=period,
                         evidence=kind, amount=amount, currency=currency, quantity=qty,
                         unit=unit, nominal_USD_per_unit=usd, CPI2025_USD_per_unit=adj,
                         basis=basis, source=source))

    for yr, white, toll in [(2017, 13947.94, 17480.89), (2018, 17858.48, 22196.33)]:
        add(f"white{yr}", "White beads", "China", yr, "procurement", white, 1000, "kg",
            "Average unfunctionalized beads. Grade and moisture unspecified", WHITE, "CNY")
        add(f"toll{yr}", "J189 chloromethylation", "China", yr, "toll", toll, 1000, "kg",
            "Processing only. Principal supplies beads. Mass basis unresolved", TOLL, "CNY")
    for key, product, price in [("sty", "Styrene", 6661.42), ("dvb", "Divinylbenzene", 15372.90),
                                ("lye", "Liquid caustic soda", 919.46)]:
        add(key, product, "China", 2025, "procurement", price, 1000, "kg",
            "Industrial input. Concentration unspecified", PROC+"#page=122", "CNY")
    for key, kind, price in [("cost", "average cost of sales", 10700), ("sales", "average sales", 15500)]:
        add(key, "Mixed resins", "China", 2025, kind, price, 1000, "kg",
            "Rounded main business amount per sold mass across grades", PROC+"#page=120", "CNY")
    for key, part, price in [("edaH1", "H1", 8189.14), ("edaH2", "H2", 7007.12)]:
        add(key, "Ethylenediamine", "China", 2025, "procurement", price, 1000, "kg",
            f"{part}. CNY/t inferred. Assay unknown", EDA, "CNY")
    add("eda22", "Ethylenediamine", "China", 2022, "procurement", 31606.71, 1000, "kg",
        "Full year, same firm as edaH1 and edaH2. Assay unknown",
        "https://reportdocs.static.szse.cn/UpFiles/rasinfodisc1/202304/RAS_202304_7C63C866CF1C49D4A4B5F6A8024A56D5.pdf#page=138", "CNY")
    for period, price in [("FY2021-22", 3586), ("FY2022-23", 2480), ("Oct2022-Sep2023", 1822)]:
        add("acn"+period, "Acetonitrile", "India", period, "trade investigation", price, 1000, "kg",
            "Landed price. DGTR normalizes lower-purity imports to 99.9% equivalent", ACN)
    add("lew", "Dry Lewatit", "Netherlands", 2022, "TEA extrapolation", 15.6, 1, "kg",
        "Dry sorbent. Lab price extrapolation to bulk excludes monolith",
        "https://www.sciencedirect.com/science/article/pii/S2772656825001551/pdf#page=12", "EUR")
    add("sba", "Strong base ion exchange", "California", 2022, "regulatory model", 243.66, 28.316846592, "L",
        "Jun 2022 price per cubic foot. Before installation and tax",
        "https://www.waterboards.ca.gov/drinking_water/certlic/drinkingwater/documents/chromium6/2023/3-2_Cr6-MCL-ISOR-Attachment-2-SRIA.pdf#page=56")
    add("wba", "Purolite D-4170", "California", 2012, "demonstration report", 478.23, 28.316846592, "L",
        "Reported market price per cubic foot, volume only",
        "https://clu-in.org/download/techfocus/perchlorate-er-201168-fr.pdf#page=69")

    def imports(key, product, country, partner, hs, usd_k, qty, unit="kg"):
        url = f"https://wits.worldbank.org/trade/comtrade/en/country/{country}/year/2024/tradeflow/Imports/partner/ALL/product/{hs}"
        add(key, product, f"{partner} to {country}", 2024, "UN Comtrade", round(usd_k*1000), qty, unit,
            f"HS {hs}. Reported quantity. Composition, grade and moisture unspecified", url)

    eda = "Ethylenediamine and salts"
    imports("edakr1", eda, "KOR", "Saudi Arabia", 292121, 7152.19, 5533450)
    imports("edakr2", eda, "KOR", "Belgium", 292121, 4882.68, 2861220)
    imports("edakr3", eda, "KOR", "China", 292121, 2429.08, 1397060)
    imports("edaus1", eda, "USA", "Belgium", 292121, 8374.07, 3850600)
    imports("edaus2", eda, "USA", "Sweden", 292121, 7478.13, 3313220)
    imports("edaus", eda, "USA", "World", 292121, 31188.90, 8351950)
    imports("hmda", "Hexamethylenediamine and salts", "KOR", "USA", 292122, 80303.80, 29807100)
    imports("acr", "Acrylonitrile", "KOR", "China", 292610, 131535.34, 111153000)
    imports("am", "Anhydrous ammonia", "KOR", "Indonesia", 281410, 226692.08, 545687000)
    imports("caustic", "Solid sodium hydroxide", "KOR", "World", 281511, 15545.33, 20412200)
    imports("causticUS", "Solid sodium hydroxide", "USA", "Thailand", 281511, 9920.68, 11817700)
    imports("ace", "Acetone", "KOR", "World", 291411, 1683.59, 2025490)
    imports("aceUS", "Acetone", "USA", "World", 291411, 178021.91, 163200000)
    imports("eth", "Undenatured ethanol >=80 vol%", "KOR", "Brazil", 220710, 100801.52, 111940000, "L")
    imports("stykr", "Styrene", "KOR", "World", 290250, 680125.12, 586786000)
    imports("ierkr", "Ion exchangers", "KOR", "World", 391400, 113411.27, 12615700)
    imports("iercn", "Ion exchangers", "KOR", "China", 391400, 29104.84, 8635320)
    imports("ierus", "Ion exchangers", "USA", "World", 391400, 389845.70, 58315300)
    imports("ieruscn", "Ion exchangers", "USA", "China", 391400, 69155.89, 31226200)

    def lot(key, product, place, date, usd, mass, note, path):
        add(key, product, place, date, "commercial trade index", usd, mass, "kg",
            note, VOLZA+path)

    resin = "Reported chloromethylated styrene-DVB"
    lot("cmcn", resin, "China to Mexico", "2022-08-24", 35164.98, 21690,
        "39039003. Grade and water unknown", "divinyl-benzene/export-data/")
    lot("cmin", resin, "India to Mexico", "2025-01-09", 368, 42,
        "3903900300. Also labeled ion exchange. Modification uncertain",
        "ion-resin/import-data/imports-in-mexico/origin-india/")
    for day, usd, mass in [("01-10", 7597.73, 2177), ("02-05", 3111.70, 907)]:
        lot("cmus"+day, resin, "USA to Mexico", "2025-"+day, usd, mass,
            "3906900300. Description conflicts with tariff family. Exclude from calibration",
            "benzene/import-data/imports-in-mexico/origin-united-states/")
    lot("edatech", "Technical EDA", "USA to Colombia", "2024-07-12", 307800, 190000,
        "CAS 107-15-3. Assay unknown", "chemicals/hsn-code-2921210000/export-data/")
    for day, usd, mass in [("12-16", 98864.83, 52650), ("12-23", 97377.85, 52530)]:
        lot("acnkr"+day, "Acetonitrile", "Korea to Malaysia", "2024-"+day, usd, mass,
            "Three ISO tanks. Assay unknown", "hsn-code-292690/export-data/exports-from-south-korea/")
    lot("span", "Sorbitan oleate", "Singapore to Vietnam", "2025-05-26", 2935.5, 570,
        "Span 80. CAS 1338-43-8. Cosmetic application, purity unspecified",
        "sorbitan/hsn-code-3824/import-data/imports-in-vietnam/")
    lot("npg", "Neopentyl glycol", "Korea to Vietnam", "2025-06-09", 52000, 40000,
        "CAS 126-30-7. Declared 100%", "chemical-neopentyl-glycol/import-data/imports-in-vietnam/")

    # These are deliberately separate from transactions. They have no verified availability.
    for key, product, date, price, note, url in [
        ("P1", "1,3-Diaminopropane", "2026-09-22", 40, "99% claimed. CNY 40000/t from 1 t",
         "https://china.guidechem.com/trade/pdetail34955733.html"),
        ("P2", "1,3-Diaminopropane", "2026-08-19", 75, "99% claimed. 180 kg drum",
         "https://www.jinan-sjtd.com/products/show38306376.html"),
        ("G", "2,2-Dimethyl-1,3-propanediamine", 2022, 47, "99.9% claimed. CNY 47000/t. Expired offer",
         "https://www.chemicalbook.com/SupplyInfo_90708.htm"),
        ("vbc", "4-Vinylbenzyl chloride", "2026-12-19", 420, "99% claimed. From 100 kg",
         "https://china.guidechem.com/trade/pdetail36280578.html")]:
        add(key, product, "China", date, "seller indication only", price, 1, "kg", note, url, "CNY")

    return rows


def carrier(prices):
    # Holding other handles fixed, Ar-H -> Ar-CH2Cl increases mass by CHCl.
    # The 48.47 g/mol increment uses the rounded masses 12.01 + 1.01 + 35.45.
    white = 1 - B90_CL * 48.47 / M_CL
    # Reproduce the monomer and surfactant charges in Polymers 13, 2721, table 1.
    dry_max = 4.579 * .90 * M_CL / (B90_CL * M_VBC)
    span = 1.339 * prices["span"]["CPI2025_USD_per_unit"] / dry_max
    sty_dvb = (.173 * prices["sty"]["CPI2025_USD_per_unit"] +
               .257 * prices["dvb"]["CPI2025_USD_per_unit"]) / dry_max
    for year, spend in [(2017, 2349203.91), (2018, 2230731.20)]:
        for basis, multiplier in [("output", 1.), ("input", white)]:
            toll = prices[f"toll{year}"]
            white_cost = prices[f"white{year}"]["CPI2025_USD_per_unit"]
            fee = toll["CPI2025_USD_per_unit"]
            analog = white * white_cost + multiplier * fee
            yield dict(year=year, fee_mass_basis=basis, implied_billed_t=spend/toll["amount"],
                       white_kg_per_dry_kg=white, white_USD2025_per_kg=white_cost,
                       fee_USD2025_per_kg=fee, dry_analog_USD2025_per_kg=analog,
                       VBC90_limit_if_no_other_cost_USD2025_per_kg=analog*dry_max/4.579,
                       spent_Span80_USD2025_per_kg=span, styrene_and_DVB_USD2025_per_kg=sty_dvb,
                       VBC90_limit_after_consumables_USD2025_per_kg=(analog-span-sty_dvb)*dry_max/4.579)


def mass_checks():
    # Fraction f is a hypothetical reactive VBC mass fraction, not a GC area.
    cases = [(B90_CL, f) for f in (.90, .95, .99, 1.)]
    cases.extend([(B90_CL-.006, .90), (B90_CL+.006, .90)])
    for cl, f in cases:
        needed = cl * M_VBC / (M_CL * f)
        yield dict(chlorine_fraction=cl, assumed_usable_VBC_mass_fraction=f,
                   VBC_as_sold_kg_per_dry_kg_at_least=needed,
                   maximum_dry_g_for_4p579g_feed=4.579/needed,
                   maximum_yield_on_total_monomer_mass=(4.579/needed)/(.173+.257+4.579))


def equivalents(prices):
    def usd(key):
        return prices[key]["CPI2025_USD_per_unit"]
    # Stoichiometric input screens only. No allowance for losses or processing.
    for case, value, unit in [
        ("P_acrylonitrile_and_ammonia", (usd("acr")*53.06+usd("am")*17.031)/74.13, "USD2025/kg P"),
        ("G_neopentyl_glycol_and_ammonia", (usd("npg")*104.15+usd("am")*34.062)/102.18, "USD2025/kg G"),
        ("ethanol_100volpct", usd("eth")/.789, "USD2025/kg pure ethanol"),
        ("ethanol_80volpct", usd("eth")/(.789*.8), "USD2025/kg pure ethanol"),
        ("EDA_dihydrochloride", 1+2*36.46/60.10, "kg dry salt/kg free EDA"),
        ("EDA_dihydrochloride_NaOH", 2*39.997/60.10, "kg extra active NaOH/kg free EDA"),
        ("EDA_dihydrochloride_NaCl", 2*58.443/60.10, "kg extra NaCl/kg free EDA"),
        ("VBC99_offer_only", prices["vbc"]["nominal_USD_per_unit"]*B90_CL*M_VBC/(.99*M_CL),
         "USD Dec2026/kg dry carrier, VBC only"),
    ]:
        yield dict(case=case, value=value, basis=unit)


def save(file, rows):
    rows = list(rows)
    with (HERE/file).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: format(v, ".12g") if isinstance(v, float) else v for k, v in row.items()})


if __name__ == "__main__":
    records = observations()
    prices = {r["key"]: r for r in records}
    assert len(prices) == len(records)
    save("anchors.csv", records)
    save("carrier.csv", carrier(prices))
    save("mass_checks.csv", mass_checks())
    save("equivalents.csv", equivalents(prices))
