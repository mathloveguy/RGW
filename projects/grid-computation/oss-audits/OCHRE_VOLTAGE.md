# OCHRE-01 · Which repair restores the dwelling response?

**Both changes are needed.** Correcting only the ZIP coefficients leaves the dwelling insensitive to an external voltage. Forwarding only the voltage exposes the reversed coefficients, increasing the error in daily electricity use at both off-nominal voltages in this test.

A separate [55-customer comparison](../../grid-envelopes/OCHRE_FEEDER.md) brackets the loading limits under all three mappings for a homogeneous heat-pump stress test. The [mixed-load extension](../../grid-envelopes/OCHRE_DAY.md) allows ordinary demand at every home and covers the full IEEE day.

| Local intervention | 0.95 pu kWh | 1.05 pu kWh | 0.95 pu kvarh | 1.05 pu kvarh |
|---|---:|---:|---:|---:|
| Dev, unchanged | 37.336 | 37.336 | 23.122 | 23.122 |
| Coefficients only | 37.336 | 37.336 | 23.122 | 23.122 |
| Voltage forwarding only | 29.358 | 47.704 | 22.550 | 23.784 |
| Both | 36.454 | 38.358 | 17.961 | 29.835 |
| Independent calculation from nominal device outputs | 36.454 | 38.358 | 17.961 | 29.835 |

[The check](ochre_voltage.py) uses the [pinned dev version and input files](OCHRE_CHECK.md) for January 15, 2018, with 144 ten-minute steps. It restarts the bundled dwelling for each run. A baseline run saves each device’s nominal active and reactive outputs. For each requested voltage it evaluates the labeled polynomials separately on those outputs, leaves devices without ZIP data unchanged, and sums the results. All ten ZIP devices get the key when forwarding is enabled. The combined local [patch](patches/ochre_01_zip_voltage_model.patch) matched the independent totals within $2\times10^{-15}$ kW and kvar at every step, including a third schedule cycling through 0.95, omitted, 1.05 and 1.00 pu. Its eight bundled tests also passed.

A separate scheduled load verifies that a missing voltage returns to nominal after a low-voltage step and after a disconnect. A dwelling handles zero grid voltage through [separate islanding logic](https://github.com/NatLabRockies/OCHRE/blob/92a78e4161eeb26a0a35b96169a37f6f5229a3a0/ochre/Dwelling.py#L210-L273). This test makes no claim about that mode. The dwelling applies ZIP after calculating heat gains. These results concern the modeled electrical outputs for this building and day. They do not establish a change in delivered heat, actual consumption or emissions.

## Reproduce

Use the [OCHRE-01 environment](OCHRE_CHECK.md#reproduce) with pristine `dev` and the vectors-only copy `fixed`. Run the commands once in that temporary workspace from the repository root.

~~~sh
audit=projects/grid-computation/oss-audits
pair="$audit/patches/ochre_01_zip_voltage_model.patch"
for stage in forwarding together; do
    mkdir -p "$work/$stage/test/test_equipment"
    cp -R "$work/dev/ochre" "$work/$stage/"
done
awk '/^@@/{n++} n<2' "$pair" | patch -d "$work/forwarding" -p1
patch -d "$work/together" -p1 < "$pair"
for stage in dev fixed forwarding together; do
    PYTHONPATH="$work/$stage" "$work/venv/bin/python" -B "$audit/ochre_voltage.py" "$stage"
done
PYTHONPATH="$work/together" "$work/venv/bin/python" -B -m pytest -q -p no:cacheprovider \
    "$work/together/test/test_equipment/test_zip_voltage.py"
~~~
