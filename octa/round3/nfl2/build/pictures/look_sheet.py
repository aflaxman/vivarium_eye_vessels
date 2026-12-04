"""A sheet to look at: the superficial slab of rendered networks, whole or a part enlarged, one row per eye, one column per design.

    python look_sheet.py OUT.png DEVICE --eyes 6001,6002 --cols TAG=TITLE [TAG=TITLE ...] [--crop X0 X1 Y0 Y1] [--real] [--noise 1|2] [--note TEXT]

A TAG is a design of pictures/renders (render_queue.py: TAG_<eye>__<device>__superficial.png; with --noise 2 the second
acquisition TAGs2). The tags ``round1``, ``first`` and ``nobed`` are read from the second judge's renders where this folder has
none (octa/round3/nfl/judge/pictures/renders: before, now, probe; read, never written): the delivered refined prototype with
round 1's bed, the first rebuild, and a PROBE without a bed of the nerve fibre layer. A tag that starts with L_, x_ or p_ is a
PROBE and is titled so. --crop: the part of the 3 mm picture in mm about the fovea (row 0 superior, column 0 at the smallest x),
enlarged; without it the whole picture.

--real puts two columns of a real scan first (its right edge and its left edge mirrored when a part is shown: the side of
the nose of a real scan is not known here). Real scans are OCTAGON healthy eyes (Topcon Triton) and AROMA scans graded Good
(Zeiss PLEX Elite), as judge B's pic_measure.py lists them, neither in a test part; no file name of a real scan is written and
no ROSE picture is opened. THE NAME OF THE SHEET SAYS WHAT IT HOLDS: with --real the file name must begin with ``with_real_``;
a sheet whose name begins with ``for_the_owner_`` holds simulated panels only, and the script refuses anything else."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[3]
argv = sys.argv[1:]
sys.argv = sys.argv[:1]
import pic_measure as pm  # noqa: E402

JUDGE = OCTA / "round3" / "nfl" / "judge" / "pictures" / "renders"
THEIRS = {"round1": "before", "first": "now", "nobed": "probe"}
REAL = {"triton_3mm": (3, 17, 5, 11, 0, 8, 14, 20), "plex_3mm": (2, 9, 4, 13, 0, 6, 11, 16)}  # (the first four: the scans the second judge showed)
NAME = {"triton_3mm": "Topcon Triton", "plex_3mm": "Zeiss PLEX Elite"}
REAL_NAME = {"triton_3mm": "OCTAGON, healthy", "plex_3mm": "AROMA, graded Good"}


def take(flag, n=1, default=None):
    if flag not in argv:
        return default
    i = argv.index(flag)
    values = argv[i + 1 : i + 1 + n]
    del argv[i : i + 1 + n]
    return values[0] if n == 1 else values


real = "--real" in argv
if real:
    argv.remove("--real")
eyes = [int(v) for v in take("--eyes", default="6001").split(",")]
crop_box = take("--crop", 4)
noise = int(take("--noise", default="1"))
note = take("--note", default="")
i = argv.index("--cols")
cols = [c.split("=", 1) for c in argv[i + 1 :]]
out, device = Path(argv[0]), argv[1]
if real and not out.name.startswith("with_real_"):
    sys.exit("a sheet with real scans is named with_real_*")
if out.name.startswith("for_the_owner_") and real:
    sys.exit("a sheet for the owner holds simulated panels only")
if not (out.name.startswith("with_real_") or out.name.startswith("for_the_owner_")):
    sys.exit("name the sheet for_the_owner_* (simulated only) or with_real_*")


def grey(path):
    return pm.rd.read_grey(path)


def render_of(tag, eye):
    name = tag + ("s2" if noise == 2 else "")
    mine = HERE / "renders" / f"{name}_{eye}__{device}__superficial.png"
    if mine.exists():
        return grey(mine)
    if tag in THEIRS:
        theirs = JUDGE / f"{THEIRS[tag]}{'s2' if noise == 2 else ''}_{eye}__{device}__superficial.png"
        if theirs.exists():
            return grey(theirs)
    return None


def part(img, x0, x1, y0, y1):
    n = img.shape[0]
    c0, c1 = int(round((x0 + 1.5) / 3 * n)), int(round((x1 + 1.5) / 3 * n))
    r0, r1 = int(round((1.5 - y1) / 3 * n)), int(round((1.5 - y0) / 3 * n))
    return img[r0:r1, c0:c1]


box = [float(v) for v in crop_box] if crop_box else None
items = pm.real_items(device) if real else None
n_cols = len(cols) + ((2 if box else 1) if real else 0)
fig, axes = plt.subplots(len(eyes), n_cols, figsize=(n_cols * 4.0, len(eyes) * 4.2 + 0.5), dpi=100, squeeze=False)
for k, eye in enumerate(eyes):
    panels = []
    if real:
        scan = grey(items[REAL[device][k % len(REAL[device])]]["slabs"]["superficial"])
        letter = "ABCDEFGH"[k % 8]
        if box:
            panels += [(f"REAL scan {letter}, right edge", part(scan, *box)), (f"REAL scan {letter}, left edge (mirrored)", part(scan, -box[1], -box[0], box[2], box[3])[:, ::-1])]
        else:
            panels += [(f"REAL scan {letter}", scan)]
    for tag, title in cols:
        img = render_of(tag, eye)
        probe = tag == "nobed" or tag[:2] in ("L_", "x_", "p_")
        label = f"{'PROBE (no model): ' if probe else ''}{title}, eye {eye}"
        panels.append((label, np.zeros((8, 8)) if img is None else (part(img, *box) if box else img)))
        if img is None:
            panels[-1] = (label + " (not rendered)", panels[-1][1])
    for ax, (title, img) in zip(axes[k], panels):
        ax.imshow(img, cmap="gray", vmin=0, vmax=255, interpolation="nearest")
        ax.set_title(title, fontsize=8)
        ax.set_xticks([])
        ax.set_yticks([])
where = f"the part x {box[0]} to {box[1]} mm, y {box[2]} to {box[3]} mm about the fovea, enlarged" if box else "the whole 3 mm field"
head = f"{NAME[device]}{' (real: ' + REAL_NAME[device] + ')' if real else ''}; superficial slab; {where}; simulated: render_v1, form 'all', noise seed {noise}"
fig.suptitle(head + (("\n" + note) if note else ""), fontsize=10)
fig.tight_layout(rect=(0, 0, 1, 0.97 if note else 0.98))
out.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(out)
plt.close(fig)
print("wrote", out)
