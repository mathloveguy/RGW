# OCHRE-01 · Imported-package verification

22 December 2026 UTC. **The real/reactive ZIP coefficient reversal reproduces in the installed `ochre-nrel==0.9.2` wheel and at the pinned dev commit.** A separate voltage-input forwarding defect reproduces on both. The two-line local ZIP repair corrects the first defect across all 32 included built-in coefficient rows. The forwarding test still exhibits the second defect.

## Evidence

The [dev constructor](https://github.com/NatLabRockies/OCHRE/blob/92a78e4161eeb26a0a35b96169a37f6f5229a3a0/ochre/Equipment/Equipment.py#L67-L72) initializes `zip_data` with P coefficients first and Q coefficients second. At voltage ratio $r=V/V_0$, the independent calculation is

$$
P=P_0(Z_pr^2+I_pr+P_p),\qquad Q=P_0\tan(\arccos(\mathrm{pf}))(Z_qr^2+I_qr+P_q).
$$

[The implementation](https://github.com/NatLabRockies/OCHRE/blob/92a78e4161eeb26a0a35b96169a37f6f5229a3a0/ochre/Equipment/Equipment.py#L198-L216) selects the other vector for each quantity at off-nominal voltage. The [reviewed main commit](https://github.com/NatLabRockies/OCHRE/blob/0bf050355048a92301ece3122f8e5043889ad81c/ochre/Equipment/Equipment.py#L203-L221), [v0.9.2 tag](https://github.com/NatLabRockies/OCHRE/blob/v0.9.2/ochre/Equipment/Equipment.py) and file in the installed [PyPI 0.9.2 release](https://pypi.org/project/ochre-nrel/0.9.2/) are byte-identical after normalizing line endings (SHA-256 `b7f47743d4a4444cd15a7074515aaa35ed9d539e7813c54c419e3466935113e8`). The imported dev source at commit `92a78e4161eeb26a0a35b96169a37f6f5229a3a0` has SHA-256 `534875858a9ed469135e87eaf1d008c0f711965b0371162af1eee37c36fa45fa`. Both imports report version 0.9.2.

[ochre_check.py](ochre_check.py) instantiates the imported `Equipment`, reads the packaged [ZIP parameter table](https://github.com/NatLabRockies/OCHRE/blob/92a78e4161eeb26a0a35b96169a37f6f5229a3a0/ochre/defaults/ZIP%20Parameters.csv), calls `run_zip` and computes the expected polynomial independently. Both versions produce the same numbers. The simple case takes real constant impedance, reactive constant power, $P_0=2$ kW and $Q_0=1$ kvar; the built-in cases use $P_0=3$ kW and the row's nominal power factor.

| Case | V/V0 | Expected (kW, kvar) | Unpatched (kW, kvar) |
|---|---:|---:|---:|
| Distinct pure vectors | 0.95 | (1.805000, 1.000000) | (2.000000, 0.902500) |
| Distinct pure vectors | 1.00 | (2.000000, 1.000000) | (2.000000, 1.000000) |
| Distinct pure vectors | 1.05 | (2.205000, 1.000000) | (2.000000, 1.102500) |
| ASHP Heater, pf 0.84 | 0.95 | (2.936400, 1.442602) | (2.233350, 1.896727) |
| ASHP Heater, pf 0.84 | 1.05 | (3.074400, 2.576220) | (3.988350, 1.985866) |
| Electric Baseboard, pf 1 | 0.95 | (2.715900, 0) | (2.827125, 0) |
| Dishwasher, pf 0.99 | 0.95 | (2.707500, 0.427477) | (3.000000, 0.385798) |

All 32 rows marked included in the bundled table were checked at 0.95, 1.00 and 1.05 (96 cases per version). The real component disagrees with the intended polynomial off-nominal for 27/32 rows and reactive for 18/32. There are 27 rows with different P and Q vectors. For ASHP Heater at 1.05 the real-power increase relative to 3 kW is 32.945% instead of the 2.48% implied by P coefficients. Even unity nominal power factor leaves the real-power error in the baseboard example.

## Independent voltage forwarding check

The [documented grid interface](https://github.com/NatLabRockies/OCHRE/blob/92a78e4161eeb26a0a35b96169a37f6f5229a3a0/docs/source/ControllerIntegration.rst#L207-L222) takes `dwelling.update(schedule_inputs={'Voltage (-)': v})`. [Dwelling.update_inputs](https://github.com/NatLabRockies/OCHRE/blob/92a78e4161eeb26a0a35b96169a37f6f5229a3a0/ochre/Dwelling.py#L210-L234) stores house voltage and forwards the mapping. [Simulator.update_inputs](https://github.com/NatLabRockies/OCHRE/blob/92a78e4161eeb26a0a35b96169a37f6f5229a3a0/ochre/Simulator.py#L194-L211) accepts keys only if present in `all_schedule_inputs`; [Equipment.update_model](https://github.com/NatLabRockies/OCHRE/blob/92a78e4161eeb26a0a35b96169a37f6f5229a3a0/ochre/Equipment/Equipment.py#L218-L255) uses 1 p.u. when the key is absent.

- Actual `ScheduledLoad`, 2 kW schedule, nominal 1 kvar, **equal constant-impedance vectors**. `update(schedule_inputs={'Voltage (-)': .95})` leaves the voltage key absent, returning 2 kW and 1 kvar. Calling `update_inputs()`, inserting 0.95 into `current_schedule` and calling `update_model()` returns 1.805 kW and 0.9025 kvar. The equal vectors make this independent of the reversal.
- Actual bundled Dwelling (`bldg0112631-up11.xml`, matching schedule, Denver weather, seed 0, Jan 15 2018, 10-min resolution, duration one day). On separately initialized first steps requesting 1.00, 0.95 and 1.05 p.u., the dwelling stores each voltage but none of ten electric ZIP-configured equipment objects receives the voltage key. Total P and Q remain 2.2879175530 kW and 1.4732350344 kvar at all three voltages within each version. Both warn about the weather station ID and tight heating/cooling setpoints; the three runs differ only by voltage.
- The vectors-only patch leaves forwarding unchanged. The [four-way dwelling check](OCHRE_VOLTAGE.md) separately verifies both changes and the response to omitted voltages.

## Local repair and regression

[ochre_zip_vectors_only.patch](ochre_zip_vectors_only.patch) changes two operands in `Equipment.run_zip`. The pre-patch `--verify-zip-fix` assertion fails on the 0.95 distinct-vector case; on a patched scratch copy of dev it passes all 96 packaged-table evaluations and the distinct-vector, zero-voltage, nonunit nominal-voltage and negative-real-power checks. The original [`test_equipment.py`](https://github.com/NatLabRockies/OCHRE/blob/92a78e4161eeb26a0a35b96169a37f6f5229a3a0/test/test_equipment/test_equipment.py) yields seven passing tests before and after the patch (one unchanged pytest collection warning for helper `TestEquipment`). Its original ZIP test uses identical P/Q vectors. The differential regression covers this gap. This is an AI execution check of a narrow implementation change, with no full-suite repetition, thermal-equivalence check, field impacts or maintainer review.

## Reproduce

Actual environment: macOS arm64, Python 3.12.9 and Tk 8.6. Homebrew Python 3.12 lacked `_tkinter` and could not import OCHRE. The run used a temporary [Astral standalone CPython 3.12.9 build from 20250317](https://github.com/astral-sh/python-build-standalone/releases/tag/20250317) (arm64 macOS `install_only`, verified SHA-256 `7c7fd9809da0382a601a79287b5d62d61ce0b15f5a5ee836233727a516e85381`). The actual GUI dependency imported normally. The [PyPI wheel's published SHA-256](https://pypi.org/pypi/ochre-nrel/0.9.2/json) is `f2c36aadfb3808535fd8ad230af3bb91d24a3098e072636172c02eb3b261f5db`.

From RGW root, using a Tk-capable Python 3.12. The commands pin each dependency. The original `pip check` reported no broken requirements. Keep the same shell for the linked voltage and lockout tests.

```sh
work=$(mktemp -d)
python3.12 -m venv "$work/venv"
"$work/venv/bin/python" -m pip install --no-deps \
  ochre-nrel==0.9.2 numpy==1.26.4 pandas==2.2.3 scipy==1.15.3 matplotlib==3.10.1 \
  Pint==0.23 pvlib==0.13.1 NREL-PySAM==6.0.0 PsychroLib==2.5.0 numba==0.61.2 \
  xmltodict==0.14.2 pyarrow==19.0.1 fastparquet==2024.11.0 rainflow==3.2.0 pytz==2024.2 \
  python-dateutil==2.9.0.post0 click==8.1.8 boto3==1.36.26 botocore==1.36.26 \
  certifi==2025.1.31 charset-normalizer==3.4.1 contourpy==1.3.1 cramjam==2.9.1 \
  cycler==0.12.1 fonttools==4.56.0 fsspec==2025.2.0 h5py==3.13.0 hatchling==1.27.0 \
  idna==3.10 iniconfig==2.0.0 jmespath==1.0.1 kiwisolver==1.4.8 llvmlite==0.44.0 \
  packaging==24.2 pathspec==0.12.1 pillow==11.1.0 pluggy==1.5.0 pyparsing==3.2.1 \
  pytest==8.3.5 requests==2.32.3 s3transfer==0.11.2 setuptools==75.8.0 six==1.17.0 \
  trove-classifiers==2025.2.18.16 typing_extensions==4.16.0 tzdata==2025.1 \
  urllib3==2.3.0 wheel==0.45.1
"$work/venv/bin/python" -m pip check
export MPLCONFIGDIR="$work/mpl" XDG_CACHE_HOME="$work/cache" NUMBA_CACHE_DIR="$work/numba"
export AWS_EC2_METADATA_DISABLED=true
script=projects/grid-computation/oss-audits/ochre_check.py
"$work/venv/bin/python" -B "$script" --dwelling
curl -fL https://codeload.github.com/NatLabRockies/OCHRE/tar.gz/92a78e4161eeb26a0a35b96169a37f6f5229a3a0 -o "$work/dev.tar.gz"
shasum -a 256 "$work/dev.tar.gz"
mkdir -p "$work/dev" "$work/fixed"
tar -xzf "$work/dev.tar.gz" --strip-components=1 -C "$work/dev"
PYTHONPATH="$work/dev" "$work/venv/bin/python" -B "$script" --dwelling
PYTHONPATH="$work/dev" "$work/venv/bin/python" -B "$script" --verify-zip-fix --zip-only # expected failure
cp -R "$work/dev/ochre" "$work/fixed/"
patch -d "$work/fixed" -p1 < projects/grid-computation/oss-audits/ochre_zip_vectors_only.patch
PYTHONPATH="$work/fixed" "$work/venv/bin/python" -B "$script" --verify-zip-fix --dwelling
```

The dev tar SHA-256 is `399b3ee35e6f618ec27d1f1f045ba23b06c8f401981880d0e09806ee25ae6c78`. The built-in CSV normalized hash is `628197371152dc066e847a47ce95c3dbc7b68e6a7e019eee57d297ad38f1bc21` in both versions. For the existing focused tests, copy `test/__init__.py`, `test/test_equipment/__init__.py` and `test/test_equipment/test_equipment.py` from dev to the corresponding fixed directories. Use `python -m pytest -q -p no:cacheprovider test/test_equipment/test_equipment.py` in each source directory using the venv interpreter.
