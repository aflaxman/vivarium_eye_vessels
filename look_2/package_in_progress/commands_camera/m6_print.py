"""What m6_wander.py and m6_rest.py share: a picture sent through the size of a printed figure, and line_wander as ten numbers (along, across)."""
import numpy as np
from PIL import Image

from vivarium_eye_vessels.vnv.octa_measures import line_wander


def printed(image):
    big = Image.fromarray(image).resize((1024, 1024), Image.BICUBIC)
    return np.asarray(big.resize((333, 333), Image.BICUBIC).resize((300, 300), Image.LANCZOS))


def read(image):
    rows = line_wander(image)
    return np.concatenate([rows["along_px"], rows["across_px"]])
