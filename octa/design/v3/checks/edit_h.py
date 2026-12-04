"""Edits of parts/h_randomness.md (section 6); every old text must occur exactly once."""
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "parts" / "h_randomness.md"
text = path.read_text()
EDITS = [
    (
        """  (`scipy.special.ndtri`) of hash01 clipped to [2^-53, 1 - 2^-53]. `rehash(names)` = mix(names).
  The key is the key of the eye, or a name that a hash made: a bed, a tip and a place of the
  second wave are keys of the numbers that belong to them (amended: 1.1). Checked: for equal
  stream numbers the base's three functions return the prototype's numbers (`v3/checks`).
""",
        """  (`scipy.special.ndtri`) of hash01 clipped to [2^-53, 1 - 2^-53]. `rehash(names)` = mix(names).
  `normal_of(names)` (new) is the normal number of unsigned 64-bit names as `hash_normal`
  makes it of a hash: the inverse normal distribution function of (name >> 11) / 2^53 held
  within [2^-53, 1 - 2^-53]; the number of a strand in 3.1, step 9f, is
  `normal_of(rehash(name))`. The key is the key of the eye, or a name that a hash made: a
  bed, a tip and a place of the second wave are keys of the numbers that belong to them; a
  key is one `np.uint64` or an array of the type uint64, which is broadcast with the whole
  numbers (amended: 1.1). Checked: for equal stream numbers the base's three functions
  return the prototype's numbers (`v3/checks`).
""",
    ),
    (
        """  the name of a tip or of a strand, the cell that holds a place. Never a row number of the
  node table as a key, and never a floating-point number.
""",
        """  the name of a tip or of a strand, the cell that holds a place. Never a row number as a key,
  of the node table or of the drawn table, and never a floating-point number. A terminal
  that has no tissue site (the tip of a stem that ends inside a segment of the node table)
  is named by the 1 um cell of the node of that segment (1.3).
""",
    ),
    (
        """  the pattern is `waves(key, stream, (a, b), component=c)`, whose three numbers of wave n are
  hash(key, stream, c, n, 0) for the wavelength, (..., 1) for the direction, (..., 2) for the
  phase; the noises of the layer model keep the base's keys (n, 1 to 3) and their streams.
""",
        """  the pattern is `waves(key, stream, (a, b), component=c)`, whose three numbers of wave n are
  hash(key, stream, c, n, 0) for the wavelength, (..., 1) for the direction, (..., 2) for the
  phase. A noise of the pattern for which no component is named has component 0 (the ripple
  of a lumen, the rim, the sleeve, the wave of the nerve fibre bed), and none is made
  without a component: `waves(..., component=None)` draws the keys of the layer model (n, 1
  to 3), which its noises keep with their streams.
""",
    ),
    (
        "| `ripple` | 51022 | B; one component | the ripple of a lumen | `lumen_noise` |",
        "| `ripple` | 51022 | B; component 0 | the ripple of a lumen | `lumen_noise` |",
    ),
    (
        "| `rim` | 51027 | E; one component | where the pull along the zone acts | `rim` |",
        "| `rim` | 51027 | E; component 0 | where the pull along the zone acts | `rim` |",
    ),
    (
        "| `sleeve` | 51030 | E; one component | the clearance along an artery | `sleeve` |",
        "| `sleeve` | 51030 | E; component 0 | the clearance along an artery | `sleeve` |",
    ),
    (
        "| `pathway_kind` | 52001 | E; vessel type, site | the kind of a pathway (4) | a generator |",
        "| `pathway_kind` | 52001 | E; the name of the terminal (1.3): vessel type, site; or vessel type and the two indices of the 1 um cell of the node of its segment | the kind of a pathway (4) | a generator, one number per site; by the row number where there is no site |",
    ),
    (
        "| `collecting_begin` | 52002 | E; vessel type, site, 1 or 2 | where a collecting venule begins (4) | a generator |",
        "| `collecting_begin` | 52002 | E; the name of the terminal, 1 or 2 | where a collecting venule begins (4) | a generator, likewise |",
    ),
    (
        "| `pathway` | 52008 | E; vessel type, site | the name of a pathway (1.3) | a count |",
        "| `pathway` | 52008 | E; the name of the terminal | the name of a pathway (1.3) | a count |",
    ),
    (
        "| `nfl_points`, `nfl_capillary`, `nfl_wave` | 52010 to 52012 | E; tile, point, draw | the rule of 3.6 that is carried | generators and a sine of the place |",
        "| `nfl_points`, `nfl_capillary`, `nfl_wave` | 52010 to 52012 | `nfl_points`: E; i, j, 0 the number of points of a tile; E; i, j, k + 1, 1 to 3 place and mark of its point k. `nfl_capillary`: E; i, j, k, draw: 1 to 3 length, level, lumen; 4 + e the name of the join or tie at its end e; 10 + m the name of its piece m. `nfl_wave`: E; component 0 | the rule of 3.6 that is carried | generators and a sine of the place; no names |",
    ),
    (
        """- **What is built and what is saved.** The network is built on field + margin (0.4 mm) + halo
  (`halo` = 1.0 mm) and saved on field + margin. A network saved for a small field is, piece
  for piece, the part of the network of a larger field (R1).
""",
        """- **What is built and what is saved.** The network is built on field + margin (0.4 mm) + halo
  (`halo` = 1.0 mm) and saved on field + margin. A network saved for a small field is, piece
  for piece, the part of the network of a larger field (R1). What stands in the halo is not
  the tissue of a larger box: nothing holds a tip inside the padded box, a node beyond it is
  entered into the border cell of the occupancy, and the length asked and the axis of a
  place beyond it are read in the border cell of their lattice (3.1). None of that is
  saved, and the stage records of 8.1 hold the halo as the prototype makes it.
""",
    ),
    (
        """  | a round of growth | 0.034 mm (filopodia 0.024 + step 0.010) | the rule |
  | the 24 rounds of one bed | 0.82 mm | the rule |
""",
        """  | a round of growth | 0.034 mm (filopodia 0.024 + step 0.010) where no branch is asked; 0.064 to 0.124 mm where one is (rounds 0 to 13: the step, the room clip(`room` / D, 0.02, 0.08) and two cells of the occupancy beyond the last probe, 0.034 mm; 0.067 / 0.109 / 0.124 mm on the plateaus of the three beds) | the rule |
  | the 24 rounds of one bed | 1.3 / 1.9 / 2.1 mm (14 rounds with a branch and 10 without) | the rule |
""",
    ),
    (
        """  grown one after the other and each reads the one before (3.0), so by rule their reaches
  add: 3 x 0.82 mm and a way of 0.30 mm, about 2.8 mm for a lumen of the deep bed. That bound
  is of no use: it is nearly three times what is built. What holds the pattern is a
  measurement.""",
        """  grown one after the other and each reads the one before (3.0), so by rule their reaches
  add: 1.3, 1.9 and 2.1 mm and a way of 0.30 mm, about 5.5 mm for a lumen of the deep bed.
  That bound is of no use: it is more than five times what is built. What holds the pattern
  is a measurement.""",
    ),
    (
        """  comes nearer to the fovea than the largest radius of R_3 + `ring_depth` while its built box
  does not hold the fovea, which can happen only with a halo below that number (0.64 mm in
  the widest of three eyes); and the flow of a piece near the edge of what is saved (5.4).
""",
        """  comes nearer to the fovea than the largest radius of R_3 + `ring_depth` while its built box
  does not hold the fovea, which can happen only with a halo below that number (0.74 mm in
  the widest of the eyes 6001 to 6003); and the flow of a piece near the edge of what is
  saved (5.4).
""",
    ),
    (
        """1. *A round* reads the state that it began with: what the filopodia find, the turn and the
   step are functions of the nodes of earlier rounds. Within the round the sequence is fixed
   (7.1 fusions, 7.2, 7.4 seam, 7.4 barred, steps, 7.5, 7.6), and a later part reads of an
   earlier one only which tips have ended.
""",
        """1. *A round*: what the filopodia find (7.1), the turn (7.3) and the step (7.4) are functions
   of the nodes of earlier rounds. Within the round the sequence is fixed (7.1 fusions, 7.2,
   7.4 seam, 7.4 barred, steps, 7.5, 7.6), and a later part reads of an earlier one which
   tips have ended and, in 7.6, the occupancy with the new nodes of the round: the room for
   a branch is probed after the steps of all tips are entered, so the new node of another
   tip counts there. The batch is entered by rank (item 2), so this too is a rule on sets.
""",
    ),
    (
        """9. *The plan*: the order of the rows of the node table, twice: the rule of cover for the deep
   bed (4, item 5) and the hand-over of flow to a terminal (item 4). The node table of an eye
   is made once and nothing renumbers it. (Version 2 asked that a node table with its rows in
   another order give the same plan; the pattern does not keep that, and the test is struck.)
""",
        """9. *The plan*: the order of the rows of the drawn table, twice: the rule of cover for the deep
   bed (4, "What the plan makes of the drawn table", item 4) and the hand-over of flow to a
   terminal (item 3). The node table of an eye is made once and nothing renumbers it, and
   the drawn table is made of it once, in an order that follows from its rows alone (4, "The
   rule, step by step", item 6). No choice is keyed by a row number of either (test 73).
   (Version 2 asked that a node table with its rows in another order give the same plan; the
   pattern does not keep that, and the test is struck.)
""",
    ),
]
for old, new in EDITS:
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{count} times: {old[:70]!r}")
    text = text.replace(old, new)
path.write_text(text)
print("edits made:", len(EDITS))
