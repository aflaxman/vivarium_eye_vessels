## 8. The amended text against the code, item by item

Read whole: `build/spec_3_6_amended.md` (544 lines) and `proto/nfl.py` (1,760 lines; md5 51768745..., the one the text
names), `PARAMS["nfl"]` in `proto/beds.py`, `proto/hashing.py`, the call in `proto/field.py`, and the two functions of the
pattern that decide what the bed's rule can promise (`wire.prune_dead`, `assemble.tables`). Every number of the text is the
number in `beds.py`: of the 56 entries of `PARAMS["nfl"]`, 54 are named in the text with the value in force (held one by
one by a script; none differs), and two (`ear_first`, `wall_end_back`) belong to switches that are off.

**Would a builder with the text alone arrive at these networks? In substance yes, byte for byte no.** The rule that the
text describes is the rule the code works: I found no step of the code that the text leaves out and no step of the text
that the code does not do. But two statements of the text are not what the code does, and seven things that decide bytes
are not said. Each is small; together they mean that a port made from the text will not pass a reference test against
these networks until the text is completed from the code.

| # | item of the text | the text says | the code does | which one the networks follow | what it changes |
|---|---|---|---|---|---|
| T1 | 1.2, 1.3, 1.5c: priority | "its priority is the 64-bit number hash_u64(...)"; "the one of higher priority" | the LARGER number is the higher priority (`no_two_side_by_side`: `priority[a] > priority[b]`; `_near_a_higher_capillary`: the piece of the smaller number goes) | the code | not said in the text. The other reading gives another bed altogether |
| T2 | 1.8, item 5: a join that a tie would pass | "as in 1.7, item 4, with the lumen of the tie taken as 1.35 w": axes nearer than 2.35 w + g | axes nearer than 2 w + g (`lay`, the two lines after "a join that a tie would pass is not made": `2 * widest + gap`); the tie is taken 1.35 w wide only against links and against vessels of other beds | the code | TEXT AND CODE DIFFER. Built as the text has it (a PROBE, section 8.1): the head changes |
| T3 | 1.10, item 3: a node on several new ears of one saying | "an ear that hangs on no other bed first, then the least debt, then the least witness length" | one number orders the ears: 8 for "hangs on another bed" + the debt + a thousandth of the witness length (`_ears`: `rank = np.where(on_bed, 8.0, 0.0) + owe + 1e-3 * wit`). An ear with a debt larger by less than a thousandth of the difference of the witness lengths comes first | the code | TEXT AND CODE DIFFER in a corner. Built as the text has it (a PROBE, section 8.1) |
| T4 | 1.8, last paragraph; 1.11: how a tie is laid | "in pieces of at most 10 um, the depth changing last" | `straight(..., depth_last=True)`: the number of pieces is ceil(straight length in space / 10 um - 1e-9), the inner points lie evenly along the line in the plane, and the depth stays at the root's depth and goes to the place's depth over the last min(length in the plane, max(20 um, 2 x the difference of depth)) of the way, by a smoothstep | the code | not said. The inner points of every tie, and so the tests of every tie against lumens, cannot be built from the text |
| T5 | 1.12: the name of a piece, "n its number along the join, link or tie" | no start, no direction | n counts from 0; a join and a link from the bed's own point (origin, link point), a tie and the tie of a tip from the node of the DRAWN vessel, although the tie is named by the point it ends on | the code | not said. Another count gives another lumen to every join, link and tie |
| T6 | 1.12: "the normal quantile of the mixed least name" | "mixed" | `H.normal(H.mix(least name))`: the finaliser of splitmix64 applied once more to the least of the 64-bit names, then the quantile of the upper 53 bits clipped to (2^-53, 1 - 2^-53) | the code | to be said with 6.1; "mixed" alone is not a function |
| T7 | 1.5b: a vessel of another bed "as those are written ... a piece of the pattern that is written with a swing counts 0.16 of its length wider" | which pieces | a piece of the superficial bed or between beds LONGER THAN 12.5 um (the pattern's `piece`), which `assemble.courses` cuts: its radius is taken 0.16 x its length in the plane wider and it is cut into parts of at most 12.5 um for the test (`standing_interface`) | the code | not said which pieces |
| T8 | 1.9, 1.10: places of nodes of other beds | "each with its place as written (with the waviness)" for the landing; "the cell of 1 um of the foot" for the hashed number of a foot | the landing is sought and the link laid at the WRITTEN place (with the waviness); the hashed number of a foot (1.10) and the distance of a node from the junctions of its vessel (1.9, `link_keep`) are taken at the place of the node in the graph, WITHOUT the waviness | the code | not said. It decides ties between feet only where two ways are equal to a picometre, and landings within nanometres of 15 um from a junction: rare, but bytes |
| T9 | 1.11: what a free point is, and what is in the way of the tie of a tip | "neither a link point, nor the origin or landing of a join, nor the place of a tie that was made"; "no capillary of the bed ... no link that was made, no tie of a place"; "a tie that would pass a join is not laid" | a point is in use when it is a link point or the origin of a join WHETHER OR NOT a link or a join was found or made there, or the landing of a join LAID BEFORE THE EARS; in the way are all capillary pieces laid before the ears (made or not), all ties of places laid (made or not), the links that were made, and all joins laid before the ears (`lay`: `in_use`, `own_cap`, `tie_lumens`, `own`) | the code | the text says "made" for links only and leaves the rest open; the natural reading (what stands) gives other ties of tips |
| T10 | 1.5: "every other end is where the capillary or its sheet ends" | - | an end beside a part that was too short (1.5d) is such an end too: it is neither a wall end nor a gap end and takes a link | the code | wording; the behaviour follows from the definitions |
| T11 | 1.8, item 2: the place without a pair | "inner when ... the next point of the part is no nearer to the centre" | for the first place of a stretch "no nearer" (>=), for the last place "farther" (>) | the code | equal distances only: no network I built can tell |
| T12 | 1.8, item 3: "1.5 r_root + 20 um" | the radius of the root | the radius of the first drawn piece (the a ends before the b ends, in the order of the pieces) that has the node; at a branching of the drawn vessel that is not the widest | the code | not said |
| T13 | section 4, need 1 against 1.10 | section 4: "per piece of `pieces` one truth value (`on_a_way`)", `pieces` being the superficial bed | 1.10 and the code: EVERY piece that is not drawn and was left standing on no way, of any bed and between beds, is a piece of the graph of the ears (`left_standing`), and a node is a foot where any vessel on a way stands at it | the code, and section 1.10 of the text | the interface as section 4 words it cannot feed 1.10 |

Said in the text and the same in the code, checked line by line (no difference found): 1.1 (sheets, the amount asked, the
depth with its blend and limits, the fibre axis: `Model`); 1.2 (lattice, jitter, the keeping draw, length, gap, priority;
streams 51040 to 51043: `starting_places`); 1.3 (the clash rule, three passes, the padded box of 2.1 mm: `no_two_side_by_side`,
`lay`); 1.4 (tracing, the wander: `H.Noise` with 24 waves, components (0, k, 0..2), moved to the left of the axis before
every test); 1.5a to d (`Walls.hit` with both tests, `Lumens.hit`, `_near_a_higher_capillary` among the pieces that clear a
and b, `_without_short_runs`); 1.6 (link points every 30 half steps, join steps every 7 steps from a hashed first, origins,
reserved points); 1.7, items 1 to 7 (the 40 nearest points of the sheet, the hashed shift of 0 to 4 points to a hashed
side, the reserved landing, the three tests, the rule of 40 um in the order of the names, one join per landing, crossing
joins in one step); 1.8, items 1 to 4 (places, pairs, the search among 48 ends, which root is taken); 1.9, items 1 to 3
(12 landings tried, touching links in one step, a link through a join); 1.10 (the graph, the feet with their kinds and
hashed numbers, the weights, items 1 and 2 with witness length and debt); 1.11 (the order of the tips, 16 points tried,
the debt of a point, one tip per point); 1.12 (roles, beds, kinds, lumens of capillaries, joins, links and ties, no
waviness); 1.13 (the record and the check).

**The order of 1.0** is the order of `lay`. **"No later step changes an earlier one except where the text says 'is not
made'"** holds in the code.

**What the text does not say about the pattern, and has to** (found reading `assemble.py`, which is the pattern's and was not
changed in this stage): when the tables are written, every vessel that is not drawn and ends blind is peeled back to its
junction, over the whole built box and without a bound (`assemble.tables`, "no vessel of a bed ends blind"). So (a) "0
blind ends" is true of every network of this prototype whatever the bed does, and is no merit of the ears by itself (the
ears' merit is that nothing of the bed is ON NO WAY, which the peel would not mend: a dead loop has no blind end); (b) the
"later step of the pattern" that takes out the 15 pieces of eye 6005 is this peel; (c) the pattern has an unbounded step
after the bed, which the reach of section 3 of the text does not count (it removes only what hangs on one node, and no
build showed it reach what is saved; but it is there).

**The check of 1.13 is weaker than its name.** `_check_ways` ties every node of the field at which a vessel on a way stands
to BOTH the arterial and the venous side. A part of the bed that hangs on the superficial bed by two links is therefore
"on a way" by the check wherever the two links land, also on one vessel; it can only find a part that hangs by ONE foot.
That is the rule of the round (an ear between two different nodes of what lies on a way lies on a way), so the check is
not wrong; but "0 pieces off a way in every build" is a statement about the bed's own graph, and the statement about the
whole network is the judges' row and mine (section 3), which read the tables.

### 8.1 The two differences, built as the text has them (a PROBE, no model)

`build/probe_text/proto`: the builder's prototype with three lines of `nfl.py` changed (the diff is in the log at 06:40):
the lumen of a tie against a join 1.35 w as in 1.8, item 5, and the ears through a node ordered strictly as 1.10, item 3
says.

| field | both statements as the text has them (`build/probe_text`) | only the order of the ears as the text has it (`build/probe_text3`) |
|---|---|---|
| eye 6001, 3 mm at the fovea | the delivered bytes | - |
| eye 6002, 3 mm at the fovea | the delivered bytes | - |
| eye 6005, 6 mm at the fovea | - | the delivered bytes |
| eye 6001, disc field | NOT the delivered bytes: 67 pieces of the bed (0.62 mm) are only in the delivered network; 120 pieces of the bed and 41 of ties carry another lumen; 38 pieces of venous ties are only in the delivered one | the delivered bytes |
| eye 6002, disc field | NOT the delivered bytes: 139 pieces of the bed (1.30 mm) only delivered, 15 (0.16 mm) only as the text; 147 pieces of the bed and 60 of ties with another lumen; 29 pieces of ties and 6 of links only delivered | the delivered bytes |

So: **T2 acts and T3 does not, in what I built.** With the tie taken 1.35 w wide against a join, as 1.8 item 5 words
it, more joins on the head are "passed by a tie" and not made, the ears that ran over them fall away, and the lumens of
the vessels they belonged to change with their least name. It touches the nerve head only: a macular field has no tie.
The order of the ears through a node (T3) changed no byte in three fields, a disc field among them; the text and the
code differ there in a corner that these eyes do not reach. Both lines of the text have to be made the code's all the
same: a reference test of the port on a disc field fails with T2 as written, and T3 is a difference waiting for its
eye.

### 8.2 The interface against section 3.6 of specification version 3

**Can the generator be called through `NerveFibreRequest` as that text has it? No.** The builder says so ("the
mapping onto the two classes was not built"), and the builder's list of what is missing is right as far as it goes. Read against
the code, this is the whole list; the entries marked NEW are not in section 4 of the amended text.

*When it is called.* 3.6 calls a generator "at step 8 of 3.0: after the three beds and the vessels between them stand,
before the removal of dead branches". This generator has to run AFTER the removal of dead branches of the other beds and
AFTER the ties of their bare terminals (`field.py`: after `wire.prune_dead` and `wire.tie_bare_tips`), for three readings:
which vessels lie on a way (a foot is a landing on such a vessel), which pieces were left standing on no way (the graph
of the ears), and at which tips of drawn vessels something stands already (1.11). Items 5 and 6 of "what every generator
has to keep" then fall away or change: the bed takes none of the waviness and is written where it stands (item 5 gives a
generator's nodes the share 0.35 and a smooth curve; with either the 4 um to a drawn wall and the 1 um between lumens that
the generator tested are no longer true), and no piece of it can be a blind end or go at step 14 (item 6).

*What the request lacks* (each is read from the graph of the field in the prototype: `net.links`, `net.x/y/z`, `net.warp`,
`net.left_on_no_way`, the argument `tip_node`; I listed every reading of `net` in `nfl.py`: these and no other):

1. For every piece that is not drawn: whether its removal left it standing on no way. NEW in its extent: of ALL beds and
   of the vessels between beds, with the two nodes of each such piece and their places, not of the superficial `pieces`
   alone (T13). And for every node of the graph: whether a vessel that is not drawn and lies on a way stands at it.
2. The pieces of the vessels between beds (their two nodes, lumen radius), and the lumen radius of every piece of the
   superficial bed; `pieces` has a, b and a name of the superficial bed only. Without the pieces between beds a link can
   land on a node from which a vessel dives (the code lets a link land only where two plain capillaries of the superficial
   bed meet AND NOTHING ELSE: `degree == 2` over every piece of the field).
3. Where the nodes of the other beds are written: their places with the waviness, or the waviness field and each node's
   share of it. NEW: in the prototype the bed makes that field itself with `tissue.Noise(seed, stream "warp")`, which
   seeds a generator of numpy with (seed, stream): the one place where the module makes a generator with a state. It is
   the pattern's field, the same in every box, and no choice of the bed is drawn from it; in the package it is
   `tissue.noise`, a hash. The port must hand the places, not let the bed make them again.
4. For the drawn vessels: NEW: the node of the graph at each end of every drawn piece (`Drawn` has "place, depth, radius,
   type, row"; a tie is returned as "own node, node of the graph", so the generator must be given that node); whether the
   vessel ends at that end; whether something that is not drawn stands there.
5. Drawn pieces farther out than the pattern hands them where a field holds the nerve head (section 4.3: 1.38 mm
   against 1.25 mm).
6. NEW: the saved square, for the record only (`save_box`); and the key of the eye AND its seed (the seed only for the
   field of item 3).

*What it does not read:* `plan` (no pathway, no kind or unit of a pathway, no flow, no pressure), `feeding`, `draining`,
and `lean` of `nodes` (read only by the switch `link_sides`, which is off). So the two tables of pathway twigs that 3.6
gives a generator for the nerve head are not used: the root of a tie is the nearest end of ANY drawn piece of the kind
within 0.18 mm, a trunk included (section 7 has what that does on the head: 28 to 44 % of the ties hang on a drawn
vessel wider than 30 um and 6 to 10 % on one wider than 100 um).

*What the return lacks.* `NerveFibreBed` gives every piece of `a`, `b` one role (the radial capillary of bed 0) and lets
`joins` name single ties that the field then lays and cuts. This generator returns three kinds of pieces that it has
tested where they stand: capillaries and joins (bed 0), the pieces of links (bed 4, the role of a capillary between the
nerve fibre bed and the superficial bed, 60 um long in space, in pieces of 10 um) and the pieces of ties (bed 4, kind
artery or vein). The return needs a role, a bed and a kind PER PIECE, and a way to say "written where it stands, not
cut again" (`before` = the piece's own first node and `after` = -1 in the prototype's graph is how the prototype says
it to `assemble.courses`; the text of section 4 says "-1 everywhere", which is not what the code hands: T14 below).
`reach` is one number in 3.6; this generator has two (0.84 mm for what it reads of other beds, 1.38 mm for drawn
vessels on the head).

| # | item | the text says | the code does |
|---|---|---|---|
| T14 | section 4, "what it returns": `before`, `after` | "-1 everywhere" | `before` = the piece's own first node for every piece, `after` = -1 (`lay`: `add = dict(..., before=fa, after=-1)`), so that `assemble.courses` writes the last piece of a link on its straight line. Whoever maps the return has to know that the last piece of a link ends on a node that DOES take the waviness |

*What would have to change in 3.6, in one list:* the call behind the removal and the ties of bare terminals; the request
with items 1 to 6; the return with a role, bed and kind per piece and "no waviness, no cut"; `reach` as two numbers or as
the larger; items 4, 5 and 6 of "what every generator has to keep" reworded; and a decision on whether a tie on the nerve
head may hang on any drawn vessel or only on the pathway twigs of `feeding` and `draining`.
