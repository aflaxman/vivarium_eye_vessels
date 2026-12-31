"""repeats_mean.py OUT FOLDER ... : the mean of the two scans of an eye, laid on each other (repeats.registered), as a picture: the saved pairs -> OUT/saved/, my pairs of every NAME=FOLDER -> OUT/NAME/. My second scan is moved by half a pixel first, so that it is interpolated as a real one is. Local only."""
import os, sys
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage
from repeats import load, registered, warped
from repeats_table import jobs_of


def one(job):
    name, j, out = job; u1, d1, u2, d2 = map(load, j)
    if name != "saved": u2, d2 = (np.clip(np.fft.ifft2(ndimage.fourier_shift(np.fft.fft2(q), (.5, .5))).real, 0, 255) for q in (u2, d2))
    dy, dx, inside, said = registered(u1, d1, u2, d2); b = warped(d2, dy, dx); order = np.sort(d1[inside]); b = np.interp(np.interp(b, np.sort(b[inside]), np.linspace(0, 1, inside.sum())), np.linspace(0, 1, inside.sum()), order); m = np.where(inside, (d1 + b) / 2, d1)
    os.makedirs(f"{out}/{name}", exist_ok=True); Image.fromarray(np.clip(np.rint(m), 0, 255).astype(np.uint8)).save(f"{out}/{name}/{os.path.basename(j[1])}"); return said


if __name__ == "__main__":
    out = sys.argv[1]; given = [("saved", None)] + [a.split("=", 1) for a in sys.argv[2:]]
    with Pool(int(os.environ.get("JOBS", 1)), initializer=os.setsid) as pool: pool.map(one, [(n, j, out) for n, f in given for j in jobs_of(n, f)], chunksize=1)
