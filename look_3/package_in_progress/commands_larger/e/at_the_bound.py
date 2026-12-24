"""The two memory tests of tests/test_octa_dataset.py at the largest pattern of a data set: their own scripts, as they are or with lines added.

    run.sh wt at_the_bound.py TREE stand_in|grown [forms] [apart] [looks]

forms: the four forms of octa_helpers.with_every_form on in the preset, a drift of 2 um a B-scan among them. apart: tissue between the superficial and the deep
slab, with the noise zones that belong to it. looks: an A-scan sees 12 looks, as in plex_3mm_matched. Prints what the script prints and, of the stand-in, the megabytes of every step."""
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

tree, which, more = Path(sys.argv[1]), sys.argv[2], sys.argv[3:]
source = (tree / "tests/test_octa_dataset.py").read_text(encoding="utf-8")
name = "BOUND_SCRIPT" if which == "stand_in" else "GROWN_AT_THE_BOUND_SCRIPT"
script = re.search(rf'^{name} = """\n(.*?)^"""', source, re.M | re.S).group(1)
END, BEGINNING = ["IPL_INL", -20.0], ["IPL_INL", 15.0]
if which == "stand_in" and more:
    row = "device = preset(sys.argv[2], a_scans=most, b_scans=most, export_pixels=pixels)\n"
    assert script.count(row) == 1
    lines = "import octa_helpers\n"
    if "forms" in more:
        lines += "device = octa_helpers.with_drift(octa_helpers.with_every_form(device), 2.0, 0.0, 0.02)\n"
    if "apart" in more:
        lines += f"device = octa_helpers.with_tissue_between(device, {tuple(END)!r}, {tuple(BEGINNING)!r})\n"
    if "looks" in more:
        lines += "import dataclasses\ndevice = dataclasses.replace(device, looks_max=12.0)\n"
    script = script.replace(row, row + lines)
elif more:
    row = '"export_pixels": pixels}},'
    assert script.count(row) == 1
    entries = '"export_pixels": pixels, ' + ('"looks_max": 12.0, ' if "looks" in more else "")
    if "forms" in more:
        entries += (
            '"gaps": {"looks": 1.6, "power": 1.5, "left": 0.2, "soft": 0.4, "width_px": 0.8}, "display": {"local_background": [0.5, 40.0], '
            '"background_most": 0.3, "background_wide": [0.2, 90.0]}, "motion": {"drift_um": 2.0, "drift_even": 0.0, "drift_back": 0.02}, '
        )
    if "apart" in more:
        entries += f'"slabs": {{"superficial": {{"bottom": {END!r}}}, "deep": {{"top": {BEGINNING!r}}}}}, "noise": {{0: {{"bottom": {END!r}}}, 1: {{"top": {BEGINNING!r}}}}}, '.replace("'", '"')
    script = script.replace(row, entries + "}},")
if which == "stand_in":
    script = script.replace(
        "began = time.perf_counter()\n",
        "began = time.perf_counter()\n"
        "def mark(what):\n"
        "    marks = [l.split()[1] for l in open('/proc/self/status') if l.startswith('VmHWM:')]\n"
        "    print(f'  {what:14s} {float(marks[0]) / 1024:7.0f} MB, {time.perf_counter() - began:6.1f} s', file=sys.stderr, flush=True)\n"
        "mark('until the scans')\n",
        1,
    )
    script = script.replace("    counts.append(len(labels(made, shot)))\n", "    counts.append(len(labels(made, shot)))\n    mark('labels')\n", 1)
with tempfile.TemporaryDirectory(dir="/dev/shm/larger_f/camera") as out:
    asked = [str(tree / "tests"), "angiovue_6mm_hd", "0.086", f"{out}/out", "689", "0.615"] if which == "stand_in" else [f"{out}/out", "2003", "1", "angiovue_6mm_hd", "disc"]
    began = time.perf_counter()
    ran = subprocess.run([sys.executable, "-B", "-c", script, *asked], capture_output=True, text=True, env=os.environ)
    print(f"{which} {more}: {time.perf_counter() - began:.0f} s, load {os.getloadavg()[0]:.1f}, exit {ran.returncode}")
    print(ran.stdout[-1500:], ran.stderr[-2500:], sep="\n", flush=True)
