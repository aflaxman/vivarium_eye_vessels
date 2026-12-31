"""stand.py : a stand of cameras. Workers hold the networks of some eyes and draw every version of a camera that they are given, scene by scene (a scene is built anew only where a number changes it): Stand(eyes, nets).draw({name: numbers}, slabs) -> {name: {(eye, slab): picture}}. The numbers of a version are whole (a camera file); trial constants
of the module octa/acquire.py ("acquire.NAME") that a version does not name have their value off. One scan an eye (seed = eye), motion as octa_dataset draws it, no spread. env TREE, JOBS."""
import dataclasses, json, os, pickle, sys
S = "SCRATCH"; TREE = os.environ.setdefault("TREE", S + "/trial2"); sys.path[:0] = [TREE + "/src", S + "/tools", S + "/next/diag", S + "/tools_real"]
import numpy as np
from multiprocessing import Pipe, Process
OF_SCENE = ("beam_fwhm_um", "overlap_b", "uneven")


def _work(pipe, eyes, nets):
    os.setsid()
    import pack_render as P
    from vivarium_eye_vessels.octa import randomise
    off = {k: getattr(P.acquire, k) for k in ("_SLOW_CORR", "_FLUX", "_FLUX_BELOW", "_FLUX_PX", "_GAPS_BELOW", "_SMOOTH_BELOW", "_SMOOTH_ABOVE", "_SOFT_READY", "_FIELD_BELOW", "_LOSS_CALIBRE", "_NOISE_NEAR", "_QUALITY", "_BURSTS", "_SEAMS", "_SCATTER", "_FLUX_LAW", "_FLUX_CELLS", "_NOISE_BLUR", "_ROWS_BY_FACTOR", "_SHOULDER", "_CREST", "_CREST_WITHIN", "_LOSS_POWER", "_LOSS_WIDE", "_LOSS_GAIN", "_LOST_NEAR") if hasattr(P.acquire, k)}
    held = {e: pickle.load(open(nets.replace("*", str(e)), "rb")) for e in eyes}; scenes = {}
    while True:
        job = pipe.recv()
        if job is None: return
        versions, slabs, scan = job; got = {}
        try:
            for name, c in versions:
                key = json.dumps({k: c.get(k) for k in OF_SCENE}, sort_keys=True)
                for k, v in off.items(): setattr(P.acquire, k, v)
                p = P.changed(P.presets.PRESETS["plex_3mm_export"], json.loads(json.dumps(c)))
                for e, (nd, sg, meta, grid) in held.items():
                    with np.errstate(all="ignore"):
                        if scenes.get(e, (None,))[0] != key: scenes[e] = (key, P.scene.build_scene(nd, sg, meta, P.surfaces.from_layer_grid(grid), p, tuple(float(v) for v in meta["field"]["centre"])))
                        s = dataclasses.replace(scenes[e][1], preset=p); seed = e + 100000 * scan; im = P.acquire.acquire(s, seed, randomise.draw(p, seed, only=("motion",)), slabs=slabs).images
                    for b in slabs: got[name, e, b] = im[b]
            pipe.send(got)
        except Exception as err:
            import traceback; pipe.send(traceback.format_exc())


class Stand:
    def __init__(self, eyes, nets, jobs=None):
        jobs = min(jobs or int(os.environ.get("JOBS", 4)), len(eyes)); self.parts = [eyes[i::jobs] for i in range(jobs)]; self.pipes, self.all = [], []
        for part in self.parts: a, b = Pipe(); w = Process(target=_work, args=(b, part, nets), daemon=True); w.start(); self.pipes.append(a); self.all.append(w)

    def draw(self, versions, slabs=("superficial", "deep"), scan=0):
        order = sorted(versions.items(), key=lambda v: json.dumps({k: v[1].get(k) for k in OF_SCENE}, sort_keys=True)); out = {n: {} for n in versions}
        for a in self.pipes: a.send((order, tuple(slabs), scan))
        for a in self.pipes:
            g = a.recv()
            if isinstance(g, str): raise RuntimeError(g)
            for (n, e, b), im in g.items(): out[n][e, b] = im
        return out

    def close(self):
        for a in self.pipes: a.send(None)
        for w in self.all: w.join(10)
