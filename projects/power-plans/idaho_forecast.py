"""Read Idaho Power's public P50 forecast chart. Usage: python3 idaho_forecast.py LoadForecast.pdf
Source https://docs.idahopower.com/pdfs/AboutUs/PlanningForFuture/irp/2027/2027IRP_LoadForecast.pdf
Uses poppler pdfimages, Python 3 and Pillow. Read graph approximations to 0.01 GW, not 1 MW.
"""

import subprocess
import sys
import tempfile
from statistics import mean

from PIL import Image

# Table 8.2 (printed p.89, PDF p.103), 2025 Integrated Resource Plan, annual P50 system peak.
# Appendix C, monthly summaries (PDF pp.16-24), max(Jan, Feb, Dec) P50 one-hour peak.
old_annual = {2028: 4458, 2029: 4658, 2030: 4772, 2031: 4949, 2032: 5043, 2035: 5162, 2045: 5517}
old_winter = {2028: 3057, 2029: 3213, 2030: 3324, 2031: 3465, 2032: 3615, 2035: 3656, 2045: 3782}
# Each slide has a raster plus opacity mask. Zero-indexed pixel coordinates.
# Annual x locations are axis ticks. Winter uses regularly spaced centers of year labels.
# Vertical coordinates put the minimum at the horizontal axis and the maximum on the top tick.
charts = [
    (8, "annual", 792, 179.5, 1685 / 32, 725.5, 95.5, 2500, 6500, old_annual, 6279),
    (9, "winter", 806, 206, 1557.5 / 30, 730.5, 95.5, 1000, 5500, old_winter, 4577),
]


def read_y(image, opacity, color, x):
    # For a gap in the dashed 2025 line take the first occupied neighboring column(s).
    for radius in range(10):
        values = [
            y
            for col in range(x - radius, x + radius + 1)
            for y in range(95, 520)
            if opacity.getpixel((col, y)) > 128
            and max(abs(a - b) for a, b in zip(image.getpixel((col, y)), color)) < 8
        ]
        if values:
            return mean(values)
    raise ValueError((x, color))


with tempfile.TemporaryDirectory() as d:
    for page, season, height, x2015, dx, y0, ytop, low, high, old, end in charts:
        subprocess.run(
            ["pdfimages", "-f", str(page), "-l", str(page), "-png", sys.argv[1], f"{d}/p"],
            check=True,
        )
        img = Image.open(f"{d}/p-000.png").convert("RGB")
        alpha = Image.open(f"{d}/p-001.png").convert("L")
        assert img.size == alpha.size == (1921, height)
        print(
            f"{season} | year | 2025 table MW | 2025 chart MW | 2027 chart MW | approx. change MW"
        )
        for year in [*old, 2047]:
            x = round(x2015 + dx * (year - 2015))

            def sample(color):
                y = read_y(img, alpha, color, x)
                return low + (y0 - y) * (high - low) / (y0 - ytop)

            new = sample((0, 176, 80))
            if year == 2047:
                print(f"End label {end} MW compared to chart {new:.0f} MW")
                continue
            check = sample((0, 112, 192))
            print(
                season,
                year,
                old[year],
                round(check),
                round(new, -1),
                round(new - old[year], -1),
                sep=" | ",
            )
