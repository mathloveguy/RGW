#!/usr/bin/env python3
"""Draw the batch 3 release-check sample and write its one adapted script.

The sample is 14 of the 175 repro scripts under */repros/, drawn with
random.Random(20261221).sample() from the sorted relative paths. See
RELEASE_SAMPLE.md for the packages, run commands and results.

    python release_sample.py                 # print the sample
    python release_sample.py --adapt DIR     # also write DIR/PP-08_repro.py

PP-08's script uses development-branch pandapower constructors. The adapted
copy uses create_empty_network and create_line_from_parameters, which
pandapower 3.3.3 and 3.5.6 provide, and changes nothing else.
"""
import argparse
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED, SIZE = 20261221, 14


def sample():
    paths = sorted("./" + p.relative_to(HERE).as_posix() for p in HERE.glob("*/repros/*.py"))
    assert len(paths) == 175, len(paths)
    return sorted(random.Random(SEED).sample(paths, SIZE))


def adapt_pp08(out_dir):
    src = (HERE / "flagship-core-deep/repros/PP-08_repro.py").read_text()
    for old, new in [
        ("from pandapower.create import create_buses, create_ext_grid, create_lines, create_shunt\n",
         "from pandapower import create_buses, create_ext_grid, create_line_from_parameters, "
         "create_shunt, create_empty_network\n"),
        ("from pandapower.network import pandapowerNet\n", ""),
        ("from pandapower.run import runpp\n", "from pandapower import runpp\n"),
        ('net = pandapowerNet(name="pp08_passive")', 'net = create_empty_network(name="pp08_passive")'),
        ("create_lines(net, ", "create_line_from_parameters(net, "),
        (", line_params=params)", ", **params)"),
    ]:
        assert old in src, old
        src = src.replace(old, new)
    out = Path(out_dir) / "PP-08_repro.py"
    out.write_text(src)
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--adapt", metavar="DIR")
    args = parser.parse_args()
    for p in sample():
        print(p)
    if args.adapt:
        print(f"wrote {adapt_pp08(args.adapt)}")


if __name__ == "__main__":
    main()
