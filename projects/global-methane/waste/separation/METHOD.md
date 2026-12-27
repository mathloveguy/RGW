# Mechanics and replay

All geometry is in mm. Vertical approach is the additional motion from first reference touch. Mean gaps integrate the full 96 mm width except fields ending in 72 and their explicitly named summaries. Those use the coated central 72 mm, with endpoint weights halved. The reported clearance subtracts the 1 mm projecting jaw tip normal to the insert, with vertical projection cos(angle), from the root height above the highest point. A positive value does not include the film or a mound of paste.

- [Plate](plate.py) uses a Morley plate, a clamped root, a prescribed normal load and unilateral edge contact. [Linear solid](solid.py) uses fully integrated 27-node hexahedra, eliminating internal unknowns strip by strip. [Finite rotation](finite.cpp) uses Green strain with a quadratic energy and 27-point integration. [Nonlinear equilibrium](nonlinear.py) balances the edge reactions at prescribed vertical force. Contact springs act at nominal transverse positions. The applied drag is a prescribed tangential line force, with no friction or fluid law.
- The reference elastic modulus is 1,500 MPa and Poisson ratio 0.38. The [128 Sobol cases](challenge.py) vary modulus from 1,200 to 1,800 MPa, line load from 0.08 to 0.12 N/mm, stiffness from 1 to 9 N/mm², drag from 0 to 0.012 N/mm and angle from 27° to 33°. Other perturbations change stock and web thickness. [Rotation](angle.py) adds 15° to those angles while keeping the same surface and perturbations. This later exploration was informed by the first results. The cases are not independent validation.
- An edge tangent at or below horizontal is recorded as an inadmissible pose. The two-millimetre moving average is a line force density, not a pressure. At 0.1 N/mm and 3 N/mm² a uniform spring shortens by 33 µm. A 20 µm gap is a diagnostic scale only. The [direct alignment runs](results/alignment.csv) retain failed solves. [Continuation](results/ramp.csv) reuses k=3 and 30 solutions for k=300. [report.py](report.py) compares the successful overlaps.
- [Passage](results/passage.csv) checks P6 and P8 at 45° and R6 at 30° on W16 with eight registrations, three load and drag pairs, and three stiffnesses. All 216 runs finished without a reversed tangent. The lowest calculated distance from the lower edge to the start of the split was 3.26 mm. P6 had at least 2.38 mm below the jaw in this series. Its maximum mean gap on the coated span rose from 17.8 µm at k=3 to 34.4 µm at k=300. No receiver adhesion, mechanical safety or yield follows from the calculation.

## Replay

Use a fresh output directory. The study ran on Python 3.12 with NumPy, SciPy, scikit-fem, CadQuery, ezdxf, Pillow, ReportLab, Poppler and a C++17 compiler. The finite element studies can take hours. Some tables resume from existing IDs. Keep independent outputs separate. The comparisons of a uniform strain energy, tangent, cantilever, force balance, work and small-load limit run before the sweep.

```sh
mkdir repeat
c++ -std=c++17 -O3 -fPIC -shared finite.cpp -o repeat/finite.so
python3 verify.py repeat/finite.so
python3 -m unittest test_balance
python3 hardware.py repeat/hardware
python3 receiver.py repeat/hardware
python3 sheets.py repeat/R6.pdf
python3 balance.py blank repeat/bench.csv
python3 screen.py repeat/plate.csv 1
python3 screen.py repeat/plate_half.csv .5
python3 design.py repeat/sections.csv
python3 challenge.py repeat/finite.so repeat/challenge.csv
python3 challenge.py repeat/finite.so repeat/medium.csv --grid medium --cases flat wave groove thin H002
python3 alignment.py repeat/finite.so repeat/alignment.csv
python3 alignment.py repeat/finite.so repeat/ramp.csv --ramp
python3 alignment.py repeat/finite.so repeat/fine.csv --grid dense
python3 angle.py repeat/finite.so repeat/angle.csv
python3 passage.py repeat/finite.so repeat/passage.csv
python3 report.py repeat
```

To inspect the published jet plot separately, obtain [the Birmingham PDF](https://pure-oai.bham.ac.uk/ws/files/61058071/Tuck_et_al_Cleaning_of_thick_films_using_liquid_jets_Energy_Procedia_2019.pdf) and run `python3 pulse.py path/to/paper.pdf`. The script checks the document hash, raster dimensions, axes, marker pairing and boxed final time. The chart and source PDF are not distributed here.
