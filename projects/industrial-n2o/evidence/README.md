# Huafon Group's published Scope 1 totals: table images and file hashes

25 December 2026. These are small crops of one table from each of three public sustainability reports of Huafon Group (华峰集团), kept so the figures in [HUAFENG.md](../HUAFENG.md) can be checked if the files move. Nothing here has been sent to anyone.

| Report | Page of the PDF (printed pages) | Table | Header |
|---|---|---|---|
| [2023 report](https://www.huafeng.com/uploads/files/20260104/1767518742/b0fbbda81464ef77b53e96bcaaa1221b.pdf) | 24 (46–47) | ![2023 report table](huafon_group_report_2023_p24_table.png) | ![header](huafon_group_report_2023_p24_header.png) |
| [2024 report](https://www.huafeng.com/uploads/files/20260104/1767518753/f3871577c2b86ded6a73d8b684d9d865.pdf) | 23 (44–45) | ![2024 report table](huafon_group_report_2024_p23_table.png) | ![header](huafon_group_report_2024_p23_header.png) |
| [2025 report](https://www.huafeng.com/uploads/files/20260601/1780278172/aeeef97f08c232cdcacfc4ddcaa55d0c.pdf) | 23 (44–45) | ![2025 report table](huafon_group_report_2025_p23_table.png) | ![header](huafon_group_report_2025_p23_header.png) |

The rows are 直接排放（范围一）, direct emissions (Scope 1), 间接排放（范围二）, indirect emissions (Scope 2), and 光伏发电量, solar power generated. The 2023 report's footnote says its totals cover only some subsidiaries. The figures, with each file's size and SHA-256 hash as downloaded on 25 December 2026, are in [`huafon_scope1.csv`](huafon_scope1.csv).

**How the crops were made.** `pdftoppm -r 150 -f PAGE -l PAGE -x 1330 -y 1360 -W 1000 -H 180..200 -png FILE out`. Two AI sessions read the six Scope 1 figures on the page images; no person has checked them. The reports were not saved in a public web archive from here, because this session could not reach one.
