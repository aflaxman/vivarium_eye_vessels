"""The pins of what a field with side trees is made of, measured again: the forest of the made-up tissue
(tests/test_retina_side_trees.py), the bed of the planted tissue (tests/test_retina_lines.py), the crowns of the made-up
tissue (tests/test_retina_crowns.py) and the small field of the eye 12 (tests/test_retina_capillaries_side_trees.py).

    run.sh wt measure_pins.py [forest] [lines] [crowns] [field] [--write]

When the defaults of the numbers are set anew, only the field moves (measure_pins.py field --write): the other three are
grown with numbers that stand in their test files. Without a name all four are measured; with --write the numbers are
written over the old ones in the files, else they are printed. The numbers are computed by the functions of the test files themselves. The digests of a pin are those of a
machine whose numbers are computed as here: the entry "computed" says which, and the field is measured only where
numpy computes as the reference networks ask (reference.sources). Two minutes and 0.6 GB, nearly all for the field.
Another field of the same file is not pinned.
"""
import re
import sys
from pathlib import Path

import numpy as np

TESTS = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/joined/tests")


def as_text(value):
    """A number as it is written into a test file: a float in full, a whole number plain."""
    return repr(float(value)) if isinstance(value, (float, np.floating)) else repr(int(value))


def forest():
    import test_retina_side_trees as tests

    with np.errstate(all="raise"):
        found = tests.forest_of_the_tests()
    kinds = (("ARTERY", tests.ARTERY), ("VEIN", tests.VEIN))
    nodes = ", ".join(f"{name}: {int((found.vtype == kind).sum())}" for name, kind in kinds)
    trees = ", ".join(f"{name}: {int((found.port_vtype == kind).sum())}" for name, kind in kinds)
    lines = [
        "THE_FOREST_OF_THE_TESTS: dict[str, Any] = dict(",
        f'    sha256="{tests.digest(found)}",',
        f'    computed="{tests.how_numbers_are_computed_here()}",',
        f"    nodes={{{nodes}}},",
        f"    trees={{{trees}}},",
        f"    generations={np.bincount(found.generation, minlength=3).tolist()},",
        f"    lumens_mm={as_text(found.lumen.sum())},",
        f"    thinned_mm={as_text(found.thinned.sum())},",
        "    record=dict(",
        *(f"        {name}={as_text(count)}," for name, count in sorted(found.record.items())),
        "    ),",
        ")",
    ]
    return "test_retina_side_trees.py", [(r"THE_FOREST_OF_THE_TESTS: dict\[str, Any\] = dict\(\n.*?\n\)", "\n".join(lines))]


def lines():
    import test_retina_lines as tests

    with np.errstate(all="raise"):
        found = tests.bed_of_the_tissue()
    rows = [
        "THE_BED_OF_THE_TISSUE: dict[str, Any] = dict(",
        f'    sha256="{tests.digest(found)}",',
        f'    computed="{tests.how_numbers_are_computed_here()}",',
        f"    lines_mm={as_text(tests.lines_of(found).long.sum())},",
        "    counts=dict(",
        *(f"        {name}={as_text(count)}," for name, count in sorted(found.counts.items())),
        "    ),",
        ")",
    ]
    return "test_retina_lines.py", [(r"THE_BED_OF_THE_TISSUE: dict\[str, Any\] = dict\(\n.*?\n\)", "\n".join(rows))]


def crowns():
    import test_retina_crowns as tests

    with np.errstate(all="raise"):
        found = tests.of_the_tissue()
    rows = [
        "THE_CROWNS_OF_THE_TESTS: dict[str, Any] = dict(",
        f'    sha256="{tests.digest(found)}",',
        f'    computed="{tests.how_numbers_are_computed_here()}",',
        *(f"    {name}={as_text(count)}," for name, count in tests.counts(found).items()),
        ")",
    ]
    return "test_retina_crowns.py", [(r"THE_CROWNS_OF_THE_TESTS: dict\[str, Any\] = dict\(\n.*?\n\)", "\n".join(rows))]


def field():
    from conftest import SMALL_FIELD
    from reference import sources
    from test_retina_capillaries import THE_EYE_OF_THE_SMALL_FIELD, counted, node_table_of, sampled, whole_of

    from vivarium_eye_vessels.retina import capillaries, network, plexus, wiring

    state = plexus.run(12)
    eye = (state, network.vessel_network(state, 12))
    assert sources.in_reference_environment(), "numbers are computed otherwise here than where the pin is asked"
    assert node_table_of(eye) == THE_EYE_OF_THE_SMALL_FIELD, "another eye than that of the pin"
    np.seterr(all="raise")
    of_layers = capillaries.eye_layers(state, capillaries.SIDE_TREE_LAYERS)
    plan = wiring.eye_plan(*eye, {"side_trees": 1}, of_layers)
    made = capillaries._built(*eye, *SMALL_FIELD, plan=plan).result
    np.seterr(all="warn")
    found = counted(made)

    def number(value, digits=9):
        text = f"{value:.{digits}g}"
        return text if "." in text else text + ".0"

    numbers = [
        "THE_SMALL_FIELD_WITH_SIDE_TREES: dict[str, Any] = {",
        f'    "whole": "{whole_of(made)}",',
        f'    "nodes": {found["nodes"]},',
        f'    "pieces_by_role": {found["pieces_by_role"]},',
        f'    "length_by_bed_mm": [{", ".join(number(v) for v in found["length_by_bed_mm"])}],',
        '    "radius_by_role_um": [',
        *(f"        {number(v)}," for v in found["radius_by_role_um"]),
        "    ],",
        "}",
    ]
    rows = []
    for row in sampled(made):
        places = " ".join(f"{v:+.10f}" for v in row[:6])
        rows.append(f"{places} {row[6]:.13f} {int(row[7])} {int(row[8])} {int(row[9])}")
    return "test_retina_capillaries_side_trees.py", [
        (r"THE_SMALL_FIELD_WITH_SIDE_TREES: dict\[str, Any\] = \{\n.*?\n\}", "\n".join(numbers)),
        (
            r'PIECES_OF_THE_SMALL_FIELD_WITH_SIDE_TREES = """\n.*?\n"""',
            'PIECES_OF_THE_SMALL_FIELD_WITH_SIDE_TREES = """\n' + "\n".join(rows) + '\n"""',
        ),
    ]


if __name__ == "__main__":
    asked = [name for name in sys.argv[1:] if not name.startswith("--")] or ["forest", "lines", "crowns", "field"]
    for name in asked:
        file, blocks = {"forest": forest, "lines": lines, "crowns": crowns, "field": field}[name]()
        path = TESTS / file
        text = path.read_text(encoding="utf-8")
        for pattern, new in blocks:
            text, count = re.subn(pattern, lambda _, new=new: new, text, flags=re.S)
            assert count == 1, (file, pattern, count)
            print(new, flush=True)
        if "--write" in sys.argv:
            path.write_text(text, encoding="utf-8")
            print("written to", path.name)
