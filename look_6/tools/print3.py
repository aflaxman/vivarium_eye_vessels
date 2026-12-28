"""An export of 3 mm as it would look saved from a figure of an article: resized to 1,024 pixels, cut by up to half a pixel of the export inside its border, and resized by way of 333 to 300 pixels."""
import numpy as np
from PIL import Image


def as_print3(image, seed):
    image = np.asarray(image)
    big = Image.fromarray(image).resize((1024, 1024), Image.BICUBIC)
    most = 0.5 * 1024 / image.shape[0]
    left, top, right, low = np.random.default_rng([31, int(seed)]).uniform(0.0, most, 4)
    cut = big.resize((333, 333), Image.BICUBIC, box=(left, top, 1024 - right, 1024 - low))
    return np.asarray(cut.resize((300, 300), Image.LANCZOS))
