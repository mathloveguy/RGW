"""Rebuild worldpower.csv offline. Rates, dates, limits and attribution in README.md."""

from csv import DictReader, DictWriter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HOURS = 0.90 * 8760
KW = 50_000
MWH = KW * HOURS / 1000
PF = 0.95
EUR_USD = 1.1306
GBP_USD = 1.3192
AUD_USD = 0.6450
NZD_USD_2024 = 0.6050
KRW = 1421.3963
CAD = 1.3973
SGD = 1.3065
INR = 87.1468
AED = 3.6725
SAR = 3.75
KES = 129.302572099377
ZAR_FY = (18.3346 * 3 + 17.8782) / 4
JPY_FY = (151.4551 * 3 + 149.5686) / 4
EU_API = 'https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/'
EU_FILTER = '?lang=en&tax=X_VAT&currency=EUR&sinceTimePeriod=2025-S1'
UK = 'https://assets.publishing.service.gov.uk/media/'
NZ = 'https://www.mbie.govt.nz/building-and-energy/energy-and-natural-resources/energy-statistics-and-modelling/energy-statistics/energy-prices'
CL = 'https://acenor.cl/wp-content/uploads/2025/05/BAROMETRO-Mayo-2025_vc.pdf#page=5'
SP = 'https://www.spgroup.com.sg/dam/jcr%3Aaa566693-96a3-4eac-bead-b4bbe4bb95ee/Transmission%20Service%20Rate%20Schedule%20%28Applicable%20with%20effect%20from%201%20Apr%202025%29.pdf'


def fmt(x):
    if x is None:
        return ""
    assert x > 0
    return f"{x:.6f}"


def row(country, iso, power, period, kind, basis, source, gas=None, gperiod="",
        gbasis="", gsource="", ig=None):
    assert (gas is not None) == bool(gperiod and gbasis and gsource)
    return dict(country=country, ISO3=iso, electric_USD_MWh=fmt(power), gas_USD_GJ_HHV=fmt(gas),
                electric_period=period, gas_period=gperiod, evidence=kind,
                electric_basis=basis, electric_source=source,
                gas_basis=gbasis, gas_source=gsource, electric_IG_USD_MWh=fmt(ig))


def europe():
    with (ROOT / "europe.csv").open(encoding="utf-8") as f:
        for r in DictReader(f):
            def mean(first, second, multiplier):
                a, b = r[first], r[second]
                assert bool(a) == bool(b)
                return (float(a) + float(b)) / 2 * multiplier if a else None

            p = mean("first_EUR_kWh", "second_EUR_kWh", 1000 * EUR_USD)
            ig = mean("IG_first_EUR_kWh", "IG_second_EUR_kWh", 1000 * EUR_USD)
            g = mean("I4_first_EUR_GJ", "I4_second_EUR_GJ", EUR_USD)
            band = "IF 70-<150" if r["band"] == "IF" else "IE 20-<70"
            yield row(r["country"], r["ISO3"], p, "2025", "band",
                      f"Eurostat non-household {band} GWh/yr X_VAT, H1/H2 flags {r['flags']}",
                      EU_API + "nrg_pc_205" + EU_FILTER, g, "2025" if g else "",
                      "Eurostat non-household I4 100-<1000 TJ/yr GCV X_VAT" if g else "",
                      EU_API + "nrg_pc_203" + EU_FILTER if g else "", ig)
    yield row("United Kingdom", "GBR", 22.079758897714036 * 10 * GBP_USD, "2025", "band",
              "DESNZ 5.4.1 UK very large 70-150 GWh/yr excl recoverable taxes",
              UK + "6b06be7044b16eb36a9dbe67/table_541.xlsx",
              4.1233685745445721 * 10 * GBP_USD / 3.6, "2025",
              "DESNZ 5.8.1 UK large 27778-277777 MWh/yr excl recoverable taxes",
              UK + "6b06e4c5dd1c746a6c9dbed0/table_581.xlsx")
    yield row("Iceland", "ISL", 51.6 + 11, "2025", "model",
              "UOS 39 MW data centre incl transmission and assumed curtailment discount",
              "https://uos-web.cdn.prismic.io/uos-web/aGuh10MqNJQqHmGB_2025_throun_raforkukostnadar_og_ahrif_a_notendur_1.pdf#page=42")


def americas():
    yield row("United States", "USA", 8.05 * 10, "2025", "sales",
              "Arizona industrial retail incl network and fees, Phoenix proxy",
              "https://www.eia.gov/electricity/annual/html/epa_02_10.html",
              4.41 / (1.024 * 1.055056), "2025", "Arizona industrial on-system sales, state heat content",
              "https://www.eia.gov/dnav/ng/ng_pri_sum_a_EPG0_PIN_DMcf_a.htm")
    yield row("Canada", "CAN", 1_689_906 / 30_600 / CAD, "2025-04-01", "tariff",
              "Montreal Hydro-Quebec model bill 50 MW at 85 percent load factor, ex tax",
              "https://pannes.hydroquebec.com/data/documents-donnees/pdf/comparaison-prix-2025-en.pdf#page=16",
              .34140 / .03789 / CAD, "2025-10 provisional",
              "Quebec Energir D4 firm large stable loads, modeled bill incl carbon and RNG",
              "https://energir.com/files/energir_common/import/Fichiers/Cybercomptes_Nouvelles/Bulletin-bleu-express-Grandes-entreprises-Octobre-2025-FR.pdf#page=1")
    yield row("Brazil", "BRA", 152.01, "2025-12", "sales",
              "MME national industrial billed tariff, regulated-market proxy in USD",
              "https://www.gov.br/mme/pt-br/assuntos/secretarias/secretaria-nacional-energia-eletrica/informativo-tarifario-do-setor-eletrico/informativo-tarifario-do-setor-eletrico-ano-2025.pdf/%40%40download/file#page=37",
              17.91 / 1.055056, "2025-01 to 2025-09",
              "MME industrial up to 50000 m3/day, simple distributor mean incl taxes, HHV assumed",
              "https://www.gov.br/mme/pt-br/assuntos/secretarias/petroleo-gas-natural-e-biocombustiveis/publicacoes-1/boletim-mensal-de-acompanhamento-da-industria-de-gas-natural/2025/09-boletim-de-acompanhamento-da-industria-de-gas-natural-setembro-em-elaboracao-de-2025-pdf.pdf/@@download/file#page=14")
    yield row("Mexico", "MEX", 2.069 * 1000 / 18.3062, "2024", "sales",
              "SENER CFE Basic Supply large industrial sales",
              "https://www.gob.mx/cms/uploads/attachment/file/1072207/Informe_Pormenorizado_sobre_el_Desempe_o_y_las_Tendencias_de_la_Industria_El_ctrica_Nacional_2024.pdf#page=57")
    yield row("Chile", "CHL", 107, "2024", "model",
              "ACENOR free-contract supply incl power and network charges", CL)
    yield row("Peru", "PER", 69, "2024-01 to 2024-10", "model",
              "ACENOR based on OSINERGMIN free customers incl power, transmission and levies", CL)


def asia():
    yield row("South Korea", "KOR", 181.365797968 * 1000 / KRW, "2025", "tariff",
              "KEPCO mainland industrial B III at 154 kV incl demand and fund, ex VAT",
              "https://www.ice.go.kr/upload/people/na/bbs_1656/2025/11/eb415349116a398231afa18b853d3308.pdf#page=90",
              19.2 * 1000 / KRW, "2025 provisional",
              "Seoul KEEI industrial city gas ex VAT, gross basis assumed",
              "https://kesis.keei.re.kr/pdfOpen.es?bid=0013&list_no=2572&seq=1#page=103")
    # Delhi's industrial fixed charge is per kVA per month and energy is per kVAh.
    delhi = (10.32 + 329.83 * 12 / HOURS) / PF
    yield row("India", "IND", delhi * 1000 / INR, "2025-03-21", "tariff",
              "Delhi BRPL industrial schedule incl duties and surcharges, time-neutral",
              "https://delhiassembly.delhi.gov.in/sites/default/files/2025-03/s8.pdf#page=11",
              49.5 / INR / (9500 * 4.184e-6), "2025-04 to 2025-06",
              "IGL industrial sales realization midpoint, PNGRB GCV conversion proxy",
              "https://www.iglonline.net/uploads/announcement/Link%20of%20Transcript%20Earning%20Call%20Q1%20-%20July%2031%2C%202025.pdf#page=9")
    yield row("Indonesia", "IDN", 1075 * 1000 / 16466, "2025", "sales",
              "PLN national industrial average tariff",
              "https://web.pln.co.id/statics/uploads/2026/03/Statistik-2025-16.3-c.pdf#page=24")
    yield row("Taiwan", "TWN", 3.6243 * 1000 / 32.1064, "2024", "sales",
              "Taipower industrial average electricity price",
              "https://service.taipower.com.tw/csr/download/sustainables/5B/2024Taipower%20Sustainability%20Report.pdf#page=28")
    # Henan 110 kV two-part tariff. 60 MVA transformer, no overload.
    henan = (2 * 1.200293711 + 6 * 1.021508655 + 9 * .647307375 + 7 * .361459175) / 24
    henan += 21 * 60_000 * 12 / (MWH * 1000)
    yield row("China", "CHN", henan * 1000 / 7.1875, "2025-12", "tariff",
              "Henan State Grid agent-purchase 110 kV incl network, capacity and public funds",
              "https://www.pds.gov.cn/upload/files/2025/12/1/2025%E5%B9%B412%E6%9C%88%E4%BB%A3%E7%90%86%E8%B4%AD%E7%94%B5%E4%BB%B7%E6%A0%BC%E5%85%AC%E7%A4%BA%E8%A1%A8-%E6%B0%B4%E5%8D%B0%E7%89%88.pdf#page=1")
    vnd = (1811 * (13 * 6 + 18) + 1146 * 6 * 7 + 3266 * 5 * 6) / 168
    yield row("Vietnam", "VNM", vnd * 1000 / 24976.91, "2025-12", "tariff",
              "MOIT manufacturing at 110 kV and above, flat weekly load",
              "https://moit.gov.vn/upload/2005517/fck/files/QD1279-QD-BCT_7917a.pdf#page=3")
    yield row("Japan", "JPN", 26.23 * 1000 / JPY_FY, "2024-04 to 2025-03", "sales",
              "METI national industrial power category including other business loads",
              "https://www.enecho.meti.go.jp/about/pamphlet/pdf/energy_in_japan2025.pdf#page=5")
    sp_network = 12.15 * 12 * 1000 / HOURS + (.08 * 2 + .03) / 3 * 10
    sp_ami = .0019 * 1000 + 2.18 * 12 / MWH
    yield row("Singapore", "SGP", (117.78 + sp_network + sp_ami) / SGD, "2025", "model",
              "WEP plus SP EHT 66 kV and AMI charges effective April 2025, ex GST", SP)
    yield row("Saudi Arabia", "SAU", .17 * 1000 / SAR, "2025", "sales",
              "Saudi Energy industrial average retail rate, mixed eligibility",
              "https://www.se.com.sa/-/media/sec/Investors/Sustainability-Reports/Saudi-Energy-Sustainability-Report-2025-EN.ashx#page=87")
    dubai = (.38 + .06) * 1000 + (35 - (.38 - .23) * 10_000) * 12 / MWH
    yield row("United Arab Emirates", "ARE", dubai / AED, "2026-12", "tariff",
              "Dubai DEWA industrial incl fuel surcharge and type 3 meter, ex VAT",
              "https://www.dewa.gov.ae/en/consumer/billing/slab-tariff")


def africa_pacific():
    egypt = (174 + .6 / 10) * 10 + (35 * 12 + 3) / MWH
    yield row("Egypt", "EGY", egypt / 49.233, "2025", "tariff",
              "EgyptERA high voltage 66-33 kV other users incl industrial stamp and service",
              "https://egyptera.org/en/TarrifAug2024.aspx")
    yield row("South Africa", "ZAF", 63_509 * 1000 / 43_153 / ZAR_FY, "2024-04 to 2025-03",
              "sales", "Eskom industrial revenue / sales including IPP network consumption",
              "https://www.eskom.co.za/wp-content/uploads/2025/09/Eskom-integrated-report-2025.pdf#page=148")
    energy = sum([20.64, 20.06, 20.35, 21.18, 20.74, 20.01]) / 6
    demand = 300 * 12 / (PF * HOURS)
    yield row("Kenya", "KEN", (energy + demand) * 1000 / KES, "2025-07 to 2025-12", "model",
              "EPRA CI4 66 kV retail tariff incl taxes and pass-through plus demand proxy",
              "https://epra.go.ke/sites/default/files/2026-03/Biannual%20Statistics%20Report%202025-2026.pdf#page=21")
    # Ergon high voltage connection asset customer, 51A. One connection unit.
    aud = 15.057 * 10 + (3.586 + 4.414) * 12 * 1000 / (HOURS * PF)
    aud += (25656.277 / 100 + 8.331) * 365 / MWH
    yield row("Australia", "AUS", aud * AUD_USD, "2025-07 to 2026-06", "tariff",
              "Regional Queensland notified CAC 51A at 66 kV incl demand and capacity, ex GST",
              "https://www.qca.org.au/wp-content/uploads/2024/12/appendices.pdf#page=21")
    yield row("New Zealand", "NZL", 21.386576460036299 * 10 * NZD_USD_2024, "2024", "sales",
              "MBIE industrial calendar-year estimate ex GST", NZ, 12.2600989946287 * NZD_USD_2024,
              "2024", "MBIE industrial natural gas ex GST, gross basis assumed", NZ)


def additional_sites():
    # Buenos Aires city, Edenor tariff 3 AT, 50 MW contracted and purchased.
    ars = (73.783 * 5 + 72.446 * 13 + 71.389 * 6) / 24 * 1000
    ars += 12 * (135_686.30 + KW * (1775.68 + 5693.68)) / MWH
    yield row("Argentina", "ARG", ars * 1.06383 / 1366.58, "2025-09", "tariff",
              "Buenos Aires Edenor T3 AT incl fixed, capacity and city contribution, ex VAT",
              "https://www.argentina.gob.ar/normativa/417001_res614-anexo2_pdf/archivo#page=1")
    yield row("Colombia", "COL", 592.7731 * 1000 / 3773.6, "2025-11", "tariff",
              "Bogota Enel regulated industrial 115 kV simple tariff incl contribution",
              "https://www.enel.com.co/content/dam/enel-co/espa%C3%B1ol/personas/1-17-1/2025/tarifario-enel-noviembre.pdf#page=1")
    # ONEE high voltage at 60 kV. Annual kW charge on equal subscribed power throughout the day.
    mad = (5 * .8265 + 10.5 * .6613 + 8.5 * .6263) / 24 + 2379.13 / HOURS
    yield row("Morocco", "MAR", mad * 1000 / 1.20 / 9.344, "posted 2026 at 2025 FX", "tariff",
              "ONEE 60 kV long-utilization TLU ex VAT, national proxy for Casablanca",
              "https://www.one.org.ma/fr/pages/interne.asp?esp=1&id1=1&id2=28&id3=74&t2=1&t3=1")
    # City of Windhoek nonseasonal tariff. Each weekday has 7 peak and 9 standard hours.
    nad = (35 * 2.43 + 52 * 1.94 + 81 * 1.48) / 168
    nad += .0212 + .016 + .120 + (165 + 79) * 12 / (HOURS * PF)
    yield row("Namibia", "NAM", nad * 1000 / 17.8782, "2025-08", "tariff",
              "Windhoek industrial MV own 11 kV plant incl demand, network and levies, ex VAT",
              "https://www.ecb.org.na/wp-content/uploads/2025/08/CoW-2025.pdf#page=2")
    # Ikeja end-user payment including VAT, on supplied kWh only.
    yield row("Nigeria", "NGA", 209.50 * 1000 * 1.075 / 1566.49, "2025-07", "tariff",
              "Ikeja Lagos A-MD2 11/33 kV incl VAT, grid supply only, 20 h/day band",
              "https://nerc.gov.ng/wp-content/uploads/2025/08/IE_July_2025_064.pdf#page=4")
    # Bangkok TOU regular year weighted by days. 261 weekdays less 15 off-peak holidays.
    peak = (261 - 15) * 13
    baht = (4.1025 * peak + 2.5849 * (8760 - peak)) / 8760
    baht += (.3672 * 120 + .1972 * 123 + .1572 * 122) / 365
    baht += 74.14 * 12 / HOURS + 312.24 * 12 / (MWH * 1000)
    yield row("Thailand", "THA", baht * 1000 / 32.8619, "2025", "tariff",
              "Bangkok MEA 4.2.1 at 69 kV and up incl Ft, TOU, demand and service, ex VAT",
              "https://www.pea.co.th/sites/default/files/documents/tariff/EN_Electricity_Tariffs_Jan_2023.pdf#page=4")


def alternatives(rows):
    """Separate local choices and stress cases from the one-row-per-market file."""
    src = {r["ISO3"]: r["electric_source"] for r in rows}
    for city, amount in [("Calgary", 2_445_044.24), ("Edmonton", 2_464_331.41), ("Toronto", 3_874_495.98),
                         ("Vancouver", 2_056_164.18), ("Winnipeg", 1_558_715.04)]:
        yield row("Canada", "CAN", amount / 30_600 / CAD, "2025-04-01", "tariff",
                  city + " Hydro-Quebec comparison 50 MW at 85 percent load factor, ex tax",
                  src["CAN"])
    yield row("Brazil", "BRA", 67, "2024", "model",
              "ACENOR incentive-contract scenario for free customers including taxes", CL)
    yield row("Colombia", "COL", 493.9776 * 1000 / 3773.6, "2025-11", "tariff",
              "Bogota industrial 115 kV if exempt from contribution", src["COL"])
    yield row("Nigeria", "NGA", 209.50 * 1000 / 1566.49, "2025-07", "tariff",
              "Ikeja Lagos A-MD2 if VAT recovered, grid supply only", src["NGA"])
    yield row("United States", "USA", 85.10, "2025", "sales",
              "EIA national industrial retail", src["USA"], 5 / (1.037 * 1.055056), "2025",
              "EIA national industrial on-system sales, national heat content",
              "https://www.eia.gov/dnav/ng/ng_pri_sum_a_EPG0_PIN_DMcf_a.htm")
    yield row("United States", "USA", 58.50, "2025", "sales",
              "EIA New Mexico industrial retail", src["USA"])
    yield row("South Korea", "KOR", 181.90 * 1000 / KRW, "2025", "sales",
              "KEPCO national industrial sales", "https://www.kepco.co.kr/home/esg/esgdata/entire/conts.do")
    for name, unit, fixed in [("BYPL", 9.90, 317.00), ("TPDDL", 10.70, 341.60)]:
        yield row("India", "IND", (unit + fixed * 12 / HOURS) * 1000 / (PF * INR),
                  "2025-03-21", "tariff", f"Delhi {name} industrial incl surcharges, time-neutral",
                  src["IND"])
    yield row("Iceland", "ISL", 51.6 / .85 + 11, "2025", "model",
              "Data centre illustration if assumed 15 percent power discount removed", src["ISL"])
    yield row("Egypt", "EGY", ((205 + .6 / 10) * 10 + (35 * 12 + 3) / MWH) / 49.233,
              "2026-04", "tariff", "EgyptERA 66-33 kV repriced at 2025 FX",
              "https://www.egyptera.org/en/TarrifApril2026.aspx")
    for charge, category in [(5, "industrial"), (3, "eligible productive facilities")]:
        yield row("Kuwait", "KWT", charge * 1000 / 306.4, "posted rate at 2025 FX", "conditional",
                  f"MEWRE {category}, subsidized energy only, no evidence of site eligibility",
                  "https://investors.mew.gov.kw/en/web/investors/faq-s")


def write(name, rows):
    with (ROOT / name).open("w", encoding="utf-8", newline="") as f:
        w = DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    rows = sorted([*europe(), *americas(), *asia(), *africa_pacific(), *additional_sites()],
                  key=lambda r: r['ISO3'])
    assert len({r["ISO3"] for r in rows}) == len(rows)
    write("worldpower.csv", rows)
    write("alternatives.csv", list(alternatives(rows)))
    print(f"{len(rows)} power prices, {sum(bool(r['gas_USD_GJ_HHV']) for r in rows)} with gas")


if __name__ == "__main__":
    main()
