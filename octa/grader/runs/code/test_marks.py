"""Planted answers for the reading "what a network marks against what the graders mark" (rescore_g1.marks_of and
fraction_logit): labels and marks of known place, and the measure has to give back the shares that follow from them.

    python -I test_marks.py        -> ../out/test_marks.json; exit 1 if a check fails

No PyTorch is loaded, no real picture is read: every picture, label and set of marks here is drawn by this script.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import rescore_g1 as rg  # noqa: E402
import tlib  # noqa: E402  (rescore_g1 has put code/transfer_copy on the path)

CHECKS: list[dict] = []


def check(name: str, got, want, tol: float = 1e-9) -> None:
    ok = got is not None and abs(got - want) <= tol
    CHECKS.append({"check": name, "got": got, "want": want, "tolerance": tol, "holds": bool(ok)})


def sample(target: np.ndarray, centre=None, thick=None, valid=None) -> tlib.S:
    v = np.ones(target.shape, bool) if valid is None else valid
    return tlib.S("planted", "train", np.zeros(target.shape, np.float32), target, centre, v, thick)


def main() -> int:
    # --- 1. a mask label: three bars 3 px thick and 80 px long in a picture of 100 x 100
    lab = np.zeros((100, 100), bool)
    for r in (20, 50, 80):
        lab[r:r + 3, 10:90] = True
    s = sample(lab)
    m = rg.marks_of(lab.copy(), s, "giarratano")
    check("the label itself: missed", m["missed"], 0.0)
    check("the label itself: outside", m["outside"], 0.0)
    check("the label itself: Dice", m["dice"], 1.0)
    check("the label itself: marked = label", m["marked"] - m["label"], 0.0)
    m = rg.marks_of(np.roll(lab, 1, axis=0), s, "giarratano")
    check("moved down by one pixel: missed", m["missed"], 1 / 3)
    check("moved down by one pixel: outside", m["outside"], 1 / 3)
    check("moved down by one pixel: far outside", m["far_outside"], 0.0)
    check("moved down by one pixel: far missed", m["far_missed"], 0.0)
    two = lab.copy()
    two[80:83] = False
    m = rg.marks_of(two, s, "giarratano")
    check("one bar of three not marked: missed", m["missed"], 1 / 3)
    check("one bar of three not marked: far missed", m["far_missed"], 1 / 3)
    check("one bar of three not marked: outside", m["outside"], 0.0)
    more = lab.copy()
    more[35:38, 10:90] = True
    m = rg.marks_of(more, s, "giarratano")
    check("a fourth bar that is in no label: outside", m["outside"], 1 / 4)
    check("a fourth bar that is in no label: far outside", m["far_outside"], 1 / 4)
    check("a fourth bar that is in no label: missed", m["missed"], 0.0)

    # --- 2. ROSE-1 superficial: a thick vessel inside the picture, and a hand-drawn line that crosses the border frame
    shape = (304, 304)
    thick = np.zeros(shape, bool)
    thick[100:105, 40:260] = True  # 5 x 220 px, wholly inside the frame of 32 px
    thin = np.zeros(shape, bool)
    thin[102, 40:260] = True  # the centre line of the thick vessel
    thin[150, :] = True  # a capillary line off thick, from border to border
    valid = np.ones(shape, bool)
    valid[272:298, 6:23] = False  # the slab icon
    s = sample(thick | thin, centre=thin, thick=thick, valid=valid)
    frame = 304 * 304 - 240 * 240 - 26 * 17  # valid pixels of the border frame (the icon lies in it)
    m = rg.marks_of(thick.copy(), s, "rose1_svc")
    check("marks = thick only: thick left unmarked", m["thick_missed"], 0.0)
    check("marks = thick only: lines off thick with no mark at them", m["lines_off_thick_missed"], 1.0)
    check("marks = thick only: share of the marks on thick", m["marks_on_thick"], 1.0)
    check("marks = thick only: missed", m["missed"], 304 / (5 * 220 + 304))
    check("marks = thick only: label in the border frame", m["border_label"], 64 / frame)
    check("marks = thick only: label inside", m["inside_label"], (1100 + 240) / 57600)
    check("marks = thick only: marked in the border frame", m["border_marked"], 0.0)
    check("marks = thick only: missed in the border frame", m["border_missed"], 1.0)
    check("marks = thick only: missed inside", m["inside_missed"], 240 / 1340)
    line3 = np.zeros(shape, bool)
    line3[149:152, :] = True  # the capillary line drawn 3 px wide
    m = rg.marks_of(line3, s, "rose1_svc")
    check("marks = the line 3 px wide: lines off thick with no mark at them", m["lines_off_thick_missed"], 0.0)
    check("marks = the line 3 px wide: thick left unmarked", m["thick_missed"], 1.0)
    check("marks = the line 3 px wide: outside", m["outside"], 2 / 3)
    check("marks = the line 3 px wide: far outside", m["far_outside"], 0.0)
    check("marks = the line 3 px wide: share of the marks at a line off thick", m["marks_at_lines_off_thick"], 1.0)
    check("marks = the line 3 px wide: share of the marks elsewhere", m["marks_elsewhere"], 0.0)
    check("marks = the line 3 px wide: outside, in the border frame", m["border_outside"], 2 / 3)
    stray = line3.copy()
    stray[200:203, 40:260] = True  # a second stroke of 3 x 220 px where the graders marked nothing
    m = rg.marks_of(stray, s, "rose1_svc")
    check("a stroke where nothing is labelled: share of the marks elsewhere", m["marks_elsewhere"], 660 / (912 + 660))
    check("a stroke where nothing is labelled: far outside", m["far_outside"], 660 / (912 + 660))

    # --- 3. ROSE-1 deep: a traced ring of radius 40 px; a second ring far outside it
    yy, xx = np.mgrid[:304, :304]
    rad = np.hypot(yy - 152, xx - 152)
    ring = np.abs(rad - 40) < 0.5
    grown = ndi.binary_dilation(ring, structure=np.ones((3, 3), bool))
    s = sample(grown, centre=ring)
    m = rg.marks_of(grown.copy(), s, "rose1_dvc")
    check("deep, marks = the grown lines: cl-rec at 3 px", m["cl_recall"], 1.0)
    check("deep, marks = the grown lines: cl-prec at 3 px", m["cl_precision"], 1.0)
    check("deep, marks = the grown lines: share of the marks in the labelled zone", m["marks_in_zone"], 1.0)
    check("deep, marks = the grown lines: missed", m["missed"], 0.0)
    far = ndi.binary_dilation(np.abs(rad - 120) < 0.5, structure=np.ones((3, 3), bool))
    m = rg.marks_of(grown | far, s, "rose1_dvc")
    want = np.count_nonzero(grown) / np.count_nonzero(grown | far)
    check("deep, a second ring 80 px outside: share of the marks in the labelled zone", m["marks_in_zone"], want)
    check("deep, a second ring 80 px outside: cl-rec at 3 px", m["cl_recall"], 1.0)
    check("deep, a second ring 80 px outside: cl-prec at 3 px is about a quarter (40 of 160 px of radius)", m["cl_precision"], 0.25, 0.03)
    check("deep, a second ring 80 px outside: far outside", m["far_outside"], 1.0 - want)

    # --- 4. the threshold at which a network marks a given share: outputs of known distribution
    rng = np.random.default_rng(0)
    zs = [rng.normal(0.0, 1.0, (200, 200)) for _ in range(5)]
    devs = [sample(np.zeros((200, 200), bool)) for _ in range(5)]
    z0 = rg.fraction_logit(zs, devs, 0.2)
    got = float(np.mean([np.count_nonzero(z >= z0) / z.size for z in zs]))
    check("the threshold for a marked share of 0.2: the share it gives", got, 0.2, 1e-4)
    check("the threshold for a marked share of 0.2: its place (0.8416 for a normal distribution)", z0, 0.8416, 0.01)

    doc = {"checks": CHECKS, "hold": sum(c["holds"] for c in CHECKS), "of": len(CHECKS)}
    (HERE.parent / "out" / "test_marks.json").write_text(json.dumps(doc, indent=1))
    for c in CHECKS:
        if not c["holds"]:
            print(f"FAILS: {c['check']}: got {c['got']}, want {c['want']}")
    print(f"{doc['hold']} of {doc['of']} planted checks hold")
    return 0 if doc["hold"] == doc["of"] else 1


if __name__ == "__main__":
    sys.exit(main())
