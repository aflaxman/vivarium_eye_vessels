"""The length of an axis over the field, for pieces that do not move along x or y.

A piece without extent along an axis that lies beside the field on that axis has no length
over the field. Before the mend of tubes.length_in_field_um (5 December 2026) it was given
its whole length, so pi r^2 length of a group counted the upright pieces of the margin.

Run: python -B -m pytest -q -p no:cacheprovider test_length_in_field.py
"""

from __future__ import annotations

import numpy as np

from test_planted import PLANE, planted

import tubes as tb


def test_pieces_without_extent_along_an_axis() -> None:
    # the field lies over x and y from 24 to 104 um
    tubes = planted(
        ((10.0, 51.0, 20.0), (10.0, 51.0, 40.0), 3.0),  # upright, in the margin
        ((40.0, 10.0, 30.0), (88.0, 10.0, 30.0), 3.0),  # along x, above the field
        ((110.0, 40.0, 30.0), (110.0, 90.0, 30.0), 3.0),  # along y, right of the field
        ((53.0, 51.0, 22.0), (53.0, 51.0, 47.0), 3.0),  # upright, in the field
        ((40.0, 51.0, 21.0), (88.0, 51.0, 21.0), 3.0),  # along x, in the field
        ((10.0, 51.0, 21.0), (60.0, 51.0, 21.0), 3.0),  # along x, entering the field
        ((10.0, 10.0, 21.0), (60.0, 60.0, 71.0), 3.0),  # oblique, entering the field
    )
    expected = [0.0, 0.0, 0.0, 25.0, 48.0, 36.0, 36.0 * np.sqrt(3.0)]
    assert np.allclose(tb.length_in_field_um(tubes, PLANE), expected, atol=1e-9)
    volume = np.pi * 9.0 * np.array(expected)
    assert np.allclose(tb.tube_volume_um3(tubes, PLANE), volume, atol=1e-6)
