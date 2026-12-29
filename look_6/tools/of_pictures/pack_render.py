"""pack_render.py IN OUT EYES NAME=JSON ... : pictures by the package copy (mend) of networks that are there (IN/pk_EYE.pkl), with places of plex_3mm_matched set anew; records are given whole ("uneven": {...}, "veil": {...}) -> OUT/NAME/pk_EYE{,_deep}.png, prints of 300 pixels. ASK=1: only the share of lumen of the deep slab about a place, beyond 1 mm."""
import dataclasses, json, os, pickle, sys, time
S = "SCRATCH"; sys.path[:0] = [os.environ.get("TREE", S + "/mend") + "/src", S + "/tools", S + "/next/diag"]
import numpy as np
from PIL import Image
from print3 import as_print3
from vivarium_eye_vessels.octa import acquire, presets, scene, surfaces, compose
from vivarium_eye_vessels.octa.randomise import Acquisition
from multiprocessing import Pool


def changed(p, numbers):
    for place, value in numbers.items():
        parts = place.split(".")
        if place in ("uneven", "veil", "gaps"): value = getattr(presets, {"uneven": "Uneven", "veil": "Veil", "gaps": "Gaps"}[place])(**value) if value else None; p = dataclasses.replace(p, **{place: value})
        elif parts[0] == "noise": zones = list(p.noise); zones[int(parts[1])] = dataclasses.replace(zones[int(parts[1])], **{parts[2]: value}); p = dataclasses.replace(p, noise=tuple(zones))
        elif parts[0] == "slabs": p = dataclasses.replace(p, slabs={**p.slabs, parts[1]: dataclasses.replace(p.slabs[parts[1]], **{parts[2]: value})})
        elif len(parts) == 2: p = dataclasses.replace(p, **{parts[0]: dataclasses.replace(getattr(p, parts[0]), **{parts[1]: value})})
        else: p = dataclasses.replace(p, **{place: value})
    return p


def by_bed(rule):
    """The shares of the package, but with numbers for every bed: {"1": [s, p], "2": [s, p], "3": [s, p], "v": [s, p] (small venules of bed 3), "along_um": 130, "patches": {"3": [q, um]}}; what has no numbers gives all."""
    from vivarium_eye_vessels.octa import uneven as u
    from vivarium_eye_vessels.retina import interchange as ic

    def shares(nodes, segments, seed, _):
        kind, bed = segments["kind"].to_numpy(), segments["bed"].to_numpy(); given = np.ones(len(segments)); of = np.full((len(segments), 2), np.nan)
        for b in "123":
            if b in rule: of[(kind == ic.CAPILLARY) & (bed == int(b))] = rule[b]
        if "v" in rule: of[(kind == ic.VEIN) & (bed == 3)] = rule["v"]
        small = np.flatnonzero(np.isfinite(of[:, 0])); a, b, strand = (segments[n].to_numpy()[small] for n in ("a", "b", "strand")); x, y = (nodes[n].to_numpy(dtype=np.float64) for n in ("x", "y"))
        middle = (x[a] + x[b]) / 2.0, (y[a] + y[b]) / 2.0; own = u.ndtri(u._numbers(seed, "lines", *(np.floor(1000.0 * m) for m in middle), bed[small]))
        number = u.ndtr(u.along_lines(own, 1000.0 * np.hypot(x[b] - x[a], y[b] - y[a]), u.partners(x, y, a, b, strand, bed[small]), rule["along_um"]))
        with np.errstate(under="ignore"): given[small] = of[small, 0] + (1.0 - of[small, 0]) * number ** of[small, 1]
        for b, (least, um) in rule.get("patches", {}).items():
            there = bed[small] == int(b); given[small[there]] *= least + (1.0 - least) * u.smooth_number(seed, "patches", middle[0][there], middle[1][there], um)
        return given
    return shares


OF_THE_PACKAGE = scene.uneven.shares


def one(job):
    e, versions, IN, OUT = job; nd, sg, meta, grid = pickle.load(open(f"{IN}/pk_{e}.pkl", "rb"))
    for name, numbers in versions:
        numbers = dict(numbers); rule = numbers.pop("shares", None); scene.uneven.shares = by_bed(rule) if rule else OF_THE_PACKAGE
        t = time.time(); p = changed(presets.PRESETS["plex_3mm_matched"], numbers)
        s = scene.build_scene(nd, sg, meta, surfaces.from_layer_grid(grid), p, tuple(float(v) for v in meta["field"]["centre"])); t1 = time.time()
        if os.environ.get("ASK"):
            m = compose._own_flow_about(s.grid.blocks(s.slabs["deep"].lumen) / 255.0, 200.0, s.grid.pitch_um, "x"); c = (np.arange(m.shape[0]) + 0.5 - m.shape[0] / 2) * s.grid.pitch_um; far = np.hypot(*np.meshgrid(c, c)) > 1000.0
            print(e, "share of lumen about a place beyond 1 mm: median", round(float(np.median(m[far])), 4), "10 and 90 %", np.round(np.percentile(m[far], [10, 90]), 4), "in the middle", round(float(m[~far].min()), 4), flush=True); continue
        im = acquire.acquire(s, 7000 + e, Acquisition(), slabs=("superficial", "deep")).images; os.makedirs(f"{OUT}/{name}", exist_ok=True)
        for slab, tail in (("superficial", ""), ("deep", "_deep")): Image.fromarray(as_print3(im[slab], e * 2)).save(f"{OUT}/{name}/pk_{e}{tail}.png")
        print(e, name, "scene", round(t1 - t, 1), "scan", round(time.time() - t1, 1), "s", flush=True)


if __name__ == "__main__":
    IN, OUT, eyes = sys.argv[1], sys.argv[2], [int(e) for e in sys.argv[3].split(",")]; versions = [(a.split("=", 1)[0], json.loads(a.split("=", 1)[1])) for a in sys.argv[4:]]
    with Pool(int(os.environ.get("JOBS", 2))) as pool: pool.map(one, [(e, versions, IN, OUT) for e in eyes], chunksize=1)
