"""lines_sheet.py OUT COLS PIC...: the lines of deep pictures drawn as two_kits.py draws them, side by side (closed viewing only: it can hold real scans)."""
import sys, os
sys.path[:0] = ["SCRATCH/tools_real"]
import numpy as np
from PIL import Image
from multiprocessing import Pool
import two_kits as K
if __name__ == "__main__":
    out, cols, files = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
    with Pool(2, initializer=os.setsid) as p: D = p.map(K.drawing, files)
    size = int(os.environ.get("SIZE", 520)); D = [np.asarray(Image.fromarray(d).resize((size, size), Image.LANCZOS)) for d in D]
    rows = -(-len(D) // cols); S = np.full((rows * (size + 12), cols * (size + 12)), 90, np.uint8)
    for k, d in enumerate(D): r, c = divmod(k, cols); S[r * (size + 12) + 6:r * (size + 12) + 6 + size, c * (size + 12) + 6:c * (size + 12) + 6 + size] = d
    Image.fromarray(S).save(out)
