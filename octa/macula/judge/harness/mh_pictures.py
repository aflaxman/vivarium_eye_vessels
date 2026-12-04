"""The superficial slab of a network through the instrument of this study, and what is measured on it.

The instrument is the chain of the continuity experiment (`continuity/model/code/chainm.py`, called as
`run_models.py` calls it), in the two forms that the experiment proposes:

  VL    the looks of a lumen by its height (one per 5 um and at least one) and the law of one look of
        the decorrelation estimate (mean of P Weibull variates) at the coefficient of variation of four
        independent bands: 0.60 on the AngioVue (one pair of repeats), 0.35 on Triton (three pairs).
        `Scene.acquire(seed, looks="height", family="estimator", speckle_cv=CV4[device])`.
  VLB   the same with red cells in single file as trains (`trains=True`), saturated, 1.3 mm/s.

Saturated flow, no motion, the static noise of the specification, start values of the experiment. A
picture is measured exactly as the experiment measured (`continuity/real/code/run_measure.measure_scan`,
`cont_measures.py`, `tracer.py`), and by the two counters of vessels on circles (`twigs/code/spokes.py`,
`twigs/verify/code/mycount.py`). Nothing of those files is changed.

A probe leaves pieces out of the drawing (`Scene.set_drawn`); what is left out carries no flow of its
own, so a probe shows what a slab with less in it looks like and is no design:

  no_nfl       without the bed of the nerve fibre layer: pieces with bed label 0 that are not drawn
  drawnltNN    without the drawn pieces whose lumen is under NN um (the lumen the eye has)
joined by "+", as in the experiment's `run_models.drawn_mask` (there by role index 0; here by the name
of the role, which is the same pieces in a network of round 2).
"""
from __future__ import annotations

import time
from pathlib import Path

import numpy as np

import mh_net as N
import mh_paths as P

DEVICES = ("angiovue_3mm", "triton_3mm")
CV4 = {"angiovue_3mm": 0.60, "triton_3mm": 0.35}  # run_models.CV4
FORMS = {"VL": dict(family="estimator", looks="height", trains=False), "VLB": dict(family="estimator", looks="height", trains=True)}
PROBE_OF_THE_STUDY = "no_nfl+drawnlt15"  # the experiment's FD15: the closest single combination it found
CIRCLES = ("0.60", "0.80", "1.00", "1.20")
WIDTH_CLASSES = ((0.0, 22.0), (22.0, 26.0), (26.0, 30.0), (30.0, 36.0), (36.0, 1e9))
WIDTH_NAMES = ("under 22", "22 to 26", "26 to 30", "30 to 36", "36 and more")
MY_THRESHOLDS = (0.50, 0.60)

# the rows of the continuity experiment that a design of this study is held to: (name, key of tables_m.value, digits)
PICTURE_ROWS = [
    ("rater's closed share (picture enlarged twice, cut 0.4 W)", "cc_rater_rule", 3),
    ("closed share at the cut that leaves 15 mm/mm2 of line", ("at_length", 15.0, "cc_closed"), 3),
    ("the cut that leaves 15 mm/mm2 of line (W)", ("at_length", 15.0, "cut"), 3),
    ("share of the line in links at 14 mm/mm2", ("at_length_main", 14.0, "share_in_links"), 3),
    ("largest piece, share of the line, at 15 mm/mm2", ("at_length", 15.0, "by_cut_largest_piece_share"), 3),
    ("length of line at 0.5 W (mm/mm2)", ("by_cut_length_mm_per_mm2", 0.5), 1),
    ("alignment between strands (300 um blocks, 0.3 W)", "alignment_between_300@0.3", 3),
    ("beading: SD over the mean brightness along a line", "bead_cv", 3),
    ("floor level (W)", "floor_level", 3),
    ("grain of the floor (W)", "floor_grain", 3),
    ("tracer (0.25 W): free ends per mm", "tr_ends_per_mm", 2),
]


def probe_mask(net: N.Net, spec: str | None) -> np.ndarray | None:
    """Pieces that are drawn under a probe (None: all)."""
    if not spec:
        return None
    mask = np.ones(len(net.segments), bool)
    for part in spec.split("+"):
        if part == "no_nfl":
            mask &= ~((net.bed == 0) & ~net.tree)
        elif part.startswith("drawnlt"):
            mask &= ~(net.tree & (net.lumen_um < float(part[7:])))
        else:
            raise ValueError(f"unknown part of a probe: {part!r} (no_nfl, drawnltNN)")
    return mask


def vessel_arcs(net: N.Net, source: str = "wiring") -> tuple[dict, str]:
    """Where every piece lies on its vessel between two junctions, for the trains of form VLB.

    The experiment's `rbc.arcs` finds the ends of the vessels from the flow that the table carries
    (`source="flow"`). A network of this study need not carry a flow, and two networks have to be read
    alike whether they do or not, so the harness finds the ends from the wiring alone (`"wiring"`, the
    default): a vessel of pieces that are not drawn ends at a node of a drawn piece, at a node where more
    or fewer than two such pieces meet, and nowhere else. The vessels are then cut and walked by
    `rbc.reduce` and `rbc._walk`, unchanged."""
    rbc = P.colleague("rbc")
    seg, nodes = net.segments.reset_index(drop=True), net.nodes.reset_index(drop=True)
    system = ~net.tree & np.isfinite(net.radius)
    if source == "flow":
        flow = seg["flow"].to_numpy(float)
        if not (np.isfinite(flow[system]).all() and (net.role[~system & net.tree] == 0).all() and (net.role[system] != 0).all()):
            raise ValueError("the vessels of the trains cannot be taken from the flow: the tables carry none for every piece that is not drawn, or the drawn pieces are not the role of index 0")
        return rbc.arcs(nodes, seg), "rbc.arcs (the flow of the table)"
    if source != "wiring":
        raise ValueError(f"the vessels of the trains come from 'wiring' or from 'flow', not from {source!r}")
    n = len(nodes)
    rows = np.flatnonzero(system)
    a, b = net.a[rows], net.b[rows]
    length = np.maximum(net.len3[rows], 1e-6)
    on_tree = net.degree(net.tree) > 0
    red = rbc.reduce(n, a, b, on_tree)
    live = np.flatnonzero(red["ok"])
    vid = np.full(red["count"], -1)
    vid[live] = np.arange(len(live))
    pv = vid[red["vessel"]]
    inside = pv >= 0
    sign, arc0 = rbc._walk(n, a[inside], b[inside], pv[inside], red["end0"][live], length[inside])
    vessel = np.full(len(seg), -1)
    arc = np.zeros(len(seg))
    forward = np.ones(len(seg), bool)
    vessel[rows[inside]] = pv[inside]
    arc[rows[inside]] = arc0
    forward[rows[inside]] = sign > 0
    return {"vessel": vessel, "arc0_mm": arc, "forward": forward, "length_mm": net.len3.copy(), "vessel_length_mm": np.bincount(pv[inside], weights=length[inside], minlength=len(live)),
            "end0": red["end0"][live], "end1": red["end1"][live], "open_node": on_tree}, "the wiring"  # fmt: skip


def no_vessels(count: int) -> dict:
    """What `Scene.set_vessels` needs when no piece lies on a vessel (form VL reads none)."""
    return {"vessel": np.full(count, -1), "vessel_length_mm": np.zeros(0), "arc0_mm": np.zeros(count), "length_mm": np.zeros(count), "forward": np.ones(count, bool)}


def measure_picture(img: np.ndarray, device: str) -> dict:
    """Everything the harness reads from one superficial picture (uint8, as the chain displays it)."""
    rm, tm, rd = P.colleague("run_measure"), P.colleague("tables_m"), P.colleague("realdata")
    spokes, mycount = P.colleague("spokes"), P.colleague("mycount")
    um = rd.UM[device]
    results, _ = rm.measure_scan({"superficial": img}, um, device)
    row = results["superficial"]
    out = {"rows": {name: (None if tm.value(row, key) is None else float(tm.value(row, key))) for name, key, _ in PICTURE_ROWS}}
    out["zone_ok"], out["zone_area_mm2"] = bool(row["zone_ok"]), float(row["zone_area_mm2"])
    valid = rd.valid_mask(device, img.shape)
    theirs = spokes.plain(spokes.measure(img.astype(float), um, valid))
    out["spokes"] = spokes_summary(theirs)
    mine = mycount.measure(img.astype(float), um, valid)
    out["mycount"] = mycount_summary(mine, mycount)
    return out


def spokes_summary(plain: dict) -> dict:
    """Per circle, per whole circle: vessels that stand out, spokes among all crossings, crossings; and
    on the 1.2 mm circle the vessels that stand out by class of apparent width."""
    out = {"stand_out": {}, "spokes": {}, "crossings": {}, "width_um": {}, "share_straight": {}}
    for c in CIRCLES:
        circle = plain["circles"][c]
        ok = circle["counted"]
        out["stand_out"][c] = float(circle["stand_out"]) if ok else None
        out["spokes"][c] = float(circle["spokes_all_crossings"]) if ok else None
        out["crossings"][c] = float(circle["crossings"]) if ok else None
        out["width_um"][c] = float(circle["stand_out_width_um_median"]) if ok else None
        out["share_straight"][c] = float(circle["stand_out_share_straight"]) if ok else None
    out["width_classes_1.2mm"] = width_classes(plain)
    out["bed_brightness"] = float(plain["circles"]["0.80"]["bed_brightness_median"])
    out["bed_brightness_sd"] = float(plain["circles"]["0.80"]["bed_brightness_sd_median"])
    return out


def width_classes(plain: dict, circle: str = "1.20") -> dict | None:
    """Vessels that stand out on a circle by class of apparent width, per whole circle."""
    share = plain["circles"][circle]["share_of_circle"]
    if share < 0.5:
        return None
    widths = np.array([c["width_um"] for c in plain["crossings"] if abs(c["radius_mm"] - float(circle)) < 1e-6 and c.get("stands_out")], float)
    return {name: float(((widths >= lo) & (widths < hi)).sum() / share) for (lo, hi), name in zip(WIDTH_CLASSES, WIDTH_NAMES)}


def mycount_summary(result: dict, mycount) -> dict:
    counts = mycount.counts(result, thresholds=MY_THRESHOLDS)
    shares = result["picture"]["share_of_circle"]
    out = {"spokes": {}}
    for t in MY_THRESHOLDS:
        out[f"T {t:.2f}"] = {c: (None if c not in counts or counts[c].get(f"{t:.2f}") is None else float(counts[c][f"{t:.2f}"])) for c in CIRCLES}
    for c in CIRCLES:
        share = shares.get(c, 0)
        out["spokes"][c] = float(sum(mycount.is_spoke(x) for x in result["crossings"] if abs(x["radius_mm"] - float(c)) < 1e-6) / share) if share >= 0.5 else None
    return out


def render(prefix: str | Path, devices: tuple = DEVICES, forms: tuple = ("VL", "VLB"), seeds: tuple = (1,), probe: str | None = None, keep: Path | None = None, say=print, cv: dict | None = None,
           overlap: dict | None = None, trains_from: str = "wiring") -> dict:
    """The pictures of one network: per device, form and acquisition seed what `measure_picture` gives,
    and what it cost. `keep`: a folder for the pictures of the first seed (not kept otherwise). `cv`:
    another coefficient of variation of a look than the experiment's (`CV4`), by device. `overlap`:
    another overlap constant than the chain's start value (`chainm.START`), by device. `trains_from`: where
    the vessels of the trains of form VLB are found (`vessel_arcs`)."""
    cmx = P.colleague("chainm")
    prefix = Path(prefix)
    unknown = sorted((set(cv or {}) | set(overlap or {})) - set(DEVICES))
    if unknown:
        raise ValueError(f"no such device: {unknown} (the devices are {list(DEVICES)})")
    cvs = {**CV4, **{device: float(value) for device, value in (cv or {}).items()}}
    if any(not 0.0 < value < 3.0 for value in cvs.values()):
        raise ValueError(f"a coefficient of variation of a look lies between 0 and 3: {cvs}")
    overlaps = {**{device: float(cmx.START[device]["b"]) for device in DEVICES}, **{device: float(value) for device, value in (overlap or {}).items()}}
    if any(not 0.0 < value < 5.0 for value in overlaps.values()):
        raise ValueError(f"an overlap constant lies between 0 and 5: {overlaps}")
    net = N.load(prefix)
    if not np.array_equal(np.asarray(net.nodes.index), np.arange(len(net.nodes))):
        raise ValueError("the chain reads node ids as row numbers: the nodes of this network are not numbered 0 to n - 1")
    mask = probe_mask(net, probe)
    arcs, arcs_from = (vessel_arcs(net, trains_from) if "VLB" in forms else (no_vessels(len(net.segments)), "none needed"))
    out: dict = {"probe": probe, "forms": list(forms), "seeds": list(seeds), "vessels_for_trains_from": arcs_from, "cv_of_a_look": {device: cvs[device] for device in devices},
                 "overlap_constant": {device: overlaps[device] for device in devices}, "devices": {}, "seconds": {}}  # fmt: skip
    for device in devices:
        t0 = time.time()
        scene = cmx.Scene(prefix.name, device, prefix.parent)
        scene.set_vessels(arcs)
        scene.set_drawn(mask)
        out["seconds"][f"{device} scene"] = round(time.time() - t0, 1)
        block: dict = {}
        for form in forms:
            spec = FORMS[form]
            shots = []
            for seed in seeds:
                t1 = time.time()
                pics, _ = scene.acquire(int(seed), trains=spec["trains"], looks=spec["looks"], family=spec["family"], speckle_cv=cvs[device], overlap_b=overlaps[device] if device in (overlap or {}) else None)
                t2 = time.time()
                measured = measure_picture(pics["superficial"], device)
                measured["seed"] = int(seed)
                measured["seconds_acquire"], measured["seconds_measure"] = round(t2 - t1, 1), round(time.time() - t2, 1)
                shots.append(measured)
                if keep is not None and seed == seeds[0]:
                    from PIL import Image

                    keep.mkdir(parents=True, exist_ok=True)
                    Image.fromarray(pics["superficial"]).save(keep / f"{prefix.name}__{probe or 'as_it_is'}__{device}__{form}__cv{cvs[device]:g}__b{overlaps[device]:g}__s{seed}.png")
                say(f"   {device} {form} seed {seed}: acquired in {t2 - t1:.0f} s, measured in {time.time() - t2:.0f} s")
            block[form] = shots
        out["devices"][device] = block
        out["seconds"][f"{device} all"] = round(time.time() - t0, 1)
        del scene
    return out
