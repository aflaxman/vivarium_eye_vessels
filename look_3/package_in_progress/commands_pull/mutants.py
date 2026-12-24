"""mutants.py [NAME ...]: takes every new rule of the corners and of the whole lines out of a copy of the sources, one at a time, and says which test of the
tree fails then. A rule that can go without a test that fails is not held. The tests are run on the sources as they are first. The rules that a whole field
alone shows are in mutants_of_the_field.py.

    flock /dev/shm/pull_g/lock /opt/vev/bin/python -B mutants.py            (one process after the other, all under the lock of run.sh)
    --as-they-are leaves out the tests on the sources as they are
"""
import shutil
import subprocess
import sys
import time
from pathlib import Path

WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
BASE = Path("/dev/shm/pull_g/mutant")
COPY = BASE / "src"
R = "vivarium_eye_vessels/retina/"
C, L = R + "capillaries.py", R + "lines.py"
CORNERS, LINES, FIELD, PARAMS = "test_retina_capillaries_corners", "test_retina_lines", "test_retina_capillaries_side_trees", "test_retina_bed_params"
WHOLE = "strand or strands or tie or ties or lumens or own"
CLOSED = "closes_on_itself"
DOORS = "refuses or bounds or halo_holds"

# name: file, what stands there, what stands in its place, the test file, and which of its tests are run
MUTANTS = {
    # --- the corners
    "two branches at one node have no corner": (C, "np.flatnonzero(np.diff(begin) > 2)", "np.flatnonzero(np.diff(begin) == 3)", CORNERS, ""),
    "a thin branch pulls as far as a wide one": (C, "np.minimum(share / _PULLS_WHOLE, (1.0 - share) / (1.0 - _AN_ARM_FROM))", "(1.0 - share) / (1.0 - _AN_ARM_FROM)", CORNERS, ""),
    "an arm of a fork pulls whole": (C, "np.minimum(share / _PULLS_WHOLE, (1.0 - share) / (1.0 - _AN_ARM_FROM))", "share / _PULLS_WHOLE", CORNERS, ""),
    "a branch of any lumen is one": (C, "wide = np.flatnonzero(lumen >= _PULLS_FROM)", "wide = np.flatnonzero(lumen >= 0.0)", CORNERS, ""),
    "the share is of the wider of the two pieces": (C, "*branches, vessel, _ = pieces", "*branches, _, vessel = pieces", CORNERS, ""),
    "several branches of a foot pull as far as they add up to": (C, "        if size > most:\n", "        if False:\n", CORNERS, ""),
    "several branches of a foot are held to the whole pull": (C, "most, size = float(strength.max()), math.hypot(*by)", "most, size = pull, math.hypot(*by)", CORNERS, ""),
    "the direction of a branch is that of its first piece": (C, "            if long >= _PULLS_ALONG or len(on) != 2:\n", "            if True:\n", CORNERS, ""),
    "the direction of a branch is read through its forks": (C, "            if long >= _PULLS_ALONG or len(on) != 2:\n", "            if long >= _PULLS_ALONG or len(on) < 2:\n", CORNERS, ""),
    "nothing holds feet that lie near each other": (C, "        feet[:, 2:] *= np.minimum(1.0, _MOST_PULL / np.maximum(change, _MOST_PULL))[:, None]\n", "", CORNERS, ""),
    "feet are held by the ones within the reach alone": (C, "feet[:, :2], 2.0 * reach, return_sorted=True", "feet[:, :2], reach, return_sorted=True", CORNERS, ""),
    "a pull ends in a step": (C, "        share = np.maximum(1.0 - off / reach, 0.0)\n", "        share = np.ones(len(near))\n", CORNERS, ""),
    "a pull falls off by the square": (C, "        share = np.maximum(1.0 - off / reach, 0.0)\n", "        share = np.maximum(1.0 - off / reach, 0.0) ** 2\n", CORNERS, ""),
    "a branch pushes": (C, "        moved_x[near] += share * by_x\n        moved_y[near] += share * by_y\n", "        moved_x[near] -= share * by_x\n        moved_y[near] -= share * by_y\n", CORNERS, ""),
    "a foot acts on what the feet before it moved": (C, "        off = np.hypot(x[near] - foot_x, y[near] - foot_y)\n", "        off = np.hypot(moved_x[near] - foot_x, moved_y[near] - foot_y)\n", CORNERS, ""),
    "the feet stand in the order of the nodes": (C, "    feet = feet[np.lexsort(feet.T[::-1])]\n", "", CORNERS, ""),
    # --- the lines
    "a strand reads the first strands of its line alone": (L, "_SHARED_WITHIN, _LEAST_LONG = 3.0, 1e-6", "_SHARED_WITHIN, _LEAST_LONG = 1.0, 1e-6", LINES, WHOLE),
    "a strand reads its line without an end": (L, "_SHARED_WITHIN, _LEAST_LONG = 3.0, 1e-6", "_SHARED_WITHIN, _LEAST_LONG = 30.0, 1e-6", LINES, WHOLE),
    "a line goes on round any corner": (L, "_TURNS_LESS_THAN, _WAY_IS_READ = math.radians(40.0), 0.03", "_TURNS_LESS_THAN, _WAY_IS_READ = math.radians(80.0), 0.03", LINES, WHOLE),
    "the way of a strand is that of its first piece": (L, "_TURNS_LESS_THAN, _WAY_IS_READ = math.radians(40.0), 0.03", "_TURNS_LESS_THAN, _WAY_IS_READ = math.radians(40.0), 0.0", LINES, WHOLE),
    "a line goes on in the first strand that it may": (L, "    by = (j[pairs], i[pairs], (long[i] + long[j])[pairs], turn[pairs])\n", "    by = (j[pairs], i[pairs])\n", LINES, WHOLE),
    "of two strands alike the longer goes on": (L, "(long[i] + long[j])[pairs], turn[pairs])", "-(long[i] + long[j])[pairs], turn[pairs])", LINES, WHOLE),
    "a line does not go on in its own strand": (L, "    pairs = np.flatnonzero(turn < _TURNS_LESS_THAN)\n", "    pairs = np.flatnonzero((turn < _TURNS_LESS_THAN) & (long[i] != long[j]))\n", LINES, CLOSED),
    "a line goes on through a place": (L, "into = _straight_on(node, of, way, long[of], ~held[node] & (away > 0.0))", "into = _straight_on(node, of, way, long[of], away > 0.0)", LINES, WHOLE),
    "a strand of a closed line counts twice": (L, "        once = np.r_[True, (of[1:] != of[:-1]) | (other[1:] != other[:-1])]\n", "        once = np.ones(len(of), dtype=bool)\n", LINES, CLOSED),
    "a strand of a closed line counts by its longer way": (L, "        order = np.lexsort((away, other, of))\n", "        order = np.lexsort((-away, other, of))\n", LINES, CLOSED),
    "a shared number spreads less": (L, "        return total / np.sqrt(np.bincount(of, weight * weight, len(number)))\n", "        return total / np.bincount(of, weight, len(number))\n", LINES, WHOLE),
    "a strand counts whatever its length is": (L, "        weight = long[other] * np.exp(-away / along)\n", "        weight = np.exp(-away / along)\n", LINES, WHOLE),
    "a strand counts however far it is": (L, "        weight = long[other] * np.exp(-away / along)\n", "        weight = long[other]\n", LINES, WHOLE),
    "a strand that stands on a line at one end is a tie": (L, "return self.on_a_line[0::2] & self.on_a_line[1::2]", "return self.on_a_line[0::2] | self.on_a_line[1::2]", LINES, WHOLE),
    "a strand is a tie wherever it does not go on": (L, "        on_a_line[end] = ~goes_on & passed[node]\n", "        on_a_line[end] = ~goes_on\n", LINES, WHOLE),
    "a tie is as wide as a line": (L, "    own = own * np.where(ties[strand], rule.lumen_tie, 1.0)\n", "", LINES, WHOLE),
    "a tie is held as a line is": (L, "    own = np.clip(np.exp(rule.lumen_sd * number[strand]), *rule.lumen_held)\n    own = own * np.where(ties[strand], rule.lumen_tie, 1.0)\n", "    own = np.exp(rule.lumen_sd * number[strand]) * np.where(ties[strand], rule.lumen_tie, 1.0)\n    own = np.clip(own, *rule.lumen_held)\n", LINES, WHOLE),
    "with 0 the strands of a line share their numbers": (L, "        if along <= 0.0 or not len(number):\n            return number\n", "        along = along or 0.05\n        if not len(number):\n            return number\n", LINES, WHOLE),
    "a tie may be of any lumen": (L, "_WIDEST_TIE = 5.0", "_WIDEST_TIE = 500.0", LINES, "refuse"),
    "lumens may be shared over any length": (L, '_REACHES = ("join_mm", "rung_mm", "tip_mm", "lumen_along")', '_REACHES = ("join_mm", "rung_mm", "tip_mm")', LINES, "refuse"),
    # --- what a field refuses
    "one branch may move places past each other": (C, '0.0 <= _UM * p["side_tree_pull_um"] <= _MOST_PULL * pulled', '0.0 <= p["side_tree_pull_um"]', FIELD, DOORS),
    "a pull may be felt at any distance": (C, "            0.0 < pulled <= _FARTHEST_PULLED,\n", "            0.0 < pulled,\n", FIELD, DOORS),
    "a halo need not hold what a corner reads": (C, '    if p["halo"] < of_corners:\n', "    if False:\n", FIELD, DOORS),
    "a halo need not hold what the lumen of a line reads": (C, '    if p["halo"] < along:\n', "    if False:\n", FIELD, DOORS),
    "a halo holds the reach of one pull alone": (C, '    return 3.0 * p["side_tree_pull_mm"] + _PULLS_ALONG + piece\n', '    return p["side_tree_pull_mm"]\n', FIELD, DOORS),
    "a halo holds what the superficial lines read alone": (C, "along = max(_line_rule(p, bed).shared_within for bed in _GROWN_BEDS)", "along = min(_line_rule(p, bed).shared_within for bed in _GROWN_BEDS[:1]) + 0.0 * max(_line_rule(p, bed).shared_within for bed in _GROWN_BEDS)", FIELD, DOORS),
    # --- the blood
    "the pressure along a segment goes by the places with corners": (C, "        held[at] = getattr(drawn, name)[points[at]]\n", "        held[at] = held[at]\n", FIELD, "with_its_blood"),
    # --- the parameters
    "the deeper beds share their lumens as the superficial one": (R + "bed_params.py", "    deep_line_lumen_along=0.0,\n", "", PARAMS, ""),
    "the ties of the deeper beds are those of the superficial one": (R + "bed_params.py", "    deep_line_lumen_tie=1.0,\n", "", PARAMS, ""),
}


def without(name):
    file, old, new, tests, which = MUTANTS[name]
    path = COPY / file
    text = (WT / "src" / file).read_text(encoding="utf-8")
    assert text.count(old) == 1, (name, text.count(old))
    path.write_text(text.replace(old, new), encoding="utf-8")
    begin = time.time()
    run = tested(tests, which)
    path.write_text(text, encoding="utf-8")
    failed = those_that_failed(run)
    print(f"{'held' if failed else 'NOT HELD'}: {name}: {failed or run.stdout.strip().splitlines()[-1:] or run.stderr[-200:]} ({time.time() - begin:.0f} s)", flush=True)


def those_that_failed(run):
    return [line.split("::", 1)[1].split(" ")[0][:110] if "::" in line else line[:110] for line in run.stdout.splitlines() if line.startswith(("FAILED", "ERROR"))]


def tested(tests, which):
    command = ["nice", "-n", "10", "/opt/vev/bin/python", "-B", "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", f"--basetemp={BASE}/tmp/pt", f"tests/{tests}.py"]
    if which:
        command += ["-k", which]
    (BASE / "tmp").mkdir(exist_ok=True)
    env = {"PYTHONPATH": str(COPY), "PATH": "/usr/bin:/bin", "TMPDIR": str(BASE / "tmp"), "HOME": "/root"}
    return subprocess.run(command, cwd=WT, capture_output=True, text=True, env=env)


if __name__ == "__main__":
    words = [word for word in sys.argv[1:] if not word.startswith("--")]
    if BASE.exists():
        shutil.rmtree(BASE)
    shutil.copytree(WT / "src", COPY, ignore=shutil.ignore_patterns("__pycache__"))
    names = [name for name in MUTANTS if not words or any(word in name for word in words)]
    for tests, which in dict.fromkeys(MUTANTS[name][3:] for name in names) if "--as-they-are" not in sys.argv else ():
        run = tested(tests, which)
        failed = those_that_failed(run)
        print(f"as it is, {tests} -k '{which}': {'FAILS ' + str(failed) if failed else run.stdout.strip().splitlines()[-1]}", flush=True)
        if failed:
            raise SystemExit("a test that fails on the sources as they are holds nothing")
    for name in names:
        try:
            without(name)
        except AssertionError as error:
            print("NOT TRIED", name, error, flush=True)
    shutil.rmtree(BASE)
