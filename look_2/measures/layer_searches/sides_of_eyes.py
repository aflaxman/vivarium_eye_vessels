"""How many labelled vessels cross the four sides of a square about the fovea: 15 real eyes (HRF masks) and model eyes drawn as an expert labels, in the same frames.
Sides: sup, inf (|x| <= h at y = +-h), nas, tem. python sides_of_eyes.py"""
import pickle, sys, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
sys.path.insert(0, "/dev/shm/joined_frozen/src")
import numpy as np
from vivarium_eye_vessels.vnv import anatomy, observation
C = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look")
H = (1.5, 2.0, 2.5, 3.0)


def runs(v):
    return int(np.sum(np.diff(np.r_[0, v.astype(int)]) > 0))


def crossed(mask, fovea, side, mm):
    out = []
    for h in H:
        t = np.arange(-h, h, 0.5 * mm); row = []
        for x, y in ((t, 0 * t + h), (t, 0 * t - h), (0 * t + h, t), (0 * t - h, t)):
            c = np.rint(fovea[0] + side * x / mm).astype(int); r = np.rint(fovea[1] - y / mm).astype(int)
            row.append(runs(mask[r, c]))
        out.append(row)
    return np.array(out)


real, frames = [], observation.frames()
for f in frames:
    q = anatomy.hrf_labels(f, download=False); real.append(crossed(q.vessel, q.fovea, q.side, q.mm_per_px))
real = np.array(real)
eyes = {}
for p in [*sorted((C / "look3_my" / "eyes").glob("eye_*.pkl")), C / "slice_b_kit" / "reference" / "eye_6001.pkl"]:
    eyes[p.stem[4:]] = pickle.loads(p.read_bytes())["nodes"]
ours = []
for i, (e, nd) in enumerate(eyes.items()):
    f = frames[i % len(frames)]; info = observation.frame_info(f); d = observation.draw_native(nd, f, seed=i, labels=False)
    if i == 0:
        print({k: (getattr(v, "shape", None), getattr(v, "dtype", None)) for k, v in d.items()})
    m = d.get("vessel", None); m = (d["artery"] | d["vein"]) if m is None else m
    L = observation.network_landmarks(nd, f) if hasattr(observation, "network_landmarks") else None
    if i == 0:
        print(L)
    ours.append(crossed(m > 0, (info["fovea_x"], info["fovea_y"]), 1.0 if info["disc_on_right"] else -1.0, observation.MM_PER_NATIVE_PX))
ours = np.array(ours)
for n, a in (("real", real), ("ours", ours)):
    print(n, len(a))
    for j, h in enumerate(H):
        m, s = a[:, j].mean(0), a[:, j].std(0, ddof=1) / np.sqrt(len(a)); print(f"  half side {h}: sup {m[0]:.1f} inf {m[1]:.1f} nas {m[2]:.1f} tem {m[3]:.1f} (se {s[0]:.1f} {s[1]:.1f} {s[2]:.1f} {s[3]:.1f})  up+down {m[0] + m[1]:.1f}  sides {m[2] + m[3]:.1f}  ratio {(m[0] + m[1]) / (m[2] + m[3]):.2f}")
