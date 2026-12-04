## 4. The interface: how the generator is called, what it reads, what it returns

In the prototype the bed is one call, `nfl.lay(net, seed, key, eye, p, box, save_box, tree_nodes, tip_node, bed1)`, which
reads the graph of the field through four small readers (`drawn_interface`, `standing_interface`, `left_standing`,
`Model`) and writes its pieces into the graph. Behind the interface of 3.6 (`Callable[[NerveFibreRequest],
NerveFibreBed]`) it is the same function with the readers fed from the request. What follows says, field by field, what
is read and returned, and what the interface of version 3 does not carry yet. THE MAPPING ONTO THE TWO CLASSES WAS NOT
BUILT IN THIS STAGE: the prototype writes into the graph of the field, and the two classes exist in the specification
only. What was built and measured is the rule and what it reads.

**When it is called.** After the three beds and the vessels between them stand, AFTER the removal of dead branches of
those beds and after the ties of their bare terminals (3.0 calls a generator at step 8, before the removal). The bed has
to know which vessels of the superficial bed lie on a way from an artery to a vein, because a landing on such a vessel
is what it stands on. Either the call moves behind the removal, or the request carries that knowledge (below). With the
call behind the removal, item 6 of the interface ("a blind end of the bed goes at step 14") has nothing to do: the bed
makes no blind end and no vessel on no way (1.10).

**What it reads of the request.**

| field of `NerveFibreRequest` | read? | what of it |
|---|---|---|
| `key` | yes | every hash (streams 51040 to 51045, 51047, 51050; 51048 and 51049 only with switches that are off) |
| `layers` | yes | thickness of the nerve fibre layer at a place; the contour of the avascular zone; centre and radius of the nerve head; the traits *density* and *density_bed_0*; the fibre axis of 2.1 |
| `plan` | no | no pathway, no kind or unit of a pathway, no flow, no pressure |
| `box` | yes | the built box (starting places are taken on it padded by 2.1 mm; the saved square is read for the record only) |
| `drawn` | yes | every straight piece of a drawn vessel of the box: its two ends (place, depth, node of the graph), the radius of its lumen, artery or vein. Used as walls (1.5a), as lumens that a join, a link or a tie may not pass, and its ends as roots of ties (1.8) |
| `nodes` | yes | the nodes of the superficial bed: node, x, y, depth. `lean` is read only with `link_sides` (off) |
| `pieces` | yes | the pieces of the superficial bed: a, b |
| `feeding`, `draining` | no | the root of a tie is the nearest end of any drawn piece of the kind on or near the head (1.8, item 3); no pathway vessel is preferred |
| `lumen` | yes | the capillary lumen of the eye (the widest capillary is 1.45 x half of it) |
| `params` | yes | `PARAMS["nfl"]`; the waviness (`warp_um`, `warp_lengths`) to know where a node of another bed is written; `a1`, `v1` for the lumen of a tie |

**What it needs and the request of version 3 does not carry** (each is read from the graph of the field in the
prototype):

1. *Which vessels of the superficial bed lie on a way*, after the removal: per piece of `pieces` one truth value
   (`on_a_way`), false for a piece that the removal left standing although it lies on no way (the pattern leaves a dead
   branch wider than its bound, 6.2). A landing on a false piece is no foot (1.10), and the bed may bring it onto a way.
2. *Where a node of another bed is written*: the places of `nodes` with the waviness applied, or per node its share of
   the waviness (the prototype's `net.warp`). The bed asks its lumen tests where the vessels are written.
3. *The lumens in the way*: for every piece of the superficial bed AND of the vessels between beds: its two nodes, its
   lumen radius, and whether it is a plain capillary of the bed (a link lands only on a node where two plain capillaries
   of the superficial bed meet and nothing else). `pieces` has the superficial bed only and no radius. (A port that has
   no lumens at that step can hand the widest capillary lumen for every such piece; that was not measured.)
4. *Tips*: per node of a drawn vessel whether the vessel ends there (it follows from the drawn table) and whether a
   vessel that is not drawn stands at it (after the ties of bare terminals).
5. *Drawn pieces 0.40 mm beyond the built box* where a field holds the nerve head; the pattern hands 0.25 mm (section 3).

**What it returns** (`NerveFibreBed`).

- `x`, `y`, `depth`: its own nodes: the points of the capillaries that lie on ears, and the inner points of joins, links
  and ties (pieces of at most 10 um).
- `a`, `b`, `radius`, `name`: its pieces between own nodes; `name` is the piece's name of 1.12 (uint64).
- `before`, `after`: -1 everywhere. A point of the bed is written where it stands and a piece is a straight line.
  THE BED TAKES NONE OF THE WAVINESS (item 5 of the interface gives a generator's nodes the share 0.35): its clearances
  (4 um to a drawn wall, 1 um between lumens) are asked where the points stand.
- `joins`: one row for the last piece of every link (own node, node of the superficial bed; role: capillary between beds,
  bed 4) and for the first piece of every tie (own node, node of a drawn vessel; the role of a tie to a drawn artery or
  vein). It never asks for a piece of the superficial bed to be cut (`piece` and `share` are not used).
- What the return of version 3 cannot say: the inner pieces of a link are capillaries between beds (bed 4) and the inner
  pieces of a tie belong to the tie, but the interface gives every piece of `a`, `b` the role of a radial capillary of
  bed 0 (item 4). The port needs one role (and bed, kind) per piece, or it has to lay a link and a tie itself as the
  straight line that the generator tested (a link: straight in space; a tie: the depth changing last).
- `reach`: 0.84 mm for what it reads of the other beds (section 3); it reads drawn vessels farther (1.38 mm).
- `record`: 1.13.

**What every generator has to keep (the six items of 3.6), held against this one.** (1) A function of the request,
every choice a hash of names of the tissue, no generator of random numbers: yes. (2) The same in every box that holds the
saved square with the reach to spare; the reach at most the halo less 0.15 mm: 0.84 mm for the other beds; measured in
section 3. (3) It adds and ties, removes nothing, moves nothing: yes; it cuts no piece. (4) Roles: as above. (5) The
waviness and the smooth course: not for this bed (above). (6) The removal: needs the order above.

**What the rule of sides would need** (item 5 of this stage; measured, not kept): `lean` of `nodes`, which the request
has.
