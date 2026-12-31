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
default. The table there of what fields with side trees are built of has the small field of
the tests in a row, which is held against its pin: whoever measures that pin again is told
that the table is of before. The counts of tests that ``CLAUDE.md``, ``docs/model.md`` and
``docs/validation.md`` state, of the whole suite, of the tests of the OCTA instrument
and file by file, are held against the suite in the same way: a test that is added
without its count in the documents fails here. And the three commands with which the
documents run the suite as three processes are collected as they are written: each
runs the number of tests that is given for it, and together they run every test once.

``CLAUDE.md`` is the guide for whoever works in the repository. It is read whole at the
start of every session and is short for that: it names what is where and leaves the rest
to the documents. So it has a bound, its map of the code has a line for every module, and
the sections, the files and the pins that it names are there. The rules on the use of
data that have no exception stand in it, in ``README.rst`` and in ``docs/validation.md``.
"""

import ast
import functools
import glob
import re
import shlex
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from vivarium_eye_vessels.octa import presets
from vivarium_eye_vessels.retina import bed_params, layers
from vivarium_eye_vessels.vnv import capillary_anatomy

REPOSITORY = Path(__file__).resolve().parent.parent
README = REPOSITORY / "README.rst"
MODEL = REPOSITORY / "docs" / "model.md"
VALIDATION = REPOSITORY / "docs" / "validation.md"
NOTES = REPOSITORY / "CLAUDE.md"
PACKAGE = REPOSITORY / "src" / "vivarium_eye_vessels"

# A block of Python in the page: the directive, an empty line, and the lines that are
# indented under it.
BLOCK = re.compile(r"^\.\. code-block:: python\n\n((?:[ ]{3}.*\n|\n)+)", re.MULTILINE)

# What the page says of the field of 3 mm at the fovea of the default eye: its nodes,
# its pieces, the capillaries among them, and the megabytes of its four files.
NODES_OF_THE_FIELD, PIECES_OF_THE_FIELD, CAPILLARIES_OF_THE_FIELD = 137_688, 144_819, 129_211
MEGABYTES_OF_THE_FIELD = 8.9
DEEPEST_LUMEN_MM = 0.170
# A count may differ by this share between machines.
BETWEEN_MACHINES = 0.01
FILES_OF_A_NETWORK = ("_nodes.parquet", "_segments.parquet", "_layers.npz", ".json")
# What the page says of its scan of three straight vessels: the side of the exported
# picture in pixels, what the vessels read along their axes before the display, in V,
# and the number of the labels of the scan.
PIXELS_OF_THE_SCAN = 300
READINGS_OF_THE_SCAN = (0.33, 0.73, 1.00)
LABELS_OF_THE_SCAN = 59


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


def test_the_page_has_four_blocks_of_python() -> None:
    """The node table of an eye, a field with its capillary beds, the layers of an eye,
    and a scan of the OCTA instrument with its labels: a block that is added to the page
    gets a test here."""
    blocks = python_blocks()
    assert len(blocks) == 4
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


def test_the_scan_of_the_page_is_taken_as_it_is_written(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The fourth block: three straight vessels of the bench as a preset of the OCTA
    instrument scans them, with speckle alone and as its nominal scan, and the labels
    of that scan. The comments of the block give the size of the exported picture, what
    the three vessels read along their axes before the display and the number of the
    labels. The preset of the block is one that carries no notice of its own."""
    monkeypatch.chdir(tmp_path)
    block = the_block_with("parallel_vessels")
    (name,) = re.findall(r'PRESETS\["(\w+)"\]', block)
    assert name in presets.PRESETS and presets.terms(name) is None
    stated = " and ".join(
        [", ".join(f"{read:.2f}" for read in READINGS_OF_THE_SCAN[:-1]), "1.00"]
    )
    assert f"the three vessels read {stated}" in block
    assert f"{PIXELS_OF_THE_SCAN} x {PIXELS_OF_THE_SCAN} grey levels" in block
    assert f"# {LABELS_OF_THE_SCAN} arrays on the grid of the pictures" in block
    made = made_by(block)
    scene, places, bench = made["scene"], made["places"], made["octa_measures"]

    # the nominal scan, which the block takes last, and its labels
    shot, labelled = made["shot"], made["made"]
    picture = shot.images["superficial"]
    assert picture.shape == (PIXELS_OF_THE_SCAN,) * 2 and picture.dtype == np.uint8
    assert len(labelled) == LABELS_OF_THE_SCAN
    for label in ("lumen_superficial", "visible_superficial", "displacement_um"):
        assert f'made["{label}"]' in block and labelled[label].shape == picture.shape
    assert 0.0 < float(labelled["lumen_superficial"].mean()) < 1.0

    # the scan with speckle and nothing else, taken again as the block takes it: what
    # each vessel reads at the centre of its mean profile, over the middle of its course
    field = made["meta"]["field"]["side"]
    linear = made["acquire"](scene, seed=1, acquisition=made["scan"]).linear["superficial"]
    assert linear.shape == picture.shape
    for place, said in zip(places, READINGS_OF_THE_SCAN, strict=True):
        profiles, across, _ = bench.profiles_across(linear, field, *place, 120.0, 0.8 * field)
        on_the_axis = float(profiles.mean(axis=0)[np.argmin(np.abs(across))])
        assert on_the_axis == pytest.approx(said, abs=0.005), said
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


def stored(file: str, name: str) -> Any:
    """What a test file stores under a name, read from its source."""
    tree = ast.parse((REPOSITORY / "tests" / file).read_text(encoding="utf-8"))
    (value,) = (
        node.value
        for node in tree.body
        if isinstance(node, ast.AnnAssign)
        and isinstance(node.target, ast.Name)
        and node.target.id == name
    )
    assert value is not None
    return ast.literal_eval(value)


def test_the_table_of_fields_with_side_trees_is_of_the_beds_that_are_pinned() -> None:
    """``docs/model.md``, 12.15, has what fields with side trees hold with the defaults, once
    measured, and among them the small field of the tests. Its nodes and its pieces are those
    of the pin of that field: a pin that is measured again without the table fails here, and
    then every row of it is of another state of the beds."""
    rows = table_under(
        MODEL.read_text(encoding="utf-8"),
        "| Field with side trees | Nodes | Pieces | Superficial | Intermediate | Deep | Crowns |",
    )
    (small,) = (row for row in rows if row[0].endswith("the small field of the tests"))
    pin = stored("test_retina_capillaries_side_trees.py", "THE_SMALL_FIELD_WITH_SIDE_TREES")
    nodes, pieces = (as_number(cell) for cell in small[1:3])
    assert (nodes, pieces) == (pin["nodes"], sum(pin["pieces_by_role"])), (
        "the table of docs/model.md, 12.15, is of another state of the beds than the pin of "
        "the small field: measure it again"
    )
    assert len(rows) >= 5


def test_a_specification_can_set_as_many_parameters_as_the_document_says() -> None:
    """``docs/model.md`` counts the parameters of the model that a specification can set: the
    defaults that the component has in the sections of the growth, the geometry, the layers
    and the beds. The time step of the engine is none of them."""
    from vivarium_eye_vessels.components.vasculature import RetinalVasculature

    defaults = RetinalVasculature.CONFIGURATION_DEFAULTS["retinal_vasculature"]
    sections = {name: held for name, held in defaults.items() if isinstance(held, dict)}
    assert set(sections) == {"plexus", "geometry", "layers", "capillaries"}
    assert "dt" not in sections["plexus"] and len(defaults) == len(sections) + 1
    count = sum(map(len, sections.values()))
    stated = r"A specification can thus set (\d+) parameters of the model, and `geometry_int"
    assert stated_once(stated, MODEL.read_text(encoding="utf-8")) == [count]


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


@functools.lru_cache(maxsize=None)
def collected(*arguments: str) -> tuple[str, ...]:
    """The tests that pytest collects with some arguments, or without any the tests of
    the whole suite, in a process of its own: the id of every test. What is asked for
    is collected once for a session."""
    asked = ["--collect-only", "-q", "-p", "no:cacheprovider", *arguments]
    run = subprocess.run(
        [sys.executable, "-m", "pytest", *asked],
        cwd=REPOSITORY,
        capture_output=True,
        text=True,
        timeout=600,
    )
    counted = re.search(r"^(\d+)(?:/\d+)? tests collected", run.stdout, re.MULTILINE)
    assert counted, (run.stdout + run.stderr)[-2000:]
    tests = tuple(line for line in run.stdout.splitlines() if "::" in line)
    assert len(tests) == int(counted.group(1))
    return tests


def collected_tests() -> dict[str, int]:
    """The number of tests of every test file of the suite, as pytest collects them in
    a process of its own: by the place of the file, ``tests/test_<name>.py``."""
    return dict(Counter(test.split("::", 1)[0] for test in collected()))


def counted_by_file(request: pytest.FixtureRequest) -> dict[str, int]:
    """The number of tests of every test file: counted in this session where it runs
    the whole suite, and else by a collection in a process of its own."""
    files = {path.name for path in (REPOSITORY / "tests").glob("test_*.py")}
    session = request.session
    whole = {item.path.name for item in session.items} == files
    whole = whole and session.testscollected == len(session.items)
    whole = whole and not (request.config.option.keyword or request.config.option.markexpr)
    whole = whole and not request.config.getoption("deselect", None)
    if not whole:
        return collected_tests()
    return dict(Counter(f"tests/{item.path.name}" for item in session.items))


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
    tests = sum(counted_by_file(request).values())
    stated = re.findall(r"of the (\d+) tests are skipped", page)
    assert stated == [str(tests)]


# The test files of which a document states the number of its tests, by the document:
# stated here a second time, so that a count which a rewording takes out of the reach of
# this reading is missed.
OF_THE_INSTRUMENT = re.compile(r"tests/test_(vnv_)?octa_\w+\.py")
COUNTED_IN_THE_MODEL = {
    f"tests/test_retina_{name}.py"
    for name in (
        "tissue",
        "layers",
        "hemo",
        "interchange",
        "wiring",
        "drawn_table",
        "fields",
        "beds",
        "side_trees",
        "crowns",
        "downhill",
        "lines",
        "places",
        "nerve_fibre",
        "capillaries",
        "capillaries_rules",
        "capillaries_flow",
        "capillaries_side_trees",
        "capillaries_corners",
    )
}
COUNTED_IN_THE_VALIDATION = {
    f"tests/test_{name}.py"
    for name in (
        "vnv_observation",
        "vnv_anatomy",
        "vnv_capillary_anatomy",
        "vnv_capillary_report",
        "octa_forms_exports",
        "octa_sharpness",
        "octa_presets",
        "octa_presets_noncommercial",
        "octa_surfaces",
        "octa_uneven",
        "octa_raster",
        "octa_scene",
        "octa_randomise",
        "octa_motion",
        "octa_compose",
        "octa_acquire",
        "octa_forms",
        "octa_labels",
        "octa_tubes",
        "octa_truth",
        "octa_depth_scan",
        "octa_dataset",
        "octa_package",
        "vnv_octa_measures",
        "vnv_octa_continuity",
    )
}
A_COUNT = r"(\d[\d,]*)"
# The ways in which a document states the number of the tests of a file that it names:
# after the name, with a comma or in brackets; in a row of a table; and before the name,
# as "the 65 tests of" a file ("3 tests of" a file are some of its tests).
COUNT_AFTER_A_FILE = re.compile(rf"`(tests/test_\w+\.py)`,? \(?{A_COUNT} tests\b")
COUNT_IN_A_ROW = re.compile(rf"\| `(tests/test_\w+\.py)` \| {A_COUNT} \|")
COUNT_BEFORE_A_FILE = re.compile(rf"\bthe {A_COUNT} tests of `(tests/test_\w+\.py)`")
# After such a file, the files whose names go on from its name: "; `_rules.py`, 21".
FILES_THAT_GO_ON = re.compile(
    r"`(tests/test_\w+)\.py`, \d[\d,]* tests((?:; `_\w+\.py`, \d[\d,]*)+)"
)
ONE_THAT_GOES_ON = re.compile(rf"`(_\w+)\.py`, {A_COUNT}")
# In ``docs/model.md`` a section on one module of ``retina/`` gives the tests "of the
# module": those of the test file of that module.
SECTION_OF_A_MODULE = re.compile(r"^### [^\n]*\(`(\w+)\.py`\)\n(.*?)(?=^##)", re.M | re.S)
COUNT_OF_THE_MODULE = re.compile(rf"\b(?:The|Of the) {A_COUNT} tests of the module\b")


# The three commands with which the notes run the suite as three processes: that of
# the instrument in the block of commands, with the number of its tests in brackets, and
# the two others in the prose, each before the number of its tests.
PROCESS_OF_THE_INSTRUMENT = re.compile(
    rf"^(pytest tests/test_octa_\S+ tests/test_vnv_octa_\S+) +# the OCTA instrument and "
    rf"its measures \({A_COUNT}\)",
    re.MULTILINE,
)
ANOTHER_PROCESS = re.compile(rf"`(pytest tests[^`]*)` \({A_COUNT} tests")


def as_number(count: str) -> int:
    """A count as a document writes it, with or without a comma between its thousands."""
    return int(count.replace(",", ""))


def processes_of(notes: str) -> list[tuple[str, int]]:
    """The three commands of the notes that run the suite as three processes, each with
    the number of tests that the notes give for it."""
    (of_the_instrument,) = PROCESS_OF_THE_INSTRUMENT.findall(notes)
    others = ANOTHER_PROCESS.findall(" ".join(notes.split()))
    assert len(others) == 2, others
    return [(command, as_number(count)) for command, count in (of_the_instrument, *others)]


def collected_by(command: str) -> tuple[str, ...]:
    """The tests that a pytest command of the documents runs, as pytest collects them
    in a process of its own. The command is run without a shell: a pattern of files is
    expanded as a shell expands it, and an option is handed on as it is written."""
    arguments: list[str] = []
    for argument in shlex.split(command)[1:]:
        if argument.startswith("-") or not any(mark in argument for mark in "*?["):
            arguments.append(argument)
        else:
            files = sorted(glob.glob(argument, root_dir=REPOSITORY))
            assert files, argument
            arguments += files
    return collected(*arguments)


def counts_by_file(text: str) -> dict[str, list[int]]:
    """The numbers of tests that a document states of test files, by the place of the
    file, each as often as the document states it."""
    line = " ".join(text.split())
    stated: dict[str, list[int]] = {}
    for file, count in COUNT_AFTER_A_FILE.findall(line) + COUNT_IN_A_ROW.findall(line):
        stated.setdefault(file, []).append(as_number(count))
    for count, file in COUNT_BEFORE_A_FILE.findall(line):
        stated.setdefault(file, []).append(as_number(count))
    for stem, going_on in FILES_THAT_GO_ON.findall(line):
        for ending, count in ONE_THAT_GOES_ON.findall(going_on):
            stated.setdefault(f"{stem}{ending}.py", []).append(as_number(count))
    for module, section in SECTION_OF_A_MODULE.findall(text):
        for count in COUNT_OF_THE_MODULE.findall(" ".join(section.split())):
            stated.setdefault(f"tests/test_retina_{module}.py", []).append(as_number(count))
    return stated


def stated_once(pattern: str, text: str, times: int = 1) -> list[int]:
    """The counts that a document states in the words of a pattern, which it uses so
    many times."""
    found = re.findall(pattern, " ".join(text.split()))
    assert len(found) == times, (pattern, found)
    return [as_number(count) for count in found]


def test_the_counts_of_tests_that_the_documents_state_are_those_of_the_suite(
    request: pytest.FixtureRequest,
) -> None:
    """``CLAUDE.md``, ``docs/model.md`` and ``docs/validation.md`` say how many tests
    the suite has, how many of them are of the OCTA instrument and its measures, how
    many each of three processes runs and, of the files that they name with a count,
    how many each has. Every such number is the number of the suite as pytest collects
    it: a test that is added, or a merge, cannot leave one behind."""
    by_file = counted_by_file(request)
    total = sum(by_file.values())
    instrument = sum(
        count for file, count in by_file.items() if OF_THE_INSTRUMENT.match(file)
    )
    of_vnv = sum(
        count for file, count in by_file.items() if file.startswith("tests/test_vnv_")
    )
    other_vnv = of_vnv - sum(
        count for file, count in by_file.items() if file.startswith("tests/test_vnv_octa_")
    )
    rest = total - instrument - other_vnv
    assert 0 < instrument < total and 0 < other_vnv < rest

    notes = NOTES.read_text(encoding="utf-8")
    assert stated_once(r"# all tests \((\d[\d,]*)\)", notes) == [total]
    assert stated_once(r"instrument and its measures \((\d[\d,]*)\)", notes) == [instrument]
    assert [count for _, count in processes_of(notes)] == [instrument, other_vnv, rest]
    assert not counts_by_file(notes)

    model = MODEL.read_text(encoding="utf-8")
    assert stated_once(r"The test suite \((\d[\d,]*) tests\)", model) == [total]
    of_the_instrument = r"the (\d[\d,]*) tests of the OCTA instrument and its measures"
    assert stated_once(of_the_instrument, model) == [instrument]
    in_the_model = counts_by_file(model)
    assert set(in_the_model) == COUNTED_IN_THE_MODEL

    validation = VALIDATION.read_text(encoding="utf-8")
    of_all = r"The \d+ tests \(of (\d[\d,]*)\) that need the data"
    assert stated_once(of_all, validation) == [total]
    both = r"Of the (\d[\d,]*) tests of the package (\d[\d,]*) are of the instrument"
    (stated,) = re.findall(both, " ".join(validation.split()))
    assert [as_number(count) for count in stated] == [total, instrument]
    assert stated_once(r"# (\d[\d,]*) tests, about", validation) == [instrument]
    without_networks = r"Without them \d+ of the (\d[\d,]*) tests"
    assert stated_once(without_networks, validation) == [instrument]
    in_the_validation = counts_by_file(validation)
    assert set(in_the_validation) == COUNTED_IN_THE_VALIDATION

    for document, stated_of in (("model", in_the_model), ("validation", in_the_validation)):
        for file, counts in stated_of.items():
            assert file in by_file, (document, file)
            assert counts == [by_file[file]] * len(counts), (document, file, counts)
    # the table of the files of the instrument holds each of them, and they add up
    rows = dict(
        (file, as_number(count))
        for file, count in COUNT_IN_A_ROW.findall(" ".join(validation.split()))
    )
    assert set(rows) == {file for file in by_file if OF_THE_INSTRUMENT.match(file)}
    assert sum(rows.values()) == instrument


def test_the_three_processes_that_the_documents_name_run_every_test_once() -> None:
    """Where a process may not take the memory of the whole suite, ``CLAUDE.md`` names
    three commands that run it as three processes, each with the number of its tests,
    and ``README.rst`` gives the same three. Each is collected here as it is written:
    it runs as many tests as the notes say, no test is run by two of them, and
    together they run the suite. pytest collects a file that a command names whatever
    ``--ignore-glob`` says of it, so a command that seems to leave files out can run
    them all the same, and nothing but a collection tells."""
    page = README.read_text(encoding="utf-8")
    run_by: Counter[str] = Counter()
    for command, stated in processes_of(NOTES.read_text(encoding="utf-8")):
        assert f":~$ {command}\n" in page, command
        tests = collected_by(command)
        assert len(tests) == stated, (command, len(tests))
        run_by.update(tests)
    by_two = [test for test, times in run_by.items() if times > 1]
    assert not by_two, by_two[:3]
    assert set(run_by) == set(collected())


########################################################
# The guide for whoever works in the repository        #
########################################################

# How many bytes the guide may have.
MOST_BYTES_OF_THE_GUIDE = 35_000
# The part of the map of the code on one directory of the package, which begins with the
# name of the directory in bold and ends where the next begins.
PART_OF_THE_MAP = re.compile(r"^\*\*`(\w+)/`(.*?)(?=^\*\*`|\Z)", re.MULTILINE | re.DOTALL)
# The sections that the guide names of a document, one after the other after its name, as
# in "`docs/model.md`, 9, 10 and 12.14", and those that it names without the document:
# of the two longest parts of the model and of the part of the validation on pictures.
SECTIONS_NAMED = re.compile(
    r"`docs/(model|validation)\.md`, (?:section )?((?:\d+(?:\.\d+)?(?:, | and | to )?)+)"
)
SECTION_NAMED_ALONE = re.compile(r"(?<![\d.])(1[23]\.\d{1,2}|7\.[89])(?![\d.])")
# A file that the guide names by its place: in the repository or in the package.
A_PLACE = re.compile(r"`((?:docs|tests|retina|octa|vnv|components)/[\w./]+\.\w+)`")
# In the table of what is held as it is: names of pins, and the files that hold them.
PINS_OF_FILES = re.compile(r"((?:`[A-Z_]+`(?:, )?)+) \(((?:`test_\w+\.py`(?:, )?)+)\)")


def test_the_guide_is_short_and_has_a_line_for_every_module() -> None:
    """The guide has at most the bytes of its bound. Its map of the code names, directory
    by directory, the modules that are there and no other, and the modules of the beds in
    the order in which they stand on each other, which their own test holds: a module
    that is added gets its line."""
    notes = NOTES.read_text(encoding="utf-8")
    assert len(notes.encode("utf-8")) <= MOST_BYTES_OF_THE_GUIDE, (
        "the guide is read whole at the start of every session: what it has beyond its "
        "bound belongs into the documents"
    )
    (where,) = re.findall(r"^## Where things are\n(.*?)^## ", notes, re.M | re.S)
    parts = dict(PART_OF_THE_MAP.findall(where))
    directories = {path.parent.name for path in PACKAGE.glob("*/__init__.py")}
    assert set(parts) == directories == {"retina", "octa", "vnv", "components"}
    for directory, part in parts.items():
        modules = {path.name for path in (PACKAGE / directory).glob("*.py")}
        assert set(re.findall(r"`(\w+\.py)`", part)) == modules - {"__init__.py"}, directory

    of_the_beds = (REPOSITORY / "tests" / "test_retina_bed_modules.py").read_text("utf-8")
    (order,) = re.findall(r"^ORDER = \((.*?)^\)", of_the_beds, re.M | re.S)
    names = re.findall(r'"(\w+)"', order)
    listed = re.findall(r"^- `(\w+)\.py`", parts["retina"], re.M)
    assert len(names) >= 13 and listed[-len(names) :] == names


def test_the_sections_and_the_files_that_the_guide_names_are_there() -> None:
    """What the guide does not say it leaves to a section of ``docs/model.md`` or of
    ``docs/validation.md`` that it names by its number, and it names files by their
    places. Every such section is a heading of its document, and every such file is
    there: a section that is renumbered, or a file that is moved, takes the guide with
    it."""
    notes = " ".join(NOTES.read_text(encoding="utf-8").split())
    headings = {
        name: set(re.findall(r"^#{2,3} (\d+(?:\.\d+)?)", path.read_text("utf-8"), re.M))
        for name, path in (("model", MODEL), ("validation", VALIDATION))
    }
    named = {
        (document, number)
        for document, numbers in SECTIONS_NAMED.findall(notes)
        for number in re.findall(r"\d+(?:\.\d+)?", numbers)
    }
    alone = set(SECTION_NAMED_ALONE.findall(notes))
    named |= {("validation" if n.startswith("7.") else "model", n) for n in alone}
    assert len(named) > 25
    absent = {(document, n) for document, n in named if n not in headings[document]}
    assert not absent, sorted(absent)

    places = set(A_PLACE.findall(notes))
    assert len(places) > 15
    lost = {
        place
        for place in places
        if not (REPOSITORY / place).is_file() and not (PACKAGE / place).is_file()
    }
    assert not lost, sorted(lost)


def test_the_pins_that_the_guide_names_are_there() -> None:
    """The table of what is held as it is names stored numbers and digests, each with the
    test file that has it. Each stands there under its name, so that whoever moves one
    finds it by the table."""
    rows = table_under(NOTES.read_text(encoding="utf-8"), "| Held | Pin, in `tests/` |")
    found = 0
    for held, cell in rows:
        pins = PINS_OF_FILES.findall(cell)
        assert pins and PINS_OF_FILES.sub("", cell).strip(", ") == "", held
        for names, files in pins:
            for file in re.findall(r"`(\w+\.py)`", files):
                source = (REPOSITORY / "tests" / file).read_text(encoding="utf-8")
                for name in re.findall(r"`(\w+)`", names):
                    assert re.search(rf"^{name}(: [^=\n]+)? = ", source, re.M), (file, name)
                    found += 1
    assert found >= 20


# What the documents say of ROSE without an exception, each in words that all of them use.
RULES_WITHOUT_EXCEPTION = (
    r"o ROSE image or label (?:enters|goes into) th",
    r"umbers measured on ROSE [^.]*?may be published, with a citation of the data ?set",
    r"etwork weights trained or fine-tuned on ROSE are not distributed",
    r"ommercial use, by anyone, needs the permission of the ",
)


def test_the_rules_on_the_use_of_data_stand_wherever_they_are_told() -> None:
    """The rules for data that its authors release on request have no exception, and
    whoever reads one document alone has to meet them there: the guide, the page and the
    section on the data each say every one of them. ``.gitignore``, which names the
    archives, sends to the guide for them, by the heading that they have there."""
    for document in (NOTES, README, VALIDATION):
        text = " ".join(document.read_text(encoding="utf-8").split())
        for rule in RULES_WITHOUT_EXCEPTION:
            assert re.search(rule, text), (document.name, rule)
    ignored = (REPOSITORY / ".gitignore").read_text(encoding="utf-8")
    assert "(CLAUDE.md, Data Use Rules)" in ignored
    assert "\n## Data Use Rules\n" in NOTES.read_text(encoding="utf-8")
