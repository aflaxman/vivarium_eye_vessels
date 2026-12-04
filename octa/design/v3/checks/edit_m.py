"""Edits of parts/m_appendix.md; every old text must occur exactly once."""
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "parts" / "m_appendix.md"
text = path.read_text()
EDITS = [
    (
        """Every number of sections 2 to 5 that a user may want to change is an entry of one of two
dictionaries, `layers.LAYER_PARAMS` (built) and `fields.PARAMS` (new; given again as
`capillaries.PARAMS`), so that it can be configured and checked. An entry is a number or a
flat tuple of numbers. Lengths are mm unless um is said.
""",
        """Every number of sections 2 to 5 that a user may want to change is an entry of one of two
dictionaries, `layers.LAYER_PARAMS` (built) and `bed_params.PARAMS` (new; a module of its
own so that the plan, the fields, the places and the field builder can all read it, 1.1;
given again as `fields.PARAMS` and `capillaries.PARAMS`), so that it can be configured and
checked. An entry is a number or a flat tuple of numbers. Lengths are mm unless um is said.
""",
    ),
    (
        """- **P**: set on rendered pictures beside real scans of two devices (OCTAGON, healthy eyes;
  AROMA, 3 mm scans from its training folders graded good). Neither is a test part. No
  number of a picture was fitted; the builders looked.
""",
        """- **P**: set on rendered pictures beside real scans of two devices (OCTAGON, healthy eyes;
  AROMA, 3 mm scans from its training folders graded good). Neither is a test part. No
  number of a picture was fitted; the builders looked.
- **X**: the drawn table of section 4: set by the builder of its design on the snapshot of
  the bed generator, on one acquisition of four eyes or fewer, beside counts on pictures of
  the training folder of ROSE-1 and of OCTAGON (neither a test part); not varied by the
  comparison that chose the design. **Start values**: they have not run on this pattern.
""",
    ),
    (
        """**What was set on data, and on which.** Everything marked C8, J, G or P. Eight further eyes""",
        """**What was set on data, and on which.** Everything marked C8, J, G, P or X. Eight further eyes""",
    ),
    (
        """### A.2 `fields.PARAMS`
""",
        """### A.2 `bed_params.PARAMS`
""",
    ),
    (
        """| `drive` (by bed) | 1.30, 0.53, 0.40 | step 1 | the first J (eye 6001: the density in the ring; the design before had 1.62); the others S (C8) |""",
        """| `drive` (by bed) | 1.30, 0.53, 0.40 | step 1 | the first J (eye 6001: the density in the ring; the design before had 1.62); the others S (C8). All three with every row drawn: the first is to be set again with the drawn table (4; its design had 1.04 on the snapshot, which did not hold the length in every eye) |""",
    ),
    (
        """| `arms_icp_feed`, `arms_icp_drain`, `arms_dcp_feed`, `arms_dcp_drain`, `arms_dcp_foot` | (3, 0.085), (2, 0.085), (2, 0.085), (3, 0.085), (3, 0.085): number, length mm | 5.1 | U; the last **J** (eye 6001; the count of vessels at a foot in another design of the second round) |
| `landings`, `flow_per_landing` | (1, 2); 6.0e-4 mm3/s | 5.1 | U |""",
        """| `arms_icp_feed`, `arms_icp_drain`, `arms_dcp_feed`, `arms_dcp_drain`, `arms_dcp_foot` | (3, 0.085), (2, 0.085), (2, 0.085), (3, 0.085), (3, 0.085): number, length mm | 5.1 | U; the last **J** (eye 6001; the count of vessels at a foot in another design of the second round). The entries of a stem are to be set again with the drawn table (4; its design had (6, 0.085), (5, 0.085), (3, 0.085) for the first three, not carried) |
| `landings`, `flow_per_landing` | (1, 2); 6.0e-4 mm3/s | 5.1 | U. Likewise to be set again (its design had (1, 6) and 0.8e-4, not carried) |""",
    ),
    (
        """**The plan of an eye** (section 4, the rule that is carried: these go when the rule goes)

| Name | Default | Used in | From |
|---|---|---|---|
| `artery_fed_straight` | 0.21 | 4, item 5 | U; An 2020, Cabral 2022 |
| `venous_kinds` | (0.33, 0.25, 0.155, 0.18, 0.05, 0.025, 0.01): S, SI, SID, ID, I, D, SD | 4, item 5 | U |
| `deep_cover`, `collecting_apart`, `collecting_from_terminal` | 0.45; 0.40; 0.26 | 4, items 5, 6 | U |
""",
        """**The drawn table** (section 4: "Decision" and "The rule, step by step")

| Name | Default | Used in | From; set on |
|---|---|---|---|
| `stems` | 1 (0 until work package M is merged, and in the reference test) | 4: 1 the drawn table, 0 every row of the node table | the decision of section 4; the pattern was measured with 0 |
| `keep_um` | (15, 23.5) um of average lumen: inside, outside | 4, item 2; step 2 | 23.5 um is the anchor `twig` of `geometry.GEOMETRY_PARAMS` (0.485 mm2, the thinnest twig that a fundus photograph shows); 15 um the label cut of version 2 (0.205 mm2). The prototype's `cut_inner_um`, `cut_um` |
| `keep_radii` | (0.8, 1.2) mm from the fovea | 4, item 2; step 2 | **X**. The prototype's `cut_radii` |
| `stem_give` | 1.2 mm2 of tissue per mm of stem | 4, item 3; step 5 | **X** (0.6 and 2.4 were tried on one or two eyes; unverified). The prototype's `give_per_mm` |
| `stem_tip_share` | 0.5 | 4, item 3; step 5 | **X** (0.2 and 0.7 were tried; unverified). The prototype's `tip_share` |
| `stem_piece`, `stem_least` | 0.025; 0.008 | 4, step 5 | D. The prototype's `step`, `least` |
| `label_um` | 15 um of average lumen | 4, item 5 | version 2's label cut. Read by no rule of the network: it is written into the description for whoever makes labels |

**The plan of an eye** (section 4, "What the plan makes of the drawn table")

| Name | Default | Used in | From |
|---|---|---|---|
| `artery_fed_straight` | 0.21 | 4, the plan, item 4 | U; An 2020, Cabral 2022 |
| `venous_kinds` | (0.33, 0.25, 0.155, 0.18, 0.05, 0.025, 0.01): S, SI, SID, ID, I, D, SD | 4, the plan, item 4 | U |
| `deep_cover`, `collecting_apart`, `collecting_from_terminal` | 0.45; 0.40; 0.26 | 4, the plan, items 4, 5 | U |
""",
    ),
    (
        """| `branch_room` | only its larger number is read, as a pad of the occupancy; the pad of the port is `room_most` |""",
        """| `branch_room` | the two probes of a branch where `grow` is given no room function, and (its larger number, 0.030) a pad of the occupancy that `room_most` exceeds. The pattern always gives the function (`room` / D), so in the port `side_room` is required and the pad is `room_most` + `cell` |
| of the design of the drawn table: `floor_lumens`, `wave_um`, `wave_lengths`, `wave_rise` | off in the design (a floor of capillary lumens for a stem; a swing of a stem about the course of the node table, which was tried and moved no count) |
| of the same design: its bed parameters (`landings` (1, 6), `flow_per_landing` 0.8e-4, six, five and three short vessels, the drive 1.04 of the superficial bed) | the need is carried (section 4, what has to be set again); the numbers were set for the snapshot of the generator and are not |""",
    ),
    (
        """  samples for the innermost vessels; the factor 0.98 x `a1` from which a grown strand is an
  arteriole or a venule.
""",
        """  samples for the innermost vessels; the factor 0.98 x `a1` from which a grown piece is an
  arteriole or a venule.
""",
    ),
    (
        """- *The plan (4)*: 0.7 x 0.26 x (0.25 + 0.75 h) for the beginning of a collecting venule;
  twelve rounds, each move 0.25 of the lack; no deep bed where the inner retina has less than
  *t_crit* + 45 um within 1.5 mm of the fovea.
""",
        """- *The plan (4)*: 0.7 x 0.26 x (0.25 + 0.75 h) for the beginning of a collecting venule;
  twelve rounds, each move 0.25 of the lack; no deep bed where the inner retina has less than
  *t_crit* + 45 um within 1.5 mm of the fovea.
- *The drawn table (4)*: the cube root below the least flow of the node table in the law of
  lumen against flow; a stem never wider than the row it lies on nor than the piece it
  hangs on.
""",
    ),
    (
        """- *The solve (5.4)*: the grid of 20 um for the demand of a root; a segment not shorter than
  1e-5 mm.
""",
        """- *The solve (5.4)*: the grid of 20 um for the demand of a root; a segment of a tree not
  shorter than 1e-5 mm and a piece of the solve not shorter than 1e-6 mm.
""",
    ),
]
for old, new in EDITS:
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{count} times: {old[:80]!r}")
    text = text.replace(old, new)
path.write_text(text)
print("edits made:", len(EDITS))
