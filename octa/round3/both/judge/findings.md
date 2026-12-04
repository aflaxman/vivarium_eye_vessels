# The two mends of the capillary pattern together, in both orders: findings of the judge of the stage

Stage "both mends together" (octa/round3/both/judge), 4 December 2026. Written by the SECOND agent of the stage; the first
was at work from 12:57 to about 13:54 UTC and was cut with the session. Everything is of simulated eyes; no real picture
was opened, no ROSE data used. A judgement of a picture is that of an AI vision model. There is no composite score: every
number stands by itself.

**What this is and is not.** No colleague built the two mends together: the builder's folder holds two entries of a log.
The first agent of this stage therefore made a PROBE COPY of its own (`judge/proto`: the frozen copy of the removal + the
mended bed's `nfl.py` + a merge of the rest + switches for the order) and measured both orders with it. I inherited the
probe, finished the measurements and wrote this. I AM NOT INDEPENDENT OF THE PROBE; section 7 says what a check from
outside should look at first, and section 8 names every number that I took over without measuring it again.

## The answer, plainly

**A first data set of macular fields should take the order that was planned: the removal (bound 1.0 mm, no bed in its
graph), then the pattern's ties of bare terminals, then the mended bed with `revive` off ("order after", A).** It is the only
order in which no part is kept that hangs on the bed alone with blood that all but stands, in which the mended bed does
what its own judge judged, and which needs no decision that nobody has tested. Fit for a first data set of macular
fields, WITH FAULTS THAT ITS USERS HAVE TO BE TOLD, and not at the nerve head (that is the mended bed's own limit,
unchanged).

**What each order costs.**

- **Order after (A)** costs vessels. Where a part of the superficial bed lies on a way only through the bed of the nerve
  fibre layer, it goes, and the bed that is laid afterwards finds nothing there to land on and is not made either. Per 6 mm
  field that is 15 mm of superficial bed (10 to 21 mm; 1.3 % of that bed) in about 32 parts and 12 mm of the bed of the
  nerve fibre layer; per 3 mm field 5 mm (2.0 mm of it in the field proper) in about 12 parts, none of them wider than
  0.45 mm, and 3 mm. NONE OF THE SUPERFICIAL BED THAT GOES LIES WITHIN 1 mm OF THE FOVEA in any eye measured, and no measure
  of the five papers changes there. In the outer ring of a 6 mm field (1.5 to 3 mm from the fovea; superior, nasal and
  inferior, in cells between arteries) the largest hole of the superficial bed is then one that the order made in 7 eyes
  of 8 (270 um across in the mean, 208 to 311, where the delivered pattern has 226, 200 to 276), and a device's
  superficial slab holds about four more spaces above the 0.03 mm2 that one paper says "may correspond" to nonperfusion
  (11.8 per field against 7.4). In two eyes of eight the slab then holds a deficit larger than the mean of the ten largest
  of a real outer temporal macula (28,000 um2), which no eye has under the other orders. In the two drawings looked at,
  a strip about the twigs of a drawn venule (eye 6803) and a cell closed in by arteries (eye 6801, about 0.6 by 0.7 mm)
  hold no capillary of either inner bed under order after.
- **Order first with the bed's pieces among what may go (G)** costs truth and certainty. It keeps those parts and so the
  look of the delivered pattern, but two fifths of what it keeps lies in parts in which the blood all but stands (below a
  tenth of their bed's mean speed), every such part hangs on links of the bed, and about a third hang on NOTHING ELSE.
  That is the role which the judge of the mended bed asked to be switched off. As built, the bed also takes half of the terminals that
  growth left bare before the pattern can tie them (23 to 59 per built box; a variant that leaves them to the pattern was
  built on two fields and holds there); its names and its record are no longer those of the tables; and nobody has judged
  the bed in that role. G keeps every rule in every field built, fewer fields than order after was built in.
- **Order first with the bed staying in the graph (F)**, which is what the pattern as delivered did with round 1's bed,
  DOES NOT KEEP RULE A4 with the mended bed: islands of the bed in the field proper of three eyes and a drawn venule that
  ends bare in a fourth, of eleven eyes built. It is out.
- **The bound** of 1.0 mm stays under either order: with it nothing is left standing on no way in what any field saves
  (as delivered, 0.5 mm: 231 pieces in what eight 6 mm fields save, and an island of 2.5 mm in a field proper). It costs
  little by itself; the order is the cost, as the removal's builder said.

**What would change this reading.** (1) If the first data set holds 6 mm fields whose outer ring is to be read for holes
(a use that counts nonperfusion), AND its pictures are made without regard to how fast the blood runs: then G keeps the
look, at the price above, and it needs a judge of the bed in that role and a decision on the tips first. (2) If a picture
is made WITH regard to speed, G gains little: at the one place measured (one eye, one scan of unfinished instrument code;
the first agent's measurement), the part that order first keeps is as dark in the rendered scan as the hole of order
after, while the label still holds it. (3) The cause of the dead parts, as the removal's builder gives it (not checked by
anyone; the two drawings I looked at fit it), is the capillary-free sleeve of an artery with no pathway inside. When the
plan of the blood solve feeds that tissue from the artery beside it, the parts are on a way without the bed and the two
orders give the same superficial bed. Until then order after is the one that says what it does.

**What users of a first data set have to be told under order A**: capillary-free patches of up to 0.3 mm in the
superficial bed (up to 0.17 mm in a superficial slab) beside arteries and, rarely, about a venule, between 1.5 and 3 mm
from the fovea, are the pattern's and not anatomy; do not read the outer ring of a 6 mm field for nonperfusion; nothing
at the nerve head.

## 1. The probe: what it is, what it was held against, and the decisions it needed

**What it is.** `judge/proto/` = the frozen copy of the removal (`octa/round3/dead/build/proto`, every file) + `nfl.py` and
`hashing.py` of the mended bed (`octa/round3/nfl2/build/proto`) + `assemble.py` and `wire.py` from a three-way merge of the two
copies against `octa/round3/combined/proto` (no conflict) + `beds.py` with both parameter blocks + `field.py` with the call of
the bed in two places. `diff -r` against the two stages shows every line that is mine. Switches (`beds.PARAMS`):

| switch | values | what it does |
|---|---|---|
| `bed0` | `"mended"` (default here), `"none"`, `"before"` | the mended bed of rule 3.6; no bed 0 (the removal's frozen copy); round 1's bed before the removal (the pattern as delivered) |
| `bed0_order` | `"after"` (default), `"first"` | the bed is laid after the removal and the pattern's ties of bare tips; or when the three grown beds stand, before the removal |
| `bed0_in_graph` | `"stays"` (default), `"may_go"` | order `first` only: the bed's pieces are in the graph of the removal and never go; or they are decided like every other piece |
| `nfl.revive` | `False` (default here), `True` | order `after`: the bed does not land on what the removal left standing on no way |
| `dead_wide`, `dead_wide_reach` | `"remove"`, 1.0 | the removal stage's: the bound 1.0 mm |

Names used below: **A** = order after (defaults); **F** = order first, the bed stays; **G** = order first, the bed may go;
**D** = the pattern as delivered (`{"bed0": "before", "dead_wide": "leave"}`: round 1's bed first and in the graph, bound 0.5 mm).

**Held against the two stages** (each build a fresh process with a hash seed of its own; `code/jb_same.py` column by column):

| settings | field | held against | result |
|---|---|---|---|
| `{"bed0": "none"}` | eye 6001, 3 mm at the fovea | `dead/build/networks/eye6001_3mm_fovea` | nodes, segments and layers the same BYTES |
| `{"bed0": "mended", "bed0_order": "after", "dead_wide": "leave", "nfl": {"revive": true}}` | eye 6001, 3 mm at the fovea | `nfl2/build/networks/eye6001_3mm_fovea` | nodes the same bytes; every one of the 10 columns of the segments equal (the probe has the removal stage's column `mended` more); layers equal |
| the same | eye 6003, 4.5 mm about the nerve head (the field with 2.01 mm left standing in what is saved) | `nfl2/build/networks/eye6003_4p5mm_disc` | the same |

Not held: the delivered pattern (`D`) against `combined/networks` (the removal's builder and its judge did that for the frozen
copy, whose files are the probe's for that path: `wire.prune_dead_as_delivered` and `field._radial_capillaries` are unchanged
but for two lines of mine that do nothing when no piece is flagged as the mended bed's).

**Three things neither copy has, which any combination needs** (they are in the probe; a builder has to decide them too):

1. `net.left_on_no_way` (what the bed reads as "left standing") was set by the mended bed's stage in the DELIVERED function of
   the removal only. The mended removal (`wide = "remove"`) has to set it as well, or the bed laid afterwards reads nothing
   as left standing. In the probe: `left[keep]`, padded for joins.
2. The bed's links and ties carry the label "between beds" (bed 4, roles 11, A1, V1), not bed 0. The removal's `stays` is
   `bed == 0`. Laid first and left to that test, the bed's capillaries and joins would stay and its links and ties would be
   among what may go. The probe flags every piece that `nfl.lay` made (`net.bed0_made`) and decides all of them alike.
3. A record of what the removal leaves of the bed (`wiring.bed0_in_the_graph`): the bed's own check of ways runs when the bed
   is laid, which in order `first` is before the removal and says nothing about the end.

**The decisions that laying the bed first needed** (all mine; each with the alternative that was not taken or not built):

| # | decision in the probe | alternative | what was seen |
|---|---|---|---|
| 1 | The bed is laid on the superficial bed as growth left it: nothing has been removed, nothing is flagged, `revive` has no meaning. | Two passes: a removal without the bed, the bed on what stands, a second removal. Not built. | The bed lands on parts that the removal then takes: 0.7 to 2.3 mm of bed per field lie on no way after the removal (section 2). |
| 2 | Every piece that the bed made is in the graph of the removal (capillaries, joins, links, ties). | Only `bed == 0` (the code as it stood): links and ties may go, capillaries never. Not built. | - |
| 3 | **F**: these pieces never go (as round 1's bed in the delivered pattern). **G**: they are decided like every other piece, bound 1.0 mm. | - | F leaves islands of bed 0 in the field proper; G does not (section 2). |
| 4 | The bed's own ties of bare tips (inside `nfl.lay`, `tip_ties: "all"`) are made when the bed is laid, which is BEFORE the pattern's ties of bare tips. | `tip_ties: "none"` in order first, or the bed's tip ties moved behind the pattern's (a change of `nfl.py`). Not built. | The bed takes tips that the pattern ties under order after: 31 to 41 tips of a built box against 0 to 8 (section 2). |
| 5 | The box of a dead branch holds the bed's pieces that hang on it (the code unchanged). | Boxes of the three beds only. Not built. | The widest branch with bed pieces seen: 0.38 mm. |
| 6 | What the removal leaves of the bed on no way is left to the last peel of `assemble.tables` (F), which has no bound. | G. | Under F the peel has work in every field; under A and G it has none that I saw. |
| 7 | The lumen of a vessel of the bed stays the one it was given when laid (a hash of the least name of its pieces as laid), also when the removal shortens the vessel (G). | Lumens after the removal. Not built. | 97 to 386 pieces per field have another lumen under F than under A: the bed's vessels end at other junctions. |

### 1b. The probe held again by the second agent: other fields, the path of the delivered pattern, the text

(Section 1 above is the first agent's text of 13:40, left as it wrote it; where it gives a range "seen", the range is of the
fields built by then, and the tables of section 2 hold the numbers of all fields. Its sentence "Not held: the delivered
pattern" is made good here.)

**Other fields than the first agent used** (`code/jc_hold.sh`; each build a fresh process with a hash seed of its own, 31 to
36; `code/jb_same.py` column by column; records in `rec/hold/`):

| settings | field | held against | result |
|---|---|---|---|
| D `{"bed0": "before", "dead_wide": "leave"}` | eye 6002, 3 mm at the fovea | `combined/networks/eye6002_3mm_fovea` (the prototype as delivered) | nodes the same BYTES; the ten columns of the segments that both have equal (143,623 rows; the probe has the column `mended` more); layers equal |
| D | eye 6001, 6 mm at the fovea | `combined/networks/eye6001_6mm_fovea` | the same (465,722 rows) |
| N `{"bed0": "none"}` | eye 6003, 6 mm at the fovea | `dead/build/networks/eye6003_6mm_fovea` | nodes, segments (375,792 rows, 11 columns) and layers the same BYTES |
| N | eye 6004, 3 mm at the fovea | `dead/build/networks/eye6004_3mm_fovea` | the same bytes |
| M `{"bed0": "mended", "bed0_order": "after", "dead_wide": "leave", "nfl": {"revive": true}}` | eye 6005, 6 mm at the fovea (26 pieces left standing in what is saved) | `nfl2/build/networks/eye6005_6mm_fovea` | nodes the same bytes; the ten shared columns of the segments equal (450,720 rows); layers equal |
| M | eye 6002, 4.5 mm about the nerve head | `nfl2/build/networks/eye6002_4p5mm_disc` | the same (297,070 rows) |

With the three fields of the first agent (taken over, not built again): nine fields, three paths, nothing differs. The path
of the delivered pattern (D), which the first agent had not held, is held on two fields.

**The switch of the order changes the order and nothing else**, by reading: `diff` of `field.py` against both stages shows
one call of `nfl.lay` with the same arguments in two places, chosen by `bed0_order`, and the flag `net.bed0_made`; with
`bed0` "none" or "before" no piece is flagged and both values of `bed0_in_graph` give `stays = (not drawn) & (bed == 0)`,
which is the two stages' line. `nfl.py` and `hashing.py` are the mended bed's files byte for byte. By building: paths D, N
and M above. What the two orders then give is no longer one network (section 2), so the order itself has nothing to be
held against but the text.

**The text is the code**, with one correction and five things that were not in it: `spec_steps_probe.md`, "Addendum of the
second agent" (items 9 to 13). The ones that matter for a decision:

- The bed reads what stands WHEN IT IS LAID, also for where it may land and what it keeps clear of: in order first the
  pattern's ties of bare tips come afterwards and nothing keeps them clear of the bed (item 9).
- Under F a tip that the bed tied can end bare (item 11; seen in eye 6701, section 5).
- In order first the name of a vessel of the bed (the column `link`) and the bed's own record in the description are those
  of the bed as laid, not as the removal leaves it (item 12).
- "Two passes" (the alternative of decision 1) is order after: where the rule of ears holds, a second removal has nothing
  to take.

## 2. Both orders on eyes that no rule was shaped on

States: **D** the pattern as delivered (round 1's bed first and in the graph, bound 0.5 mm); **A** order after (the removal
with the bound 1.0 mm and no bed in its graph, the pattern's ties, the mended bed, `revive` off); **F** order first, the bed
stays in the graph; **G** order first, the bed's pieces may go; **H** = G with the bed's tip ties on the nerve head only (two
fields, section 4). Fields: 3 mm at the fovea, 4 mm about (0.5, 0), 6 mm at the fovea, 4.5 mm about the nerve head; margin
0.4 mm, halo 1.0 mm. ELEVEN EYES: five judging eyes of the earlier stages (6701, 6702, 6801, 6803, 6928) and six
fresh ones grown for this stage (7113 to 7118; no rule and no number was ever set on any of the eleven). 154 networks were
built in all under A, F, G and H (fields, halos and hash seeds counted singly; the holds of section 1b, the reference
eye 6001 and eye 6916, which are shaping eyes, among them) and 11 as delivered. The tables say which eyes are behind every row. All of it
was built by the queues of the first agent (`code/q1.sh` to `q5.sh`) and by my jobs (`code/jc_*.sh`), one process at a
time; a network was dropped when it was measured.

### 2.1 What is left on no way, blind ends, islands, bare tips (the second judge's rows, unchanged; field proper)

| field | state | fields | on no way, field proper: vessels (mm) [fields] | blind ends | islands (mm) [fields] | bare tips [fields] | what is saved less a rim of 50 um: on no way (mm) [fields]; islands |
|---|---|---|---|---|---|---|---|
| 3 mm at the fovea | A after | 8 | 0 (0.0) [0] | 0 | 0 (0.0) [0] | 0 [0] | 6 (0.766) [4]; 0 (0.0) |
| 3 mm at the fovea | F first, stays | 8 | 0 (0.0) [0] | 0 | 1 (0.226) [1] | 1 [1] | 6 (0.766) [4]; 1 (0.226) |
| 4 mm about (0.5, 0) | A after | 9 | 0 (0.0) [0] | 0 | 0 (0.0) [0] | 0 [0] | 11 (1.134) [5]; 0 (0.0) |
| 4 mm about (0.5, 0) | F first, stays | 9 | 0 (0.0) [0] | 0 | 6 (1.552) [3] | 1 [1] | 11 (1.134) [5]; 6 (1.552) |
| 4 mm about (0.5, 0) | G first, may go | 9 | 0 (0.0) [0] | 0 | 0 (0.0) [0] | 0 [0] | 11 (1.134) [5]; 0 (0.0) |
| 6 mm at the fovea | D delivered | 8 | 29 (3.028) [2] | 0 | 1 (2.46) [1] | 0 [0] | 51 (4.909) [6]; 1 (2.46) |
| 6 mm at the fovea | A after | 8 | 0 (0.0) [0] | 0 | 0 (0.0) [0] | 0 [0] | 17 (1.36) [5]; 0 (0.0) |
| 6 mm at the fovea | F first, stays | 8 | 0 (0.0) [0] | 0 | 2 (0.541) [2] | 1 [1] | 17 (1.36) [5]; 2 (0.541) |
| 4.5 mm about the nerve head | A after | 4 | 0 (0.0) [0] | 0 | 0 (0.0) [0] | 71 [4] | 0 (0.0) [0]; 0 (0.0) |
| 4.5 mm about the nerve head | F first, stays | 4 | 0 (0.0) [0] | 0 | 0 (0.0) [0] | 77 [4] | 0 (0.0) [0]; 0 (0.0) |
| 4.5 mm about the nerve head | G first, may go | 4 | 0 (0.0) [0] | 0 | 0 (0.0) [0] | 77 [4] | 0 (0.0) [0]; 0 (0.0) |

Eyes: 3 mm at the fovea A: [6701, 6702, 6801, 6803, 7113, 7114, 7115, 7116]; 4 mm about (0.5, 0) A: [6701, 6702, 6801, 6803, 6928, 7113, 7114, 7115, 7116]; 6 mm at the fovea A: [6701, 6702, 6801, 6803, 7113, 7114, 7115, 7116]; 4.5 mm about the nerve head A: [6801, 6803, 7113, 7114]

Fields with something in the field proper (record, vessels on no way, mm, islands, mm, blind ends): ['F_e6803_f3', 0, 0.0, 1, 0.226, 0]; ['F_e6702_m4', 0, 0.0, 1, 0.315, 0]; ['F_e6803_m4', 0, 0.0, 1, 0.226, 0]; ['F_e6928_m4', 0, 0.0, 4, 1.011, 0]; ['D_e6701_f6', 24, 2.46, 1, 2.46, 0]; ['D_e7115_f6', 5, 0.568, 0, 0.0, 0]; ['F_e6702_f6', 0, 0.0, 1, 0.315, 0]; ['F_e6803_f6', 0, 0.0, 1, 0.226, 0]

- **A and G leave nothing**: no vessel on no way, no blind end, no island, no bare tip of a drawn vessel in the field proper
  of any macular field. (Not in the table: the 6 mm field under G, built by my jobs on eyes 6701, 6803 and 6916: nothing in
  a field proper; the 6 mm field of eye 7118 under A and F, named otherwise by its queue: nothing; H on two 4 mm fields:
  nothing.)
- **F does not keep rule A4.** Islands of the bed of the nerve fibre layer stand in the field proper of three eyes: 6803
  (0.226 mm, the same island in its 3, 4 and 6 mm field; no flow in it by the judges' solve), 6928 (four islands, 1.011 mm,
  4 mm field) and 6702 (0.315 mm, in its 4 and 6 mm field); and a drawn venule of eye 6701 ends bare in the field proper of its 3, 4 and
  6 mm field (section 5). The cause is one: the bed lands on what the removal then takes, its own pieces stay, and the last
  peel of the tables takes blind ends only.
- **The pattern as delivered** (D, eight 6 mm fields) leaves 29 vessels (3.0 mm) on no way in the field proper of two eyes,
  an island of 2.46 mm among them (eye 6701): what the mend of the removal was made for.
- The count "what is saved less a rim of 50 um" lists the same vessels under every order (in eye 6701 at 6 mm the same
  7 vessels, 0.488 mm, 60 to 110 um inside the saved edge, under A, F and G): the cut of the save box, as the removal's
  builder and its judge found. It is no difference between the orders.
- At the nerve head 11 to 26 tips of drawn vessels are bare in the field proper under every order (the known fault of the
  head, which the judge of the mended bed named); order first has 3 more in two of the four heads (A: 11, 17, 23, 20;
  F and G: 14, 17, 26, 20).
- **The last peel** (`assemble.tables`; `code/jb_peel.py`): under A it takes nothing, under G nothing, under F 265 pieces
  (2.56 mm; 125 pieces, 1.23 mm in what is saved: 67 of the bed, 58 links) in 54 rounds, on eye 6803 at 4 mm.
  Counted on more fields by me (state_eye_field): A_e7113_f6: 0 pieces, 0.0 mm in 0 rounds (0 pieces in what is saved); A_e7114_d45: 0 pieces, 0.0 mm in 0 rounds (0 pieces in what is saved); G_e7113_f6: 0 pieces, 0.0 mm in 0 rounds (0 pieces in what is saved); G_e7114_d45: 0 pieces, 0.0 mm in 0 rounds (0 pieces in what is saved).

### 2.2 What is taken, and what the bed is under each order (the records of the builds)

| field | state | n | taken out of what is saved, mm | % of the length not drawn that may go | left standing in what is saved | tips bare when the pattern ties / tied / left | the bed's tip ties | bed made (capillaries + joins), mm | links, mm | bed on no ear, % | of the bed on no way after the removal, mm in what is saved [fields] | of the bed taken by the removal, mm | s | MB |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 mm at the fovea | A after | 8 | 9.55 (4.95 to 13.14) | 0.906 (0.417 to 1.228) | 0 pieces | 67.8 (63.0 to 72.0) / 65.1 (57.0 to 72.0) / 2.6 (0.0 to 10.0) | 0.4 (0.0 to 1.0) | 107.3 (74.9 to 162.3) | 26.6 (21.0 to 35.7) | 14.6 (12.3 to 20.5) | - | - | 14.37 (10.83 to 17.89) | 464 (407 to 506) |
| 3 mm at the fovea | F first, stays | 8 | 4.91 (2.04 to 7.52) | 0.466 (0.172 to 0.703) | 0 pieces | 36.1 (29.0 to 44.0) / 34.4 (26.0 to 44.0) / 1.8 (0.0 to 5.0) | 30.5 (23.0 to 37.0) | 110.8 (76.8 to 165.0) | 27.6 (21.6 to 37.0) | 11.7 (9.2 to 15.2) | 1.38 (0.00 to 2.95) [7] | 0.00 (0.00 to 0.00) | 16.57 (13.17 to 25.38) | 451 (397 to 489) |
| 4 mm about (0.5, 0) | A after | 9 | 17.27 (9.10 to 24.51) | 1.026 (0.487 to 1.461) | 0 pieces | 85.0 (72.0 to 107.0) / 73.2 (66.0 to 80.0) / 11.8 (2.0 to 27.0) | 1.9 (0.0 to 8.0) | 256.9 (199.0 to 362.0) | 54.5 (44.5 to 72.2) | 15.4 (12.1 to 19.3) | - | - | 20.58 (16.97 to 30.15) | 556 (530 to 604) |
| 4 mm about (0.5, 0) | F first, stays | 9 | 7.51 (3.48 to 11.44) | 0.446 (0.186 to 0.681) | 0 pieces | 41.3 (34.0 to 50.0) / 37.1 (28.0 to 45.0) / 4.2 (0.0 to 12.0) | 36.6 (27.0 to 50.0) | 266.2 (211.0 to 366.9) | 56.9 (47.7 to 73.5) | 12.3 (10.0 to 15.1) | 2.34 (0.35 to 5.83) [9] | 0.00 (0.00 to 0.00) | 22.07 (19.74 to 25.49) | 535 (514 to 582) |
| 4 mm about (0.5, 0) | G first, may go | 9 | 9.85 (5.64 to 17.26) | 0.495 (0.244 to 0.877) | 0 pieces | 41.7 (35.0 to 50.0) / 37.3 (28.0 to 45.0) / 4.3 (0.0 to 12.0) | 36.6 (27.0 to 50.0) | 266.2 (211.0 to 366.9) | 56.9 (47.7 to 73.5) | 12.3 (10.0 to 15.1) | 0.00 (0.00 to 0.00) [0] | 2.34 (0.35 to 5.83) | 21.14 (17.62 to 23.71) | 534 (520 to 567) |
| 6 mm at the fovea | D delivered | 8 | 17.43 (15.21 to 23.41) | 0.538 (0.424 to 0.729) | 231 pieces | 101.9 (86.0 to 118.0) / 81.8 (74.0 to 90.0) / 20.1 (12.0 to 28.0) | - | - | - | - | - | - | 28.00 (23.33 to 38.40) | 621 (598 to 649) |
| 6 mm at the fovea | A after | 8 | 29.74 (23.74 to 41.32) | 0.918 (0.683 to 1.287) | 0 pieces | 114.2 (97.0 to 134.0) / 85.6 (80.0 to 95.0) / 28.6 (14.0 to 41.0) | 4.4 (1.0 to 8.0) | 521.5 (422.7 to 686.5) | 101.9 (86.9 to 130.0) | 15.3 (12.6 to 18.0) | - | - | 33.38 (27.53 to 43.34) | 700 (656 to 767) |
| 6 mm at the fovea | F first, stays | 8 | 15.87 (12.09 to 23.56) | 0.491 (0.337 to 0.734) | 0 pieces | 61.1 (50.0 to 77.0) / 49.2 (43.0 to 56.0) / 11.9 (4.0 to 21.0) | 37.6 (28.0 to 43.0) | 534.3 (434.3 to 694.9) | 104.8 (91.9 to 132.7) | 13.2 (11.0 to 15.7) | 2.42 (0.52 to 6.49) [8] | 0.00 (0.00 to 0.00) | 35.57 (28.99 to 44.66) | 687 (636 to 760) |
| 4.5 mm about the nerve head | A after | 4 | 12.69 (8.09 to 17.92) | 0.838 (0.510 to 1.144) | 0 pieces | 123.5 (110.0 to 136.0) / 72.8 (56.0 to 90.0) / 50.8 (46.0 to 54.0) | 9.5 (6.0 to 12.0) | 594.7 (491.0 to 664.8) | 94.8 (87.2 to 101.1) | 17.8 (15.1 to 21.1) | - | - | 24.41 (22.25 to 29.78) | 645 (610 to 671) |
| 4.5 mm about the nerve head | F first, stays | 4 | 6.28 (2.96 to 9.63) | 0.416 (0.187 to 0.615) | 0 pieces | 52.2 (40.0 to 62.0) / 30.8 (22.0 to 36.0) / 21.5 (18.0 to 28.0) | 47.5 (39.0 to 59.0) | 603.0 (500.4 to 671.7) | 95.8 (88.6 to 101.8) | 16.7 (14.3 to 19.6) | 0.20 (0.00 to 0.78) [1] | 0.00 (0.00 to 0.00) | 27.26 (22.78 to 37.04) | 633 (602 to 653) |
| 4.5 mm about the nerve head | G first, may go | 4 | 6.47 (2.96 to 9.63) | 0.294 (0.124 to 0.426) | 0 pieces | 52.5 (41.0 to 62.0) / 31.0 (23.0 to 36.0) / 21.5 (18.0 to 28.0) | 47.5 (39.0 to 59.0) | 603.0 (500.4 to 671.7) | 95.8 (88.6 to 101.8) | 16.7 (14.3 to 19.6) | 0.00 (0.00 to 0.00) [0] | 0.20 (0.00 to 0.78) | 26.04 (22.50 to 31.37) | 634 (594 to 661) |

Decided otherwise on the box 0.3 mm smaller (pieces, all fields); left standing in the built box (mm, all fields); the bed's own check, pieces on no way; other beds on no way after the removal (mm): f3|A: (0, 0.0, 0, None); f3|F: (0, 0.0, 0, 0.0); m4|A: (0, 0.0, 0, None); m4|F: (0, 0.0, 0, 0.0); m4|G: (0, 0.0, 0, 0.0); f6|D: (0, 16.206, None, None); f6|A: (0, 0.0, 0, None); f6|F: (0, 0.0, 0, 0.0); d45|A: (0, 0.0, 0, None); d45|F: (0, 0.0, 0, 0.0); d45|G: (0, 0.0, 0, 0.0)

The same fields in pairs (order after against order first, the bed as laid):

| field | pairs (eyes) | capillaries + joins of the bed in what is saved, mm: after; first; first over after | links, mm: after; first; ratio | ties of bare tips made by the bed (built box): after; first | tips the pattern ties: after; first | tips left bare in the built box at the end: after; first | of the bed taken by the removal under G or left on no way under F, mm in the built box (in what is saved) |
|---|---|---|---|---|---|---|---|
| 3 mm at the fovea | 8 (6701, 6702, 6801, 6803, 7113, 7114, 7115, 7116) | 107.3 (74.9 to 162.3); 110.8 (76.8 to 165.0); 1.035 (1.017 to 1.066) | 26.6 (21.0 to 35.7); 27.6 (21.6 to 37.0); 1.037 (1.005 to 1.071) | 0.4 (0.0 to 1.0); 30.5 (23.0 to 37.0) | 65.1 (57.0 to 72.0); 34.4 (26.0 to 44.0) | 2.2 (0.0 to 9.0); 1.8 (0.0 to 5.0) | 2.82 (0.81 to 6.82) (1.38 (0.00 to 2.95)) |
| 4 mm about (0.5, 0) | 9 (6701, 6702, 6801, 6803, 6928, 7113, 7114, 7115, 7116) | 256.9 (199.0 to 362.0); 266.2 (211.0 to 366.9); 1.037 (1.014 to 1.066) | 54.5 (44.5 to 72.2); 56.9 (47.7 to 73.5); 1.046 (1.018 to 1.094) | 1.9 (0.0 to 8.0); 36.6 (27.0 to 50.0) | 73.2 (66.0 to 80.0); 37.1 (28.0 to 45.0) | 4.6 (0.0 to 12.0); 4.2 (0.0 to 12.0) | 3.76 (1.12 to 10.58) (2.34 (0.35 to 5.83)) |
| 6 mm at the fovea | 8 (6701, 6702, 6801, 6803, 7113, 7114, 7115, 7116) | 521.5 (422.7 to 686.5); 534.3 (434.3 to 694.9); 1.025 (1.012 to 1.044) | 101.9 (86.9 to 130.0); 104.8 (91.9 to 132.7); 1.030 (1.018 to 1.057) | 4.4 (1.0 to 8.0); 37.6 (28.0 to 43.0) | 85.6 (80.0 to 95.0); 49.2 (43.0 to 56.0) | 12.1 (5.0 to 21.0); 11.9 (4.0 to 21.0) | 3.35 (0.52 to 8.70) (2.42 (0.52 to 6.49)) |
| 4.5 mm about the nerve head | 4 (6801, 6803, 7113, 7114) | 594.7 (491.0 to 664.8); 603.0 (500.4 to 671.7); 1.015 (1.010 to 1.019) | 94.8 (87.2 to 101.1); 95.8 (88.6 to 101.8); 1.011 (1.006 to 1.017) | 9.5 (6.0 to 12.0); 47.5 (39.0 to 59.0) | 72.8 (56.0 to 90.0); 30.8 (22.0 to 36.0) | 20.8 (16.0 to 25.0); 21.5 (18.0 to 28.0) | 2.08 (1.01 to 2.90) (0.20 (0.00 to 0.78)) |

- Order A takes about twice as much as the other three: 0.84 to 1.03 % of the length that is not drawn (the means of the
  four kinds of field) against 0.42 to 0.49 % under F, 0.29 to 0.50 % under G (the bed is in the denominator there) and
  0.54 % in the pattern as delivered.
- Nothing is left standing on no way in what is saved, nor in the built box, under A, F or G in any build; the pattern as
  delivered leaves 231 pieces in what eight 6 mm fields save (16.2 mm in their built boxes).
- The removal's own check on a box 0.3 mm smaller: 0 pieces decided otherwise in every build of every state.
- Under order first the bed lands on parts that the removal then takes: 0.5 to 10.6 mm of the bed per built box (0 to
  6.5 mm in what a field saves) lie on no way after the removal (F) or are taken by it (G); the most in eye 6701 at 6 mm
  (1,024 pieces, 8.70 mm; 6.49 mm of it in what is saved), where the bed had landed on that eye's island.
- Order first makes 1 to 7 % more of the bed and up to 9 % more of its links than order after (it is made where order after has nothing
  for it to land on), and the bed then takes 23 to 59 terminals of a built box before the pattern ties any (decision 4),
  where it takes 0 to 12 under order after.

### 2.3 What one order holds and the other does not (piece by piece, what is saved)

| pair | field | n | which pieces | superficial, mm | of it in the field proper | % of the superficial bed in what is saved | bed 0, mm | between beds, mm | intermediate; deep, mm | pieces with another lumen |
|---|---|---|---|---|---|---|---|---|---|---|
| F against A | 3 mm at the fovea | 8 | in F and not in A | 5.27 (2.78 to 7.19) | 2.01 (0.98 to 4.36) | 1.317 (0.745 to 1.803) | 3.09 (1.30 to 5.13) | 3.54 (2.23 to 4.75) | 0.00 (0.00 to 0.00); 0.00 (0.00 to 0.00) | 152 (97 to 206) |
| F against A | 3 mm at the fovea | 8 | in A and not in F | 0.25 (0.10 to 0.42) | 0.14 (0.03 to 0.32) | 0.063 (0.026 to 0.105) | 0.32 (0.07 to 0.57) | 1.85 (1.13 to 2.63) | 0.00 (0.00 to 0.00); 0.00 (0.00 to 0.00) | 152 (97 to 206) |
| F against A | 4 mm about (0.5, 0) | 9 | in F and not in A | 10.90 (6.62 to 16.72) | 7.54 (3.37 to 9.51) | 1.716 (0.902 to 2.646) | 8.50 (4.17 to 15.07) | 7.43 (5.27 to 10.64) | 0.01 (0.00 to 0.05); 0.00 (0.00 to 0.00) | 315 (146 to 491) |
| F against A | 4 mm about (0.5, 0) | 9 | in A and not in F | 0.33 (0.24 to 0.51) | 0.26 (0.11 to 0.48) | 0.053 (0.037 to 0.070) | 0.50 (0.16 to 1.18) | 3.28 (2.45 to 3.92) | 0.00 (0.00 to 0.00); 0.00 (0.00 to 0.00) | 315 (146 to 491) |
| F against A | 6 mm at the fovea | 8 | in F and not in A | 15.42 (10.38 to 21.46) | 13.79 (8.85 to 19.75) | 1.291 (0.876 to 1.819) | 12.29 (7.91 to 18.47) | 10.72 (7.46 to 14.44) | 0.01 (0.00 to 0.05); 0.00 (0.00 to 0.00) | 489 (257 to 727) |
| F against A | 6 mm at the fovea | 8 | in A and not in F | 0.44 (0.25 to 0.65) | 0.42 (0.25 to 0.64) | 0.038 (0.020 to 0.054) | 0.97 (0.50 to 1.67) | 5.09 (3.59 to 6.44) | 0.00 (0.00 to 0.00); 0.00 (0.00 to 0.00) | 489 (257 to 727) |
| F against A | 4.5 mm about the nerve head | 4 | in F and not in A | 6.95 (5.40 to 8.94) | 3.24 (2.93 to 3.51) | 1.316 (1.001 to 1.601) | 8.82 (7.37 to 10.79) | 9.88 (8.92 to 11.06) | 0.02 (0.00 to 0.05); 0.00 (0.00 to 0.00) | 493 (363 to 611) |
| F against A | 4.5 mm about the nerve head | 4 | in A and not in F | 1.28 (0.84 to 1.66) | 1.23 (0.73 to 1.60) | 0.246 (0.156 to 0.319) | 0.59 (0.41 to 0.85) | 6.92 (4.96 to 9.03) | 0.00 (0.00 to 0.00); 0.00 (0.00 to 0.00) | 493 (363 to 611) |
| D against A | 6 mm at the fovea | 8 | in D and not in A | 13.59 (8.37 to 20.62) | 12.11 (6.19 to 18.88) | 1.138 (0.761 to 1.762) | 523.61 (432.68 to 683.10) | 0.04 (0.00 to 0.11) | 0.01 (0.00 to 0.05); 0.00 (0.00 to 0.00) | 0 (0 to 0) |
| D against A | 6 mm at the fovea | 8 | in A and not in D | 0.14 (0.00 to 0.23) | 0.12 (0.00 to 0.23) | 0.012 (0.000 to 0.022) | 521.62 (422.76 to 686.56) | 216.60 (169.59 to 286.85) | 0.00 (0.00 to 0.00); 0.00 (0.00 to 0.00) | 0 (0 to 0) |
| F against G | 4 mm about (0.5, 0) | 9 | in F and not in G | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | 0.000 (0.000 to 0.000) | 0.17 (0.00 to 1.01) | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00); 0.00 (0.00 to 0.00) | 0 (0 to 0) |
| F against G | 4 mm about (0.5, 0) | 9 | in G and not in F | 0.00 (0.00 to 0.03) | 0.00 (0.00 to 0.03) | 0.001 (0.000 to 0.005) | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00); 0.00 (0.00 to 0.00) | 0 (0 to 0) |
| F against G | 4.5 mm about the nerve head | 4 | in F and not in G | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | 0.000 (0.000 to 0.000) | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00); 0.00 (0.00 to 0.00) | 0 (0 to 0) |
| F against G | 4.5 mm about the nerve head | 4 | in G and not in F | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | 0.000 (0.000 to 0.000) | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00) | 0.00 (0.00 to 0.00); 0.00 (0.00 to 0.00) | 0 (0 to 0) |

Parts wider than 0.5 mm that F holds and A does not (record, width mm, length mm, by bed): ['F_A_e6803_f3', 0.5657, 2.3203, {'nerve fibre layer': 1.3865, 'superficial': 0.4226, 'between beds': 0.5112}]; ['F_A_e7114_f3', 0.5166, 3.2898, {'nerve fibre layer': 1.1204, 'superficial': 1.4216, 'between beds': 0.7478}]; ['F_A_e6701_m4', 0.8807, 5.8925, {'nerve fibre layer': 2.0143, 'superficial': 2.7961, 'between beds': 1.0821}]; ['F_A_e6702_m4', 0.5102, 3.0515, {'nerve fibre layer': 1.3781, 'superficial': 0.8291, 'between beds': 0.8442}]; ['F_A_e6801_m4', 0.7698, 10.969, {'nerve fibre layer': 3.931, 'superficial': 5.0634, 'between beds': 1.9746}]; ['F_A_e6801_m4', 0.694, 6.6534, {'nerve fibre layer': 2.2628, 'superficial': 2.9349, 'between beds': 1.4556}]; ['F_A_e6803_m4', 1.0114, 15.8394, {'nerve fibre layer': 7.1164, 'superficial': 5.9937, 'between beds': 2.7292}]; ['F_A_e6928_m4', 0.6382, 6.4517, {'nerve fibre layer': 2.5117, 'superficial': 2.7335, 'between beds': 1.2065}]; ['F_A_e6928_m4', 0.7596, 3.0747, {'nerve fibre layer': 1.1638, 'superficial': 1.2533, 'between beds': 0.6576}]; ['F_A_e7114_m4', 0.9546, 7.5452, {'nerve fibre layer': 2.3529, 'superficial': 3.7924, 'between beds': 1.3999}]; ['F_A_e6701_f6', 0.8807, 5.8925, {'nerve fibre layer': 2.0143, 'superficial': 2.7961, 'between beds': 1.0821}]; ['F_A_e6701_f6', 0.551, 3.3954, {'nerve fibre layer': 1.4096, 'superficial': 1.1332, 'between beds': 0.8526}]; ['F_A_e6702_f6', 0.5102, 3.0515, {'nerve fibre layer': 1.3781, 'superficial': 0.8291, 'between beds': 0.8442}]; ['F_A_e6702_f6', 0.5246, 2.4837, {'nerve fibre layer': 1.0426, 'superficial': 0.8658, 'between beds': 0.5753}]; ['F_A_e6801_f6', 0.7698, 10.969, {'nerve fibre layer': 3.931, 'superficial': 5.0634, 'between beds': 1.9746}]; ['F_A_e6801_f6', 0.694, 6.6534, {'nerve fibre layer': 2.2628, 'superficial': 2.9349, 'between beds': 1.4556}]; ['F_A_e6801_f6', 0.5825, 4.8367, {'nerve fibre layer': 1.9014, 'superficial': 1.9682, 'between beds': 0.9671}]; ['F_A_e6801_f6', 0.5532, 2.089, {'nerve fibre layer': 1.3773, 'superficial': 0.3617, 'between beds': 0.35}]; ['F_A_e6803_f6', 1.0114, 15.8394, {'nerve fibre layer': 7.1164, 'superficial': 5.9937, 'between beds': 2.7292}]; ['F_A_e6803_f6', 0.6304, 5.0247, {'nerve fibre layer': 1.5158, 'superficial': 2.0934, 'between beds': 1.4155}]; ['F_A_e6803_f6', 0.6356, 3.3097, {'nerve fibre layer': 1.1412, 'superficial': 1.2898, 'between beds': 0.8788}]; ['F_A_e6803_f6', 0.6344, 2.118, {'nerve fibre layer': 0.6581, 'superficial': 0.9801, 'between beds': 0.4798}]; ['F_A_e6801_d45', 0.5532, 2.089, {'nerve fibre layer': 1.3773, 'superficial': 0.3617, 'between beds': 0.35}]; ['F_A_e6803_d45', 0.5253, 5.9458, {'nerve fibre layer': 2.3393, 'superficial': 2.2881, 'between beds': 1.3183}]; ['F_A_e6803_d45', 0.6356, 3.3097, {'nerve fibre layer': 1.1412, 'superficial': 1.2898, 'between beds': 0.8788}]; ['F_A_e6803_d45', 0.6168, 1.9806, {'nerve fibre layer': 0.6265, 'superficial': 0.9417, 'between beds': 0.4124}]; ['F_A_e7114_d45', 0.65, 5.2409, {'nerve fibre layer': 1.6655, 'superficial': 2.8027, 'between beds': 0.7727}]; ['F_A_e7114_d45', 0.7539, 5.0699, {'nerve fibre layer': 1.8044, 'superficial': 1.1511, 'between beds': 2.1144}]; ['F_A_e7114_d45', 0.5803, 3.02, {'nerve fibre layer': 1.5249, 'superficial': 0.404, 'between beds': 1.0911}]

- What F holds and A does not is superficial bed, bed of the nerve fibre layer and links in about equal parts: where the
  superficial bed goes under A, the bed that is laid afterwards finds nothing to land on and is not made either.
- It is many small parts and a few wide ones (the superficial parts that only order first holds, by their width;
  `code/jc_partsum.py` over the records of the blood):

| field | eye | parts | superficial bed in them, mm (in what is saved) | under 0.1 mm across: parts (mm) | 0.1 to 0.2 | 0.2 to 0.3 | 0.3 to 0.5 | 0.5 to 1 | the widest, mm across (mm of bed) |
|---|---|---|---|---|---|---|---|---|---|
| 3 mm at the fovea | 6701 | 12 | 6.2 | 1 (0.1) | 9 (3.0) | 1 (0.9) | 1 (2.3) | 0 (0.0) | 0.40 (2.3) |
| 3 mm at the fovea | 6702 | 8 | 2.8 | 2 (0.2) | 4 (1.0) | 1 (0.4) | 1 (1.1) | 0 (0.0) | 0.31 (1.1) |
| 3 mm at the fovea | 6801 | 16 | 6.4 | 4 (0.3) | 7 (1.9) | 4 (2.8) | 1 (1.4) | 0 (0.0) | 0.31 (1.4) |
| 3 mm at the fovea | 6803 | 18 | 7.2 | 7 (1.2) | 7 (2.4) | 3 (2.7) | 1 (0.9) | 0 (0.0) | 0.32 (0.9) |
| 3 mm at the fovea | 7113 | 8 | 3.3 | 1 (0.2) | 5 (1.9) | 2 (1.1) | 0 (0.0) | 0 (0.0) | 0.23 (0.6) |
| 3 mm at the fovea | 7114 | 12 | 5.7 | 4 (0.6) | 5 (1.9) | 2 (1.5) | 1 (1.7) | 0 (0.0) | 0.44 (1.7) |
| 3 mm at the fovea | 7115 | 13 | 7.0 | 2 (0.2) | 6 (1.8) | 3 (1.8) | 2 (3.2) | 0 (0.0) | 0.41 (1.4) |
| 3 mm at the fovea | 7116 | 13 | 3.6 | 6 (1.1) | 5 (1.2) | 2 (1.3) | 0 (0.0) | 0 (0.0) | 0.24 (0.4) |
| 3 mm at the fovea | mean of 8 eyes (least to most) | 12.5 (8 to 18) | 5.3 (2.8 to 7.2) | 3.4 | 6.0 | 2.2 | 0.9 | 0.0 | parts wider than 0.3 mm per field: 0.9 (0 to 2) |
| 4 mm about (0.5, 0) | 6701 | 30 | 14.7 | 7 (0.9) | 15 (5.2) | 6 (4.8) | 2 (3.8) | 0 (0.0) | 0.40 (2.3) |
| 4 mm about (0.5, 0) | 6702 | 20 | 6.8 | 7 (0.9) | 9 (3.0) | 2 (1.0) | 2 (2.0) | 0 (0.0) | 0.31 (0.8) |
| 4 mm about (0.5, 0) | 6801 | 20 | 16.3 | 2 (0.1) | 10 (2.9) | 5 (4.4) | 1 (1.7) | 2 (7.3) | 0.69 (5.1) |
| 4 mm about (0.5, 0) | 6803 | 26 | 16.7 | 9 (1.4) | 9 (3.2) | 5 (4.2) | 2 (1.9) | 1 (6.0) | 0.78 (6.0) |
| 4 mm about (0.5, 0) | 6928 | 24 | 10.7 | 10 (1.7) | 8 (2.3) | 4 (2.8) | 1 (1.1) | 1 (2.7) | 0.54 (2.7) |
| 4 mm about (0.5, 0) | 7113 | 17 | 8.0 | 4 (0.6) | 7 (2.8) | 4 (2.4) | 2 (2.2) | 0 (0.0) | 0.32 (1.0) |
| 4 mm about (0.5, 0) | 7114 | 16 | 8.9 | 4 (0.6) | 7 (2.4) | 3 (1.8) | 1 (1.7) | 1 (2.4) | 0.54 (2.4) |
| 4 mm about (0.5, 0) | 7115 | 19 | 9.3 | 6 (0.8) | 7 (2.2) | 3 (2.0) | 3 (4.3) | 0 (0.0) | 0.41 (1.4) |
| 4 mm about (0.5, 0) | 7116 | 26 | 6.6 | 11 (1.8) | 13 (3.6) | 2 (1.3) | 0 (0.0) | 0 (0.0) | 0.24 (0.4) |
| 4 mm about (0.5, 0) | mean of 9 eyes (least to most) | 22.0 (16 to 30) | 10.9 (6.6 to 16.7) | 6.7 | 9.4 | 3.8 | 1.6 | 0.6 | parts wider than 0.3 mm per field: 2.1 (0 to 3) |
| 6 mm at the fovea | 6701 | 44 | 19.9 | 9 (1.3) | 24 (7.5) | 7 (5.1) | 4 (5.9) | 0 (0.0) | 0.40 (2.3) |
| 6 mm at the fovea | 6702 | 34 | 11.9 | 10 (1.7) | 17 (5.9) | 5 (2.3) | 2 (2.0) | 0 (0.0) | 0.31 (0.8) |
| 6 mm at the fovea | 6801 | 29 | 21.5 | 3 (0.4) | 16 (5.0) | 6 (5.1) | 2 (3.7) | 2 (7.3) | 0.69 (5.1) |
| 6 mm at the fovea | 6803 | 35 | 21.3 | 11 (1.6) | 13 (4.2) | 7 (5.2) | 2 (2.1) | 2 (8.1) | 0.78 (6.0) |
| 6 mm at the fovea | 7113 | 26 | 11.1 | 7 (0.9) | 11 (3.9) | 5 (2.7) | 3 (3.6) | 0 (0.0) | 0.37 (1.3) |
| 6 mm at the fovea | 7114 | 22 | 10.4 | 7 (1.2) | 10 (3.1) | 3 (1.9) | 1 (1.7) | 1 (2.4) | 0.54 (2.4) |
| 6 mm at the fovea | 7115 | 26 | 13.3 | 5 (0.8) | 13 (4.1) | 4 (2.5) | 4 (5.9) | 0 (0.0) | 0.41 (1.4) |
| 6 mm at the fovea | 7116 | 44 | 14.0 | 13 (2.0) | 23 (6.9) | 8 (5.1) | 0 (0.0) | 0 (0.0) | 0.27 (0.9) |
| 6 mm at the fovea | mean of 8 eyes (least to most) | 32.5 (22 to 44) | 15.4 (10.4 to 21.5) | 8.1 | 15.9 | 5.6 | 2.2 | 0.6 | parts wider than 0.3 mm per field: 2.9 (0 to 4) |
| 4.5 mm about the nerve head | 6801 | 14 | 6.2 | 2 (0.3) | 8 (2.4) | 3 (1.9) | 1 (1.7) | 0 (0.0) | 0.37 (1.7) |
| 4.5 mm about the nerve head | 6803 | 16 | 8.9 | 4 (0.5) | 4 (1.0) | 5 (2.9) | 3 (4.6) | 0 (0.0) | 0.39 (1.0) |
| 4.5 mm about the nerve head | 7113 | 21 | 5.4 | 8 (0.7) | 9 (3.0) | 3 (1.1) | 1 (0.6) | 0 (0.0) | 0.32 (0.6) |
| 4.5 mm about the nerve head | 7114 | 17 | 7.2 | 6 (1.1) | 7 (2.3) | 3 (1.4) | 0 (0.0) | 1 (2.4) | 0.54 (2.4) |
| 4.5 mm about the nerve head | mean of 4 eyes (least to most) | 17.0 (14 to 21) | 6.9 (5.4 to 8.9) | 5.0 | 7.0 | 3.5 | 1.2 | 0.2 | parts wider than 0.3 mm per field: 1.5 (1 to 3) |

- F and G hold the same superficial bed to the piece (0.00 mm either way in thirteen fields, but for the three pieces of the
  tie that the pattern gives the tip of eye 6701 under G); they differ in the dead pieces of the bed alone. Whatever is
  said below of the superficial bed under F holds for G.
- The pattern as delivered and order first hold the same amount of superficial bed in a 6 mm field to about a millimetre
  in the mean of eight eyes (859.4 and 860.6 mm; order after 848.1 mm; section 3, the first table): order first is, for
  that bed, the delivered pattern with its wide dead parts gone or carried.

### 2.4 The rules

**A1, the same tissue** (the second judge's `same_tissue.py` on what the smaller field saves, both ways; pairs that the
earlier stages did not use: the 3 mm field in the 4 mm field; a 3 mm field moved 0.7 mm onto the margin of the nerve head in
the nerve-head field; six fields of 2 mm laid over the 6 mm field of eye 7118; an odd 3 mm field and a 3 mm field in the
corner of that 6 mm field; three 3 mm fields cut through the patch of eye 6803, section 5, are listed there):

```
A_e6701_f3_in_m4                       box [-1.9, -1.9, 1.9, 1.9] pieces 140817/140817 without 0+0 lumen 0 label 0  THE SAME
A_e6702_f3_in_m4                       box [-1.9, -1.9, 1.9, 1.9] pieces 132463/132463 without 0+0 lumen 0 label 0  THE SAME
A_e6801_f3_in_m4                       box [-1.9, -1.9, 1.9, 1.9] pieces 151429/151429 without 0+0 lumen 0 label 0  THE SAME
A_e6803_f3_in_m4                       box [-1.9, -1.9, 1.9, 1.9] pieces 147120/147120 without 0+0 lumen 0 label 0  THE SAME
A_e6803_h3_in_d45                      box [1.6038999999999999, -0.8549, 5.4039, 2.9451] pieces 143672/143672 without 0+0 lumen 0 label 0  THE SAME
A_e7113_f3_in_m4                       box [-1.9, -1.9, 1.9, 1.9] pieces 144176/144176 without 0+0 lumen 0 label 0  THE SAME
A_e7113_h3_in_d45                      box [2.2714000000000003, -1.2412999999999998, 6.071400000000001, 2.5587] pieces 149250/149250 without 0+0 lumen 0 label 0  THE SAME
A_e7114_f3_in_m4                       box [-1.9, -1.9, 1.9, 1.9] pieces 124852/124852 without 0+0 lumen 0 label 0  THE SAME
A_e7115_f3_in_m4                       box [-1.9, -1.9, 1.9, 1.9] pieces 145436/145436 without 0+0 lumen 0 label 0  THE SAME
A_e7116_f3_in_m4                       box [-1.9, -1.9, 1.9, 1.9] pieces 168308/168308 without 0+0 lumen 0 label 0  THE SAME
A_e7116_f3x_halo06_in_f3x              box [-1.9, -1.9, 1.9, 1.9] pieces 168308/168308 without 0+0 lumen 0 label 0  THE SAME
A_e7116_f3x_halo15_in_f3x              box [-1.9, -1.9, 1.9, 1.9] pieces 168308/168308 without 0+0 lumen 0 label 0  THE SAME
A_e7117_n3_halo06_in_n3                box [0.7000000000000002, -1.4, 4.5, 2.4] pieces 140356/140356 without 0+0 lumen 0 label 0  THE SAME
A_e7117_n3y_halo15_in_n3y              box [0.7000000000000002, -1.4, 4.5, 2.4] pieces 140356/140356 without 0+0 lumen 0 label 0  THE SAME
A_e7118_o3_in_f6x                      box [-1.1629999999999998, -2.511, 2.637, 1.289] pieces 141756/141756 without 0+0 lumen 0 label 0  THE SAME
A_e7118_s3_in_f6x                      box [-0.44999999999999996, -0.5499999999999998, 3.3499999999999996, 3.25] pieces 140458/140458 without 0+0 lumen 0 label 0  THE SAME
A_e7118_t2_1_in_f6y                    box [-3.0999999999999996, -3.0999999999999996, -0.30000000000000004, -0.30000000000000004] pieces 67027/67027 without 0+0 lumen 0 label 0  THE SAME
A_e7118_t2_2_in_f6y                    box [-3.0999999999999996, 0.30000000000000004, -0.30000000000000004, 3.0999999999999996] pieces 67797/67797 without 0+0 lumen 0 label 0  THE SAME
A_e7118_t2_3_in_f6y                    box [0.30000000000000004, -3.0999999999999996, 3.0999999999999996, -0.30000000000000004] pieces 82529/82529 without 0+0 lumen 0 label 0  THE SAME
A_e7118_t2_4_in_f6y                    box [0.30000000000000004, 0.30000000000000004, 3.0999999999999996, 3.0999999999999996] pieces 79747/79747 without 0+0 lumen 0 label 0  THE SAME
A_e7118_t2_5_in_f6y                    box [-1.2999999999999998, 0.5, 1.5, 3.3] pieces 75048/75048 without 0+0 lumen 0 label 0  THE SAME
A_e7118_t2_6_in_f6y                    box [0.5, -1.5999999999999999, 3.3, 1.2] pieces 81950/81950 without 0+0 lumen 0 label 0  THE SAME
F_e6701_f3_in_m4                       box [-1.9, -1.9, 1.9, 1.9] pieces 141686/141686 without 0+0 lumen 0 label 0  THE SAME
F_e6702_f3_in_m4                       box [-1.9, -1.9, 1.9, 1.9] pieces 132833/132833 without 0+0 lumen 0 label 0  THE SAME
F_e6801_f3_in_m4                       box [-1.9, -1.9, 1.9, 1.9] pieces 152580/152580 without 0+0 lumen 0 label 0  THE SAME
F_e6803_f3_in_m4                       box [-1.9, -1.9, 1.9, 1.9] pieces 148566/148566 without 0+0 lumen 0 label 0  THE SAME
F_e6803_h3_in_d45                      box [1.6038999999999999, -0.8549, 5.4039, 2.9451] pieces 144668/144668 without 0+0 lumen 0 label 0  THE SAME
F_e7113_f3_in_m4                       box [-1.9, -1.9, 1.9, 1.9] pieces 144879/144879 without 0+0 lumen 0 label 0  THE SAME
F_e7113_h3_in_d45                      box [2.2714000000000003, -1.2412999999999998, 6.071400000000001, 2.5587] pieces 149711/149711 without 0+0 lumen 0 label 0  THE SAME
F_e7114_f3_in_m4                       box [-1.9, -1.9, 1.9, 1.9] pieces 125983/125983 without 0+0 lumen 0 label 0  THE SAME
F_e7115_f3_in_m4                       box [-1.9, -1.9, 1.9, 1.9] pieces 146663/146663 without 0+0 lumen 0 label 0  THE SAME
F_e7116_f3_in_m4                       box [-1.9, -1.9, 1.9, 1.9] pieces 168926/168926 without 0+0 lumen 0 label 0  THE SAME
F_e7116_f3x_halo06_in_f3x              box [-1.9, -1.9, 1.9, 1.9] pieces 168926/168926 without 0+0 lumen 0 label 0  THE SAME
F_e7116_f3x_halo15_in_f3x              box [-1.9, -1.9, 1.9, 1.9] pieces 168926/168926 without 0+0 lumen 0 label 0  THE SAME
F_e7117_n3_halo06_in_n3                box [0.7000000000000002, -1.4, 4.5, 2.4] pieces 141306/141306 without 0+0 lumen 0 label 0  THE SAME
F_e7117_n3y_halo15_in_n3y              box [0.7000000000000002, -1.4, 4.5, 2.4] pieces 141306/141306 without 0+0 lumen 0 label 0  THE SAME
F_e7118_o3_in_f6x                      box [-1.1629999999999998, -2.511, 2.637, 1.289] pieces 141916/141916 without 0+0 lumen 0 label 0  THE SAME
F_e7118_s3_in_f6x                      box [-0.44999999999999996, -0.5499999999999998, 3.3499999999999996, 3.25] pieces 140728/140728 without 0+0 lumen 0 label 0  THE SAME
F_e7118_t2_1_in_f6y                    box [-3.0999999999999996, -3.0999999999999996, -0.30000000000000004, -0.30000000000000004] pieces 67032/67032 without 0+0 lumen 0 label 0  THE SAME
F_e7118_t2_2_in_f6y                    box [-3.0999999999999996, 0.30000000000000004, -0.30000000000000004, 3.0999999999999996] pieces 67863/67863 without 0+0 lumen 0 label 0  THE SAME
F_e7118_t2_3_in_f6y                    box [0.30000000000000004, -3.0999999999999996, 3.0999999999999996, -0.30000000000000004] pieces 82902/82902 without 0+0 lumen 0 label 0  THE SAME
F_e7118_t2_4_in_f6y                    box [0.30000000000000004, 0.30000000000000004, 3.0999999999999996, 3.0999999999999996] pieces 79823/79823 without 0+0 lumen 0 label 0  THE SAME
F_e7118_t2_5_in_f6y                    box [-1.2999999999999998, 0.5, 1.5, 3.3] pieces 75226/75226 without 0+0 lumen 0 label 0  THE SAME
F_e7118_t2_6_in_f6y                    box [0.5, -1.5999999999999999, 3.3, 1.2] pieces 82300/82300 without 0+0 lumen 0 label 0  THE SAME
G_e6803_h3_in_d45                      box [1.6038999999999999, -0.8549, 5.4039, 2.9451] pieces 144668/144668 without 0+0 lumen 0 label 0  THE SAME
G_e7113_h3_in_d45                      box [2.2714000000000003, -1.2412999999999998, 6.071400000000001, 2.5587] pieces 149711/149711 without 0+0 lumen 0 label 0  THE SAME
G_e7116_f3x_halo06_in_f3x              box [-1.9, -1.9, 1.9, 1.9] pieces 168926/168926 without 0+0 lumen 0 label 0  THE SAME
G_e7116_f3x_halo15_in_f3x              box [-1.9, -1.9, 1.9, 1.9] pieces 168926/168926 without 0+0 lumen 0 label 0  THE SAME
G_e7118_t2_1_in_f6y                    box [-3.0999999999999996, -3.0999999999999996, -0.30000000000000004, -0.30000000000000004] pieces 67032/67032 without 0+0 lumen 0 label 0  THE SAME
G_e7118_t2_2_in_f6y                    box [-3.0999999999999996, 0.30000000000000004, -0.30000000000000004, 3.0999999999999996] pieces 67863/67863 without 0+0 lumen 0 label 0  THE SAME
G_e7118_t2_3_in_f6y                    box [0.30000000000000004, -3.0999999999999996, 3.0999999999999996, -0.30000000000000004] pieces 82902/82902 without 0+0 lumen 0 label 0  THE SAME
G_e7118_t2_4_in_f6y                    box [0.30000000000000004, 0.30000000000000004, 3.0999999999999996, 3.0999999999999996] pieces 79823/79823 without 0+0 lumen 0 label 0  THE SAME
G_e7118_t2_5_in_f6y                    box [-1.2999999999999998, 0.5, 1.5, 3.3] pieces 75226/75226 without 0+0 lumen 0 label 0  THE SAME
G_e7118_t2_6_in_f6y                    box [0.5, -1.5999999999999999, 3.3, 1.2] pieces 82300/82300 without 0+0 lumen 0 label 0  THE SAME
54 comparisons, 0 not the same
```

**A2, the same bytes**: eye 7114 at 3 mm from fresh processes with `PYTHONHASHSEED` 101, 202 and 0: the node table, the
segment table and the layer file have the same md5 under A, under F and under G (three, three and two processes). Fields that
a queue built and that a job of mine built again in a fresh process (the 6 mm field with another hash seed):
  A_e6803_m4 (hash seeds 0 and 0): the same md5 of all three files; F_e6803_m4 (hash seeds 0 and 0): the same md5 of all three files; G_e6803_m4 (hash seeds 0 and 0): the same md5 of all three files; A_e7115_m4 (hash seeds 0 and 0): the same md5 of all three files; F_e7115_m4 (hash seeds 0 and 0): the same md5 of all three files; G_e7115_m4 (hash seeds 0 and 0): the same md5 of all three files; A_e6803_f6 (hash seeds 77 and 0): the same md5 of all three files.

**A3, the reach.** Neither order has a sum that holds at the halo of 1.0 mm (the text of the steps, "The reach, as a sum").
For A: the removal by itself holds with nothing to spare (bound 1.0 mm + one link of at most 0.08 mm against halo 1.0 mm +
the pad of 0.08 mm that growth is built beyond the box: the removal's judge); the bed laid afterwards reads the superficial
bed up to a link and an ear beyond what is saved, where a part that is dead only because the box ends may now have gone.
For G: the bed reads the grown bed first, then the removal reads a graph with the bed in it. MEASURED, the whole pattern
with another halo against the default, what is saved: the comparisons named `halo06` and `halo15` in the list above (eye
7116 at 3 mm with 0.6 and 1.5 mm under A, F and G; eye 7117 in the dense nasal field about (2.6, 0.5) with 0.6 and 1.5 mm
under A and F: ten comparisons, none with a difference, also where the halo is narrower than the bound). The first agent's
hypothesis "raising the bound took away room that the bed had" is not borne out by any of them, nor by the six small
fields laid over a 6 mm field; nobody has constructed a field in which a part is dead only because the box ends and reaches
the saved edge.

**A4**: 2.1. **A5, cost** (one process a build at nice 15, on a machine at a load of 4 to 5 with other jobs; every build of
this stage with the default halo and without the solve, `code/jc_cost.py`):

| field, mm | state | builds | seconds: mean (least to most) | builds of a 3 mm field over 20 s | peak memory, MB: mean (least to most) |
|---|---|---|---|---|---|
| 2 | A after | 6 | 11.2 (8.3 to 16.0) | - | 355 (319 to 390) |
| 2 | F first, stays | 6 | 11.2 (8.5 to 18.4) | - | 349 (321 to 380) |
| 2 | G first, may go | 6 | 9.9 (7.2 to 11.7) | - | 348 (320 to 378) |
| 3 | D delivered | 1 | 19.4 (19.4 to 19.4) | 0 of 1 | 436 (436 to 436) |
| 3 | N removal mended, no bed | 1 | 8.4 (8.4 to 8.4) | 0 of 1 | 347 (347 to 347) |
| 3 | A after | 21 | 16.1 (10.8 to 25.5) | 4 of 21 | 477 (406 to 544) |
| 3 | F first, stays | 17 | 16.0 (13.2 to 25.4) | 1 of 17 | 460 (397 to 527) |
| 3 | G first, may go | 9 | 18.0 (13.0 to 26.2) | 2 of 9 | 475 (404 to 533) |
| 4 | A after | 11 | 20.9 (17.0 to 30.1) | - | 555 (530 to 604) |
| 4 | F first, stays | 11 | 22.4 (19.7 to 26.6) | - | 534 (514 to 582) |
| 4 | G first, may go | 11 | 20.9 (17.6 to 23.7) | - | 534 (520 to 567) |
| 4 | H | 2 | 19.8 (19.1 to 20.4) | - | 536 (530 to 541) |
| 4 | A with revive on | 1 | 27.2 (27.2 to 27.2) | - | 558 (558 to 558) |
| 4.5 | M mended bed after the delivered removal | 1 | 24.5 (24.5 to 24.5) | - | 670 (670 to 670) |
| 4.5 | A after | 4 | 24.4 (22.2 to 29.8) | - | 645 (610 to 671) |
| 4.5 | F first, stays | 4 | 27.3 (22.8 to 37.0) | - | 633 (602 to 653) |
| 4.5 | G first, may go | 4 | 26.0 (22.5 to 31.4) | - | 634 (594 to 661) |
| 6 | D delivered | 9 | 27.9 (23.3 to 38.4) | - | 625 (598 to 660) |
| 6 | N removal mended, no bed | 1 | 24.2 (24.2 to 24.2) | - | 578 (578 to 578) |
| 6 | M mended bed after the delivered removal | 1 | 40.3 (40.3 to 40.3) | - | 707 (707 to 707) |
| 6 | A after | 13 | 34.2 (26.4 to 43.3) | - | 701 (656 to 772) |
| 6 | F first, stays | 10 | 34.5 (29.0 to 44.7) | - | 678 (636 to 760) |
| 6 | G first, may go | 5 | 34.3 (29.2 to 45.6) | - | 685 (642 to 761) |
| 6 | A with revive on | 1 | 43.1 (43.1 to 43.1) | - | 695 (695 to 695) |

Peak memory is under 1 GB in every build of every state (at most 772 MB, a 6 mm field); a 3 mm field takes 406 to 544 MB.
A 3 mm field takes 16 s in the mean under A and under F and 18 s under G; 7 of the 47 builds of a 3 mm field under the
three orders took 20 to 26 s at this load, as the one build of the pattern as delivered took 19 s: under 20 s is not kept
in every build on a loaded machine, and no order stands out. A 6 mm field: 34 s under each order and 680 to 700 MB,
against 28 s and 625 MB for the pattern as delivered: the mended bed costs 6 s and 60 to 75 MB, the order nothing that
can be told apart at this load. The removal reads 80,000 to 130,000 pieces of the bed more under order first.

**No generator with a state, no lumen from a solve, no order of handling**: the probe adds no draw (`nfl.py` and
`hashing.py` are the mended bed's files; the probe's lines in `wire.py` and `field.py` hold no hash and no generator); no
pressure and no flow is read (every network here was built without the solve; the ones built with it for the renderings
have the same geometry by construction of `assemble.make`, not checked by me byte for byte). One thing depends on an
order under order first and is a decision, not an accident: the bed's ties of bare tips are made before the pattern's
(decision 4).

## 3. The holes against healthy eyes

**What was measured on what.** Everything here is of the 6 mm field at the fovea of simulated eyes, in the states D, A and F
(the superficial bed of G is F's to the piece, section 2.3). `code/jb_holes.py` (the first agent's; it imports the
rasteriser, the reader of depths and the labeller of closed spaces of the removal's judge unchanged, so that a number here
and a number there are one measurement). I did not write or re-implement it; I read it, made the tables again from its
records and looked at two of its drawings.

- **Views by depth** (the middle of a piece against the layer file of its network): `bed1` the superficial bed alone;
  `slab` everything above the boundary of the inner plexiform and inner nuclear layer (the device's superficial slab as
  the coordinator's note gives it for Jeremic and Terada): the bed of the nerve fibre layer, the superficial bed, the drawn
  vessels and 47 % of the intermediate bed, which lies ON that boundary; `slab10` to 10 um above the boundary (5 % of the
  intermediate bed); `slab15` to 15 um below it (Krawitz; all of the intermediate bed); `all` one projection
  (Schottenhamml). The first table below says what each view holds.
- **Two masks**: the GRAPH (centre lines one pixel of 4 um wide, drawn vessels their lumen) and a DRAWN MASK in which
  every vessel is as wide as a picture would show it (lumen + 15 um: a capillary 21 um). No instrument, no noise, no
  threshold, no capillary lost to slow blood: the published numbers are of pictures, and a picture loses capillaries and
  breaks lines, so the published numbers should lie ABOVE a graph's.
- **No number from a rendered picture.** The first agent put one rendered scan through Phansalkar's threshold and a
  skeleton and gave the measure up (it turned the noise of the dark ground into vessel: 54 % of the pixels; taken over from
  the log, not repeated). What a rendered scan shows at two holes is in section 4.

### 3.1 Eye by eye

| eye | state | superficial bed alone: largest circle, um (where) | slab to the IPL/INL boundary: largest circle, um (where) | slab, share beyond 30 um, whole field % | slab, deficits above 28,000 um2 outside the centre | slab, drawn mask: spaces above 0.03 mm2 in the field (within 1 mm of the fovea) | superficial bed alone, drawn mask: the same |
|---|---|---|---|---|---|---|---|
| 6701 | D | 233.6 (outer ring superior) | 144.0 (corner temporal) | 3.548 | 0 | 9 (0) | 75 (0) |
| 6701 | A | 305.5 (outer ring nasal) | 150.9 (outer ring nasal) | 4.195 | 0 | 15 (0) | 78 (0) |
| 6701 | F | 219.7 (outer ring superior) | 144.0 (corner temporal) | 3.733 | 0 | 11 (0) | 74 (0) |
| 6702 | D | 275.5 (outer ring nasal) | 150.9 (corner superior) | 3.405 | 0 | 13 (0) | 84 (5) |
| 6702 | A | 275.5 (outer ring nasal) | 168.8 (outer ring nasal) | 3.689 | 1 (29712 outer ring nasal) | 18 (0) | 84 (5) |
| 6702 | F | 215.4 (outer ring inferior) | 150.9 (corner superior) | 3.39 | 0 | 13 (0) | 84 (4) |
| 6801 | D | 208.0 (outer ring temporal) | 131.2 (outer ring temporal) | 2.734 | 0 | 5 (0) | 64 (3) |
| 6801 | A | 297.0 (outer ring inferior) | 144.0 (outer ring inferior) | 3.009 | 0 | 11 (0) | 68 (3) |
| 6801 | F | 208.0 (outer ring temporal) | 144.0 (outer ring inferior) | 2.641 | 0 | 4 (0) | 64 (3) |
| 6803 | D | 200.0 (outer ring superior) | 152.8 (outer ring temporal) | 2.86 | 0 | 7 (1) | 68 (4) |
| 6803 | A | 310.7 (outer ring superior) | 167.0 (outer ring superior) | 3.201 | 2 (37600 outer ring superior, 33648 outer ring superior) | 12 (1) | 69 (4) |
| 6803 | F | 256.5 (corner superior) | 152.8 (outer ring temporal) | 2.651 | 0 | 8 (1) | 68 (4) |
| 7113 | D | 233.2 (corner nasal) | 173.1 (outer ring temporal) | 2.768 | 0 | 7 (0) | 45 (4) |
| 7113 | A | 248.9 (outer ring nasal) | 143.1 (corner temporal) | 2.863 | 0 | 6 (0) | 49 (4) |
| 7113 | F | 233.2 (corner nasal) | 143.1 (corner temporal) | 2.681 | 0 | 5 (0) | 47 (4) |
| 7114 | D | 211.2 (outer ring superior) | 146.9 (inner ring temporal) | 4.712 | 0 | 7 (1) | 79 (10) |
| 7114 | A | 225.3 (outer ring nasal) | 146.9 (inner ring temporal) | 4.798 | 0 | 15 (1) | 82 (10) |
| 7114 | F | 210.0 (outer ring superior) | 146.9 (inner ring temporal) | 4.466 | 0 | 10 (1) | 81 (10) |
| 7115 | D | 236.2 (outer ring superior) | 159.4 (corner temporal) | 2.511 | 0 | 5 (0) | 60 (1) |
| 7115 | A | 288.4 (corner inferior) | 173.1 (outer ring temporal) | 2.777 | 0 | 8 (0) | 64 (1) |
| 7115 | F | 243.3 (outer ring temporal) | 173.1 (outer ring temporal) | 2.543 | 0 | 5 (0) | 58 (1) |
| 7116 | D | 208.0 (outer ring temporal) | 144.2 (outer ring inferior) | 2.202 | 0 | 6 (0) | 72 (1) |
| 7116 | A | 208.0 (outer ring temporal) | 144.2 (outer ring inferior) | 2.315 | 0 | 9 (0) | 74 (1) |
| 7116 | F | 208.0 (outer ring temporal) | 144.2 (outer ring inferior) | 2.167 | 0 | 6 (0) | 68 (1) |

| mean (least to most), 8 eyes | state | superficial alone: largest circle | slab: largest circle | slab: beyond 30 um % | slab: deficits above 28,000 um2 | slab mask: spaces above 0.03 mm2 in the field | within 1 mm | superficial alone mask: in the field | within 1 mm |
|---|---|---|---|---|---|---|---|---|---|
| | D | 225.7 (200.0 to 275.5) | 150.3 (131.2 to 173.1) | 3.09 (2.20 to 4.71) | 0.00 (0.00 to 0.00) | 7.4 (5.0 to 13.0) | 0.25 (0.00 to 1.00) | 68.4 (45.0 to 84.0) | 3.50 (0.00 to 10.00) |
| | A | 269.9 (208.0 to 310.7) | 154.8 (143.1 to 173.1) | 3.36 (2.31 to 4.80) | 0.38 (0.00 to 2.00) | 11.8 (6.0 to 18.0) | 0.25 (0.00 to 1.00) | 71.0 (49.0 to 84.0) | 3.50 (0.00 to 10.00) |
| | F | 224.3 (208.0 to 256.5) | 149.9 (143.1 to 173.1) | 3.03 (2.17 to 4.47) | 0.00 (0.00 to 0.00) | 7.8 (4.0 to 13.0) | 0.25 (0.00 to 1.00) | 68.0 (47.0 to 84.0) | 3.38 (0.00 to 10.00) |

where the spaces above 0.03 mm2 of the slab mask lie, D, all eyes together: by ring {'corner': 25, 'outer ring': 28, 'inner ring': 6}; by side {'temporal': 34, 'superior': 10, 'inferior': 13, 'nasal': 2}
where the spaces above 0.03 mm2 of the slab mask lie, A, all eyes together: by ring {'outer ring': 59, 'corner': 27, 'inner ring': 8}; by side {'superior': 27, 'temporal': 37, 'inferior': 18, 'nasal': 12}
where the spaces above 0.03 mm2 of the slab mask lie, F, all eyes together: by ring {'corner': 26, 'outer ring': 28, 'inner ring': 8}; by side {'temporal': 33, 'superior': 14, 'inferior': 13, 'nasal': 2}

### 3.2 The tables (mean (least to most) over the eyes; the full set, with deficits per mm2 and every view of every table, is `work/tables_holes.md`)

Eyes (8): [6701, 6702, 6801, 6803, 7113, 7114, 7115, 7116]; fresh (grown for this stage): [7113, 7114, 7115, 7116]; judging eyes of earlier stages: [6701, 6702, 6801, 6803].

**What each view holds** (share of a bed's length in the 6 mm field, order A; mean (least to most) over the eyes):

| bed | slab10 (to 10 um above the IPL/INL boundary) | slab (to the boundary) | slab15 (to 15 um below) | mm in the field: D | A | F |
|---|---|---|---|---|---|---|
| bed 0 | 1.000 (1.000 to 1.000) | 1.000 (1.000 to 1.000) | 1.000 (1.000 to 1.000) | 362.5 (287.8 to 480.3) | 383.2 (312.0 to 510.5) | 393.0 (319.6 to 516.5) |
| bed 1 | 0.981 (0.965 to 0.993) | 0.986 (0.972 to 0.996) | 0.994 (0.985 to 1.000) | 859.4 (726.1 to 974.2) | 848.1 (718.9 to 966.0) | 860.6 (727.4 to 977.6) |
| bed 2 | 0.051 (0.033 to 0.073) | 0.465 (0.460 to 0.474) | 0.998 (0.994 to 1.000) | 859.6 (775.6 to 969.6) | 859.6 (775.6 to 969.6) | 859.6 (775.6 to 969.6) |
| bed 3 | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) | 867.5 (789.7 to 924.2) | 867.5 (789.7 to 924.2) | 867.5 (789.7 to 924.2) |
| between beds | 0.516 (0.473 to 0.584) | 0.559 (0.520 to 0.623) | 0.712 (0.677 to 0.746) | 84.0 (78.4 to 93.3) | 153.0 (141.2 to 167.1) | 155.0 (144.3 to 168.1) |

**The largest circle that holds no vessel of the view** (um across; centre in the 6 x 6 mm field; the zone and the nerve head barred, the sleeves not):

| view | D delivered | A after | F first | where the largest lies (A) |
|---|---|---|---|---|
| bed1 | 225.7 (200.0 to 275.5) | 269.9 (208.0 to 310.7) | 224.3 (208.0 to 256.5) | {'outer ring nasal': 4, 'outer ring inferior': 1, 'outer ring superior': 1, 'corner inferior': 1, 'outer ring temporal': 1} |
| slab10 | 210.1 (184.7 to 233.0) | 254.9 (208.0 to 298.9) | 212.7 (184.0 to 256.5) | {'outer ring superior': 3, 'outer ring nasal': 2, 'outer ring inferior': 1, 'outer ring temporal': 2} |
| slab | 150.3 (131.2 to 173.1) | 154.8 (143.1 to 173.1) | 149.9 (143.1 to 173.1) | {'outer ring nasal': 2, 'outer ring inferior': 2, 'outer ring superior': 1, 'corner temporal': 1, 'inner ring temporal': 1, 'outer ring temporal': 1} |
| slab15 | 123.6 (108.8 to 136.9) | 123.6 (108.8 to 136.9) | 123.6 (108.8 to 136.9) | {'outer ring temporal': 3, 'corner temporal': 1, 'corner inferior': 1, 'centre temporal': 2, 'inner ring temporal': 1} |
| all | 103.5 (80.0 to 131.2) | 106.1 (85.0 to 131.2) | 105.4 (85.0 to 131.2) | {'centre nasal': 2, 'outer ring temporal': 2, 'outer ring superior': 1, 'centre temporal': 2, 'centre superior': 1} |

**A large circle that only one state has** (of the three largest circles of a state per eye, those at whose centre the other state holds a circle less than half as wide):

| what | circles | in eyes | of circles | eyes whose LARGEST circle is such | um across | where | examples (eye, um, x, y, where, um in the other state) |
|---|---|---|---|---|---|---|---|
| bed1: of the three largest circles of A per eye, those where F has less than half | 19 | 8 | 24 | 7 | 264.7 (194.6 to 310.7) | {'outer ring nasal': 7, 'outer ring superior': 6, 'outer ring inferior': 4, 'corner inferior': 2} | [[6803, 310.7, 1.378, 1.946, 'outer ring superior', 28.8], [6701, 305.5, 1.63, 0.142, 'outer ring nasal', 32.0], [6801, 297.0, 0.558, -2.178, 'outer ring inferior', 8.0]] |
| bed1: of the three largest circles of F per eye, those where A has less than half | 0 | 0 | 24 | 0 | - | {} | [] |
| bed1: of the three largest circles of A per eye, those where D has less than half | 18 | 8 | 24 | 6 | 264.1 (194.6 to 310.7) | {'outer ring nasal': 6, 'outer ring superior': 6, 'outer ring inferior': 4, 'corner inferior': 2} | [[6803, 310.7, 1.378, 1.946, 'outer ring superior', 28.8], [6701, 305.5, 1.63, 0.142, 'outer ring nasal', 32.0], [6801, 297.0, 0.558, -2.178, 'outer ring inferior', 8.0]] |
| bed1: of the three largest circles of D per eye, those where A has less than half | 0 | 0 | 24 | 0 | - | {} | [] |
| slab: of the three largest circles of A per eye, those where F has less than half | 6 | 4 | 24 | 2 | 149.8 (143.1 to 167.0) | {'outer ring nasal': 1, 'outer ring superior': 4, 'outer ring temporal': 1} | [[6803, 167.0, 1.746, 2.07, 'outer ring superior', 8.0], [6701, 150.9, 2.666, -0.19, 'outer ring nasal', 50.6], [6701, 147.1, -0.982, 2.054, 'outer ring superior', 0.0]] |
| slab: of the three largest circles of F per eye, those where A has less than half | 0 | 0 | 24 | 0 | - | {} | [] |
| slab: of the three largest circles of A per eye, those where D has less than half | 8 | 5 | 24 | 4 | 149.5 (130.2 to 168.8) | {'outer ring nasal': 2, 'outer ring superior': 3, 'outer ring inferior': 2, 'corner inferior': 1} | [[6702, 168.8, 2.43, -1.614, 'outer ring nasal', 17.9], [6803, 167.0, 1.746, 2.07, 'outer ring superior', 8.0], [6701, 150.9, 2.666, -0.19, 'outer ring nasal', 50.6]] |
| slab: of the three largest circles of D per eye, those where A has less than half | 1 | 1 | 24 | 1 | 173.1 (173.1 to 173.1) | {'outer ring temporal': 1} | [[7113, 173.1, -1.914, 1.614, 'outer ring temporal', 16.0]] |
| all: of the three largest circles of A per eye, those where F has less than half | 1 | 1 | 24 | 1 | 102.4 (102.4 to 102.4) | {'outer ring superior': 1} | [[6803, 102.4, 1.474, 1.962, 'outer ring superior', 8.0]] |
| all: of the three largest circles of F per eye, those where A has less than half | 0 | 0 | 24 | 0 | - | {} | [] |
| all: of the three largest circles of A per eye, those where D has less than half | 5 | 3 | 24 | 1 | 95.5 (89.4 to 102.4) | {'corner inferior': 1, 'outer ring superior': 2, 'corner superior': 1, 'inner ring superior': 1} | [[6803, 102.4, 1.474, 1.962, 'outer ring superior', 0.0], [7113, 100.2, 0.03, 1.306, 'inner ring superior', 17.9], [6803, 96.3, 0.558, 1.426, 'outer ring superior', 22.6]] |
| all: of the three largest circles of D per eye, those where A has less than half | 1 | 1 | 24 | 1 | 86.2 (86.2 to 86.2) | {'corner superior': 1} | [[6801, 86.2, 2.958, 2.966, 'corner superior', 8.0]] |

**Deficits by the rule of 30 um: the share of the tissue beyond 30 um of every centre line, %** (ON THE GRAPH; published: pictures of a device's superficial slab, Jeremic 2025, group 0; Chen 2021: 8.1 +- 1.9 % on 6 x 6 mm):

| region | published (picture) | bed1: D | A | F | slab10: D | A | F | slab: D | A | F | slab15: D | A | F |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| whole image (6 x 6 mm) | 9.85 | 11.73 (8.82 to 15.35) | 12.76 (9.51 to 16.11) | 11.66 (8.80 to 15.32) | 6.93 (5.41 to 9.73) | 7.75 (5.78 to 10.11) | 6.79 (5.19 to 9.41) | 3.09 (2.20 to 4.71) | 3.36 (2.31 to 4.80) | 3.03 (2.17 to 4.47) | 1.22 (0.84 to 2.17) | 1.29 (0.88 to 2.21) | 1.21 (0.85 to 2.10) |
| centre (1 mm circle) | 38.05 | 30.26 (14.74 to 50.65) | 30.26 (14.74 to 50.65) | 30.26 (14.74 to 50.65) | 49.30 (27.78 to 74.70) | 49.30 (27.78 to 74.70) | 49.30 (27.78 to 74.70) | 42.13 (21.55 to 66.86) | 42.13 (21.55 to 66.86) | 42.13 (21.55 to 66.86) | 26.19 (8.97 to 46.85) | 26.19 (8.97 to 46.85) | 26.19 (8.97 to 46.85) |
| ring 0.5 to 1.5 mm | 3.8 +- 1.1 (Chen, AngioVue 3 mm) | 7.29 (4.18 to 12.09) | 7.61 (4.18 to 12.36) | 7.21 (4.18 to 12.23) | 3.47 (1.27 to 6.25) | 3.43 (1.17 to 6.28) | 3.26 (1.19 to 6.21) | 1.48 (0.41 to 2.85) | 1.49 (0.35 to 2.85) | 1.38 (0.36 to 2.79) | 0.39 (0.05 to 1.10) | 0.41 (0.05 to 1.09) | 0.39 (0.05 to 1.09) |
| inner ring inferior | 4.41 | 8.10 (5.65 to 11.21) | 8.40 (5.65 to 11.56) | 7.92 (4.81 to 11.21) | 3.62 (1.61 to 6.28) | 3.56 (1.81 to 6.17) | 3.34 (1.67 to 5.78) | 1.46 (0.58 to 2.73) | 1.45 (0.66 to 2.43) | 1.32 (0.61 to 2.59) | 0.27 (0.03 to 0.48) | 0.32 (0.06 to 0.95) | 0.31 (0.06 to 0.87) |
| inner ring superior | 4.80 | 6.84 (2.61 to 14.11) | 7.69 (2.61 to 15.14) | 6.92 (2.61 to 14.73) | 3.20 (0.90 to 6.73) | 3.53 (0.82 to 8.13) | 3.17 (0.82 to 7.98) | 1.34 (0.30 to 2.99) | 1.55 (0.30 to 3.96) | 1.33 (0.30 to 3.82) | 0.33 (0.04 to 1.01) | 0.44 (0.07 to 1.29) | 0.39 (0.07 to 1.29) |
| inner ring nasal | 7.08 | 6.15 (2.23 to 12.39) | 6.26 (2.23 to 12.39) | 6.05 (2.23 to 11.74) | 2.60 (0.79 to 5.18) | 2.34 (0.68 to 4.82) | 2.23 (0.68 to 4.37) | 1.17 (0.26 to 2.65) | 1.09 (0.18 to 2.91) | 1.03 (0.18 to 2.64) | 0.32 (0.03 to 1.08) | 0.27 (0.02 to 0.80) | 0.26 (0.02 to 0.80) |
| inner ring temporal | 10.67 | 8.19 (3.41 to 17.56) | 8.19 (3.41 to 17.56) | 8.06 (3.41 to 17.56) | 4.50 (1.10 to 10.99) | 4.34 (0.81 to 10.76) | 4.32 (0.81 to 10.76) | 1.96 (0.46 to 4.47) | 1.87 (0.27 to 4.32) | 1.87 (0.27 to 4.32) | 0.64 (0.07 to 1.93) | 0.62 (0.05 to 1.87) | 0.62 (0.05 to 1.87) |
| outer ring inferior | 3.83 | 11.17 (5.14 to 17.70) | 12.70 (6.39 to 18.07) | 11.23 (5.28 to 17.73) | 4.50 (1.26 to 8.89) | 5.78 (2.88 to 8.51) | 4.66 (1.79 to 8.45) | 1.57 (0.26 to 3.18) | 1.98 (0.82 to 3.17) | 1.64 (0.51 to 3.15) | 0.40 (0.04 to 0.96) | 0.49 (0.15 to 0.77) | 0.41 (0.08 to 0.75) |
| outer ring superior | 4.62 | 10.55 (3.89 to 16.53) | 12.71 (4.09 to 20.38) | 10.62 (4.08 to 16.43) | 4.11 (1.50 to 7.66) | 6.62 (1.43 to 12.47) | 4.39 (1.42 to 7.87) | 1.29 (0.27 to 2.56) | 2.16 (0.46 to 4.17) | 1.36 (0.41 to 2.52) | 0.34 (0.05 to 0.55) | 0.54 (0.08 to 1.05) | 0.37 (0.07 to 0.71) |
| outer ring nasal | 0.68 | 10.55 (6.36 to 18.11) | 12.45 (8.59 to 19.81) | 10.27 (6.38 to 17.34) | 2.65 (1.33 to 4.92) | 4.29 (2.74 to 8.45) | 2.40 (1.17 to 5.25) | 0.92 (0.45 to 1.74) | 1.40 (0.78 to 2.78) | 0.86 (0.29 to 1.89) | 0.21 (0.07 to 0.43) | 0.33 (0.11 to 0.71) | 0.19 (0.05 to 0.36) |
| outer ring temporal | 18.58 | 13.50 (9.12 to 18.43) | 13.74 (9.12 to 18.43) | 13.31 (8.75 to 18.43) | 11.75 (8.68 to 15.98) | 11.41 (8.04 to 15.66) | 11.03 (7.78 to 15.67) | 3.92 (2.44 to 5.27) | 3.76 (2.12 to 5.15) | 3.66 (2.08 to 5.15) | 1.15 (0.65 to 1.84) | 1.10 (0.68 to 1.73) | 1.08 (0.63 to 1.73) |

**Deficits by the rule of 30 um: the mean of the ten largest deficits, um2** (ON THE GRAPH; published: pictures of a device's superficial slab, Jeremic 2025, group 0; Chen 2021: 8.1 +- 1.9 % on 6 x 6 mm):

| region | published (picture) | bed1: D | A | F | slab10: D | A | F | slab: D | A | F | slab15: D | A | F |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| whole image (6 x 6 mm) | 54,827 | 67227 (55117 to 88536) | 83487 (67979 to 99322) | 68072 (57326 to 88734) | 72880 (56582 to 97502) | 85821 (65517 to 105547) | 74059 (57149 to 98918) | 43506 (30514 to 63042) | 45628 (31931 to 64544) | 43841 (29747 to 62499) | 23585 (11203 to 40131) | 23760 (11299 to 40416) | 23624 (11299 to 40382) |
| centre (1 mm circle) | 24,617 | 23140 (10808 to 39168) | 23140 (10808 to 39168) | 23140 (10808 to 39168) | 39261 (21384 to 64530) | 39261 (21384 to 64530) | 39261 (21384 to 64530) | 41563 (16706 to 85888) | 41563 (16706 to 85888) | 41563 (16706 to 85888) | 20445 (6952 to 36315) | 20445 (6952 to 36315) | 20445 (6952 to 36315) |
| ring 0.5 to 1.5 mm |  | 18257 (10490 to 29752) | 19830 (10490 to 29752) | 18179 (10394 to 29245) | 9118 (4285 to 16056) | 9944 (3952 to 18410) | 9544 (4072 to 18410) | 3775 (1510 to 6394) | 4243 (1210 to 7379) | 3969 (1282 to 7376) | 1201 (256 to 3051) | 1380 (242 to 3210) | 1328 (242 to 3210) |
| inner ring inferior | 4,507 | 9000 (6034 to 13435) | 9490 (6034 to 13490) | 8767 (5530 to 13435) | 3880 (1867 to 7402) | 4006 (1954 to 6765) | 3774 (1910 to 6957) | 1648 (698 to 2989) | 1726 (830 to 2813) | 1573 (738 to 3003) | 362 (93 to 632) | 450 (104 to 1389) | 425 (106 to 1269) |
| inner ring superior | 4,995 | 7187 (2669 to 14360) | 8438 (2669 to 16214) | 7438 (2669 to 16002) | 3370 (1310 to 6056) | 4095 (1205 to 8898) | 3707 (1205 to 8898) | 1499 (451 to 3018) | 1889 (445 to 4638) | 1618 (445 to 4523) | 397 (87 to 1034) | 570 (122 to 1515) | 502 (122 to 1515) |
| inner ring nasal | 7,410 | 6419 (2013 to 12648) | 6579 (2013 to 12648) | 6243 (2013 to 11248) | 2757 (922 to 4925) | 2646 (870 to 4904) | 2523 (870 to 4350) | 1320 (378 to 2942) | 1293 (248 to 3421) | 1246 (248 to 3190) | 390 (53 to 1274) | 354 (85 to 984) | 336 (64 to 984) |
| inner ring temporal | 9,948 | 9382 (3736 to 20208) | 9382 (3736 to 20208) | 9193 (3736 to 20208) | 5303 (1285 to 13438) | 5148 (851 to 13410) | 5127 (851 to 13410) | 2204 (637 to 4907) | 2118 (342 to 4907) | 2114 (342 to 4907) | 807 (101 to 2338) | 791 (67 to 2312) | 789 (67 to 2312) |
| outer ring inferior | 8,524 | 23889 (11477 to 32685) | 30834 (17822 to 40760) | 24660 (12454 to 34050) | 10514 (3426 to 18162) | 18089 (10925 to 24515) | 13487 (6160 to 21443) | 3842 (726 to 5653) | 5456 (3144 to 7224) | 4482 (1973 to 6488) | 1149 (182 to 2021) | 1389 (613 to 2139) | 1216 (341 to 1818) |
| outer ring superior | 9,904 | 22618 (7757 to 37661) | 33128 (8696 to 58230) | 23126 (8696 to 36648) | 10357 (4309 to 19686) | 23033 (3894 to 43682) | 13162 (3882 to 24440) | 3173 (930 to 5416) | 6503 (1541 to 12291) | 3843 (1410 to 6805) | 1063 (200 to 1496) | 1568 (307 to 2760) | 1177 (259 to 2114) |
| outer ring nasal | 2,248 | 22944 (12896 to 43691) | 31990 (25698 to 51541) | 21602 (12989 to 37037) | 6913 (3682 to 11333) | 16045 (10214 to 28318) | 7514 (3693 to 13877) | 2704 (1459 to 3851) | 4757 (2683 to 8757) | 2931 (1067 to 5611) | 707 (259 to 1134) | 1080 (459 to 2394) | 685 (235 to 1093) |
| outer ring temporal | 28,235 | 28935 (20682 to 39763) | 30530 (20682 to 39763) | 28300 (18389 to 39763) | 25600 (19216 to 33906) | 26422 (17630 to 36202) | 24690 (16438 to 36202) | 7442 (5827 to 9322) | 7169 (4589 to 8965) | 6921 (4589 to 8965) | 2604 (1776 to 3869) | 2514 (1723 to 3776) | 2486 (1723 to 3776) |

**Deficits above 28,000 um2 outside the centre circle** (28,235 um2 is the published mean of the ten largest of the outer temporal ring; per eye, mean (least to most); where they lie, all eyes together):

| view | D | A | F | where (A) | where (F) | the largest, um2 (D / A / F) |
|---|---|---|---|---|---|---|
| bed1 | 22.6 (12.0 to 33.0) | 28.4 (18.0 to 40.0) | 22.2 (12.0 to 34.0) | {'outer ring superior': 35, 'inner ring inferior': 4, 'corner temporal': 11, 'outer ring nasal': 36, 'outer ring temporal': 33, 'outer ring inferior': 38, 'corner nasal': 17, 'corner superior': 28, 'corner inferior': 16, 'inner ring temporal': 2, 'inner ring superior': 7} | {'inner ring inferior': 3, 'corner temporal': 11, 'outer ring superior': 25, 'outer ring temporal': 30, 'outer ring inferior': 26, 'corner superior': 26, 'corner nasal': 16, 'outer ring nasal': 21, 'corner inferior': 13, 'inner ring temporal': 2, 'inner ring superior': 5} | 158736 / 186816 / 178992 |
| slab10 | 7.6 (3.0 to 14.0) | 12.2 (6.0 to 20.0) | 8.4 (2.0 to 14.0) | {'outer ring superior': 22, 'corner temporal': 10, 'outer ring temporal': 25, 'outer ring inferior': 12, 'outer ring nasal': 13, 'corner inferior': 5, 'inner ring temporal': 2, 'inner ring inferior': 1, 'corner superior': 8} | {'corner temporal': 10, 'outer ring superior': 11, 'outer ring temporal': 22, 'outer ring inferior': 7, 'corner inferior': 5, 'inner ring temporal': 2, 'inner ring inferior': 1, 'corner superior': 7, 'outer ring nasal': 2} | 158704 / 178736 / 178736 |
| slab | 0.0 (0.0 to 0.0) | 0.4 (0.0 to 2.0) | 0.0 (0.0 to 0.0) | {'outer ring nasal': 1, 'outer ring superior': 2} | {} | 0 / 37600 / 0 |
| slab15 | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | 0.0 (0.0 to 0.0) | {} | {} | 0 / 0 / 0 |

**Closed spaces between vessels within 1 mm of the fovea, the space of the zone left out** (Terada 2022, PLEX Elite 3 x 3 mm, superficial slab, picture: 542 spaces (473 to 623), mean area 1,790 um2 (1,280 to 2,160), smallest diameter 34 um; the largest of one eye 0.017 mm2; above 0.03 mm2: none in at least half of the eyes, 3 or 4 in about a quarter):

| view | mask | state | spaces | mean area, um2 | mean minor axis, um | the largest, mm2 | above 0.03 mm2 per eye | eyes with one or more / with three or more | in the whole 6 mm field: above 0.03 mm2 per eye; above 0.05 | where the spaces above 0.03 mm2 lie |
|---|---|---|---|---|---|---|---|---|---|---|
| bed1 | drawn mask (lumen + 15 um) | D | 692 (461 to 918) | 1738 (1019 to 2767) | 23.6 (18.3 to 29.2) | 0.0558 (0.0295 to 0.1026) | 3.50 (0.00 to 10.00) | 7 / 5 of 8 | 68.4 (45.0 to 84.0); 27.1 (16.0 to 42.0) | {'inner ring inferior': 10, 'outer ring superior': 54, 'corner temporal': 19, 'outer ring nasal': 52, 'inner ring temporal': 9, 'corner nasal': 23, 'outer ring temporal': 49, 'outer ring inferior': 52, 'corner inferior': 17, 'corner superior': 23, 'inner ring superior': 7, 'centre superior': 2, 'centre nasal': 2, 'centre temporal': 1} |
| bed1 | drawn mask (lumen + 15 um) | A | 692 (461 to 918) | 1738 (1019 to 2767) | 23.6 (18.3 to 29.2) | 0.0558 (0.0295 to 0.1026) | 3.50 (0.00 to 10.00) | 7 / 5 of 8 | 71.0 (49.0 to 84.0); 29.4 (17.0 to 43.0) | {'outer ring superior': 57, 'inner ring inferior': 9, 'corner temporal': 17, 'outer ring nasal': 54, 'outer ring inferior': 54, 'inner ring temporal': 8, 'corner nasal': 23, 'outer ring temporal': 44, 'corner inferior': 18, 'corner superior': 24, 'inner ring superior': 8, 'centre superior': 2, 'centre temporal': 1, 'inner ring nasal': 1} |
| bed1 | drawn mask (lumen + 15 um) | F | 692 (461 to 918) | 1735 (1019 to 2767) | 23.6 (18.3 to 29.2) | 0.0558 (0.0295 to 0.1026) | 3.38 (0.00 to 10.00) | 7 / 5 of 8 | 68.0 (47.0 to 84.0); 27.2 (16.0 to 42.0) | {'inner ring inferior': 9, 'outer ring superior': 57, 'corner temporal': 18, 'inner ring temporal': 9, 'outer ring nasal': 52, 'outer ring inferior': 51, 'corner nasal': 23, 'outer ring temporal': 48, 'corner inferior': 18, 'corner superior': 23, 'inner ring superior': 7, 'centre superior': 2, 'centre nasal': 2, 'centre temporal': 1} |
| bed1 | graph | D | 625 (431 to 831) | 3615 (2592 to 4736) | 39.4 (33.8 to 44.5) | 0.0752 (0.0442 to 0.1133) | 6.62 (1.00 to 12.00) | 8 / 6 of 8 | 104.8 (89.0 to 122.0); 51.2 (35.0 to 67.0) | {'outer ring superior': 53, 'inner ring inferior': 8, 'outer ring nasal': 60, 'corner temporal': 14, 'inner ring temporal': 8, 'corner nasal': 22, 'corner inferior': 14, 'outer ring temporal': 48, 'outer ring inferior': 49, 'corner superior': 27, 'inner ring superior': 9, 'inner ring nasal': 3, 'centre superior': 3, 'centre nasal': 1, 'centre temporal': 1} |
| bed1 | graph | A | 625 (431 to 831) | 3615 (2592 to 4736) | 39.4 (33.8 to 44.5) | 0.0752 (0.0442 to 0.1133) | 6.62 (1.00 to 12.00) | 8 / 6 of 8 | 105.0 (89.0 to 123.0); 52.6 (34.0 to 67.0) | {'outer ring superior': 52, 'inner ring inferior': 8, 'outer ring nasal': 61, 'corner temporal': 14, 'inner ring temporal': 8, 'outer ring inferior': 49, 'corner nasal': 21, 'corner inferior': 14, 'outer ring temporal': 48, 'corner superior': 27, 'inner ring superior': 10, 'inner ring nasal': 3, 'centre superior': 3, 'centre nasal': 1, 'centre temporal': 1} |
| bed1 | graph | F | 625 (431 to 831) | 3612 (2592 to 4736) | 39.4 (33.8 to 44.5) | 0.0752 (0.0442 to 0.1133) | 6.62 (1.00 to 12.00) | 8 / 6 of 8 | 104.6 (90.0 to 122.0); 51.1 (34.0 to 67.0) | {'outer ring superior': 53, 'inner ring inferior': 8, 'corner temporal': 13, 'outer ring nasal': 63, 'inner ring temporal': 8, 'outer ring inferior': 48, 'corner nasal': 22, 'corner inferior': 14, 'outer ring temporal': 48, 'corner superior': 27, 'inner ring superior': 8, 'inner ring nasal': 3, 'centre superior': 3, 'centre nasal': 1, 'centre temporal': 1} |
| slab | drawn mask (lumen + 15 um) | D | 899 (638 to 1068) | 839 (549 to 1314) | 18.0 (14.8 to 22.0) | 0.0251 (0.0129 to 0.0496) | 0.25 (0.00 to 1.00) | 2 / 0 of 8 | 7.4 (5.0 to 13.0); 1.1 (0.0 to 3.0) | {'corner temporal': 14, 'outer ring superior': 3, 'outer ring temporal': 17, 'corner inferior': 6, 'corner superior': 5, 'inner ring temporal': 3, 'outer ring nasal': 2, 'inner ring inferior': 1, 'outer ring inferior': 6, 'inner ring superior': 2} |
| slab | drawn mask (lumen + 15 um) | A | 900 (640 to 1057) | 829 (552 to 1301) | 17.9 (14.8 to 21.8) | 0.0251 (0.0129 to 0.0496) | 0.25 (0.00 to 1.00) | 2 / 0 of 8 | 11.8 (6.0 to 18.0); 2.6 (0.0 to 6.0) | {'outer ring superior': 16, 'corner temporal': 14, 'outer ring inferior': 12, 'outer ring nasal': 11, 'outer ring temporal': 20, 'corner inferior': 5, 'corner superior': 8, 'inner ring temporal': 3, 'inner ring inferior': 1, 'inner ring superior': 3, 'inner ring nasal': 1} |
| slab | drawn mask (lumen + 15 um) | F | 901 (640 to 1056) | 828 (554 to 1301) | 17.9 (14.8 to 21.8) | 0.0251 (0.0129 to 0.0496) | 0.25 (0.00 to 1.00) | 2 / 0 of 8 | 7.8 (4.0 to 13.0); 1.4 (0.0 to 3.0) | {'corner temporal': 14, 'outer ring superior': 4, 'outer ring inferior': 7, 'outer ring temporal': 16, 'corner inferior': 5, 'corner superior': 7, 'inner ring temporal': 3, 'inner ring inferior': 1, 'inner ring superior': 3, 'inner ring nasal': 1, 'outer ring nasal': 1} |
| slab | graph | D | 1193 (818 to 1655) | 1628 (1135 to 2166) | 25.0 (21.2 to 28.2) | 0.0538 (0.0362 to 0.1022) | 3.00 (1.00 to 5.00) | 8 / 4 of 8 | 29.6 (22.0 to 41.0); 7.5 (3.0 to 14.0) | {'corner temporal': 38, 'outer ring temporal': 88, 'outer ring superior': 13, 'inner ring superior': 12, 'outer ring inferior': 12, 'inner ring inferior': 13, 'outer ring nasal': 6, 'corner inferior': 16, 'inner ring nasal': 5, 'corner superior': 15, 'inner ring temporal': 13, 'corner nasal': 4, 'centre temporal': 1} |
| slab | graph | A | 1220 (821 to 1720) | 1592 (1083 to 2139) | 24.7 (20.6 to 28.0) | 0.0505 (0.0351 to 0.1022) | 2.88 (1.00 to 5.00) | 8 / 4 of 8 | 37.2 (27.0 to 53.0); 11.2 (6.0 to 16.0) | {'outer ring superior': 38, 'corner temporal': 35, 'outer ring inferior': 29, 'outer ring temporal': 71, 'outer ring nasal': 25, 'corner inferior': 17, 'corner superior': 19, 'corner nasal': 5, 'inner ring temporal': 12, 'inner ring nasal': 3, 'inner ring inferior': 13, 'inner ring superior': 10, 'centre temporal': 1} |
| slab | graph | F | 1221 (821 to 1718) | 1589 (1085 to 2139) | 24.7 (20.6 to 28.0) | 0.0505 (0.0351 to 0.1022) | 2.88 (1.00 to 5.00) | 8 / 4 of 8 | 30.5 (22.0 to 46.0); 7.2 (1.0 to 11.0) | {'corner temporal': 36, 'outer ring inferior': 19, 'outer ring superior': 27, 'outer ring temporal': 74, 'corner inferior': 16, 'corner superior': 18, 'outer ring nasal': 8, 'corner nasal': 3, 'inner ring temporal': 12, 'inner ring inferior': 12, 'inner ring nasal': 2, 'inner ring superior': 10, 'centre temporal': 1} |

**The ten and the twenty largest spaces within 0.75 mm of the fovea, mm2** (Schottenhamml 2016, one projection through all beds, 5 normal eyes: 0.027 (SD 0.007) and 0.019 (SD 0.005)):

| view | mask | D: ten; twenty | A | F |
|---|---|---|---|---|
| all | drawn mask | 0.0066 (0.0042 to 0.0096); 0.0046 (0.0031 to 0.0065) | 0.0066 (0.0042 to 0.0096); 0.0046 (0.0031 to 0.0065) | 0.0066 (0.0042 to 0.0096); 0.0046 (0.0031 to 0.0065) |
| all | graph | 0.0114 (0.0078 to 0.0159); 0.0083 (0.0063 to 0.0110) | 0.0114 (0.0078 to 0.0159); 0.0083 (0.0063 to 0.0110) | 0.0114 (0.0078 to 0.0159); 0.0083 (0.0063 to 0.0110) |
| slab15 | drawn mask | 0.0077 (0.0048 to 0.0117); 0.0058 (0.0039 to 0.0085) | 0.0077 (0.0048 to 0.0117); 0.0058 (0.0038 to 0.0085) | 0.0077 (0.0048 to 0.0117); 0.0058 (0.0038 to 0.0085) |
| slab15 | graph | 0.0131 (0.0090 to 0.0191); 0.0102 (0.0076 to 0.0143) | 0.0131 (0.0090 to 0.0191); 0.0102 (0.0074 to 0.0143) | 0.0131 (0.0090 to 0.0191); 0.0102 (0.0074 to 0.0143) |
| slab | drawn mask | 0.0092 (0.0060 to 0.0120); 0.0069 (0.0049 to 0.0087) | 0.0094 (0.0060 to 0.0124); 0.0070 (0.0049 to 0.0088) | 0.0094 (0.0060 to 0.0124); 0.0070 (0.0049 to 0.0088) |
| slab | graph | 0.0191 (0.0125 to 0.0235); 0.0143 (0.0107 to 0.0169) | 0.0193 (0.0125 to 0.0235); 0.0145 (0.0107 to 0.0169) | 0.0193 (0.0125 to 0.0235); 0.0145 (0.0107 to 0.0169) |
| bed1 | drawn mask | 0.0218 (0.0143 to 0.0280); 0.0151 (0.0103 to 0.0196) | 0.0218 (0.0143 to 0.0280); 0.0151 (0.0103 to 0.0196) | 0.0218 (0.0143 to 0.0280); 0.0151 (0.0103 to 0.0196) |
| bed1 | graph | 0.0321 (0.0219 to 0.0408); 0.0230 (0.0166 to 0.0278) | 0.0321 (0.0219 to 0.0408); 0.0230 (0.0166 to 0.0278) | 0.0321 (0.0219 to 0.0408); 0.0230 (0.0166 to 0.0278) |

**Mean area (um2) and mean width (minor axis, um) of a space by the distance of its centre from the margin of the space of the zone** (Krawitz 2018, AngioVue 3 x 3 mm, ten frames averaged, slab to 15 um below the IPL: 5,879 / 56.0 at 100 um; 3,460 / 43; 2,630 / 38; 2,360 / 38; 2,070 / 36; from 600 um on about 1,830 to 1,950 / 35):

| view | mask | state | 0-100 um | 100-200 | 200-300 | 300-400 | 400-500 | 600-700 | 800-900 |
|---|---|---|---|---|---|---|---|---|---|
| slab15 | drawn mask | D | 1793 / 23.7 | 559 / 15.2 | 494 / 14.6 | 528 / 15.3 | 505 / 14.9 | 492 / 14.5 | 461 / 14.2 |
| slab15 | drawn mask | A | 1793 / 23.7 | 559 / 15.2 | 494 / 14.6 | 528 / 15.3 | 508 / 15.0 | 477 / 14.3 | 432 / 13.9 |
| slab15 | drawn mask | F | 1793 / 23.7 | 559 / 15.2 | 494 / 14.6 | 528 / 15.3 | 508 / 15.0 | 472 / 14.2 | 427 / 13.8 |
| slab15 | graph | D | 2655 / 30.4 | 1024 / 20.8 | 881 / 19.9 | 901 / 20.4 | 864 / 19.8 | 789 / 18.6 | 728 / 17.9 |
| slab15 | graph | A | 2655 / 30.4 | 1024 / 20.8 | 881 / 19.9 | 902 / 20.5 | 862 / 19.8 | 764 / 18.2 | 666 / 17.2 |
| slab15 | graph | F | 2655 / 30.4 | 1024 / 20.8 | 881 / 19.9 | 902 / 20.5 | 862 / 19.8 | 761 / 18.2 | 661 / 17.1 |
| slab | drawn mask | D | 883 / 18.0 | 902 / 18.3 | 920 / 19.1 | 868 / 18.7 | 819 / 17.6 | 724 / 16.8 | 662 / 16.2 |
| slab | drawn mask | A | 883 / 18.0 | 902 / 18.3 | 922 / 19.2 | 878 / 18.8 | 798 / 17.6 | 661 / 16.3 | 627 / 15.8 |
| slab | drawn mask | F | 883 / 18.0 | 902 / 18.3 | 922 / 19.2 | 878 / 18.8 | 798 / 17.6 | 668 / 16.3 | 615 / 15.8 |
| slab | graph | D | 1730 / 25.3 | 1921 / 27.1 | 1821 / 26.7 | 1639 / 25.2 | 1466 / 24.0 | 1266 / 22.4 | 1102 / 20.6 |
| slab | graph | A | 1730 / 25.3 | 1931 / 27.2 | 1801 / 26.6 | 1641 / 25.1 | 1413 / 23.8 | 1168 / 21.4 | 1000 / 19.9 |
| slab | graph | F | 1730 / 25.3 | 1931 / 27.2 | 1801 / 26.6 | 1641 / 25.1 | 1413 / 23.7 | 1157 / 21.4 | 975 / 19.8 |

**The rule of two standard deviations** (Krawitz: a space is nonperfused when its area AND its width are 2 SD or more above the mean of its ring of 100 um; by it the paper's 19 control eyes have a median of 2.09 % of the area within 300 um and 3.10 % within 1000 um). Here: the share of the area OF THE SPACES that lies in flagged spaces (the paper: of the area of the ring), median over the eyes, mean (least to most); the limits are taken from the pooled spaces of the eyes named:

| view | mask | state | limits of | within 300 um, % (median; mean (range)) | within 1000 um, % | flagged spaces within 1000 um per eye |
|---|---|---|---|---|---|---|
| slab | graph | D | its own eyes | 26.33; 25.00 (11.56 to 38.61) | 26.88; 27.61 (14.35 to 41.57) | 86.0 (48.0 to 136.0) |
| slab | graph | A | its own eyes | 25.46; 25.17 (11.56 to 39.61) | 26.19; 27.23 (14.15 to 39.31) | 85.5 (47.0 to 124.0) |
| slab | graph | F | its own eyes | 25.46; 25.17 (11.56 to 39.61) | 26.44; 27.32 (14.19 to 40.04) | 89.5 (47.0 to 132.0) |
| slab | drawn mask | D | its own eyes | 31.76; 28.55 (9.91 to 39.92) | 29.88; 29.57 (15.03 to 42.65) | 56.5 (23.0 to 93.0) |
| slab | drawn mask | A | its own eyes | 31.76; 28.54 (9.91 to 39.92) | 28.59; 28.81 (14.58 to 42.56) | 52.2 (23.0 to 88.0) |
| slab | drawn mask | F | its own eyes | 31.76; 28.54 (9.91 to 39.92) | 27.64; 28.72 (15.39 to 43.03) | 53.2 (25.0 to 90.0) |
| slab15 | graph | D | its own eyes | 22.05; 22.93 (6.68 to 41.09) | 24.52; 24.81 (9.73 to 38.98) | 139.5 (61.0 to 216.0) |
| slab15 | graph | A | its own eyes | 22.05; 22.93 (6.68 to 41.09) | 24.55; 24.87 (10.92 to 37.84) | 144.1 (74.0 to 211.0) |
| slab15 | graph | F | its own eyes | 22.05; 22.93 (6.68 to 41.09) | 24.26; 24.93 (11.06 to 37.87) | 145.2 (75.0 to 212.0) |
| slab15 | drawn mask | D | its own eyes | 30.45; 28.17 (5.54 to 52.06) | 26.74; 28.43 (10.10 to 47.23) | 69.6 (22.0 to 132.0) |
| slab15 | drawn mask | A | its own eyes | 30.45; 28.17 (5.54 to 52.06) | 27.36; 28.10 (8.79 to 47.34) | 67.9 (18.0 to 133.0) |
| slab15 | drawn mask | F | its own eyes | 30.45; 28.17 (5.54 to 52.06) | 27.34; 28.03 (8.78 to 47.52) | 68.0 (18.0 to 134.0) |

### 3.3 Which published rule would call a hole nonperfusion, how many such holes a field has, and where they lie

- **Terada 2022** is the one paper with a rule for a single hole: a closed space above 0.03 mm2 in a superficial slab "may
  correspond" to nonperfusion; in its region (the central circle of 2 mm, the avascular zone left out) at least half of its
  control eyes have none and about a quarter have 3 or 4. LIKE WITH LIKE (the slab, the drawn mask, within 1 mm of the
  fovea): the simulated eyes have the number in the column "within 1 mm" of 3.1 under EVERY order, the same number in D,
  A and F, because no order changes anything within 1 mm of the fovea. By this rule in its own region the orders do not
  differ and the eyes are inside what the paper's healthy eyes show.
  OUTSIDE the paper's region (no published number): in the whole 6 mm field the slab mask holds the spaces above
  0.03 mm2 of the column "in the field" of 3.1: order A has about four more per field than the pattern as delivered and
  than order first (94 in eight eyes against 59 and 62), and nearly all of the surplus lies in the outer ring, 1.5 to 3 mm
  from the fovea (59 against 28 and 28), superior, nasal and inferior (superior 27 against 10 and 14, nasal 12 against 2
  and 2, inferior 18 against 13 and 13; temporal 37 against 34 and 33). Within 1.5 mm of the fovea order A has what order
  first has (8 in eight eyes; the delivered pattern 6). The spaces that every state has lie temporal and in the corners,
  where the bed of the nerve fibre layer is thin or absent.
  In the superficial bed ALONE (which no device shows) every state has 45 to 84 such spaces per field: the bed alone is an
  open net beside every drawn vessel. That is the pattern's, not an order's.
- **Krawitz 2018**: a space is nonperfused when its area and its width are 2 SD or more above the control mean of its ring
  about the avascular zone. The paper prints no SD, so its limits cannot be applied; applied with the simulated eyes' own
  limits (the last table of 3.2) the rule flags the same share under D, A and F to within two points: within 1 mm of the
  margin of the zone the orders do not differ. The share itself (medians of 22 to 34 % of the area of the spaces against the paper's
  2.1 and 3.1 % of the ring) is not a like-with-like number: I do not know how the paper took its SD, a skewed
  distribution of spaces gives 14 to 21 % by this arithmetic whatever the eye, and the denominator is another. I pass it on
  as unexplained, not as a fault of the pattern.
- **Jeremic 2025 and Chen 2021** have no rule for a hole; they count tissue beyond 30 um of a centre line. On the GRAPH
  of the slab the simulated eyes have LESS of it than the papers' pictures in the whole field and in every region but one,
  under every order (the two deficit tables of 3.2): in the whole field a third of the published share (3.1, 3.4 and 3.0 %
  under D, A and F against 9.85 %) and four fifths of the published size of the ten largest. The one region that is over
  is the nasal outer ring (published 0.68 % and 2,248 um2 for the mean of the ten largest): the pattern as delivered and
  order first are 1.2 to 1.4 times the published numbers there (0.92 and 0.86 %; 2,704 and 2,931 um2), order A twice
  (1.40 %; 4,757 um2). In the superior and the inferior outer ring order A is one and a half to twice the other two and
  still at half of the published numbers (superior: 2.16 % and 6,503 um2 against 4.62 % and 9,904 um2).
  The yardstick the coordinator named (a deficit above 28,000 um2, the published mean of the ten largest of the temporal
  outer ring): in the slab NO eye has one under D or F; under A two eyes of eight have three (eye 6803: 37,600 and
  33,648 um2, outer ring superior, the strip of the drawing in 3.4; eye 6702: 29,712 um2, outer ring nasal, not looked at). In the
  superficial bed alone every state has 12 to 40 per field.
- **Schottenhamml 2016** (the ten and twenty largest spaces within 0.75 mm, all beds): the same under every order, and
  below the paper's (0.008 to 0.013 mm2 against 0.027).

**Read plainly.** In the view that a device has, and by the papers' own measures in the papers' own regions, the holes of
all three states are of the size and number of healthy eyes or smaller; none of the published rules separates the orders
within 1.5 mm of the fovea. What order A adds lies in the outer ring of a 6 mm field: in the superficial bed alone the
largest hole of 7 eyes of 8 is then one that only order A has (the largest circle is 270 um in the mean, 208 to 311, where
D has 226, 200 to 276, and F 224, 208 to 257), and in the slab about four more spaces per field are above Terada's cut
(11.8 against 7.4 and 7.8), with one eye in which a strip about the twigs of a drawn venule holds no capillary of either
inner bed and one in which a cell between arteries holds none (3.4). The coordinator's arithmetic holds in kind: the circle
of 311 um of eye 6803 goes with a deficit of 186,816 um2 in the superficial bed alone and of 37,600 um2 in the slab.

### 3.4 Three drawings looked at (I am an AI vision model; drawings of simulated networks made by `jb_holes.py`, a window of 1.2 mm about the largest circle of the superficial bed; `pictures/holes/`)

- **Eye 6803, about (1.38, 1.95) mm, outer ring superior** (`e6803_bed1_largest.png`): a strip between two arteries in
  which a drawn vein forks into two twigs. Under D and F the strip holds loops of the superficial bed and capillaries of
  the bed of the nerve fibre layer about the twigs. Under A it holds NEITHER above the IPL/INL boundary, over about 0.5 by
  0.35 mm: the two venules stand in bare tissue, with a few fragments of the intermediate bed. Below the boundary the
  three states are the same.
- **Eye 6801, about (0.56, -2.18) mm, outer ring inferior** (`e6801_bed1_largest.png`): a cell closed in by drawn arteries
  on every side, with an arteriole that ends in it. Under D and F it is filled with loops of the superficial bed and
  capillaries of the bed of the nerve fibre layer; under A the whole cell is empty of both, about 0.6 by 0.7 mm.
- **Eye 7115, about (1.96, -2.82) mm, the inferior corner** (`e7115_bed1_largest.png`): under A the loops of the
  superficial bed are gone between an artery and two venules, over about 0.3 by 0.4 mm, and capillaries of the bed of the
  nerve fibre layer cross the place: a hole of the superficial bed alone, none of the slab.

As far as I know without a paper in hand (none of the five gives the width of the capillary-free zone beside an artery),
a real macula has such a zone of some tens of micrometres beside an artery, none about a venule, and no bare cell of half
a millimetre between arteries. The first two places are what a reader of the label would take for a small area without
perfusion; a reader of a picture only if the picture resolved the capillaries there, which the one rendered 6 mm scan at
12 um a pixel hardly does (4.4). All three places lie 2.2 to 3.4 mm from the fovea: outside a 3 mm field.

## 4. The blood, and the bed that carries it

Blood by the second judge's solve of round 3 (`code_b/flow_solve.py`, unchanged; it is not the prototype's solve and not the
package's), read per vessel by `code/jb_flowstat.py` of the first agent; speed is that of the red cells. No lumen and no
geometry reads any of it.

### 4.1 The beds as wholes

| field | state | n | bed 0: mean speed mm/s; share below a tenth of its mean | superficial | intermediate | deep | links of bed 0 | vessels without flow [fields] (mm; by bed) |
|---|---|---|---|---|---|---|---|---|
| 3 mm at the fovea | A after | 8 | 0.79 (0.41 to 1.14); 0.120 (0.106 to 0.136) | 1.52 (0.82 to 2.17); 0.148 (0.120 to 0.177) | 0.80 (0.39 to 1.26); 0.105 (0.093 to 0.121) | 0.83 (0.43 to 1.32); 0.099 (0.077 to 0.110) | 0.68 (0.35 to 0.89); 0.159 (0.130 to 0.214) | 0 [0] (0.0; {}) |
| 3 mm at the fovea | F first, stays | 8 | 0.78 (0.37 to 1.09); 0.126 (0.106 to 0.142) | 1.50 (0.82 to 2.12); 0.148 (0.119 to 0.181) | 0.80 (0.39 to 1.27); 0.105 (0.094 to 0.121) | 0.83 (0.43 to 1.31); 0.098 (0.077 to 0.108) | 0.70 (0.35 to 0.94); 0.162 (0.136 to 0.196) | 1 [1] (0.226; {'nerve fibre layer': 0.226}) |
| 4 mm about (0.5, 0) | A after | 8 | 0.61 (0.32 to 0.90); 0.133 (0.109 to 0.155) | 1.38 (0.75 to 1.94); 0.155 (0.128 to 0.177) | 0.73 (0.37 to 1.14); 0.107 (0.096 to 0.119) | 0.76 (0.38 to 1.21); 0.103 (0.085 to 0.115) | 0.62 (0.33 to 0.82); 0.153 (0.124 to 0.196) | 1 [1] (0.132; {'superficial': 0.132}) |
| 4 mm about (0.5, 0) | F first, stays | 9 | 0.61 (0.31 to 1.01); 0.138 (0.117 to 0.162) | 1.32 (0.74 to 1.90); 0.158 (0.128 to 0.183) | 0.71 (0.38 to 1.15); 0.106 (0.096 to 0.123) | 0.73 (0.38 to 1.22); 0.102 (0.081 to 0.116) | 0.60 (0.32 to 0.87); 0.163 (0.146 to 0.207) | 7 [4] (1.684; {'nerve fibre layer': 1.552, 'superficial': 0.132}) |
| 4 mm about (0.5, 0) | G first, may go | 9 | 0.61 (0.31 to 1.01); 0.138 (0.117 to 0.162) | 1.32 (0.74 to 1.90); 0.158 (0.128 to 0.183) | 0.71 (0.38 to 1.15); 0.106 (0.096 to 0.123) | 0.73 (0.38 to 1.22); 0.102 (0.081 to 0.115) | 0.60 (0.32 to 0.87); 0.163 (0.146 to 0.207) | 1 [1] (0.132; {'superficial': 0.132}) |
| 6 mm at the fovea | D delivered | 8 | 0.86 (0.37 to 1.36); 0.121 (0.098 to 0.151) | 1.32 (0.70 to 1.90); 0.161 (0.142 to 0.178) | 0.67 (0.34 to 0.99); 0.111 (0.103 to 0.119) | 0.66 (0.33 to 1.00); 0.112 (0.103 to 0.120) | - | 26 [3] (2.622; {'nerve fibre layer': 0.925, 'superficial': 1.697}) |
| 6 mm at the fovea | A after | 8 | 0.52 (0.25 to 0.72); 0.134 (0.114 to 0.164) | 1.28 (0.68 to 1.81); 0.167 (0.151 to 0.187) | 0.68 (0.35 to 1.02); 0.111 (0.106 to 0.124) | 0.67 (0.33 to 1.02); 0.113 (0.103 to 0.120) | 0.56 (0.28 to 0.74); 0.158 (0.134 to 0.195) | 2 [2] (0.162; {'superficial': 0.162}) |
| 6 mm at the fovea | F first, stays | 8 | 0.53 (0.25 to 0.77); 0.141 (0.111 to 0.176) | 1.27 (0.68 to 1.79); 0.170 (0.152 to 0.192) | 0.68 (0.35 to 1.02); 0.112 (0.107 to 0.126) | 0.67 (0.34 to 1.03); 0.113 (0.102 to 0.120) | 0.55 (0.28 to 0.77); 0.166 (0.143 to 0.203) | 4 [4] (0.702; {'nerve fibre layer': 0.541, 'superficial': 0.162}) |
| 4.5 mm about the nerve head | F first, stays | 4 | 0.66 (0.28 to 0.89); 0.143 (0.113 to 0.168) | 1.16 (0.55 to 1.71); 0.160 (0.135 to 0.190) | 0.55 (0.24 to 0.74); 0.121 (0.113 to 0.130) | 0.54 (0.22 to 0.69); 0.115 (0.111 to 0.123) | 0.47 (0.24 to 0.56); 0.132 (0.119 to 0.149) | 1 [1] (0.104; {'connecting': 0.104}) |

| field | network | held against | n | superficial pieces that only this network holds, mm per field | their speed over the bed's mean | of their length below a tenth of the bed's mean | below 0.1 mm/s | without flow | parts; with a link of bed 0 | share of the blood that passes through links | bed 0 pieces only here, mm; over the bed's mean; below a tenth |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 mm at the fovea | A after | F | 8 | 0.25 (0.10 to 0.42) | 1.437 (0.169 to 2.447) | 0.164 | 0.164 | 0.0535 | 36; 0 | 0.000 (0.000 to 0.000) | 0.32 (0.07 to 0.57); 0.710 (0.008 to 2.655); 0.455 |
| 3 mm at the fovea | F first, stays | A | 8 | 5.27 (2.78 to 7.19) | 0.515 (0.166 to 1.241) | 0.534 | 0.476 | 0.0734 | 100; 98 | 0.504 (0.239 to 0.877) | 3.09 (1.30 to 5.13); 1.075 (0.203 to 5.161); 0.522 |
| 4 mm about (0.5, 0) | A after | F | 8 | 0.34 (0.24 to 0.51) | 1.425 (0.629 to 2.387) | 0.095 | 0.095 | 0.0151 | 50; 0 | 0.000 (0.000 to 0.000) | 0.52 (0.16 to 1.18); 1.049 (0.350 to 3.502); 0.313 |
| 4 mm about (0.5, 0) | F first, stays | A | 9 | 10.90 (6.62 to 16.72) | 0.413 (0.198 to 0.819) | 0.559 | 0.518 | 0.041 | 198; 191 | 0.492 (0.234 to 0.668) | 8.50 (4.17 to 15.07); 0.882 (0.299 to 2.898); 0.475 |
| 4 mm about (0.5, 0) | G first, may go | A | 9 | 10.90 (6.62 to 16.72) | 0.413 (0.198 to 0.819) | 0.559 | 0.518 | 0.041 | 198; 191 | 0.492 (0.234 to 0.668) | 8.33 (4.17 to 14.85); 0.892 (0.299 to 2.898); 0.464 |
| 6 mm at the fovea | D delivered | A | 8 | 13.59 (8.37 to 20.62) | 0.595 (0.444 to 0.842) | 0.433 | 0.378 | 0.0464 | 206; 0 | 0.000 (0.000 to 0.000) | 523.61 (432.68 to 683.10); 0.897 (0.832 to 0.925); 0.209 |
| 6 mm at the fovea | A after | F | 8 | 0.44 (0.25 to 0.65) | 1.462 (0.595 to 2.441) | 0.117 | 0.117 | 0.0193 | 65; 0 | 0.000 (0.000 to 0.000) | 0.97 (0.50 to 1.67); 1.318 (0.403 to 2.864); 0.249 |
| 6 mm at the fovea | F first, stays | A | 8 | 15.42 (10.38 to 21.46) | 0.418 (0.196 to 0.826) | 0.551 | 0.517 | 0.0188 | 260; 259 | 0.491 (0.280 to 0.639) | 12.29 (7.91 to 18.47); 0.992 (0.350 to 2.946); 0.446 |
| 4.5 mm about the nerve head | F first, stays | A | 4 | 6.95 (5.40 to 8.94) | 0.366 (0.276 to 0.459) | 0.564 | 0.533 | 0.1448 | 68; 65 | 0.559 (0.407 to 0.649) | 8.82 (7.37 to 10.79); 1.392 (0.780 to 2.255); 0.375 |

Parts wider than 0.3 mm that only F holds (field, mm, width mm, speed over the bed's mean, share below a tenth, links of bed 0, pieces of its own bed that both hold): ('f3', 2.2877, 0.4016, 0.1217, 0.6568, 11, 2); ('f3', 1.129, 0.3085, 0.249, 0.6796, 6, 0); ('f3', 1.3951, 0.3059, 0.0127, 1.0, 8, 2); ('f3', 0.86, 0.323, 0.0203, 0.9887, 2, 2); ('f3', 1.7187, 0.4446, 0.0174, 0.9413, 15, 2); ('f3', 1.7484, 0.3837, 1.1589, 0.0966, 15, 0); ('f3', 1.4379, 0.4082, 0.5944, 0.0935, 1, 0); ('m4', 2.2877, 0.4016, 0.1138, 0.6619, 11, 2); ('m4', 1.5088, 0.3751, 0.0074, 1.0, 7, 2); ('m4', 1.129, 0.3085, 0.2534, 0.6796, 6, 0); ('m4', 0.8291, 0.3106, 0.6653, 0.2454, 10, 0); ('m4', 5.0634, 0.6906, 0.029, 0.9133, 32, 1); ('m4', 2.2151, 0.5449, 0.061, 0.8817, 16, 0); ('m4', 1.6911, 0.3653, 0.0123, 1.0, 12, 2); ('m4', 5.9937, 0.7781, 0.2418, 0.4291, 39, 0); ('m4', 1.0411, 0.3207, 0.1457, 0.4927, 10, 0); ('m4', 0.86, 0.323, 0.0205, 0.9887, 2, 2); ('m4', 2.7335, 0.543, 0.0732, 0.7245, 19, 2); ('m4', 1.0529, 0.3288, 0.0289, 0.9088, 9, 2); ('m4', 1.2313, 0.3166, 0.0708, 0.9035, 10, 2); ('m4', 1.0039, 0.3234, 0.2921, 0.4494, 4, 2); ('f6', 2.2877, 0.4016, 0.1229, 0.6568, 11, 2); ('f6', 1.5088, 0.3751, 0.0102, 1.0, 7, 2); ('f6', 1.2446, 0.3253, 0.0601, 0.8005, 5, 0)

The beds as wholes do not tell the orders apart: in every bed the mean speed and the share of the length below a tenth of
it are the same under A, F and G to two digits. The one vessel without any flow is F's island.

### 4.2 What only one order holds, part by part

The parts of the superficial bed that order first holds and order after does not (pieces that hang together; the twelve
largest of every field), by how fast the blood runs in them and by what joins them to the rest (`code/jc_blood.py`):

```
F | 3 mm at the fovea | eyes [6701, 6702, 6801, 6803, 7113, 7114, 7115, 7116] | all parts 100, with a link of bed 0 98, 42.1 mm; listed (the twelve largest of a field): 88 parts, 40.7 mm
   mean speed of a part over its bed's mean: below 0.1: 33 parts, 14.9 mm (37 % of the listed length); 0.1 to 0.5: 34 parts, 16.4 mm (40 % of the listed length); 0.5 to 1: 8 parts, 3.1 mm (8 % of the listed length); 1 and more: 13 parts, 6.3 mm (16 % of the listed length)
   parts with more than half of their length below a tenth of the bed's mean: 46 parts, 22.6 mm (55 % of the listed length); parts with under a fifth of it so slow (the bed around has about 0.15): 30 parts, 12.7 mm (31 % of the listed length)
   joined to the rest by links of bed 0 and nothing else: 30 parts, 15.2 mm (37 % of the listed length); by no link of bed 0: 0 parts, 0.0 mm (0 % of the listed length)
F | 4 mm about (0.5, 0) | eyes [6701, 6702, 6801, 6803, 6928, 7113, 7114, 7115, 7116] | all parts 198, with a link of bed 0 191, 98.1 mm; listed (the twelve largest of a field): 108 parts, 81.7 mm
   mean speed of a part over its bed's mean: below 0.1: 41 parts, 34.8 mm (43 % of the listed length); 0.1 to 0.5: 44 parts, 34.7 mm (42 % of the listed length); 0.5 to 1: 12 parts, 5.5 mm (7 % of the listed length); 1 and more: 11 parts, 6.7 mm (8 % of the listed length)
   parts with more than half of their length below a tenth of the bed's mean: 53 parts, 46.3 mm (57 % of the listed length); parts with under a fifth of it so slow (the bed around has about 0.15): 32 parts, 15.7 mm (19 % of the listed length)
   joined to the rest by links of bed 0 and nothing else: 31 parts, 25.8 mm (32 % of the listed length); by no link of bed 0: 1 parts, 0.3 mm (0 % of the listed length)
F | 6 mm at the fovea | eyes [6701, 6702, 6801, 6803, 7113, 7114, 7115, 7116] | all parts 260, with a link of bed 0 259, 123.4 mm; listed (the twelve largest of a field): 96 parts, 85.8 mm
   mean speed of a part over its bed's mean: below 0.1: 37 parts, 37.2 mm (43 % of the listed length); 0.1 to 0.5: 43 parts, 37.9 mm (44 % of the listed length); 0.5 to 1: 8 parts, 5.0 mm (6 % of the listed length); 1 and more: 8 parts, 5.7 mm (7 % of the listed length)
   parts with more than half of their length below a tenth of the bed's mean: 51 parts, 51.8 mm (60 % of the listed length); parts with under a fifth of it so slow (the bed around has about 0.15): 26 parts, 15.3 mm (18 % of the listed length)
   joined to the rest by links of bed 0 and nothing else: 30 parts, 30.0 mm (35 % of the listed length); by no link of bed 0: 0 parts, 0.0 mm (0 % of the listed length)
F | 4.5 mm about the nerve head | eyes [6801, 6803, 7113, 7114] | all parts 68, with a link of bed 0 65, 27.8 mm; listed (the twelve largest of a field): 48 parts, 25.4 mm
   mean speed of a part over its bed's mean: below 0.1: 15 parts, 9.8 mm (39 % of the listed length); 0.1 to 0.5: 18 parts, 10.0 mm (39 % of the listed length); 0.5 to 1: 8 parts, 3.2 mm (13 % of the listed length); 1 and more: 7 parts, 2.4 mm (9 % of the listed length)
   parts with more than half of their length below a tenth of the bed's mean: 22 parts, 14.6 mm (57 % of the listed length); parts with under a fifth of it so slow (the bed around has about 0.15): 17 parts, 6.1 mm (24 % of the listed length)
   joined to the rest by links of bed 0 and nothing else: 11 parts, 7.1 mm (28 % of the listed length); by no link of bed 0: 0 parts, 0.0 mm (0 % of the listed length)
G | 4 mm about (0.5, 0) | eyes [6701, 6702, 6801, 6803, 6928, 7113, 7114, 7115, 7116] | all parts 198, with a link of bed 0 191, 98.1 mm; listed (the twelve largest of a field): 108 parts, 81.7 mm
   mean speed of a part over its bed's mean: below 0.1: 41 parts, 34.8 mm (43 % of the listed length); 0.1 to 0.5: 44 parts, 34.7 mm (42 % of the listed length); 0.5 to 1: 12 parts, 5.5 mm (7 % of the listed length); 1 and more: 11 parts, 6.7 mm (8 % of the listed length)
   parts with more than half of their length below a tenth of the bed's mean: 53 parts, 46.3 mm (57 % of the listed length); parts with under a fifth of it so slow (the bed around has about 0.15): 32 parts, 15.7 mm (19 % of the listed length)
   joined to the rest by links of bed 0 and nothing else: 31 parts, 25.8 mm (32 % of the listed length); by no link of bed 0: 1 parts, 0.3 mm (0 % of the listed length)
```

- **Does the blood run as in the bed around, or does it all but stand?** Both, and mostly the second. About two fifths of
  the length that only order first keeps (37 to 43 % by kind of field) lies in parts whose MEAN speed is below a tenth of
  their bed's mean; another two fifths (39 to 44 %) in parts at a tenth to a half of it; 13 to 24 % in parts at half of
  their bed's mean or faster. Piece by piece, 53 to 56 % of that length is below a tenth of the bed's mean, where the bed
  around has 14 to 17 %, and 2 to 14 % has no flow at all (the second table of 4.1).
- **Do the links of the mended bed carry those parts?** Yes. Of the 626 parts of all fields 613 have a link of the bed (of the 340 listed
  ones, all but one of 0.3 mm), and half of the blood that enters or leaves the parts passes through links (49 to 56 %;
  the second table of 4.1). 28 to 37 % of the length lies in parts that hang on links of the bed AND ON NOTHING ELSE: no piece of
  their own bed joins them to the rest. The
  patch of eye 6803 (5.99 mm of superficial bed, 0.78 mm across, about the twigs of a drawn venule) hangs on 39 links and
  runs at 0.24 of its bed's mean speed.
- This is what the pattern as delivered did with round 1's bed, and what the builder and the judge of the removal found:
  the parts that only D holds run at 0.6 of the bed's mean with 43 % of their length below a tenth of it (the row "D
  delivered" above; eight eyes). The mended bed carries them the same way.

### 4.3 Is a bed that carries them still the bed that its own judge found fit?

The second judge's rows of the pattern (`code_b/measure_net.py`: basic, nasal, wiring) on the 4 mm field about (0.5, 0) in
every state, two eyes (`code/jc_more.sh`; H = G with the bed's tip ties on the nerve head only):

| eye 6803, 4 mm about (0.5, 0) | A | F | G | H |
|---|---|---|---|---|
| nasal window 1 x 1 mm at (2, 0): bed 0, mm/mm2 | 20.5 | 20.5 | 20.5 | 20.5 |
|    lumen of bed 0, um: mean | 6.786 | 6.787 | 6.787 | 6.787 |
|    lumen of bed 0, um: SD | 0.862 | 0.862 | 0.862 | 0.862 |
|    superficial bed, mm/mm2 | 26.6 | 26.6 | 26.6 | 26.6 |
|    vessels between beds (links of bed 0 among them), mm/mm2 | 5.674 | 5.674 | 5.674 | 5.674 |
|    loops of bed 0 (between centre lines): number | 49 | 49 | 49 | 49 |
|    loops of bed 0: mean area, um2 | 3635.4 | 3635.4 | 3635.4 | 3635.4 |
|    loops of bed 0: median area, um2 | 2384.2 | 2384.2 | 2384.2 | 2384.2 |
|    bed 0: share of the window in closed loops | 0.174 | 0.174 | 0.174 | 0.174 |
|    bed 0: closedness (round 1's rule) | 0.140 | 0.140 | 0.140 | 0.140 |
|    loops of bed 0: length over width, median | 2.784 | 2.784 | 2.784 | 2.784 |
|    loops of the superficial bed: number | 137 | 137 | 137 | 137 |
|    loops of the superficial bed: mean area, um2 | 4582.8 | 4582.8 | 4582.8 | 4582.8 |
|    superficial bed: closedness (round 1's rule) | 0.658 | 0.658 | 0.658 | 0.658 |
| ring 0.5 to 1.4 mm: bed 0, mm/mm2 | 5.994 | 6.181 | 6.181 | 6.181 |
|    superficial bed, mm/mm2 | 25.0 | 25.3 | 25.3 | 25.3 |
|    links of bed 0 (role 11), mm/mm2 | 1.317 | 1.351 | 1.351 | 1.351 |
|    precapillary arterioles (role 1), mm/mm2 | 3.914 | 3.914 | 3.914 | 3.914 |
|    postcapillary venules (role 2), mm/mm2 | 2.590 | 2.592 | 2.592 | 2.586 |
| vessels that pass through each other: bed 0 x bed 0, at one depth | 0 | 0 | 0 | 0 |
|    bed 0 x superficial bed | 0 | 0 | 0 | 0 |
|    bed 0 x vessel between beds | 0 | 0 | 0 | 0 |
|    bed 0 x drawn artery; x drawn vein | 0; 0 | 0; 0 | 0; 0 | 0; 0 |
|    superficial bed x vessel between beds | 14 | 14 | 14 | 14 |
|    vessel between beds x vessel between beds | 26 | 26 | 26 | 26 |
|    all vessels not drawn, at one depth, per mm2 | 10.4 | 10.4 | 10.4 | 10.4 |
| lumens side by side: share of the length not drawn | 0.014 | 0.014 | 0.014 | 0.014 |
|    bed 0 with bed 0, mm/mm2 | 0.005 | 0.005 | 0.005 | 0.005 |
| on no way, field proper (vessels) | 0 | 0 | 0 | 0 |
| blind ends in the field proper | 0 | 0 | 0 | 0 |
| bare tips of drawn vessels in the field proper | 0 | 0 | 0 | 0 |
| islands, certain | 0 | 1 | 0 | 0 |
| superficial bed: share in its largest connected part | 0.905 | 0.892 | 0.892 | 0.891 |

- A, eye 6803: tips bare when the pattern ties 107, tied 80, left 27; the bed: bare when it is laid 20, given a tie 8, left bare 12; taken out of what is saved 23.16 mm; of the bed taken by the removal 0.0 mm; 18.73 s, 558.5 MB
- F, eye 6803: tips bare when the pattern ties 44, tied 32, left 12; the bed: bare when it is laid 91, given a tie 50, left bare 41; taken out of what is saved 8.11 mm; of the bed taken by the removal 0.0 mm; 21.59 s, 528.6 MB
- G, eye 6803: tips bare when the pattern ties 44, tied 32, left 12; the bed: bare when it is laid 91, given a tie 50, left bare 41; taken out of what is saved 9.34 mm; of the bed taken by the removal 2.7 mm; 19.58 s, 537.5 MB
- H, eye 6803: tips bare when the pattern ties 86, tied 74, left 12; the bed: bare when it is laid 91, given a tie 8, left bare 83; taken out of what is saved 9.34 mm; of the bed taken by the removal 2.7 mm; 19.08 s, 541.1 MB

| eye 7115, 4 mm about (0.5, 0) | A | F | G | H |
|---|---|---|---|---|
| nasal window 1 x 1 mm at (2, 0): bed 0, mm/mm2 | 16.6 | 16.6 | 16.6 | 16.6 |
|    lumen of bed 0, um: mean | 6.838 | 6.838 | 6.838 | 6.838 |
|    lumen of bed 0, um: SD | 0.919 | 0.919 | 0.919 | 0.919 |
|    superficial bed, mm/mm2 | 27.7 | 27.7 | 27.7 | 27.7 |
|    vessels between beds (links of bed 0 among them), mm/mm2 | 4.884 | 4.884 | 4.884 | 4.884 |
|    loops of bed 0 (between centre lines): number | 35 | 35 | 35 | 35 |
|    loops of bed 0: mean area, um2 | 6690.9 | 6690.9 | 6690.9 | 6690.9 |
|    loops of bed 0: median area, um2 | 4876.5 | 4876.5 | 4876.5 | 4876.5 |
|    bed 0: share of the window in closed loops | 0.227 | 0.227 | 0.227 | 0.227 |
|    bed 0: closedness (round 1's rule) | 0.194 | 0.194 | 0.194 | 0.194 |
|    loops of bed 0: length over width, median | 3.459 | 3.459 | 3.459 | 3.459 |
|    loops of the superficial bed: number | 112 | 112 | 112 | 112 |
|    loops of the superficial bed: mean area, um2 | 6900.7 | 6900.7 | 6900.7 | 6900.7 |
|    superficial bed: closedness (round 1's rule) | 0.615 | 0.615 | 0.615 | 0.615 |
| ring 0.5 to 1.4 mm: bed 0, mm/mm2 | 3.266 | 3.266 | 3.266 | 3.266 |
|    superficial bed, mm/mm2 | 27.1 | 27.1 | 27.1 | 27.1 |
|    links of bed 0 (role 11), mm/mm2 | 0.805 | 0.804 | 0.804 | 0.804 |
|    precapillary arterioles (role 1), mm/mm2 | 3.631 | 3.631 | 3.631 | 3.631 |
|    postcapillary venules (role 2), mm/mm2 | 2.489 | 2.489 | 2.489 | 2.489 |
| vessels that pass through each other: bed 0 x bed 0, at one depth | - | - | - | - |
|    bed 0 x superficial bed | 0 | 0 | 0 | 0 |
|    bed 0 x vessel between beds | 0 | 0 | 0 | 0 |
|    bed 0 x drawn artery; x drawn vein | 0; 0 | 0; 0 | 0; 0 | 0; 0 |
|    superficial bed x vessel between beds | 26 | 26 | 26 | 26 |
|    vessel between beds x vessel between beds | 8 | 8 | 8 | 8 |
|    all vessels not drawn, at one depth, per mm2 | 9.125 | 9.125 | 9.125 | 9.125 |
| lumens side by side: share of the length not drawn | 0.014 | 0.014 | 0.014 | 0.014 |
|    bed 0 with bed 0, mm/mm2 | 0.001 | 0.001 | 0.001 | 0.001 |
| on no way, field proper (vessels) | 0 | 0 | 0 | 0 |
| blind ends in the field proper | 0 | 0 | 0 | 0 |
| bare tips of drawn vessels in the field proper | 0 | 0 | 0 | 0 |
| islands, certain | 0 | 0 | 0 | 0 |
| superficial bed: share in its largest connected part | 0.961 | 0.947 | 0.947 | 0.947 |

- A, eye 7115: tips bare when the pattern ties 72, tied 68, left 4; the bed: bare when it is laid 4, given a tie 0, left bare 4; taken out of what is saved 15.83 mm; of the bed taken by the removal 0.0 mm; 26.17 s, 545.1 MB
- F, eye 7115: tips bare when the pattern ties 42, tied 39, left 3; the bed: bare when it is laid 70, given a tie 29, left bare 41; taken out of what is saved 7.77 mm; of the bed taken by the removal 0.0 mm; 26.55 s, 533.7 MB
- G, eye 7115: tips bare when the pattern ties 42, tied 39, left 3; the bed: bare when it is laid 70, given a tie 29, left bare 41; taken out of what is saved 8.12 mm; of the bed taken by the removal 1.12 mm; 20.08 s, 525.3 MB
- H, eye 7115: tips bare when the pattern ties 71, tied 68, left 3; the bed: bare when it is laid 70, given a tie 0, left bare 70; taken out of what is saved 8.12 mm; of the bed taken by the removal 1.12 mm; 20.42 s, 530.1 MB

- **As a texture it is the same bed.** Amount, lumens, loops, closedness and the count of vessels that pass through each
  other are the same under both orders where the removal took nothing nearby (to the last digit in eye 7115; in eye 6803
  the ring holds 3 % more of the bed under order first), and the bed as a whole is 1 to 7 % longer under order first with
  1 to 9 % more links (the pairs of 2.2): it is made where order after has nothing for it to land on. No vessel of the bed
  passes through another vessel in any state.
- **Its work is another.** (a) Under order first the bed is the only thing that holds about a third of the kept
  parts on a way (28 to 37 % of their length), with blood that all but stands in two fifths of them. Its own judge met exactly this under the switch
  `revive`, in two fields, and wrote: turn `revive` off; a count of "0 vessels on no way" should be taken without the bed
  too. Order first is `revive` for every dead part of every field, with no flag left to count by. (b) As built, the bed
  takes 23 to 59 terminals of drawn vessels per built box before the pattern can tie them (decision 4), where it takes 0
  to 12 under order after: about half of the terminals that growth left bare then drain into or feed the bed of the nerve
  fibre layer instead of the superficial bed. H, the variant "tips on the nerve head only", gives the terminals back to
  the pattern in the two fields built (74 of 86 and 68 of 71 bare tips tied by the pattern; under A 80 of 107 and 68 of 72),
  leaves no tip bare in a field proper and nothing on no way.
- So: the verdict of the bed's judge ("fit to replace round 1's bed in macular fields") was given for the bed laid AFTER
  the removal. It carries over to order A as it stands (there the bed has even less to do than when it was judged: nothing
  is left standing for it at the bound of 1.0 mm). It does not carry over to order first without a judgement of its own:
  the texture would pass, the wiring is what that judge asked to be switched off.

### 4.4 A rendered scan at two holes (a look, not a measurement)

Eye 7113, 6 mm, built WITH the prototype's own solve so that slow blood shows more weakly, one scan per state through the
instrument code of the side branch (preset `plex_6mm`, 12 um a pixel, no residual motion; unfinished code, start values).
`pictures/render/places_e7113.png`. Looked at by both agents of this stage; we are AI vision models. At the two places where
only order A has a hole in the superficial bed (249 and 245 um across) neither of us can tell A from F or from D by eye:
the ground between the drawn vessels is dark and speckled in all three. Measured by the first agent (taken over from the
log, not measured again): the brightness inside the circle over the ground of the same picture is 0.99 (D), 0.87 (A), 0.85
(F) at the first place and 0.79, 0.84, 0.89 at the second; the avascular zone of the same pictures has 0.70 to 0.72. At the
first place order F is as dark as order A: the part that F keeps there runs at 0.08 of its bed's mean speed. One eye, one
scan, two places.

## 5. Tries to break it

**A field in which an order leaves something on no way.**

- **F is broken in four eyes of the eleven built under it** (found in the rows of the queues, then looked at): the island of the bed
  in eye 6803 (0.226 mm, in the field proper of the 3, 4 and 6 mm field), four islands in eye 6928 at 4 mm (1.011 mm; the
  eye in which the removal's judge found the widest dead parts among its fresh eyes), an island in eye 6702 (0.315 mm, in its 4 and
  6 mm field), and A BARE TIP: in eye 6701 a drawn venule of 10.9 um ends at (0.079, -1.233) mm with nothing at it (21.6 um
  of drawn vessel beyond its last junction), in the field proper of its 3, 4 and 6 mm field. `code/jc_baretip.py`: under A the pattern's own tie holds that tip (three pieces, 20 um, to the superficial
  bed). The mechanism, from the code and the two networks: under order first the bed ties the tip to one of its points;
  the point hung on that eye's island (0.57 mm across), which the removal then takes; under F the bed's tail stays, so
  the tip is "not bare" when the pattern ties, and the last peel then takes the tail back to the drawn node, tie and all.
- **G on the same eyes**: nothing on no way, no island, no bare tip, no blind end in any field proper (eyes 6803, 6928 and
  6701 at 4 mm by the queues; eye 6701 at 6 mm built for this by me: the removal takes 8.70 mm of the bed there, 1,024
  pieces, and the tip is tied by the pattern as under A; eye 6803 at 6 mm and in three cut fields, below; eye 6702 at 4 mm by the
  queues, not at 6 mm).
- **A**: nothing in any field.

**An eye with a wide dead branch; a dead part wider than the bound; a pair of fields with other tissue** (`code/jc_break.sh`,
`code/jc_revive.sh`; `code/jc_breaksum.py` prints the records of `rec/break/`). Eye 6916 is a SHAPING eye of the removal
(its one field of 96 with a dead part wider than the bound in the halo); it is used here only to break something. The
cuts: three 3 mm fields whose built box cuts through the patch of eye 6803 that the bed carries under order first (about
(1.5, 2.0), 0.78 mm across), ends just behind it, or holds it at the side, each held against the 6 mm field of the same
state on what the small field saves.

- eye 6916, 6 mm, A: taken out of what is saved 32.59 mm; left standing on no way: built box 11 vessels, 1.91 mm; what is saved 0 pieces, 0.00 mm; decided otherwise on the smaller box 0 pieces; 40.2 s, 705.6 MB, md5 of the segments b8945f45.
  rows: field proper: on no way 0 (0.000 mm), blind ends 0, bare tips 0, islands 0 (0.000 mm); what is saved: on no way 3 (0.603 mm), blind ends 0, bare tips 0, islands 0 (0.000 mm).
- eye 6916, 6 mm, G: taken out of what is saved 28.26 mm; left standing on no way: built box 0 vessels, 0.00 mm; what is saved 0 pieces, 0.00 mm; of the bed taken by the removal 6.89 mm (6.77 in what is saved); of the bed on no way after it 0.00 mm, widest branch 0.00 mm; of the other beds on no way after it 0.00 mm; decided otherwise on the smaller box 0 pieces; 34.53 s, 678.1 MB, md5 of the segments b8b9feea.
  rows: field proper: on no way 0 (0.000 mm), blind ends 0, bare tips 0, islands 0 (0.000 mm); what is saved: on no way 3 (0.603 mm), blind ends 0, bare tips 0, islands 0 (0.000 mm).
- eye 6916, 6 mm, R: taken out of what is saved 32.59 mm; left standing on no way: built box 11 vessels, 1.91 mm; what is saved 0 pieces, 0.00 mm; decided otherwise on the smaller box 0 pieces; 43.08 s, 695.1 MB, md5 of the segments 142d47c6.
- eye 6803, 6 mm, G (the large field of the cuts): taken out of what is saved 18.19 mm; left standing on no way: built box 0 vessels, 0.00 mm; what is saved 0 pieces, 0.00 mm; of the bed taken by the removal 4.11 mm (1.84 in what is saved); of the bed on no way after it 0.00 mm, widest branch 0.00 mm; of the other beds on no way after it 0.00 mm; decided otherwise on the smaller box 0 pieces; 32.76 s, 680.5 MB, md5 of the segments caf08e16.
  - G, 3 mm about (1.5, -0.7) in the 6 mm field: 157027 + 157027 pieces, without the same piece 0 + 0, another lumen 0, another label 0: THE SAME
    rows of the small field: field proper: on no way 0 (0.000 mm), blind ends 0, bare tips 0, islands 0 (0.000 mm); what is saved: on no way 0 (0.000 mm), blind ends 0, bare tips 0, islands 0 (0.000 mm).
    its build: taken out of what is saved 3.81 mm; left standing on no way: built box 0 vessels, 0.00 mm; what is saved 0 pieces, 0.00 mm; of the bed taken by the removal 1.49 mm (0.16 in what is saved); of the bed on no way after it 0.00 mm, widest branch 0.00 mm; of the other beds on no way after it 0.00 mm; decided otherwise on the smaller box 0 pieces; 20.48 s, 490.7 MB, md5 of the segments b08faaf5.
  - G, 3 mm about (1.5, -0.4) in the 6 mm field: 157632 + 157632 pieces, without the same piece 0 + 0, another lumen 0, another label 0: THE SAME
    rows of the small field: field proper: on no way 0 (0.000 mm), blind ends 0, bare tips 0, islands 0 (0.000 mm); what is saved: on no way 2 (0.234 mm), blind ends 0, bare tips 0, islands 0 (0.000 mm).
    its build: taken out of what is saved 5.01 mm; left standing on no way: built box 0 vessels, 0.00 mm; what is saved 0 pieces, 0.00 mm; of the bed taken by the removal 1.49 mm (1.17 in what is saved); of the bed on no way after it 0.00 mm, widest branch 0.00 mm; of the other beds on no way after it 0.00 mm; decided otherwise on the smaller box 0 pieces; 15.91 s, 481.8 MB, md5 of the segments a1bab3fc.
  - G, 3 mm about (-0.6, 1.5) in the 6 mm field: 142829 + 142829 pieces, without the same piece 0 + 0, another lumen 0, another label 0: THE SAME
    rows of the small field: field proper: on no way 0 (0.000 mm), blind ends 0, bare tips 0, islands 0 (0.000 mm); what is saved: on no way 2 (0.332 mm), blind ends 0, bare tips 0, islands 0 (0.000 mm).
    its build: taken out of what is saved 6.91 mm; left standing on no way: built box 0 vessels, 0.00 mm; what is saved 0 pieces, 0.00 mm; of the bed taken by the removal 3.86 mm (1.39 in what is saved); of the bed on no way after it 0.00 mm, widest branch 0.00 mm; of the other beds on no way after it 0.00 mm; decided otherwise on the smaller box 0 pieces; 13.03 s, 452.1 MB, md5 of the segments cd97585c.
- eye 6803, 6 mm, A (the large field of the cuts): taken out of what is saved 35.69 mm; left standing on no way: built box 0 vessels, 0.00 mm; what is saved 0 pieces, 0.00 mm; decided otherwise on the smaller box 0 pieces; 40.58 s, 701.0 MB, md5 of the segments 83603ac2.
  - A, 3 mm about (1.5, -0.7) in the 6 mm field: 156054 + 156054 pieces, without the same piece 0 + 0, another lumen 0, another label 0: THE SAME
    rows of the small field: field proper: on no way 0 (0.000 mm), blind ends 0, bare tips 0, islands 0 (0.000 mm); what is saved: on no way 0 (0.000 mm), blind ends 0, bare tips 0, islands 0 (0.000 mm).
    its build: taken out of what is saved 7.52 mm; left standing on no way: built box 0 vessels, 0.00 mm; what is saved 0 pieces, 0.00 mm; decided otherwise on the smaller box 0 pieces; 21.23 s, 504.9 MB, md5 of the segments 0ea584f1.
  - A, 3 mm about (1.5, -0.4) in the 6 mm field: 156486 + 156486 pieces, without the same piece 0 + 0, another lumen 0, another label 0: THE SAME
    rows of the small field: field proper: on no way 0 (0.000 mm), blind ends 0, bare tips 0, islands 0 (0.000 mm); what is saved: on no way 2 (0.234 mm), blind ends 0, bare tips 0, islands 0 (0.000 mm).
    its build: taken out of what is saved 8.31 mm; left standing on no way: built box 0 vessels, 0.00 mm; what is saved 0 pieces, 0.00 mm; decided otherwise on the smaller box 0 pieces; 25.51 s, 507.4 MB, md5 of the segments cbe5599c.
  - A, 3 mm about (-0.6, 1.5) in the 6 mm field: 141093 + 141093 pieces, without the same piece 0 + 0, another lumen 0, another label 0: THE SAME
    rows of the small field: field proper: on no way 0 (0.000 mm), blind ends 0, bare tips 0, islands 0 (0.000 mm); what is saved: on no way 2 (0.332 mm), blind ends 0, bare tips 0, islands 0 (0.000 mm).
    its build: taken out of what is saved 13.43 mm; left standing on no way: built box 0 vessels, 0.00 mm; what is saved 0 pieces, 0.00 mm; decided otherwise on the smaller box 0 pieces; 16.53 s, 466.3 MB, md5 of the segments 9dadeaa0.
- 'revive' on, e6803_m4: the same md5 of the node table, the segment table and the layer file as with 'revive' off (hash seeds 55 and 0).
- 'revive' on, e6916_f6: NOT the bytes of 'revive' off: taken out of what is saved 32.59 mm; left standing on no way: built box 11 vessels, 1.91 mm; what is saved 0 pieces, 0.00 mm; decided otherwise on the smaller box 0 pieces; 43.08 s, 695.1 MB, md5 of the segments 142d47c6 (hash seeds 55 and 77).

Read: (a) **Eye 6916**: order A leaves the wide part standing in the halo (11 vessels, 1.91 mm in the built box, none in
what is saved), and the bed, with `revive` off, does not touch it; order G leaves nothing standing anywhere: with the bed
in the graph that part lies on a way. Nothing on no way in the field proper under either. (b) **The cuts**: the same
tissue under G and under A, three of three each; a part that the bed carries is carried alike in the small field and in
the large one. (c) **`revive` on under order A**: not a byte changes where nothing is left standing (eye 6803). In eye 6916
the bed then lands on the part in the halo (119 of its 196 pieces come onto an ear) and makes 122 pieces more in the built
box, none of them in what is saved: the node table is the same bytes, the segment table has the same number of rows and
the same lengths of the bed, and another md5 (I did not look which column; the names of vessels are numbered through
the built box). So the switch decides something exactly where a dead part is wider than the bound, as the text says, and
`revive` off is the setting under which a part in the halo cannot reach into what is saved.

**A field at the nerve head**: four heads in A, F and G (section 2.1): nothing on no way, no island, no blind end; the bare
tips of the head under every order, three more in two heads under order first; the same tissue in a 3 mm field moved onto
the margin of the head in two eyes under A, F and G. The judge of the mended bed found it not fit to be fixed in the
specification at the nerve head; nothing here changes that, and nothing here was done to test the head beyond these rows.

**A hole that only one order has**: section 3 (19 of the 24 largest circles of the superficial bed of eight eyes under A;
none under F). **The largest hole by a count of my own** (`code/jc_owncircle.py`: points every 2 um along every piece, no
code of either judge, the zone left out as a circle of 0.5 mm), eye 6803 at 6 mm:
  order G: mine 261.9 um at (-2.556, 2.816) mm; `jb_holes.py` (F, whose superficial bed is G's) 256.5 um at (-2.558, 2.794) mm; order A: mine 322.7 um at (1.720, 2.012) mm; `jb_holes.py` (A) 310.7 um at (1.378, 1.946) mm.
  Under A both counts put the largest hole of that eye into the same strip (my centre is that of `jb_holes.py`'s second
  circle, 293 um at (1.71, 2.02) mm); mine is the wider by 12 to 30 um because it takes the wall of a drawn vessel from
  the nearest point of a centre line, which lets a circle reach a little into a wide vessel that stands beside a thin
  one. Under G neither count has a hole there.

**What I could not break**: order A and order G, by any field built. What I did not try is in section 8.

## 6. What a builder of the package needs under each order

Both orders need these three things, which neither stage's copy has (section 1): the mended removal has to hand on, per
piece that is left, "left standing on no way" (the mended bed's stage set it in the delivered function only); a piece of
the bed has to be recognisable by more than its label (its links and ties carry the label "between beds"); and the
removal's record needs an entry for the bed if the bed is in its graph.

**Order after (A).**

| | |
|---|---|
| the order among the steps (3.0 as the removal stage amended it) | 8 doubled vessels; 9 the removal (bound 1.0 mm), then the pattern's ties of bare terminals; 10 the bed (rule 3.6 as amended, `revive` off); 11 courses; 12 the last peel, the cut, the tables |
| what the removal is given as staying | nothing: every piece that is not drawn may go |
| what the bed is handed | the layer model and the traits; the drawn pieces with their tips; the nodes on capillaries of the superficial bed as they stand AFTER the removal and the pattern's ties (place as written, depth, whether a link may land, lean, whether their vessel was left standing); the lumens of the superficial bed and of the vessels between beds, the pattern's ties among them. With the bound 1.0 mm no piece was left standing in what is saved in any field built here (section 2): the bed can be handed "what stands on a way" and needs no list of dead pieces |
| what the bed hands back | its pieces with role, bed, kind, lumen and the name of their vessel; its record. Nothing of it is changed afterwards: the last peel took nothing in the fields counted (section 2), so names and record are those of the tables |
| the records | `wiring` of the removal (taken, left standing, the check on the smaller box), the tips (the pattern's: bare, tied, left; the bed's), `growth.nfl` |
| what the reference networks lose (against the networks of the pattern as delivered) | every field changes (round 1's bed is replaced: section 2 has the lengths). Of the superficial bed a 6 mm field loses the parts of section 2.3 (against the delivered pattern 13.6 mm, 1.1 % of that bed in what is saved, in the mean of eight eyes; a 3 mm field 5 mm, 1.3 %, against order first); the intermediate bed 0.01 mm; the deep bed nothing. The two earlier paths stay reproducible to the byte by switch (N, D: section 1) |

**Order first with the bed among what may go (G).** (F, the bed staying, does not keep rule A4: section 2.)

| | |
|---|---|
| the order among the steps | 8 doubled vessels; 9' the bed on the grown beds, its ties of bare tips included (or not: decision 4); 10' the removal with the bed in its graph, then the pattern's ties; 11 courses; 12 the last peel, the cut, the tables |
| what the removal is given as staying | nothing. Under G the flag "made by the bed" decides nothing in the removal: its graph is every piece that is not drawn and every one of them may go. The delivered line `stays = (bed == 0)` has to go, not to be widened. The flag is needed for the record only |
| what the bed is handed | the same as under A, read BEFORE the removal and before the pattern's ties: every vessel of the superficial bed that growth left, dead parts included; no flag exists; the pattern's ties are not among the lumens that the bed keeps clear of (addendum to the text, item 9) |
| what the bed hands back | its pieces; and AFTER the removal its vessel names and its record have to be made again or declared "as laid": the removal took 0.5 to 10.6 mm of the bed per built box (section 2.2) |
| the tips | decision 4 has to be taken: as built, the bed takes 23 to 59 terminals of a built box before the pattern can (section 2.2). The variant "the bed takes tips on the nerve head only" (H) was built on two fields (section 4); "the bed's tip ties after the pattern's" needs `nfl.lay` cut in two and was not built |
| the records | the same, and `wiring.bed0_in_the_graph` (pieces of the bed, how many the removal took, in what is saved); the bed's own check of ways is no statement about the end |
| what the reference networks lose | the bed is 1 to 7 % longer than under A, and 97 to 727 pieces per field that both orders hold have another lumen (the bed's vessels end at other junctions); the superficial bed is the delivered pattern's to about a millimetre per 6 mm field in the mean (section 2.3) |
| cost | no more time than A that can be told apart at the load of this machine, 10 to 25 MB less (section 2.4) |

**What a reference network of the delivered pattern loses, measured** (eye 6001, the port's reference eye and a shaping eye,
built under A and under G and held piece by piece against `combined/networks`; `code/jc_ref.sh`, `code/jc_refsum.py`):

| reference network (`combined/networks`) | order | superficial bed that the reference holds and the order does not, mm | that the order holds and the reference does not, mm | bed of the nerve fibre layer, mm (round 1's out, the mended bed in) | between beds, mm (the links and ties of the mended bed in) | intermediate; deep bed, mm | pieces that both hold with another lumen |
|---|---|---|---|---|---|---|---|
| eye 6001, 3 mm at the fovea | A after | 4.45 (0.92 % of that bed; 0.27 mm in the field proper) | 0.00 | 202.7 out, 163.3 in | 0.00 out, 87.1 in | 0.00; 0.00 out, 0.00; 0.00 in | 0 |
| eye 6001, 6 mm at the fovea | A after | 14.28 (1.04 % of that bed; 11.57 mm in the field proper) | 0.06 | 706.9 out, 702.1 in | 0.05 out, 279.5 in | 0.00; 0.00 out, 0.00; 0.00 in | 0 |
| eye 6001, 3 mm at the fovea | G first, may go | 0.72 (0.15 % of that bed; 0.38 mm in the field proper) | 0.45 | 202.7 out, 167.2 in | 0.00 out, 89.5 in | 0.00; 0.00 out, 0.00; 0.00 in | 0 |
| eye 6001, 6 mm at the fovea | G first, may go | 1.05 (0.08 % of that bed; 0.96 mm in the field proper) | 3.50 | 706.9 out, 719.1 in | 0.00 out, 286.2 in | 0.00; 0.00 out, 0.00; 0.00 in | 0 |


## 7. What an independent check should look at first

I am the second agent of the stage that made the probe; nobody outside the stage has read the probe or its measuring
scripts. In this order:

1. **The probe's own lines** (`diff -r judge/proto` against `dead/build/proto` and `nfl2/build/proto`: 14 lines of
   `field.py`, about 45 of `wire.py`, 11 of `beds.py`, 2 of `grow.py`). Three places can be wrong without any hold against
   the earlier stages showing it, because they act only in order first: (a) `net.bed0_made` is set after `nfl.lay` by
   counting the pieces that were appended (it relies on `nfl.lay` appending and never reordering); (b) the two lines
   `stays = ...` in `wire.prune_dead` and `wire.prune_dead_as_delivered`; (c) `wire._bed0_record`.
2. **What rules F out**, with a counter that is not the second judge's rows: the bare tip of eye 6701 at 6 mm
   ((0.079, -1.233) mm; `code/jc_baretip.py`) and the islands of the bed in eyes 6803 and 6928.
3. **The blood.** "37 to 46 % of what only order first keeps all but stands" rests on the second judge's solve
   (`code_b/flow_solve.py`: its inflows and its pressures at the edge of a field) and on `code/jb_flowstat.py` (the parts,
   what joins them). One part to do by hand: eye 6803, the patch about (1.5, 2.0) mm, 0.78 mm across, 39 links.
4. **The slab.** The views by depth read the layer file (`below_ipl`); the counts are taken on a raster of 4 um and, for
   the drawn mask, with every vessel 15 um wider than its lumen. One eye with a rasteriser of one's own.
5. **Rule A1 under G near a part that the bed carries**: my cuts are of one eye (section 5).
6. **Rule A1 under A near a part that is dead only because the built box ends**, now that the bound is as wide as the
   halo: nobody has constructed such a field (section 2, A3).

## 8. What was not checked, what was cut, and what is taken over

**Not checked.**

- NO COPY OF A COLLEAGUE WAS JUDGED: none exists (`octa/round3/both/build/` holds two entries of a log). Everything here is
  of a probe that this stage made itself; nobody outside the stage has read it.
- The judge of the removal had not reported when this was written (its `findings.md` did not exist at any time I
  looked); nothing of its verdict is in here. Its log to 14:00 is: its numbers for ROUND 1's bed in "order B" (the parts
  run at 0.34 to 0.71 of their bed's mean with 33 to 58 % of their length below a tenth) agree in kind with mine for the
  mended bed.
- Order G in 6 mm fields: rows on three eyes only (6701, 6803, 6916), and a fourth (7118) built for the six tiles; its holes
  were not measured (its superficial bed is F's to the piece in the thirteen fields compared; F's holes are given as G's).
- The judging eyes 6921 to 6936 but 6928, and 6802 and 6804: not built. Fresh eyes 7119 to 7124: not grown. So: ELEVEN
  eyes that no rule was shaped on (five of the earlier stages' judging eyes, six fresh), eight of them in the 3 mm and the
  6 mm field under A and F, nine in the 4 mm field under A, F and G, four at the nerve head. The 4 mm field
  is the one about (0.5, 0) throughout; odd fields are the tiles of eye 7118 and the cuts of eye 6803.
- Holes on a rendered picture: none measured (one attempt given up); two holes of one eye looked at.
- The published numbers: taken from the coordinator's note of 12:34 as checked there; I read no paper.
- Blood by the second judge's solve only; not by the prototype's own solve, not by the package's.
- Rule A1 under order A next to a part that is dead only because the built box ends (the bound is now as wide as the
  halo): no such field was constructed; the same for G next to a chain of carried parts.
- The alternative of decision 4 "the bed's tip ties after the pattern's" (it needs `nfl.lay` cut in two); H stands in for it
  on two fields.
- Whether a pattern's tie passes through a piece of the bed under order first (addendum, item 9): the wiring rows of two
  fields show no vessel of the bed through another vessel; not counted over more fields.
- The nerve head beyond the rows of four fields; nothing of a 12 mm field; nothing at the edge of the tissue.
- Cost at an idle machine: every time here was taken at a load of about 4.
- The geometry of a network built with the solve against one built without it, byte for byte.

**Cut for time** (the coordinator's order of what is kept, note 4 of the task): (a) the copy held against the two stages:
done, nine fields; (b) both orders in the 3 mm and the 6 mm field: done on the eyes named in the tables, not on twelve;
(c) the blood: done; (d) the published measures: done on the graph and on the drawn mask, not on a rendered picture;
(e) the 4 mm and the nerve-head fields: done on the eyes named; (f) "the other twelve eyes": not done.

**Taken over from the first agent of this stage without measuring it again** (its log, 12:58 to 13:47, and the records of
its queues, which ran on by themselves until they ended):

- the three holds of the probe against the two stages on eye 6001 (3 mm, two paths) and eye 6003 (nerve head);
- that the seeds 7101 to 7124 were named nowhere in the scratchpad when it looked;
- every record under `rec/build`, `rec/rows`, `rec/diff`, `rec/flow`, `rec/flowstat`, `rec/same`, `rec/holes` and
  `rec/render`: built and measured by its queues with its scripts (`code/jb_*.py`, `code/q*.sh`), which I read in part
  (`jb_build.py`, `jb_peel.py`, `jb_holes.py`, `jb_flowstat.py`, the rule of two standard deviations in `jb_holesum.py`)
  and did not rewrite; the tables of sections 2 to 4 are made again from these records by its table scripts;
- the peel counts of A and F on eye 6803 (G is mine);
- the brightness of the rendered scans (4.4) and the measure on a rendered picture that was given up;
- the reading of the drawing of eye 7113 in its log (I looked at the drawings of eyes 6803 and 7115 and at the
  rendered scans of eye 7113 myself).

**Mine** (built or measured by my own jobs): the six holds of section 1b; the text held against the code; the peel under G
and on the further fields; eye 6701 at 6 mm under G and the bare tip; the blood part by part (from the records); the bed in
pairs (from the records); the rows of the pattern in four states on two eyes; H; eye 6916; the cuts at the patch of eye
6803; `revive` on; the holes eye by eye and by place (from the records).

