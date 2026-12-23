# OCHRE-02 · Heating demand and allocation below HP lockout

22 December 2026 UTC. **Confirmed on actual imported dev and 0.9.2 release for ideal-capacity ASHP heating without external capacity controls.** The controller computes a positive heat requirement and allocates zero backup because it subtracts heat pump capacity before applying the compressor lockout. Some Off steps are legitimate. The defect is supported by the positive-demand observations and same-state interventions below.

## Normal model execution

The [input documentation](https://github.com/NatLabRockies/OCHRE/blob/92a78e4161eeb26a0a35b96169a37f6f5229a3a0/docs/source/InputsAndArguments.rst#L458-L466) specifies the HP minimum and electric backup maximum outdoor temperatures. The [ideal-capacity solver](https://github.com/NatLabRockies/OCHRE/blob/92a78e4161eeb26a0a35b96169a37f6f5229a3a0/ochre/Equipment/HVAC.py#L369-L407) computes required capacity from the building state and setpoint, adjusts for fan heat and clips the available HP capacity. In [ASHPHeater.update_internal_control](https://github.com/NatLabRockies/OCHRE/blob/92a78e4161eeb26a0a35b96169a37f6f5229a3a0/ochre/Equipment/HVAC.py#L1235-L1268) the call to `update_er_capacity(hp_capacity)` occurs before the HP lockout, and [the ER allocator](https://github.com/NatLabRockies/OCHRE/blob/92a78e4161eeb26a0a35b96169a37f6f5229a3a0/ochre/Equipment/HVAC.py#L1351-L1375) subtracts that provisional capacity from the ideal requirement.

[ochre_lockout.py](ochre_lockout.py) records the original method's positive `capacity_ideal` at each actual control decision in the two earlier bundled-building cases, then observes the executed mode and delivered heat. The observation wrapper calls the original controller exactly once in each normal step. It records the allocator's actual result and evaluates its pure `update_er_capacity(0)` counterfactual without changing model state. Model-requested demand is distinct from a measured building load and includes the model's own temperature forecast. Count a gap only below HP lockout and the backup temperature limit, with positive modeled ideal capacity and available backup (>1 W), nonzero provisional HP allocation, near-zero requested ER, requested and executed Off modes, and zero heat output. Both the 0 W and 10 W eligibility thresholds produce the same counts as 1 W.

- Default BEopt case: `BEopt_example.xml` and matching schedule, Denver TMY3, Dec 30–31 2018, 10-min steps, seed 0. Actual HPXML lockout is 0°F (−17.777778°C). Rated backup is 11.014 kW.
- 30°F test: `bldg0112631-up11.xml` and matching schedule, same weather/resolution/seed, Jan 1–14 2018, HP lockout intentionally set to −1.111111°C. Rated backup is 11.704 kW. This is a constructed equipment-lockout override.

| Imported version / scenario | All steps / below HP lockout | Positive demand and eligible backup | Positive-demand allocation misses | Off with no positive demand |
|---|---:|---:|---:|---:|
| Dev / default | 288 / 9 | 6 | 5/6 | 3 |
| 0.9.2 / default | 288 / 9 | 6 | 5/6 | 3 |
| Dev / 30°F | 2016 / 669 | 669 | 270/669 (40.36%) | 0 |
| 0.9.2 / 30°F | 2016 / 669 | 669 | 258/669 (38.57%) | 0 |
| Patched dev / default | 288 / 9 | 5 | 0/5 | 4 |
| Patched dev / 30°F | 2016 / 669 | 669 | 0/669 | 0 |

All unpatched misses delivered exactly zero heat, and the ER allocator at HP capacity zero could cover the entire positive ideal request. Missed demand min/median/max is 0.418/4.369/4.731 kW in the default case on both versions, and 2.172/4.204/5.973 kW on dev at 30°F (release: 2.285/4.236/5.883 kW). In the dev 30°F case, only 22 of 270 missed decisions had current indoor temperature at or below the setpoint before the step (release: 25/258). Such a temperature proxy can miss substantial modeled demand. The numerical trajectories differ between release and dev, so the 30°F counts are reported separately. The counts use the actual lockout threshold and demand in each trajectory.

## Same-state controls

At the first missed decision in each scenario, the script initializes the same building again, replays the unchanged model up to that step, and changes one thing for that step only. Hashes of the full envelope state and initialization inputs, previous mode and mode time, and numerical indoor/outdoor temperature, setpoint, ideal demand and provisional HP capacity match their baseline before each intervention. Temporarily permitting the compressor identifies the lockout branch. Keeping the lockout and instead passing zero HP capacity to the ER allocator during *the mode decision only* identifies the allocation ordering. Both then run the native power/heat calculation.

| Witness (dev) | Requirement / provisional HP | Original mode / heat | Allow HP for one step | Keep HP lockout, allocate ER from zero HP |
|---|---:|---:|---:|---:|
| Dec 31 22:30, outdoor −18.3°C, indoor 21.7625°C, setpoint 21.6667°C | 4687.328 W / 4687.328 W | Off / 0 W | HP On / 5037.457 W | ER On / 5037.457 W |
| Jan 1 08:30, outdoor −5.9°C, indoor 20.7267°C, setpoint 20.6111°C | 4889.680 W / 4889.680 W | Off / 0 W | HP On / 5381.704 W | ER On / 5381.704 W |

The equivalent release witnesses also pass the matched check: the default case is numerically identical at displayed precision; the 30°F first gap is 4909.768 W ideal demand, 0 W delivered originally and 5403.814 W model-delivered heat under either intervention. The ER-only intervention delivers zero HP capacity in both cases. Allowing HP is an isolated diagnostic, not an operating proposal.

At Dec 31 23:00, the scheduled setpoint falls to 18.3333°C, while indoor temperature is 20.7757°C. The model computes −7739.541 W ideal heating capacity during HP lockout. The original and reallocated matched steps both remain Off, deliver zero heat and have zero ER demand. This is a direct counterexample to counting every Off lockout step as a missed call.

A two-line source edit on a new **scratch copy of pristine dev** sets the provisional HP capacity to zero immediately after `HeatPumpHeater.update_capacity(self)` if the ambient temperature is below a configured HP lockout. The existing later lockout check remains. The amended model follows the original subsequent control and thermal update logic. It eliminates the positive-demand Off gaps along both patched trajectories (last two table rows), including the four appropriate no-demand Off steps in the default case. Trajectory demand can change because earlier heat is supplied; thus denominators are recomputed rather than copied from the unpatched trajectories. The ZIP change from OCHRE-01 was absent from this scratch copy.

The [case review](REVIEW.md) now narrows OCHRE-02 to ideal-capacity allocation ordering on the modeled cases. Static/thermostatic backup behavior, external commands, minimum on/off delays and the broader repair are still separate checks. No measured heating, field implementation, energy or peak-demand effect is established.

## Reproduce

Same pinned Tk-capable Python environment, PyPI release and dev source archive as [OCHRE-01](OCHRE_CHECK.md). The imported HVAC files' normalized SHA-256 are `15a55f49d5c29671acf37236a856bbd7f5df4ce9709a71f3603d9f07e93744f2` (dev), `622f3868588a0e1ff7f3fa9a74dca7a219ee12169a7fad8463483ce24e29c267` (wheel) and `2f78d07f99e3fc8f71416151bd3202bd9b1a74fe3229f3465d5961ede7724c6a` (scratch repair). From RGW root after the environment setup in that note:

```sh
script=projects/grid-computation/oss-audits/ochre_lockout.py
export OPENBLAS_NUM_THREADS=1
"$work/venv/bin/python" -B "$script" --out "$work/lockout-release.json"
PYTHONPATH="$work/dev" "$work/venv/bin/python" -B "$script" --out "$work/lockout-dev.json"
mkdir -p "$work/lockout-fixed"
cp -R "$work/dev/ochre" "$work/lockout-fixed/"
LOCKOUT_TREE="$work/lockout-fixed" "$work/venv/bin/python" - <<'PY'
import os
from pathlib import Path
p = Path(os.environ['LOCKOUT_TREE']) / 'ochre/Equipment/HVAC.py'
s = p.read_text()
old = '            hp_capacity = HeatPumpHeater.update_capacity(self)\n            hp_on = hp_capacity > 0\n'
new = ('            hp_capacity = HeatPumpHeater.update_capacity(self)\n'
       '            if self.hp_lockout_temp is not None and self.current_schedule["Ambient Dry Bulb (C)"] < self.hp_lockout_temp:\n'
       '                hp_capacity = 0\n'
       '            hp_on = hp_capacity > 0\n')
assert s.count(old) == 1
p.write_text(s.replace(old, new))
PY
PYTHONPATH="$work/lockout-fixed" "$work/venv/bin/python" -B "$script" --out "$work/lockout-fixed.json"
```

The `--case default` and `--case 30F` switches run each independently. Repetition on 22 December 2026 reproduced every executed mode across all 6,912 steps (both cases in each of dev, release and repaired dev). Cross-process ideal-demand and delivered-heat rounding differences were below 3.2×10⁻¹⁰ W. The within-run matched interventions passed exact starting-state and input hashes. The three JSON outputs in `$work` record demand, provisional allocation, delivered heat and state hashes for each step. The script prints the matched intervention results. The default sample warns about garage lighting and an attic wall material match, and the 30°F sample warns about the weather station and close setpoints. The paired runs use the same inputs and warnings, with no external control or data fetch during simulation.
