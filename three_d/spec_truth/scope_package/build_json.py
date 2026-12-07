"""Write the scope of the package side as JSON: every numbered statement of the text
with its places, the tables of the text as rows, the numbers of the probe, and the lists
that the next stage reads first.

    python -B build_json.py SPEC_TRUTH_FOLDER
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

KEY_POINTS = [
    "The largest cover over the cells of a slab is today's 2D lumen label exactly only on "
    "the fine pixels (four to an A-scan in each axis); averaged to A-scans first it falls "
    "short by 0.047 (superficial) and 0.061 (all) on average and by up to 0.55 in a pixel "
    "[statements 79, 89 to 91; probe on prototype eye 6001 with plex_3mm; "
    "octa/labels.py:2620-2622, octa/scene.py:1627-1643 of the instrument's branch].",
    "Even on the fine pixels the label needs three things that the cells do not hold: the "
    "cells of the slab at every A-scan (Slab.first, Slab.end, which follow the rule of the "
    "preset and the surfaces), the shifts of the scan (whole fine pixels, up to 24, in "
    "general no whole A-scans) and the flip of a left eye [statements 73, 83 to 88, 92; "
    "octa/scene.py:1612-1624, CLAUDE.md:155 of the instrument's branch].",
    "The cover of a cell is an en face share of the preset's inset lumen drawn as a level "
    "tube, repeated in every cell that the lumen touches; it is no share of volume and not "
    "the graph's lumen [statements 64 to 68, 93; octa/raster.py:27-59, octa/scene.py:1476-1479].",
    "The depth axis of a scene is not fixed: k_top and the number of cells follow the "
    "deepest slab of the preset and the eye (68 cells for plex_3mm, 45 on the grid of "
    "angiovue_3mm, same prototype network), k may be negative, and no column of a row "
    "records either [statements 60, 61, 50; octa/scene.py:1572-1609; probe; scratch README "
    "of the truth, lines 125-127].",
    "The closing step reads run.json and the rows and renders nothing, there is no table "
    "of scenes, the check knows two-dimensional shapes of label arrays only and holds only "
    "files in the folders of _FOLDERS that end as _ENDINGS: a file of a scene has to be "
    "written while the scene is in memory, and what the README or the check says of it "
    "has to come from a row or a constant [statements 20 to 24; octa/dataset.py:4986-4988, "
    "4776-4792, 364-375, 4835-4843].",
    "The four files of a network are written only with --keep-networks, once per scene "
    "under e<eye>_f<field>_p<number of the preset>, never flipped, and never for networks "
    "of before the format, for which keeping is refused [statements 9 to 12, 53; "
    "octa/dataset.py:2848-2857, 1744-1748].",
    "A left eye is flipped by stored[:, ::-1], which is left to right for a 2D array and "
    "top to bottom for an array of (depth, rows, columns) [statement 52; "
    "octa/dataset.py:2658-2662].",
    "Crossings stand only in the description of a network, as x, y and artery_on_top: "
    "drawn arteries against drawn veins, over the built box and not the field (269 listed, "
    "76 in the 3 mm field of the prototype), without rows, pieces or depths; the "
    "instrument reads none of it, and artery_on_top is the planned order, not read off the "
    "depths [statements 118 to 124; retina/interchange.py:285, retina/capillaries.py:1759-1765, "
    "retina/fields.py:363-367 of the port; capillary specification, lines 1807-1836].",
    "The role tables differ: twelve roles in the port, thirteen on the instrument's and "
    "the development branch; kind (1, 2, 3) and bed (0 to 4) are the stable codes, and a "
    "role number may still change without a new version of the format [statements 107 to "
    "110; retina/interchange.py:62-77, 166-174 of the port].",
    "In the port's networks the inner surface z_ilm is 0 everywhere, depth is counted from "
    "the inner limiting membrane of the layer model and may be negative, and the default "
    "network has no solved flow, so no speed [statements 62, 112, 117; "
    "retina/capillaries.py:1692, 1770, 2295 of the port].",
    "Memory: the bounds of the data set are set so that a 6 mm scene with two scans and "
    "their labels takes 1.7 to 1.9 GB of the 2 GB that a process may take, and the scratch "
    "raster of true tubes needed up to 1,123 MB of new memory at 6 mm [statements 40, 44, "
    "45; octa/dataset.py:245-253; scratch README of the truth, lines 222-226].",
    "No library for NIfTI, HDF5 or Zarr is declared or installed, and an undeclared import "
    "fails a test; what the data set writes today with writers that give the same bytes is "
    ".npz (a deflated zip without the time of writing), parquet, PNG and JSON [statements "
    "8, 167 to 170; setup.py:15-27, tests/test_packaging.py:102-113, octa/dataset.py:999-1043].",
    "Tests fix today's layout by exact counts and lists and change with any new file: the "
    "lines of code of the README (9 and 5), the list of the tables, the endings of the "
    "picture places, the 128 public names, and the exact set of numpy names of the raster, "
    "outside which the scratch raster uses eighteen [statements 29, 31, 70; "
    "tests/test_octa_dataset.py:1345, 3792-3821, tests/test_octa_package.py:206, "
    "tests/test_octa_raster.py:1345-1388].",
    "The notice covers '[Left out of this copy: words of the notice of three device presets.]'; a data "
    "set carries it in its README, in dataset.json and in meta.json of a harness folder "
    "and in no other file; whether a truth volume on the grid of such a preset is a label "
    "rendered with it is said nowhere [statements 156 to 166; the notice file; instrument's "
    "specification, lines 5029-5031; octa/dataset.py:3928-3963, 3731-3732, 3283].",
    "The workflow of continuous integration stops the tests after 45 minutes; the tests "
    "of the three branches, summed by me and not measured together, are about 48 minutes "
    "on the shared four-core machine, and a run of all tests already reaches 2.0 to 2.1 GB "
    "[statements 175 to 178; .github/workflows/build.yml:47; CLAUDE.md:15-20 of the "
    "instrument's branch; CLAUDE.md:19 of the port].",
]

NOT_SETTLED = [
    "Which role table is the format at the merge (the port's twelve or the thirteen of the "
    "other two branches), and so what a stored role number would mean; kind and bed do not "
    "depend on it.",
    "Whether the description of a network will carry the rows, pieces or depths of a "
    "crossing. Today it has x, y and artery_on_top, and a reader has to find the two "
    "vessels by geometry.",
    "Whether artery_on_top agrees with the saved depths at every crossing of a network of "
    "the port. The specification counts lumens through each other in 6 of 623 crossings; "
    "no network of the port was at hand.",
    "Whether the grid of a truth volume is that of a scene. A scene's depth axis, its "
    "centre (fixation offset) and its drawn lumen (inset) are the preset's; the tubes are "
    "the eye's. The plan says one volume per scene on the model's own grid.",
    "Whether a truth volume of a left eye is flipped as its labels are, or kept as its "
    "network files are. The code has both conventions.",
    "The words of the notice, which may change before the merge, and whether a truth volume "
    "and the crossings on the grid of a preset under the notice are covered by them.",
    "How long the merged tests take on a runner of the workflow, against its 45 minutes.",
    "Whether tubes can be drawn in the process of a 6 mm scene with its scans and labels "
    "under 2 GB: the two measurements are of different patterns and of code that frees "
    "nothing for the other.",
    "Which statement on z_ilm stands at the merge: the format and the port's document "
    "allow a negative inner surface, the port's code and the capillary specification write "
    "0 everywhere.",
]

NOT_CHECKED = [
    "No network of the port: none was at hand. Section 3 is read from its code and its "
    "documents; the pieces of at most 12 and 12.5 um are taken from the two specifications.",
    "The probe ran on one prototype network (eye 6001, 3 mm) through the legacy adapter "
    "with one preset (plex_3mm), twice with the same numbers. No 6 mm field, no preset "
    "with two volumes, no displaced scan.",
    "No test of any branch and no workflow was run. Test times and peaks are those that "
    "the documents of the branches state.",
    "Not read: motion.py, compose.py, randomise.py; presets.py beyond the slab rule and "
    "the patterns; docs/validation.md; the capillary specification beyond its section 3.4 "
    "and a search for the word crossings; beds.py, places.py, nerve_fibre.py and wiring.py "
    "of the port beyond the lines cited; addendum 1 of the protocol.",
    "The instrument's specification was read in its sections 6 (head, 6.1, 6.2), 7.3, 7.4, "
    "12 and the entry D26 of 10.2, not whole.",
    "Which distribution brings tifffile and imageio into the environment.",
    "No file of the eyes 6007 and 6008 was opened. One listing of the prototype folder "
    "showed their names and sizes.",
]

FOR_THE_OWNER = [
    "[Left out of this copy: a passage written for the owner of the project.]",
    "The plan's decision 2 (the graph and the truth volume enter format version 1 before "
    "its review) stands at its default, yes. Nothing on the package side speaks against "
    "it: no data set has left the machine, and the branch's own rule makes a change a new "
    "version only from the first data set that is passed on. If there is no answer: yes.",
]

FOR_THE_COORDINATOR = [
    "A listing of the prototype folder (ls) showed the names and sizes of the files of the "
    "eyes 6007 and 6008. None was opened, and no number of them is in my files.",
    "The plan's sentence 'The largest en face share over a slab is today's 2D lumen label, "
    "exactly' holds on the fine pixels only. On A-scans it fails by the numbers of key "
    "point 1. The scratch README says the same; the designers have to choose which the "
    "specification means.",
    "The port's docs/model.md (section 12.4, lines 2120-2122) still says that the inner "
    "surface is negative where a drawn vessel rises above the layer model; its code "
    "(capillaries.py:1692) writes 0 everywhere. A line for the port's fix.",
    "After the merge of the port the data set command grows its eyes through "
    "capillaries.network; that path has run with stand-ins of the two modules only "
    "(octa/dataset.py:24-28). The signatures of the port fit the calls.",
    "My sum of the test times (about 48 minutes against the workflow's 45) is arithmetic "
    "on three statements of three branches, not a measurement.",
    "Two scripts and their prints lie in scope_package/: probe_cells.py with "
    "probe_cells_eye6001_plex_3mm.json, and facts.py with facts.txt. Both ran under nice, "
    "a memory limit and a timeout; the folder holds under 1 MB.",
    "The scope text states no number of a preset under the notice but counts and sizes of "
    "its pattern (A-scans, field, volumes, pitch).",
]


def refs_of(text: str) -> list[str]:
    """The places that a statement cites: what stands in square brackets."""
    return [found.strip() for found in re.findall(r"\[([^\[\]]+)\]", text)]


def parsed(markdown: str) -> list[dict[str, Any]]:
    """The sections of the text, each with its numbered statements and its tables."""
    sections: list[dict[str, Any]] = []
    for line in markdown.splitlines():
        heading = re.match(r"^(#{2,3}) (.*)$", line)
        if heading:
            sections.append(
                {"level": len(heading.group(1)), "title": heading.group(2), "statements": []}
            )
            continue
        if not sections:
            continue
        section = sections[-1]
        statement = re.match(r"^(\d+)\. (.*)$", line)
        if statement:
            text = statement.group(2)
            section["statements"].append(
                {"number": int(statement.group(1)), "text": text, "places": refs_of(text)}
            )
        elif line.startswith("|") and not re.match(r"^\|[-| ]+\|$", line):
            cells = [cell.strip() for cell in line.strip("|").split(" | ")]
            section.setdefault("table", []).append(cells)
        elif line.startswith("> "):
            section.setdefault("quoted", []).append(line[2:])
        elif line.startswith("- "):
            section.setdefault("items", []).append(line[2:])
    return sections


def main(folder: Path) -> None:
    """Build the JSON beside the text."""
    text = (folder / "scope_package.md").read_text(encoding="utf-8")
    sections = parsed(text)
    statements = [s for section in sections for s in section["statements"]]
    numbers = [s["number"] for s in statements]
    assert numbers == list(
        range(1, len(numbers) + 1)
    ), "the statements are not numbered in a row"
    probe = json.loads(
        (folder / "scope_package" / "probe_cells_eye6001_plex_3mm.json").read_text()
    )
    result = {
        "what": "The package side of the truth volume: what the code and its documents "
        "hold on 5 December 2026. Facts for the designers; no design.",
        "text": str(folder / "scope_package.md"),
        "lines_of_the_text": len(text.splitlines()),
        "statements": len(statements),
        "how_a_place_is_cited": next(
            section.get("items", [])
            for section in sections
            if section["title"].startswith("0.")
        ),
        "key_points": KEY_POINTS,
        "sections": sections,
        "probe": probe,
        "facts": (folder / "scope_package" / "facts.txt")
        .read_text(encoding="utf-8")
        .splitlines(),
        "not_settled": NOT_SETTLED,
        "not_checked": NOT_CHECKED,
        "for_the_owner": FOR_THE_OWNER,
        "for_the_coordinator": FOR_THE_COORDINATOR,
        "files": [
            str(folder / "scope_package.md"),
            str(folder / "scope_package.json"),
            str(folder / "scope_package" / "probe_cells.py"),
            str(folder / "scope_package" / "probe_cells_eye6001_plex_3mm.json"),
            str(folder / "scope_package" / "facts.py"),
            str(folder / "scope_package" / "facts.txt"),
            str(folder / "scope_package" / "build_json.py"),
        ],
    }
    out = folder / "scope_package.json"
    out.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        out,
        out.stat().st_size,
        "bytes;",
        len(statements),
        "statements;",
        len(sections),
        "sections",
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
