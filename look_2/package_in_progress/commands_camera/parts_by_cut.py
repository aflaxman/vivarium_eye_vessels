"""Into how many parts the centre lines of the superficial slab fall, and how many free ends they have, by where the slab ends: a scan at rest at 300 pixels.
parts_by_cut.py EYE [...]"""
from common import *
from scipy import ndimage

eight = np.ones((3, 3), int)
own = presets.PRESETS["plex_3mm_matched"]
cuts = [("ZEISS_IPL", 0.0), ("IPL_INL", 0.0), ("IPL_INL", -5.0), ("IPL_INL", -10.0), ("IPL_INL", -15.0), ("IPL_INL", -18.0), ("IPL_INL", -21.0)]
for cut in cuts:
    row = []
    for eye in sys.argv[1:]:
        slab = dataclasses.replace(own.slabs["superficial"], bottom=cut)
        zones = (dataclasses.replace(own.noise[0], bottom=cut), dataclasses.replace(own.noise[1], top=cut))
        device = dataclasses.replace(own, slabs={**own.slabs, "superficial": slab}, noise=zones)
        scene = scene_of(load(f"{eye}_f3"), device)
        shot = acq.acquire(scene, 1, Acquisition(motion=0.0), ["superficial"])
        made = lab.labels(scene, shot, ["superficial"], policies=False)
        line = made["centreline_superficial"] > 0
        ends = int((line & (ndimage.convolve(line.astype(int), eight, mode="constant") == 2)).sum())
        row.append((ndimage.label(line, eight)[1], ends, int(line.sum()), round(float(made["visible_superficial"].mean()), 3)))
    print(f"the slab ends at {cut}: parts, free ends, pixels of centre line, visible share, by eye {dict(zip(sys.argv[1:], row))}", flush=True)
