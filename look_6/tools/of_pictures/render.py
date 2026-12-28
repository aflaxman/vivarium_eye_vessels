"""render.py TREE IN OUT EYES NAME=JSON ... : pictures of networks that are there (IN/pk_EYE.pkl) with other numbers of the instrument: JSON {"gaps.looks": 0.7, ...}, places of plex_3mm_matched -> OUT/NAME/pk_EYE{,_deep}.png, prints of 300 pixels."""
import dataclasses, json, os, pickle, sys
TREE = sys.argv[1]; sys.path[:0] = [TREE + "/src", os.path.dirname(os.path.abspath(__file__)) + "/../../tools"]
import numpy as np
from PIL import Image
from print3 import as_print3
from vivarium_eye_vessels.octa import acquire, presets, scene, surfaces
from vivarium_eye_vessels.octa.randomise import Acquisition
from multiprocessing import Pool


def changed(preset, numbers):
    for place, value in numbers.items():
        parts = place.split(".")
        def put(rec, parts):
            if len(parts) == 1: return dataclasses.replace(rec, **{parts[0]: tuple(value) if isinstance(value, list) else value})
            if isinstance(rec, tuple): i = int(parts[0]); return rec[:i] + (put(rec[i], parts[1:]),) + rec[i + 1:]
            if isinstance(rec, dict): return {**rec, parts[0]: put(rec[parts[0]], parts[1:])}
            inner = getattr(rec, parts[0])
            if isinstance(inner, tuple): i = int(parts[1]); new = inner[:i] + ((put(inner[i], parts[2:]) if len(parts) > 2 else value),) + inner[i + 1:]
            elif hasattr(inner, "items"): new = {**inner, parts[1]: put(inner[parts[1]], parts[2:])}
            else: new = put(inner, parts[1:])
            return dataclasses.replace(rec, **{parts[0]: new})
        preset = put(preset, parts)
    return preset


def as_it_stands(speed, radius, preset, *rest):  # the column "speed" is the weight itself, NaN is 1
    speed = np.asarray(speed, float); return np.broadcast_to(np.where(np.isnan(speed), 1.0, speed), np.broadcast_shapes(speed.shape, np.shape(radius))).copy()


def strand_weights(nd, sg, e, spec):
    """The share of its signal that every piece gives. low + (1 - low) u^power, u drawn for the strand: ``fine`` [low, power] for the capillaries of ``beds``, ``crown`` for the small venules of the deep bed; ``feet`` [low, power, mm]: one more factor for the places of gathering, drawn for the foot, of a piece the mean over the feet about it with the weight exp(-(distance / mm)^2); ``patch`` [low, mm]: one that is smooth in the tissue; ``scale``: all of it once more."""
    rng = np.random.default_rng([e, 77]); kind, bed, role, strand = (sg[k].to_numpy() for k in ("kind", "bed", "role", "strand")); beds = spec.get("beds", [2, 3])
    x, y = nd.x.to_numpy(), nd.y.to_numpy(); a, b = sg.a.to_numpy(), sg.b.to_numpy(); mid = np.c_[(x[a] + x[b]) / 2, (y[a] + y[b]) / 2]
    w = np.full(len(sg), np.nan); fine = (kind == 3) & np.isin(bed, beds); crown = (kind == 2) & (bed == 3)
    ids, at = np.unique(strand, return_inverse=True); u = rng.uniform(size=len(ids))[at]
    for which, name in ((fine, "fine"), (crown, "crown")):
        if name in spec: low, power = spec[name]; w = np.where(which, low + (1 - low) * u**power, w)
    if "feet" in spec:
        low, power, mm = spec["feet"]; ends = np.concatenate([a[np.isin(role, (5, 6))], b[np.isin(role, (5, 6))]]); deep = np.zeros(len(nd), bool); deep[a[bed == 3]] = deep[b[bed == 3]] = True
        feet = np.unique(ends[deep[ends]]); f = low + (1 - low) * rng.uniform(size=len(feet)) ** power; at = np.c_[x[feet], y[feet]]
        from scipy.spatial import cKDTree
        tree = cKDTree(at); d, i = tree.query(mid, k=min(6, len(feet))); g = np.exp(-(d**2 - d[:, :1] ** 2) / mm**2); s = (f[i] * g).sum(1) / g.sum(1); ours = fine & (bed == 3) | crown
        w = np.where(ours, np.where(np.isnan(w), 1.0, w) * s, w)
    if "patch" in spec:
        low, mm = spec["patch"]; from_ = mid.min(0) - 3 * mm; n = (np.ceil((mid.max(0) - from_) / mm) + 4).astype(int); lattice = rng.uniform(size=n); q = (mid - from_) / mm
        from scipy.ndimage import map_coordinates
        v = map_coordinates(lattice, q.T, order=3, mode="nearest"); w = np.where(fine | crown, np.where(np.isnan(w), 1.0, w) * (low + (1 - low) * np.clip(v, 0, 1)), w)
    if "scale" in spec: w = np.where(fine | crown, np.where(np.isnan(w), 1.0, w) * spec["scale"], w)
    return w


def one(job):
    e, versions, IN, OUT = job
    nd, sg, meta, grid = pickle.load(open(f"{IN}/pk_{e}.pkl", "rb"))
    if os.environ.get("DROP_BED"): sg = sg[sg.bed != int(os.environ["DROP_BED"])].reset_index(drop=True)
    base = presets.PRESETS["plex_3mm_matched"]
    sg0 = sg
    for name, numbers in versions:
        numbers = dict(numbers); weight = numbers.pop("weight", None); p = changed(base, numbers); sg = sg0
        if weight: sg = sg0.assign(speed=strand_weights(nd, sg0, e, weight)); scene.flow_weight = as_it_stands
        s = scene.build_scene(nd, sg, meta, surfaces.from_layer_grid(grid), p, tuple(float(v) for v in meta["field"]["centre"]))
        im = acquire.acquire(s, 7000 + e, Acquisition(), slabs=("superficial", "deep")).images
        os.makedirs(f"{OUT}/{name}", exist_ok=True)
        for slab, tail in (("superficial", ""), ("deep", "_deep")): Image.fromarray(as_print3(im[slab], e * 2)).save(f"{OUT}/{name}/pk_{e}{tail}.png")
    print(e, "done", flush=True)


if __name__ == "__main__":
    IN, OUT, eyes = sys.argv[2], sys.argv[3], [int(e) for e in sys.argv[4].split(",")]; versions = [(a.split("=", 1)[0], json.loads(a.split("=", 1)[1])) for a in sys.argv[5:]]
    with Pool(int(os.environ.get("JOBS", 2))) as pool: pool.map(one, [(e, versions, IN, OUT) for e in eyes], chunksize=1)
