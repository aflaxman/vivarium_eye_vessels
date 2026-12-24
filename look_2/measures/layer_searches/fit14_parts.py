import numpy as np


def coded(of, v):
    how, centre, width, _, _ = of
    return (np.asarray(v, float) - centre) / width if how == "lin" else np.log(np.asarray(v, float) / centre) / width


def plain(of, c):
    how, centre, width, least, most = of
    v = centre + width * c if how == "lin" else centre * float(np.exp(width * c))
    return float(np.clip(v, least, most))


def rms(z):
    return float(np.sqrt(np.mean(np.clip(z, -8, 8) ** 2)))
