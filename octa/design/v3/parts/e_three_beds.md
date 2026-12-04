
### 3.2 Superficial, intermediate and deep bed: what each is given, step by step

Steps 1 to 9 are functions of `fields.BedFields`; the others are in `places` and
`capillaries`. E is the key of the eye. A noise "of a to b mm (stream s, component c)" is
`tissue.noise` of `tissue.waves(K, s, (a, b), component=c)` with the key K that is named, E
where none is. A noise for which no component is named has component 0. No noise of the
pattern is made with `component=None`, which draws the other keys of the layer model (1.1).
R_1, R_2, R_3 are the declared outline and the inner edges of beds 2 and 3, read as lines
(2.4, item 3), and o_b(p) is how far p lies outside R_b.

1. **The rules of the fovea, and where they act.** Everything in this section that reads R_1,
   R_2 or R_3 is a *rule of the fovea*: the barrier of the ring and the chain itself, the dip,
   the pulls along and round the edges, the inner edges of the deeper beds with their rims, and
   the end of a sleeve before the ring. Every one of them is neutral farther than 0.75 mm
   outside the line that it reads. A field applies the rules of the fovea when its built box
   comes nearer to the fovea than rho in both coordinates (|cx| - half < rho and |cy| - half <
   rho, half = side / 2 + margin + halo), with rho = the largest radius of the three polygons
   + 0.75 mm. A field that does not apply them is the same tissue as one that does, because no
   place of its box is touched by them. (The prototype has the constant 1.3 mm for rho. The
   two give the same tissue in every eye whose declared outline stays within 0.55 mm and
   whose deep bed begins within 0.60 mm of the fovea. Of the eyes 6001 to 6003 only the
   first is such an eye: their declared outlines reach 0.39, 0.47 and 0.41 mm and the inner
   edges of their deep beds 0.53, 0.62 and 0.66 mm in the widest direction, so rho is 1.28,
   1.37 and 1.41 mm. In eyes 6002 and 6003, as in every eye with a larger zone, the constant
   lets the pull round the fovea of the deep bed, which reaches 1.32 and 1.36 mm, act in
   one field and not in another; the rule here is the same for both, and it is one of the
   places where the port departs from the code (9.0). No field of the reference test is
   touched by the difference: all three lie at the fovea.) One rule needs more: the
   innermost vessels (3.1, step 9h) are marked only when the fovea itself lies in the built
   box. That is so for every field that saves such a vessel as long as the halo is at least
   the largest radius of R_3 + `ring_depth` (0.08 mm): 0.74 mm in the widest of the three
   eyes, with a halo of 1.0 mm.
2. **The depth of the superficial bed.** z = `Layers.bed_depth(1)`. The sheet is lowered under
   a drawn vessel: with j the nearest node of a drawn piece within 0.08 mm, at the distance d
   in the plane, radius r_j and depth z_j (3.4),

     depth = max(z, z + (z_j + r_j + 0.75 lumen + 2 um - z) x (1 - smoothstep((d - r_j - 4 um) /
     16 um)))

   (`under_gap_um` 2, `under_reach_um` (4, 20); 0.75 lumen is the radius of the widest
   capillary). So a capillary of the superficial bed that meets a vein or a thin twig without
   a place passes under it. Only the nodes of the superficial bed are lowered; a vessel
   between beds runs straight between its ends.
3. **What may not be entered.** A barrier is a depth in a margin (0 outside the margin, 1 and
   more inside what is barred) with the direction out of it. Of several the deepest counts
   (of two equal ones the first named).
   - *The nerve head*: depth (0.98 R_disc + 0.012 - d) / 0.012, d the distance from the centre
     of the disc; out: away from that centre (`vessel_band` = 0.012).
   - *The zone* (bed 1): depth (R_1 + 0.004 - r) / 0.004 in the direction of p (`ring_band`;
     `ring_shift` 1.0): barred from the declared outline inward; out: away from the fovea.
   - *The sleeves of arteries* (bed 1): 3.3. A sleeve is also the **seam** of 3.1.
   - *The inner edge of a deeper bed* (beds 2, 3; this part alone is the **rim** of 3.1):
     depth (R_b + 0.15 band - r) / band + (rough / band) x clip(n, -2, 2), with band =
     `edge_band` (0.020, 0.045), rough = `edge_rough` (0.020, 0.022) and n a noise of 0.06 to
     0.18 mm (stream `edge`, component b - 2): a ragged edge that lies up to 40 um nearer or
     farther from place to place; out: away from the fovea.
   - *The zone, for a deeper bed*: depth (R_1 + `zone_keep_deep` + 0.012 - r) / 0.012,
     `zone_keep_deep` = 0.015: whatever its own ragged edge does, no deeper bed comes nearer
     to the declared outline than 15 um (target D3; set after an eye in which a ragged edge
     lay 11 um inside the outline); out: away from the fovea.
   The inner edge and the zone are parts of a barrier only when the rules of the fovea
   apply.
   The barrier of bed 1 is the deepest of nerve head, sleeves and zone; that of beds 2 and 3
   the deepest of nerve head, inner edge and zone.
4. **The terminal ring** (bed 1; laid before growth, when the rules of the fovea apply). With
   U the perimeter of the polygon of the declared outline (the sum of its sides): n = max(24,
   round(U / 0.010)), with Python's `round`;
   theta_k = -pi + 2 pi (k + 0.5) / n for k = 0 to n - 1; node k stands at the radius
   R_1(theta_k) + `ring_offset` (1.5 um). The nodes within the built box widened by 0.07 mm
   are places of the bed (passing, ports). Between two neighbours k and k + 1 (the last and
   the first too) that both stand runs a fixed capillary of role 8, from node k to node k + 1,
   with the radius 0.5 x lumen
   x `lumen_base` x clip(exp(0.10 x normal(E, ring, floor(k / 6))), 0.62, 1.45): six nodes
   share one lumen (`ring_arc_nodes`). Tips that arrive fuse with the chain; nothing of any
   bed stands inside it. A vessel leaves the ring outward where hash(E, ring, k, 1) < 0.010 /
   `ring_spoke_every` (0.11 mm: one per 110 um of ring): a tip of node k with one free step, at
   the angle theta_k + s x (35 + 35 hash(E, ring, k, 2)) degrees, s = +1 when hash(E, ring, k,
   3) < 0.5 and -1 otherwise (`ring_spoke_lean_deg`). Set on: the offset on target D3; the
   lean and the spacing on eyes 6001 and 6002 by the measurers' bands behind the ring (within
   35 degrees of the radius the vessels stood as spokes: cos^2 to the radius 0.65 in the
   first 30 um where about 0.4 is asked).
5. **How much is asked.** asked_b(p) = L_b(p) x patch_b(p) x dip_b(p), read on the lattice of
   20 um (3.1).
   - patch_b = exp(`density_noise` x clip(n, -2, 2)), `density_noise` = 0.12, n a noise of 0.25
     to 0.7 mm (stream `patch`, component b - 1).
   - dip_1 = 1 - 0.17 x smoothstep((o_1 - 0.03) / 0.24) x (1 - smoothstep((o_1 - 0.27) /
     0.48)) (`foveal_dip` (0.17, 0.03, 0.27, 0.75)): up to 17 % less in a band 0.03 to 0.75 mm
     outside the declared outline, deepest at 0.27 mm; dip_2 = dip_3 = 1. Set on: the
     measurers' rings about the fovea in eye 6001 (a hump of the superficial bed 0.5 to 0.6
     mm from the centre, 22 % over its plateau; the places on the many twigs that end round
     the zone send tips on top of those of the seeds). Measured with it: flat from 400 um
     out (25.1 / 26.4 / 25.8 / 25.0 / 25.6 / 25.6 mm/mm2 in rings to 1.4 mm). Its cost: the
     bed holds together a little less (target H5; eye 6004: 0.919 with the dip, 0.964
     without, by the builders).
   - Every number of this step and of the drive (3.1, step 1) was set with every row of the
     node table drawn. With the drawn table of section 4 the superficial bed fills the room
     that the thin rows leave, and its length has to be set again (4).
6. **The axis** of a bed is a weighted mean of directions whose sign does not matter: for
   parts (u_k, w_k), c = sum w_k (u_kx^2 - u_ky^2), s = sum w_k 2 u_kx u_ky, W = sum w_k; the
   axis has the angle atan2(s, c) / 2 and the coherence clip(hypot(c, s) / max(W, 1e-9) x
   min(W, 1), 0, 1). It is read on the lattice of 20 um. The parts:
   - *the tissue's own orientation* (all beds): with a and b two noises of 0.4 to 1.0 mm
     (stream `axis`, components 2(b - 1) and 2(b - 1) + 1), the direction of the angle
     atan2(b, a) / 2 with the weight `axis_noise` (0.25, 0.35, 0.10) x clip(hypot(a, b), 0, 1);
   - *from artery to vein* (beds 1 and 2): with A the nearest node of a drawn artery and V
     that of a drawn vein, both within `axis_av_reach` = 0.3 mm, g = (p - A) / |p - A| - (p -
     V) / |p - V|: the direction of g with the weight `axis_av` (1.0, 0.5) x |g| / 2;
   - *along the edge of the zone* (bed 1): the direction round the fovea with the weight
     `axis_radial` (0.25) x smoothstep((o_1 - 0.02) / 0.06) x (1 - smoothstep((o_1 - 0.08) /
     0.08)) x clip(0.5 + 0.5 n, 0, 1), n a noise of 0.15 to 0.4 mm (stream `rim`): a pull
     along the edge 20 to 160 um outside it, in places and not all round. No pull to the
     fovea. Set on: hand tracings of the capillaries about the zone, regions 1 to 30 of
     Giarratano's set (its development part; eight of them hold a zone);
   - *round the fovea* (beds 2 and 3): the direction round the fovea with the weight
     `axis_around` (0.3, 0.6) x (1 - smoothstep((o_b - 0.35) / 0.35));
   - *to the collecting venule* (bed 3): with q the nearest point of a collecting venule
     (5.1) within 0.50 mm, at the distance d, and f the foot of the ascent of that venule: g
     = (1 - 0.5) (q - p) / d + 0.5 (f - p) / |f - p| (`axis_foot_lean`), normalised and turned
     by the swirl of the venule x clip(d / 0.15, 0, 1); weight `axis_vortex` (2.5) x (1 -
     smoothstep((d - 0.30) / 0.20)) x clip(d / 0.03, 0, 1). Set on: eye 6001 by the
     measurers' order towards the foot.
7. **What each growth is given** (`grow_bed`):

   | | Superficial (1) | Intermediate (2) | Deep (3) |
   |---|---|---|---|
   | seam | the sleeves | - | - |
   | rim (3.1, 7.5) | - | its ragged inner edge | its ragged inner edge |
   | a bed above in reach | - | a node of bed 1 (3.0: no place) within 0.05 mm | a node of bed 2 or 1 within 0.05 mm |
   | tips may leave the plane | where bed 2 stands | where bed 3 stands | no |
   | depth of a node | step 2 | step 8 | step 9 |
   | share of the waviness | step 13 | 0.15 on the edge, else 1 | 0.15 on the edge, else 1 |
   | innermost vessels about | R_1 | R_2 | R_3 |

   "Bed b stands" at p: its barrier is 0 and asked_b >= `least_length`.
8. **The depth of the intermediate bed: one net, two levels** (after its growth; `node_depth`
   of `grow_bed`). A junction has the level -1 when hash(E, levels, its 1 um cell, 22) < 0.5
   and +1 otherwise; a strand the level -1 when hash(E, levels, the name of the strand, 21) <
   0.5 and +1 otherwise. A node inside a strand of the level s, at the distances d_1 and d_2
   along it from its two junctions with the levels j_1 and j_2, has

     level = clip(s + (j_1 - s)(1 - smoothstep(d_1 / 0.025)) + (j_2 - s)(1 - smoothstep(d_2 /
     0.025)), -1, 1)

   (`icp_level_run`), which is the same number whichever end is called the first; a junction
   has its own level. With top = z_gcl_ipl + 0.6 ipl + 4.5 um and bottom = z_ipl_inl + 0.45 inl
   - 4.5 um (the thickness of 2.2 less `icp_keep_um` at either limit):

     z = (top + bottom) / 2 + max(bottom - top, 0) / 2 x clip(0.8 level + 0.2 n_2, -1, 1)
     depth = (1 - w_2)(`one` - 2 um) + w_2 z

   (`icp_levels` (0.8, 0.2); n_2, w_2 and `one` of 2.2). A strand whose level is not that of
   its junction runs obliquely over its first 25 um. No capillary of the bed crosses another
   in plan without a junction. Set on: nothing measured; the levels are a choice within the
   thickness that the layer model gives and the widest lumens (9 to 12 um).
9. **The depth of the deep bed**: `Layers.bed_depth(3)`.
10. **Growth**, bed after bed (3.0), each as 3.1 with the places of 5.1.
11. **What lies on no way goes, by a rule with a bound** (`places.dead_branches`; after step 9
    of 3.0). The graph is every piece that is not drawn, at the places of growth (before the
    waviness). The pieces of the bed of the nerve fibre layer are part of the graph and never
    go (`stays`); every other piece that is not drawn may go (`may_go`). A node of a drawn
    vessel is a junction.
    - Every strand with two different junctions is an edge between them. One more node, the
      *source*, is joined to every junction that is a node of a drawn artery, and one, the
      *sink*, to every junction on a drawn vein; an edge joins source and sink.
    - A strand lies on a way without a repeated node from a drawn artery to a drawn vein
      exactly when it is in the block (the biconnected part) of that graph that holds the
      edge between source and sink: the *live* block. Everything else hangs on the live block
      like the branches of a tree, the tree of blocks and cut nodes: a branch is joined to the
      rest at one node, or at nodes of arteries only, or of veins only, or at nothing.
    - The box of a block is the smallest rectangle along the axes that holds the nodes of
      its strands. The box of the *branch* of a block is that of the block and of every block
      that hangs on it, seen from the live block. Blocks that the live block does not reach
      at all form islands; the branch of each of them is the whole island. A strand that is a
      loop on one node, or a ring without a junction, is a branch by itself.
    - A strand that is not in the live block goes when the diagonal of the box of its branch
      is at most `prune_reach` = 0.5 mm. A wider branch stays where it is and is counted.
    The decision on a strand is a function of the tissue within 0.5 mm of it: the branch, the
    node it hangs on and the fact that nothing else joins it all lie that near. The result
    does not depend on any order: blocks are a property of the graph. (The prototype finds
    them with a graph library that the package does not require; the port has its own
    function for them, an iterative search by low points, and test 31 holds it against that
    library where it is installed.)
    `meta["removed"]` holds, under the keys of 1.3: the reach; the strands taken out, their
    length in all and by bed, and the widest branch among them; the pieces of the ring among
    them; what was left standing on no way, in the built box and in what is saved (pieces,
    mm, by bed, and for what is saved the place and the width of every branch); the length
    taken out of what is saved and its share of the length not drawn there; and the result
    of the rule run again on the graph of a box that is `prune_check_shrink` = 0.3 mm smaller
    on every side (the pieces both of whose ends lie in that box): the pieces of what is
    saved that it decides otherwise. `dead_branches` itself returns the pieces that go and a
    record of its own (the strands taken out, the widest branch among them, a mask of what is
    left standing and its length); `capillaries` makes the record of the description of it,
    and calls the function a second time for the smaller box.
    Measured: nothing left standing in what is saved in 49 of 50 fields (one vessel of 0.22
    mm in the 6 mm field of eye 6004); 0.46 % of the length not drawn taken out of what is
    saved (0.16 to 0.78 % by field); the check against the smaller box: 0 pieces in every
    field. With the graph cut 0.4 mm and more outside what is saved no piece of eight eyes is
    decided otherwise, with the cut at 0.3 mm 4 to 14 pieces in three of them: the rule
    reaches 0.3 to 0.4 mm of its 0.5.
12. **The ties of bare terminals**: 5.2, item 4.
13. **Courses, and the waviness of the tissue** (`capillaries`).
    - *The waviness.* Two noises of `warp_lengths` = 0.045 to 0.14 mm (`EyePlan.warp`: streams
      `warp_x` and `warp_y`) displace every node by `warp_um` = 4.5 um x its share x (n_x,
      n_y). The share of a node: 0 on a drawn vessel; in the superficial bed `ring_warp` +
      (1 - `ring_warp`) smoothstep((o_1 - 0.004) / 0.030), 0.15 at the ring and 1 from 34 um
      outside the declared outline (`ring_warp_reach`), so that the waviness carries nothing
      into the zone; in a deeper bed 0.15 on the edge and 1 elsewhere; 0.35 in the bed of the
      nerve fibre layer. `EyePlan.warp(x, y)` is called with the place to which the waviness
      is added: a node as grown; a point between two nodes after bow and swing.
    - *Pieces.* A drawn piece is written as it is. Every other vessel between two nodes is
      cut into max(1, ceil(l / 0.0125)) pieces, l its length in space between its two nodes
      as grown, before the waviness (`piece`). A step of a tip (10 um in the plane) is one
      piece unless it is steep: the superficial sheet where it is lowered under a drawn
      vessel, the intermediate bed between its two levels. Every longer vessel gets points
      between its ends: a fused piece of a grown bed (up to 24 um, `reach`), a steep step, a
      vessel of the ring where the outline turns (up to about 15 um), a vessel between beds,
      a tie, the join of a radial capillary. In the 3 mm field of eye 6001 that is one vessel
      in six of the three beds in what is saved (16,489 of 101,501: 11,350 longer than 12.5
      um in the plane, 4,826 steep steps). The points lie on its straight line at the shares
      t = k / pieces from its first node, moved sideways by (bow + swing) x its length in
      the plane, then displaced by the waviness with the share interpolated between its
      ends; depth is interpolated linearly.
    - *Bow* (only vessels of bed labels 0 and 4 that name no node before or after them on a
      smooth course: joins and ties, not the pieces of a radial capillary): 0.16 x (2 h_1 -
      1) x sin(pi t), times clip((o_1 - 0.004) / 0.030, 0, 1) of the middle of the vessel, so
      that a vessel that joins the ring does not bow into the zone (this factor is read in
      every field, also in one that does not apply the rules of the fovea: it is 1 from 34 um
      outside the declared outline).
    - *Swing* (every vessel that is not drawn): `sinuous` (0.05) x (0.5 + h_3) x sin(pi t) x
      sin(2 pi ((0.7 + 0.8 h_2) t + h_4)) x min(1, the sum of the shares of the waviness of
      its two ends).
    - *Sideways* is to the left of the vessel seen from its first node to its second, and t
      runs that way. The first node is: of a piece of a grown bed, whatever its role (a
      step, a fusion, an arm step, a fixed vessel of a place), the first node with which the
      bed hands it on (3.1, step 9j); of an arteriole between beds or a tie, the end from
      which its blood comes (the terminal, or the upper place); of a venule, the end that it
      drains (the place, or the lower place); of a capillary between beds, its node in the
      upper bed; of the capillary that joins a radial capillary to a bed, the end of the
      radial capillary; of its tie to a drawn vessel, the drawn node on an arteriole and the
      end of the radial capillary on a venule. With the two ends of the grown vessels
      exchanged nearly every point between two nodes lies elsewhere, by up to 7 um in eye
      6001, where the reference test asks 1e-9 mm.
    - h_1 to h_4 are four numbers in [0, 1) of the vessel (`EyePlan.course_draws`): in the
      package hash(E, course, the 1 um cell of the middle of its straight line, k).
      `course_draws(x, y)` is called with that middle, 0.5 x (x_a + x_b) and 0.5 x (y_a +
      y_b) of the two ends as grown, before the waviness, not rounded; the package makes the
      cell of it inside the method. A radial capillary of the nerve fibre layer is a smooth
      curve through its points (3.6) and takes swing and waviness, no bow.
    Measured: length over chord per strand 1.17 / 1.16 / 1.11 (at least 1.10 asked), which
    for a grown bed comes from the turns of its tips and the waviness.
14. **Blind ends once more, and the cut.** A piece that is not drawn and ends at a node with
    no other piece, where that node is no node of a drawn vessel, goes, again and again
    (what the removal of step 11 cannot have left in the three beds; it takes the stubs of
    the bed of the nerve fibre layer). Then the pieces whose middle lies in the closed square
    of field and margin are what is saved.

### 3.3 The capillary-free zone beside arteries

The superficial bed keeps away from an artery by a **sleeve**; from nothing else. Beds 0, 2 and
3 have no capillary-free zone.

For every node of a drawn piece of an **artery** (3.4), with its radius r, its lumen D = 2r
in um and its depth z:

  sleeve = (r + c) x a x b x f
  c = `sleeve_scale` (1.0) x *free_zone* x (1 + 0.3 clip(n, -2, 2)), n a noise of 0.1 to 0.3 mm
      (stream `sleeve`): the clearance of the eye, wider and narrower along the vessel
      (measured along real vessels: SD 25 um on a mean of 67 um, Arthur 2019);
  a = clip((D - 15) / 5, 0, 1) on a twig, clip((D - 12) / 8, 0, 1) on any other artery
      (`sleeve_twig_um`, `sleeve_kept_um`): no sleeve up to 15 um on a twig and up to 12 um
      elsewhere, the whole sleeve from 20 um;
  b = clip(1 - (below - 30 um) / 40 um, 0, 1), below = `bed_depth(1)` at the node - (z + r):
      1 where the lower wall lies within 30 um of the sheet, 0 where the sheet passes 70 um or
      more beneath (a wide vessel that rides high in a thick fibre layer leaves no gap);
  f = smoothstep((o_1 - 0.05) / 0.10) when the rules of the fovea apply, else 1
      (`sleeve_from_ring`): no sleeve within 50 um of the declared outline, the whole from
      150 um. An artery that comes that near the zone is a terminal arteriole, whatever its
      lumen.

The number (r + c) x a x b x f is the **sleeve number** of a node; it is 0 on a vein. A node
*has a sleeve* when its sleeve number exceeds r + 2 um (`sleeve_least_um`). A place p lies in
a sleeve when it is nearer than the sleeve of the *nearest* node with a sleeve (looked for
within 0.2 mm): the barrier of 3.2, step 3, is (sleeve + 0.002 - d) / 0.002 with d the
distance to that node and the direction away from it (`sleeve_band`). A node that has a
sleeve lies in its own. The sleeve number of a node without a sleeve is still read: by the
free steps of a tip that leaves a place on it (5.1, item 4). The nodes *on a twig* are, for
every row of a twig other than its topmost: the node of the row and the points between on its
segment.

The rule reads the drawn table (4) and nothing of the label cut: a stem is a drawn vessel of
its lumen, its last unbranched stretch is a twig, and what it has of a sleeve follows from
these two alone, as for any other drawn vessel. That is what was measured with the drawn
table: in the prototype that section 4 takes no rule of the beds was changed. (The text
written there for version 2 words it by the label cut: a sleeve by the rule of a kept artery
on the part of a stem above 0.205 mm2 and none below. The two agree under 12 um and from 20
um; between, this rule goes by the lumen and the twig.) Measured with it on the snapshot: no
place of a bed stands on a kept artery of 20 um or more, and 73 % of the places on arteries
stand on pieces under 15 um; the targets I1 to I4 were not measured with the drawn table.

What follows from the rule of the seam (3.1, 7.4): a tip that would step into a sleeve joins a
vessel within reach or ends, and what it leaves regresses to its last junction. So the border
of the zone is made of ends of loops, no capillary runs along it, and no capillary of the
superficial bed crosses an artery of 20 um or more in its plane; blood passes from one side
to the other round the ends of the artery, through its twigs and through the deeper beds.
No place of a pathway lies in a sleeve (5.1), and a tip that leaves a place on an artery has
free steps for the sleeve of its own vessel.

Set on: `sleeve_scale` on eye 6001 by the measurers' width of the zone by missing length;
the two lumens of `sleeve_kept_um` and `sleeve_twig_um` on the measurers' classes (twigs
under 15 um none, the target from 20 um).

Measured (eight 3 mm fields; the 6 mm field of eye 6001 for the wider classes): arteries of
20 to 30 / 30 to 45 / 45 to 70 um have 0.048 / 0.040 / 0.017 of the plateau within 20 um of
the wall and a zone of 28.8 / 31.7 / 33.3 um a side by the missing length (asked: at most
0.10; 25 to 45 um; published 36 to 39); arteries of 15 to 20 um 0.47 of the plateau; twigs
under 15 um and veins of every class reach half the plateau at 0 um from the wall. No fence
at the edge of the zone. Known faults: beside a sleeve the bed is thin over a margin of about
40 um, and between two arteries of 20 um and more that run side by side 0.13 to 0.2 mm apart
it is thin or absent (the builders' look at eye 6001; the two rules they tried against it,
tips that turn back and a capillary under the artery at hashed places, cost more than they
gave and are not carried); what lies behind an artery that leaves the field falls off the
bed (target H5).

### 3.4 Depth of drawn vessels and their crossings (from units, as the prototype carries it)

1. **Pieces** (`fields.drawn`). The segments of the drawn table (4) both of whose rows lie
   within the built box widened by 0.25 mm, kept segments and stems alike; every segment in
   max(1, ceil(length / 0.012)) pieces on its straight line (`tree_piece`). The nodes of the
   box are the rows that are an end of such a segment, in the order of their numbers, then
   the points between, segment after segment in the order of the rows and on a segment from
   its row towards the parent. A node has the radius and the type of the segment that it
   lies on (a row: of its own segment). In a network a node carries the `tree_node` and a
   piece the `tree_segment` of 1.3, and a piece runs from the side of the parent to the side
   of its row. (The rule of section 4 lays the rows of a stem at most 25 um apart before
   this.)
2. **Depth before crossings** (`Layers.vessel_depth`, built), radius R, nfl thickness N at the
   place, d_c the distance from the disc centre in disc radii:
   boundary = z_nfl_gcl - 3 um (artery) or + 8 um (vein);
   riding = R + 6 um + 0.3 max(N - 2R - 6 um, 0);
   large = max(smoothstep((2R in um - 20) / 40), 1 - smoothstep((d_c - 1) x disc radius / 0.3));
   depth = max(R + 6 um, (1 - large) boundary + large riding).
   (The prototype has large = 1 on the disc and the first term alone off it: a step at the
   rim of the disc, which version 2 took out. The two differ at about 200 rows of an eye,
   all within 0.3 mm outside the rim, by up to 0.28 mm; none of them lies in the box of a 3
   mm field at the fovea. With `large_from_disc` = 0 the built function is the prototype's.)
3. **Crossings**: every intersection in the plane of an arterial and a venous segment of the
   box (both parameters within 0 to 1). The artery is on top with probability 0.77 temporal of
   the disc centre and 0.62 nasal of it (x of the crossing above that of the disc centre;
   `artery_on_top`; it gives 0.73 and 0.64 on the graph; Feist 1992: 0.74 and 0.60), by
   `EyePlan.artery_on_top`: in the package hash(E, crossing, the cell of 20 um that holds the
   crossing point rounded to 1 nm) below that probability. `artery_on_top(x, y)` is called
   with the crossing point as it is computed on the arterial segment, not rounded; the
   package rounds it inside the method.
4. **Lowering.** Near a crossing with the vein on top, every node of a vein and every node
   of an artery (of any vessel, not of the two that cross alone) within 0.020 mm + 1.5 x
   (both radii of the two segments that cross) of the crossing point changes roles: there the
   artery goes under. Elsewhere a vein goes under an artery. "X goes under Y", for a node of
   X and each of the three nodes of Y nearest to it within 0.3 mm, at the distance d in the
   plane, as far as both nodes are of the same kind of place (both near such a crossing, or
   both not; the three nearest are taken first, and the test follows):
   depth_X = max(depth_X, depth_Y + (r_X + r_Y + 2 um) x smoothstep(1 - (d - r_X - r_Y) / 0.03))
   wherever that smoothstep is above 0. Two passes of: veins under arteries, then arteries
   under veins.
5. **Not carried from version 2: the limits, and the raised inner surface.** Version 2 added
   that the lower wall of a drawn vessel stays 6 um above z_inl_opl, the upper vessel rising
   for it, and an inner surface `z_ilm` that bulges over a vessel that has lost its cover.
   Neither is in the pattern that was built, and nothing in its rules can take the cover of a
   vessel away (rule 2 gives every vessel 6 um, rule 4 only lowers). So `z_ilm` is 0
   everywhere in a network of the port. The fault that the limits were for is still there and
   is counted by target H2; the two rules stay as version 2 wrote them (its 3.4, rules 5 and
   6) for a later change, untested.
6. `meta["crossings"]` lists place and order.

Measured: lumens of an artery and a vein of the node table through each other in 6 of 623
crossings (eight eyes; target G4 asks 0), as in every design that carries this rule. With the
drawn table of section 4 the rules of this section hold for stems as for any thin drawn
vessel: at the top of the ganglion cell layer, arterioles in front of venules, and nothing
dives. Measured for it on the snapshot (six eyes): 10 +- 3 crossings of an arterial and a
venous drawn piece per 3 mm field where every row drawn gives 72 +- 10; pairs whose lumens
overlap in depth: 0 in five eyes and 1 in one, under both rules alike; no drawn length of the
ring 0.5 to 1.4 mm below the superficial slab in any of 18 networks.

### 3.5 What is not modelled in depth

The shape of a bulge over wide vessels, the narrowing of a vein at a crossing (16 to 22 %,
Tomita 2023), the depth of the nerve head (an artery and a vein in one plexus edge of the
nerve head, in a few eyes of a hundred, are taken apart by rule 4 like any pair), and any
limit that keeps a wide vessel inside a thin inner retina (rule 5).
