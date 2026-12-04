"""Calibration at 2 mm nasal: build the field at (2, 0) and measure the beds in the judge's 1 mm window with the judge's code."""
import sys, json, time, tempfile, os
from pathlib import Path
import numpy as np
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging/anatomy_code")
import netlib as nl
import m1_beds_2mm_nasal as m1
import assemble as A
import interchange as ix
from plan import eye_plan

W = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/work")
TARGET_L = {1: 26.9, 2: 23.6, 3: 21.7}
TARGET_A = {1: 3954, 2: 5424, 3: 6867}


def strands(net, bed):
    """Vessels between junctions of one bed: length and chord (by the link column)."""
    sel = (net.bed == bed) & (net.role != 0)
    link = net.extra["link"][sel]
    a, b = net.a[sel], net.b[sel]
    seg = np.hypot(net.x[a] - net.x[b], net.y[a] - net.y[b])
    order = np.argsort(link, kind="stable")
    link, a, b, seg = link[order], a[order], b[order], seg[order]
    first = np.r_[True, link[1:] != link[:-1]]
    idx = np.cumsum(first) - 1
    length = np.bincount(idx, seg)
    # the two ends of a strand: nodes that occur once among its pieces
    n = idx.max() + 1 if len(idx) else 0
    chord = np.zeros(n)
    nodes = np.r_[a, b]; which = np.r_[idx, idx]
    key = which.astype(np.int64) * (len(net.x) + 1) + nodes
    uniq, counts = np.unique(key, return_counts=True)
    ends = uniq[counts == 1]
    w, nd = ends // (len(net.x) + 1), ends % (len(net.x) + 1)
    o = np.argsort(w, kind="stable"); w, nd = w[o], nd[o]
    two = np.r_[w[1:] == w[:-1], False]
    i0 = np.flatnonzero(two)
    chord[w[i0]] = np.hypot(net.x[nd[i0]] - net.x[nd[i0 + 1]], net.y[nd[i0]] - net.y[nd[i0 + 1]])
    return length, chord


def measure(prefix, design="sprouts", centre=(2.0, 0.0), side=1.0, traits=None):
    net = nl.load(design, "x", prefix=Path(prefix))
    m1.CENTRE = centre
    out = m1.measure(net, side)
    rows = {}
    for b, name in ((1, "superficial"), (2, "intermediate"), (3, "deep")):
        r = out["beds"][name]
        key = "loops_with_drawn_vessels" if b == 1 else "loops"  # as the judge's report reads them
        key_w = "loops_with_drawn_vessels_wall_to_wall_model_lumens" if b == 1 else "loops_wall_to_wall_model_lumens"
        row = dict(L=r["capillaries_by_calibre_mm_per_mm2"], L_all=r["all_vessels_not_drawn_mm_per_mm2"], loops=r[key_w],
                   loops_centre=r[key], lumen=r["lumen_um_capillaries_by_calibre"], art=r["labelled_artery_not_drawn_mm_per_mm2"], ven=r["labelled_vein_not_drawn_mm_per_mm2"])
        share, area = r[key].get("share_of_window_in_closed_loops", 0.0), r[key].get("mean_um2", 0.0)
        row["closed"] = share / max(1.0 - 2.0 * 2e-3 * np.sqrt(area / np.pi), 1e-6)
        if "link" in net.extra and design == "sprouts":
            near = nl.in_box((net.x[net.a] + net.x[net.b]) / 2, (net.y[net.a] + net.y[net.b]) / 2, centre, side)
            length, chord = strands(net, b)
            good = (chord > 0) & (length > 0.02)
            row["strand_mean_um"] = float(1e3 * length[length > 0].mean())
            row["tortuosity"] = float(np.mean(length[good] / chord[good]))
        rows[b] = row
    return rows, out


def show(rows, traits=None, label=""):
    for b in (1, 2, 3):
        r = rows[b]
        f = 1.0 if traits is None else traits["density"] * traits["density_bed"][b]
        lo = r["loops"]
        print(f"{label} bed {b}: L {r['L']:.1f} (all not drawn {r['L_all']:.1f}; A1 {r['art']:.1f}, V1 {r['ven']:.1f}) / trait {f:.3f} = {r['L']/f:.1f} [target {TARGET_L[b]}] | loops wall to wall: mean {lo.get('mean_um2', 0):.0f} [target {TARGET_A[b]}] median {lo.get('median_um2', 0):.0f} cv {lo.get('cv', 0):.2f} n {lo.get('loops_counted', 0)}; between centrelines {r['loops_centre'].get('mean_um2', 0):.0f}; closed {r['closed']:.2f} | lumen {r['lumen']['mean']:.2f} sd {r['lumen']['sd']:.2f}"
              + (f" | strand {r['strand_mean_um']:.0f} um, tortuosity {r['tortuosity']:.3f}" if "tortuosity" in r else ""))


if __name__ == "__main__":
    seed = int(sys.argv[1])
    params = {}
    for item in sys.argv[2:]:
        k, v = item.split("=", 1)
        node = params
        keys = k.split(".")
        for kk in keys[:-1]:
            node = node.setdefault(kk, {})
        node[keys[-1]] = eval(v)
    t0 = time.time()
    prefix = W / "nets" / f"calib_{seed}"
    res = A.make(seed, (2.0, 0.0), 1.6, 0.4, prefix=prefix, params=params)
    t1 = time.time()
    rows, out = measure(prefix)
    show(rows, eye_plan(seed)["traits"], f"seed {seed}")
    print(f"build {t1 - t0:.1f} s, measure {time.time() - t1:.1f} s")
    (W / "nets" / f"calib_{seed}.m1.json").write_text(json.dumps(out, default=float))
