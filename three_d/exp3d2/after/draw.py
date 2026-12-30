"""Pictures of the second 3D test for the progress page: one scan in cross section and from above, with what a network and the best
method without training mark in it.   draw.py SET EYE_INDEX SCAN_INDEX NETWORK CUT RULE_CUT OUT     (made outside the frozen code; reads it)
Not to be run on the test scans before `evaluate.py read` has been made."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
T = Path("SCRATCH/t3d")
sys.path[:0] = [str(T / "code"), str(T / "pkg" / "src")]
import data, net, rules
from score import near, Region, score

which, i, q, name, cut, rule_cut, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5]), int(sys.argv[6]), Path(sys.argv[7])
assert not which.startswith("test") or (T / "scores" / "result.json").exists(), "the test scans are not looked at before the reading"
out.mkdir(parents=True, exist_ok=True)
scans = data.Scans(which); eye = scans.eyes[i]; truth = data.truth_of(eye)
volume, shown = np.asarray(scans.volumes[i, q]), scans.shown(i, q)
vessel, under = truth["vessel"].astype(bool), truth["under"].astype(bool)
numbers = json.loads((T / "runs" / "rules.json").read_text())
answers = {"network": (net.answer(net.load(net.RUNS / name), volume), cut), "rule": (rules.answer(volume, numbers["numbers"]), rule_cut)}

BLACK, WHITE, GREY = (8, 11, 14), (235, 240, 244), (92, 104, 115)
FOUND, MISSED, WRONG = (99, 195, 220), (240, 160, 60), (235, 80, 130)

def grow(a, fy, fx):
    return np.repeat(np.repeat(a, fy, axis=0), fx, axis=1)

# the row in which most vessel lies under another one
wanted = vessel & shown & under
row = int(wanted.sum(axis=(0, 2)).argmax())

def section_of_the_scan():
    a = volume[:, row, :].astype(float); a = np.clip(a / np.percentile(a, 99.7), 0, 1) ** 0.8
    rgb = np.stack([a * 255] * 3, axis=-1).astype(np.uint8)
    return grow(rgb, 8, 4)

def section_of_the_truth():
    v, u = vessel[:, row, :] & shown[:, row, :], under[:, row, :]
    rgb = np.zeros((*v.shape, 3), np.uint8) + np.array(BLACK, np.uint8)
    rgb[v & ~u] = GREY; rgb[v & u] = WHITE
    return grow(rgb, 8, 4)

def section_of_an_answer(answer, least):
    marks = answer >= least
    v, u, m = vessel[:, row, :] & shown[:, row, :], under[:, row, :], marks[:, row, :]
    found = near(marks & under)[:, row, :]
    wrong = (under & marks & ~near(vessel))[:, row, :]
    rgb = np.zeros((*v.shape, 3), np.uint8) + np.array(BLACK, np.uint8)
    rgb[v & ~u] = GREY; rgb[v & u & found] = FOUND; rgb[v & u & ~found] = MISSED; rgb[wrong & ~v] = WRONG
    return grow(rgb, 8, 4)

def from_above(answer=None, least=0):
    rgb = np.zeros((300, 300, 3), np.uint8) + np.array(BLACK, np.uint8)
    w = wanted.any(axis=0)
    if answer is None:
        rgb[w] = WHITE
    else:
        marks = answer >= least
        found = (wanted & near(marks & under)).any(axis=0)
        wrong = (under & marks & ~near(vessel)).any(axis=0)
        rgb[wrong] = WRONG; rgb[w & ~found] = MISSED; rgb[w & found] = FOUND
    return grow(rgb, 2, 2)

Image.fromarray(section_of_the_scan()).save(out / "section_scan.png", optimize=True)
Image.fromarray(section_of_the_truth()).save(out / "section_truth.png", optimize=True)
flat = volume.max(axis=0).astype(float); flat = np.clip(flat / np.percentile(flat, 99.7), 0, 1)
Image.fromarray(grow((flat * 255).astype(np.uint8), 2, 2)).save(out / "above_scan.png", optimize=True)
Image.fromarray(from_above()).save(out / "above_truth.png", optimize=True)
said = {"set": which, "eye": eye, "scan": q, "row": row, "network": name}
for k, (answer, least) in answers.items():
    Image.fromarray(section_of_an_answer(answer, least)).save(out / f"section_{k}.png", optimize=True)
    Image.fromarray(from_above(answer, least)).save(out / f"above_{k}.png", optimize=True)
    c = Region(vessel, shown, under).counts(answer)
    said[k] = {"cut": least, "score under": float(score(c)[least - 1]), "found": float(c["found"][least - 1] / c["wanted"][0]),
               "right of the marks": float(c["right"][least - 1] / max(c["right"][least - 1] + c["wrong"][least - 1], 1))}
(out / "about.json").write_text(json.dumps(said, indent=1)); print(json.dumps(said, indent=1))
