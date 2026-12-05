"""The lines of Python that README.rst gives are run as they are written.

A reader copies these lines. Each block of the page is run here by itself, in an empty
directory, and what the page says that a block makes is held against what it made: the
files, the shapes, and the numbers of its comments, which this file states a second
time. A count of nodes or of pieces is held with a tolerance, because an eye and its
capillary beds can differ between machines in a few nodes of ten thousand; a thickness
or a depth of the layer model is held to the digits that the page prints.
"""

import re
from pathlib import Path
from typing import Any

import numpy as np
import pytest

README = Path(__file__).resolve().parent.parent / "README.rst"

# A block of Python in the page: the directive, an empty line, and the lines that are
# indented under it.
BLOCK = re.compile(r"^\.\. code-block:: python\n\n((?:[ ]{3}.*\n|\n)+)", re.MULTILINE)

# What the page says of the field of 3 mm at the fovea of the default eye: its nodes,
# its pieces, the capillaries among them, and the megabytes of its four files.
NODES_OF_THE_FIELD, PIECES_OF_THE_FIELD, CAPILLARIES_OF_THE_FIELD = 141_131, 148_525, 133_139
MEGABYTES_OF_THE_FIELD = 9.0
DEEPEST_LUMEN_MM = 0.170
# A count may differ by this share between machines.
BETWEEN_MACHINES = 0.01
FILES_OF_A_NETWORK = ("_nodes.parquet", "_segments.parquet", "_layers.npz", ".json")


def python_blocks() -> list[str]:
    """The blocks of Python of the page, each as the lines that a reader copies."""
    text = README.read_text(encoding="utf-8")
    return [
        "\n".join(line[3:] for line in block.splitlines()) + "\n"
        for block in BLOCK.findall(text)
    ]


def made_by(block: str) -> dict[str, Any]:
    """The names that a block leaves when it is run as it is written."""
    names: dict[str, Any] = {}
    exec(compile(block, str(README), "exec"), names)
    return names


def the_block_with(word: str) -> str:
    """The one block of the page that holds a word."""
    found = [block for block in python_blocks() if word in block]
    assert len(found) == 1, (word, len(found))
    return found[0]


def test_the_page_has_three_blocks_of_python() -> None:
    """The node table of an eye, a field with its capillary beds, and the layers of an
    eye: a block that is added to the page gets a test here."""
    blocks = python_blocks()
    assert len(blocks) == 3
    for block in blocks:
        assert "import" in block.splitlines()[0] and "\t" not in block


def test_the_eye_of_the_page_is_made_as_it_is_written(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The first block: the node table of the default eye, its segments, its volume,
    and the two files that it is saved as and read from."""
    monkeypatch.chdir(tmp_path)
    made = made_by(the_block_with("network.generate"))
    nodes, segments, volume = made["nodes"], made["segments"], made["volume"]
    assert volume.shape == (2, 500, 500, 50)
    assert sorted(path.name for path in tmp_path.iterdir()) == ["eye.json", "eye.parquet"]
    # what is read back is the eye that was saved, and a segment is a row with a parent
    assert len(nodes) > 50_000 and len(segments) == int((nodes["parent"] >= 0).sum())
    assert nodes.attrs["anat"]["eye"]["caliber"] > 0


def test_the_field_of_the_page_is_built_saved_and_read_as_it_is_written(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The second block: a field of 3 mm at the fovea of the default eye with its
    capillary beds, written as four files and read again, with the numbers that the
    comments of the block give."""
    monkeypatch.chdir(tmp_path)
    block = the_block_with("capillaries.network")
    for stated in (NODES_OF_THE_FIELD, PIECES_OF_THE_FIELD, CAPILLARIES_OF_THE_FIELD):
        assert f"{stated:,}" in block
    assert f"{MEGABYTES_OF_THE_FIELD} MB" in block and f"{DEEPEST_LUMEN_MM:.3f} mm" in block
    made = made_by(block)
    nodes, segments = made["nodes"], made["segments"]

    files = {path.name: path.stat().st_size for path in tmp_path.iterdir()}
    assert sorted(files) == sorted(f"eye_fovea{ending}" for ending in FILES_OF_A_NETWORK)
    assert sum(files.values()) / 1e6 == pytest.approx(MEGABYTES_OF_THE_FIELD, rel=0.05)
    assert len(nodes) == pytest.approx(NODES_OF_THE_FIELD, rel=BETWEEN_MACHINES)
    assert len(segments) == pytest.approx(PIECES_OF_THE_FIELD, rel=BETWEEN_MACHINES)
    capillaries = int((segments["kind"] == 3).sum())
    assert capillaries == pytest.approx(CAPILLARIES_OF_THE_FIELD, rel=BETWEEN_MACHINES)
    assert float(nodes["depth"].max()) == pytest.approx(DEEPEST_LUMEN_MM, abs=0.002)
    # the field of the page: 3 mm at the fovea of that eye, with a margin, without blood
    meta = made["meta"]
    assert meta["seed"] == made["seed"] == 123456
    assert (meta["field"]["centre"], meta["field"]["side"]) == ([0.0, 0.0], 3.0)
    assert meta["flow"]["solved"] is False and bool(np.isnan(segments["flow"]).all())
    assert set(made["layer_grid"]) > {"x", "y", "z_ilm", "z_bm"}


def test_the_layers_of_the_page_are_those_that_its_comments_give(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The third block: the layers of the default eye, which is not grown for them.
    The comments of the block give two thicknesses, two depths of Bruch's membrane,
    two depths of the deep bed and the area of the avascular zone."""
    monkeypatch.chdir(tmp_path)
    block = the_block_with("layers.Layers.of_seed")
    made = made_by(block)
    model, x, y = made["model"], made["x"], made["y"]
    stated = {
        "0.050 and 0.041 mm": model.thickness(x, y)["gcl"],
        "0.335 and 0.318 mm": model.boundaries(x, y)["z_bm"],
        "0.142 and 0.146 mm": model.bed_depth(3, x, y),
    }
    for words, values in stated.items():
        assert words in block
        first, second = (float(word) for word in words.split()[0:3:2])
        np.testing.assert_allclose(values, [first, second], rtol=0, atol=0.0005)
    outline = model.zone_outline()
    assert outline.shape == (2880, 2) and "(2880, 2)" in block
    along, across = outline.T
    area = 0.5 * abs(float(np.sum(along * np.roll(across, -1) - np.roll(along, -1) * across)))
    assert "0.51 mm^2" in block and area == pytest.approx(0.51, abs=0.005)
    assert not list(tmp_path.iterdir())
