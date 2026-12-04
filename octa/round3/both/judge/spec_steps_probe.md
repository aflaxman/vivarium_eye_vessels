# The last steps of a field with both mends, under each order: the text of the judge's probe

Written 4 December 2026 from the code of `octa/round3/both/judge/proto/` (`field.build` from `net.finish()` to its
`return`; `wire.prune_dead`, `wire.prune_dead_as_delivered`, `wire._decide`, `wire.tree_of_blocks`,
`wire.tie_bare_tips`, `wire._bed0_record`; `nfl.lay`, `nfl.standing_interface`, `nfl.left_standing`, `nfl._tip_ties`;
`assemble.tables`; the last block of `beds.PARAMS`). THIS IS A PROBE OF THE JUDGE'S OWN: no builder's copy exists, nobody
has checked this text against the code but its writer, and no number in it was set by me: every number is the removal
stage's (`octa/round3/dead/build/spec_step11_amended.md`) or the mended bed's (`octa/round3/nfl2/build/spec_3_6_amended.md`),
and those two texts stay the texts of the two rules. What follows says only how the two rules stand together.

Names: the specification's steps of section 3.0 as the removal stage amended them (8: doubled vessels; 9: the removal,
then the ties of bare terminals; 10: the bed of the nerve fibre layer). "The bed" is the bed of the nerve fibre layer
(bed 0) by rule 3.6 as mended. "A piece of the bed" is every piece that `nfl.lay` made: its capillaries and joins
(label bed 0, role 9), its links to the superficial bed (label "between beds" = bed 4, role 11), its ties on the nerve
head and its ties of bare tips (bed 4, role 1 or 2 = A1 or V1, kind artery or vein).

## What is the same under both orders

- **Step 8** (`net.finish`): of two vessels between the same two nodes the one made first stays; a vessel from a node
  to itself goes. Nothing of the bed exists yet.
- **The removal** (3.2, step 11 as amended): the rule of the tree of blocks with the bound `dead_wide_reach` = 1.0 mm
  (`dead_wide` "remove"); a dead branch wider than the bound is left standing and flagged per piece
  (`net.left_on_no_way`). The probe sets this flag in the mended removal too (the mended bed's stage set it in the
  delivered function only).
- **The ties of bare terminals** (5.2, item 4; `wire.tie_bare_tips`): a tip of a drawn vessel at which no piece stands
  that is not drawn gets one vessel to the nearest node on which a piece still stands, of the superficial bed within
  `tip_tie_reach` = 0.08 mm in the plane, else of the intermediate bed, else of the deep bed; else it stays bare. "A
  piece that is not drawn" includes a piece of the bed: a tip that the bed has tied is not bare.
- **The bed** (3.6 as amended; `nfl.lay`) reads: the layer model and the traits of the eye; the drawn vessels as
  pieces with their tips (`drawn_interface`); the superficial bed as it stands when the bed is laid
  (`standing_interface`: the nodes on its capillaries where they are written, their depth, whether a link may land,
  whether their vessel is flagged as left standing; the lumens of the superficial bed and of the vessels between beds,
  which a link must not pass); the pieces flagged as left standing (`left_standing`). It changes no piece of another bed.
- **The tables** (`assemble.tables`): what hangs on one node that is not of a drawn vessel goes, back to its junction,
  again and again (the last peel; no bound); then the cut to what is saved.
- Every draw is a hash, as in the two stages; the probe adds none. No pressure and no flow is read. The two flags that
  the probe carries per piece (`left_on_no_way`, `bed0_made`) are kept in step with every change of the list of pieces.

## Order AFTER (`bed0_order: "after"`; in the tables below: A). The plan so far.

9. The removal. Its graph is every piece that is not drawn: the three grown beds, the vessels between a terminal and
   its places, the capillaries between beds. No piece of the bed exists. Every piece may go; `stays` is empty.
   Then the ties of bare terminals, on what the removal left.
10. The bed, on what stands. With `nfl.revive` = False (the probe's default; the mended bed's stage had True): no link
    lands on a node of a vessel that is flagged as left standing, and no flagged piece is handed to the ears. (With
    the bound 1.0 mm a flagged piece in what is saved was not seen in any field built here; the switch decides
    something only where a dead branch is wider than 1.0 mm.) The bed's ties of bare tips take the tips that the
    pattern's ties left bare.
11. Tables. The last peel finds nothing to take in the fields built here (not counted piece by piece: see findings).

## Order FIRST (`bed0_order: "first"`; F with `bed0_in_graph: "stays"`, G with `"may_go"`)

9'. The bed, when the three grown beds stand and `net.finish` has run. No removal has run: no piece is flagged
    (`net.left_on_no_way` does not exist), every vessel of the superficial bed that growth left can be a landing, and
    `revive` has no meaning. The bed's ties of bare tips are made now: a tip is bare when growth left nothing at it
    (the pattern's ties of bare terminals are not made yet). Every piece that the bed makes is flagged (`net.bed0_made`).
10'. The removal, with the bed in its graph. The graph is every piece that is not drawn, the pieces of the bed among
    them. The junctions, the blocks, the live block and the box of a branch are those of this graph: the box of a dead
    branch holds the pieces of the bed that are in it.
    - **F** (`stays`): the pieces of the bed never go (`stays` = the flagged pieces, and every piece with the label
      bed 0); every other piece may go. This is the delivered pattern's rule for round 1's bed, with the flag in place
      of the label because the bed's links and ties do not carry the label bed 0.
    - **G** (`may_go`): the pieces of the bed are decided like every other piece: on no way and on a branch of at
      most 1.0 mm, they go. (A piece of ROUND 1's bed, which has the label bed 0 and no flag, would still stay.)
    The record of the removal has one entry more, `bed0_in_the_graph`: the pieces of the bed and their length; how
    many of them the removal took (G); how many of the bed and of the other beds lie on no way once the removal has
    run, by the same rule without a bound on the graph of what is left, with the widest branch; each also for what is
    saved. Nothing is decided by it. The share "taken out of the length not drawn" is taken of what may go: under F
    the bed is not in that length, under G it is.
    Then the ties of bare terminals, on what the removal left (a tip that the bed tied in step 9' is not bare).
11'. Tables. Under F the last peel takes the blind ends that the removal left of the bed; a part of the bed that has
    no free end (an island, a loop on one node) it cannot take, and it has no bound.

## The decisions that laying the bed first needed (each is the probe's; a builder may decide otherwise)

1. **On what the bed is laid**: on the grown superficial bed, dead parts and all. Alternative: a removal without the
   bed first, the bed on what stands, then a second removal with the bed in the graph (two passes). Not built.
2. **Which pieces count as the bed in the removal**: all that `nfl.lay` made, by a flag. Alternative: the label bed 0
   (capillaries and joins stay, links and ties may go). Not built.
3. **Whether they may go**: F no, G yes. F is "as round 1's bed did"; G is what keeps rule A4 (findings, section 2).
4. **The order of the two kinds of tip ties**: the bed's come first because they are made inside `nfl.lay`.
   Alternatives: `nfl.tip_ties: "none"` under this order (then the bed takes no tip and a tip that the pattern's
   0.08 mm does not reach stays bare), or the bed's tip ties taken out of `nfl.lay` and made last. Not built.
5. **The box of a branch** holds the bed's pieces in it. Alternative: the boxes of the three beds only. Not built.
6. **What is left of the bed on no way** is left to the last peel (F) or goes by the bound (G).
7. **The lumen of a vessel of the bed** is the one it got when laid (a hash of the least name of its pieces as laid);
   the removal may shorten the vessel afterwards (G) and the lumen stays. Alternative: lumens after the removal.
8. **The bed's own check of ways** (`check_ways`, a record) runs when the bed is laid and is no statement about the
   end under this order; `bed0_in_the_graph` is.

## The reach, as a sum (neither order has one that holds at the halo of 1.0 mm)

- Order after: a part that is dead only because the built box ends lies within the bound (1.0 mm) of the edge of the
  built box and goes; in a larger field it stands. The bed, laid afterwards, reads the superficial bed up to its own
  reach (0.84 mm by its builder's sum, which its judge did not accept as a bound) beyond what is saved. 1.0 + 0.84 mm
  is more than the halo. With the delivered bound of 0.5 mm such a part ended at least 0.5 mm outside what is saved;
  with 1.0 mm it can end at the edge of what is saved. So raising the bound took away room that the bed had.
- Order first: the bed reads the grown superficial bed, which near the edge of the built box is not the tissue's
  (growth reaches 0.87 mm by the specification's table, 0.93 mm seen by the removal's builder); then the removal reads
  a graph with the bed in it up to its bound. Again more than the halo.
- What was MEASURED is in the findings (the same tissue in pairs of fields; halos of 0.6 and 1.5 mm against 1.0 mm).

## What a builder of the package needs (short; the findings have the reasons)

- Order after: the removal is given `stays` = empty and returns, per piece that is left, "left standing on no way";
  the request to the bed carries that flag (or the bed is given only what stands on a way), the nodes of the
  superficial bed as written, the lumens of the superficial bed and of the vessels between beds, the drawn pieces with
  their tips, and which tips are bare after the pattern's ties. The bed returns pieces with role, bed and kind.
- Order first: the bed is called before the removal with the same request less the flag; it returns its pieces with a
  mark "made by the bed" that does not depend on their label; the removal is given these pieces as part of its graph
  and, by the decision taken, as `stays` or among `may_go`; the removal's record needs the entry for the bed; the
  tip ties of the bed have to be placed (decision 4); the last peel has work again (F).

## One line that builds a field under each order

    J=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/both/judge
    $J/py.sh -c "import assemble as A; A.make(7113, (0.0, 0.0), 3.0, 0.4, prefix='/some/dir/after')"                                   # order after (the defaults)
    $J/py.sh -c "import assemble as A; A.make(7113, (0.0, 0.0), 3.0, 0.4, prefix='/some/dir/first_F', params={'bed0_order': 'first'})"  # order first, the bed stays
    $J/py.sh -c "import assemble as A; A.make(7113, (0.0, 0.0), 3.0, 0.4, prefix='/some/dir/first_G', params={'bed0_order': 'first', 'bed0_in_graph': 'may_go'})"
    $J/py.sh -c "import assemble as A; A.make(7113, (0.0, 0.0), 3.0, 0.4, prefix='/some/dir/delivered', params={'bed0': 'before', 'dead_wide': 'leave'})"

`py.sh` puts the probe, the pinned engine and the interchange kit on the path; an eye that is not in `judge/cache` is
grown first (about 10 s). `code/jb_build.py SEED CX CY SIDE PREFIX PARAMS_JSON [HALO] [--flow]` does the same in one
process and writes a record of the build beside the network.

---

## Addendum of the second agent of the stage (14:17 UTC, 4 December): the text held against the code, sentence by sentence

The first agent of this stage wrote the text above and was cut at about 13:54. I went through it sentence by sentence
against `field.build` (from `net.finish()` to `return`), `wire.prune_dead`, `wire.prune_dead_as_delivered`,
`wire._decide`, `wire.tree_of_blocks`, `wire.tie_bare_tips`, `wire._bed0_record`, `nfl.lay` (its head,
`standing_interface`, `left_standing`, the two places that read `revive`, `_tip_ties`, `_drawn_ends`, the block
that writes the pieces) and `assemble.tables`. I am not independent of the probe: it is this stage's own. Every sentence
above is what the code does, with ONE CORRECTION, and FIVE THINGS THAT THE CODE DOES ARE NOT IN THE TEXT. The step numbers
(8, 9, 10) are those of the removal stage's amendment of section 3.0 (in specification version 3 the same steps are 9, 10
and 8); "5.2, item 4" is the specification's item for the ties of bare terminals (the docstring of `wire.py` still says
item 6).

**Correction.** "The two flags that the probe carries per piece are kept in step with every change of the list of pieces"
holds for `left_on_no_way` and, up to the removal and the pattern's ties, for `bed0_made`. In order AFTER
`bed0_made` is not extended when the bed is laid last: it is then shorter than the list of pieces. Nothing reads it after
that; a port that reads the flag later (a record, a test) has to extend it.

**Not in the text.**

9. **What the bed keeps clear of, and where it may land, is read from the list of pieces as it stands when the bed is
   laid** (`nfl.standing_interface`: the degree of every node over all pieces; the lumens of the superficial bed and of
   the vessels between beds). In order AFTER the pattern's ties of bare tips exist: a node that carries such a tie is no
   landing, and no piece of the bed is laid through such a tie. In order FIRST they do not exist yet: a node that the
   pattern then ties a tip to can be a landing, and the pattern lays its ties afterwards as it always does, without
   looking at any vessel, so nothing keeps such a tie clear of a piece of the bed. Not measured as a count of vessels
   that pass through each other; the wiring rows of the second judge on one field per order are in the findings.
10. **Under F a node of the superficial bed on which only a link of the bed still stands counts as "a node on which a
    piece still stands"** for the pattern's ties (`wire.tie_bare_tips` reads every piece that is not drawn). The pattern
    can then hang a terminal on a link whose own vessel of the superficial bed went. Under G such a link has gone. Not
    counted.
11. **Under F a tip that the bed tied in step 9' can end bare.** The tie is one of the bed's pieces and stays in the
    removal; if what it hung on lies on no way afterwards, the last peel of the tables takes the tail back to the drawn
    node, tie and all, and that peel comes AFTER the pattern's ties, so nobody ties the tip again. SEEN: eye 6701, 6 mm at
    the fovea: a venule of 10.9 um ends bare at (0.079, -1.233) mm in the field proper under F; under A and under G the
    pattern ties it to the superficial bed (three pieces, 20 um). Under G the removal takes the tail BEFORE the pattern's
    ties, and the tip is bare when they are made. (The same tip is bare in the 3 mm and the 4 mm field of that eye
    under F.)
12. **The name of a vessel of the bed and the bed's own record are those of the bed as laid.** `links["strand"]` (the
    column `link` of the segments: "the vessel between two junctions") and `growth.nfl` in the description (`made`,
    `ears`, `links`, `tips`, `check_of_ways`, the lengths step by step) are written by `nfl.lay`. In order FIRST
    the removal (G) or the last peel (F) takes pieces of the bed afterwards (0.5 to 10.6 mm in a built box, seen), and
    neither the names nor the record are written again: a name can then stand for a vessel that no longer runs from
    junction to junction, and the record's lengths are more than the tables hold. `wiring.bed0_in_the_graph` says how
    much went.
13. **The removal's record is made before the pattern's ties**, so `bed0_in_the_graph` ("of the bed on no way after the
    removal") does not see a tail that such a tie brings back onto a way (10 above), nor the tip of 11.

**The alternative of decision 1 is order AFTER.** "A removal without the bed, the bed on what stands, then a second
removal with the bed in the graph" leaves the second removal nothing to do wherever the bed's rule of ears holds (every
piece that the bed makes lies on a way when it is made): two passes are order AFTER with a check. It is no third order.

**Decision 4, a variant that was built** (the findings have the numbers): `{"bed0_order": "first", "bed0_in_graph":
"may_go", "nfl": {"tip_ties": "head"}}` (called H): the bed takes no tip off the nerve head, the pattern's ties come
first for every tip of a macular field, and a tip that the pattern's 0.08 mm does not reach stays bare. Built on the
4 mm field of eyes 6803 and 7115: the pattern ties 74 of 86 and 68 of 71 bare tips (order after: 80 of 107 and 68 of 72;
G: 32 of 44 and 39 of 42 after the bed took 50 and 29), no tip is bare in a field proper and nothing lies on no way.
Moving the bed's tip ties behind the pattern's needs `nfl.lay` cut in two and was not built.

**Which of F and G.** F does not keep rule A4: islands of the bed in the field proper (eyes 6803, 6928 and 6702) and the
bare tip of 11. G keeps it in every field built. If the bed is laid first, the bed's pieces have to be among what may go,
and then the flag "made by the bed" decides nothing in the removal: every piece that is not drawn is in its graph and
may go; the line `stays = (bed == 0)` of the delivered removal goes.

**The last peel, counted**: under order after and under G it takes nothing (eye 6803 at 4 mm, eye 7113 at 6 mm, eye 7114
at the nerve head); under F 265 pieces in 54 rounds (eye 6803 at 4 mm).

**`revive` under order after**: with the bound 1.0 mm it changes no byte where nothing is left standing (eye 6803 at 4 mm);
where a dead part wider than the bound stands in the halo (eye 6916 at 6 mm, 1.91 mm) the bed lands on it with `revive`
on and makes 122 pieces more in the built box, none in what is saved; the segment table of what is saved then has
another md5 with the same rows and lengths (the names of vessels are numbered through the built box; I did not look which
column differs).

**The lines that build a field** (the last section of the first agent's text): the first and the third were run by me as
they are written (eye 7113, 3 mm, a process with a hash seed left to chance): "order after" gives the node table and the
segment table of the queue's build of that field to the byte; "first_G" gives the node table of the queue's F build (G
and F have the same nodes there) and its own segment table. The queues and my jobs built every other field through
`code/jb_build.py`, which makes the same call of `assemble.make`.
