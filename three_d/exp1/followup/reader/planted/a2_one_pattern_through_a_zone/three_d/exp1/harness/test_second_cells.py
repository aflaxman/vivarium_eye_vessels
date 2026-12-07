"""Test of the second scorer's own mask "the scan could show" (protocol, 3.3): made from
the instrument's cells for the threshold eye 6006 and held against the truth file of the
cache, which the volume maker and the truth code made."""

from __future__ import annotations

import numpy as np
import pytest

pytest.importorskip("vivarium_eye_vessels.octa", reason="needs the instrument's Python")
import places  # noqa: E402
import scores_second  # noqa: E402

EYE = places.EYE_THRESHOLD


def test_the_second_scorer_makes_what_the_scan_could_show_by_itself() -> None:
    truth_file = places.truth_path(EYE)
    if not truth_file.exists():
        pytest.skip("the truth of eye 6006 is not in the cache")
    made = scores_second.shown_by_the_cells(str(places.network_prefix(EYE)))
    with np.load(truth_file) as held:
        of_file, klass = held["shown"].astype(bool), held["klass"]
    assert made.shape == of_file.shape == (16, 304, 304)
    assert np.array_equal(made, of_file)
    # the mask is no trivial one: it parts the class into voxels shown and not shown
    hidden = (klass > 0) & ~made
    assert 0 < hidden.sum() < 0.05 * (klass > 0).sum()
    truth = scores_second.read_truth(truth_file, made)
    assert all(truth["agrees_with_the_file"].values())
