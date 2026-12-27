# Reproduction

The lab worksheets use the Python standard library. The numerical and CAD work ran with Python 3.12 and [these versions](requirements.txt). Work from this folder in a clean virtual environment. No downloads are needed after the dependencies are installed. The checks contain generated readings, never observations. Use new destination directories. Rebuilding CAD can change exporter metadata.

## Decision tests

```sh
python3 -m unittest discover
python3 replay.py core repeat/core
python3 replay.py pitch repeat/pitch
python3 replay.py panel repeat/panel
python3 replay.py search repeat/search
```

The [runner](replay.py) checks shapes and values against [the saved outputs](results/), with absolute and relative tolerances. It is strict on categorical labels. A different linear algebra library can choose a reflected co-worst case. Review any mismatch before attributing it to roundoff. Rows sharing a layout or source are correlated scenarios. Never treat row counts as independent sites.

- **core** replays the X500 half and full duty analytical integration, shared rows, R3 through-window stress, 885 flat placements and their verification, air labelling and failure reversals. The window sweep sets the lost-run case to disconnected by topology. Its blank peak is intentional.
- **pitch** checks the equal-stock P600 revision, matched straight controls, effective area crossings and the U4 refinement reversal.
- **panel** replays 16 challenges for seven designs, pressure and inlet sensitivities, identical-position controls, sliding damage widths and coupled ducts. Competing terminal designs have differing lane counts and spacing. Evaluate the same physical damage and the same number of closed lines separately.
- **search** checks the earlier low-duty candidate selection and the C64 half-panel tests. The 3 × 120 half grid refers to 15.25 m. A dual-ended plan uses 3 × 240 over 30.5 m. The 4 × 720 R3 grid represents 45.75 active m, with an additional 64 mm of pipe charged in the two links at the intermediate row. Other than explicitly listed dimensions all coordinates in model code are metres. In output tables, station and lane codes in network cuts start at zero, drawings at one.

## CAD and printable sheets

```sh
python3 longrod.py repeat/continuous
python3 windows.py repeat/continuous
python3 center.py repeat/center/metric --stock-seal
python3 center.py repeat/center
python3 strip.py repeat/strip.csv --draw repeat/center
python3 ports.py repeat/returns
python3 fold_tool.py repeat/returns
python3 guide.py repeat/returns
python3 spacer.py repeat/returns --cad
python3 spacer.py repeat/returns/rev-B --cad --rev-b
python3 fixture.py repeat/hardware
python3 coupon.py repeat/core
python3 through.py repeat/R3.pdf
python3 review.py repeat/P4.pdf
python3 packet.py repeat/T9.pdf
```

Read STEP as millimetres. Compare imported solids, occupied envelope and interference independently. The primary assemblies are `continuous/R3-P600.step`, `continuous/R3-P4.step`, `continuous/R3-U4.step` and `center/metric/*-assembled.step`. DXF files contain reference or inspection layers. Do not send all layers to a cutter. Earlier Rev A and B55 diagnostic files are not parts lists.

## Prior search archive

These are preceding selection studies, including failures. They are optional for the current decision. Run the following in a new directory named `prior` under this folder by keeping the working directory here. Some sweeps are long. Mesh edge screening, symmetry reductions, focused holdouts and the final paired-duct cases have different load envelopes.

```sh
mkdir prior
python3 contest.py prior/contest.csv
python3 contest.py prior/verifyB.csv --full
python3 qualification.py one prior/one.csv
python3 qualification.py stress prior/stress.csv
python3 refine.py prior/one.csv prior/refineB.csv
python3 shape.py prior/shape2.csv
python3 shortlist.py prior/shortlist.csv
python3 harden.py prior/shortlist.csv prior/harden.csv
python3 aperture.py prior/aperture.csv 4 6 8 12
python3 flute.py prior/flute.csv
python3 bearing.py prior/bearing.csv
python3 bearing.py prior/bearing_fine.csv --fine
python3 cassette.py prior/cassette.csv
python3 guard.py prior/guard.csv
python3 guard.py prior/qualify.csv G8.9.2 G9.8.1 G9.10.1 G9.12.1 G9.6.2 G10.7.1
for mode in footprint nested confirm
do
    python3 faults.py "$mode" "prior/$mode.csv"
done
python3 tail.py scan prior/tail.csv
python3 tail.py probes prior/probes.csv T9.8.2 T9.10.1 T9.12.1 T10.8.1 Plain13 Twin6 Turn10 Tie8 Heavy8
python3 tail.py extended prior/extended.csv T9.10.1 T9.12.1 Heavy8
python3 loaded.py primary prior/pad.csv
python3 loaded.py compare prior/competition.csv
python3 loaded.py detail prior/spot.csv
python3 loaded.py joints prior/joints.csv
python3 source.py prior/source.csv
python3 fold.py prior/fold.csv
python3 weave.py prior/weave.csv
python3 return_test.py screen prior/turns.csv
python3 return_test.py verify prior/loop.csv
python3 stagger.py prior/stagger.csv
python3 skip.py coarse prior/f6scope.csv
python3 skip.py verify prior/f6.csv
python3 skip.py fine prior/f6fine.csv
python3 rivals.py screen prior/outlets.csv
python3 rivals.py duel prior/duel.csv
python3 reserve.py mesh prior/alignflow.csv
python3 reserve.py hot prior/hot.csv
python3 reserve.py tag prior/chase.csv
python3 reserve.py limit prior/limits.csv
python3 stress_f6.py mesh prior/converge.csv
python3 stress_f6.py phase prior/phase.csv
for mode in offset broad final edge
do
    python3 spread.py "$mode" "prior/$mode.csv"
done
python3 positions.py prior/space.csv
python3 offset.py prior/narrow.csv
for mode in challenge gaps sweep tolerance
do
    python3 refit.py "$mode" "prior/B$mode.csv"
done
python3 duty.py patch prior/patch.csv
python3 duty.py envelope prior/envelope.csv
python3 flare.py prior/flare.csv
python3 footing.py prior/footing.csv
python3 samecloth.py prior/samecloth.csv
```

For a narrow verification use `python3 -m unittest test_panel test_continuity`. To create the portable engineering bundle, run `python3 package.py /path/to/new-lab.zip`. No on-site records are included.
