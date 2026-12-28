"""The modules of the capillary beds, held to each other.

Every module of the beds has tests of its own, on tissue that is made up for them or on
what the module itself reads of an eye, and the tests of a field hold what
``capillaries.network`` makes of all of them. Here the modules below a field are put
together once by hand as a field puts them, in one box of an eye that is grown on a
coarse plexus, so that what one hands the other is held where the two meet, and a
failure names the two that do not fit: the plan of the eye (``wiring``), its drawn
vessels and the fields of the box (``fields``), the three beds grown from those fields
(``beds``), and the bed of the nerve fibre layer laid on the superficial bed and the
drawn vessels (``nerve_fibre``). The order in which the modules stand on each other is
read from their syntax trees, the module of the places (``places``) and that of a field
(``capillaries``) among them, and so is what stands apart from all of them: the modules
that make the eye of a seed, its node table and a dataset import none. The first of them
(``doors``) knows of nothing: it says what the numbers of a rule may be, for the five rules
of a field with side trees. The module of the side trees (``side_trees``), that of the
crowns (``crowns``), that of the drainage of a bed (``drains``), that of the ways on which it
drains (``downhill``) and that of a bed in lines (``lines``) stand in that order between the
growth of a bed and the plan of an eye, and of the package the module of a field alone
imports the five, but for the ways, by which a bed in lines is laid: a field is built with
side trees and with its three beds in lines, the deep one on the ways to its crowns and with
the lumens that its drainage gives it, where the parameter ``side_trees`` asks for them, and
no other module reads one of the five or loads one by its name.

No rule of the pattern is stated a second time here and no number of a bed is held: the
tests of the modules do that. The places that the superficial bed is given are made up,
every row of the twigs of the box, where a field has the places of its pathways. The box
is not square about the origin, so that a box read in another order than x0, x1, y0, y1
is another box.

One seam is held on a field as well, because the request that is made up here cannot
show what ``capillaries`` itself hands on: the request that a field of the session gives
the generator of the bed of the nerve fibre layer is read as that generator reads it.
The lean of a node is large near where its bed is fed and small near where it is
drained, blood runs along a piece from its first node to its second, the feeding nodes
are the first six rows of the arterial twigs and the draining ones lie on veins, and
the box is the one in which the beds were grown.
"""

import ast
import functools
from pathlib import Path
from typing import Any, Iterable

import numpy as np
import pandas as pd
import pytest
from scipy.spatial import cKDTree

import vivarium_eye_vessels
from vivarium_eye_vessels import retina
from vivarium_eye_vessels.retina import (
    ARTERY,
    bed_params,
    beds,
    capillaries,
    fields,
    interchange,
    nerve_fibre,
    network,
    plexus,
    tissue,
    wiring,
)
from vivarium_eye_vessels.retina.tissue import Box

SEED = 11
VEIN = retina.VEIN
# mm between tissue sites: about a quarter of the sites of the default plexus
COARSE_PLEXUS = {"h": 0.4, "h_macula": 0.3, "h_coarse": 1.0}
# The built box, x0, x1, y0, y1 in mm: it holds the fovea, and nasal of it tissue whose
# nerve fibre layer is thick enough for capillaries.
BOX: Box = (-0.7, 1.5, -0.8, 1.0)
UM = 1e-3
PARAMS = bed_params.parameters()
PLATEAUS = {1: "length_svp", 2: "length_icp", 3: "length_dcp"}
FEEDING, DRAINING = 2, 1

# The modules of the beds in the order in which they stand on each other, and what each
# imports of the others: no module imports one below it.
ORDER = (
    "doors",
    "tissue",
    "layers",
    "hemo",
    "interchange",
    "bed_params",
    "beds",
    "side_trees",
    "crowns",
    "drains",
    "downhill",
    "lines",
    "wiring",
    "fields",
    "nerve_fibre",
    "places",
    "capillaries",
)
IMPORTS = {
    "doors": set(),
    "tissue": set(),
    "layers": {"tissue"},
    "hemo": set(),
    "interchange": set(),
    "bed_params": set(),
    "beds": {"tissue"},
    "side_trees": {"doors", "tissue"},
    "crowns": {"doors", "tissue"},
    "drains": {"doors"},
    "downhill": {"doors"},
    "lines": {"doors", "tissue", "beds", "downhill"},
    "wiring": {"tissue", "layers", "bed_params"},
    "fields": {"tissue", "layers", "bed_params", "wiring"},
    "nerve_fibre": {"tissue", "layers", "bed_params", "wiring", "fields"},
    "places": {"tissue", "bed_params", "beds", "wiring", "fields"},
    "capillaries": {
        "tissue",
        "layers",
        "hemo",
        "interchange",
        "bed_params",
        "beds",
        "side_trees",
        "crowns",
        "drains",
        "downhill",
        "lines",
        "wiring",
        "fields",
        "nerve_fibre",
        "places",
    },
}
# The sources of the package, beside the module of the side trees itself, that hold the
# name of the side trees in a string which is no docstring, each with what the string is
# there for: the name is that of a parameter of the beds as well as that of the module,
# and that of the key under which the description of a network with side trees says
# what became of them.
NAME_THE_SIDE_TREES = {
    "retina/bed_params.py": "the parameter is a switch",
    "retina/wiring.py": "the plan of an eye reads the parameter to choose the rule of its "
    "drawn vessels, and names it where it refuses",
    "retina/capillaries.py": "a field reads the parameter, names it where it refuses, "
    "and writes the key of a description",
    "octa/dataset.py": "a data set grows its eyes with side trees unless its params say "
    "otherwise, and says by the key of a description which of its networks were built "
    "with them: in a column of its scans, under the same name in the row of a scan, and in "
    "its README",
    "vnv/capillary_report.py": "the report asks for every field without side trees by the "
    "name of the parameter, whatever its default is",
}


# The modules that make the eye of a seed, its node table and a dataset of eyes: what
# every output of the package came from before it had capillary beds.
EYE_MODULES = ("plexus", "geometry", "network", "dataset")


def from_the_package(path: Path) -> set[str]:
    """Every name that a file of the package imports of the package itself, in full
    (``vivarium_eye_vessels.retina.plexus``), read from its syntax tree: an import
    counts wherever it stands, inside a function too."""
    root = vivarium_eye_vessels.__name__
    read: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0 and node.module is not None, path.name
            names = [f"{node.module}.{alias.name}" for alias in node.names]
        else:
            continue
        read.update(name for name in names if name.split(".")[0] == root)
    return read


def imported(module: str, among: Iterable[str] = ORDER) -> set[str]:
    """The modules of ``among``, which are those of ``ORDER`` unless others are given,
    that a module of the package ``retina`` imports, read from its syntax tree."""
    package = retina.__name__
    names = from_the_package(Path(retina.__file__).with_name(f"{module}.py"))
    read = {name.split(".")[2] for name in names if name.startswith(f"{package}.")}
    return read & set(among)


def test_no_module_of_the_beds_imports_one_that_stands_on_it() -> None:
    """The modules of the beds stand on each other in one order, and the package has
    all of them. Each imports of the others exactly what is written here, which is
    nothing that stands on it: the growth of a bed knows of the tissue alone, the
    parameters of nothing, and the places of a field nothing of the module that
    builds one. The parameters of the beds are one dictionary, which the fields and
    the module of a field give again where a user looks for them."""
    assert set(IMPORTS) == set(ORDER)
    for name in ORDER:
        assert Path(retina.__file__).with_name(f"{name}.py").is_file(), name
        above = set(ORDER[: ORDER.index(name)])
        assert IMPORTS[name] <= above, name
        assert imported(name) == IMPORTS[name], name
    for module in (fields, capillaries):
        assert module.PARAMS is bed_params.PARAMS, module.__name__
        assert module.parameters is bed_params.parameters, module.__name__


def strings_with(path: Path, word: str) -> list[str]:
    """The string constants of a source that hold a word, read from its syntax tree,
    where a comment is no string. A string that is a statement of its own, as a
    docstring is, is handed to nothing and is left out."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    alone = {
        id(node.value)
        for node in ast.walk(tree)
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
    }
    found: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and id(node) not in alone:
            value = node.value
            if isinstance(value, bytes):
                value = value.decode("latin-1")
            if isinstance(value, str) and word in value:
                found.append(value)
    return found


def test_the_side_trees_know_of_the_tissue_alone_and_a_field_alone_reads_them() -> None:
    """The module of the side trees stands between the growth of a bed and the plan of
    an eye. Like the growth of a bed it knows nothing of the retina: of the package it
    imports ``tissue`` and the door of its rule, in full and nothing beside them, and it
    makes no random generator and names none.

    Of the package the module of a field alone imports it and holds its name as a name:
    a component, a module of the validation or of the instrument and every other module
    of the beds reach the side trees through a field, or not at all. The places and the
    fields of a box read neither the module nor a parameter of the trees or of the lines.
    The package loads some modules by their names, so the strings of the sources are
    read as well: beside the module itself five sources hold the name in a string that
    is no docstring, as the name of the parameter of the beds that asks for side trees
    or of the key under which the description of a network says what became of them
    (``NAME_THE_SIDE_TREES``), and no string of a source is the name by which the module
    could be loaded. A docstring may name it, and the list of the modules in the
    docstring of ``retina`` does."""
    assert ORDER.index("beds") < ORDER.index("side_trees") < ORDER.index("wiring")
    path = Path(retina.__file__).with_name("side_trees.py")
    assert from_the_package(path) == {
        f"{retina.__name__}.doors.Door",
        f"{retina.__name__}.doors.as_float",
        f"{retina.__name__}.tissue",
    }
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    names |= {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    assert len(names) > 100, "the module of the side trees was not read"
    assert not names & {"random", "default_rng", "RandomState", "Generator", "SeedSequence"}

    root = Path(vivarium_eye_vessels.__file__).parent
    sources = sorted(root.rglob("*.py"))
    assert len(sources) > 40 and path in sources
    of_a_field = Path(capillaries.__file__)
    for source in sources:
        read = {name for name in from_the_package(source) if "side_trees" in name}
        expected = {f"{retina.__name__}.side_trees"} if source == of_a_field else set()
        assert read == expected, (source.name, read)
    # no module loads it by its name: the reading finds strings where there are some,
    # and leaves a docstring out
    assert strings_with(path, "side_trees"), "the strings of the module were not read"
    of_the_package = Path(retina.__file__)
    assert "retina.side_trees" in ast.get_docstring(
        ast.parse(of_the_package.read_text(encoding="utf-8"))
    )
    naming = set()
    for source in sources:
        if source == path:
            continue
        named = strings_with(source, "side_trees")
        if named:
            naming.add(source.relative_to(root).as_posix())
        loads = [
            text for text in named if ".side_trees" in text or text.endswith("/side_trees")
        ]
        assert not loads, (source.name, loads)
        tree = ast.parse(source.read_text(encoding="utf-8"))
        names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
        names |= {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
        assert ("side_trees" in names) == (source == of_a_field), source.name
    assert naming == set(NAME_THE_SIDE_TREES)
    # the two modules below a field read no parameter of the side trees, of the lines of a
    # bed or of the crowns
    names = list(bed_params.PARAMS)
    of_the_trees = names[names.index("side_trees") : names.index("rpc_spacing_um")]
    assert {"side_trees", "line_lumen", "deep_line_lumen", "crown_venule"} <= {*of_the_trees}
    for module in ("places", "fields"):
        source = Path(retina.__file__).with_name(f"{module}.py")
        for name in of_the_trees:
            assert not strings_with(source, name), (module, name)


def test_the_crowns_know_of_the_tissue_alone_and_a_field_alone_grows_them() -> None:
    """The module of the crowns stands beside that of the side trees: of the package it
    imports ``tissue`` and the door of its rule and nothing beside them, so it knows neither
    the retina nor the lines that stand on its crowns, and it makes no random generator and
    names none. Of the package the module of a field alone imports it, and no string of a
    source is the name by which it could be loaded."""
    assert ORDER.index("beds") < ORDER.index("crowns") < ORDER.index("wiring")
    path = Path(retina.__file__).with_name("crowns.py")
    assert from_the_package(path) == {
        f"{retina.__name__}.doors.Door",
        f"{retina.__name__}.doors.as_float",
        f"{retina.__name__}.tissue",
    }
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    names |= {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    assert len(names) > 100, "the module of the crowns was not read"
    assert not names & {"random", "default_rng", "RandomState", "Generator", "SeedSequence"}
    root = Path(vivarium_eye_vessels.__file__).parent
    for source in sorted(root.rglob("*.py")):
        full = f"{retina.__name__}.crowns"
        assert (full in from_the_package(source)) == (source == Path(capillaries.__file__))
        assert not strings_with(source, "retina.crowns"), source.name


def test_the_drainage_of_a_bed_knows_of_no_tissue_and_a_field_alone_reads_it() -> None:
    """The module of the drainage is given a bed as a graph and makes no choice: of the
    package it imports the door of its rule and nothing beside it, and it names no random
    generator. Of the package the module of a field alone imports it, and no string of a
    source is the name by which it could be loaded."""
    assert ORDER.index("doors") < ORDER.index("drains") < ORDER.index("wiring")
    path = Path(retina.__file__).with_name("drains.py")
    assert from_the_package(path) == {f"{retina.__name__}.doors.Door"}
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    names |= {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    assert len(names) > 40, "the module of the drainage was not read"
    assert not names & {"random", "default_rng", "RandomState", "Generator", "SeedSequence"}
    root = Path(vivarium_eye_vessels.__file__).parent
    for source in sorted(root.rglob("*.py")):
        full = f"{retina.__name__}.drains"
        assert (full in from_the_package(source)) == (source == Path(capillaries.__file__))
        assert not strings_with(source, "retina.drains"), source.name


def test_the_ways_of_a_bed_know_of_no_tissue_and_a_bed_in_lines_is_laid_by_them() -> None:
    """The module of the ways on which a bed drains is given a lattice, nodes and a filtered
    noise and draws nothing at random: of the package it imports the door of its rule and
    nothing beside it, neither the tissue nor the crowns to which the ways lead, and it names
    no random generator. Of the package the module of a bed in lines imports it, which lays
    a bed by it, and that of a field, which has its numbers among the parameters of the beds;
    and no string of a source is the name by which it could be loaded."""
    assert ORDER.index("doors") < ORDER.index("downhill") < ORDER.index("lines")
    path = Path(retina.__file__).with_name("downhill.py")
    assert from_the_package(path) == {f"{retina.__name__}.doors.Door"}
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    names |= {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    assert len(names) > 100, "the module of the ways was not read"
    assert not names & {"random", "default_rng", "RandomState", "Generator", "SeedSequence"}
    root = Path(vivarium_eye_vessels.__file__).parent
    read_by = {path.with_name("lines.py"), Path(capillaries.__file__)}
    for source in sorted(root.rglob("*.py")):
        full = f"{retina.__name__}.downhill"
        assert (full in from_the_package(source)) == (source in read_by), source.name
        assert not strings_with(source, "retina.downhill"), source.name


def test_a_bed_in_lines_knows_of_the_growth_of_a_bed_and_a_field_alone_lays_one() -> None:
    """The module of a bed in lines stands on the growth of a bed, whose record of a bed
    it fills and whose strands and ways it reads, on the ways on which a bed drains and on
    the tissue: of the package it imports the three and the door of its rule and nothing
    beside them, and it makes no random generator and names none. Of the package the module
    of a field alone imports it, and no string of a source is the name by which it could be
    loaded."""
    assert ORDER.index("beds") < ORDER.index("lines") < ORDER.index("wiring")
    path = Path(retina.__file__).with_name("lines.py")
    assert from_the_package(path) == {
        f"{retina.__name__}.beds",
        f"{retina.__name__}.doors.Door",
        f"{retina.__name__}.doors.as_float",
        f"{retina.__name__}.downhill",
        f"{retina.__name__}.tissue",
        f"{retina.__name__}.tissue.Box",
    }
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    names |= {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    assert len(names) > 100, "the module of the lines was not read"
    assert not names & {"random", "default_rng", "RandomState", "Generator", "SeedSequence"}
    root = Path(vivarium_eye_vessels.__file__).parent
    for source in sorted(root.rglob("*.py")):
        full = f"{retina.__name__}.lines"
        assert (full in from_the_package(source)) == (source == Path(capillaries.__file__))
        assert not strings_with(source, "retina.lines"), source.name


def test_what_makes_an_eye_and_its_dataset_reads_nothing_of_the_beds() -> None:
    """The growth engine, the vessel geometry, the module of the node table and the
    dataset command import no module of the beds. Of this package they import
    ``retina`` and each other alone, and neither ``retina`` nor the package above it
    imports a module of the package when it is loaded: so none of the four reaches a
    module of the beds by way of another, be it a component or a module of the
    validation. The eye of a seed, its node table and every file of a dataset are
    therefore made without the layers and the capillary beds, and are what they were
    before the package had them: a field is built on a finished eye and changes nothing
    of it."""
    every_module = {path.stem for path in Path(retina.__file__).parent.glob("*.py")}
    assert set(ORDER) < every_module
    for name in EYE_MODULES:
        assert name in every_module and name not in ORDER, name
        assert imported(name) == set(), name
        assert imported(name, every_module) <= set(EYE_MODULES), name
        of_the_package = from_the_package(Path(retina.__file__).with_name(f"{name}.py"))
        elsewhere = {
            full for full in of_the_package if not full.startswith(f"{retina.__name__}.")
        }
        assert of_the_package and not elsewhere, name
    for package in (vivarium_eye_vessels, retina):
        assert from_the_package(Path(package.__file__)) == set(), package.__name__


@pytest.fixture(scope="module")
def eye() -> wiring.EyePlan:
    """The plan of an eye that was grown to the end on the coarse plexus, with every
    row of its node table drawn, whatever the default of ``stems`` is: the places of
    the superficial bed are made up here on every row of its twigs."""
    state = plexus.run(SEED, COARSE_PLEXUS)
    return wiring.eye_plan(state, network.vessel_network(state, SEED), {"stems": 0})


@pytest.fixture(scope="module")
def box(eye: wiring.EyePlan) -> tuple[fields.Drawn, fields.BedFields]:
    """The drawn vessels and the fields of the box. The box has no collecting venule
    yet when its deep bed is grown here."""
    drawn = fields.drawn(eye, BOX, PARAMS)
    of_box = fields.BedFields(eye, drawn, BOX, PARAMS)
    of_box.set_collecting(np.zeros((0, 2)), np.zeros((0, 2)), np.zeros(0))
    return drawn, of_box


def node_of_row(eye: wiring.EyePlan, drawn: fields.Drawn) -> np.ndarray:
    """The node of the drawn vessels of a box that every row of the drawn table is,
    -1 for a row that is none of the box."""
    of_row = np.full(len(eye.table), -1, dtype=np.int64)
    rows = np.flatnonzero(drawn.row >= 0)
    of_row[drawn.row[rows]] = rows
    return of_row


def terminals_of_the_box(eye: wiring.EyePlan, drawn: fields.Drawn) -> pd.DataFrame:
    """The pathways whose terminals are nodes of the box, each with that node."""
    pathways = eye.pathways
    node = node_of_row(eye, drawn)[pathways["terminal"].to_numpy()]
    inside = fields.in_box(BOX, pathways["x"].to_numpy(), pathways["y"].to_numpy())
    return pathways.assign(node=node)[inside & (node >= 0)].reset_index(drop=True)


def twigs_of_the_box(eye: wiring.EyePlan, drawn: fields.Drawn) -> pd.DataFrame:
    """The rows of the twigs of the pathways of the box that are nodes of the box,
    twig after twig from its terminal: the node, the vessel type and the name of the
    pathway, and the number of the row on its twig."""
    of_row = node_of_row(eye, drawn)
    found = []
    for terminal in terminals_of_the_box(eye, drawn).itertuples(index=False):
        rows = [row for row in eye.twig(int(terminal.terminal)) if of_row[row] >= 0]
        found += [
            (of_row[row], terminal.vessel, terminal.name, number)
            for number, row in enumerate(rows)
        ]
    return pd.DataFrame(found, columns=["node", "vessel", "pathway", "number"])


def places_on_the_twigs(
    eye: wiring.EyePlan, drawn: fields.Drawn, of_box: fields.BedFields
) -> beds.Places:
    """Places of the superficial bed, made up for this test: the rows of the twigs of
    the box that lie in no sleeve, feeding on an arterial twig and draining on a venous
    one, each the node of the drawn vessels that it is."""
    twigs = twigs_of_the_box(eye, drawn)
    node = twigs["node"].to_numpy()
    free = ~of_box.in_sleeve(drawn.x[node], drawn.y[node])
    node, vessel = node[free], twigs["vessel"].to_numpy()[free]
    return beds.Places(
        xy=np.column_stack([drawn.x[node], drawn.y[node]]),
        what=np.where(vessel == ARTERY, FEEDING, DRAINING),
        port=np.ones(len(node), dtype=bool),
        node=node,
    )


def stands(of_box: fields.BedFields, bed: int) -> beds.Mask:
    """Where a bed stands, as the bed above asks it: outside the margin of what the
    bed may not enter, and where enough of it is asked for."""
    least = beds.rules(PARAMS, bed)["least_length"]

    def there(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return (of_box.barrier(bed, x, y)[0] <= 0.0) & (of_box.length(bed, x, y) >= least)

    return there


@pytest.fixture(scope="module")
def grown(
    eye: wiring.EyePlan, box: tuple[fields.Drawn, fields.BedFields]
) -> dict[int, tuple[beds.Bed, beds.Places]]:
    """The three beds of the box, each grown from the fields of the box as they are:
    a method of the fields with the bed put in is what the growth of a bed takes."""
    drawn, of_box = box
    layers = eye.layers
    made = {}
    for bed in (1, 2, 3):
        places = places_on_the_twigs(eye, drawn, of_box) if bed == 1 else beds.Places()
        given: dict[str, Any] = dict(
            centre=(0.0, 0.0), inner_limit=functools.partial(of_box.edge_radius, bed)
        )
        if bed == 1:
            depth = functools.partial(of_box.depth, 1)
            given.update(can_dive=stands(of_box, 2), stop=of_box.in_sleeve)
            given.update(warp=of_box.warp_share)
        elif bed == 2:
            # the depth of this bed follows from its graph: that of a place is not read
            depth = functools.partial(layers.bed_depth, 2)
            given.update(can_dive=stands(of_box, 3), rim=functools.partial(of_box.rim, 2))
            given.update(node_depth=of_box.intermediate_depth)
        else:
            depth = functools.partial(of_box.depth, 3)
            given.update(rim=functools.partial(of_box.rim, 3))
        made[bed] = (
            beds.grow_bed(
                tissue.seed_key(eye.seed),
                bed,
                of_box.padded_box,
                functools.partial(of_box.length, bed),
                depth,
                functools.partial(of_box.barrier, bed),
                functools.partial(of_box.axis, bed),
                places,
                PARAMS,
                UM * layers.traits["lumen"],
                layers.params[PLATEAUS[bed]],
                **given,
            ),
            places,
        )
    return made


def test_a_bed_grows_from_the_fields_of_a_box(
    box: tuple[fields.Drawn, fields.BedFields], grown: dict[int, tuple[beds.Bed, beds.Places]]
) -> None:
    """The fields of a box are what the growth of a bed is told of the tissue: each of
    the three beds grows from them into a net of some thousand pieces with hundreds of
    junctions and with the lumens of capillaries, in mm, and no node that it made lies
    in what its barrier bars. The box holds no tip: a bed reaches about as far beyond it as
    its tips run in their rounds."""
    _, of_box = box
    x0, x1, y0, y1 = of_box.padded_box
    runs = PARAMS["rounds"] * PARAMS["step"] + PARAMS["lattice"] + 0.01
    for bed, (made, places) in grown.items():
        assert len(made.x) > 5000 and len(made.a) > len(made.x), bed
        assert made.counts["pieces_kept"] == len(made.a)
        assert made.counts["junctions_of_three"] > 300, bed
        assert ((made.x >= x0 - runs) & (made.x <= x1 + runs)).all(), bed
        assert ((made.y >= y0 - runs) & (made.y <= y1 + runs)).all(), bed
        in_margin, out_x, out_y = of_box.barrier(bed, made.x, made.y)
        new = ~made.of_place
        assert (in_margin[new] < 1.0).all(), bed
        assert np.allclose(np.hypot(out_x, out_y)[in_margin > 0.0], 1.0), bed
        assert ((made.radius > 1 * UM) & (made.radius < 10 * UM)).all(), bed
        long = np.hypot(made.x[made.a] - made.x[made.b], made.y[made.a] - made.y[made.b])
        per_area = long.sum() / ((x1 - x0) * (y1 - y0))
        assert 10.0 < per_area < 40.0, (bed, per_area)
        assert made.name.dtype == np.uint64 and made.strand.dtype == np.uint64
        assert len(made.place_node) == len(places.xy)
        # a piece has a role of the files of a network, with a kind and in a bed that
        # the format gives that role
        for role in np.unique(made.role).tolist():
            of_role = made.role == role
            assert set(made.kind[of_role]) <= set(interchange.ROLE_KINDS[role]), (bed, role)
            assert bed in interchange.ROLE_BEDS[role], (bed, role)
    # the superficial bed hangs on its places: its pieces are wider where they gather
    # blood, those that gather enough are its arterioles and venules, and its innermost
    # vessels are the terminal ring; those of a deeper bed are its innermost capillaries
    superficial = set(np.unique(grown[1][0].role).tolist())
    assert {7, interchange.RING_ROLE} <= superficial <= {2, 3, 7, interchange.RING_ROLE}
    assert (grown[1][0].factor > 1.0).sum() > 50
    for bed in (2, 3):
        assert set(np.unique(grown[bed][0].role)) == {7, 9}, bed
        assert (grown[bed][0].factor == 1.0).all(), bed


def test_a_grown_bed_lies_in_depth_where_the_fields_put_it(
    eye: wiring.EyePlan,
    box: tuple[fields.Drawn, fields.BedFields],
    grown: dict[int, tuple[beds.Bed, beds.Places]],
) -> None:
    """Every node that a bed made has the depth that the fields give its place: the
    superficial sheet, lowered where a drawn vessel lies over it; the deep bed of the
    layer model; and the intermediate bed as one net on two levels between the two
    limits that the layer model gives it. A place that is a node of a drawn vessel
    keeps the depth of that vessel: the bed gives it none."""
    drawn, of_box = box
    layers = eye.layers

    superficial, places = grown[1]
    new = ~superficial.of_place
    assert places.node.min() >= 0 and (superficial.place_node >= 0).sum() > 50
    assert np.isnan(superficial.depth[~new]).all() and np.isnan(superficial.warp[~new]).all()
    x, y = superficial.x[new], superficial.y[new]
    assert np.array_equal(superficial.depth[new], of_box.depth(1, x, y))
    sheet = layers.bed_depth(1, x, y)
    lowered = superficial.depth[new] > sheet
    assert (superficial.depth[new] >= sheet).all() and 30 < lowered.sum() < 0.1 * len(x)
    near = np.hypot(drawn.x[:, None] - x[lowered][:200], drawn.y[:, None] - y[lowered][:200])
    assert (near.min(axis=0) < 0.08).all()
    assert np.array_equal(superficial.warp[new], of_box.warp_share(x, y))
    assert superficial.warp[new].min() < 0.5 and superficial.warp[new].max() == 1.0
    # a place that a piece came to is the node of the drawn vessels that it was given as
    reached = np.flatnonzero(superficial.place_node >= 0)
    at = superficial.place_node[reached]
    assert superficial.of_place[at].all() and superficial.of_place.sum() == len(reached)
    assert np.array_equal(superficial.x[at], drawn.x[places.node[reached]])
    assert np.array_equal(superficial.y[at], drawn.y[places.node[reached]])

    deep, _ = grown[3]
    assert not deep.of_place.any()
    assert np.array_equal(deep.depth, layers.bed_depth(3, deep.x, deep.y))
    assert np.array_equal(deep.depth, of_box.depth(3, deep.x, deep.y))

    between, _ = grown[2]
    x, y = between.x, between.y
    surfaces, thickness = layers.boundaries(x, y), layers.thickness(x, y)
    of_ipl, of_inl = layers.params["icp_limits"]
    keep = UM * PARAMS["icp_keep_um"]
    top = surfaces["z_gcl_ipl"] + of_ipl * thickness["ipl"] + keep
    bottom = surfaces["z_ipl_inl"] + of_inl * thickness["inl"] - keep
    own = layers.blend(2, x, y) == 1.0
    assert 0.9 * len(x) < own.sum() < len(x) and (bottom > top).all()
    assert (between.depth[own] >= top[own] - 1e-12).all()
    assert (between.depth[own] <= bottom[own] + 1e-12).all()
    share = (between.depth[own] - top[own]) / (bottom - top)[own]
    assert (share < 0.3).mean() > 0.3 and (share > 0.7).mean() > 0.3
    # towards the zone it is on its way to the single sheet, 2 um above it
    sheet = layers.single_sheet(x, y) - UM * layers.params["one_offset"]
    assert (between.depth >= np.minimum(top, sheet) - 1e-12).all()
    assert (between.depth <= np.maximum(bottom, sheet) + 1e-12).all()
    for bed in (2, 3):
        made, _ = grown[bed]
        assert set(np.unique(made.warp)) == {PARAMS["ring_warp"], 1.0}, bed
        assert np.array_equal(made.warp == PARAMS["ring_warp"], made.on_edge), bed

    # the three beds lie under each other where each lies at its own depth
    far = np.hypot(superficial.x, superficial.y) > 1.0
    assert np.nanmean(superficial.depth[far]) < between.depth.mean() < deep.depth.mean()
    # and a tip of a bed leaves its plane only where the bed below stands
    for bed in (1, 2):
        dives = grown[bed][0].dives
        assert len(dives) > 50, bed
        assert stands(of_box, bed + 1)(dives["x"].to_numpy(), dives["y"].to_numpy()).all()
    assert len(deep.dives) == 0


def request_of_the_box(
    eye: wiring.EyePlan,
    drawn: fields.Drawn,
    of_box: fields.BedFields,
    superficial: beds.Bed,
    places: beds.Places,
) -> nerve_fibre.NerveFibreRequest:
    """What stands in the box when the bed of the nerve fibre layer is laid, as a
    request. The graph of the box has the nodes of the drawn vessels first and then
    the nodes that the superficial bed made; a place of that bed is the drawn node
    that it was given as, and no node of the bed."""
    number = np.full(len(superficial.x), -1, dtype=np.int64)
    reached = np.flatnonzero(superficial.place_node >= 0)
    number[superficial.place_node[reached]] = places.node[reached]
    new = ~superficial.of_place
    number[new] = len(drawn.x) + np.arange(int(new.sum()))
    twigs = twigs_of_the_box(eye, drawn)
    arterial = twigs["vessel"] == ARTERY
    feeding = twigs[arterial & (twigs["number"] < 6)]
    fed, pathway = feeding["node"].to_numpy(), feeding["pathway"].to_numpy()
    drained = twigs["node"].to_numpy()[~arterial]
    return nerve_fibre.NerveFibreRequest(
        key=tissue.seed_key(eye.seed),
        layers=eye.layers,
        plan=eye,
        box=of_box.padded_box,
        drawn=drawn,
        nodes=pd.DataFrame(
            {
                "node": number[new],
                "x": superficial.x[new],
                "y": superficial.y[new],
                "depth": superficial.depth[new],
                "lean": superficial.lean[new],
            }
        ),
        pieces=pd.DataFrame(
            {
                "a": number[superficial.a],
                "b": number[superficial.b],
                "name": superficial.name,
            }
        ),
        feeding=pd.DataFrame(
            {"node": fed, "x": drawn.x[fed], "y": drawn.y[fed], "pathway": pathway}
        ),
        draining=pd.DataFrame(
            {"node": drained, "x": drawn.x[drained], "y": drawn.y[drained]}
        ),
        lumen=UM * eye.layers.traits["lumen"],
        params=PARAMS,
    )


def assert_the_lean_says_which_way_the_blood_runs(
    request: nerve_fibre.NerveFibreRequest, fed_at: np.ndarray, drained_at: np.ndarray
) -> None:
    """Hold the sign of the lean of a request, and the direction of its pieces.

    The lean of a node is the way along its bed to where the bed is drained less the
    way from where it is fed, so it is large beside a feeding place and small beside a
    draining one: of the nodes whose lean is among the largest twentieth of those that
    have one, more than three in four lie nearer in the plane to a place that feeds the
    bed (``fed_at``, (n, 2)) than to one that drains it (``drained_at``), and of those
    of the least twentieth fewer than one in four. A piece runs from its node a to its
    node b as its blood does, away from the feed and towards the drain, so the lean
    falls along it: among the pieces whose two ends both have a lean, those along
    which it falls are several times those along which it rises (a piece on no way of
    the blood stands as it was made, and is either).
    """
    nodes = request.nodes
    lean = nodes["lean"].to_numpy()
    at = nodes[["x", "y"]].to_numpy()
    has = lean != 0.0
    assert (lean > 0.0).sum() > 300 and (lean < 0.0).sum() > 300
    to_feed, _ = cKDTree(fed_at).query(at)
    to_drain, _ = cKDTree(drained_at).query(at)
    nearer_to_the_feed = to_feed < to_drain
    low, high = np.quantile(lean[has], [0.05, 0.95])
    largest, least = has & (lean >= high), has & (lean <= low)
    assert largest.sum() > 30 and least.sum() > 30
    assert nearer_to_the_feed[largest].mean() > 0.75
    assert nearer_to_the_feed[least].mean() < 0.25

    of_node = pd.Series(lean, index=nodes["node"].to_numpy())
    pieces = request.pieces
    first = of_node.reindex(pieces["a"].to_numpy()).to_numpy()
    second = of_node.reindex(pieces["b"].to_numpy()).to_numpy()
    with np.errstate(invalid="ignore"):
        both = (first != 0.0) & (second != 0.0) & np.isfinite(first) & np.isfinite(second)
    falls, rises = (first[both] > second[both]).sum(), (first[both] < second[both]).sum()
    assert both.sum() > 1000 and falls > 0.5 * both.sum() and falls > 5 * rises


def test_the_bed_of_the_nerve_fibre_layer_is_laid_on_a_grown_bed_and_the_drawn_vessels(
    eye: wiring.EyePlan,
    box: tuple[fields.Drawn, fields.BedFields],
    grown: dict[int, tuple[beds.Bed, beds.Places]],
) -> None:
    """A request of the bed of the nerve fibre layer is made of what the other modules
    hand on as they hand it on: the plan of the eye, the drawn vessels of the box, the
    nodes of the grown superficial bed with their depth and their lean and its pieces
    with their names. The rule of radial capillaries lays its bed in it, in the nerve
    fibre layer, and ties it to nodes that the request lists and to no other."""
    drawn, of_box = box
    superficial, places = grown[1]

    request = request_of_the_box(eye, drawn, of_box, superficial, places)
    bed = nerve_fibre.radial_capillaries(request)

    assert request.drawn is drawn and isinstance(request.drawn, fields.Drawn)
    assert np.isfinite(request.nodes["depth"]).all() and len(request.nodes) > 5000
    # the lean of a node is the way to where its bed is drained less the way from where
    # it is fed: large beside the places that feed the bed as it was grown here, small
    # beside those that drain it, and falling along a piece as its blood runs
    assert_the_lean_says_which_way_the_blood_runs(
        request, places.xy[places.what == FEEDING], places.xy[places.what == DRAINING]
    )

    assert bed.record["rule"] == "radial capillaries" and bed.record["capillaries"] > 20
    assert len(bed.x) == bed.record["nodes"] and len(bed.a) == bed.record["pieces"]
    layer = eye.layers.thickness(bed.x, bed.y)["nfl"]
    assert (bed.depth >= 10 * UM - 1e-15).all() and (bed.depth < layer).all()
    assert ((bed.radius > 2 * UM) & (bed.radius < 6 * UM)).all()
    assert bed.reach + 0.15 <= PARAMS["halo"]

    joins = bed.joins
    assert len(joins) == 2 * bed.record["capillaries"] and set(joins["role"]) <= {10, 2, 3}
    to_the_bed, fed, drained = (joins["role"] == role for role in (10, 2, 3))
    assert to_the_bed.sum() > 30
    assert set(joins["node"][to_the_bed]) <= set(request.nodes["node"])
    assert joins["node"][to_the_bed].min() >= len(drawn.x)
    assert set(joins["node"][fed]) <= set(request.feeding["node"])
    assert set(joins["node"][drained]) <= set(request.draining["node"])
    assert joins["node"][fed | drained].max() < len(drawn.x)
    assert (joins["pathway"][~fed] == -1).all()
    of_node = request.feeding.drop_duplicates("node").set_index("node")["pathway"]
    assert joins["pathway"][fed].tolist() == of_node[joins["node"][fed]].tolist()
    assert set(joins["pathway"][fed]) <= set(eye.pathways["name"])
    # a join has a role that the format gives a piece of the bed of the nerve fibre
    # layer, and belongs to a pathway only with a role that can
    for role in set(joins["role"]):
        assert interchange.NFL_BED in interchange.ROLE_BEDS[role], role
    assert set(joins["role"][joins["pathway"] >= 0]) <= set(interchange.PATHWAY_ROLES)
    names = np.r_[bed.name, joins["name"].to_numpy()]
    assert names.dtype == np.uint64 and len(np.unique(names)) == len(names)


@pytest.mark.parametrize("fixture", ("small_field", "small_field_under_the_other_rule"))
def test_a_field_hands_the_bed_of_the_nerve_fibre_layer_what_its_rule_reads(
    fixture: str, request: pytest.FixtureRequest
) -> None:
    """The request that ``capillaries`` makes for the generator of the bed of the nerve
    fibre layer, held on a field of the session under either rule for what a network
    draws, as the generator reads it.

    Its nodes are the nodes of the superficial bed of the field, each with the lean
    that growth gave it, and its pieces run as growth turned them: the lean is large
    beside the places that feed that bed and small beside those that drain it, and
    falls along a piece. Its feeding nodes are, for every arterial pathway of the
    field, the first six rows of its twig that are nodes of the box, counted from the
    terminal, each under the name of its pathway; its draining nodes lie on veins. And
    its box is the one in which the beds were grown, which is wider than the built box
    by the pad of the lattices.
    """
    build = request.getfixturevalue(fixture)
    asked = build.nerve_fibre.request
    grown, drawn, plan = build.beds[interchange.SUPERFICIAL], build.drawn, build.plan

    # nodes and pieces are those of the grown bed, with its lean and in its direction
    of_bed = ~grown.bed.of_place
    assert np.array_equal(asked.nodes["node"], grown.node[of_bed])
    assert np.array_equal(asked.nodes["lean"], grown.bed.lean[of_bed])
    assert np.array_equal(asked.pieces["a"], grown.node[grown.bed.a])
    assert np.array_equal(asked.pieces["b"], grown.node[grown.bed.b])
    assert np.array_equal(asked.pieces["name"], grown.bed.name)
    standing = grown.places
    what = np.asarray(standing.what)
    assert_the_lean_says_which_way_the_blood_runs(
        asked, standing.xy[what == FEEDING], standing.xy[what == DRAINING]
    )

    # the feeding nodes: the first six rows of every arterial twig, from its terminal
    of_row = np.full(len(plan.table), -1, dtype=np.int64)
    rows = np.flatnonzero(drawn.row >= 0)
    of_row[drawn.row[rows]] = rows
    expected: list[tuple[int, int]] = []
    longer_twigs = 0
    for name, pathway in sorted(build.pathways.items(), key=lambda named: named[1].terminal):
        if pathway.vessel != ARTERY:
            continue
        on_twig = [
            int(of_row[row]) for row in plan.twig(pathway.terminal) if of_row[row] >= 0
        ]
        longer_twigs += len(on_twig) > 6
        expected += [(node, int(name)) for node in on_twig[:6]]
    fed = asked.feeding
    assert longer_twigs > 10 and len(expected) > 200
    assert list(zip(fed["node"].tolist(), fed["pathway"].tolist())) == expected
    assert fed.groupby("pathway").size().max() == 6
    assert (drawn.vtype[fed["node"].to_numpy()] == ARTERY).all()
    assert np.array_equal(fed["x"], drawn.x[fed["node"].to_numpy()])

    # the draining nodes: rows of venous twigs, each once
    drained = asked.draining["node"].to_numpy()
    assert len(drained) > 50 and len(np.unique(drained)) == len(drained)
    assert (drawn.vtype[drained] == VEIN).all()
    venous = {
        int(of_row[row])
        for pathway in build.pathways.values()
        if pathway.vessel == VEIN
        for row in plan.twig(pathway.terminal)
    }
    assert set(drained.tolist()) <= venous

    # the box is that of the growth of the beds, beyond the built box on every side
    assert asked.box == build.fields.padded_box
    (x0, x1, y0, y1), (bx0, bx1, by0, by1) = asked.box, build.box
    assert x0 < bx0 and bx1 < x1 and y0 < by0 and by1 < y1
    assert asked.plan is plan and asked.layers is build.layers and asked.drawn is drawn
    assert asked.params == build.params and asked.lumen == build.lumen
