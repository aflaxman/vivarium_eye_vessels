"""The lines of Python that README.rst gives are run as they are written, and the
numbers that the documents state of the code are the numbers of the code.

A reader copies the lines of the page. Each block of the page is run here by itself, in
an empty directory, and what the page says that a block makes is held against what it
made: the files, the shapes, and the numbers of its comments, which this file states a
second time. A count of nodes or of pieces is held with a tolerance, because an eye and
its capillary beds can differ between machines in a few nodes of a thousand; a
thickness or a depth of the layer model is held to the digits that the page prints.

A reader also sets parameters by what the documents say of them. The table of the
parameters of the beds in ``docs/model.md``, the tables and the sentences that give
numbers of the layer model there, and the counts that the page gives in its prose (how
many parameters, how many quantities, how many tests) are read here and held against
the dictionaries, the targets and the tests themselves: a default that is changed
without its line in the documents fails a test, and so does the line without the
default.
"""

import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from vivarium_eye_vessels.retina import bed_params, layers
from vivarium_eye_vessels.vnv import capillary_anatomy

REPOSITORY = Path(__file__).resolve().parent.parent
README = REPOSITORY / "README.rst"
MODEL = REPOSITORY / "docs" / "model.md"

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


########################################################
# The numbers that the documents state of the code     #
########################################################

NUMBER = re.compile(r"-?\d+(?:\.\d+)?")
NAME = re.compile(r"`(\w+)`")
# The numbers of one value in the table of the bed parameters, without its unit: a
# tuple in brackets or one number at the start.
TUPLE = re.compile(r"^\(([^()]*)\)")


def table_under(text: str, heading: str, section: str = "") -> list[list[str]]:
    """The rows of the Markdown table whose first line is ``heading``, each as its
    cells, without the line of dashes below the heading: the one table of the document
    with that heading, or the first below the line that begins with ``section``."""
    lines = text.splitlines()
    first = 0
    if section:
        (first,) = (number for number, line in enumerate(lines) if line.startswith(section))
    starts = [
        number for number, line in enumerate(lines) if number >= first and line == heading
    ]
    assert starts and (section or len(starts) == 1), heading
    start = starts[0]
    rows = []
    for line in lines[start + 2 :]:
        if not line.startswith("|"):
            break
        rows.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    return rows


def as_numbers(value: Any) -> list[float]:
    """A parameter as the numbers that it holds, one after the other."""
    return [float(item) for item in (value if isinstance(value, tuple) else (value,))]


def stated_values(names: list[str], cell: str) -> list[list[float]]:
    """The values that a cell of the table of the bed parameters gives for the names
    of its row, each as its numbers. The values of the names stand one after the
    other, with ';' between them; a row whose values are all single numbers may give
    them in groups, with ',' inside a group."""
    parts = [part.strip() for part in cell.split(";")]
    if len(parts) != len(names):
        parts = [item.strip() for part in parts for item in part.split(",")]
    assert len(parts) == len(names), (names, cell)
    values = []
    for part in parts:
        listed = TUPLE.match(part)
        found = NUMBER.findall(listed.group(1)) if listed else NUMBER.findall(part)[:1]
        assert found, (names, part)
        values.append([float(number) for number in found])
    return values


def test_the_table_of_the_parameters_of_the_beds_gives_their_defaults() -> None:
    """Every row of the table of ``docs/model.md`` that lists the parameters of the
    beds a user is most likely to change: its names are parameters, and the default
    that it gives for each is the default of ``bed_params.PARAMS``, number for
    number."""
    rows = table_under(
        MODEL.read_text(encoding="utf-8"),
        "| Parameter | Default | What it does |",
        section="### 12.5 The parameters of the beds",
    )
    held = []
    for names_cell, defaults_cell, what in rows:
        names = NAME.findall(names_cell)
        assert names and what, names_cell
        for name, stated in zip(names, stated_values(names, defaults_cell)):
            assert name in bed_params.PARAMS, name
            assert stated == as_numbers(bed_params.PARAMS[name]), (name, defaults_cell)
            held.append(name)
    assert len(held) == len(set(held)) >= 30
    # among them the field, the rule for what is drawn and the lumens of a grown vessel
    assert {"margin", "halo", "stems", "lumen_base", "lumen_sd", "warp_um"} <= set(held)


# The rows of the table of the macular layers, by the parameter that holds each.
MACULAR_LAYERS = {
    "Ganglion cell": "macula_gcl",
    "Inner plexiform": "macula_ipl",
    "Inner nuclear": "macula_inl",
    "Outer plexiform": "macula_opl",
}
# The rows of the table of the traits whose rule is written with numbers, by the
# parameters that hold these numbers in the order in which the rule gives them.
TRAITS_MADE_OF = {
    "pit_width": ("pit_width_sd",),
    "t_crit": ("t_crit",),
    "pit_floor": ("pit_floor",),
    "outer_centre": ("outer_centre",),
    "layer_scale": ("layer_scale_sd",),
    "nfl_scale": ("nfl_scale_sd",),
    "hump_shift_superior": ("hump_shift_sd",),
    "density": ("density_sd",),
    "density_bed_0": ("density_bed_sd",),
    "lumen": ("lumen",),
    "free_zone": ("free_zone",),
    "blood_flow": ("blood_flow",),
}
# A trait that no parameter shapes.
TRAITS_WITHOUT_A_PARAMETER = {"ring_phase"}
# Sentences and cells of ``docs/model.md`` that give numbers of the layer model, each
# as a pattern with one group for every number, and what the numbers are.
P = layers.LAYER_PARAMS
SENTENCES_OF_THE_LAYER_MODEL: tuple[tuple[str, list[float]], ...] = (
    (
        r"held inside ([\d.]+) of the zone that the engine planned \(`zone_cap`\)",
        [P["zone_cap"]],
    ),
    (
        r"outside ([\d.]+) disc radii from the centre of the disc, where the layer has "
        r"at least ([\d.]+) um; a second and a third sheet from ([\d.]+) and ([\d.]+) um",
        [P["disc_inner"], P["rpc_from"], *P["rpc_sheets"]],
    ),
    (
        r"\| ([\d.]+) mm per mm\^2 times 1 - exp\(-\(t - ([\d.]+) um\) / ([\d.]+) um\)",
        [P["length_nfl"], P["rpc_from"], P["rpc_rise"]],
    ),
    (
        r"at a share of the layer: ([\d.]+) for one sheet, ([\d.]+) and ([\d.]+) for "
        r"two, ([\d.]+), ([\d.]+) and ([\d.]+) for three; at least ([\d.]+) um below "
        r"the ILM and ([\d.]+) um above the outer border of the layer",
        [*P["rpc_levels"], *P["rpc_limits"]],
    ),
    (
        r"\| ([\d.]+) mm per mm\^2 to ([\d.]+) mm from the fovea, ([\d.]+) of that at "
        r"([\d.]+) mm, ([\d.]+) at ([\d.]+) mm, ([\d.]+) at ([\d.]+) mm and ([\d.]+) "
        r"from ([\d.]+) mm \|",
        [
            P["length_svp"],
            P["svp_fall"][1],
            *(P["svp_fall"][k] for k in (8, 2, 9, 3, 10, 4, 11, 5)),
        ],
    ),
    (
        r"\| ([\d.]+) mm per mm\^2 times exp\(-\(e / ([\d.]+)\)\^([\d.]+)\), e being "
        r"the elliptical radius with semi-axes of ([\d.]+) mm temporally, ([\d.]+) "
        r"nasally, ([\d.]+) superiorly and ([\d.]+) inferiorly \|",
        [P["length_icp"], *P["icp_fade"], *P["icp_axes"]],
    ),
    (
        r"\| ([\d.]+) mm per mm\^2 to ([\d.]+) mm, ([\d.]+) of that at ([\d.]+) mm, "
        r"([\d.]+) at ([\d.]+) mm, ([\d.]+) at ([\d.]+) mm and ([\d.]+) from ([\d.]+) "
        r"mm \|",
        [
            P["length_dcp"],
            P["dcp_fall"][1],
            *(P["dcp_fall"][k] for k in (8, 2, 9, 3, 10, 4, 11, 5)),
        ],
    ),
)


def test_the_numbers_of_the_layer_model_in_the_document_are_its_parameters() -> None:
    """The table of the macular layers, the table of the traits and the sentences of
    ``docs/model.md`` that give numbers of the layer model give the numbers of
    ``layers.LAYER_PARAMS``."""
    text = MODEL.read_text(encoding="utf-8")
    heading = (
        "| Layer | Bump B, um | Plateau P, um | Scale a, mm | Steepness b | Share d left "
        "far out | Half way there m, mm | Over g, mm | c1 | c2 | Share f |"
    )
    rows = {row[0]: row[1:] for row in table_under(text, heading)}
    assert list(rows) == list(MACULAR_LAYERS)
    for layer, name in MACULAR_LAYERS.items():
        assert [float(cell) for cell in rows[layer]] == as_numbers(P[name]), name

    made = {}
    for names_cell, rule, _ in table_under(text, "| Trait | How it is made | Range |"):
        made[NAME.findall(names_cell)[0]] = NUMBER.findall(NAME.sub("", rule))
    assert set(made) == set(TRAITS_MADE_OF) | TRAITS_WITHOUT_A_PARAMETER
    for trait, names in TRAITS_MADE_OF.items():
        expected = [number for name in names for number in as_numbers(P[name])]
        assert [abs(float(number)) for number in made[trait]] == expected, trait

    for pattern, expected in SENTENCES_OF_THE_LAYER_MODEL:
        found = re.findall(pattern, " ".join(text.split()))
        assert len(found) == 1, pattern
        stated = found[0] if isinstance(found[0], tuple) else (found[0],)
        assert [float(number) for number in stated] == [float(value) for value in expected]


def collected_tests() -> int:
    """The number of tests of the suite, as pytest collects them in a process of its
    own."""
    run = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider"],
        cwd=REPOSITORY,
        capture_output=True,
        text=True,
        timeout=600,
    )
    counted = re.search(r"^(\d+) tests collected", run.stdout, re.MULTILINE)
    assert counted, (run.stdout + run.stderr)[-2000:]
    return int(counted.group(1))


def test_the_counts_that_the_page_gives_in_its_prose_are_those_of_the_code(
    request: pytest.FixtureRequest,
) -> None:
    """What the page says in its sentences of the field of the default eye is what its
    block of Python says, and its counts of parameters, of measured quantities and of
    tests are the lengths of the two dictionaries, of the targets and of the suite."""
    page = " ".join(README.read_text(encoding="utf-8").split())
    field = (
        f"has {NODES_OF_THE_FIELD:,} nodes and {PIECES_OF_THE_FIELD:,} pieces of vessel "
        f"in {MEGABYTES_OF_THE_FIELD} MB"
    )
    assert page.count(field) == 1

    of_layers, of_beds = len(layers.LAYER_PARAMS), len(bed_params.PARAMS)
    stated = re.findall(r"\((\d+) parameters of the layers of the retina", page)
    assert stated == [str(of_layers)]
    stated = re.findall(r"(\d+) parameters of the beds", page)
    assert stated == [str(of_beds)] * 2
    targets = capillary_anatomy.TARGETS
    stated = re.findall(r"`vnv\.capillary_anatomy``: (\d+) quantities", page)
    assert stated == [str(len(targets))]
    stated = re.findall(
        r"measures a network: (\d+) quantities, (\d+) of which name the source", page
    )
    with_a_source = sum(1 for target in targets.values() if target.source)
    assert stated == [(str(len(targets)), str(with_a_source))]

    # the tests: counted in this session where it runs the whole suite, and else by a
    # collection in a process of its own
    files = {path.name for path in (REPOSITORY / "tests").glob("test_*.py")}
    session = request.session
    whole = {item.path.name for item in session.items} == files
    whole = whole and session.testscollected == len(session.items)
    whole = whole and not (request.config.option.keyword or request.config.option.markexpr)
    whole = whole and not request.config.getoption("deselect", None)
    tests = session.testscollected if whole else collected_tests()
    stated = re.findall(r"of the (\d+) tests are skipped", page)
    assert stated == [str(tests)]
