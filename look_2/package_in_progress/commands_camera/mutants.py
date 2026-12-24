"""Rules taken out one at a time, in a copy of the work tree on /dev/shm, and the tests that have to fail for each:  mutants.py [NUMBER ...]"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/camera")
COPY = Path("/dev/shm/camera_e/mutant")
O = "src/vivarium_eye_vessels/octa/"
MUTANTS = [
    ("the bottom of a slab may lie above its top", O + "surfaces.py", "    return top, np.maximum(bottom, top)\n", "    return top, bottom\n",
     "tests/test_octa_surfaces.py", "leave_the_tissue_between"),
    ("a slab with a border of its own ends at the published rule", O + "surfaces.py", "    bottom = surfaces.boundary(lower, x_mm, y_mm) + lower_offset\n",
     "    bottom = surfaces.boundary('ZEISS_IPL' if lower == 'IPL_INL' else lower, x_mm, y_mm) + lower_offset\n",
     "tests/test_octa_surfaces.py", "leave_the_tissue_between"),
    ("a slab has every cell above its bottom", O + "scene.py", "    first = np.zeros(top.shape, dtype=np.intp) if from_ilm else np.searchsorted(centres, top)\n",
     "    first = np.zeros(top.shape, dtype=np.intp)\n", "tests/test_octa_scene.py", "tissue_between_two_slabs or without_inner_layers"),
    ("a slab from the inner surface leaves out what rises above it", O + "scene.py", "    first = np.zeros(top.shape, dtype=np.intp) if from_ilm else np.searchsorted(centres, top)\n",
     "    first = np.searchsorted(centres, top)\n", "tests/test_octa_scene.py", "without_inner_layers"),
    ("two surfaces without an order: the slab never holds the zone", O + "compose.py", "            return order.index(surface) < order.index(other_surface)\n    return None\n",
     "            return order.index(surface) < order.index(other_surface)\n    return False\n", "tests/test_octa_compose.py", "by_the_rule or no_thickness"),
    ("two surfaces without an order: the slab always holds the zone", O + "compose.py", "            return order.index(surface) < order.index(other_surface)\n    return None\n",
     "            return order.index(surface) < order.index(other_surface)\n    return True\n", "tests/test_octa_compose.py", "by_the_rule or no_thickness"),
    ("the scale of a zone grows with the whole zone", O + "compose.py", "        scale = rule.scale * (1.0 + rule.scale_per_um * held[drawn])\n",
     "        scale = rule.scale * (1.0 + rule.scale_per_um * thickness[drawn])\n", "tests/test_octa_compose.py", "by_the_rule or grows"),
    ("the tail of a slab is of the superficial slab alone", O + "acquire.py", "            taken[name] = int(k) < slab.first if above else slab.holds(int(k))\n",
     "            taken[name] = (int(k) < slab.first) & scene.slabs['superficial'].holds(int(k)) if above else slab.holds(int(k))\n",
     "tests/test_octa_acquire.py", "is_in_neither_picture"),
    ("a deep slab begins where the superficial one ends, in the pictures", O + "acquire.py", "            taken[name] = int(k) < slab.first if above else slab.holds(int(k))\n",
     "            begins = scene.slabs['superficial'].end if name == 'deep' else slab.first\n"
     "            taken[name] = int(k) < begins if above else (begins <= int(k)) & (int(k) < slab.end)\n",
     "tests/test_octa_acquire.py", "is_in_neither_picture"),
    ("without inner layers the superficial slab goes as deep as the deep one begins", O + "scene.py", "    end = np.searchsorted(centres, bottom)\n",
     "    end = np.searchsorted(centres, np.where(bottom == top, top + 60.0, bottom))\n", "tests/test_octa_acquire.py", "in_a_fovea_without_inner_layers"),
    ("the same, in the labels", O + "scene.py", "    end = np.searchsorted(centres, bottom)\n",
     "    end = np.searchsorted(centres, np.where(bottom == top, top + 60.0, bottom))\n", "tests/test_octa_labels.py", "without_inner_layers"),
    ("a deep slab begins where the superficial one ends, in the labels", O + "labels.py", "        enter(name, slab.first, slab.end)\n",
     "        enter(name, scene.slabs['superficial'].end if name == 'deep' else slab.first, slab.end)\n", "tests/test_octa_labels.py", "labels_of_neither"),
    ("the cells above the deep slab are those of the superficial one", O + "labels.py", "            enter((\"above\", name), top, slab.first)\n",
     "            enter((\"above\", name), top, scene.slabs['superficial'].end)\n", "tests/test_octa_labels.py", "labels_of_neither"),
    ("the outer noise zone begins elsewhere", O + "presets.py", "_VALUES[_MATCHED] = {**_VALUES[_MATCHED_FROM], \"name\": _MATCHED, **_SET_ANEW}\n",
     "_SET_ANEW[\"noise.1.top\"] = (\"ZEISS_IPL\", 0.0)\n_VALUES[_MATCHED] = {**_VALUES[_MATCHED_FROM], \"name\": _MATCHED, **_SET_ANEW}\n",
     "tests/test_octa_presets.py", "is_one_place or noise_zones"),
    ("another share of a bed in the line of what is not claimed", O + "presets.py", "eleven eyes with side trees 72 to 80 % of the length", "eleven eyes with side trees 71 to 80 % of the length",
     "tests/test_octa_presets.py", "two_slabs_do_not_show"),
    ("a deep number with the text of the superficial search", O + "presets.py", "        of_the_deep = place.startswith(_OF_THE_DEEP_SEARCH)\n", "        of_the_deep = False\n",
     "tests/test_octa_presets.py", "numbers_of_two_searches"),
    ("the black is the number of the randomiser", O + "presets.py", "_OF_THE_BLACK = float(f\"{_BLACK_SHIFT_SD * _WHITE / _WHITE_BEFORE:.3g}\")\n", "_OF_THE_BLACK = _BLACK_SHIFT_SD\n",
     "tests/test_octa_randomise.py", "grey_levels or numbers_of_the_randomiser or black"),
    ("one entry of evidence for two places of a cut", O + "dataset.py", "    if end == beginning and entries[0] == entries[1]:\n", "    if True:\n",
     "tests/test_octa_dataset.py", "are_cut_and_what_is_between"),
    ("the README says nothing of the tissue between", O + "dataset.py", "        != of_device[\"fields\"][\"slabs\"][\"deep\"][\"top\"]\n    ]\n    if not such:\n",
     "        != of_device[\"fields\"][\"slabs\"][\"deep\"][\"top\"]\n    ]\n    if True:\n", "tests/test_octa_dataset.py", "are_cut_and_what_is_between"),
    ("a new slab may lack a field", O + "dataset.py", "    if not isinstance(value, Mapping) or set(value) != set(fields):\n", "    if not isinstance(value, Mapping):\n",
     "tests/test_octa_dataset.py", "taken_whole_or_in_part"),
    ("the README does not say which search set a number", O + "dataset.py", "        for on_pictures in _SEARCHED:\n", "        for on_pictures in _SEARCHED[:1]:\n",
     "tests/test_octa_dataset.py", "search or forms or whole_command"),
]
chosen = [int(word) for word in sys.argv[1:]] or range(1, len(MUTANTS) + 1)
for number in chosen:
    what, place, old, new, file, words = MUTANTS[number - 1]
    shutil.rmtree(COPY, ignore_errors=True)
    COPY.mkdir(parents=True)
    for part in ("src", "tests"):
        shutil.copytree(WT / part, COPY / part, ignore=shutil.ignore_patterns("__pycache__", "*.egg-info"))
    for part in ("docs", "README.rst", "CLAUDE.md", "CHANGELOG.rst", "setup.py", "pyproject.toml", "pytest.ini", "setup.cfg", ".git"):
        if (WT / part).exists():
            (COPY / part).symlink_to(WT / part)
    path = COPY / place
    text = path.read_text(encoding="utf-8")
    if text.count(old) != 1:
        print(f"{number}. {what}: the line stands {text.count(old)} times", flush=True)
        continue
    path.write_text(text.replace(old, new), encoding="utf-8")
    run = subprocess.run(
        ["nice", "-n", "10", sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", "--basetemp=/dev/shm/camera_e/tmp_mutant", file, "-k", words],
        cwd=COPY, env={**os.environ, "PYTHONPATH": str(COPY / "src"), "PYTHONDONTWRITEBYTECODE": "1"}, capture_output=True, text=True, check=False,
    )
    failed = [line for line in run.stdout.splitlines() if line.startswith(("FAILED", "ERROR"))]
    print(f"{number}. {what}: {run.stdout.strip().splitlines()[-1] if run.stdout.strip() else run.stderr[-300:]}")
    for line in failed:
        print("     ", line[:190])
    sys.stdout.flush()
shutil.rmtree(COPY, ignore_errors=True)
shutil.rmtree("/dev/shm/camera_e/tmp_mutant", ignore_errors=True)
