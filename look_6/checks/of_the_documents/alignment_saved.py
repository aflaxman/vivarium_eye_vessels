"""alignment_saved.py: how parallel different lines of a block of 0.15 mm run (alignment of vnv/octa_continuity.py, strands and stretches, at 11 mm of line per mm2), on the deep slab of the 73 open saved scans as the device saves them."""
import glob, sys, warnings
import numpy as np
from PIL import Image
from multiprocessing import Pool
warnings.filterwarnings("ignore")
from vivarium_eye_vessels.vnv import octa_continuity as oc, octa_measures as om
def read(f, um=10.0, length=11.0, block=150.0):
    picture = np.asarray(Image.open(f).convert("L"), float); valid = om.valid_mask(None, picture.shape); region = oc.parafovea(picture, um, valid); w = oc.white(picture)
    crest = oc.crests(picture, um, region, w); s = oc.strands(crest["crest"], crest["brightness"]); units = oc.strand_image(s, picture.shape)
    cut, _ = oc.cut_for_length(crest, w, region, um, units, length)
    return [oc.alignment(crest, oc.line_set(crest, cut * w, region, um, units=u), um, block).get("alignment_between", np.nan) for u in (units, None)]
if __name__ == "__main__":
    files = sorted(glob.glob("SCRATCH/real/aroma_open/good*_deep.png"));
    with Pool(2) as pool: v = np.array(pool.map(read, files, chunksize=4))
    for name, c in zip(("strands", "stretches"), v.T): print(name, len(c), "mean %.3f median %.3f tenths %.3f %.3f robust sd %.3f" % (np.nanmean(c), np.nanmedian(c), *np.nanpercentile(c, (10, 90)), np.subtract(*np.nanpercentile(c, (75, 25))) / 1.349))
