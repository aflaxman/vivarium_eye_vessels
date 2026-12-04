"""Trial of the parts of reverse_test.py that need no training: an UNTRAINED network on two pictures of one set."""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import reverse_test as rt
import numpy as np
t0 = time.perf_counter()
model = rt.models.build("unet")
folder = rt.SETS / "units_export_svc"
info_o, info_g = rt.datasets.INFO["octa500_3m"], rt.datasets.INFO["giarratano"]
so, _ = rt.simset.load(folder, info_o, "val", limit=2)
sg, _ = rt.simset.load(folder, info_g, "val", limit=2)
probs = rt.train.predict(model, so)
rows = rt.train.evaluate(probs, so, 0.5, info_o)
for r, s, p in zip(rows, so, probs):
    r.update(rt.what_octa500(p >= 0.5, s.target, rt.mask_of(folder, "thick", s.sid), rt.mask_of(folder, "all", s.sid), s.image))
print({k: round(v, 3) if isinstance(v, float) else v for k, v in rows[0].items()})
tiles = rt.tiles_of(sg[0])
print([(w, t.image.shape, sl) for w, t, sl in tiles][:3], len(tiles))
thick = rt.mask_of(folder, "thick", sg[0].sid)
for where, t, sl in tiles[3:6]:
    p = rt.train.predict(model, [t])[0]
    r = rt.train.evaluate([p], [t], 0.5, info_g)[0]
    r.update(where=where, largest_free_disc_px=rt.largest_free_disc(t.target))
    r.update(rt.what_giarratano(p >= 0.5, t.target, thick[sl], t.image))
    print({k: round(v, 3) if isinstance(v, float) else v for k, v in r.items()})
# known answers of the small helpers
lab = np.zeros((91, 91), bool); lab[0, :] = True
print("largest free disc of an empty region with one labelled border row:", rt.largest_free_disc(lab), "(expected about 45.5)")
print("largest free disc of an empty region:", rt.largest_free_disc(np.zeros((91, 91), bool)), "(expected 46: the distance to the padded border)")
a = np.zeros((4, 4), bool); a[:2] = True; b = np.zeros((4, 4), bool); b[:1] = True
print("share:", rt.share(a, b), "(expected 0.5)", rt.share(np.zeros((2, 2), bool), b[:2, :2]))
print(rt.rows_summary(rows)["dice"], f"{time.perf_counter() - t0:.1f} s")
