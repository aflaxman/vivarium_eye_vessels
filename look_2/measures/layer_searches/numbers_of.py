"""Every number of the upper pictures in files, as check21.py keeps them: python numbers_of.py FOLDER NAME=PICTURE ...   (NAME: name_eye)"""
import json, sys
from pathlib import Path
import numpy as np
from numbers14 import grey, numbers14
from outline import outline
from rim_cells import about_the_middle
out = Path(sys.argv[1]); out.mkdir(exist_ok=True)
for g in sys.argv[2:]:
    n, p = g.split("=", 1); name, e = n.rsplit("_", 1); pic = grey(p); v = {**numbers14(pic, "nof"), "cells about": about_the_middle(pic), "threads about": outline(pic)[4:]}; (out / f"{n}.json").write_text(json.dumps({"eye": e, "name": name, "numbers": {k: np.asarray(q, float).tolist() for k, q in v.items()}}))
