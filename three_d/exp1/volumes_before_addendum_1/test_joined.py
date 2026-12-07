"""A scan with the truth of its field: the truth arrays of the protocol's table (12.4) on
eye 6001, held against the counts that the protocol's own counting script made with other
code (``protocol/answer/counts_eye6001.json``), and check C4, which needs the class."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

import checks
import joined
import volumes

HERE = Path(__file__).resolve().parent
COUNTS = HERE.parent / "protocol" / "answer" / "counts_eye6001.json"


@pytest.fixture(scope="module")
def truth(eye: volumes.Eye) -> dict[str, np.ndarray]:
    return joined.truth_of(eye)


@pytest.fixture(scope="module")
def counted() -> dict:
    if not COUNTS.exists():
        pytest.skip("the counts of the protocol are not on this machine")
    with open(COUNTS) as handle:
        return json.load(handle)


def test_the_truth_has_the_arrays_of_the_protocols_table(
    truth: dict[str, np.ndarray],
) -> None:
    types = {
        "lumen": np.float32,
        "klass": np.uint8,
        "both": np.bool_,
        "calibre_um": np.float32,
        "bed": np.int8,
        "layer": np.uint8,
        "shown": np.bool_,
        "under": np.bool_,
        "k": np.uint8,
        "label_lumen": np.bool_,
        "label_large": np.bool_,
        "label_capillary": np.bool_,
        "k2": np.uint8,
    }
    assert set(truth) == set(types)
    for name, kind in types.items():
        flat = name.startswith("label_") or name == "k2"
        assert truth[name].dtype == kind, name
        assert truth[name].shape == ((304, 304) if flat else (16, 304, 304)), name
    klass = truth["klass"]
    assert set(np.unique(klass)) == {0, 1, 2, 3}
    assert (
        not truth["calibre_um"][klass == 0].any()
        and (truth["calibre_um"][klass > 0] > 0).all()
    )
    assert (truth["bed"][klass == 0] == -1).all() and (truth["bed"][klass > 0] >= 0).all()
    assert not (truth["k"][klass == 3]).any() and not truth["k"][~truth["shown"]].any()


def test_the_class_is_the_one_that_the_protocol_counted(
    truth: dict[str, np.ndarray], counted: dict
) -> None:
    klass, of = truth["klass"], counted["class"]
    assert int((klass > 0).sum()) == of["all"] == 130672
    assert int((klass == 3).sum()) == of["capillary (class and not wide)"]
    wide = (klass == 1) | (klass == 2)
    assert int(wide.sum()) == of["wide (class of the draw of arteries and veins)"]
    both = int(truth["both"].sum())
    assert both == of["artery and vein both"] + of["wide and neither artery nor vein"]
    # the count gives the class of each draw; a voxel of both draws is in both numbers
    only = ~truth["both"]
    assert int(((klass == 1) & only).sum()) == of["artery"] - of["artery and vein both"]
    assert int(((klass == 2) & only).sum()) == of["vein"] - of["artery and vein both"]


def test_what_a_scan_could_show_is_what_the_protocol_counted(
    truth: dict[str, np.ndarray], counted: dict
) -> None:
    klass, could = truth["klass"], truth["shown"]
    of = counted["could_show"]
    assert int(((klass > 0) & ~could).sum()) == of["all"]["not_shown"]
    assert int(((klass == 3) & ~could).sum()) == of["capillary"]["not_shown"]
    wide = (klass == 1) | (klass == 2)
    assert int((wide & ~could).sum()) == of["wide"]["not_shown"]


def test_under_k_and_the_2d_labels_are_what_the_protocol_counted(
    truth: dict[str, np.ndarray], counted: dict
) -> None:
    under = counted["under_another_vessel"]
    assert int(truth["under"].sum()) == under["voxels_in_mask"]
    in_mask = truth["under"] & (truth["klass"] > 0)
    assert int(in_mask.sum()) == under["class_voxels_in_mask"]
    assert int((in_mask & truth["shown"]).sum()) == under["of_them_shown"]
    k = counted["k"]
    assert int((truth["k"] == 1).sum()) == k["artery_shown"]["voxels"]
    assert int((truth["k"] == 2).sum()) == k["vein_shown"]["voxels"]
    assert int((truth["k2"] == 1).sum()) == k["pixels_artery_only"]
    assert int((truth["k2"] == 2).sum()) == k["pixels_vein_only"]
    assert int((truth["k2"] == 3).sum()) == k["pixels_with_both"]
    labels = counted["labels_2d"]
    assert int(truth["label_lumen"].sum()) == labels["lumen"]
    assert int(truth["label_large"].sum()) == labels["large"]
    assert int(truth["label_capillary"].sum()) == labels["capillary"]


def test_the_layer_of_the_truth_is_the_layer_of_the_maker(
    eye: volumes.Eye, truth: dict[str, np.ndarray]
) -> None:
    # the truth counts the two outer surfaces as well; up to the outer plexiform they agree
    assert np.array_equal(np.minimum(truth["layer"], 6), volumes.layers(eye))


def test_c4_fails_as_built_and_passes_a_formed_family(
    eye: volumes.Eye, truth: dict[str, np.ndarray]
) -> None:
    made = volumes.scan(eye, "as_built", 0)
    found = checks.c4(made.signal, made.tail_label, truth["klass"], made.shown)
    assert not found["passes"]
    assert found["dice_of_the_rule_on_the_tail_label"] > 0.5 and found["lift_of_l"] > 0.05
    made = volumes.scan(eye, "fixed", 0)
    whole = checks.run(made, truth["klass"])
    assert whole["passes"] == {"C1": True, "C2": True, "C3": True, "C4": True}
    assert whole["C4"]["dice_of_the_rule_on_the_tail_label"] < 0.25
    assert whole["C4"]["l_of_the_best_threshold"] > 0.5


def test_a_scan_with_its_truth_is_one_file(
    eye: volumes.Eye, truth: dict[str, np.ndarray], tmp_path: Path
) -> None:
    made, of_field = joined.scan(eye, "random", 1)
    assert of_field is truth
    path = tmp_path / "random_field6001_q1.npz"
    digest = joined.save(made, of_field, path)
    assert digest == joined.save(made, of_field, tmp_path / "again.npz")
    with np.load(path, allow_pickle=False) as held:
        assert np.array_equal(held["volume"], made.volume)
        assert np.array_equal(held["truth_klass"], truth["klass"])
        could = np.unpackbits(held["shown_bits"])[: made.shown.size].reshape(made.shown.shape)
        assert np.array_equal(could.astype(bool), made.shown)
        assert json.loads(str(held["physics"]))["family"] == "random"
    assert path.stat().st_size < 4_000_000


def test_a_truth_file_of_another_field_is_refused(eye: volumes.Eye, tmp_path: Path) -> None:
    wrong = {"shown": np.zeros((16, 304, 304), dtype=bool)}
    np.savez(tmp_path / f"field{eye.field}.npz", **wrong)
    fresh = volumes.Eye(eye.field, eye.prefix, eye.scene, eye.table, dict(eye.kept))
    fresh.kept.pop("truth", None)
    with pytest.raises(ValueError, match="another 'shown'"):
        joined.truth_of(fresh, tmp_path)
