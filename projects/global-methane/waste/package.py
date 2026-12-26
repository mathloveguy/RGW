"""Build the operator distribution from specific public and synthetic assets."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

FILES = {
    'pilot': '''Methane-Bid.html OFFER.md README.md brief.html brief.pdf build.py contract.js
        deal.cjs deal.csv example.csv ledger.csv margins.csv model.js observed.csv outlet-example.csv page.html
        replay.cjs review.js sites.json sites.py stress.csv test.cjs verify.py well-example.csv''',
    'outlets': 'README.md SHORTLIST.md outlets.py results.csv shortlist.csv shortlist.py',
    'triage': '''README.md compare.py comparison.csv extract.py maintenance.csv maintenance.py
        rank.py replay.csv replay.py summary.csv summary.py''',
    'field': 'README.md audit.py',
    'validation': '''README.md blank.csv example_plan.json examples.py synthetic.csv synthetic_hold.csv
        test_validate.py validate.py''',
}
INTRO = """Methane Bid   /   Landfill power evaluation kit

1. Read pilot/brief.pdf and open pilot/Methane-Bid.html locally.
2. In Power outlets, select Try capped service. Test 3% and 5% gas gains.
   Use Get site template to replace public profiles with your own monthly totals.
3. In Well records, import a copy of existing readings using pilot/well-example.csv.
4. See pilot/README.md for inputs and pilot/OFFER.md for price and cost evidence.
5. Read validation/README.md before planning a trial. Use a new folder for field data.

Illustrative and historical comparisons only. Never use a ranking to adjust plant
controls, approve payment or report avoided emissions. No operator has verified the
example economics. Keep raw meter records, personal data and contracts private.
"""


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    root = Path(__file__).resolve().parent
    args = parser.parse_args()
    with ZipFile(args.output, 'x') as archive:
        def add(name, data):
            info = ZipInfo('Methane-Bid/' + name, (2026, 12, 27, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=ZIP_DEFLATED)
        add('START-HERE.txt', INTRO.encode())
        for folder, items in FILES.items():
            for basename in items.split():
                name = folder + '/' + basename
                add(name, (root/name).read_bytes())


if __name__ == '__main__':
    main()
