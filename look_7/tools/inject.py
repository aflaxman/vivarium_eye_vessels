"""inject.py CAMERA.json OUT [SCANS=2] [ROUNDS=8] : a control. The vessels of REAL deep scans (the mean of the two scans of each of the five pairs, with the share of noise that a mean of two still holds taken out of its power) as the only flow of the deep slab, behind MY camera: its speckle, gaps, noise, smoothing,
background, rows and display. The flow is found by steps: the mean of many quiet scans of mine is brought to the mean picture. -> OUT/pk_{900..904}_{0..}_deep.png with the numbers of the camera drawn from scan to scan as in drawn_spread.py. Stays on the machine (made of AROMA scans)."""
import dataclasses, json, os, sys, glob
S = "SCRATCH"; TREE = os.environ.get("TREE", S + "/trial2"); sys.path[:0] = [TREE + "/src", S + "/tools", S + "/next/diag", S + "/tools_real"]
import pickle
from multiprocessing import Pool
import numpy as np
from PIL import Image
import pack_render as P
from drawn_spread import numbers_of
from vivarium_eye_vessels.octa import randomise
PAIRS = ["good053", "good062", "good068", "good074", "good077"]; HOST = [507, 508, 510, 511, 513]; A = P.acquire


def wanted(name):
    m = np.asarray(Image.open(f"/dev/shm/d/real_means/saved/{name}_deep.png").convert("L"), float); f = np.hypot(np.fft.fftfreq(300)[:, None], np.fft.fftfreq(300)[None]); um = 10 / np.maximum(f, 1e-9)
    at, c = np.array([333, 143, 91, 77, 67, 59, 53, 47, 41, 36, 31, 27, 22]), np.array([.71, .66, .66, .65, .62, .59, .55, .50, .44, .36, .25, .16, .08]); share = np.interp(-np.log(um), -np.log(at), c); F = np.fft.fft2(m); w = np.sqrt(2 * share / (1 + share)); w[0, 0] = 1.0
    return m, np.fft.ifft2(F * w).real, share


def one(job):
    i, base, steps, spread, out, scans, rounds = job; e = HOST[i]; nd, sg, meta, grid = pickle.load(open(f"/dev/shm/d/lines1/net/n_{e}.pkl", "rb")); p = P.changed(P.presets.PRESETS["plex_3mm_export"], base); centre = tuple(float(v) for v in meta["field"]["centre"])
    s = P.scene.build_scene(nd, sg, meta, P.surfaces.from_layer_grid(grid), p, centre); slab = s.slabs["deep"]; mid = (slab.first + slab.end - 1) // 2; cells = np.unique(mid); true_cells = A.cells_at_a_scans
    got = true_cells(s, 19.5, 0, None); best = np.where(np.stack([slab.holds(int(k)) for k in got.cells]), got.signal, 0); q = best.argmax(0)[None]; top = np.take_along_axis(best, q, 0)[0]; lum = np.take_along_axis(got.lumen, q, 0)[0]; look = np.take_along_axis(got.looks, q, 0)[0]; on = top > .15
    mean, target, share = wanted(PAIRS[i]); lo, hi = p.display.black, p.display.white; g = np.clip(target / 255, 0, 1); state = {"flow": np.clip((g * (hi - lo)) / p.slabs["deep"].gain, 0, 1.5)}
    order = np.argsort(top[on]); law = (np.sort(top[on]), lum[on][order], look[on][order]); near = lambda v, w: np.interp(v, np.linspace(0, 1.2, 25), [np.median(w[np.abs(law[0] - c) < .06]) if (np.abs(law[0] - c) < .06).sum() > 20 else np.nan for c in np.linspace(0, 1.2, 25)])
    grid_v = np.linspace(.15, .9, 16); ml = np.array([np.median(law[1][np.abs(law[0] - c) < .05]) if (np.abs(law[0] - c) < .05).sum() > 20 else np.nan for c in grid_v]); mk = np.array([np.median(law[2][np.abs(law[0] - c) < .05]) if (np.abs(law[0] - c) < .05).sum() > 20 else np.nan for c in grid_v]); ok = np.isfinite(ml) & np.isfinite(mk)

    def cells_of(scene, width, volume, shifts=None):
        # a vessel lies in three depth cells: the middle one and, weaker and with less of the beam over it, the two beside it (medians of my own scenes)
        f = state["flow"]; L, K = np.interp(f, grid_v[ok], ml[ok]), np.interp(f, grid_v[ok], mk[ok]); beside, less = np.interp(f, [.2, .37, .57, .9], [.63, .75, .86, .93]), np.interp(f, [.2, .37, .57, .9], [.2, .25, .37, .4]); every = np.unique(np.concatenate([cells - 1, cells, cells + 1])); sig, lm, lk = (np.zeros((len(every), 300, 300), np.float32) for _ in range(3))
        for z, k in enumerate(every):
            for o in (-1, 0, 1):
                m = mid + o == k; sig[z][m] = (f if o == 0 else f * beside)[m]; lm[z][m] = (L if o == 0 else L * less)[m]; lk[z][m] = K[m]
        return A.Sampled(every, sig, lm, lk)

    A.cells_at_a_scans = cells_of; still = dataclasses.replace(randomise.draw(p, e, only=()), motion=0.0); said = []
    for r in range(rounds):
        many = 3 if r < rounds - 4 else 8; E = np.mean([np.asarray(A.acquire(s, 7000 + 100 * r + k, still, slabs=("deep",)).images["deep"], float) for k in range(many)], 0); d = np.fft.ifft2(np.fft.fft2(target - E) * np.clip(1.4 * share, 0, 1)).real; said.append(round(float(np.sqrt((d ** 2).mean())), 2)); state["flow"] = np.clip((state["flow"] + (1.3 if r < rounds - 4 else .4) * d / 255 * (hi - lo) / p.slabs["deep"].gain) * (np.clip(target, 0, 255).mean() / E.mean()) ** .5, 0, 2.0)
    print(PAIRS[i][-1:], "rms to the target by round", said, "flow mean", round(float(state["flow"].mean()), 3), "grey", round(float(E.mean()), 1), "target", round(float(np.clip(target, 0, 255).mean()), 1), "looks", np.round(mk[ok][::4], 2).tolist(), "lumen", np.round(ml[ok][::4], 3).tolist(), flush=True)
    for q in range(scans):
        seed = e + 100000 * q; n, _ = numbers_of(base, steps, spread, "cov", 1.0, seed); pp = P.changed(P.presets.PRESETS["plex_3mm_export"], n); ss = P.scene.build_scene(nd, sg, meta, P.surfaces.from_layer_grid(grid), pp, centre); shot = A.acquire(ss, seed, dataclasses.replace(randomise.draw(pp, seed, only=()), motion=0.0), slabs=("deep",)); Image.fromarray(shot.images["deep"]).save(f"{out}/pk_{900 + i}_{q}_deep.png")


if __name__ == "__main__":
    camera, out = sys.argv[1:3]; scans = int(sys.argv[3]) if len(sys.argv) > 3 else 2; rounds = int(sys.argv[4]) if len(sys.argv) > 4 else 8; os.makedirs(out, exist_ok=True); L = lambda f: json.load(open(f)); jobs = [(i, L(camera), L("/dev/shm/d/fit/steps_a.json"), L("/dev/shm/d/fit/spread_c14_0.3.json"), out, scans, rounds) for i in range(5)]
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool: pool.map(one, jobs, chunksize=1)
