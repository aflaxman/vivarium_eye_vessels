"""mutants.py [NAME ...]: takes every rule of the loss out of a copy of the sources, one at a time, and says which test of the tree fails then. A rule that can go
without a test that fails is not held. The tests are run on the sources as they are first.

    flock /dev/shm/loss_h/lock /opt/vev/bin/python -B mutants.py            (one process after the other, under the lock of run.sh)"""
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

TREE = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/loss")
COPY = Path("/dev/shm/loss_h/mutant")
OCTA = "src/vivarium_eye_vessels/octa/"
FORMS, COMPOSE, PACKAGE, PRESETS, DATASET = (f"tests/test_octa_{name}.py" for name in ("forms", "compose", "package", "presets", "dataset"))
BY_HAND = f"{FORMS}::test_a_slab_loses_a_share_of_itself_by_the_vessels_that_a_scan_shows_above_it"
UNDER = f"{FORMS}::test_a_deep_vessel_and_the_ground_are_dimmer_under_another_vessel_alone"
NOTHING = f"{FORMS}::test_what_loses_nothing_to_the_removal"
SHARE = f"{FORMS}::test_the_share_that_is_lost_goes_by_the_picture_above_with_its_own_grain"
MEAN = f"{FORMS}::test_what_the_labels_expect_under_a_wide_vessel_is_the_mean_of_the_scans"
NOISE = f"{FORMS}::test_the_noise_that_a_label_expects_loses_the_share_that_a_vessel_loses"
REFUSED = f"{FORMS}::test_a_number_that_a_form_cannot_have_is_refused_by_its_name"
RECORD = f"{FORMS}::test_the_record_of_a_shot_names_the_forms_and_what_the_preset_changed"
TABLE = f"{FORMS}::test_one_table_says_of_every_form_where_it_is_and_with_which_value_it_is_off"
NUMBERS = f"{COMPOSE}::test_what_a_slab_loses_to_the_removal_number_by_number"
EXPECT = f"{PACKAGE}::test_the_labels_expect_of_a_slab_what_the_removal_leaves_of_it"
CLAUSE = f"{PACKAGE}::test_the_labels_drop_a_vessel_where_the_removal_takes_its_flow"
README = f"{DATASET}::test_the_params_of_a_run_turn_the_five_forms_of_a_preset_on_and_change_them"
# name: (file, what stands there, what stands there without the rule, the tests that may see it)
MUTANTS = {
    "the share goes on above one V": ("compose.py", "return loss * np.minimum(above / unit, 1.0)", "return loss * (above / unit)", [NUMBERS]),
    "the same, seen by a scan": ("compose.py", "return loss * np.minimum(above / unit, 1.0)", "return loss * (above / unit)", [SHARE]),
    "the flow loses nothing": ("compose.py", "own_flow, own_noise = (1.0 - lost) * flow, (1.0 - lost) * noise", "own_flow, own_noise = flow, (1.0 - lost) * noise", [NUMBERS]),
    "the flow loses nothing, in a scan": ("compose.py", "own_flow, own_noise = (1.0 - lost) * flow, (1.0 - lost) * noise", "own_flow, own_noise = flow, (1.0 - lost) * noise", [UNDER]),
    "the noise loses nothing": ("compose.py", "own_flow, own_noise = (1.0 - lost) * flow, (1.0 - lost) * noise", "own_flow, own_noise = (1.0 - lost) * flow, noise", [NUMBERS]),
    "the noise loses nothing, in a scan": ("compose.py", "own_flow, own_noise = (1.0 - lost) * flow, (1.0 - lost) * noise", "own_flow, own_noise = (1.0 - lost) * flow, noise", [UNDER]),
    "the whole flow is held against the tail": ("compose.py", "stands_out = own_flow > left", "stands_out = flow > left", [NUMBERS]),
    "the tail loses as well": ("compose.py", "own_flow, own_noise = (1.0 - lost) * flow, (1.0 - lost) * noise", "own_flow, own_noise = (1.0 - lost) * flow, (1.0 - lost) * noise\n        left = (1.0 - lost) * left", [NUMBERS]),
    "the picture before the removal loses": ("compose.py", "return Composition(shown, before, replica, replica_left, removed_flow)", "before = np.maximum(np.maximum(rule.gain * own_flow, tail), own_noise)\n    return Composition(shown, before, replica, replica_left, removed_flow)", [NOTHING]),
    "removed flow by what is left of it": ("compose.py", "& (flow > _LEAST_REMOVED_FLOW * unit)", "& (own_flow > _LEAST_REMOVED_FLOW * unit)", [NUMBERS]),
    "flow that lost a share is marked": ("compose.py", "(in_situ > noise) & ~stands_out & (flow", "(in_situ > noise) & (~stands_out | (own_flow < flow)) & (flow", [NUMBERS]),
    "a rest of a tail is held against the whole noise": ("compose.py", "np.maximum(of_kept, own_noise)) & (tail > 0)", "np.maximum(of_kept, noise)) & (tail > 0)", [NUMBERS]),
    "the grain of the tail": ("acquire.py", "speckle_cv, with_loss, above=True)", 'speckle_cv, with_loss, stream="tail", above=True)', [SHARE]),
    "a dark line leaves the vessels above whole": ("acquire.py", "vessels_above[name].append(_dimmed(above.flow[name] * of_flow, left))", "vessels_above[name].append(above.flow[name] * of_flow)", [BY_HAND]),
    "the reflectance leaves the vessels above whole": ("acquire.py", "vessels_above[name].append(_dimmed(above.flow[name] * of_flow, left))", "vessels_above[name].append(_dimmed(above.flow[name], left))", [BY_HAND]),
    "one volume of two": ("acquire.py", "merged(of_volumes, preset.smooth_px), preset.removal_loss, unit", "merged(of_volumes[:1], preset.smooth_px), preset.removal_loss, unit", [BY_HAND]),
    "not smoothed": ("acquire.py", "merged(of_volumes, preset.smooth_px), preset.removal_loss, unit", "merged(of_volumes, 0.0), preset.removal_loss, unit", [BY_HAND]),
    "the unit V is left out": ("acquire.py", "merged(of_volumes, preset.smooth_px), preset.removal_loss, unit", "merged(of_volumes, preset.smooth_px), preset.removal_loss, 1.0", [SHARE]),
    "a loss with the tails off": ("acquire.py", "name for name in with_tail if preset.removal_loss > 0 and preset.slabs[name].removal", "name for name in below if preset.removal_loss > 0 and preset.slabs[name].removal", [NOTHING]),
    "a loss as weak as the tails": ("acquire.py", "merged(of_volumes, preset.smooth_px), preset.removal_loss, unit", "merged(of_volumes, preset.smooth_px), preset.removal_loss * min(acquisition.tails, 1.0), unit", [NOTHING]),
    "a loss where nothing is removed": ("acquire.py", "name for name in with_tail if preset.removal_loss > 0 and preset.slabs[name].removal", "name for name in with_tail if preset.removal_loss > 0", [NOTHING]),
    "no share in the record": ("acquire.py", '"lost_to_removal": {name: _in_32_bits(lost[name]) for name in names if name in lost},', '"lost_to_removal": {},', [BY_HAND]),
    "the cells above without their gaps and displacements": ("acquire.py", "above = project(scene, sampled, seed, volume, speckle_cv, with_loss, above=True)", "above = project(\n                scene, cells_at_a_scans(scene, width_um, volume), seed, volume, speckle_cv, with_loss, above=True\n            )", [SHARE]),
    "a label expects the whole vessel": ("labels.py", "            expected *= left\n", "            pass\n", [MEAN]),
    "the same, against the picture": ("labels.py", "            expected *= left\n", "            pass\n", [EXPECT]),
    "a label expects the whole noise": ("labels.py", "of_noise = of_noise * grid.at_a_scans(left)", "of_noise = of_noise * 1.0", [NOISE]),
    "the black of a scan loses as well": ("labels.py", "        np.maximum(level, of_noise, out=level)\n    return level", "        np.maximum(level, of_noise, out=level)\n    return level if left is None else level * grid.at_a_scans(left)", [NOISE]),
    "the clause of the removal reads the whole ridge": ("labels.py", "            expected *= left\n", "            expected *= left\n            removed = removed * left\n", [CLAUSE]),
    "a label expects a loss without a tail": ("labels.py", "if preset.removal_loss > 0 and np.any(weight > 0):", "if preset.removal_loss > 0:", [NOTHING]),
    "a label expects a loss with the tails off": ("labels.py", "removal = rule.removal and rule.top[0] != _INNER_SURFACE and acquisition.tails > 0", "removal = rule.removal and rule.top[0] != _INNER_SURFACE", [NOTHING]),
    "any number is taken": ("presets.py", '    "removal_loss": (0.0, 1.0),\n', "", [REFUSED]),
    "a default other than 0": ("presets.py", "    removal_loss: float = 0.0\n", "    removal_loss: float = 0.1\n", [TABLE]),
    "a README does not name the loss": ("dataset.py", "    if forms[\"removal_loss\"] > 0:\n        on.append(f\"`removal_loss` = {_shown(forms['removal_loss'])}\")\n", "", [README]),
    "a README does not say what the labels do with it": ("dataset.py", "    if with_a_loss:\n", "    if with_a_loss and False:\n", [README]),
}


def run(tests):
    began = time.time()
    env = {**os.environ, "PYTHONPATH": str(COPY / "src"), "TMPDIR": "/dev/shm/loss_h/tmp"}
    ran = subprocess.run(
        ["nice", "-n", "10", sys.executable, "-B", "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "--tb=line", "--basetemp=/dev/shm/loss_h/tmp/mutants", *tests],
        cwd=COPY, env=env, capture_output=True, text=True,
    )
    lines = [line for line in ran.stdout.splitlines() if line.startswith(("FAILED", "ERROR"))]
    last = ran.stdout.strip().splitlines()[-1] if ran.stdout.strip() else ran.stderr[-300:]
    return ran.returncode, (lines[0].split(" - ")[0] if lines else "") + " | " + last, time.time() - began


asked = sys.argv[1:] or list(MUTANTS)
shutil.rmtree(COPY, ignore_errors=True)
COPY.mkdir(parents=True)
for part in ("src", "tests", "docs"):
    shutil.copytree(TREE / part, COPY / part)
for part in ("setup.py", "pyproject.toml", "README.rst", "CHANGELOG.rst", "CLAUDE.md"):
    shutil.copy(TREE / part, COPY / part)
every = list(dict.fromkeys(test for name in asked for test in MUTANTS[name][3]))
code, said, seconds = run(every)
print(f"as it is: {'passes' if code == 0 else 'FAILS'} ({seconds:.0f} s) {said}", flush=True)
seen = 0
for name in asked:
    file, old, new, tests = MUTANTS[name]
    path = COPY / OCTA / file
    text = path.read_text(encoding="utf-8")
    if text.count(old) != 1:
        print(f"{name}: the rule stands {text.count(old)} times in {file}", flush=True)
        continue
    path.write_text(text.replace(old, new), encoding="utf-8")
    code, said, seconds = run(tests)
    path.write_text(text, encoding="utf-8")
    seen += code == 1
    print(f"{'seen' if code == 1 else 'NOT SEEN' if code == 0 else 'BROKEN'}: {name} ({seconds:.0f} s) {said}", flush=True)
print(f"{seen} of {len(asked)} are seen")
shutil.rmtree(COPY, ignore_errors=True)
