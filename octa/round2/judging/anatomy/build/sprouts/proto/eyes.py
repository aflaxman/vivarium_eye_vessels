"""Anatomy and traits of the eye of a seed without growing it (a millisecond per eye)."""
from __future__ import annotations

import numpy as np

import layers as L


def anatomy_of(seed: int) -> dict:
    """``state["anat"]`` of the eye that ``plexus.run(seed)`` grows with default parameters:
    the growth engine draws it first from the generator of the seed."""
    from vivarium_eye_vessels.retina import plexus

    with np.errstate(all="ignore"):
        return plexus.anatomy(np.random.default_rng(seed), plexus.parameters(None))


def traits_of(seed: int) -> dict:
    return L.eye_traits(seed, anatomy_of(seed))


def outline_stats(radius: np.ndarray, theta: np.ndarray) -> dict:
    """Area, acircularity and axis ratio of a closed outline given in polar form."""
    x, y = radius * np.cos(theta), radius * np.sin(theta)
    return polygon_stats(x, y)


def polygon_stats(x: np.ndarray, y: np.ndarray) -> dict:
    """Area (mm^2), perimeter, acircularity (perimeter over that of the circle of equal
    area) and the axis ratio and angle of the ellipse with the same second moments."""
    x1, y1 = np.roll(x, -1), np.roll(y, -1)
    cross = x * y1 - x1 * y
    area = 0.5 * cross.sum()
    sign = np.sign(area)
    area = abs(area)
    perimeter = np.hypot(x1 - x, y1 - y).sum()
    cx = ((x + x1) * cross).sum() / (6 * sign * area)
    cy = ((y + y1) * cross).sum() / (6 * sign * area)
    xc, yc, x1c, y1c = x - cx, y - cy, x1 - cx, y1 - cy
    cr = (xc * y1c - x1c * yc) * sign
    ixx = (cr * (yc**2 + yc * y1c + y1c**2)).sum() / 12
    iyy = (cr * (xc**2 + xc * x1c + x1c**2)).sum() / 12
    ixy = (cr * (xc * y1c + 2 * xc * yc + 2 * x1c * y1c + x1c * yc)).sum() / 24
    common = np.hypot((iyy - ixx) / 2, ixy)
    major, minor = (ixx + iyy) / 2 + common, (ixx + iyy) / 2 - common
    angle = 0.5 * np.degrees(np.arctan2(2 * ixy, iyy - ixx))
    return dict(
        area=float(area),
        perimeter=float(perimeter),
        acircularity=float(perimeter / (2 * np.sqrt(np.pi * area))),
        axis_ratio=float(np.sqrt(major / max(minor, 1e-12))),
        axis_angle_deg=float(angle),
        centre=[float(cx), float(cy)],
    )
