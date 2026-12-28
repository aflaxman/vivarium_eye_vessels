"""truth_counts.py NET.pkl [NET.pkl ...] : what docs/model.md, 13.12 (13.7), says of the truth in depth of fields of 3 mm at the fovea with side
trees: the pieces that no sample line meets, of how many; the share of the voxels on the centre lines that have no lumen, of all and of
those of the intermediate bed. The nets are pickles (nodes, segments, meta, layer grid) of rows_now.py. On the tree of PYTHONPATH."""
import pickle, sys, time
from pathlib import Path
import numpy as np
from vivarium_eye_vessels.octa import presets, truth, tubes

device = presets.PRESETS["plex_3mm_matched"]
rows = []
for name in sys.argv[1:]:
    t = time.time()
    nodes, segments, meta, grid = pickle.loads(Path(name).read_bytes())
    centre = tuple(float(v) for v in meta["field"]["centre"])
    kept = []
    whole = tubes.shares

    def seen(*given, **named):
        made = whole(*given, **named)
        kept.append((len(given[0].radius_um), int(np.asarray(made["pieces_without_a_line"]).ravel()[0])))
        return made

    tubes.shares = seen
    try:
        made = truth.volume(nodes, segments, meta, grid, centre, device.field_mm, device.a_scans)
    finally:
        tubes.shares = whole
    line, lumen = made["centreline"], made["lumen"]
    on = line >= 0
    bed = segments["bed"].to_numpy()[line[on]]
    none = lumen[on] == 0
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    half = device.field_mm / 2
    over = (np.minimum(np.abs(x[a] - centre[0]), np.abs(x[b] - centre[0])) <= half) & (np.minimum(np.abs(y[a] - centre[1]), np.abs(y[b] - centre[1])) <= half)
    row = (Path(name).stem, len(segments), int(over.sum()), kept[0][0], kept[0][1], 100 * none.mean(), 100 * none[bed == 2].mean(), 100 * none[bed == 3].mean(), 2000 * segments["radius"].min())
    rows.append(row)
    print(f"{row[0]}: {row[1]} pieces saved, {row[2]} over the field, {row[3]} asked; no line {row[4]}; on the centre lines without lumen {row[5]:.3f} %, intermediate {row[6]:.3f} %, deep {row[7]:.3f} %; thinnest {row[8]:.2f} um; {time.time() - t:.0f} s", flush=True)
for n, what in ((1, "saved"), (2, "over"), (3, "asked"), (4, "no line"), (5, "all %"), (6, "bed 2 %"), (7, "bed 3 %"), (8, "thinnest")):
    v = [r[n] for r in rows]
    print(f"{what}: {min(v):.6g} to {max(v):.6g}")
