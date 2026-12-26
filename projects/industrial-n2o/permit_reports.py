#!/usr/bin/env python3
"""Read China's public discharge-permit records and quarterly permit reports for one plant.

The national disclosure site (permit.mee.gov.cn) is public and needs no login. Each permit
record lists the plant's outlets by name, and its quarterly execution reports give, for each
main outlet and month, the tonnes emitted and remarks such as 未运行 (not running). This is how
the notes TREATMENT.md, PERMITS.md and ../potent-gases/HFC23_PERMITS.md were made.

  python3 -I permit_reports.py search  <part of the company name, in Chinese>
  python3 -I permit_reports.py fetch   <dataid> <outdir>      # summary, air page, report list
  python3 -I permit_reports.py outlets <outdir>               # outlet ids and names
  python3 -I permit_reports.py reports <outdir>               # open each quarterly report (needs Playwright)
  python3 -I permit_reports.py table   <outdir> [regex]       # rows of the saved reports, by outlet
  python3 -I permit_reports.py pages   <dataid> <outdir> <first> <last>   # page images of the permit copy

Example, for the largest adipic acid plant (the dataid is the last part of the record's address,
which permits.csv gives for each plant; Chinese names are in PERMITS.md and china_adipic_plants.csv):
  python3 -I permit_reports.py search 重庆华峰化工
  python3 -I permit_reports.py fetch aeb6647c72da48ef8c3cbeb0369de0fb out
  python3 -I permit_reports.py outlets out
  python3 -I permit_reports.py reports out
  python3 -I permit_reports.py table out "DA051|DA110|DA118"

Be polite: one request at a time, three seconds apart (built in). The reports are pages drawn
by script, so `reports` opens them in a headless Chromium through Playwright for Python
(`pip install playwright`, run with that environment's interpreter); set CHROME_PATH if
Playwright has no browser of its own. Everything else needs only curl.

The permit copy (副本) is served as page images, a few hundred for a large site. Its contents
page is near the front; the drawings (flow diagrams, site plan, a map that places each outlet id
at its unit) are the last pages; the change record with dates comes just before them. It has no
table linking production units to treatment units. `pages` prints how many pages there are and
saves the ones asked for as PNG; reading them needs eyes or OCR.

What the output can and cannot show: a named outlet shows that a unit is permitted, not that it
runs; a zero may mean "idle", "below detection" or "not entered"; no report gives N2O or HFC-23
tonnes. Read the remark column, and compare with outlets that show whether the line itself ran.
"""
import html
import os
import re
import subprocess
import sys
import time

BASE = "https://permit.mee.gov.cn/perxxgkinfo"
UA = "Mozilla/5.0"
PAUSE = 3


def curl(args, out):
    cmd = ["curl", "-s", "-m", "120", "-A", UA, "-o", out, "-w", "%{http_code} %{size_download}"] + args
    status = ""
    for _ in range(3):                                    # the site drops a request now and then
        status = subprocess.run(cmd, capture_output=True, text=True).stdout.strip()
        time.sleep(PAUSE)
        if status.startswith("200") and os.path.exists(out):
            break
    if not os.path.exists(out):
        open(out, "w").close()
    return status


def to_rows(page):
    """Table rows of an HTML page as lists of cell texts."""
    x = re.sub(r"<script.*?</script>|<style.*?</style>|<!--.*?-->", "", page, flags=re.S)
    x = re.sub(r"[\r\n\t]+", " ", x)
    x = re.sub(r"</t[dh]>", "\t", x)
    x = re.sub(r"</tr>|</p>|</div>|<br ?/?>|</h\d>|</li>", "\n", x)
    x = html.unescape(re.sub(r"<[^>]+>", "", x))
    rows = []
    for line in x.split("\n"):
        cells = [re.sub(r"[ \xa0]+", " ", c).strip() for c in line.split("\t")]
        cells = [c for c in cells if c]
        if cells:
            rows.append(cells)
    return rows


def search(name):
    out = os.path.join(os.environ.get("TMPDIR", "/tmp"), "permit_search.html")
    print(curl(["--data-urlencode", "registerentername=" + name, "-d", "page.pageNo=1",
                BASE + "/syssb/xkgg/xkgg!licenseInformation.action"], out), file=sys.stderr)
    page = open(out, encoding="utf8", errors="replace").read()
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", page, flags=re.S):
        cells = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", r, flags=re.S)]
        ids = re.findall(r"dataid=([a-f0-9]{32})", r)
        if cells and ids:
            print(" | ".join(cells[:7]), "| dataid=" + ids[0])


PAGES = {
    "summary": "getxxgkContent",
    "air": "approveAtmosphere_xkzgk",
    "reports": "getxxgkContentzxbg",
}


def fetch(dataid, outdir):
    os.makedirs(outdir, exist_ok=True)
    open(os.path.join(outdir, "dataid.txt"), "w").write(dataid + "\n")
    for name, key in PAGES.items():
        path = os.path.join(outdir, name + ".html")
        status = curl([f"{BASE}/xkgkAction!xkgk.action?xkgk={key}&dataid={dataid}"], path)
        rows = to_rows(open(path, encoding="utf8", errors="replace").read())
        open(path + ".txt", "w", encoding="utf8").write("\n".join(" | ".join(r) for r in rows))
        print(name, status, len(rows), "rows")


def outlets(outdir):
    seen = {}
    for line in open(os.path.join(outdir, "air.html.txt"), encoding="utf8"):
        m = re.match(r"((?:DA|FQ)[-\w]*\d+) \| ([^|]+)", line)
        if m:
            seen.setdefault(m.group(1), m.group(2).strip())
    for k in sorted(seen):
        print(k, seen[k])
    print(len(seen), "outlets", file=sys.stderr)


JS = """() => {
  const e = document.querySelector('.py-10.px-2') || document.body;
  return [...e.querySelectorAll('h1,h2,h3,h4,tr,div.text-center')]
    .map(r => r.tagName == 'TR' ? [...r.cells].map(c => c.textContent.trim()).join(' | ') : r.textContent.trim())
    .join('\\n');
}"""


def report_links(outdir):
    page = open(os.path.join(outdir, "reports.html"), encoding="utf8", errors="replace").read()
    links = []
    for row in re.findall(r"<tr[^>]*>(.*?)</tr>", page, flags=re.S):
        m = re.search(r'href="(https://permit\.mee\.gov\.cn/permitrep[^"]*)"', row)
        if m:
            label = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", row))).strip()
            links.append((label, html.unescape(m.group(1))))
    return links


def label_to_name(label):
    m = re.search(r"(\d{4})年第?(\d)季", label)
    if m:
        return f"{m.group(1)}Q{m.group(2)}"
    m = re.search(r"(\d{4})年(\d{1,2})月", label)
    if m:
        return f"{m.group(1)}M{int(m.group(2)):02d}"
    m = re.search(r"(\d{4})年", label)
    return (m.group(1) + "Y") if m else re.sub(r"\W+", "_", label)[:30]


def reports(outdir, only=r"季"):
    from playwright.sync_api import sync_playwright  # imported here so the other commands need no browser

    links = [(lab, u) for lab, u in report_links(outdir) if re.search(only, lab)]
    print(len(links), "reports listed", file=sys.stderr)
    opts = {"args": ["--no-sandbox"]}
    if os.environ.get("CHROME_PATH"):
        opts["executable_path"] = os.environ["CHROME_PATH"]
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    if proxy:
        opts["proxy"] = {"server": proxy}
    with sync_playwright() as p:
        browser = p.chromium.launch(**opts)
        page = browser.new_page(viewport={"width": 1600, "height": 1000})
        for label, url in links:
            path = os.path.join(outdir, "report_" + label_to_name(label) + ".txt")
            if os.path.exists(path) and os.path.getsize(path) > 2500:
                continue
            text = ""
            try:
                page.goto("about:blank")
                page.goto(url, timeout=60000)
                for _ in range(60):                      # wait until the table stops growing
                    now = page.evaluate(JS)
                    if len(now) > len(text):
                        text = now
                    elif len(text) > 1500:
                        break
                    page.wait_for_timeout(500)
            except Exception as err:                      # keep going; a missing report is recorded as empty
                print(label, "failed:", str(err)[:100], file=sys.stderr)
            open(path, "w", encoding="utf8").write(url + "\n" + label + "\n" + text)
            print(label_to_name(label), len(text), "characters")
            time.sleep(PAUSE)
        browser.close()


def table(outdir, pattern="."):
    """Print, for every outlet whose id or name matches, each pollutant's totals and remarks by report."""
    data = {}
    periods = []
    for name in sorted(os.listdir(outdir)):
        if not (name.startswith("report_") and name.endswith(".txt")):
            continue
        period = name[7:-4]
        periods.append(period)
        outlet = None
        for line in open(os.path.join(outdir, name), encoding="utf8"):
            cells = [c.strip() for c in line.rstrip("\n").split("|")]
            hit = [i for i, c in enumerate(cells) if re.match(r"D[AW]\d{3}", c)]
            if hit:
                outlet = cells[hit[0]]
                cells = cells[hit[0] + 1:]
            elif outlet is None or len(cells) < 6:
                continue
            if len(cells) >= 6:
                pollutant, _limit, total, m1, m2, m3 = cells[:6]
                remark = cells[6] if len(cells) > 6 else ""
                data.setdefault(outlet, {}).setdefault(pollutant, {})[period] = (total, f"{m1},{m2},{m3}", remark)
    for outlet in sorted(data):
        if not re.search(pattern, outlet):
            continue
        for pollutant, by_period in data[outlet].items():
            cells = []
            for period in periods:
                if period in by_period:
                    total, months, remark = by_period[period]
                    cells.append(f"{period}: {total} [{months}]" + (f" ({remark})" if remark else ""))
                else:
                    cells.append(f"{period}: -")
            print(outlet, "|", pollutant, "|", " | ".join(cells))


def pages(dataid, outdir, first, last):
    os.makedirs(outdir, exist_ok=True)
    jar, show = os.path.join(outdir, "jar"), os.path.join(outdir, "show.html")
    viewer = f"{BASE}/syssb/wysb/hpsp/hpsp-company-sewage!showImage.action?dataid={dataid}"
    print("viewer", curl(["-c", jar, viewer], show), file=sys.stderr)
    page = open(show, encoding="utf8", errors="replace").read()
    pkid = re.search(r'id="pkid" value="([a-f0-9]{32})"', page)
    count = re.search(r'id="imgCount" value="(\d+)"', page)
    if not pkid:
        sys.exit("no permit copy on the viewer page")
    print("pages in the copy:", count.group(1) if count else "unknown")
    def is_png(path):
        return os.path.exists(path) and open(path, "rb").read(8) == b"\x89PNG\r\n\x1a\n"
    failed = []
    for i in range(int(first), int(last) + 1):
        out = os.path.join(outdir, f"page{i:03d}.png")
        if is_png(out):
            continue                                          # already saved: do not ask again
        url = f"{BASE}/syssb/xkgg/xkgg!downFilePng.action?datafileid={pkid.group(1)}_{i}&fileType=pdffile&dataid={dataid}"
        print(i, curl(["-b", jar, "-e", viewer, url], out))
        if not is_png(out):                                   # a stale session answers 200 with a short error text
            if os.path.exists(out):
                os.remove(out)
            failed.append(i)
    if failed:
        print("not saved (run the command again for a fresh session):", failed)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "search":
        search(" ".join(a[1:]))
    elif len(a) == 3 and a[0] == "fetch":
        fetch(a[1], a[2])
    elif len(a) == 2 and a[0] == "outlets":
        outlets(a[1])
    elif len(a) == 2 and a[0] == "reports":
        reports(a[1])
    elif len(a) == 5 and a[0] == "pages":
        pages(a[1], a[2], a[3], a[4])
    elif len(a) in (2, 3) and a[0] == "table":
        table(a[1], a[2] if len(a) == 3 else ".")
    else:
        print(__doc__)
