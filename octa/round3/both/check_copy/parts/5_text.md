## 5. The text is the code, for order A

`spec_steps_probe.md` against `field.py` (from `net.finish()` to the `return`), `wire.py` (read in full), `beds.py`
(`Net.finish`, the parameter blocks), and for the bed what its call is handed and hands back (from the call, from short
searches of single lines, and from running it under my hooks). I did not open `nfl.py` or `assemble.py` beyond single
lines found by `grep`.

**Sentences that the code bears** (each tested or read):

| sentence of the text | how checked | result |
|---|---|---|
| "a piece of the bed is every piece that `nfl.lay` made: capillaries and joins (bed 0, role 9), links (bed 4, role 11), ties (bed 4, role 1 or 2)" | what the call appends, by label, 3 mm, 4 mm, 6 mm fields and a nerve head | borne |
| step 8, `net.finish`: of two vessels between the same two nodes the first stays; a vessel from a node to itself goes; nothing of the bed exists yet | read (`beds.py`); hook: no piece with role 9 or 11 or label bed 0 before the removal | borne |
| the removal: the rule of the tree of blocks with the bound 1.0 mm; a wider dead branch is left standing and flagged per piece | read; the flag tested with a low bound (the test below the tables) | borne |
| order after, 9: "its graph is every piece that is not drawn … every piece may go; `stays` is empty" | the masks handed to the decision, every build under A | borne |
| "then the ties of bare terminals, on what the removal left"; "then the bed" | the order of the three calls, caught by the hooks: removal, ties, bed, in every build under A | borne |
| the ties: a bare tip gets one vessel to the nearest node on which a piece still stands, superficial bed within 0.08 mm, else intermediate, else deep, else it stays bare | read (`wire.tie_bare_tips`) | borne |
| "the bed's ties of bare tips take the tips that the pattern's ties left bare" | the pattern's count of tips left bare against the bed's count of bare tips: equal in 14 of 19 builds under A (e.g. 3 = 3); in the 5 whose built box reaches the nerve head the bed counts fewer (4 to 16 where the pattern left 14 to 26): the line that counts leaves out the tips in `roots_used` (by its name the tips that the bed's ties on the nerve head already used; I did not read further). Eye 6804 at 4 mm, counted from the list: all 23 tips that the pattern left bare are ends of drawn pieces, none lies in what is saved (the nearest 0.48 mm outside), 10 lie in the pad beyond the built box | borne; the text does not say that the bed's ties on the head come first |
| "it changes no piece of another bed" | every older row and node the same bytes after the call, every build | borne |
| 10: "with `revive` False no link lands on a node of a vessel that is flagged, and no flagged piece is handed to the ears" | the two lines that read the switch (found by `grep`), and the test below the tables | borne |
| "with the bound 1.0 mm a flagged piece … was not seen"; "the switch decides something only where a dead branch is wider than 1.0 mm" | 0 flagged pieces in the whole built box of every field under A that I built; eye 6931 at 3 mm built with `revive` on: the same bytes as with it off | borne |
| 11: "the last peel finds nothing to take" | COUNTED: no node that is not drawn carries exactly one piece anywhere in the built box at the end of `field.build`, every build under A; my own peel takes 0 pieces | borne, and stronger than the text says |
| the tables: "what hangs on one node that is not of a drawn vessel goes … then the cut to what is saved" | the lines of the peel found by `grep` (`loose = (degree == 1) & ~of_tree`); the order, by the files: in two saved networks every node that is not drawn and has one piece (564; 1,344) lies within 0.009 mm of the cut of the save box, so the cut is made after the peel | borne |
| "every draw is a hash; the probe adds none; no pressure and no flow is read" | the probe's own lines, all read | borne |


**The test of `revive` and of the flag** (`code/cc_revive.py`; eye 6929, 3 mm, order A with the bound of the removal
lowered to 0.2 mm, so that dead parts are left standing; the bed with `revive` off and on). With the bound 1.0 mm no
piece is flagged in any field, so neither the sentence nor the probe's own line that sets `net.left_on_no_way` after the
mended removal can be seen at work there.

| | flagged by the removal | on no way by my own count, on the graph that the removal left | flagged and on a way / on no way and not flagged | link pieces of the bed that land on a node of a flagged piece | flagged pieces handed to the ears (the bed's record) |
|---|---|---|---|---|---|
| `revive` off | 1,839 pieces, 18.596 mm (= the removal's record) | 1,839 | 0 / 0 | 0 of 24,322 | 0 |
| `revive` on | 1,839 | 1,839 | 0 / 0 | 27 of 24,415 | 1,839, of which 314 (3.2 mm) brought onto an ear |

The flag is on exactly the pieces that lie on no way (the probe's line is right), with `revive` off the bed touches none
of them, and the test can fail: with `revive` on it does.

**Sentences that the code does not bear, or bears only in part:**

1. "The two flags that the probe carries per piece are kept in step with every change of the list of pieces." Not so
   under order A for `bed0_made` (the stage's own addendum says it: 253,428 flags for 325,747 pieces on eye 6929). And
   a third per-piece array, the removal's `net.mended`, is never extended either; the tables pad it with 0 and so rely
   on "what is appended comes last".
2. "Order after: a part that is dead only because the built box ends lies within the bound (1.0 mm) of the edge of the
   built box and goes; in a larger field it stands." True for the parts that go. The code has a second case that the text
   does not name: a piece that is dead only because the box ends and whose branch is WIDER than the bound is left
   standing and FLAGGED, wherever it lies, also inside what is saved, and with `revive` off the bed does not land on it
   while in a larger field it would. That reach has no bound in the text or in the code. Measured: none of 84 lines cut through
   the 6 mm fields of three eyes left such a part (section 3).
3. "What a builder of the package needs, order after: … the request to the bed carries that flag, the nodes of the
   superficial bed as written, the lumens …, the drawn pieces with their tips, and which tips are bare after the
   pattern's ties." The call hands the bed more and other things: the WHOLE list of pieces and nodes (all beds, the
   ties), the eye and its key, every parameter, the built box AND the save box, the number of drawn nodes, which drawn
   nodes are tips, and the superficial bed's node table as growth made it (`bed_nodes["svp"]`, with the lean of its
   nodes; growth's table, not what the removal left). Which tips are bare is not handed over; the bed works it out from
   the pieces. And the bed hands back more than "pieces with role, bed and kind": new nodes with depth and `warp`, eleven
   columns per piece (`unit`, `before`, `after`, `side`, `strand` among them), a higher `net.strands`, the flag
   `left_on_no_way` made longer, and its record.
4. The step numbers 8, 9, 10 are the removal stage's; specification version 3 numbers the same steps otherwise (the
   addendum says so). A builder should go by the names.

**What the code does under order A and the text does not say** (a builder who wants the probe's bytes needs each):

1. *The names of vessels.* The tables name an unnamed piece `net.strands` + its row in the list of the built box.
   `nfl.lay` raises `net.strands` by the number of its own vessels (36,052 -> 43,458 on eye 6929), so under order A the
   column `link` of every unnamed piece of the OTHER beds moves with the number of vessels the bed made anywhere in the
   built box. The column is no property of the tissue: with a halo of 1.5 mm the node table of eye 6931 has the same
   bytes and the segment table another md5, with every piece, lumen and label the same. Reference networks compared by
   bytes must be built with the same halo, and a comparison of tissue must leave `link` out.
2. *The removal runs its decision twice in every build*: once on the built box, once on a box 0.3 mm smaller
   (`prune_check_shrink`), for a record (`what_is_saved_decided_otherwise_with_a_box_smaller_by_mm`, 0 pieces in every
   build of mine with the default halo). It costs a second tree of blocks.
3. *The record of the removal* says `reach_mm` 0.5 while the bound that decides is `wide_reach_mm` 1.0 (0.5 only sorts
   what is taken into "as the prototype takes them" and "on a wider branch"); under A it carries
   `bed0_in_the_graph: {"pieces_of_the_mended_bed": 0}`; the description gets `growth.bed0` (bed, order, revive).
4. *What a branch is*: the block of a piece with all that hangs on it, its width the diagonal of its box in the plane of
   the nodes as built, `<=` the bound; a way may pass through a place on a drawn vessel (section 1). The text sends the
   reader to the removal stage's text for the rule; the removal's judge found one sentence of that text not to be the
   code (a strand with a free end widens the branch it hangs on).
5. *The ties of bare terminals*: "a piece still stands" is read once, before any tie is made (a node that carries only a
   tie made in the same pass is no target; two tips may take the same node); of equal distances (rounded to 1e-9 mm) the
   smaller x, then y; the tie runs from an arterial tip to the bed and from the bed to a venous tip; labels: superficial
   bed -> role 1 or 2 with the label of the superficial bed, intermediate and deep -> role 6 or 7 with the label "between
   beds"; lumen = half the capillary lumen times `a1` or `v1`; no name, no unit; the intermediate bed is looked up under
   the name `icp2`; the drawn role is written as the number 0 in this function, not passed. The tips are the drawn nodes
   without a child in the plan, in the whole built box.
6. *The bed is never passed through `net.finish`*: nothing takes a doubled vessel out among the bed's pieces. In every
   build each appended piece has at least one new node, so none doubles an older piece.
