"""Render one network on one device under each candidate mechanism and measure every picture with the
colleague's measures (continuity/real/code, used as they are) and the measuring judge's.

    python run_models.py DEVICE NET [VARIANT ...] [seeds=N]

Pictures: work/renders/<device>/<variant>/<net>__s<seed>__<slab>.png. One line of JSON per picture in
out/models__<device>.jsonl (seed 1 of every variant) and per pair of acquisitions (seeds 1 and 2) in
out/pairs__<device>.jsonl. Finished variants are skipped. With seeds=N only the pictures of the seeds 1 to
N are made (for the averages of run_average.py).

Variants (chainm.Scene.acquire):
  A0         the final chain of the specification at its start values, every capillary (saturated)
  A_nofloor  the same without the static noise of 3.9
  B          red-cell trains of the published spacing in every capillary, 1.3 mm/s
  Bfull      the same with the lumen where a cell is as bright as the calibrated lumen (no boost): the mean falls
  Cnone      flow weight from the speeds of the designs' own solve (one haematocrit), scaled to a median of 1.3 mm/s
  Chuman     cells per length and speed of every vessel from the solve with the human law of division
  Crat       the same with the rat law
  BChuman    trains whose spacing and speed are the vessel's (human law)
  BCrat      the same with the rat law
  F_A0       A0 without the bed of the nerve fibre layer
  F_BChuman  BChuman without the bed of the nerve fibre layer
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(OCTA / "continuity" / "real" / "code"))
sys.path.insert(0, str(OCTA / "design" / "judging_instrument" / "measure_code"))
import chainm as cmx  # noqa: E402
import rbc  # noqa: E402

import measure_run as mr  # noqa: E402  (the measuring judge)
import pairs_local as pl  # noqa: E402  (the colleague)
import pictures as pc  # noqa: E402
import run_beads as rb  # noqa: E402
import run_measure as rm  # noqa: E402
import run_pairs as rp  # noqa: E402

NETS = HERE / "work" / "nets"
FLOW = HERE / "work" / "flow"
RENDERS = HERE / "work" / "renders"
OUT = HERE / "out"
CAPILLARY_ROLES = {"capillary", "terminal ring", "capillary between beds", "radial peripapillary capillary", "border arcade"}
VARIANTS = {
    "A0": dict(), "A_nofloor": dict(noise=False),
    "B": dict(trains=True), "Bfull": dict(trains=True, fill_reference=1.0),
    "Cnone": dict(law="none", speed=True), "Chuman": dict(law="human", density=True, speed=True), "Crat": dict(law="rat", density=True, speed=True),
    "BChuman": dict(trains=True, law="human", density=True, speed=True), "BCrat": dict(trains=True, law="rat", density=True, speed=True),
    "BCrefit": dict(trains=True, law="rat_refit", density=True, speed=True),
    "F_A0": dict(drop_nfl=True), "F_BChuman": dict(trains=True, law="human", density=True, speed=True, drop_nfl=True),
    "Bdens": dict(trains=True, law="human", density=True),
    # the looks of a lumen: one per 5 um of its height and at least one (a capillary has one, not 2.3)
    "L": dict(looks="height"), "LB": dict(looks="height", trains=True), "LBChuman": dict(looks="height", trains=True, law="human", density=True, speed=True),
    "LBCrat": dict(looks="height", trains=True, law="rat", density=True, speed=True), "LChuman": dict(looks="height", law="human", density=True, speed=True),
    # the same with Su's overlap constant on every device (0.32) in place of the fitted start values of Triton and PLEX Elite
    "L32": dict(looks="height", overlap_b=0.32), "LB32": dict(looks="height", trains=True, overlap_b=0.32), "LBChuman32": dict(looks="height", trains=True, law="human", density=True, speed=True, overlap_b=0.32),
    # the law of a look: that of the decorrelation estimate of the device's pairs of repeats (Weibull pairs), at the CV of the specification
    "W": dict(family="estimator"), "WL": dict(family="estimator", looks="height"), "WLB": dict(family="estimator", looks="height", trains=True),
    "WLBChuman": dict(family="estimator", looks="height", trains=True, law="human", density=True, speed=True),
    "WLBCrat": dict(family="estimator", looks="height", trains=True, law="rat", density=True, speed=True),
    "WL32": dict(family="estimator", looks="height", overlap_b=0.32), "WLB32": dict(family="estimator", looks="height", trains=True, overlap_b=0.32),
    "WLBChuman32": dict(family="estimator", looks="height", trains=True, law="human", density=True, speed=True, overlap_b=0.32),
    "X_WLB": dict(family="estimator", looks="height", trains=True, drawn="no_cross"), "F_WLB": dict(family="estimator", looks="height", trains=True, drawn="no_nfl"),
    "T60_WLB": dict(family="estimator", looks="height", trains=True, drawn="thin60"), "T60F_WLB": dict(family="estimator", looks="height", trains=True, drawn="thin60+no_nfl"),
    "T40F_WLB": dict(family="estimator", looks="height", trains=True, drawn="thin40+no_nfl"),
    # the same law at the CV of four independent bands: 0.60 for one pair of repeats (AngioVue), 0.35 for three (Triton, PLEX Elite)
    "V": dict(family="estimator", cv4=True), "VL": dict(family="estimator", cv4=True, looks="height"), "VLB": dict(family="estimator", cv4=True, looks="height", trains=True),
    "VLBChuman": dict(family="estimator", cv4=True, looks="height", trains=True, law="human", density=True, speed=True),
    "VLBCrat": dict(family="estimator", cv4=True, looks="height", trains=True, law="rat", density=True, speed=True),
    "VLChuman": dict(family="estimator", cv4=True, looks="height", law="human", density=True, speed=True),
    "VL32": dict(family="estimator", cv4=True, looks="height", overlap_b=0.32), "VLB32": dict(family="estimator", cv4=True, looks="height", trains=True, overlap_b=0.32),
    "VLBChuman32": dict(family="estimator", cv4=True, looks="height", trains=True, law="human", density=True, speed=True, overlap_b=0.32),
    "X_VLB": dict(family="estimator", cv4=True, looks="height", trains=True, drawn="no_cross"), "F_VLB": dict(family="estimator", cv4=True, looks="height", trains=True, drawn="no_nfl"),
    "T60_VLB": dict(family="estimator", cv4=True, looks="height", trains=True, drawn="thin60"), "T60F_VLB": dict(family="estimator", cv4=True, looks="height", trains=True, drawn="thin60+no_nfl"),
    "T40F_VLB": dict(family="estimator", cv4=True, looks="height", trains=True, drawn="thin40+no_nfl"),
    # probes of the drawn vessels of intermediate calibre (13:50): those thinner than 12 / 20 um left out, alone and with a thinned bed
    "D12_VLB": dict(family="estimator", cv4=True, looks="height", trains=True, drawn="drawnlt12"), "D20_VLB": dict(family="estimator", cv4=True, looks="height", trains=True, drawn="drawnlt20"),
    "T40FD20_VLB": dict(family="estimator", cv4=True, looks="height", trains=True, drawn="thin40+no_nfl+drawnlt20"), "T60FD20_VLB": dict(family="estimator", cv4=True, looks="height", trains=True, drawn="thin60+no_nfl+drawnlt20"),
    "FD20_VLB": dict(family="estimator", cv4=True, looks="height", trains=True, drawn="no_nfl+drawnlt20"),
    "FD12_VLB": dict(family="estimator", cv4=True, looks="height", trains=True, drawn="no_nfl+drawnlt12"), "FD15_VLB": dict(family="estimator", cv4=True, looks="height", trains=True, drawn="no_nfl+drawnlt15"),
    "F_VL": dict(family="estimator", cv4=True, looks="height", drawn="no_nfl"),
    # probe of the composition of the deep slab (3.9): the left-over of the projection adds to the flow in situ
    "VLBR": dict(family="estimator", cv4=True, looks="height", trains=True, residue_adds=True), "VLR": dict(family="estimator", cv4=True, looks="height", residue_adds=True),
    # probes of the deep slab: its two beds thinned
    "TD90_VLB": dict(family="estimator", cv4=True, looks="height", trains=True, drawn="thind90"), "TD80_VLB": dict(family="estimator", cv4=True, looks="height", trains=True, drawn="thind80"),
    # the drawn vessels under 20 um left out under each instrument model (what the network alone carries)
    "D20_A0": dict(drawn="drawnlt20"), "D20_L": dict(looks="height", drawn="drawnlt20"), "D20_VL": dict(family="estimator", cv4=True, looks="height", drawn="drawnlt20"),
    "FD20_VL": dict(family="estimator", cv4=True, looks="height", drawn="no_nfl+drawnlt20"), "FD12_VL": dict(family="estimator", cv4=True, looks="height", drawn="no_nfl+drawnlt12"),
    "FD20_A0": dict(drawn="no_nfl+drawnlt20"), "D15_VL": dict(family="estimator", cv4=True, looks="height", drawn="drawnlt15"), "D12_VL": dict(family="estimator", cv4=True, looks="height", drawn="drawnlt12"),
    # the same law at another CV of a look (a fit of the device: Triton's grain and beading are both 13 % short at 0.35)
    "VL40": dict(family="estimator", cv=0.40, looks="height"), "FD15_VL40": dict(family="estimator", cv=0.40, looks="height", drawn="no_nfl+drawnlt15"),
    "FD15_VL50": dict(family="estimator", cv=0.50, looks="height", drawn="no_nfl+drawnlt15"),
    "FD15_VL": dict(family="estimator", cv4=True, looks="height", drawn="no_nfl+drawnlt15"), "FD15_A0": dict(drawn="no_nfl+drawnlt15"), "FD15_L": dict(looks="height", drawn="no_nfl+drawnlt15"),
    # the network with less in its superficial slab (what is not drawn carries no flow of its own here: probes, not designs)
    "X_A0": dict(drawn="no_cross"), "X_LB": dict(looks="height", trains=True, drawn="no_cross"), "XF_LB": dict(looks="height", trains=True, drawn="no_cross+no_nfl"),
    "T60_A0": dict(drawn="thin60"), "T60_LB": dict(looks="height", trains=True, drawn="thin60"), "T40F_LB": dict(looks="height", trains=True, drawn="thin40+no_nfl"), "T60F_LB": dict(looks="height", trains=True, drawn="thin60+no_nfl"),
    "F_LB": dict(looks="height", trains=True, drop_nfl=True), "F_LBChuman": dict(looks="height", trains=True, law="human", density=True, speed=True, drop_nfl=True),
}
CV4 = {"angiovue_3mm": 0.60, "triton_3mm": 0.35, "plex_3mm": 0.35}  # mc_family.py: 0.60 (one pair, four bands), 0.35 (three pairs)
PAIRED = ("FD15_VL", "FD15_VLB", "D20_VL") + ("VL", "VLB", "VLBChuman", "VLB32", "VLBChuman32") + ("A0", "B", "BChuman", "Chuman", "L", "LB", "LBChuman", "L32", "LB32", "LBChuman32", "WL", "WLB", "WLBChuman", "WLB32", "WLBChuman32")
WITH_ALL = ("VL", "FD15_VL", "FD15_VLB", "D20_VL", "FD20_VL") + ("VLB", "VLBChuman", "VLB32", "VLBChuman32") + ("A0", "LB", "LBChuman", "LBChuman32", "WLB", "WLBChuman", "WLB32", "WLBChuman32")
JUDGE_KEYS = ("V", "ridge_brightness_rel", "ridge_brightness_p10_rel", "ridge_brightness_p90_rel", "ridge_beading_cv", "ridge_beading_r1", "wide_grain_cv", "grey_p50_rel", "grey_p99", "density", "skeleton_mm_per_mm2", "ridge_gap_rel", "ridge_fwhm_um", "wide_fwhm_um", "grey_black_share", "zone_mean_rel", "zone_sd_rel", "zone_black_share")


def flow_inputs(scene: cmx.Scene, arcs: dict, law: str) -> dict:
    """Per vessel: cells per length relative to the mean capillary of the field, and the speed of the red
    cells (mm/s, signed along the walk of the vessel) scaled so that the median capillary runs at 1.3 mm/s."""
    data = np.load(FLOW / f"{scene.net}__{law}.npz")
    seg = scene.segments
    assert np.array_equal(data["vessel"], arcs["vessel"]), "the vessels of the flow file are not those of the scene"
    vessel = arcs["vessel"]
    inside = vessel >= 0
    length = arcs["length_mm"]
    radius = seg["radius"].to_numpy(float)
    xyz = scene.nodes[["x", "y"]].to_numpy(float)
    mid = 0.5 * (xyz[seg["a"].to_numpy()] + xyz[seg["b"].to_numpy()])
    roles = scene.meta["roles"]
    cap = np.isin(seg["role"].to_numpy(), [i for i, r in enumerate(roles) if r in CAPILLARY_ROLES]) & inside & (np.abs(mid[:, 0]) <= 1.5) & (np.abs(mid[:, 1]) <= 1.5) & np.isfinite(data["tube"])
    line = np.nan_to_num(data["tube"].astype(float)) * radius**2
    mean_line = float((line[cap] * length[cap]).sum() / length[cap].sum())
    nv = len(arcs["vessel_length_mm"])
    vlen = np.bincount(vessel[inside], weights=length[inside], minlength=nv)
    density = np.bincount(vessel[inside], weights=(line * length)[inside], minlength=nv) / np.maximum(vlen, 1e-12) / mean_line
    signed = np.nan_to_num(data["speed_red"].astype(float)) * np.sign(np.nan_to_num(data["flow"])) * np.where(arcs["forward"], 1.0, -1.0)
    speed = np.bincount(vessel[inside], weights=(signed * length)[inside], minlength=nv) / np.maximum(vlen, 1e-12)
    order = np.argsort(np.abs(data["speed_red"][cap]))
    cum = np.cumsum(length[cap][order])
    median = float(np.abs(data["speed_red"][cap])[order][np.searchsorted(cum, 0.5 * cum[-1])])
    return {"density": density, "speed": speed * (cmx.V_PUBLISHED / median), "speed_scale": cmx.V_PUBLISHED / median, "median_speed_as_solved": median}


def nfl_bed(scene: cmx.Scene) -> np.ndarray:
    """Segments that are drawn when the bed of the nerve fibre layer is left out."""
    seg = scene.segments
    return ~((seg["bed"].to_numpy() == 0) & (seg["role"].to_numpy() != 0))


def thinned(scene: cmx.Scene, arcs: dict, keep_share: float, beds: tuple = (1,)) -> np.ndarray:
    """Segments that are drawn when only `keep_share` of the capillary vessels of the beds `beds` are kept:
    whole vessels between junctions are taken out at random (one stream per network), then every vessel
    that is left with a free end is taken out too, again and again, so that no blind end stays. Vessels at
    a node where a drawn vessel or the boundary of the flow system hangs keep that end."""
    seg = scene.segments
    vessel = arcs["vessel"]
    nv = len(arcs["vessel_length_mm"])
    inside = vessel >= 0
    roles = scene.meta["roles"]
    cap = np.isin(seg["role"].to_numpy(), [i for i, r in enumerate(roles) if r in CAPILLARY_ROLES]) & np.isin(seg["bed"].to_numpy(), beds)
    cap_vessel = np.bincount(vessel[inside], weights=cap[inside].astype(float), minlength=nv) > 0.5 * np.bincount(vessel[inside], minlength=nv)
    rng = np.random.default_rng([sum(map(ord, scene.net)), 77])
    alive = ~(cap_vessel & (rng.random(nv) > keep_share))
    n = len(scene.nodes)
    anchored = arcs["open_node"].copy()
    tree = seg["role"].to_numpy() == 0
    anchored[seg["a"].to_numpy()[tree]] = True
    anchored[seg["b"].to_numpy()[tree]] = True
    e0, e1 = arcs["end0"], arcs["end1"]
    while True:
        degree = np.bincount(e0[alive], minlength=n) + np.bincount(e1[alive], minlength=n)
        blind = alive & cap_vessel & (((degree[e0] == 1) & ~anchored[e0]) | ((degree[e1] == 1) & ~anchored[e1]))
        if not blind.any():
            break
        alive &= ~blind
    drawn = np.ones(len(seg), bool)
    drawn[inside] = alive[vessel[inside]]
    return drawn


def cross_links(scene: cmx.Scene) -> np.ndarray:
    """Segments that are drawn when the cross-links of the design are left out (lobules only)."""
    path = NETS / f"{scene.net}_cross.npy"
    return ~np.load(path) if path.exists() else None


def drawn_mask(scene: cmx.Scene, arcs: dict, what: str | None):
    if not what:
        return None
    mask = np.ones(len(scene.segments), bool)
    for part in what.split("+"):
        if part == "no_nfl":
            mask &= nfl_bed(scene)
        elif part == "no_cross":
            m = cross_links(scene)
            if m is None:
                return "skip"
            mask &= m
        elif part.startswith("thind"):  # the two deep beds thinned (the draw, then the cascade of blind ends)
            mask &= thinned(scene, arcs, int(part[5:]) / 100.0, beds=(2, 3))
        elif part.startswith("thin"):
            mask &= thinned(scene, arcs, int(part[4:]) / 100.0)
        elif part.startswith("drawnlt"):  # drawn vessels (the trees of the eye) thinner than so many um are left out
            seg = scene.segments
            mask &= ~((seg["role"].to_numpy() == 0) & (2000.0 * seg["radius"].to_numpy(float) < float(part[7:])))
    return mask


def judge(pics: dict, scene: cmx.Scene) -> dict:
    try:
        m = mr.measure_scan({k: v.astype(np.float32) for k, v in pics.items()}, scene.dev.pitch_um, scene.device)
    except Exception as error:  # the judge's rules can fail on a picture without wide vessels
        return {slab: {"judge_failed": repr(error)} for slab in pics}
    return {slab: {f"judge_{k}": (float(v[k]) if v.get(k) is not None else None) for k in JUDGE_KEYS if k in v} for slab, v in m.items()}


def done(path: Path, key: tuple) -> bool:
    if not path.exists():
        return False
    for line in path.read_text().splitlines():
        r = json.loads(line)
        if (r["variant"], r["net"]) == key and r.get("last"):
            return True
    return False


def main() -> None:
    args = [a for a in sys.argv[1:] if "=" not in a]
    opts = {a.split("=")[0]: a.split("=")[1] for a in sys.argv[1:] if "=" in a}
    device, net, variants = args[0], args[1], args[2:] or list(VARIANTS)
    only_pictures = int(opts.get("seeds", 0))
    OUT.mkdir(exist_ok=True)
    rows_path, pairs_path = OUT / f"models__{device}.jsonl", OUT / f"pairs__{device}.jsonl"
    if only_pictures:
        todo = [v for v in variants if not all((RENDERS / device / v / f"{net}__s{s}__superficial.png").exists() for s in range(1, only_pictures + 1))]
    else:
        todo = [v for v in variants if not done(rows_path, (v, net))]
    if not todo:
        print(f"{device} {net}: nothing to do")
        return
    start = time.time()
    scene = cmx.Scene(net, device, NETS)
    arcs = rbc.arcs(scene.nodes, scene.segments)
    scene.set_vessels(arcs)
    um = pc.rd.UM[device]
    print(f"{device} {net}: scene in {time.time() - start:.0f} s ({scene.dev.cells} cells, {len(scene.e_idx) / 1e6:.1f} M entries)", flush=True)
    flows: dict = {}
    for variant in todo:
        t0 = time.time()
        spec = VARIANTS[variant]
        law = spec.get("law")
        if law and law not in flows:
            flows[law] = flow_inputs(scene, arcs, law)
        mask = drawn_mask(scene, arcs, "no_nfl" if spec.get("drop_nfl") else spec.get("drawn"))
        if isinstance(mask, str):
            print(f"   {variant}: not for this design", flush=True)
            continue
        scene.set_drawn(mask)
        scene.residue_adds = bool(spec.get("residue_adds"))
        kwargs = dict(trains=bool(spec.get("trains")), noise=spec.get("noise", True), fill_reference=spec.get("fill_reference"),
                      density_vessel=flows[law]["density"] if spec.get("density") else None, speed_vessel=flows[law]["speed"] if spec.get("speed") else None,
                      looks=spec.get("looks", "spec"), overlap_b=spec.get("overlap_b"), family=spec.get("family", "lognormal"),
                      speckle_cv=(CV4[device] if spec.get("cv4") else spec.get("cv")))
        folder = RENDERS / device / variant
        folder.mkdir(parents=True, exist_ok=True)
        paired = variant in PAIRED and opts.get("pairs", "1") != "0"
        seeds = range(1, only_pictures + 1) if only_pictures else ((1, 2) if paired else (1,))
        shots = {}
        for seed in seeds:
            if only_pictures and (folder / f"{net}__s{seed}__superficial.png").exists():
                continue
            pics, extra = scene.acquire(seed, **kwargs)
            shots[seed] = pics
            for slab, img in pics.items():
                Image.fromarray(img).save(folder / f"{net}__s{seed}__{slab}.png")
        t_render = time.time() - t0
        if only_pictures:
            print(f"   {variant}: pictures of seeds 1 to {only_pictures}, {t_render:.0f} s", flush=True)
            continue
        slabs = ("superficial", "deep", "all") if variant in WITH_ALL else ("superficial", "deep")
        pictures = {slab: shots[1][slab] for slab in slabs}
        results, reg = rm.measure_scan(pictures, um, device)
        judged = judge(pictures, scene)
        base = {"variant": variant, "net": net, "design": net.split("_")[0], "eye": net.split("_")[1], "device": device, "seed": 1, "render_seconds": round(t_render / len(seeds), 1)}
        if law:
            base["speed_scale"] = flows[law]["speed_scale"]
        with rows_path.open("a") as handle:
            for i, (slab, m) in enumerate(results.items()):
                more = rb.spread_of(pictures[slab], um, reg["ring"])
                handle.write(json.dumps({**base, "slab": slab, **m, **{k: v for k, v in more.items() if k.startswith(("spread_", "strand_"))}, **judged.get(slab, {}), "last": i == len(results) - 1}, default=float) + "\n")
        if paired:
            a = {slab: shots[1][slab] for slab in ("superficial", "deep")}
            b = {slab: shots[2][slab] for slab in ("superficial", "deep")}
            pair = rp.one_pair(a, b, um, um, device, None, average=True)
            with pairs_path.open("a") as handle:
                for slab, entry in pair.items():
                    entry["local"] = pl.local(np.asarray(a[slab], float), np.asarray(b[slab], float), um, reg["ring"])
                    handle.write(json.dumps({**base, "slab": slab, **entry}, default=float) + "\n")
        sup = results["superficial"]
        cut15 = sup.get("cut_for_15mm")
        print(f"   {variant}: render {t_render / len(seeds):.0f} s per acquisition, all {time.time() - t0:.0f} s | sup: cut for 15 mm {cut15 if cut15 is None else round(cut15, 3)}, rater {sup['cc_rater_rule']:.3f}, bead {sup.get('bead_cv', float('nan')):.3f}, judge ridges {judged['superficial'].get('judge_ridge_brightness_rel')}, grain {judged['superficial'].get('judge_wide_grain_cv')}", flush=True)
    print(f"{device} {net}: done in {time.time() - start:.0f} s")


if __name__ == "__main__":
    main()
