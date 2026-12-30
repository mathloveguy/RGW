#!/usr/bin/env python3
"""Writes the three CSVs and prints every derived number in README.md. Stdlib, no network."""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def write(name, header, rows):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


SITES = [
    ("Wuhai Chemical yard (incl. temporary dump)", "Wuhai Chemical", "China", "Inner Mongolia (Wuhai)", "", "30 (temporary dump)", "0 left; 4.18 removed", "cleared, soil-covered, capped by Oct 2023", "2023", "wuhai_cancel", "S"),
    ("Landfills that received that slag", "Yujie and Guanning solid-waste landfills", "China", "Inner Mongolia (Wuhai)", "", "", "3.00 placed", "landfilled 2022-23; later condition unknown", "2023", "wuhai_cancel", "S"),
    ("Closed store and silos that received that slag", "Wuhai Chemical / Haier", "China", "Inner Mongolia (Wuhai)", "", "", "0.45 placed", "held for later use", "2023", "wuhai_cancel", "S"),
    ("Haohua new slag yard", "Heilongjiang Haohua Chemical", "China", "Heilongjiang (Qiqihar)", "2", "", "0.20", "lined, walled yard; current stock unknown", "2020", "haohua", "S"),
    ("Jinlu Resin slag yard", "Jinlu Resin", "China", "Sichuan (Deyang, Luojiang)", "", "", "", "landscaped and covered; slag being processed and sold", "2023", "luojiang", "S"),
    ("Unnamed company yard and gully", "unnamed", "China", "Xinjiang (XPCC 4th Division, Kokdala)", "0.33", "", "0.03", "unlined; removal ordered by 1 Jul 2026", "2026", "yili", "S"),
    ("Unnamed closed works", "unnamed", "China", "Ningxia (Shizuishan, Huinong)", "", "", "0.02", "cleared 2026 after prosecutors' action", "2026", "shizuishan", "S"),
    ("North temporary yard at cement plant", "unnamed electrochemical company", "China", "Yunnan (Kunming, Xundian)", "", "", "0.68", "over design footprint; citizen claimed 3 Mt", "2024", "xundian", "U"),
    ("Lime Pile", "Chemours (ex DuPont) Montague Works", "USA", "Michigan", "", "", "about 1 million cubic yards (1983)", "being reused and remediated", "2018", "montague", "U"),
    ("Carbide lime impoundment", "Air Liquide", "USA", "Louisiana", "0.6", "", "31000 cubic yards removed 2003", "emptied at least in part", "2003", "marshall", "U"),
    ("TEMK carbide sludge burial", "Temirtau Electrometallurgical Plant", "Kazakhstan", "Karaganda region", "", "", "0.0018 per reporting year", "buried; stock not given", "", "temk", "S"),
    ("Yujie mine-area reclamation and use project (took part of Wuhai slag)", "Inner Mongolia Yujie Environmental", "China", "Inner Mongolia (Wuhai)", "", "", "see Wuhai 3.00; 2025 intake 1.18 gangue and fly ash", "listed as utilization (reclamation); slag not among 2025 waste types", "2025", "wuhai2025", "S"),
    ("Guanning industrial solid-waste landfill (took part of Wuhai slag)", "Inner Mongolia Guanning", "China", "Inner Mongolia (Wuhai)", "", "", "see Wuhai 3.00; 2025 intake 0.97", "open, due to close Sep 2032; 2025 types ash and gangue", "2025", "wuhai2025", "S"),
    ("Wanbiao industrial waste landfill (accepts carbide slag, mixed)", "Ningxia Wanbiao", "China", "Ningxia (Shizuishan)", "", "", "1.81 all wastes received 2025", "class II fill, 30 million m3 design", "2025", "szs2025", "S"),
    ("Yinglite slag, buried by a contractor before 2023-24", "Ningxia Yinglite Chemical", "China", "Ningxia (Shizuishan)", "", "", "about 0.30 per year", "location not given; now mostly used", "2024", "ceic2024", "S"),
]
write("sites.csv", ["site", "operator", "country", "province", "area_ha", "depth_m", "stock_mt", "status", "year_of_information", "source_key", "tag"], SITES)

gen, used = 191.07, 143.15  # 10^4 t, Wuhai 2021, 'other waste (mainly carbide slag)'
UTIL = [
    ("China", "published 2016 (data year not stated)", "100%", "China Chlor-Alkali Industry Association, reposted by CCIA", "mainly cement", "cc2016", "S"),
    ("China", "2023 review", "about 40%", "Yao et al.; no citation on that sentence", "", "yao2023", "S"),
    ("Wuhai city", "2021", f"{100*used/gen:.1f}% (of {gen/100:.2f} Mt)", "Wuhai ecology bureau; category is mainly carbide slag", "", "wuhai2021", "S"),
    ("Wuhai city", "2023", "rate not given; >= 0.87 Mt to two named users", "Wuhai ecology bureau", "plus mixed flows to cement and pit-reclamation fill", "wuhai2023", "S"),
    ("Wuhai city", "2024", "rate not given; 0.57 Mt to one named user", "Wuhai ecology bureau", "plus mixed flows to cement and pit-reclamation fill", "wuhai2024", "S"),
    ("Xinjiang Tianye", "2025", "100%", "company annual report (claim)", "cement (5.35 Mt/y cement capacity)", "tianye", "S"),
    ("Zhongtai Fukang", "2022", "not given; 7000-7500 t/d to one cement firm", "Fukang government article, reposted", "cement clinker", "fukang", "S"),
    ("Wuhai city", "2024", "used 90.2% of 2.24 Mt; disposed 0.22 Mt; stored 0", "Wuhai ecology bureau; 'chemical waste', contents not defined in the 2024 bulletin", "used includes reclamation fill", "wuhai2024", "S"),
    ("Wuhai city", "2025", "used 83.2% of 3.38 Mt; disposed 0.56 Mt; stored 0.004", "Wuhai ecology bureau; 'chemical waste' = carbide slag, desulfurization ash etc.", "used includes reclamation fill", "wuhai2025", "S"),
    ("Wuhai city, burial as fill inside 'used'", "2025", ">= 1.08 Mt of category (slag share unknown, none to all)", "derived from facility table", "pit and mine-void reclamation fill", "wuhai2025", "D"),
    ("Yinglite Chemical (Shizuishan)", "2024", "94.0% of 0.63 Mt; 0.04 Mt unused", "company via China News Service", "desulfurizer, neutralizer, bleach", "ylt2025", "S"),
    ("Shizuishan city", "2025", "no slag category; 0.18 Mt used by two power plants", "Shizuishan bulletin", "desulfurization", "szs2025", "S"),
    ("China, carbide output (not a use share)", "2024", "31.08 Mt CaC2", "China Calcium Carbide Industry Association", "", "neican2025", "S"),
    ("Ordos", "2015", "about 4.9 Mt generated", "city plan", "", "ordos13", "U"),
    ("Yulin", "2019", "87.1% of 2.19 Mt", "journal article quoted in search", "cement, desulfurization", "yulin2019", "U"),
    ("Alxa League", "2019", "about 62% of 0.028 Mt (slag, sludge, salt mud)", "league report, search summary", "", "alxa2019", "U"),
]
write("utilization.csv", ["region_or_company", "year", "share_used", "published_by", "use", "source_key", "tag"], UTIL)

SOURCES = [
    ("wuhai_cancel", "http://sthjj.wuhai.gov.cn/sthjj/1115793/1115732/1115737/1115778/1551930/index.html", "rectification sign-off notice, 15 Dec 2023", "opened"),
    ("wuhai2021", "http://sthjj.wuhai.gov.cn/sthjj/1116061/1116063/1342387/index.html", "solid waste bulletin, table 2", "opened"),
    ("wuhai2023", "http://sthjj.wuhai.gov.cn/sthjj/1116061/1116063/1697729/index.html", "solid waste bulletin, table 3", "opened"),
    ("wuhai2024", "http://sthjj.wuhai.gov.cn/sthjj/1116061/1116063/2238300/index.html", "solid waste bulletin, table 3", "opened"),
    ("haohua", "http://epaper.hljnews.cn/hljrb/20200819/484813.html", "newspaper article, 19 Aug 2020", "opened"),
    ("luojiang", "https://jinlu-resin.com/cooperation/202308/281.html", "company repost of China Environment News, 3 Jul 2023", "opened"),
    ("yili", "https://www.xjyl.gov.cn/xjylz/c114830/202606/c22bda9c239741f793923fd8487d38c4.shtml", "complaint handling table, June 2026", "opened"),
    ("shizuishan", "https://k.sina.cn/article_5953189932_162d6782c0670537fy.html", "China Environment News repost, page dated 6 Nov 2026", "opened"),
    ("xundian", "https://daily.clzg.cn/html/2024-06/18/content_274060.htm", "search summary only", "could_not_open"),
    ("montague", "https://www.michigan.gov/-/media/Project/Websites/egle/Documents/Programs/MMD/Hazardous-Waste/Corrective-Action/Chemours/2018-07-09-Chemours-WLPAC-Presentation.pdf", "403; search summary only", "could_not_open"),
    ("marshall", "https://www.courtlistener.com/opinion/1572768/marshall-ex-rel-minor-chil-v-air-liquide-big-three-inc/", "empty reply (HTTP 202); search summary only", "could_not_open"),
    ("temk", "https://ecokarta.kz/company/show/528", "waste table", "opened"),
    ("cc2016", "http://www.cciac.org.cn/html/article/2016-4/15067.html", "article, 18 Apr 2016", "opened"),
    ("cciac2026", "http://www.cciac.org.cn/detail.htm?id=30006", "article, 12 Aug 2026", "opened"),
    ("yao2023", "https://pdf.hanspub.org/aep20230200000_57028759.pdf", "introduction", "opened"),
    ("zhao2021", "https://www.jjmjs.com.cn/cn/article/pdf/preview/10.13226/j.issn.1006-6772.21010601.pdf", "abstract and introduction", "opened"),
    ("tianye", "https://pdf.dfcfw.com/pdf/H2_AN202604091821092474_1.pdf", "2025 annual report, carbide slag passages", "opened"),
    ("fukang", "https://m.ccement.com/news/content/25758175659185001.html?back=-1", "article, 25 Feb 2022", "opened"),
    ("ndrc2008", "https://zfxxgk.ndrc.gov.cn/web/iteminfo.jsp?id=727", "notice 2008 no. 981, 30 Apr 2008", "opened"),
    ("sanwei", "https://m.thepaper.cn/newsDetail_forward_2086233", "article, 20 Apr 2018", "opened"),
    ("gilmour", "https://gilmourlime.com/portfolio/by-product-carbide-lime-slurry/", "product page", "opened"),
    ("butler", "https://www.butlergas.com/product/lime-slurry/", "product page", "opened"),
    ("midohio", "https://www.mid-ohiovalley.com/products--services.html", "product page", "opened"),
    ("aging2026", "https://www.mdpi.com/2673-7167/6/4/81", "read through WebFetch summary with quotes; published 10 Dec 2026", "opened"),
    ("wuhai2025", "http://sthjj.wuhai.gov.cn/sthjj/1116061/1116063/2463082/2026080315501120757.pdf", "2025 bulletin, tables 1-4", "opened"),
    ("szs2025", "https://www.shizuishan.gov.cn/zzb/tzgg_68118/202606/P020260605327210389425.pdf", "2025 bulletin, tables 1-3", "opened"),
    ("ylt2025", "http://www.nx.chinanews.com.cn/sh/2025-01-04/doc-ihemkwws4597297.shtml", "article, 4 Jan 2025", "opened"),
    ("ceic2024", "https://epaper.ceic.com/pc/content/202405/29/content_4511.html", "company newspaper, 29 May 2024", "opened"),
    ("neican2025", "https://www.cciac.org.cn/files/2025/202504/20250415110540634063.pdf", "association newsletter, output line", "opened"),
    ("zw2024", "https://www.nxzw.gov.cn/zwgk/bmxxgkml/ssthjj/fdzdgknr_49584/hjzzqk_49600/202506/t20250610_4929363.html", "Zhongwei 2024 bulletin; no carbide slag line", "opened"),
    ("whclim", "http://sthjj.wuhai.gov.cn/sthjj/1116061/1116062/1266792/2022042717353754077.pdf", "water plan draft, climate paragraph", "opened"),
    ("ordosclim", "https://www.cma.gov.cn/2011xzt/2015zt/20150806/2015080604/201508/t20150806_289771.html", "climate page", "opened"),
    ("alxa2019", "http://www.als.gov.cn/art/2020/7/1/art_3792_307199.html", "no response; search summary only", "could_not_open"),
    ("yulin2019", "https://www.fx361.cc/page/2022/0613/14972251.shtml", "empty page; search summary only", "could_not_open"),
    ("ordos13", "http://www.ordos.gov.cn/gk_128120/ghjh/fzgh/202312/t20231212_3541523.html", "search summary only", "could_not_open"),
]
write("sources.csv", ["key", "url", "what_was_read", "date_opened", "status"], [(k, u, w, "2026-12-31", s) for k, u, w, s in SOURCES])

print("Wuhai 2021 used share %.3f, unused %.2f Mt" % (used / gen, (gen - used) / 100))
parts = [72.23, 45.44, 299.94, 0.72]
print("Wuhai removal parts sum %.2f x10^4 t (notice: about 418.34)" % sum(parts))
print("CO2 ceiling of 3.00 Mt if dry and uncarbonated: %.1f-%.1f Mt" % (3.0 * 0.42, 3.0 * 0.48))
for h, ml in ((396, 165.4), (2870, 188.7)):
    g = ml / 22400 * 44
    print("aging %d h: %.3f g CO2/g, %.0f%% of 78.35%% Ca(OH)2 maximum if per g of fresh slag (basis not stated)" % (h, g, 100 * g / (0.7835 * 44 / 74)))

# Extension: bulletins and mass balance (10^4 t unless stated)
for label, g, u, disp in (("Wuhai 2024", 223.56, 201.73, 21.83), ("Wuhai 2025", 337.56, 280.87, 56.31)):
    print("%s used %.1f%% disposed %.1f%%" % (label, 100 * u / g, 100 * disp / g))
fill = 280.87 - (108.74 + 55.75) - 8.3  # used, minus most that product users and exports can hold
print("Wuhai 2025 fill inside 'used' >= %.2f Mt; all burial >= %.2f Mt (%.0f%%)" % (fill / 100, (fill + 56.31) / 100, 100 * (fill + 56.31) / 337.56))
print("Yinglite 2024 unused %.2f Mt, %.1f%%; disposal fee %.0f yuan/t" % ((63.18 - 59.37) / 100, 100 * (63.18 - 59.37) / 63.18, 1200 / 30))
low, high = 31.08 * 1.0, 31.08 * 1.3  # Mt dry slag; 1.0-1.3 t/t carbide assumed
print("China slag 2024 %.0f-%.0f Mt dry; unused at 6-25%%: %.1f-%.1f Mt" % (low, high, 0.06 * low, 0.25 * high))
for label, a, b in (("Wuhai 2025 landfilled only", 56.31 / 337.56, 56.31 / 337.56), ("Wuhai 2025 landfill plus fill", (fill + 56.31) / 337.56, (fill + 56.31) / 337.56), ("uncited 60%% and 40%% used", 0.4, 0.6)):
    print("China scenario, %s: %.1f-%.1f Mt" % (label.replace("%%", "%"), a * low, b * high))
print("fee from saving %.0f yuan/t; stoichiometric slag ratio %.2f" % (270 / 9.3, 74 / 64))
print("Xinjiang slag (20%% of output) %.1f-%.1f Mt" % (0.2 * low, 0.2 * high))
print("Tianye cement %.1f Mt + Fukang %.1f-%.1f Mt" % (5.35 * 0.7 * 1.1, 7000 * 330 / 1e6, 7500 * 330 / 1e6))
