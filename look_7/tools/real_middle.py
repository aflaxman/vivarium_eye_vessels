"""real_middle.py PATTERN OUT KEYS [BELT=80] : a control. Pictures of MINE (PATTERN with * for the eye, scan 0) in which the dark middle and a belt of BELT um about it are those of a REAL deep scan (KEYS, each used once, matched by the area of the middle and laid centre on centre, turned or mirrored for the best overlap); blend over 30 um. -> OUT/pk_EYE_0_deep.png, OUT/keys.json. Stays on the machine."""
import glob, json, os, sys
S = "SCRATCH"; sys.path.insert(0, S + "/tools_real")
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import shape


def outline(d): k, _ = shape.ridges(nd.gaussian_filter(nd.zoom(d, shape.UP, order=3, mode="nearest"), 0.6)); m = shape.middle_of(k); return (nd.distance_transform_edt(m) - nd.distance_transform_edt(~m))[::shape.UP, ::shape.UP] * shape.UM


if __name__ == "__main__":
    pattern, out, keys = sys.argv[1], sys.argv[2], sys.argv[3].split(","); belt = float(sys.argv[4]) if len(sys.argv) > 4 else 80.0; os.makedirs(out, exist_ok=True); L = lambda f: np.asarray(Image.open(f).convert("L"), float); files = sorted(glob.glob(pattern)); mine = {f: L(f) for f in files}; qm = {f: outline(a) for f, a in mine.items()}; real = {k: L(f"{S}/real/aroma_open/{k}_deep.png") for k in keys}; qr = {k: outline(a) for k, a in real.items()}
    order = sorted(files, key=lambda f: (qm[f] > 0).sum()); ks = sorted(keys, key=lambda k: (qr[k] > 0).sum()); used = {}
    for f, k in zip(order, ks):
        best = None
        for t in range(8):
            turn = lambda z: np.rot90(z[:, ::-1] if t > 3 else z, t % 4) if t in (0, 2, 4, 6) else None
            if t % 2: continue  # no quarter turns: the row stays the row
            q = turn(qr[k]); c = lambda z: np.array(nd.center_of_mass(z > 0)); sh = np.round(c(qm[f]) - c(q)).astype(int); q2 = nd.shift(q, sh, order=0, mode="constant", cval=-999); over = ((q2 > 0) & (qm[f] > 0)).sum() / ((q2 > 0) | (qm[f] > 0)).sum()
            if best is None or over > best[0]: best = (over, t, sh, q2)
        over, t, sh, q2 = best; a = nd.shift(np.rot90(real[k][:, ::-1] if t > 3 else real[k], t % 4), sh, order=0, mode="constant"); w = np.clip((np.maximum(q2, -900) + belt + 15) / 30, 0, 1); gap = (qm[f] > 0) & (w < 1)
        im = mine[f] * (1 - w) + a * w; e = os.path.basename(f).split("_")[1]; Image.fromarray(np.clip(np.rint(im), 0, 255).astype(np.uint8)).save(f"{out}/pk_{e}_0_deep.png"); used[e] = k; print(e, k[-3:], "turn", t, "shift", sh.tolist(), "overlap", round(over, 2), "my own middle left open, mm2", round(gap.sum() * 1e-4, 3))
    json.dump(used, open(f"{out}/keys.json", "w"))
