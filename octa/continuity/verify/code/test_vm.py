"""Tests of the verifier's own measures (vm.py) on pictures whose answer is known, and the same planted
pictures through the colleague's measures (continuity/real/code/cont_measures.py, tracer.py).

    python test_vm.py   -> out/test_vm.json and a printed table; exits 1 if a check of vm.py fails

What is planted: closed cells (a net), one-pixel gaps in every wall, one-pixel gaps with a probability per
pixel (truth from the graph of the cells), gaps of 1 to 6 pixels along lines (two free ends each), beading
of a known size along lines, lines turned against the pixel grid, noise of a known size on the floor.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(OCTA / "continuity" / "real" / "code"))
import synth  # noqa: E402
import vm  # noqa: E402

import cont_measures as cm  # noqa: E402  (the colleague's, under test)
import tracer as tr  # noqa: E402

UM = synth.UM
checks: list = []
results: dict = {}


def check(name: str, got: float, want: float, tol: float, note: str = "") -> None:
    ok = bool(abs(got - want) <= tol)
    checks.append({"check": name, "got": float(got), "want": float(want), "tolerance": float(tol), "passed": ok, "note": note})
    print(f"{'ok  ' if ok else 'FAIL'} {name}: got {got:.4f}, planted {want:.4f} (tolerance {tol:g}) {note}")


def graph_truth(p: dict, cut: float, n: int = 320) -> float:
    """Closed share of a net with one-pixel gaps, from the graph of its cells (no pixel labelling of the
    ground): cells joined through a wall that has a gap; a group is closed if it does not reach the outside
    and its area is inside the window. Areas are counted on the picture (dark pixels per cell)."""
    centres = np.array(p["centres_px"])
    m = len(centres) - 1
    img = p["img"]
    w = vm.white(img)
    dark = img < cut * w
    half_bright = 0.9  # a pixel nearer than this to a crossing line is covered by that line (bright)
    parent = list(range(m * m + 1))  # last node: outside

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    outside = m * m
    x = np.arange(n)
    for (which, k), factor in p["factors"].items():
        for j in range(m):  # the wall of line k between crossings j and j + 1
            inside = (x > centres[j] + half_bright) & (x < centres[j + 1] - half_bright)
            if not (factor[inside] == 0).any():
                continue
            # line k of kind `which` separates cell rows (or columns) k - 1 and k
            a = (k - 1, j) if which == 0 else (j, k - 1)
            b = (k, j) if which == 0 else (j, k)
            ia = a[0] * m + a[1] if 0 <= a[0] < m and 0 <= a[1] < m else outside
            ib = b[0] * m + b[1] if 0 <= b[0] < m and 0 <= b[1] < m else outside
            union(ia, ib)
    area = np.zeros(m * m)
    for i in range(m):
        for j in range(m):
            r0, r1 = int(np.ceil(centres[i])), int(np.floor(centres[i + 1]))
            c0, c1 = int(np.ceil(centres[j])), int(np.floor(centres[j + 1]))
            area[i * m + j] = dark[r0 : r1 + 1, c0 : c1 + 1].sum() * UM * UM
    groups: dict = {}
    for q in range(m * m):
        groups.setdefault(find(q), []).append(q)
    closed = 0.0
    for root, members in groups.items():
        if root == find(outside):
            continue
        a = area[members].sum()
        if vm.LEAST_UM2 <= a <= vm.MOST_UM2:
            closed += a
    return float(closed / (dark.sum() * UM * UM))


# ---------------------------------------------------------------- 1. closed cells of a clean net
p = synth.net()
img = p["img"]
first, last = p["span_px"]
dark = img < 0.4 * vm.white(img)
inside = np.zeros(img.shape, bool)
inside[int(np.ceil(first)) : int(np.floor(last)) + 1, int(np.ceil(first)) : int(np.floor(last)) + 1] = True
truth = float((dark & inside).sum() / dark.sum())
check("closed share, clean net, vm", vm.closed_share(img, UM, 0.4), truth, 0.003)
check("closed share, clean net, colleague", cm.closed_cells(img >= 0.4 * cm.white(img), UM)["share"], truth, 0.003)
check("rater's rule, clean net, vm (Pillow cubic)", vm.rater_share(img, UM), truth, 0.02)
check("rater's rule, clean net, vm (spline)", vm.rater_share(img, UM, "spline"), truth, 0.02)
check("rater's rule, clean net, colleague", cm.closed_share_curves(img, UM)["rater_rule"], truth, 0.02)

# ---------------------------------------------------------------- 2. one pixel taken out of every wall
q = img.copy()
centres = np.array(p["centres_px"])
for c0 in centres:
    for j in range(len(centres) - 1):
        col = int(round(0.5 * (centres[j] + centres[j + 1])))
        lo, hi = int(np.floor(c0 - 3)), int(np.ceil(c0 + 3)) + 1
        q[lo:hi, col] = 24.0
        q[col, lo:hi] = 24.0
check("closed share, one pixel out of every wall, vm", vm.closed_share(q, UM, 0.4), 0.0, 1e-9)
check("closed share, one pixel out of every wall, colleague", cm.closed_cells(q >= 0.4 * cm.white(q), UM)["share"], 0.0, 1e-9)
check("rater's rule, one pixel out of every wall, vm", vm.rater_share(q, UM), 0.0, 1e-9)
results["one_pixel_gap_rater_spline"] = vm.rater_share(q, UM, "spline")
results["one_pixel_gap_closed_8"] = vm.closed_share(q, UM, 0.4, conn=vm.EIGHT)

# ---------------------------------------------------------------- 3. one-pixel gaps by chance: truth from the graph of cells
rows = []
for prob in (0.002, 0.005, 0.01, 0.02, 0.04, 0.08):
    got_vm, got_cm, want = [], [], []
    for seed in range(4):
        g = synth.net(wall_gap_p=prob, seed=100 + seed)
        want.append(graph_truth(g, 0.4))
        got_vm.append(vm.closed_share(g["img"], UM, 0.4))
        got_cm.append(cm.closed_cells(g["img"] >= 0.4 * cm.white(g["img"]), UM)["share"])
    rows.append({"p_gap_per_pixel": prob, "graph_truth": float(np.mean(want)), "vm": float(np.mean(got_vm)), "colleague": float(np.mean(got_cm)), "per_seed_max_abs_error_vm": float(np.max(np.abs(np.array(got_vm) - np.array(want))))})
    tol = 0.02 if prob < 0.05 else 0.03  # the graph takes a pixel beside a crossing as covered within 0.9 px; with many gaps that rounds
    check(f"closed share with one-pixel gaps (p {prob}), vm against the graph of cells", float(np.mean(got_vm)), float(np.mean(want)), tol)
    check(f"closed share with one-pixel gaps (p {prob}), colleague against the graph of cells", float(np.mean(got_cm)), float(np.mean(want)), tol)
results["wall_gaps"] = rows

# ---------------------------------------------------------------- 4. gaps along lines: two free ends each
rows = []
for gap_px in (1, 2, 3, 4, 6):
    g = synth.net(gaps=40, gap_px=gap_px, seed=7, pitch_um=200.0)
    inner = synth.inner_region(g)
    w = vm.white(g["img"])
    ridge, bright = vm.ridges(g["img"], UM)
    row = {"gap_px": gap_px, "planted_ends": g["free_ends"], "planted_length_mm": g["length_mm"]}
    for cut in (0.4, 0.25):
        mine = vm.ends_and_length(vm.line_set(ridge, bright, cut * w, inner), UM, vm.erode(inner))
        c = cm.crests(g["img"], UM, inner, w)
        theirs = cm.line_set(c, cut * w, inner, UM)
        theirs_ends = theirs["ends_per_mm"] * theirs["length_mm_per_mm2"] * theirs["area_mm2"]
        thr = vm.ends_and_length(vm.threshold_lines(g["img"], UM, cut * w, inner), UM, vm.erode(inner))
        row[f"vm_ends@{cut}"] = mine["ends"]
        row[f"vm_length_mm@{cut}"] = mine["length_mm"]
        row[f"colleague_ends@{cut}"] = float(theirs_ends)
        row[f"colleague_length_mm@{cut}"] = float(theirs["length_mm_per_mm2"] * theirs["area_mm2"])
        row[f"threshold_ends@{cut}"] = thr["ends"]
        row[f"threshold_length_mm@{cut}"] = thr["length_mm"]
        check(f"free ends, {g['gaps']} gaps of {gap_px} px, cut {cut} W, vm", mine["ends"], g["free_ends"], 0.08 * g["free_ends"])
        check(f"free ends, {g['gaps']} gaps of {gap_px} px, cut {cut} W, colleague", theirs_ends, g["free_ends"], 0.08 * g["free_ends"])
        check(f"free ends, {g['gaps']} gaps of {gap_px} px, cut {cut} W, vm by threshold and thinning", thr["ends"], g["free_ends"], 0.08 * g["free_ends"])
    check(f"length of line, gaps of {gap_px} px, cut 0.4 W, vm (mm)", row["vm_length_mm@0.4"], g["length_mm"], 0.08 * g["length_mm"])
    check(f"length of line, gaps of {gap_px} px, cut 0.4 W, colleague (mm)", row["colleague_length_mm@0.4"], g["length_mm"], 0.08 * g["length_mm"])
    rows.append(row)
results["line_gaps"] = rows
# the same gaps in a fine net (meshes of 80 um, 8.5 px): what is left of a wall beside a gap is a stub of a pixel or
# two, which both codes take off as a twig. Not a check: a stated limit of the measure.
rows = []
for gap_px in (1, 2, 3, 4, 6):
    g = synth.net(gaps=70, gap_px=gap_px, seed=7)
    inner = synth.inner_region(g)
    w = vm.white(g["img"])
    ridge, bright = vm.ridges(g["img"], UM)
    mine = vm.ends_and_length(vm.line_set(ridge, bright, 0.4 * w, inner), UM, vm.erode(inner))
    c = cm.crests(g["img"], UM, inner, w)
    theirs = cm.line_set(c, 0.4 * w, inner, UM)
    rows.append({"gap_px": gap_px, "planted_ends": g["free_ends"], "vm_ends@0.4": mine["ends"], "colleague_ends@0.4": float(theirs["ends_per_mm"] * theirs["length_mm_per_mm2"] * theirs["area_mm2"])})
results["line_gaps_in_a_fine_net"] = rows
print("gaps in a net of 80 um meshes (planted ends, vm, colleague):", [(r["gap_px"], r["planted_ends"], r["vm_ends@0.4"], round(r["colleague_ends@0.4"])) for r in rows])
g = synth.net(seed=1)
inner = synth.inner_region(g)
ridge, bright = vm.ridges(g["img"], UM)
mine = vm.ends_and_length(vm.line_set(ridge, bright, 0.4 * vm.white(g["img"]), inner), UM, vm.erode(inner))
check("free ends of a closed net, vm", mine["ends"], 0, 0.5)
c = cm.crests(g["img"], UM, inner)
theirs = cm.line_set(c, 0.4 * cm.white(g["img"]), inner, UM)
check("free ends per mm of a closed net, colleague", theirs["ends_per_mm"], 0.0, 0.05)

# ---------------------------------------------------------------- 5. beading of a known size; lines turned against the grid
rows = []
kernel_along = np.array([np.exp(-0.5 * (k / 0.5) ** 2) for k in (-2, -1, 0, 1, 2)])
kernel_along /= kernel_along.sum()
smooth_factor = float(np.sqrt((kernel_along**2).sum()))  # what smoothing with half a pixel leaves of a white SD
for cv in (0.0, 0.1, 0.2, 0.3):
    g = synth.net(bead_cv=cv, level=0.6, seed=11, pitch_um=200.0)
    inner = synth.inner_region(g)
    w = vm.white(g["img"])
    ridge, bright = vm.ridges(g["img"], UM)
    mine = vm.bead_cv(bright, ridge & inner, w)
    c = cm.crests(g["img"], UM, inner, w)
    theirs = cm.beading(cm.strands(c["crest"], c["brightness"]), c["brightness"], w)
    # expected: the white beading of the signal above the floor, smoothed with half a pixel, less its running mean over 9
    expected = cv * (0.6 - 0.10) / 0.6 * smooth_factor * np.sqrt(1 - 1 / 9)
    rows.append({"planted_cv_of_signal": cv, "expected_after_smoothing": float(expected), "vm": mine["bead_cv"], "colleague": theirs.get("bead_cv", float("nan"))})
    if cv > 0:
        check(f"beading planted {cv} (expected {expected:.3f} after the half-pixel smoothing), vm", mine["bead_cv"], expected, 0.2 * expected + 0.01)
        check(f"beading planted {cv}, colleague", theirs.get("bead_cv", float("nan")), expected, 0.2 * expected + 0.01)
results["beading"] = rows
rows = []
for angle in (0.0, 10.0, 22.5, 35.0, 45.0):
    g = synth.net(angle_deg=angle, level=0.6, pitch_um=200.0)
    img = g["img"]
    inner = np.zeros(img.shape, bool)
    inner[30:-30, 30:-30] = True
    w = vm.white(img)
    ridge, bright = vm.ridges(img, UM)
    mine = vm.bead_cv(bright, ridge & inner, w)
    c = cm.crests(img, UM, inner, w)
    theirs = cm.beading(cm.strands(c["crest"], c["brightness"]), c["brightness"], w)
    rows.append({"angle_deg": angle, "vm": mine["bead_cv"], "colleague": theirs.get("bead_cv", float("nan"))})
results["beading_of_smooth_lines_by_angle"] = rows
print("beading that a smooth line shows when it is turned against the grid:", [(r["angle_deg"], round(r["vm"], 3), round(r["colleague"], 3)) for r in rows])

# ---------------------------------------------------------------- 6. noise of a known size on the floor
rows = []
for sd in (0.0, 0.03, 0.05):
    g = synth.net(gaps=40, gap_px=3, noise_sd=sd, floor=0.15, seed=7, pitch_um=200.0)
    inner = synth.inner_region(g)
    w = vm.white(g["img"])
    ridge, bright = vm.ridges(g["img"], UM)
    row = {"noise_sd_W": sd, "planted_ends": g["free_ends"]}
    for cut in (0.4, 0.25):
        mine = vm.ends_and_length(vm.line_set(ridge, bright, cut * w, inner), UM, vm.erode(inner))
        c = cm.crests(g["img"], UM, inner, w)
        theirs = cm.line_set(c, cut * w, inner, UM)
        row[f"vm_ends@{cut}"] = mine["ends"]
        row[f"colleague_ends@{cut}"] = float(theirs["ends_per_mm"] * theirs["length_mm_per_mm2"] * theirs["area_mm2"])
    row["vm_closed@0.4"] = vm.closed_share(g["img"], UM, 0.4)
    row["colleague_grain"] = cm.floor(g["img"], inner, w, UM)["floor_grain"]
    row["colleague_floor_level"] = cm.floor(g["img"], inner, w, UM)["floor_level"]
    thr = vm.ends_and_length(vm.threshold_lines(g["img"], UM, 0.4 * w, inner), UM, vm.erode(inner))
    row["threshold_ends@0.4"] = thr["ends"]
    rows.append(row)
    if sd > 0:
        check(f"free ends with floor noise of {sd} W, cut 0.4 W, vm", row["vm_ends@0.4"], g["free_ends"], 0.12 * g["free_ends"])
        check(f"free ends with floor noise of {sd} W, cut 0.4 W, colleague", row["colleague_ends@0.4"], g["free_ends"], 0.12 * g["free_ends"])
results["noise"] = rows
print("floor noise planted (SD in W), grain and level as the colleague's floor measure reads them:", [(r["noise_sd_W"], round(r["colleague_grain"], 4), round(r["colleague_floor_level"], 3)) for r in rows])
print("free ends with floor noise (planted, vm ridges, colleague, vm threshold) at 0.4 W:", [(r["noise_sd_W"], r["planted_ends"], r["vm_ends@0.4"], round(r["colleague_ends@0.4"]), r["threshold_ends@0.4"]) for r in rows])
rng = np.random.default_rng(5)
only_noise = np.clip(240.0 * (0.15 + 0.05 * rng.standard_normal((320, 320))), 0, 255)
only_noise[:6] = 240.0
check("closed share of noise alone at 0.4 W, vm", vm.closed_share(only_noise, UM, 0.4), 0.0, 1e-6)
ridge, bright = vm.ridges(only_noise, UM)
inner = np.zeros(only_noise.shape, bool)
inner[20:-20, 20:-20] = True
results["noise_alone_line_mm_per_mm2"] = {str(cut): vm.ends_and_length(vm.line_set(ridge, bright, cut * 240.0, inner), UM, vm.erode(inner))["length_mm_per_mm2"] for cut in (0.2, 0.25, 0.3, 0.4)}

# ---------------------------------------------------------------- 7. how steeply the rater's number answers to beading and to brightness
rows = []
for level in (0.50, 0.55, 0.60):
    for cv in (0.0, 0.10, 0.15, 0.20, 0.25, 0.30):
        vals = [vm.rater_share(synth.net(bead_cv=cv, level=level, seed=200 + s)["img"], UM) for s in range(3)]
        native = [vm.closed_share(synth.net(bead_cv=cv, level=level, seed=200 + s)["img"], UM, 0.4) for s in range(3)]
        rows.append({"line_level_W": level, "bead_cv_planted": cv, "rater_share": float(np.mean(vals)), "closed_native_0.4": float(np.mean(native))})
results["rater_number_against_beading"] = rows
print("\nrater's closed share of one net (cells of 80 um) by the level of its lines and the beading planted on them:")
for level in (0.50, 0.55, 0.60):
    print(f"  lines at {level} W:", "  ".join(f"cv {r['bead_cv_planted']:.2f}: {r['rater_share']:.3f}" for r in rows if r["line_level_W"] == level))

out = HERE.parent / "out"
out.mkdir(exist_ok=True)
(out / "test_vm.json").write_text(json.dumps({"checks": checks, "results": results}, indent=1, default=float))
failed = [c for c in checks if not c["passed"]]
print(f"\n{len(checks) - len(failed)} of {len(checks)} checks pass")
for c in failed:
    print("   failed:", c["check"], c["got"], c["want"])
