"""Gaps of a vessel by where it lies between the rows of A-scans, with the numbers of plex_3mm_matched, which are printed: (1) one level capillary, the share
of places in a gap at the A-scan nearest to its axis, on a row and half way between two; (2) a capillary of 5 um at 4 degrees to the rows, what the gaps
leave of its ridge in the mean of 60 scans, and what the labels expect; (3) in fields with side trees, the share at the middle of the capillaries of 6.25 to
6.75 um; (4) the beading of a ridge without speckle and noise. m9_gaps.py EYE [...]"""
from common import *
from octa_helpers import FLAT, PATTERN, network, vessel

small = without_events(presets.preset("plex_3mm_matched", **PATTERN))
print("the numbers:", small.gaps, "beam", small.beam_fwhm_um, "B", small.overlap_b, "smooth_px", small.smooth_px)


def cells_of(tables, device=small):
    scene = sc.build_scene(*tables, FLAT, device, (0.0, 0.0))
    return scene, acq.cells_at_a_scans(scene, small.beam_fwhm_um, 0)


def share(s):
    best = np.zeros(s.signal.shape[1:])
    for m, k in enumerate(s.cells):
        near = [s.lumen[q].astype(float) * s.looks[q] for q in range(len(s.cells)) if abs(int(s.cells[q]) - int(k)) <= 2]
        best = np.where(s.signal[m] >= s.signal.max(axis=0), acq.share_in_gaps(near, small.gaps), best)
    return best


for lumen in (5.0, 6.5, 8.0):
    row = []
    for off in (0.0, 5.0):
        _, s = cells_of(network([vessel((0.0, 0.005 + off / 1000), 0.0, lumen, 52.5)]))
        ridge = s.signal.max(axis=0)[:, 50].argmax()
        row.append(round(float(share(s)[ridge, 50]), 3))
    print(f"1. a level capillary of {lumen} um: share of its places in a gap on a row {row[0]}, half way between two {row[1]}")
scene, s = cells_of(network([vessel((0.0, 0.0), 4.0, 5.0, 52.5)]))
left = np.mean([acq.with_gaps(s, small.gaps, seed, 0).signal.max(axis=0) for seed in range(1, 61)], axis=0)
whole = s.signal.max(axis=0)
ridge, j = whole.argmax(axis=0), np.arange(100)
kept = left[ridge, j] / whole[ridge, j]
with np.errstate(under="ignore"):
    seen = lab._seen(scene, small.beam_fwhm_um, 0)["superficial"][0]
    bare, _ = cells_of(network([vessel((0.0, 0.0), 4.0, 5.0, 52.5)]), dataclasses.replace(small, gaps=None))
    plain = lab._seen(bare, small.beam_fwhm_um, 0)["superficial"][0]
col = np.arange(60, 372)
top = plain.argmax(axis=0)
print(f"2. 5 um at 4 degrees: left of the ridge {np.sort(kept)[:10].mean():.2f} at the worst tenth of the course, {np.sort(kept)[-10:].mean():.2f} at the best; the labels expect {np.mean(seen[top[col], col] / plain[top[col], col]):.2f}; period {0.01 / np.tan(np.radians(4)) * 100:.0f} A-scans")
device = without_events(presets.PRESETS["plex_3mm_matched"])
for eye in sys.argv[1:]:
    scene = scene_of(load(f"{eye}_f3"), device)
    s = acq.cells_at_a_scans(scene, device.beam_fwhm_um, 0)
    pieces = scene.pieces
    a, f, m = scene.grid.a_scans, 4, scene.grid.margin_px
    mid = (pieces.start + pieces.end) / 2 - m
    d = pieces.end - pieces.start
    angle = np.degrees(np.arctan2(np.abs(d[:, 1]), np.abs(d[:, 0])))
    cell = np.floor(pieces.depth_um.mean(axis=1) / 5).astype(int)
    lumen = 2 * pieces.radius_um
    at = {int(k): n for n, k in enumerate(s.cells)}
    i, jj = np.floor(mid[:, 1] / f).astype(int), np.floor(mid[:, 0] / f).astype(int)
    ok = (i > 1) & (i < a - 2) & (jj > 1) & (jj < a - 2) & (pieces.kind == 3) & np.array([k in at for k in cell])
    shares = np.full(len(pieces), np.nan)
    for k, n in at.items():
        of = ok & (cell == k)
        if of.any():
            near = [s.lumen[q].astype(float) * s.looks[q] for q in range(len(s.cells)) if abs(int(s.cells[q]) - k) <= 2]
            shares[of] = acq.share_in_gaps(near, device.gaps)[i[of], jj[of]]
    off_row = np.abs(mid[:, 1] / f - (i + 0.5)) * 10
    of = ok & (lumen >= 6.25) & (lumen < 6.75)
    flat = of & (angle < 20)
    print(f"3. eye {eye}, {of.sum()} pieces of 6.25 to 6.75 um: median share {np.nanmedian(shares[of]):.3f}; within 20 degrees of the rows, 0 to 1 um beside a row {np.nanmedian(shares[flat & (off_row < 1)]):.3f}, 4 to 5 um {np.nanmedian(shares[flat & (off_row >= 4)]):.3f}", flush=True)
tables = network([vessel((0.0, y), 0.0, lumen, 50.0) for y, lumen in ((-0.3, 4.0), (0.0, 5.0), (0.3, 6.5))])
rows = {4.0: 80, 5.0: 50, 6.5: 20}
for tag, one in (("with the gaps", small), ("without them", dataclasses.replace(small, gaps=None))):
    scene = sc.build_scene(*tables, FLAT, one, (0.0, 0.0))
    ridges = {lumen: [] for lumen in rows}
    for seed in range(1, 6):
        shot = acq.acquire(scene, seed, randomise.QUIET, ["superficial"])
        for lumen, row in rows.items():
            ridges[lumen].append(shot.clean["superficial"][row - 3 : row + 3].max(axis=0)[5:-5])
    print(f"4. {tag}: standard deviation of the ridge over its mean, by lumen in um:", {k: round(float(np.std(v) / np.mean(v)), 2) for k, v in ridges.items()})
