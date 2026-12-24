"""numbers12 and what stands beside, on and about the larger vessels: strip, crossers, walls, wide vessels by ring, vessels of middle size."""
import json, sys, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
TP = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port"
sys.path[1:1] = [TP, TP + "/..", TP + "/../probe"]
import numpy as np
from PIL import Image
from calibre import calibre
from crossers import strip as crossers
from feather import feather
from make_tiles import grey
from mid import mid
from numbers12 import PRINTS, R, numbers12, targets_12
from strip import strip
from towards import towards
from trunks import trunks
HERE = Path(__file__).resolve().parent
reference = grey(str(R / "controls_19" / "terheyden.png"))
LEAST = {"strip": [0.02] * 6 + [0.05, 0.04], "crossers": [0.45] * 9, "walls": [0.08, 0.10, 0.25], "wide rings": [0.25] * 6, "middle": [0.12, 1.2], "feather": [0.02, 0.03, 0.03], "sides": [1.2, 1.5]}


def as_print(image, via=333):
    big = Image.fromarray(image).convert("L").resize((1024, 1024), Image.BICUBIC).resize((via, via), Image.BICUBIC)
    return np.asarray(big.resize((300, 300), Image.LANCZOS))


def leaning(q):
    r = feather(q); return [float(np.mean(r[:, 2] * r[:, 3])), float(np.sqrt(np.mean((0.5 * (r[:, 2] + r[:, 3])) ** 2))), float(np.sqrt(np.mean(r[:, 2:4] ** 2)))]


def sides(q):
    c = calibre(q)[2]; return [float(c[0] + c[1]), float(c[2] + c[3])]


def about(pic, tag="x"):
    q = f"/dev/shm/look2/about_{tag}.png"; Image.fromarray(pic).save(q)
    s, c, t = strip(q), crossers(q)[0], towards(q)
    return {"strip": [*map(float, s[0][1:7]), *map(float, s[2])], "crossers": [float(c[k][j]) for k in (0, 1, 2) for j in (0, 1, 2)], "walls": [float(v) for v in trunks(q)[1]],
            "wide rings": [float(t[k][j]) for k in (2, 3, 4) for j in (0, 1)], "middle": [float(v) for v in mid(q)[0][:2]], "feather": leaning(q), "sides": sides(q)}


def numbers14(pic, tag="x"):
    out = numbers12(pic, reference); out.update(about(pic, tag)); return out


def targets_14():
    keep = HERE / "targets14.json"
    if not keep.exists():
        v = [about(grey(str(R / p)), "print") for p in PRINTS]
        keep.write_text(json.dumps({g: {"mean": np.nanmean([x[g] for x in v], axis=0).tolist(), "sd": np.maximum(np.nanstd([x[g] for x in v], axis=0, ddof=1), LEAST[g]).tolist()} for g in LEAST}, indent=1))
    t = json.loads(keep.read_text()); m, d, groups = targets_12()
    for g in t:
        m[g], d[g] = np.array(t[g]["mean"]), np.array(t[g]["sd"])
    return m, d, [*groups, *t]


if __name__ == "__main__":
    m, d, groups = targets_14()
    for g in LEAST:
        print(g, np.round(m[g], 2), np.round(d[g], 2))
