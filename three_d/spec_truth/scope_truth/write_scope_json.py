"""Write the result of the stage "what the scratch truth is" as one JSON file, and put
the time of writing into it and into the text for the designers.

Usage: write_scope_json.py SPEC_TRUTH_DIR CLOCK

Numbers of this stage's own probes are read from their files; every other number is a
number of a file that its entry names.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

T = "three_d/exp1/truth/"
C = T + "check/"
P = "three_d/exp1/protocol/protocol.md"
A2 = "three_d/exp1/protocol/addendum_2.md"
O = "wt/octa_base/src/vivarium_eye_vessels/octa/ (instrument branch, commit 772b677)"
S = "three_d/spec_truth/scope_truth/"


def spread(values: list[float], digits: int = 2) -> list[float]:
    """The least and the greatest of the values; whole numbers with ``digits`` 0."""
    if digits == 0:
        return [int(round(min(values))), int(round(max(values)))]
    return [round(min(values), digits), round(max(values), digits)]


def main() -> None:
    root, clock = Path(sys.argv[1]), sys.argv[2]
    own = root / "scope_truth"
    grid = json.load(open(own / "probe_model_grid_angiovue_3mm.json"))
    thin = json.load(open(own / "probe_thin_and_crossings.json"))
    cost = json.load(open(own / "own_cost_eye6001_3mm.json"))
    eyes = grid["eyes"]
    mb = 1e-6

    def of(name: str, *path: str) -> list[Any]:
        out = []
        for eye in eyes.values():
            value: Any = eye[name]
            for key in path:
                value = value[key]
            out.append(value)
        return out

    packed_each = {
        name: spread([v * mb for v in of("packed_bytes_each", name)])
        for name in eyes["6001"]["packed_bytes_each"]
    }
    thin_share = {
        name: spread(
            [
                100.0 * e["share_of_capillary_length_thinner_than_a_fine_column"][name]
                for e in thin["eyes"].values()
            ],
            3,
        )
        for name in thin["fine_column_um_by_preset"]
    }
    steep = {
        bed: spread(
            [
                100.0 * e["share_of_length_steeper_than_45_degrees_by_bed"][bed]
                for e in thin["eyes"].values()
            ],
            1,
        )
        for bed in "01234"
    }

    result: dict[str, Any] = {
        "stage": "scope_truth: what the scratch truth in depth is, exactly",
        "written_utc": clock,
        "text_for_the_designers": "three_d/spec_truth/scope_truth.md",
        "designs_nothing": True,
        "key_to_sources": {
            "T/": T,
            "C/": C,
            "P:n": "line n of " + P,
            "A2:n": "line n of " + A2,
            "O/": O,
            "S/": S,
            ":n": "line n of T/tubes.py (SHA-256 c1cd2ef25d0dcf7f9a450c1a9d7a025b4b7e43127f66e80b277dc968d1a472ed, 869 lines)",
            "paths": "all under the scratchpad of the session",
        },
        "read": {
            "whole": [
                "three_d/spec_truth/inputs/plan_of_the_judge.md",
                "T/README.md, tubes.py, measure.py, faults.py, test_tubes.py, against_level_tubes.py, positive_class.py, "
                "through_a_scan.py, look_bed0.py, look_bed0_raw.py, summarise_faults.py, run_all.sh and its log",
                "the number files of T/ (of files that hold eight eyes: the sums and the entries of eyes 6001 to 6006)",
                "C/: every script, the logs of the mend, the number files",
                "P: sections 2.1 to 2.4 (lines 67-156), 3 (lines 322-600), 12 (lines 1120-1269)",
                "A2: 1.5 and 1.7 (lines 143-197)",
            ],
            "in_part": [
                "O/scene.py lines 150-235, 296-430, 505-840, 1121-1719; O/raster.py lines 1-75; O/surfaces.py lines 1-135, "
                "213-232; O/acquire.py lines 368-382, 631-716; O/labels.py lines 356-366; O/dataset.py lines 20-100; "
                "O/presets_noncommercial.py lines 1-80",
                "wt/port_base/src/vivarium_eye_vessels/retina/interchange.py: the lines that name crossings and the "
                "constants of the format",
                "three_d/spec_truth/inputs/scope_code.json: the entries on sizes and seconds",
            ],
            "disclosure": "C/walls.json was printed whole and holds one line each for eyes 6007 and 6008 (walls and "
            "lumens of their networks). Nothing of those two lines is used. Every other file with entries of those eyes "
            "was read for its sums and for eyes 6001 to 6006 only. Logs that repeat a number file (T/*.log, C/*.log but the logs of the mend and of the chain) were not opened.",
        },
        "ran": {
            "when": "5 December 2026, 09:20 to 09:28 UTC; one process at a time, nice 15, memory limit 4 GB, timeout 600 s",
            "instrument": "the branch wip/octa-instrument at commit 772b677, not the experiment's snapshot",
            "runs": [
                {
                    "what": "the scratch code's own planted tests: T/test_tubes.py (10), C/test_planted.py (12), "
                    "C/test_length_in_field.py (1)",
                    "result": "23 passed in 4.7 s; 23 passed again with numpy.seterr(all='raise')",
                },
                {
                    "what": "T/measure.py digest, eye 6001, 3 mm",
                    "result": "the 27 SHA-256 digests (13 arrays of the model grid, 13 of the experiment grid, the en face "
                    "share) equal T/digest_eye6001_3mm_third.json and C/digest_first.json; the same again under a numpy "
                    "that raises",
                    "file": S + "own_digest_eye6001_3mm.json",
                },
                {
                    "what": "T/measure.py cost, eye 6001, 3 mm",
                    "result": {
                        k: cost[k]
                        for k in (
                            "scene_seconds",
                            "draw_seconds",
                            "model_grid_seconds",
                            "peak_mb_of_the_process",
                            "store_mb",
                            "grid_arrays_mb",
                            "en_face_mb",
                        )
                    },
                    "file": S + "own_cost_eye6001_3mm.json",
                },
                {
                    "what": "a probe of this stage: the truth on the model's grid of 5 um cells, eyes 6001 to 6006",
                    "script": S + "probe_model_grid.py",
                    "file": S + "probe_model_grid_angiovue_3mm.json",
                },
                {
                    "what": "a probe of this stage: capillaries thinner than a fine column, steep pieces, crossings in the "
                    "descriptions, eyes 6001 to 6006 (tables only)",
                    "script": S + "probe_thin_and_crossings.py",
                    "file": S + "probe_thin_and_crossings.json",
                },
            ],
            "eyes": "simulated prototype networks octa/round3/combined/networks/eye6001_3mm_fovea to eye6006_3mm_fovea, "
            "read through scene.legacy_network; not the package's eyes; flow not solved",
        },
        "notice": "Unless an entry says otherwise the grid is that of the preset angiovue_3mm, which stands under a "
        "non-commercial notice. The numbers given are counts, sizes, volumes of tubes and seconds. A statistic of a "
        "picture or a label rendered with that preset carries 'under_the_notice': true and is not for a text that is "
        "passed on.",
        "rule_as_built": {
            "a_piece_in_space": [
                {
                    "what": "input",
                    "is": "a scene of the instrument; of_scene takes scene.pieces, the pieces of the network whose box, grown by the drawn radius and one fine pixel, meets the fine grid; no piece is cut; so the truth is per scene (network, preset, centre)",
                    "source": ":185-212; O/scene.py:1464-1503",
                },
                {
                    "what": "ends",
                    "is": "x along the columns from the left edge of the fine grid, y along the rows from its top edge, depth below the ILM of the layer model, um; row 0 superior, column 0 the smallest x; the depth is the node table's, bit for bit",
                    "source": ":117-131, :199-200; C/layer_check.json",
                },
                {
                    "what": "radius",
                    "is": "the lumen radius of the network (pieces.radius_um), also where a preset draws a narrower lumen (radius - scatter_inset_um)",
                    "source": ":190-191, :205; O/scene.py:1479",
                    "measured": "the inset is 0 in angiovue_6mm_hd, plex_3mm and plex_6mm; no piece of the six scenes on angiovue_3mm is drawn narrower (S/probe_model_grid_angiovue_3mm.json)",
                },
                {
                    "what": "shape",
                    "is": "a cylinder about the straight line between the two nodes with a ball of the same radius at either end; the truth is the union of all pieces, so a place inside two lumens counts once",
                    "source": ":3-7",
                },
                {
                    "what": "a piece of length 0",
                    "is": "a ball, with one centre-line voxel",
                    "source": "C/test_planted.py:295-300",
                },
                {"what": "a radius of 0", "is": "not drawn", "source": ":297"},
                {
                    "what": "a lumen of 0.2 um radius or less",
                    "is": "drawn by the truth and left out by the instrument's raster (raster.THINNEST_UM = 0.2); the checker: 'a difference between the truth and every picture, not a rule that anyone decided'; the networks hold no such piece",
                    "source": "O/raster.py:124; C/test_planted.py:405-427; C/walls.json",
                },
            ],
            "the_share_of_a_voxel": {
                "in_one_sentence": "Exact along depth by a closed form, sampled in the plane at the centres of 4 x 4 fine columns to an A-scan; no random number.",
                "numbers": {
                    "fine_columns_to_an_a_scan_per_axis": 4,
                    "fine_column_um": {
                        "304 A-scans over 3 mm": 2.467,
                        "400 A-scans over 6 mm": 3.75,
                    },
                    "fine_grid_beyond_the_field": "8 A-scans, 32 fine columns, on every side",
                    "depth_layer_um": 2.5,
                    "cell_um": 5.0,
                    "squared_sine_below_which_a_piece_is_upright": 1e-12,
                    "sample_points_in_a_voxel": 16,
                },
                "steps": [
                    {
                        "step": "chord",
                        "is": "under the centre of a fine column the lumen of one piece is one stretch of depth lo to hi: the two balls and the cylinder between its end planes, in closed form; only +, -, x, / and square roots",
                        "source": ":269-359 (balls :320-330, cylinder :331-354, upright :87 and :334)",
                    },
                    {
                        "step": "which columns",
                        "is": "the column centres in the box of the piece grown by its radius, cut at the rim of the fine grid; nothing wraps round",
                        "source": ":285-296; C/test_planted.py:362-365",
                    },
                    {
                        "step": "union",
                        "is": "the chords of all pieces under one column are merged where they overlap or touch",
                        "source": ":379-404",
                    },
                    {
                        "step": "fine voxel",
                        "is": "one fine column in one layer of 2.5 um (layer h from 2.5 h to 2.5 h + 2.5 um below the ILM); it holds the height of merged lumen in it, um, 64-bit; only fine voxels that hold something are kept, in the order of (layer, fine column)",
                        "source": ":57, :134-179, :362-376, :407-437",
                    },
                    {
                        "step": "voxel of a grid",
                        "is": "a block of 16 fine columns x (step / 2.5) layers; share = sum of heights / (16 x step), float32; top and step are whole numbers of layers (5 um is two, 12.5 um is five); a sample of 12.5 um is two and a half cells and cannot be made from cells",
                        "source": ":626-712 (:647-650, :703); T/README.md:131-137",
                    },
                ],
            },
            "nodes_ends_border_top_bottom": [
                {
                    "what": "joint",
                    "is": "both pieces bring a ball, so a bend has no gap; where the radius changes the wider ball reaches into the thinner piece; a vessel in four pieces is the vessel in one piece to 5e-14 um",
                    "source": ":3-7; T/planted.json",
                },
                {
                    "what": "free end",
                    "is": "rounded: the lumen reaches one radius beyond the node",
                    "source": ":3-7",
                },
                {
                    "what": "border of the field",
                    "is": "tubes are drawn over field and margin; the arrays of a grid hold the A-scans of the field only; a piece that leaves the field gives what lies over the field; the margin serves displaced scans",
                    "source": ":604-623; C/test_planted.py:346-378",
                },
                {
                    "what": "top and bottom",
                    "is": "the store has every layer that holds lumen, also above the ILM; a grid has a top and a count; lumen over the field above or below the grid is in no voxel and is summed in outside_um3 (0 in every field measured)",
                    "source": ":690-691, :711; C/test_planted.py:381-402; T/volume_*.json; C/volume_by_graph.json",
                },
                {
                    "what": "the model's own grid",
                    "is": "cell k from 5 k to 5 k + 5 um, first cell scene.grid.k_top, count scene.grid.cells; the instrument sets both: 10 um above the highest point of the inner surface to 20 um below the deepest OPL_ONL or the deepest bottom of a slab, widened to hold every lumen",
                    "source": ":777-784; O/scene.py:192-193, :1572-1609",
                    "measured": {
                        "k_top": spread(of("grid", "k_top"), 0),
                        "cells_six_eyes_angiovue_3mm": spread(of("grid", "cells"), 0),
                        "cells_plex_3mm_eyes_6001_6003": [67, 68],
                        "cells_angiovue_6mm_hd_eye_6001": 52,
                        "last_cell_with_lumen_six_eyes": spread(
                            [v[1] for v in of("voxels", "first_and_last_cell_with_lumen")], 0
                        ),
                        "sources": "S/probe_model_grid_angiovue_3mm.json; C/label_check.json; T/cost_eye6001_6mm.json",
                    },
                },
                {
                    "what": "the experiment's grid",
                    "is": "304 x 304 A-scans x 16 samples of 12.5 um, sample n from 12.5 n to 12.5 n + 12.5 um below the ILM",
                    "source": ":787-796; P:82-93",
                },
                {
                    "what": "faces",
                    "is": "a voxel is a half-open box; a centre line on a face belongs to the voxel that begins there",
                    "source": "P:86-87; C/test_planted.py:264-276",
                },
            ],
            "who_has_a_voxel": [
                {
                    "array": "piece",
                    "is": "the widest piece (largest lumen radius) with lumen in the voxel under one of its 16 column centres; among equal radii the one that stands first in the table; the value is the row of the piece in the segment table of the network files",
                    "source": ":215-222, :676-684, :700-704",
                },
                {
                    "array": "kind, bed, calibre_um",
                    "is": "those of that piece; the calibre is twice its lumen radius",
                    "source": ":705-707",
                },
                {
                    "array": "several",
                    "is": "more than one piece has lumen in the voxel",
                    "source": ":699",
                },
                {
                    "array": "classes",
                    "is": "one bit, (kind - 1) x 5 + bed, for every kind and bed with lumen in the voxel",
                    "source": ":225-230, :685",
                },
                {
                    "array": "line",
                    "is": "the widest piece whose axis passes through the voxel, found exactly from the places where the axis crosses the faces of the fine voxels",
                    "source": ":440-476",
                },
                {
                    "note": "piece is not the piece with the most lumen in the voxel and not the widest by geometry; a wide vessel that touches a corner has the voxel",
                    "source": "T/README.md:309-310; C/piece_and_line.json",
                },
            ],
            "layer": {
                "is": "the number of surfaces at or above the centre of the voxel, at the centre of its A-scan, or with shifts at the place read",
                "surfaces": [
                    "ILM",
                    "NFL_GCL",
                    "GCL_IPL",
                    "IPL_INL",
                    "INL_OPL",
                    "OPL_ONL",
                    "RPE",
                    "BM",
                ],
                "values": {
                    "0": "above the ILM",
                    "1": "NFL",
                    "2": "GCL",
                    "3": "IPL",
                    "4": "INL",
                    "5": "OPL",
                    "6": "OPL_ONL to RPE",
                    "7": "RPE to BM",
                    "8": "below BM",
                },
                "source": ":66-77, :715-737, :753",
                "note": "it comes from the scene's surfaces, not from the graph",
            },
            "a_displaced_scan": {
                "is": "every grid function takes the shifts of one volume, whole fine pixels (sx, sy) for every A-scan; the A-scan reads the fine columns sx to the right and sy above (the instrument's rule); layer is taken at the place read; a shift beyond the fine grid is refused; a scan of two volumes has two truths and the module does not merge them",
                "source": ":571-595, :730-732; O/acquire.py:631-650; T/README.md:139-161",
            },
            "the_instruments_own_cells": {
                "is": "en_face(scene) copies scene.cell(k).cover: uint8, (cells, fine rows, fine columns) over field and margin, the share of each fine pixel over lumen in the cell times 255; the instrument's drawing with level tubes, not this module's; slab_cover and slab_label make today's 2D lumen label from it",
                "source": ":802-852",
            },
            "masks_of_protocol_3_3_to_3_5": {
                "where_built": "not in T/ (no 'klass', 'shown' or 'cells_at_a_scans' in any script there); by A2:186-190 the files of 12.4 lie in the harness' cache, which was closed for this stage; the entries below are the protocol's words, not code that was read",
                "entries": [
                    {
                        "name": "class voxel",
                        "rule": "(lumen >= 0.5) | (line >= 0) in one draw; 'the rule of the package's 2D masks, taken to voxels'",
                        "source": "P:346-350",
                        "whose": "the experiment's",
                    },
                    {
                        "name": "five draws, klass, both",
                        "rule": "all pieces; arteries and veins; arteries; veins; capillaries, each drawn by itself; wide wins over capillary; artery or vein by the draw of its own, else the larger share, artery at equal shares",
                        "source": "P:338-342, P:427-436, P:1185-1193",
                        "whose": "the experiment's",
                    },
                    {
                        "name": "holder",
                        "rule": "the piece of line where a centre line passes, else of piece, in the draw of its own kind; gives calibre and bed",
                        "source": "P:437-441, P:1194-1195",
                        "whose": "the experiment's",
                    },
                    {
                        "name": "shown ('the scan could show')",
                        "rule": "in at least one of the scan's volumes a cell that overlaps the voxel's depths has noise-free signal above 0 (acquire.cells_at_a_scans) and looks seen above 0 (acquire.looks_seen)",
                        "source": "P:449-462, P:1197",
                        "whose": "the scan's (preset, beam, motion); with motion 0 one mask a field",
                    },
                    {
                        "name": "under",
                        "rule": "a voxel below a thick voxel (holder of 10 um or more) that is not of its own run",
                        "source": "P:480-489, P:1198",
                        "whose": "the experiment's (score U); made from the truth alone",
                    },
                    {
                        "name": "k and runs",
                        "rule": "artery or vein, not both, holder of 15 um or more, shown; a run is voxels of one kind that touch by 26 neighbours; 200 voxels for a vote",
                        "source": "P:493-501, P:1199, P:1203-1205",
                        "whose": "the experiment's (score K)",
                    },
                    {
                        "name": "tail label",
                        "rule": "where tail is above flow and above 0 in that scan",
                        "source": "P:503-504",
                        "whose": "the volume maker's: signal, not truth",
                    },
                    {
                        "name": "label_lumen, label_large, label_capillary, k2",
                        "rule": "projections of the above along the A-scan",
                        "source": "P:544-553, P:1200-1201",
                        "whose": "the experiment's (scores P and K2)",
                    },
                ],
                "numbers_of_the_protocol": {
                    "class_voxels_the_scan_could_not_show_a_field": "564 to 2,067, 0.5 to 1.7 % of the class (P:464-466)",
                    "under_the_notice": True,
                },
            },
        },
        "arrays": {
            "order": "(depth, row, column); depth from the top down; row 0 superior; column 0 the smallest x",
            "of_tubes_voxels": [
                {
                    "array": "lumen",
                    "type": "float32",
                    "unit": "share, 0 to 1",
                    "meaning": "part of the voxel's volume inside some lumen",
                    "grid": "the block summed; the rule does not depend on the grid",
                },
                {
                    "array": "piece",
                    "type": "int32",
                    "unit": "row of the segment table; -1 none",
                    "meaning": "the widest piece with lumen in the voxel",
                    "grid": "which pieces reach the block",
                },
                {
                    "array": "kind",
                    "type": "uint8",
                    "unit": "1 artery, 2 vein, 3 capillary; 0 none",
                    "meaning": "of piece",
                    "grid": "as piece",
                },
                {
                    "array": "bed",
                    "type": "int8",
                    "unit": "0 to 3; 4 between beds; -1 none",
                    "meaning": "of piece",
                    "grid": "as piece",
                },
                {
                    "array": "calibre_um",
                    "type": "float32",
                    "unit": "um; 0 none",
                    "meaning": "twice the lumen radius of piece",
                    "grid": "as piece",
                },
                {
                    "array": "line",
                    "type": "int32",
                    "unit": "row; -1 none",
                    "meaning": "the widest piece whose axis passes through the voxel",
                    "grid": "the block",
                },
                {
                    "array": "classes",
                    "type": "uint16",
                    "unit": "15 bits",
                    "meaning": "every kind and bed with lumen in the voxel",
                    "grid": "the block",
                },
                {
                    "array": "several",
                    "type": "bool",
                    "unit": "",
                    "meaning": "more than one piece has lumen in the voxel",
                    "grid": "the block",
                },
                {
                    "array": "layer",
                    "type": "uint8",
                    "unit": "0 to 8",
                    "meaning": "the number of surfaces at or above the voxel's centre",
                    "grid": "the voxel's centre",
                },
                {
                    "array": "surfaces, top_um, step_um",
                    "type": "text, float64, float64",
                    "unit": "um",
                    "meaning": "the surfaces used, the top of the first sample, the depth step",
                    "grid": "all",
                },
                {
                    "array": "outside_um3",
                    "type": "float64",
                    "unit": "um^3",
                    "meaning": "lumen over the A-scans that lies above or below the grid",
                    "grid": "top and count",
                },
                {
                    "array": "en_face(scene)",
                    "type": "uint8",
                    "unit": "share x 255",
                    "meaning": "(cells, fine rows, fine columns) over field and margin: the instrument's cover of every cell",
                    "grid": "exists for cells of 5 um on fine pixels only",
                },
            ],
            "source_of_tubes_voxels": ":626-712, :740-766, :802-811; T/README.md:72-93",
            "bytes_in_memory": {
                "per_voxel_nine_arrays": 22,
                "3mm_304x304x45": "87.3 MB of 2^20 bytes (4,158,720 voxels)",
                "6mm_400x400x52": "174.6 MB (8,320,000 voxels)",
                "source": "T/cost_eye6001_3mm.json; T/cost_eye6001_6mm.json",
            },
            "of_protocol_12_4": {
                "file": "truth/arrays/field{e}.npz, one for each of 14 fields (P:1184-1185); by A2:186-190 the files lie in the harness' cache and lumen is kept as half floats; not read by this stage",
                "shape": "(16, 304, 304), 2D arrays (304, 304)",
                "arrays": [
                    {
                        "array": "lumen",
                        "type": "float32 (kept as float16, A2:189)",
                        "rule": "full.lumen",
                        "whose": "truth; the grid is the experiment's",
                    },
                    {
                        "array": "klass",
                        "type": "uint8",
                        "rule": "0 where cls(full) is false; 3 where cls(full) & ~cls(wide); on cls(wide): 1 where cls(art) & ~cls(vein), 2 where cls(vein) & ~cls(art), else 1 where art.lumen >= vein.lumen and 2 otherwise",
                        "whose": "experiment",
                    },
                    {
                        "array": "both",
                        "type": "bool",
                        "rule": "cls(wide) and not exactly one of cls(art), cls(vein)",
                        "whose": "experiment",
                    },
                    {
                        "array": "calibre_um",
                        "type": "float32",
                        "rule": "twice the lumen radius of the holder; 0 where klass is 0",
                        "whose": "experiment's holder rule",
                    },
                    {
                        "array": "bed",
                        "type": "int8",
                        "rule": "the bed of the holder; -1 where klass is 0",
                        "whose": "experiment's holder rule",
                    },
                    {
                        "array": "layer",
                        "type": "uint8",
                        "rule": "full.layer (at the sample's centre 12.5 s + 6.25 um)",
                        "whose": "truth",
                    },
                    {
                        "array": "shown",
                        "type": "bool",
                        "rule": "protocol 3.3, from acquire.cells_at_a_scans and acquire.looks_seen for both volumes",
                        "whose": "the scan's",
                    },
                    {
                        "array": "under",
                        "type": "bool",
                        "rule": "protocol 3.4: thick = klass > 0 and calibre_um >= 10; a run is thick voxels of one klass without a gap",
                        "whose": "experiment",
                    },
                    {
                        "array": "k",
                        "type": "uint8",
                        "rule": "protocol 3.5: 1 artery, 2 vein where klass is 1 or 2, both is false, calibre_um >= 15 and shown; else 0",
                        "whose": "experiment",
                    },
                    {
                        "array": "label_lumen, label_large, label_capillary",
                        "type": "bool, 2D",
                        "rule": "protocol 3.6: any shown class voxel; any shown voxel of klass 1 or 2 with calibre_um >= 15; any shown voxel of klass 3 and not label_large",
                        "whose": "experiment",
                    },
                    {
                        "array": "k2",
                        "type": "uint8, 2D",
                        "rule": "0 none; 1 the A-scan holds voxels of k 1 only; 2 of k 2 only; 3 both",
                        "whose": "experiment",
                    },
                ],
                "source": "P:1182-1205; cls(g) = (g.lumen >= 0.5) | (g.line >= 0)",
            },
            "what_depends_on_the_experiments_grid": [
                "the shape (16, 304, 304) and the top at the ILM",
                "the class rule itself: it was chosen because a voxel of 9.87 x 9.87 x 12.5 um is larger than a capillary (P:352-417)",
                "in shown, the cells that overlap a sample: three cells a sample, and samples 2 j and 2 j + 1 share cell 5 j + 2 (P:454-455)",
                "the limits of 10 um (under), 15 um (k) and 200 voxels (runs), and the 26 neighbours",
                "layer at the centre of a sample of 12.5 um",
            ],
        },
        "measured": {
            "volume_per_bed": {
                "how": "each group drawn by itself; lumen over the field; eye 6001 / eye 6005; rows as made again after the mend",
                "columns": [
                    "voxels over pi r^2 length",
                    "the same with half a ball at every free end",
                    "voxels over the union by random points",
                ],
                "rows": {
                    "bed 0": ["0.9989 / 0.9988", "0.9932 / 0.9923", "0.9997 / 1.0028"],
                    "bed 1": ["0.9830 / 0.9820", "0.9823 / 0.9810", "0.9983 / 1.0002"],
                    "bed 2": ["0.9829 / 0.9848", "0.9824 / 0.9838", "0.9998 / 0.9994"],
                    "bed 3": ["0.9867 / 0.9863", "0.9861 / 0.9853", "1.0007 / 0.9992"],
                    "bed 4, between beds": [
                        "1.0681 / 1.0858",
                        "1.0037 / 1.0100",
                        "0.9999 / 0.9935",
                    ],
                    "all pieces": ["0.9733 / 0.9715", "the same", "0.9997 / 0.9997"],
                },
                "standard_error_of_the_random_points_percent": [0.06, 0.29],
                "sources": "C/after_mend_volume_eye6001_3mm.json, C/after_mend_volume_eye6005_3mm.json, C/after_mend_ends_*.json; T/README.md:165-200; scripts T/measure.py volume and ends",
                "third_computation_by_other_code": {
                    "how": "lattice points 1.5 um apart, each counted once (C/volume_by_graph.py); eyes 6001 / 6005 / 6003; voxels of tubes.py over that union",
                    "bed 0": [0.999705, 1.000303, 0.99812],
                    "bed 1": [0.999829, 0.999591, 1.000006],
                    "bed 2": [0.999942, 0.999754, 0.999273],
                    "bed 3": [1.000049, 0.9997, 0.999973],
                    "bed 4": [0.999751, 1.000171, 1.001159],
                    "all pieces": [0.999851, 0.999733, 0.99991],
                    "second_lattice_1p9_um_over_the_first_eye_6001": [0.9979, 1.0004],
                    "model_grid_and_experiment_grid_over_the_store": 1.0,
                    "source": "C/volume_by_graph.json",
                },
                "reading": "The reference is the union (each place counted once), not pi r^2 length. The vessels between beds alone are 6.8 and 8.6 % above pi r^2 length because 1,033 of the ends of 4,119 pieces are free (eye 6001) and each has a ball that in the whole network lies inside the vessel it joins. All pieces together are 0.9733 and 0.9715 of pi r^2 length because lumens lie inside one another. The plan's 'within 2 % of the volume of the tubes' holds for every bed only against the union (within 0.2 %).",
                "free_ends_eye_6001": {
                    "bed 0": 247,
                    "bed 1": 83,
                    "bed 2": 64,
                    "bed 3": 57,
                    "bed 4": 1033,
                    "source": "C/after_mend_ends_eye6001_3mm.json",
                },
            },
            "planted_tubes": {
                "tests": {
                    "T/test_tubes.py": 10,
                    "C/test_planted.py": 12,
                    "C/test_length_in_field.py": 1,
                    "all_pass": True,
                    "run_again_by_this_stage": "23 passed, also under a numpy that raises",
                },
                "against_a_plain_rule_every_0p01_um": "largest difference in a fine voxel 0.005 um in ten planted cases (T/planted.json)",
                "known_cases": [
                    "level: share on the axis row 0.2329, by hand",
                    "45 degrees: chord on the axis 8.485 um, six known centre-line voxels",
                    "vertical: cells 3 to 12 hold lumen, share 15/80 under the axis",
                    "40 um down over 3 um: no empty cell between the first and the last",
                    "two through each other: the union is 226 um^3 less than the two alone; the wider has the shared voxels; classes names both",
                    "a vessel in four pieces is the vessel in one piece to 5e-14 um",
                ],
                "checker_adds": [
                    "a level tube along a diagonal",
                    "a thin tube along a voxel border",
                    "a short piece inside one voxel, a ball, two nodes 5 nm apart",
                    "two pieces under a sharp angle, a right angle, a full turn back",
                    "a piece that leaves the field and the fine grid",
                    "a piece above the inner surface",
                    "a lumen of 0.2 um radius",
                    "layers and shifts",
                ],
                "a_single_thin_tube": {
                    "how": "200 random places, seed 5; volume found over true volume",
                    "upright_6_um": {"mean": 0.9924, "least": 0.887, "most": 1.303},
                    "level_6_um": {"mean": 1.003, "least": 0.955, "most": 1.059},
                    "level_3p4_um": {"mean": 1.0013, "least": 0.842, "most": 1.252},
                    "source": "T/planted.json",
                },
                "thinner_than_a_fine_column": "2 um of lumen between two rows of column centres: no lumen voxel at 4 columns to an A-scan, 1.03 of its volume at 16; the centre line is still marked (T/test_tubes.py:156-181)",
                "twice_as_fine_in_the_plane": {
                    "eye": 6001,
                    "seconds_4_and_8": [5.6, 25.9],
                    "lumen_volume_change_percent": 0.003,
                    "share_difference_rms": 0.0128,
                    "share_difference_largest": 0.184,
                    "mean_share": 0.243,
                    "dice_at_least_half_quarter_tenth": [0.9769, 0.985, 0.99],
                    "lumen_at_8_and_none_at_4": "41,096 of 446,432 voxels (9.2 %)",
                    "same_piece_share": 0.8356,
                    "centre_line_same_in_all": 149845,
                    "source": "T/finer_eye6001_3mm.json",
                },
            },
            "largest_en_face_share_against_the_2d_lumen_label": {
                "result": "exact: slab_label([slab_cover(...)]) equals labels.labels(scene, shot)['lumen_<slab>'] in every pixel as 32-bit numbers (largest difference 0); the fine cover equals scene.slabs[slab].lumen byte for byte",
                "where": [
                    "eyes 6001 and 6005, angiovue_3mm, 92,416 pixels, slabs superficial, deep, all (T/label_eye6001_3mm.json, T/label_eye6005_3mm.json)",
                    "eyes 6001 and 6003, plex_3mm (90,000 pixels, slabs superficial, deep, all, retina) and angiovue_3mm, with a second plain reading in 64-bit numbers that agrees to 1e-7 (C/label_check.json)",
                ],
                "scans": "still: scan seed 1, motion 0; moving: scan seed 2, motion 3.0, read through shift_px of each volume (5,096 and 8,208 displaced A-scans in the two volumes of angiovue_3mm; 4,500 on plex_3mm); one moving scan an eye",
                "only_on_the_fine_pixels": {
                    "statement": "if the 16 fine pixels of an A-scan are averaged first, the largest value over a slab is never above the label and falls short of it",
                    "plex_3mm_eyes_6001_6003": {
                        "mean_shortfall": [0.0006, 0.0612],
                        "label_mean": [0.129, 0.529],
                        "largest_shortfall": 0.548,
                        "pixels_off_by_more_than_0p01_of_90000": [1296, 42148],
                    },
                    "source": "C/label_check.json",
                    "consequence": "the en face share is kept on fine pixels: 70.3 MB at 3 mm, 137.3 MB at 6 mm in memory (T/cost_*.json)",
                },
                "the_truths_own_projection_is_not_the_label": {
                    "dice_any_lumen_against_any_cover": [0.9771, 0.9769],
                    "at_displaced_a_scans_through_the_shifts": [0.9801, 0.9756],
                    "at_displaced_a_scans_without_the_shifts": [0.8936, 0.8781],
                    "source": "T/scan_eye6001_3mm.json (eye 6001, scan seed 2, motion 3.0)",
                    "under_the_notice": True,
                },
            },
            "the_same_bytes_twice": {
                "what": "SHA-256 of the 13 arrays of the model grid, the 13 of the experiment grid and the en face share",
                "eye_6001_3mm": "the same in three runs of the builder (T/digest_eye6001_3mm_first, _second, _third.json), two of the checker (C/digest_first.json, C/digest_second.json) and two of this stage (S/own_digest_eye6001_3mm.json; once under a numpy that raises)",
                "eye_6001_6mm": "13 arrays of the model grid and the en face share, the same in two runs (T/digest_eye6001_6mm_first.json, _second.json)",
                "machines": 1,
                "digest_of_lumen_on_the_model_grid_eye_6001": "e62b616b779cd7fb45d460dff4585368c04e1ccbf9cb0c3aa22d58213f786162",
            },
            "time_and_peak_memory": {
                "3mm_eye_6001": {
                    "grid": "304 x 304 x 45",
                    "pieces": 108109,
                    "scene_s": 1.4,
                    "draw_s": [3.7, cost["draw_seconds"]],
                    "model_grid_s": [1.5, cost["model_grid_seconds"]],
                    "peak_mb": [922.3, cost["peak_mb_of_the_process"]],
                    "peak_mb_after_scene": 407.0,
                    "new_memory_draw_and_grid_mb": 488.6,
                    "store_mb": 98.8,
                    "grid_arrays_mb": 87.3,
                    "en_face_mb": 70.3,
                    "sources": "T/cost_eye6001_3mm.json; S/own_cost_eye6001_3mm.json",
                },
                "3mm_six_eyes": {
                    "draw_s": spread(of("draw_seconds"), 1),
                    "model_grid_s": spread(of("model_grid_seconds"), 1),
                    "scene_s": spread(of("scene_seconds"), 1),
                    "source": "S/probe_model_grid_angiovue_3mm.json",
                },
                "6mm_eye_6001_angiovue_6mm_hd": {
                    "grid": "400 x 400 x 52",
                    "pieces": 401540,
                    "scene_s": [5.5, 3.7],
                    "draw_s": [12.2, 14.3],
                    "model_grid_s": [3.9, 3.3],
                    "peak_mb": [1753.2, 1731.4],
                    "peak_mb_after_scene": [621.1, 582.7],
                    "new_memory_draw_and_grid_mb": 1122.5,
                    "store_mb": 229.8,
                    "grid_arrays_mb": 174.6,
                    "en_face_mb": 137.3,
                    "sources": "T/cost_eye6001_6mm.json; C/cost_6mm.json",
                },
                "through_shifts_experiment_grid_s": {
                    "still": 1.23,
                    "a_volume": [4.01, 3.81],
                    "source": "T/scan_eye6001_3mm.json",
                },
                "mb": "2^20 bytes in these files",
            },
            "size_of_a_file": {
                "scratch_form": "writes no file (T/README.md:315)",
                "packed_in_memory_by_this_stage": {
                    "how": "numpy.savez_compressed into memory; six eyes; model grid 304 x 304 x 44 to 47; MB of 10^6 bytes",
                    "all_nine_arrays_mb": spread(
                        [v * mb for v in of("packed_bytes_all_nine")]
                    ),
                    "each_array_mb": packed_each,
                    "lumen_as_float16_mb": spread(
                        [v * mb for v in of("packed_bytes_lumen_as_float16")]
                    ),
                    "lumen_as_a_byte_of_255_mb": spread(
                        [v * mb for v in of("packed_bytes_lumen_as_uint8_of_255")]
                    ),
                    "largest_error_of_float16": max(of("largest_error_of_float16")),
                    "lumen_voxels_a_field_that_round_to_0_as_a_byte": spread(
                        of("lumen_voxels_that_round_to_0_of_255"), 0
                    ),
                    "en_face_field_and_margin_mb": spread(
                        [v * mb for v in of("en_face", "packed_bytes")]
                    ),
                    "en_face_field_alone_mb": spread(
                        [v * mb for v in of("en_face", "packed_bytes_field_only")]
                    ),
                    "en_face_raw_mb": spread([v * mb for v in of("en_face", "raw_bytes")], 1),
                    "source": "S/probe_model_grid_angiovue_3mm.json",
                },
                "the_plans_3_to_4_mb": "from another prototype: six arrays on the 35 cells with lumen of plex_3mm, 3.3 MB, no en face share on fine pixels (three_d/spec_truth/inputs/scope_code.json, costs)",
            },
            "faults_of_depth": {
                "over": "the eight 3 mm fields, summed; model grid; nothing is mended; 2,991,981 voxels hold lumen",
                "sources": "T/faults_of_depth.json (all_eyes); T/README.md:233-281; script T/faults.py; no seed",
                "lumens_through_each_other": {
                    "places": 3815,
                    "pairs_of_pieces": 36914,
                    "voxels": 32374,
                    "share_of_lumen_voxels_percent": 1.08,
                    "mm3_claimed_twice": 0.002,
                    "share_of_lumen_volume_percent": 0.49,
                    "voxels_by_kinds": {
                        "artery and capillary": 13122,
                        "vein and capillary": 7654,
                        "capillary and capillary": 5447,
                        "artery and vein": 4489,
                        "artery and artery": 3082,
                        "vein and vein": 994,
                    },
                    "rule": "two pieces are two vessels unless they share a node or at most max(2, ceil(2 (r1 + r2) / 10 um)) pieces lie between them along the graph (T/faults.py:35-41); an assumption, not varied",
                    "without_the_rule": "223,959 pairs without a common node overlap; the rule takes 187,045 as one vessel",
                },
                "walls_below_a_layer": {
                    "drawn_vessels_mm": 544.6,
                    "lower_wall_below_INL_OPL_mm": 0.0,
                    "below_IPL_INL_mm": 0.0,
                    "below_GCL_IPL_mm": 3.7,
                    "of_it_in_vessels_of_15_um_or_more_mm": 1.6,
                    "length_of_those_vessels_mm": 267.4,
                    "at_6_mm": "not counted by the scratch truth (T/README.md:325); the plan's 3.6 % and 0.6 % at 6 mm are another check's",
                },
                "nerve_fibre_bed": {
                    "capillaries_of_bed_0_mm": 516.2,
                    "centre_below_NFL_GCL_mm": 111.6,
                    "percent": 21.6,
                    "by_eye_percent": [19.6, 26.5],
                    "voxels": "42,433 of 176,153",
                    "eye_6001": "centres 2 to 43 um below the surface (5th to 95th percentile; median 20 um), 1.0 to 1.8 mm from the fovea (T/bed0_eye6001_3mm.json); a second reading from the raw files alone gives 20.9 of 98.4 mm",
                },
                "intermediate_bed": {
                    "capillaries_of_bed_2_mm": 1756,
                    "lumen_reaching_outside_its_thickness_mm": 10.9,
                    "percent": 0.62,
                    "voxels_with_centre_outside": "12,164 of 605,336",
                },
                "against_assumed_bands": {
                    "bed_1_capillaries": "centre outside 5.8 of 2,021 mm; lumen reaching outside 50.6 mm",
                    "beds_3_and_4": 0,
                    "source": "T/faults.py:227-247",
                },
                "nodes_close_together": {
                    "nearest_two_nm": 3.06,
                    "eye": 6006,
                    "pairs_within_10_nm": 4,
                    "within_100_nm": 43,
                    "within_1_um": 449,
                    "pieces_of_length_0": 0,
                },
                "how_often_the_wider_piece_was_chosen": {
                    "model_grid": {
                        "lumen_voxels": 2991981,
                        "several_pieces_percent": 84,
                        "two_kinds": 121933,
                        "two_kinds_percent": 4.1,
                        "two_beds": 119418,
                        "two_beds_percent": 4.0,
                        "either": 199119,
                        "either_percent": 6.7,
                        "at_least_half_lumen": 565095,
                        "at_least_half_percent": 18.9,
                    },
                    "experiment_grid": {
                        "lumen_voxels": 1786958,
                        "two_kinds": 86751,
                        "two_kinds_percent": 4.9,
                        "two_beds": 82077,
                        "two_beds_percent": 4.6,
                        "at_least_half_lumen": 140816,
                        "at_least_half_percent": 7.9,
                    },
                },
                "six_eyes_6001_to_6006_summed_by_this_stage": {
                    "lumen_voxels": 2233082,
                    "several": 1874010,
                    "two_kinds": 91406,
                    "two_beds": 90117,
                    "either": 149392,
                    "at_least_half": 412084,
                    "places_through_each_other": 2896,
                    "pairs": 28191,
                    "voxels_through_each_other": 24226,
                    "artery_and_vein_voxels": 3030,
                    "bed_0_centre_below_mm": 88.55,
                    "bed_0_mm": 419.44,
                    "source": "C/after_mend_faults_of_depth.json",
                },
            },
            "positive_class": {
                "arithmetic": "a voxel of the experiment is 9.87 x 9.87 x 12.5 um; a centred lumen of 6 um fills 22.9 % of it, one of 8 um 40.8 %, one of 10 um 63.7 %; the capillaries have a median calibre of 6.1 to 7.1 um (P:352-354)",
                "of_centre_line_voxels_share_kept_by_a_threshold_on_lumen_percent": {
                    "columns": ["at least half", "at least a quarter", "at least a tenth"],
                    "experiment_grid_eight_fields": {
                        "capillaries": [1.3, 27.5, 78.6],
                        "capillaries of bed 0": [3.1, 33.5, 84.7],
                        "capillaries of bed 1": [1.8, 28.0, 77.6],
                        "capillaries of bed 2": [0.8, 25.5, 76.8],
                        "capillaries of bed 3": [0.5, 25.7, 79.8],
                        "capillaries between beds": [2.1, 41.2, 83.5],
                        "arteries and veins": [49.2, 83.6, 98.6],
                        "lumen under 8 um": [0.6, 23.7, 76.7],
                        "lumen 8 to 15 um": [20.8, 71.5, 97.6],
                        "lumen 15 to 25 um": [96.3, 100, 100],
                        "source": "T/positive_class.json; script T/positive_class.py",
                    },
                    "cells_of_5_um_six_fields": {
                        name: [round(100.0 * v, 1) for v in values]
                        for name, values in grid[
                            "all_eyes_shares_at_least_0p5_0p25_0p1"
                        ].items()
                    },
                    "source_of_the_cells": "S/probe_model_grid_angiovue_3mm.json (this stage; the same count made on the model grid)",
                },
                "reading": "On the experiment's grid 'at least half lumen' keeps 1.3 % of the capillary centre-line voxels. On cells of 5 um it keeps 19.4 %: four fifths still fall below it, by where a capillary lies in a cell. Every centre-line voxel holds some lumen on both grids.",
                "class_half_or_centre_line": {
                    "experiment_grid": "109,887 / 116,474 / 130,672 voxels a field (least, mean, greatest of eight); it holds 80 to 82 % of the lumen volume (P:384, P:395-396)",
                    "cells_of_5_um_six_eyes": {
                        "voxels_a_field": spread(of("voxels", "half_or_centre_line"), 0),
                        "share_of_lumen_volume": spread(
                            of("voxels", "lumen_volume_share_in_half_or_line"), 3
                        ),
                        "half_alone_voxels": spread(of("voxels", "at_least_half"), 0),
                        "half_alone_share_of_lumen_volume": spread(
                            of("voxels", "lumen_volume_share_in_half"), 3
                        ),
                        "source": "S/probe_model_grid_angiovue_3mm.json",
                    },
                },
                "cost_of_the_centre_line_rule": {
                    "experiment_grid": "938 of 123,206 line voxels are passed for less than 0.05 um, 18,271 (14.8 %) for less than 1 um",
                    "model_grid": "1,334 of 149,845 for less than 0.05 um, 25,253 (16.9 %) for less than 1 um",
                    "source": "C/line_lengths.json (eye 6001)",
                },
                "any_lumen_is_not_stable": "9.2 % of the voxels with lumen at 8 fine columns hold none at 4 (T/finer_eye6001_3mm.json)",
                "two_counts_that_differ": "capillary centre-line voxels at least half lumen: 1.3 % summed over eight fields (T/positive_class.json) against 1.6 / 2.5 / 4.5 % by eye in P:380; they may count different voxels (the widest line piece is a capillary, against every line voxel of the capillary draw); the protocol's script was closed for this stage",
            },
            "against_the_level_rule_of_the_instruments_raster": {
                "between_beds": {
                    "share_of_true_voxels_filled": [0.8931, 0.8918],
                    "height_kept": [0.7305, 0.7192],
                },
                "beds_0_to_3": {
                    "share_of_true_voxels_filled": [0.971, 0.9982],
                    "height_kept": [0.9411, 0.9975],
                },
                "eyes": [6001, 6005],
                "source": "T/level_eye6001_3mm.json; T/level_eye6005_3mm.json; script T/against_level_tubes.py",
            },
            "what_the_checker_found": [
                {
                    "n": 1,
                    "found": "a slip in length_in_field_um, a function that only the checks use: a piece without extent along x or y that lies beside the field was given its whole length (44 capillary pieces between beds in eye 6001, 0.46 mm)",
                    "mended": "5 December 2026, :250-255 (C/mend_length_in_field.diff); a test fails before (C/mend_before.log) and passes after (C/test_length_in_field.py); no array changed (digests the same); the rows of the volume table were made again (C/after_mend_*.json)",
                    "stale_since": "T/volume_*.json, T/ends_*.json and the capillary length between beds in T/faults_of_depth.json (173.38 mm in the eight fields; 169.23 mm after)",
                },
                {
                    "n": 2,
                    "found": "piece follows the 16 column centres, not the geometry: in 2,000 lumen voxels of eye 6001 the module's own rule is met in all (share to 3e-8), but in 294 (model grid; 319 on the experiment's) another piece is the widest whose lumen reaches the box: 96 (120) of the same calibre, 8 (8) of another kind, 15 (16) of another bed; calibre short by 0.2 um in the median, up to 21.9 um (14.3 um)",
                    "source": "C/piece_and_line.json",
                    "mended": "not mended; the README says so (T/README.md:309-310) and the protocol changed its holder rule (P:421-425)",
                },
                {
                    "n": 3,
                    "found": "a sum over labels is not the volume of a bed: lumen summed over the voxels labelled bed 0 is 0.92 of bed 0 drawn by itself on the model grid (0.89 to 0.90 on the experiment's); bed 2 0.95 to 0.96; capillaries 0.93 to 0.95; arteries and veins 1.02 to 1.03",
                    "source": "C/bed_by_label.json (eyes 6001 and 6005)",
                    "mended": "not a fault of the module; the protocol draws each kind by itself (P:338-342)",
                },
                {
                    "n": 4,
                    "found": "line names one piece a voxel: of 95,903 pieces whose axis passes the model grid 15,501 have no voxel of their own (21,106 on the experiment's grid), each of their voxels held by a wider or earlier piece; all 998.79 mm of centre line lie in marked voxels; 8.0 % of the marked voxels hold less than 1 um of it; 9 pieces named are in more than one connected part",
                    "source": "C/piece_and_line.json; C/line_total_length.json; C/line_lengths.json",
                },
                {
                    "n": 5,
                    "found": "the fault count by column centres misses shallow overlaps: by geometry (axes nearer than r1 + r2) 6,813 pairs go through each other in eye 6001 and 6,265 in eye 6005; under a column centre 5,885 and 5,476; the pairs missed overlap by 0.44 um in the median; the builder's pairs are confirmed by a walk piece by piece",
                    "source": "C/faults_6001.json; C/faults_6005.json",
                },
                {
                    "n": 6,
                    "found": "confirmed by other code: the volume per bed; the label on a second preset; the layer of every voxel counted again A-scan by A-scan (0 differ) and the frame of the arrays; a displaced scan against a plain reading (share to 3e-8, piece equal); the digests; the cost at 6 mm; that a grid from 0 to 200 um holds every wall (six fields read here: highest wall 3.2 to 3.8 um, lowest 174 to 182 um below the ILM; thinnest lumen 3.1 to 3.6 um)",
                    "source": "C/volume_by_graph.json; C/label_check.json; C/layer_check.json; C/through_shifts.json; C/digest_*.json; C/cost_6mm.json; C/walls.json",
                },
                {
                    "n": 7,
                    "found": "one trace does not close: C/mend_after.log records the SHA-256 39219d0a... for the mended module at 01:33:30; the module as it stands (01:34:14) has c1cd2ef2...; its diff against the text before the mend shows the one mend only; the checker's tests (01:40) and digests (01:34:37) and this stage's runs were made on the module as it stands",
                },
            ],
        },
        "what_a_package_form_needs_that_the_scratch_form_lacks": {
            "tied_to_prototype_networks_through_the_legacy_adapter": [
                "Every measurement went through scene.legacy_network (T/measure.py:34-42, T/faults.py:44-53, C/common.py:25-35). The module itself takes any scene. No network of the package was ever drawn (T/README.md:324).",
                "The prototype files: no format_version; segment columns a, b, radius, kind, bed, flow, speed, role, unit, link; node columns x, y, depth, pressure; no strand, pathway, tree_segment, tree_node. The adapter sets role from the kind and strand and tree_segment to -1 (O/scene.py:1136-1140, :1191-1200). (S/probe_model_grid_angiovue_3mm.json, eye 6001)",
                "Their layer file has six surfaces (z_nfl_gcl, z_gcl_ipl, z_ipl_inl, z_inl_opl, z_opl_onl, z_rpe): no z_ilm, z_hfl_onl, z_elm, z_ez, z_bm. The adapter puts the inner surface at depth 0 and constructs the pigment epithelium above Bruch's membrane (O/scene.py:1148-1157, :1259-1284).",
                "So the inner surface is a plane here (0.0 um everywhere in six eyes) and no voxel of layer 0 holds lumen. In a network of the exchange format the inner surface rises above depth 0 where a wide vessel leaves a thin retina (O/surfaces.py:23-25): a top of the depth axis that moves, and lumen in layer 0, were never met.",
                "layer knows eight surfaces; the exchange format has eleven. Layers 6 and 7 rest on the adapter's outer retina, which 'is not that of the layer model of the package' (O/scene.py:1153-1157).",
                "Crossings: T/ reads none. The descriptions of the prototypes hold them: "
                + f"{min(e['crossings']['entries'] for e in thin['eyes'].values())} to {max(e['crossings']['entries'] for e in thin['eyes'].values())}"
                + " entries a network over field and margin, each with x, y and artery_on_top (S/probe_thin_and_crossings.json). The port's format has the same three keys (retina/interchange.py:285 of the port's branch).",
                "Flow is not solved in these networks: no speed, and nothing about speed was tried.",
            ],
            "what_changes_on_a_grid_of_5_um_cells": [
                "The depth count follows the eye and the preset: 44 to 47 cells in six eyes on angiovue_3mm, 67 and 68 on plex_3mm, 52 on angiovue_6mm_hd; k_top -2. The plan's 'A-scans x A-scans x depth cells' has no fixed third number yet.",
                f"Lumen voxels a field: {min(of('voxels', 'with_lumen')):,} to {max(of('voxels', 'with_lumen')):,} of {min(of('voxels', 'all')):,} to {max(of('voxels', 'all')):,} (8.1 to 9.7 %); 84 % of them hold several pieces.",
                "The plan's 'about 2 % of the lumen voxels' claimed by two pieces is not what was measured: 1.08 % lie in two vessels by the fault rule; 4.1 % hold two kinds; 6.7 % two kinds or two beds; 84 % several pieces.",
                "'At least half lumen' keeps 19.4 % of the capillary centre-line voxels. The arrays from which a recipient can make a class are lumen and line. The plan's list for the file has none of line, classes, several.",
                "The plane is sampled four times an A-scan whatever the pitch. Fine column by the grid of each preset, um: "
                + json.dumps(thin["fine_column_um_by_preset"])
                + ". A lumen thinner than a fine column can vanish from lumen (never from line). Share of the capillary length that is thinner, percent, least and greatest of six 3 mm fields: "
                + json.dumps(thin_share)
                + " (S/probe_thin_and_crossings.json; the lumens of a 6 mm field were not read).",
                "The en face share exists on cells of 5 um and fine pixels only; it has no form on another depth step (T/README.md:313-314).",
                "Steep vessels are where the truth and the cells part. Share of length steeper than 45 degrees by bed, percent, least and greatest of six fields: "
                + json.dumps(steep)
                + " (S/probe_thin_and_crossings.json). The level rule keeps 0.73 and 0.72 of the height of the vessels between beds (T/level_eye600*.json).",
                "A single thin tube is off by where it stands in a fine column (0.84 to 1.30 of its volume); over a bed the volume is right to 0.2 %.",
            ],
            "what_the_scratch_form_does_not_have": [
                "A file: arrays are made in memory (T/README.md:315). No names in a data set, no entry of a data dictionary, no sentence of a README, no check against a dictionary, no command.",
                "'What a scan could show': defined for the experiment's grid and motion 0 (P:449-462); not in T/.",
                "One truth for a scan of two volumes: the share of a merged scan is the mean of two shares; piece, kind and bed cannot be averaged, and the module does not choose (T/README.md:158-161). The instrument has no motion along depth.",
                "A left eye: the data set flips every picture and label of a left eye as it is written (O/dataset.py:73-77); nothing here was flipped.",
                "A rule for the least lumen (the instrument leaves out 0.2 um of radius or less) and for the inset of a preset.",
                "Mended eyes: the faults are in the arrays as truth; their counter is scratch code with assumed rules and is no column of an eye.",
                "Crossings of arteries and veins.",
                "A whole vessel: the prototypes have no strand; piece is one straight piece.",
            ],
            "untested": [
                "any network of the package (none exists yet)",
                "any preset but angiovue_3mm and angiovue_6mm_hd, and plex_3mm for the label only",
                "volume and faults at 6 mm",
                "the fault rule under another threshold",
                "a second machine",
                "more than one moving scan an eye",
                "memory with 8 fine columns to an A-scan",
                "plex_6mm, the largest grid in the plane (500 A-scans; 2,064 fine columns a side)",
                "an inner surface that is not a plane",
            ],
            "slow_or_large": [
                "drawing: 2.9 to 4.1 s at 3 mm, 12.2 to 14.3 s at 6 mm; laying on the model grid 1.3 to 1.7 s and 3.3 to 3.9 s",
                "peak memory at 6 mm on angiovue_6mm_hd: 1.73 to 1.75 GB, of which 0.6 GB is the instrument's scene; the plan's limit is 2 GB; nothing larger was run",
                "a volume through shifts takes 3 times a still one (4.0 s against 1.2 s on the experiment's grid)",
                "the experiment's five draws a field",
                "8 fine columns to an A-scan: 4.6 times the time (25.9 s against 5.6 s)",
                "the fault count: about 11 s an eye (C/after_mend.log: eight eyes in 90 s)",
            ],
            "tests": "23 planted tests import the module by its path; the checks on eyes are scripts with number files, not tests. Tests and digests hold under a numpy that raises (this stage).",
            "the_readmes_list_of_what_was_not_checked": "any network of the package (none exists yet); any preset but angiovue_3mm and angiovue_6mm_hd; the fault rule under another threshold; volume and faults at 6 mm; a second machine; more than one moving scan per eye; memory with 8 fine columns to an A-scan; nobody but the author has read the code (T/README.md:324-327)",
            "the_readmes_list_of_what_it_is_not": [
                "not the picture's signal",
                "not exact in the plane",
                "not a label of speed or flow",
                "not mended",
                "not the cells of the instrument",
                "piece is the widest piece with any lumen in the voxel, not the piece with the most lumen in it",
                "layer uses the surfaces of the legacy adapter",
                "the en face share is not laid on the experiment's grid",
                "no file format",
            ],
        },
        "where_the_plan_and_the_scratch_truth_differ": [
            {
                "plan": "Where two pieces claim a voxel (about 2 % of the lumen voxels) the wider has it.",
                "measured": "84 % of the lumen voxels hold several pieces; 4.1 % two kinds; 6.7 % two kinds or beds; 1.08 % lie in two vessels by the fault rule. 'The wider' is by 16 column centres, not by geometry (14.7 % of 2,000 voxels differ).",
            },
            {
                "plan": "Per bed, the shares times the voxel volume give the volume of the tubes within 2 %, the vessels between beds included.",
                "measured": "within 0.2 % of the union for every bed; against pi r^2 length the vessels between beds alone are +6.8 and +8.6 %",
            },
            {
                "plan": "the en face share that the instrument's cells hold (its largest value over a slab is today's 2D lumen label)",
                "measured": "exact on the fine pixels only: (cells, 4 x (A-scans + 16), 4 x (A-scans + 16)) bytes; averaged to A-scans first it falls short",
            },
            {
                "plan": "A-scans x A-scans x depth cells of 5 um, counted from the ILM",
                "measured": "the first cell is -2 (10 um above the ILM) and the count is 44 to 47 by eye on one preset",
            },
            {
                "plan": "About 3 to 4 MB a 3 mm scene",
                "measured": "packed by this stage: 4.9 to 5.5 MB for the nine arrays, 2.9 to 3.3 MB more for the en face share",
            },
            {
                "plan": "Peak memory stays under 2 GB at 6 mm.",
                "measured": "1.73 to 1.75 GB on angiovue_6mm_hd; plex_6mm not run",
            },
        ],
        "not_settled": [
            "Which reference a test of the volume names: the union holds to 0.2 %; pi r^2 length does not.",
            "How many depth cells a file has, and what layer a voxel above depth 0 has.",
            "Whether piece should follow the column centres (as built) or the geometry, and whether one kind a voxel is enough where 4.1 % of the lumen voxels hold two.",
            "Whether a truth volume on the grid of a noticed preset is 'a label rendered with' it. It takes from the preset the A-scans, the field and, through the scene, the depth axis.",
            "Whether the lumen that the instrument leaves out (0.2 um of radius or less) or draws narrower (the inset of a preset) is truth.",
            "The fault rule's threshold; the bands of beds 1, 3 and 4.",
            "Why two counts of 'capillary centre-line voxels at least half lumen' differ (1.3 % against 1.6 to 4.5 %).",
            "Why the digest of the mended module in the checker's log is not the digest of the module as it stands.",
            "Whether the arrays are the same bytes on another machine. The code uses +, -, x, / and square roots only on the way to the shares, which suggests it; nobody ran it.",
        ],
        "not_checked_by_this_stage": [
            "the files of protocol 12.4 and the code that writes them (closed)",
            "anything at 6 mm: only the 3 mm networks of eyes 6001 to 6006 were open",
            "eyes 6007 and 6008",
            "a second machine",
            "the instrument's specification and the capillary specification (not read; the code lines named were)",
            "how the experiment's snapshot of the instrument differs from the branch (the digests of eye 6001 do not)",
            "the protocol's counting scripts and their numbers",
        ],
        "refused": "One command was refused by a safeguard: it would have listed the top level of three_d/exp1 and printed a note that lies beside the protocol (not one of the files this stage may read). It was not tried again; the search inside truth/ was run by itself.",
        "files_of_this_stage": [
            "three_d/spec_truth/scope_truth.json",
            "three_d/spec_truth/scope_truth.md",
            S + "probe_model_grid.py",
            S + "probe_model_grid_angiovue_3mm.json",
            S + "probe_model_grid_angiovue_3mm.log",
            S + "probe_thin_and_crossings.py",
            S + "probe_thin_and_crossings.json",
            S + "own_digest_eye6001_3mm.json",
            S + "own_cost_eye6001_3mm.json",
            S + "wrap_md.py",
            S + "write_scope_json.py",
            S + "scope_truth_unwrapped.md",
        ],
    }
    out = root / "scope_truth.json"
    json.dump(result, open(out, "w"), indent=1, ensure_ascii=True)
    unwrapped = own / "scope_truth_unwrapped.md"
    stamped = unwrapped.read_text().replace("@@CLOCK@@", clock)
    (root / "scope_truth.md").write_text(stamped)
    print("written", out, len(json.dumps(result)), "characters")


if __name__ == "__main__":
    main()
