"""Point 1. The line detector of the measures on the superficial picture of plex_3mm_matched, fields with side trees: breaks a picture along the rows with
the events and the drift of the preset (its nominal scan), with the events alone, with the drift alone and at rest; and the events that were drawn.
m1_events.py SCANS EYE [...]"""
from common import *
from vivarium_eye_vessels.vnv.octa_measures import line_events

own = presets.PRESETS["plex_3mm_matched"]
kinds = {
    "events and drift": own,
    "events alone": with_motion(own, drift_um=0.0),
    "drift alone": without_events(own),
    "at rest": with_motion(without_events(own), drift_um=0.0),
}
everything = {kind: [] for kind in kinds}
drawn_in_all = []
for eye in sys.argv[2:]:
    scene = scene_of(load(f"{eye}_f3"), own)
    found, drawn = {kind: [] for kind in kinds}, []
    for seed in range(1, int(sys.argv[1]) + 1):
        for kind, device in kinds.items():
            # the scene is that of the preset: the motion alone differs
            object.__setattr__(scene, "preset", device)
            shot = acq.acquire(scene, seed, Acquisition(), ["superficial"])
            img = shot.images["superficial"].astype(float)
            got = line_events(img, np.ones(img.shape, bool), float(np.percentile(img, 99)))
            found[kind].append([got["breaks"], got["bright"], got["dark"], got["neighbour_correlation_median"]])
            if kind == "events and drift":
                drawn.append(len(shot.record["volumes"][0]["events"]))
    drawn_in_all += drawn
    print(f"eye {eye}: {sys.argv[1]} nominal scans, {np.mean(drawn):.2f} events drawn a scan;", end=" ")
    for kind, rows in found.items():
        everything[kind] += rows
        rows = np.array(rows)
        print(f"{kind}: {rows[:, 0].mean():.2f} breaks a picture ({int(rows[:, 0].sum())} in all);", end=" ")
    print(flush=True)
print(f"together: {len(drawn_in_all)} scans of each kind, {sum(drawn_in_all)} events drawn;", "; ".join(f"{kind}: {np.mean([r[0] for r in rows]):.3f} breaks a picture ({int(sum(r[0] for r in rows))}), correlation of neighbouring rows {np.median([r[3] for r in rows]):.2f}" for kind, rows in everything.items()))
