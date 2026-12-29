"""quick.py : nominal scans of one network, drawn again and again with other numbers of the noise, the removal and the display: the scene, the cells and the projections of the vessels are kept, so that a picture costs a fraction of a second. Quick(net, preset, eye, vessels={numbers that change the vessels}).draw({numbers}) -> {"superficial": grey, "deep": grey}. "taken" as in noise_taken.py."""
import dataclasses, os, pickle, sys
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real", os.environ.get("TREE", S + "/mend") + "/src", S + "/tools", S + "/next/diag"]
import numpy as np
import pack_render as P, noise_taken


class Quick:
    def __init__(self, net, preset, eye, vessels=None, scan=0):
        nd, sg, meta, grid = pickle.load(open(net, "rb")) if isinstance(net, str) else net
        self.base = P.changed(P.presets.PRESETS[preset], dict(vessels or {})); self.seed = 7000 + eye + 100000 * scan; self.kept = {}
        self.scene = P.scene.build_scene(nd, sg, meta, P.surfaces.from_layer_grid(grid), self.base, tuple(float(v) for v in meta["field"]["centre"]))
        for name in ("cells_at_a_scans", "with_gaps", "project", "_lumen_outside"):
            if not hasattr(P.acquire, "own" + name): setattr(P.acquire, "own" + name, getattr(P.acquire, name))

    def draw(self, numbers, acquisition=None, slabs=("superficial", "deep")):
        numbers = dict(numbers); taken = numbers.pop("taken", None); noise_taken.on(P, *(taken or ()))
        if taken: numbers["removal_noise"] = (1e-9, 0.0)
        p = P.changed(self.base, numbers); s = dataclasses.replace(self.scene, preset=p); kept = self.kept
        def memo(name, key):
            own = getattr(P.acquire, "own" + name)
            def f(*a, **k):
                q = (name,) + key(a, k)
                if q not in kept: kept[q] = own(*a, **k)
                return kept[q]
            return f
        P.acquire.cells_at_a_scans = memo("cells_at_a_scans", lambda a, k: (a[2],)); P.acquire.with_gaps = memo("with_gaps", lambda a, k: (a[3],)); P.acquire._lumen_outside = memo("_lumen_outside", lambda a, k: tuple(a[2]))
        P.acquire.project = memo("project", lambda a, k: (a[3], str(a[4]), tuple(a[5]), k.get("stream"), k.get("above")))
        try: return P.acquire.acquire(s, self.seed, acquisition or P.Acquisition(), slabs=slabs).images
        finally:
            for name in ("cells_at_a_scans", "with_gaps", "project", "_lumen_outside"): setattr(P.acquire, name, getattr(P.acquire, "own" + name))


if __name__ == "__main__":
    import time
    from PIL import Image
    t = time.time(); q = Quick("/dev/shm/d/unseen/NEW/pk_459.pkl", "plex_3mm_export", 459); print("scene", round(time.time() - t, 2)); t = time.time(); a = q.draw({}); print("first", round(time.time() - t, 2)); t = time.time(); b = q.draw({}); print("again", round(time.time() - t, 2))
    c = np.asarray(Image.open("/dev/shm/d/mid/t1/O/pk_459_deep.png")); print("the same as drawn whole:", np.array_equal(a["deep"], c), np.array_equal(b["deep"], c))
    d = q.draw({"taken": [0.06, 0, 0.10, 60]}); print("with the trial rule:", np.array_equal(d["deep"], np.asarray(Image.open("/dev/shm/d/mid/t1/A/pk_459_deep.png"))))
    import cProfile, pstats; pr = cProfile.Profile(); pr.enable(); q.draw({"noise.1.scale": 0.014}); pr.disable(); pstats.Stats(pr).sort_stats("cumulative").print_stats(14)
