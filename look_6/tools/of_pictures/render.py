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


def chains(x, y, a, b, strand, bed, spec, rng):
    """A name for every piece: strands that run on into each other at a place where strands meet, by an angle of at least ``angle`` degrees between them, are one line; a line is cut at such places by chance, so that its mean length is about ``cut`` mm."""
    use = np.flatnonzero(strand >= 0); order = use[np.argsort(strand[use], kind="stable")]; first = np.flatnonzero(np.r_[True, np.diff(strand[order]) != 0]); parts = np.split(order, first[1:]); ends = {}; length = np.empty(len(parts)); parent = np.arange(len(parts))
    for i, rows in enumerate(parts):
        pa, pb = a[rows], b[rows]; length[i] = np.hypot(x[pa] - x[pb], y[pa] - y[pb]).sum(); near = {}
        for q, r in zip(pa.tolist(), pb.tolist()): near.setdefault(q, []).append(r); near.setdefault(r, []).append(q)
        for q, others in near.items():
            if len(others) != 1: continue
            back, here, gone = q, others[0], np.hypot(x[q] - x[others[0]], y[q] - y[others[0]])
            while gone < 0.025 and len(near[here]) == 2: back, here = here, near[here][0] if near[here][1] == back else near[here][1]; gone += np.hypot(x[back] - x[here], y[back] - y[here])
            ends.setdefault((q, int(bed[rows[0]])), []).append((i, np.arctan2(y[here] - y[q], x[here] - x[q])))
    def root(i):
        while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
        return i
    least = np.radians(spec["angle"])
    for place in sorted(ends):
        them = ends[place]
        pairs = sorted(((-abs(np.angle(np.exp(1j * (them[p][1] - them[q][1])))), p, q) for p in range(len(them)) for q in range(p)), key=lambda t: t[0]); taken = set()
        for minus, p, q in pairs:
            if -minus < least or p in taken or q in taken: continue
            taken |= {p, q}; i, j = them[p][0], them[q][0]
            if rng.uniform() < np.exp(-0.5 * (length[i] + length[j]) / spec["cut"]): parent[root(i)] = root(j)
    name = np.full(len(strand), -1); 
    for i, rows in enumerate(parts): name[rows] = root(i)
    if spec.get("say"): L = np.bincount([root(i) for i in range(len(parts))], length); L = L[L > 0]; print("lines", len(L), "mean", L.mean().round(3), "weighted by length", ((L**2).sum() / L.sum()).round(3), "p90", np.percentile(L, 90).round(3), flush=True)
    return name


def strand_weights(nd, sg, e, spec):
    """The share of its signal that every piece gives. low + (1 - low) u^power, u drawn for the strand: ``fine`` [low, power] for the capillaries of ``beds``, ``crown`` for the small venules of the deep bed; ``feet`` [low, power, mm]: one more factor for the places of gathering, drawn for the foot, of a piece the mean over the feet about it with the weight exp(-(distance / mm)^2); ``patch`` [low, mm] or [low, mm, low of the small venules]: one that is smooth in the tissue; ``scale``: all of it once more."""
    rng = np.random.default_rng([e, 77]); kind, bed, role, strand = (sg[k].to_numpy() for k in ("kind", "bed", "role", "strand")); beds = spec.get("beds", [2, 3])
    x, y = nd.x.to_numpy(), nd.y.to_numpy(); a, b = sg.a.to_numpy(), sg.b.to_numpy(); mid = np.c_[(x[a] + x[b]) / 2, (y[a] + y[b]) / 2]
    w = np.full(len(sg), np.nan); fine = (kind == 3) & np.isin(bed, beds); crown = (kind == 2) & (bed == 3)
    name = strand if "chain" not in spec else chains(x, y, a, b, np.where(fine | crown, strand, -1), bed, spec["chain"], rng)
    ids, at = np.unique(name, return_inverse=True); u = rng.uniform(size=len(ids))[at]
    from scipy.special import ndtr
    if "mix" in spec:  # a share of the line's number and the rest the strand's own, as normal numbers, so that every number stays as likely as every other
        own_ids, own = np.unique(strand, return_inverse=True); u = ndtr(np.sqrt(spec["mix"]) * rng.normal(size=len(ids))[at] + np.sqrt(1 - spec["mix"]) * rng.normal(size=len(own_ids))[own])
    if "along" in spec:  # the number of a line fades along it: a smooth field of its own for every line, alike over about ``along`` mm
        q = mid / spec["along"]; k = np.floor(q).astype(int); f = q - k; k = k - k.min(0); wide = k[:, 1].max() + 2; tall = k[:, 0].max() + 2; total = np.zeros(len(sg)); square = np.zeros(len(sg))
        corners = [(i, j) for i in (0, 1) for j in (0, 1)]; codes = np.stack([(at.astype(np.int64) * tall + k[:, 0] + i) * wide + k[:, 1] + j for i, j in corners]); known, which_ = np.unique(codes, return_inverse=True); normal = rng.normal(size=len(known))[which_.reshape(codes.shape)]
        for c, (i, j) in enumerate(corners): share = (f[:, 0] if i else 1 - f[:, 0]) * (f[:, 1] if j else 1 - f[:, 1]); total += share * normal[c]; square += share**2
        u = ndtr(total / np.sqrt(square))
    if "line" in spec:  # {"reach": mm, "angle": deg, "own": share of the variance that is the strand's own}
        import alonglines
        some = np.flatnonzero(fine | crown); long = np.hypot(x[a] - x[b], y[a] - y[b]); say = spec["line"]
        other, touch = alonglines.links_of(x, y, a[some], b[some], strand[some], bed[some], say.get("angle", 110.0)); z = alonglines.smooth_along(rng.normal(size=len(some)), long[some], other, touch, say["reach"])
        own_ids, own = np.unique(strand[some], return_inverse=True); share = say.get("own", 0.0); z = np.sqrt(1 - share) * z + np.sqrt(share) * rng.normal(size=len(own_ids))[own]; u = np.zeros(len(sg)); u[some] = ndtr(z)
    for which, part in ((fine, "fine"), (crown, "crown")):
        if part in spec: low, power = spec[part]; w = np.where(which, low + (1 - low) * u**power, w)
    if "feet" in spec:
        low, power, mm = spec["feet"]; ends = np.concatenate([a[np.isin(role, (5, 6))], b[np.isin(role, (5, 6))]]); deep = np.zeros(len(nd), bool); deep[a[bed == 3]] = deep[b[bed == 3]] = True
        feet = np.unique(ends[deep[ends]]); f = low + (1 - low) * rng.uniform(size=len(feet)) ** power; at = np.c_[x[feet], y[feet]]
        from scipy.spatial import cKDTree
        tree = cKDTree(at); d, i = tree.query(mid, k=min(6, len(feet))); g = np.exp(-(d**2 - d[:, :1] ** 2) / mm**2); s = (f[i] * g).sum(1) / g.sum(1); ours = fine & (bed == 3) | crown
        w = np.where(ours, np.where(np.isnan(w), 1.0, w) * s, w)
    if "patch" in spec:
        low, mm = spec["patch"][:2]; low = np.where(crown, spec["patch"][2] if len(spec["patch"]) > 2 else low, low); from_ = mid.min(0) - 3 * mm; n = (np.ceil((mid.max(0) - from_) / mm) + 4).astype(int); lattice = rng.uniform(size=n); q = (mid - from_) / mm
        from scipy.ndimage import map_coordinates
        v = map_coordinates(lattice, q.T, order=3, mode="nearest"); w = np.where(fine | crown, np.where(np.isnan(w), 1.0, w) * (low + (1 - low) * np.clip(v, 0, 1)), w)
    if "fade" in spec:  # in patches the weaker vessels are lost: less the threshold that is there, over what is left of 1
        most, mm = spec["fade"]; from_ = mid.min(0) - 3 * mm; n = (np.ceil((mid.max(0) - from_) / mm) + 4).astype(int); lattice = rng.uniform(size=n); q = (mid - from_) / mm
        from scipy.ndimage import map_coordinates
        t = most * np.clip(map_coordinates(lattice, q.T, order=3, mode="nearest"), 0, 1); w = np.where(fine | crown, np.maximum(np.where(np.isnan(w), 1.0, w) - t, 0.0) / (1.0 - t), w)
    if "scale" in spec: w = np.where(fine | crown, np.where(np.isnan(w), 1.0, w) * spec["scale"], w)
    return w


def waved(nd, sg, e, spec):
    """The network with the nodes of its deep bed moved by a smooth map: ``spec`` [sd in um, shortest, longest wavelength in mm]."""
    from vivarium_eye_vessels.retina import tissue
    sd, low, high = spec; key = tissue.seed_key(e); deep = sg.bed.to_numpy() == 3; mask = np.zeros(len(nd), bool); mask[sg.a.to_numpy()[deep]] = mask[sg.b.to_numpy()[deep]] = True
    xy = nd[["x", "y"]].to_numpy()[mask]; nd = nd.copy(); x, y = nd.x.to_numpy().copy(), nd.y.to_numpy().copy()
    x[mask] += sd / 1000.0 * tissue.noise(xy, tissue.waves(key, tissue.STREAMS["warp_x"], (low, high), 64, component=41)); y[mask] += sd / 1000.0 * tissue.noise(xy, tissue.waves(key, tissue.STREAMS["warp_y"], (low, high), 64, component=41))
    nd["x"], nd["y"] = x, y; return nd


def hazy(e, spec, nd=None, sg=None):
    """The grey at the feet with a strength of its own for every foot: ``spec`` {"level": V, "um": [least, most], "share": of the feet that have any}."""
    from vivarium_eye_vessels.octa import compose
    from vivarium_eye_vessels.octa.scene import FINE_PER_A_SCAN
    def grey(scene_, slab, shifts=None):
        grid, feet = scene_.grid, compose._slab(scene_, slab).feet; out = np.zeros((grid.a_scans, grid.a_scans)); c = grid.margin_px + FINE_PER_A_SCAN * (np.arange(grid.a_scans) + 0.5); col, row = np.meshgrid(c, c)
        if shifts is not None: col, row = col + shifts[..., 0], row - shifts[..., 1]
        rng = np.random.default_rng([e, 78])
        if "patches" in spec:  # a grey ground in patches of the tissue, none of it near the dark middle: ``patches`` mm, from ``beyond_mm`` [none within, all beyond]
            from scipy.ndimage import map_coordinates, gaussian_filter
            step = spec["patches"] * 1000.0 / grid.fine_um; n = int(np.ceil(c[-1] / step)) + 5; v = map_coordinates(rng.uniform(size=(n, n)), [row / step + 2, col / step + 2], order=3, mode="nearest"); half = grid.margin_px + FINE_PER_A_SCAN * grid.a_scans / 2
            g = gaussian_filter(rng.normal(size=out.shape), 0.6)
            if "near_um" in spec:  # by how much flow of its own the slab has about the place, all of it where it has as much as in the middle of all places beyond 1 mm
                deep = np.isin(sg.bed.to_numpy(), (2, 3)); a, b = sg.a.to_numpy()[deep], sg.b.to_numpy()[deep]; x, y = nd.x.to_numpy(), nd.y.to_numpy(); w = np.nan_to_num(sg.speed.to_numpy()[deep], nan=1.0) * np.hypot(x[a] - x[b], y[a] - y[b])
                px, py = grid.column((x[a] + x[b]) / 2), grid.row((y[a] + y[b]) / 2); edges = grid.margin_px + FINE_PER_A_SCAN * np.arange(-20, grid.a_scans + 21); d = np.histogram2d(py, px, [edges, edges], weights=w)[0]
                d = gaussian_filter(d, spec["near_um"] / (grid.fine_um * FINE_PER_A_SCAN), mode="nearest")[20:-20, 20:-20]; c0 = (np.arange(grid.a_scans) + 0.5) - grid.a_scans / 2; far = np.hypot(*np.meshgrid(c0, c0)) * grid.fine_um * FINE_PER_A_SCAN > 1000.0; t = np.clip(2.0 * d / np.median(d[far]) - 1.0, 0.0, 1.0)  # none at a straight edge of the vessels, where half of what lies about a place is empty
            else: r = np.hypot(col - half, row - half) * grid.fine_um / 1000.0; a, b = spec["beyond_mm"]; t = np.clip((r - a) / (b - a), 0, 1); t = t * t * (3 - 2 * t)
            return spec["level"] * np.clip((v - spec["from"]) / (1 - spec["from"]), 0, 1) * t * np.maximum(1.0 + spec["grain"] * g / g.std(), 0.0)
        draws = rng.uniform(size=(len(feet), 5)); lo, hi = spec["um"]; half = grid.margin_px + FINE_PER_A_SCAN * grid.a_scans / 2; beyond = spec.get("beyond_mm", 0.0) * 1000.0 / grid.fine_um
        for (fc, fr), u in zip(feet, draws):
            if u[0] >= spec["share"] or np.hypot(fc - half, fr - half) < beyond: continue
            s = (lo + (hi - lo) * u[1]) / grid.fine_um; long = 1.0 + 0.8 * u[2]; t = np.pi * u[3]; dx, dy = col - fc, row - fr; p, q = (dx * np.cos(t) + dy * np.sin(t)) / (s * long), (-dx * np.sin(t) + dy * np.cos(t)) / s
            out += (0.4 + 0.6 * u[4]) * np.exp(-0.5 * np.minimum(p**2 + q**2, 60.0))
        if spec.get("grain"):  # as grainy as flow is: a field of mean 1, alike over some 0.6 pixels
            from scipy.ndimage import gaussian_filter
            g = gaussian_filter(rng.normal(size=out.shape), 0.6); out = out * np.maximum(1.0 + spec["grain"] * g / g.std(), 0.0)
        return spec["level"] * out
    return grey


AS_IT_WAS = acquire._series_of_cell
from vivarium_eye_vessels.octa import compose
FEET = compose.grey_at_feet  # here and not in one(): a process draws several eyes, and what the last version has set must not be taken for the rule of the preset


def by_the_beam(alike):
    """The normal numbers of the speckle of a cell alike along the rows as far as the beam reaches: the likeness of neighbours is ``alike``, that of A-scans m apart alike^(m^2), for a Gaussian beam, and not alike^m."""
    from scipy.ndimage import gaussian_filter1d
    sigma = np.sqrt(-0.25 / np.log(alike))
    def series(seed, stream, volume, cell, shape, corr):
        drawn = AS_IT_WAS(seed, stream, volume, cell, shape, 0); along = acquire._array_axis_of_fast_axis(volume); away = np.arange(-6, 7); w = np.exp(-0.5 * (away / sigma) ** 2)
        return gaussian_filter1d(drawn, sigma, axis=along, mode="wrap", radius=6) * w.sum() / np.sqrt((w**2).sum())
    return series


def one(job):
    e, versions, IN, OUT = job
    nd, sg, meta, grid = pickle.load(open(f"{IN}/pk_{e}.pkl", "rb"))
    if os.environ.get("DROP_BED"): sg = sg[sg.bed != int(os.environ["DROP_BED"])].reset_index(drop=True)
    base = presets.PRESETS["plex_3mm_matched"]
    sg0, nd0 = sg, nd
    for name, numbers in versions:
        numbers = dict(numbers); numbers_waves = [(numbers.pop("waves", None), numbers.pop("haze", None))]; weight = numbers.pop("weight", None); gain = numbers.pop("gain", 1.0); beam = numbers.pop("beam", None); acquire._series_of_cell = by_the_beam(beam) if beam else AS_IT_WAS; p = changed(base, numbers); sg = sg0
        waves, haze = numbers_waves.pop(0); nd = waved(nd0, sg0, e, waves) if waves else nd0; 
        if weight: sg = sg0.assign(speed=strand_weights(nd, sg0, e, weight)); scene.flow_weight = as_it_stands
        compose.grey_at_feet = hazy(e, haze, nd, sg) if haze else FEET
        s = scene.build_scene(nd, sg, meta, surfaces.from_layer_grid(grid), p, tuple(float(v) for v in meta["field"]["centre"]))
        im = acquire.acquire(s, 7000 + e, Acquisition(), slabs=("superficial", "deep")).images
        os.makedirs(f"{OUT}/{name}", exist_ok=True)
        for slab, tail in (("superficial", ""), ("deep", "_deep")): Image.fromarray(as_print3(im[slab] if slab == "superficial" or gain == 1.0 else np.clip(np.rint(np.asarray(im[slab], float) * gain), 0, 255).astype(np.uint8), e * 2)).save(f"{OUT}/{name}/pk_{e}{tail}.png")
    print(e, "done", flush=True)


if __name__ == "__main__":
    IN, OUT, eyes = sys.argv[2], sys.argv[3], [int(e) for e in sys.argv[4].split(",")]; versions = [(a.split("=", 1)[0], json.loads(a.split("=", 1)[1])) for a in sys.argv[5:]]
    with Pool(int(os.environ.get("JOBS", 2))) as pool: pool.map(one, [(e, versions, IN, OUT) for e in eyes], chunksize=1)
