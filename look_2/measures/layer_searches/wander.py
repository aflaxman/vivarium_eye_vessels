"""How far the rows of a picture lie aside of each other (line_wander): python wander.py NAME=PICTURE ..."""
import sys
sys.path.insert(0, "/dev/shm/look2/src_f")
import numpy as np
from PIL import Image
from vivarium_eye_vessels.vnv.octa_measures import line_wander


def wander(pic):
    w = line_wander(np.asarray(pic, float)); return w


if __name__ == "__main__":
    for g in sys.argv[1:]:
        n, p = g.split("=", 1); print(n, wander(np.asarray(Image.open(p).convert("L"))))
