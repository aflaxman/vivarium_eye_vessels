"""mutants.py [NAME ...]: takes every new rule of the eddies, of the bends, of the calm at the edge and of the border of the camera out of a copy of the
sources, one at a time, and says which test of the tree fails then. A rule that can go without a test that fails is not held. The tests are run on the
sources as they are first: one that fails then holds nothing.

    /opt/vev/bin/python -B mutants.py            (one process after the other, under the lock of run.sh; about ten minutes)
"""
import shutil
import subprocess
import sys
import time
from pathlib import Path

WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
BASE = Path("/dev/shm/larger_f/mutant")
COPY = BASE / "src"
R, O = "vivarium_eye_vessels/retina/", "vivarium_eye_vessels/octa/"
TABLE, TREES, LINES, FIELD, PRESETS, SURFACES, COMPOSE = (
    "test_retina_drawn_table", "test_retina_side_trees", "test_retina_lines", "test_retina_capillaries_side_trees", "test_octa_presets", "test_octa_surfaces", "test_octa_compose",
)
EDDIES = "eddies or eddy or meander or turn or nerve_head or refused"
BENDS = "bend or refuse"

# name: file, what stands there, what stands in its place, the test file, and which of its tests are run
MUTANTS = {
    # --- wiring.py
    "the turn and the width of an eddy follow from its place": (R + "wiring.py", "_EDDY_TURNS, _EDDY_IS_WIDE = 3, 4\n", "_EDDY_TURNS, _EDDY_IS_WIDE = 1, 2\n", TABLE, EDDIES),
    "an eddy is as wide beside the zone as elsewhere": (R + "wiring.py", "        wide = np.minimum(wide, room / _EDDY_FROM_WHAT_STAYS)\n", "", TABLE, EDDIES),
    "the zone is asked of eddies near the fovea alone": (R + "wiring.py", "self._room(at[:, 0], at[:, 1], math.inf)", "self._room(at[:, 0], at[:, 1], self.fade)", TABLE, EDDIES),
    "an eddy may be as narrow as nothing": (R + "wiring.py", "& (wide > _EDDY_LEAST)", "& (wide > 0.0)", TABLE, EDDIES),
    "eddies lie beyond their reach": (R + "wiring.py", "there = (np.hypot(at[:, 0], at[:, 1]) <= within) & (wide > _EDDY_LEAST)", "there = wide > _EDDY_LEAST", TABLE, EDDIES),
    "a turn does not fall off": (R + "wiring.py", "            by = turn * np.exp(-off[near])\n", "            by = np.full(len(near), turn)\n", TABLE, EDDIES),
    "a turn falls off twice as fast": (R + "wiring.py", "            by = turn * np.exp(-off[near])\n", "            by = turn * np.exp(-2.0 * off[near])\n", TABLE, EDDIES),
    "an eddy turns to the other side": (R + "wiring.py", "            along, across = np.cos(by), np.sin(by)\n", "            along, across = np.cos(by), -np.sin(by)\n", TABLE, EDDIES),
    "the last eddy acts first": (R + "wiring.py", "in self.eddies.tolist():", "in self.eddies.tolist()[::-1]:", TABLE, EDDIES),
    "the change is asked where the eddies did not bring a place": (R + "wiring.py", "        by themselves.\"\"\"\n        x, y = self.eddied(x, y)\n", "        by themselves.\"\"\"\n        x, y = self.turned(x, y)\n", TABLE, EDDIES),
    "the record does not count the eddies": (R + "wiring.py", "            \"eddies\": len(meander.eddies),\n", "            \"eddies\": 0,\n", TABLE, "what_its_text_says"),
    "a table without a nerve head is taken with eddies alone": (R + "wiring.py", "    if (um or eddy) and not known:\n", "    if um and not known:\n", TABLE, "nerve_head or refused or meander"),
    "eddies that shear the tissue apart are taken": (R + "wiring.py", "    if not shear <= _SHEARED_APART:\n", "    if False:\n", TABLE, "refused"),
    "a lattice of any fineness is taken": (R + "wiring.py", "            every > 0.0 and within <= _MOST_SPACINGS * every,\n", "            every > 0.0,\n", TABLE, "refused"),
    "eddies of any width are taken": (R + "wiring.py", "            p[\"side_tree_eddy_mm\"] >= _EDDY_LEAST,\n", "            True,\n", TABLE, "refused"),
    "eddies beyond the retina are taken": (R + "wiring.py", "            0.0 <= within <= _FARTHEST_EDDY,\n", "            True,\n", TABLE, "refused"),
    "any turn of an eddy is taken": (R + "wiring.py", "            0.0 <= p[\"side_tree_eddy\"] <= _GREATEST_EDDY,\n", "            True,\n", TABLE, "refused"),
    # --- side_trees.py
    "a branch leaves on the inner side of a bend": (R + "side_trees.py", "    return -side * turn - _OFF_ITS_PLACE * abs(off)\n", "    return side * turn - _OFF_ITS_PLACE * abs(off)\n", TREES, BENDS),
    "a place far off costs nothing": (R + "side_trees.py", "    return -side * turn - _OFF_ITS_PLACE * abs(off)\n", "    return -side * turn\n", TREES, BENDS),
    "small branches leave a drawn vessel at their places": (R + "side_trees.py", "                    node = paths.at_a_bend(live, way[live], side, r.bend_within)\n", "                    node = paths.node_at(live, way[live])\n", TREES, BENDS),
    "branches of the filling leave a drawn vessel at their places": (R + "side_trees.py", "            node = paths.at_a_bend(path, way, side, r.bend_within)\n", "            node = paths.node_at(path, way)\n", TREES, BENDS),
    "branches of the filling leave another at their places": (R + "side_trees.py", "            step = self._at_a_bend(nodes, begin[of], steps[of], step, side)\n", "", TREES, BENDS),
    "a branch of the filling looks at the first steps of its host": (R + "side_trees.py", "np.clip(step + int(off), _FIRST_STEP_WITH_A_PORT, steps - 1)", "np.clip(step + int(off), 0, steps - 1)", TREES, BENDS),
    "a branch looks for a bend any number of steps away": (R + "side_trees.py", None, None, TREES, "refuse"),
    # --- lines.py
    "the lines stray at the edge as elsewhere": (R + "lines.py", "        strays = 1.0 - rule.edge_calm * np.exp(-(beyond**2))\n", "        strays = np.ones(fine.shape)\n", LINES, "stray"),
    "the short straying is whole at the edge": (R + "lines.py", "    return angle + strays * math.radians(rule.wiggle_deg)", "    return angle + math.radians(rule.wiggle_deg)", LINES, "stray"),
    "the calm ends inside the edge": (R + "lines.py", "        beyond = np.maximum(edge.outside, 0.0) / rule.edge_calm_mm\n", "        beyond = edge.outside / rule.edge_calm_mm\n", LINES, "stray"),
    # --- bed_params.py
    "the deeper beds take the calm of the superficial one": (R + "bed_params.py", "    deep_line_edge_calm=0.0,\n", "", FIELD, "calm_of_the_superficial_one"),
    # --- the camera
    "the outer noise zone begins at the end of the superficial slab": (O + "presets.py", '    "noise.1.top": ("ZEISS_IPL", -15.0),\n', '    "noise.1.top": ("IPL_INL", -18.0),\n', PRESETS, "zone or cut or matched or kinds"),
    "the same, by the surfaces": (O + "presets.py", '    "noise.1.top": ("ZEISS_IPL", -15.0),\n', '    "noise.1.top": ("IPL_INL", -18.0),\n', SURFACES, "zone"),
}


def without(name):
    file, old, new, tests, which = MUTANTS[name]
    path = COPY / file
    text = (WT / "src" / file).read_text(encoding="utf-8")
    if old is None:  # the name of the length in the table of the lengths of branches
        begin = text.index("_LENGTHS_OF_BRANCHES")
        old, end = '"bend_within"', text.index(")", begin)
        part = text[begin:end]
        assert part.count(old) == 1, (name, part.count(old))
        changed = text[:begin] + part.replace(f"{old}, ", "").replace(f", {old}", "").replace(f"{old},", "") + text[end:]
        assert changed != text, name
    else:
        assert text.count(old) == 1, (name, text.count(old))
        changed = text.replace(old, new)
    path.write_text(changed, encoding="utf-8")
    begin = time.time()
    run = tested(tests, which)
    path.write_text(text, encoding="utf-8")
    failed = those_that_failed(run)
    print(f"{'held' if failed else 'NOT HELD'}: {name}: {failed or run.stdout.strip().splitlines()[-1:] or run.stderr[-200:]} ({time.time() - begin:.0f} s)", flush=True)


def those_that_failed(run):
    return [line.split("::", 1)[1].split(" ")[0][:110] for line in run.stdout.splitlines() if line.startswith(("FAILED", "ERROR"))]


def tested(tests, which):
    command = ["flock", "/dev/shm/larger_f/lock", "nice", "-n", "10", "/opt/vev/bin/python", "-B", "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", f"--basetemp={BASE}/tmp/pt", f"tests/{tests}.py"]
    if which:
        command += ["-k", which]
    (BASE / "tmp").mkdir(exist_ok=True)
    env = {"PYTHONPATH": str(COPY), "PATH": "/usr/bin:/bin", "TMPDIR": str(BASE / "tmp"), "HOME": "/root"}
    return subprocess.run(command, cwd=WT, capture_output=True, text=True, env=env)


if __name__ == "__main__":
    if BASE.exists():
        shutil.rmtree(BASE)
    shutil.copytree(WT / "src", COPY, ignore=shutil.ignore_patterns("__pycache__"))
    names = sys.argv[1:] or list(MUTANTS)
    for tests, which in dict.fromkeys(MUTANTS[name][3:] for name in names):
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
