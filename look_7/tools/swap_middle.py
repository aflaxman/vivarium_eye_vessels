"""swap_middle.py CAMERA.json OUT KEYS [SEED] : a control. REAL deep scans in which only the ground of the dark middle is MINE: the real scan's own picture is the flow of the deep slab outside its outline (none inside), a host eye with a dark middle of about the same size gives the upper layer, my camera draws it, and inside the outline (blend of 25 um) my grain
takes the place of the real one. -> OUT/pk_NNN_0_deep.png (NNN = 900 + index), OUT/keys.json. With SELF=1 the untouched picture of mine is kept too (OUT/own). Stays on the machine."""
import dataclasses, glob, json, os, sys, pickle
S = "SCRATCH"; TREE = os.environ.get("TREE", S + "/trial2"); sys.path[:0] = [TREE + "/src", S + "/tools", S + "/next/diag", S + "/tools_real"]
from multiprocessing import Pool
import numpy as np
from PIL import Image
import pack_render as P
from scipy import ndimage as nd
from drawn_spread import numbers_of
from vivarium_eye_vessels.octa import randomise
import importlib.util; _sp = importlib.util.spec_from_file_location("shape_real", S + "/tools_real/shape.py"); shape = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(shape)
A = P.acquire; NETS = os.environ.get("NETS", "/dev/shm/d/lay/v1/pk_*.pkl"); HOSTS = [507, 508, 509, 510, 511, 512, 513, 514, 515, 516, 517, 518]


def outline(d):
    k, _ = shape.ridges(nd.gaussian_filter(nd.zoom(d, shape.UP, order=3, mode="nearest"), 0.6)); m = shape.middle_of(k); return (nd.distance_transform_edt(m) - nd.distance_transform_edt(~m))[::shape.UP, ::shape.UP] * shape.UM  # um inside the outline


def one(job):
    i, key, host, base, steps, spread, out = job; real = np.asarray(Image.open(f"{S}/real/aroma_open/{key}_deep.png").convert("L"), float); q = outline(real); hq = np.load(f"/dev/shm/d/fit/hosts_q/{host}.npy"); c = lambda z: np.array(nd.center_of_mass(z > 0)); sy, sx = (int(round(v)) for v in c(hq) - c(q))
    nd_, sg, meta, grid = pickle.load(open(NETS.replace("*", str(host)), "rb")); seed = host + 100000 * (3 + i); n, _ = numbers_of(base, steps, spread, "cov", 1.0, seed); p = P.changed(P.presets.PRESETS["plex_3mm_export"], n); s = P.scene.build_scene(nd_, sg, meta, P.surfaces.from_layer_grid(grid), p, tuple(float(v) for v in meta["field"]["centre"])); slab = s.slabs["deep"]; mid = (slab.first + slab.end - 1) // 2; cells = np.unique(mid)
    lo, hi = p.display.black, p.display.white; c_ = A._SHOULDER; g = np.clip(real / 255, 0, 1); g = g / (1 + c_ - c_ * g); flow = np.where((q < -5) & (g > .06), (lo * .7 + g * (hi - lo)) / p.slabs["deep"].gain, 0.0); flow = nd.shift(flow, (sy, sx), order=0, mode="constant")
    def cells_of(scene, width, volume, shifts=None):
        every = np.unique(np.concatenate([cells - 1, cells, cells + 1])); sig, lm, lk = (np.zeros((len(every), 300, 300), np.float32) for _ in range(3))
        for z, k in enumerate(every):
            for o in (-1, 0, 1): m = mid + o == k; sig[z][m] = (flow if o == 0 else flow * .75)[m]; lm[z][m] = .35 if o == 0 else .1; lk[z][m] = 1.45
        return A.Sampled(every, sig, lm, lk)
    A.cells_at_a_scans = cells_of; shot = A.acquire(s, seed, dataclasses.replace(randomise.draw(p, seed, only=()), motion=0.0), slabs=("deep",)); mine = nd.shift(shot.images["deep"].astype(float), (-sy, -sx), order=0, mode="nearest"); w = np.clip((q + 5) / 25, 0, 1); im = real * (1 - w) + mine * w; Image.fromarray(np.clip(np.rint(im), 0, 255).astype(np.uint8)).save(f"{out}/pk_{900 + i}_0_deep.png"); print(key[-3:], host, "shift", sy, sx, "area real, host", round((q > 0).sum() * 1e-4, 2), round((hq > 0).sum() * 1e-4, 2), "mean inside", round(real[q > 30].mean(), 1), round(mine[q > 30].mean(), 1), flush=True)


if __name__ == "__main__":
    camera, out, keys = sys.argv[1], sys.argv[2], sys.argv[3].split(","); os.makedirs(out, exist_ok=True); os.makedirs("/dev/shm/d/fit/hosts_q", exist_ok=True); L = lambda f: json.load(open(f))
    for h in HOSTS:
        f = f"/dev/shm/d/fit/hosts_q/{h}.npy"
        if not os.path.exists(f): np.save(f, outline(np.asarray(Image.open(f"/dev/shm/d/cam/s16/GX/pk_{h}_0_deep.png").convert("L"), float)))
    area = {h: (np.load(f"/dev/shm/d/fit/hosts_q/{h}.npy") > 0).sum() for h in HOSTS}; free = dict(area); jobs = []
    for i, k in enumerate(keys):
        a = (outline(np.asarray(Image.open(f"{S}/real/aroma_open/{k}_deep.png").convert("L"), float)) > 0).sum(); h = min(free, key=lambda x: abs(np.log(free[x] / a))); free.pop(h); free = free or dict(area); jobs.append((i, k, h, L(camera), L("/dev/shm/d/fit/steps_a.json"), L("/dev/shm/d/fit/spread_c14_0.3.json"), out))
    json.dump({900 + j[0]: j[1] for j in jobs}, open(f"{out}/keys.json", "w"))
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool: pool.map(one, jobs, chunksize=1)
