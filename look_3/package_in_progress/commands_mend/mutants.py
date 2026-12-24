"""mutants.py [NAME ...]: takes one mend after the other out of a copy of the tree (/dev/shm/mend_i/mut, made anew) and runs the tests that are to notice it. A mend that no test misses is said."""

import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
MUT = Path("/dev/shm/mend_i/mut")
RETINA, OCTA = "src/vivarium_eye_vessels/retina/", "src/vivarium_eye_vessels/octa/"
FIELDS = "tests/test_retina_capillaries_side_trees.py"
MENDS = {
    "a deeper bed ends": (
        RETINA + "capillaries.py",
        "        return off_the_disc(x, y) & ~ended(label, x, y)\n",
        "        return off_the_disc(x, y)\n",
        [FIELDS, "-k", "thins_out or far_from or whole_where"],
    ),
    "a deeper bed thins out": (
        RETINA + "capillaries.py",
        "        thins=_beyond_the_slope(build),\n",
        "        thins=None,\n",
        [FIELDS, "-k", "thins_out or intermediate_bed_is_laid"],
    ),
    "the lines that lie too close are left out": (
        RETINA + "lines.py",
        "    goes |= chance < np.bincount(strand, weights=too_close, minlength=strands) / pieces\n",
        "",
        ["tests/test_retina_lines.py", "-k", "thins_out"],
    ),
    "the feet outside the box": (
        RETINA + "capillaries.py",
        "    grown = about(pathway_of, of_box, others)\n",
        "    grown = about(pathway_of, of_box, others[:0])\n",
        [FIELDS, "-k", "two_fields_far or deep_bed_is_laid or crowns_that_the_eye"],
    ),
    "the crowns outside the box": (
        RETINA + "capillaries.py",
        "    read = fields.in_box(build.saved, *others.T, reads)\n",
        "    read = np.zeros(len(others), dtype=bool)\n",
        [FIELDS, "-k", "deep_bed_is_laid or crowns_that_the_eye"],
    ),
    "a step that begins in the free stretch": (
        RETINA + "crowns.py",
        "            room[(begins_free | free) & _crosses(np.array(at), to, *pieces)] = -1.0\n",
        "            room[free & _crosses(np.array(at), to, *pieces)] = -1.0\n",
        ["tests/test_retina_crowns.py", "-k", "crosses"],
    ),
    "a branch does not cross itself": (
        RETINA + "crowns.py",
        "        room[_crosses(np.array(at), to, *own)] = -1.0\n",
        "",
        ["tests/test_retina_crowns.py", "-k", "crosses"],
    ),
    "a bed without a node": (
        RETINA + "capillaries.py",
        "    place_node = np.full(len(bed.place_node), -1, dtype=np.int64)\n    place_node[reached] = node[bed.place_node[reached]]\n",
        "    place_node = np.where(bed.place_node >= 0, node[np.maximum(bed.place_node, 0)], -1)\n",
        [FIELDS, "-k", "no_line_stands"],
    ),
    "the shear of the turn": (
        RETINA + "wiring.py",
        "    if not math.hypot(turn, shear) <= _SHEARED_APART:\n",
        "    if False:\n",
        ["tests/test_retina_drawn_table.py", "-k", "shear or no_vessels_are_drawn"],
    ),
    "the segments under the trees": (
        RETINA + "capillaries.py",
        '    under = _segments_under_the_trees(build) if build.params["side_trees"] else None\n',
        "    under = None\n",
        [FIELDS, "-k", "segment_on_which"],
    ),
    "a slab thinner than a cell": (
        OCTA + "labels.py",
        " & (first < end)",
        "",
        ["tests/test_octa_labels.py", "-k", "no_depth_cell"],
    ),
    "the bounds in force": (
        OCTA + "dataset.py",
        "        does_not_hold = cut_otherwise if line in NOT_CLAIMED_OF_ITS_CUT else ()\n",
        "        does_not_hold = ()\n",
        ["tests/test_octa_dataset.py", "-k", "line_on_the_cut"],
    ),
    "the corners in a README": (
        OCTA + "dataset.py",
        """ and turn a corner where a branch leaves them (which "\n    "moves them by up to `corners.farthest_mm` of the entry `side_trees` more, mm), keeps "\n""",
        """, keeps "\n""",
        ["tests/test_octa_dataset.py", "-k", "lie_about_the_landmarks"],
    ),
}
names = sys.argv[1:] or list(MENDS)
if MUT.exists():
    shutil.rmtree(MUT)
MUT.mkdir()
for part in ("src", "tests", "docs"):
    shutil.copytree(WT / part, MUT / part, ignore=shutil.ignore_patterns("__pycache__"))
for file in WT.iterdir():
    if file.is_file():
        shutil.copy(file, MUT / file.name)
missed = []
for name in names:
    file, old, new, tests = MENDS[name]
    text = (MUT / file).read_text(encoding="utf-8")
    if text.count(old) != 1:
        print(f"{name}: the place stands {text.count(old)} times in {file}", flush=True)
        missed.append(name)
        continue
    (MUT / file).write_text(text.replace(old, new), encoding="utf-8")
    begin = time.time()
    of = subprocess.run(
        ["/opt/vev/bin/python", "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--basetemp=/dev/shm/mend_i/tmp/mut_{os.getpid()}", *tests],
        cwd=MUT, env={**os.environ, "PYTHONPATH": str(MUT / "src")}, capture_output=True, text=True,
    )
    (MUT / file).write_text(text, encoding="utf-8")
    failed = sorted({line.split("::")[1].split(" ")[0] for line in of.stdout.splitlines() if line.startswith("FAILED")})
    print(f"{time.strftime('%H:%M:%S', time.gmtime())} {name}: {of.stdout.strip().splitlines()[-1]} ({time.time() - begin:.0f} s); noticed by {', '.join(failed) or 'NO TEST'}", flush=True)
    if not failed:
        missed.append(name)
        print(of.stdout[-1500:], flush=True)
print("missed by every test:", missed or "none")
