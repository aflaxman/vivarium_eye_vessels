"""mutants.py [NAME ...]: takes every new rule of the crowns, of the deeper beds in lines and of the turn out of a copy of the
sources, one at a time, and says which test of the tree fails then. A rule that can go without a test that fails is not held.

    /opt/vev/bin/python -B mutants.py            (one process after the other, under the lock of run.sh)
"""
import shutil
import subprocess
import sys
import time
from pathlib import Path

WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/joined")
BASE = Path("/dev/shm/deep_d/mutant")
COPY = BASE / "src"
R = "vivarium_eye_vessels/retina/"
CROWNS, LINES, PLACES, FIELDS, TABLE, FIELD = (
    "test_retina_crowns", "test_retina_lines", "test_retina_places", "test_retina_fields", "test_retina_drawn_table", "test_retina_capillaries_side_trees",
)
NOT_THE_PIN = "not held_as_they_are and not pinned and not process_of_its_own"
# the tests of a field that build the little field or none, without the four that take a minute each
QUICK = "not pinned and not another_process and not wider_halo and not same_tissue"

# name: file, what stands there, what stands in its place, the test file, and which of its tests are run
MUTANTS = {
    # --- crowns.py
    "a branch crosses another within its free stretch": (R + "crowns.py", "            room[free & _crosses(np.array(at), to, *pieces)] = -1.0\n", "            pass\n", CROWNS, NOT_THE_PIN),
    "a crown does not know the other feet": (R + "crowns.py", "own > self.rule.longest or nearest < own + self.rule.clear", "own > self.rule.longest", CROWNS, NOT_THE_PIN),
    "a branch goes farther from its foot than longest": (R + "crowns.py", "own > self.rule.longest or nearest < own + self.rule.clear", "nearest < own + self.rule.clear", CROWNS, NOT_THE_PIN),
    "a trunk has no free stretch (F1)": (R + "crowns.py", "        trunk = crown.lay(_Planned(_named(name, _TRUNK), 0, first, length))\n", "        trunk = []\n", CROWNS, NOT_THE_PIN),
    "the arms run by their numbers": (R + "crowns.py", "    planned.sort(key=lambda arm: -arm.length)\n", "", CROWNS, NOT_THE_PIN),
    "what is left of an arm does not fork": (R + "crowns.py", "        if order == 1:\n            waiting.append((_named(name, _GOES_ON)", "        if False:\n            waiting.append((_named(name, _GOES_ON)", CROWNS, NOT_THE_PIN),
    "fork_again counts for the second fork alone (F8)": (R + "crowns.py", "if order > 1 and _uniform(name, _FORKS)", "if order == 2 and _uniform(name, _FORKS)", CROWNS, NOT_THE_PIN),
    "a branch is not turned away from its foot": (R + "crowns.py", " + rule.outward * off", "", CROWNS, NOT_THE_PIN),
    "a branch does not bend": (R + "crowns.py", "angle += bend + ", "angle += ", CROWNS, NOT_THE_PIN),
    "a stray does not go on into the next": (R + "crowns.py", "turn = _STRAY_KEPT * turn + stray", "turn = stray", CROWNS, NOT_THE_PIN),
    "a piece is as wide whatever hangs on it": (R + "crowns.py", "share = np.minimum(1.0, beyond / rule.more_mm) ** rule.more_power", "share = np.zeros(count)", CROWNS, NOT_THE_PIN),
    "a trunk has no lumen of its own": (R + "crowns.py", "        out[trunk] = np.maximum(out[trunk], wide)\n", "", CROWNS, NOT_THE_PIN),
    "the ground is read at the corner of a cell": (R + "crowns.py", "at = STEP * (np.arange(count) + 0.5)", "at = STEP * np.arange(count)", CROWNS, NOT_THE_PIN),
    "arms on one side lie about the trunk": (R + "crowns.py", "middle = first + (math.pi if has_trunk and one_sided else 0.0)", "middle = first", CROWNS, NOT_THE_PIN),
    "a branch ends where it would be nearer than clear": (R + "crowns.py", "room[way] < _LEAST_CLEAR * rule.clear", "room[way] < rule.clear", CROWNS, NOT_THE_PIN),
    "a fork may lie behind the last node (F14)": (R + "crowns.py", "at = min(int(len(nodes) * _uniform(name, _FORK_AT, rule.fork)), len(nodes) - 1)", "at = int(len(nodes) * _uniform(name, _FORK_AT, rule.fork))", CROWNS, NOT_THE_PIN),
    "a free stretch with which nothing grows is taken (F14)": (R + "crowns.py", "    if beyond <= _LEAST_CLEAR * as_float(rule.clear):\n", "    if False:\n", CROWNS, NOT_THE_PIN),
    "a strong crown has no more arms": (R + "crowns.py", "round(asked * min(_MOST_ARMS_OF_THE_STRONG, math.sqrt(strong)))", "asked", CROWNS, NOT_THE_PIN),
    # --- lines.py
    "a new way crosses one that was laid before it": (R + "lines.py", "                if new.crossed_by(one, other):\n                    continue\n", "", LINES, NOT_THE_PIN),
    "a way is found by the cell of its beginning alone": (R + "lines.py", "        return [(i, j) for i in range(i0, i1 + 1) for j in range(j0, j1 + 1)]\n", "        return [(i0, j0)]\n", LINES, NOT_THE_PIN),
    "no end rises": (R + "lines.py", "np.flatnonzero(in_the_open & ~below) if rise else", "np.zeros(0, np.int64) if rise else", LINES, NOT_THE_PIN),
    "an end above a bed rises as well": (R + "lines.py", "np.flatnonzero(in_the_open & ~below) if rise else", "np.flatnonzero(in_the_open) if rise else", LINES, NOT_THE_PIN),
    "dive_every 0 is asked all the same": (R + "lines.py", "    if rule.dive_every > 0.0:\n        inside", "    if True:\n        inside", LINES, NOT_THE_PIN),
    # --- places.py
    "a foot does not ask where a line may stand (F6)": (R + "places.py", "return exists if in_lines is None else exists & in_lines(x, y)", "return exists", PLACES, ""),
    "a venule in lines asks for its beginning (F6)": (R + "places.py", "    has_one = foot_in_the_bed\n    if in_lines is None:\n", "    if True:\n", PLACES, ""),
    "a collecting venule in lines has a run": (R + "places.py", "        if in_lines is None:\n            places, swirl", "        if True:\n            places, swirl", PLACES, ""),
    # --- fields.py
    "the intermediate bed leaves its thickness (F3)": (R + "fields.py", "return np.clip(depth, highest, lowest).reshape(shape)", "return depth.reshape(shape)", FIELDS, ""),
    "it goes up and down on the foveal slope (F3)": (R + "fields.py", "+ apart * off", "+ off", FIELDS, ""),
    # --- wiring.py
    "vessels are turned towards the horizontal": (R + "wiring.py", "angle = angle + self.away *", "angle = angle - self.away *", TABLE, "turn"),
    "the turn does not fade": (R + "wiring.py", "(1.0 - t * t * (3.0 - 2.0 * t)) * np.sin(2.0 * angle)", "np.sin(2.0 * angle)", TABLE, "turn"),
    "a turn that folds the eye is taken": (R + "wiring.py", "0.0 <= p[\"side_tree_away\"] < _TURN_FOLDS", "0.0 <= p[\"side_tree_away\"]", TABLE, ""),
    # --- capillaries.py
    "of two nodes at one distance the tree chooses (F13)": (R + "capillaries.py", "    for place in found[alike].tolist():\n", "    for place in []:\n", FIELD, "one_distance"),
    "a crown may stand anywhere (F5)": (R + "capillaries.py", "        _where_lines_of_the_deep_bed_stand(build, _CROWNS_FROM_THE_EDGE),\n", "        lambda x, y: np.ones(np.shape(x), dtype=bool),\n", FIELD, QUICK),
    "the lines of the deep bed begin at its edge": (R + "capillaries.py", "        return outside(x, y) - begins\n", "        return outside(x, y)\n", FIELD, QUICK),
    "a crown belongs to no pathway (F11)": (R + "capillaries.py", "            \"pathway\": pathway_of[grown.foot[hangs]],\n", "            \"pathway\": np.full(len(hangs), -1),\n", FIELD, QUICK),
    "the deep bed has one lumen": (R + "capillaries.py", "        lambda x, y: np.exp(p[\"deep_patch_sd\"] * patch(x, y)),\n", "        None,\n", FIELD, QUICK),
    "the intermediate bed lies level": (R + "capillaries.py", "off = _UM * p[\"middle_level_um\"] * level(x, y)", "off = 0.0 * level(x, y)", FIELD, QUICK),
    "an arrival has no direction": (R + "capillaries.py", "    along[: len(dives)] = dives[[\"hx\", \"hy\"]].to_numpy(dtype=float)\n", "", FIELD, QUICK),
    "from a place that no line meets nothing goes on (F2)": (R + "capillaries.py", "        tip=np.ones(count, dtype=bool),\n", "        tip=np.arange(count) < len(dives),\n", FIELD, QUICK),
    "a hub does not feed and a venous place does not drain": (R + "capillaries.py", "kind_of = build.params, np.array([0, VEIN, ARTERY])", "kind_of = build.params, np.array([0, 0, 0])", FIELD, QUICK),
    "a deeper bed takes the numbers of the superficial one": (R + "capillaries.py", "    return _of_parameters(lines.Rule, _OF_THE_LINES[bed], p)", "    return _of_parameters(lines.Rule, _OF_THE_LINES[_SUPERFICIAL], p)", FIELD, QUICK),
    "a halo too small for the crowns is taken (F9)": (R + "capillaries.py", None, None, FIELD, "refuses"),
}


def without(name):
    file, old, new, tests, which = MUTANTS[name]
    path = COPY / file
    text = (WT / "src" / file).read_text(encoding="utf-8")
    if old is None:
        old = "_reach_of_the_crowns(_crown_rule(p))"
        at = text.index(old)
        new = "0.0"
        assert text.count(old) >= 1, (name, text.count(old))
        changed = text.replace(old, new)
    else:
        assert text.count(old) == 1, (name, text.count(old))
        changed = text.replace(old, new)
    path.write_text(changed, encoding="utf-8")
    begin = time.time()
    command = ["flock", "/dev/shm/deep_d/lock", "nice", "-n", "10", "/opt/vev/bin/python", "-B", "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", f"--basetemp={BASE}/tmp/pt", f"tests/{tests}.py"]
    if which:
        command += ["-k", which]
    (BASE / "tmp").mkdir(exist_ok=True)
    env = {"PYTHONPATH": str(COPY), "PATH": "/usr/bin:/bin", "TMPDIR": str(BASE / "tmp"), "HOME": "/root"}
    run = subprocess.run(command, cwd=WT, capture_output=True, text=True, env=env)
    path.write_text(text, encoding="utf-8")
    failed = [line.split("::", 1)[1].split(" ")[0][:110] for line in run.stdout.splitlines() if line.startswith(("FAILED", "ERROR"))]
    print(f"{'held' if failed else 'NOT HELD'}: {name}: {failed or run.stdout.strip().splitlines()[-1:] or run.stderr[-200:]} ({time.time() - begin:.0f} s)", flush=True)


if __name__ == "__main__":
    if BASE.exists():
        shutil.rmtree(BASE)
    shutil.copytree(WT / "src", COPY, ignore=shutil.ignore_patterns("__pycache__"))
    for name in sys.argv[1:] or MUTANTS:
        try:
            without(name)
        except AssertionError as error:
            print("NOT TRIED", name, error, flush=True)
    shutil.rmtree(BASE)
