"""pair_shift.py CAMERA.json NET_PATTERN EYES : how far two quiet scans of one eye stand apart, patch by patch (um): is a mean of two smeared by the motion of the eye?"""
import json, os, sys
S = "SCRATCH"; TREE = os.environ.get("TREE", S + "/trial2"); sys.path[:0] = [TREE + "/src", S + "/tools", S + "/next/diag", S + "/tools_real"]
import pickle
from multiprocessing import Pool
import numpy as np
import pack_render as P
from vivarium_eye_vessels.octa import randomise


def shift(a, b):
    a = a - a.mean(); b = b - b.mean(); w = np.outer(np.hanning(a.shape[0]), np.hanning(a.shape[1])); F = np.fft.fft2(a * w) * np.conj(np.fft.fft2(b * w)); c = np.fft.fftshift(np.real(np.fft.ifft2(F))); m = a.shape[0] // 2; c = c[m - 6:m + 7, m - 6:m + 7]; k = np.unravel_index(np.argmax(c), c.shape); return k[0] - 6, k[1] - 6


def one(job):
    e, n, pattern = job; nd, sg, meta, grid = pickle.load(open(pattern.replace("*", str(e)), "rb")); p = P.changed(P.presets.PRESETS["plex_3mm_export"], n); s = P.scene.build_scene(nd, sg, meta, P.surfaces.from_layer_grid(grid), p, tuple(float(v) for v in meta["field"]["centre"]))
    d = [randomise.draw(p, e, only=()), ]; got = [np.asarray(P.acquire.acquire(s, e + 100000 * q, d[0], slabs=("deep",)).images["deep"], float) for q in range(2)]
    out = [shift(got[0][y:y + 60, x:x + 60], got[1][y:y + 60, x:x + 60]) for y in range(0, 300, 60) for x in range(0, 300, 60)]
    return e, np.array(out) * 10.0, [np.std(g) for g in got], str(d[0])[:600]


if __name__ == "__main__":
    camera, pattern, eyes = sys.argv[1:4]; n = json.load(open(camera))
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool:
        for e, o, sd, d in pool.imap(one, [(int(e), n, pattern) for e in eyes.split(",")]): print(e, "median apart um", np.median(np.hypot(*o.T)), "90 %", np.percentile(np.hypot(*o.T), 90), "sd", np.round(sd, 1)); print(d if e == 507 else "")
