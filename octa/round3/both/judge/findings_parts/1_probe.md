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
