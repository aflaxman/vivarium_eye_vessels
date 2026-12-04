
### 3.6 The bed of the nerve fibre layer (`nerve_fibre.py`): UNDER REVISION

**State.** The text of version 2 for this bed (sheets by the thickness of the layer, joins
between neighbours, links to the superficial bed along a capillary, an end before the wall of
a drawn vessel) has not been built by anyone. The pattern that was measured carries an older
rule, described below as "the rule that is carried". A bed by the text of version 2 is being
built and judged elsewhere; **its text follows**. Until then the port carries the older rule
behind the interface of this section, so that the bed can be exchanged without touching
another module.

**The interface.** A generator of the bed is a function `Callable[[NerveFibreRequest],
NerveFibreBed]`; `capillaries.network` calls the one it is given (`nerve_fibre_bed`), by
default `nerve_fibre.radial_capillaries`, at step 8 of 3.0: after the three beds and the
vessels between them stand, before the removal of dead branches.

```
@dataclass(frozen=True)
class NerveFibreRequest:        # what a generator is given; it changes none of it
    key: np.uint64              # the eye
    layers: Layers              # thickness of the layer, direction of the fibres, traits
    plan: EyePlan               # the drawn table and the pathways
    box: Box                    # the padded box
    drawn: Drawn                # the drawn vessels of the box in pieces: place, depth, radius, type, row
    nodes: pd.DataFrame         # the nodes of the superficial bed (3.0: no places), in the order of
                                # creation: node (its number in the graph of the field), x, y, depth,
                                # lean (3.1, step 9j)
    pieces: pd.DataFrame        # the pieces of the superficial bed: a, b (node numbers), name
    feeding: pd.DataFrame       # nodes of drawn vessels that may feed the bed where no superficial bed is:
                                # node, x, y, pathway: of every arterial pathway of the box the first six
                                # rows of its twig that are nodes of the box (3.4, rule 1), from its terminal,
                                # pathway after pathway in the order of the terminals
    draining: pd.DataFrame      # nodes of drawn vessels that may drain it there: node, x, y: the rows of the
                                # venous twigs that items 1 to 3 of 5.1 leave, in a sleeve or not, in the
                                # order of the rows
    lumen: float                # mm, of a capillary of the eye
    params: dict[str, Any]      # bed_params.PARAMS in force

@dataclass(frozen=True)
class NerveFibreBed:            # what a generator returns
    x: np.ndarray;  y: np.ndarray;  depth: np.ndarray      # (n,) its own nodes, mm
    a: np.ndarray;  b: np.ndarray                          # (m,) pieces between its own nodes
    radius: np.ndarray          # (m,) mm
    name: np.ndarray            # (m,) uint64: the name of a piece in the tissue (1.3)
    before: np.ndarray;  after: np.ndarray                 # (m,) the nodes that a smooth course runs
                                # through before a and after b; -1 where there is none
    joins: pd.DataFrame         # ties to what stands: own (one of its nodes), node (a node of the graph
                                # of the field) or piece and share (a piece of the superficial bed to be
                                # cut at that share of its length, where the field makes the node),
                                # first ("own" or "node": the end from which the tie runs, 3.2, step 13),
                                # radius, role (10, 11, 2 or 3), pathway (-1 or a name), name (uint64)
    reach: float                # mm: how far from a place the generator reads to decide what stands there
    record: dict[str, Any]      # counts for the description
```

What every generator behind the interface has to keep, and what the rest does with its bed:

1. It is a function of the request, and every choice in it is a hash of whole numbers that
   name something in the tissue (6.1). It makes no generator of random numbers.
2. What it returns inside the saved square is the same for every box that holds the saved
   square with `reach` to spare; `reach` is at most the halo less 0.15 mm. The test of two
   fields (8.2, test 50) includes the bed.
3. It adds nodes and pieces of its own and ties them to nodes that exist: a node of the
   superficial bed, a node of a drawn vessel, or a point of a piece of the superficial bed
   that the field then cuts. It removes nothing and moves nothing.
4. Its pieces are radial capillaries (role 10, bed 0). A tie has role 10 when it is the end of
   a capillary dipping to the bed below (bed 0), role 11 when it is a capillary between beds
   (bed 4), and role 2 or 3 with bed 0 when it ties the bed to a drawn artery or vein.
5. `capillaries` gives its nodes the share 0.35 of the waviness, writes its pieces along a
   smooth curve through `before` and `after` (a centripetal form is not asked: the uniform
   Catmull-Rom curve with tension 0.5 through the four points; where one of the two is -1,
   the point mirrored at the near end of the piece stands for it), cuts them like every
   vessel (3.2, step 13), and names their strands (1.3).
6. Its pieces are part of the graph of the removal of dead branches and never go by it; a
   blind end of the bed goes at step 14 of 3.2.

**The rule that is carried** (`nerve_fibre.radial_capillaries`; from units, with two numbers
changed in the third round). Long capillaries along the fibres, one level each, tied at their
two ends.

1. *Candidates*: the points of a process of 520 per mm2 that is fixed in the tissue, each with
   a mark in [0, 1). In the package: tiles of 0.25 mm at absolute coordinates; the number of
   points of the tile (i, j) is the Poisson quantile (mean 32.5) of hash(E, nfl_points, i, j,
   0), and its point k has the place 0.25 x (i + hash(E, nfl_points, i, j, k + 1, 1), j +
   hash(..., k + 1, 2)), the mark hash(..., k + 1, 3) and the name (i, j, k). The candidates
   of a field are those that lie in the padded box (x0 <= x < x1, y0 <= y < y1), in the order
   of their names; none is made beyond it.
2. *How many.* With N the thickness of the nerve fibre layer at the candidate in um:
   per_mm = 1000 / max(30, 46 - 0.065 N) x smoothstep((N - 17.9) / 20.1) x *density* x
   *density_bed_0* x `rpc_more` (0.75): capillaries per mm across the fibres (a spacing of 46
   um falling to 30 um in a thick layer, Yu 2015; none below 17.9 um, the full number from 38
   um, Jia 2017). A candidate stays when per_mm > 1.5 and it lies farther than 0.55 disc radii
   from the centre of the disc.
3. *No two side by side.* The fibre direction of this rule: with v the vector from the centre
   of the disc to the place, d its length in mm, e = v / d, phi the angle of v from the
   direction of the fovea, and t the unit vector across e on the side of the direction of
   the fovea, g = e + (d x 15 degrees per mm, in radians) x sin^2(phi) x t where d > 1.7 mm
   and |phi| > 43.8 degrees, and g = e elsewhere; the direction is -g / |g|: it points
   towards the disc. (This is not `Layers.fibre_axis`, which the text of version 2 reads.) A
   candidate goes when another with a lower mark lies inside its ellipse, 0.2475 mm along the
   fibres and 0.567 / per_mm mm across (semi-axes); one pass.
4. *One capillary per candidate that stays*: its length is 0.25 + 0.45 h_1 mm
   (`rpc_length_range`), its level in the layer 0.25 + 0.65 h_2 of its thickness
   (`rpc_depth`), its radius 0.5 x lumen x clip(exp(0.10 x z), 0.62, 1.45) with z the normal
   quantile of h_3 held within 1e-4 of 0 and 1; h_1 to h_3 are hash(E, nfl_capillary, i, j,
   k, 1 to 3) of its name. Names (the prototype has none; the format needs them for
   `strand`): the piece m of the capillary, counted from 0 at its end away from the disc, has
   the name `hash_u64(E, nfl_capillary, i, j, k, 10 + m)`; the join or tie at its end e (0:
   away from the disc; 1: towards it) the name `hash_u64(E, nfl_capillary, i, j, k, 4 + e)`.
5. *Tracing.* From the candidate both ways along the fibre direction, s = +1 (towards the
   disc) and s = -1, in steps of 0.012 mm: with u the fibre direction at the place p where
   the march stands and l the unit vector to the left of u (u turned by +90 degrees, the
   same side on both ways), the next place is p + s x 0.012 x u + 1.6 um x w(p) x l, w a noise
   of 0.12 to 0.5 mm (stream `nfl_wave`, component 0); the march goes on from that place. A
   side ends before the first step k (counted from 1) for which k x 0.012 mm exceeds half
   the length, or whose place lies where the layer has 17.9 um or less, or within 0.5 disc
   radii of the centre of the disc, or within the radius + 4 um of the nearest node of a
   drawn vessel of 30 um and more (looked for within 0.12 mm; whatever its depth). The
   points of a capillary run from its end away from the disc (end 0) through the candidate
   to its end towards the disc (end 1). A capillary of fewer than 8 points is none.
6. *Its two ends.* An end joins the superficial bed when nodes of that bed (3.0: no places)
   lie within `rpc_join` = 0.09 mm of it; they are put in the order of their distance, then
   of x, then of y. If both ends have such nodes, one end takes its node of the largest lean
   and the other its node of the least: end 0 the largest when max(lean_0) - min(lean_1) >=
   max(lean_1) - min(lean_0), end 1 otherwise. If one end has such nodes and the other none,
   the first takes its nearest. An end without such nodes is tied to a drawn vessel (on the
   nerve head, where no superficial bed is). Which of the two ends is the feeding one is
   decided for the capillary whether or not an end is joined: end 0 when (distance of end 0
   to the nearest feeding node of the request) + (distance of end 1 to the nearest draining
   node) is at most the same sum with the ends exchanged, end 1 otherwise. An end that is
   not joined is tied as what that makes it: the feeding end to that feeding node, if it
   lies within `rpc_reach` = 0.30 mm, by an arteriole (role 2, bed 0, radius 0.5 x lumen x
   `a1`, the pathway of that node's twig; it runs from the drawn node); the other to its
   nearest draining node within 0.30 mm by a venule (role 3, bed 0, 0.5 x lumen x `v1`, no
   pathway: -1; it runs from the end of the capillary). A capillary one of whose ends is
   neither joined nor tied is none.
7. *Depth*: max(10 um, level x thickness of the layer at the node). The join of an end to the
   superficial bed is a capillary of role 10 with the lumen of its capillary; it runs from
   the end of the radial capillary.

`reach` of this rule: 0.35 mm of half a capillary, 0.09 mm of a join and 0.25 mm of the
ellipse, 0.69 mm in all by its rules. Measured: 0.85 mm (six pieces in one eye with a halo of
0.8 mm; none with 0.9 mm), because a capillary stands only if both its ends are joined, and
what they join hangs on the growth of the superficial bed. So requirement 2 above is kept by
this rule in test and not by its text. Measured: 21.1 +- 6.1 mm/mm2 at 2 mm nasal (21.0
asked); the same in two fields in all 64 comparisons. Known faults: its capillaries are long
parallel lines that stripe a superficial slab; 142 +- 56 times per 3 mm field one of its
lumens passes through another lumen, 112 of them through drawn vessels (it ends before the
wall of vessels of 30 um and more only); on the nerve head it has been built by nobody in
this pattern. In eye 6001 of the snapshot it holds about four times the length that the rule
of version 2 asks, and about half of what a rendered superficial slab still has of closed
loops over a real one is its (from the comparison of section 4: one eye, a probe).

**The text of version 2** (to be built and judged; where it names a section, a risk or a
question, it is one of version 2: its "3.1, step 2" is the hard core of the honeycomb, which
is gone, and its places and ties on the nerve head are those of the lattice of places, which
is gone too. Its role numbers are version 2's: 11 is the radial capillary, role 10 here, and
12 the capillary between beds, role 11 here. The bed that follows this text has to say what
takes their place.)

<<V2:971-1019>>

## 4. What the network draws of the node table

**State.** Decided for now, as an interim rule with declared misses. Version 2 drew every row
of the node table and marked the segments below 0.205 mm2 of flow as pathway vessels; the
pattern of this version was measured with every row drawn. Two designs that draw less were
then built on the snapshot of the bed generator and compared, by one independent measurer, on
six eyes (two of them unused by the builders), with pictures through an instrument model that
is not part of this specification. The rule below is the drawn table of the design that the
comparison chose. Everything "measured" in this section without a name is that comparison:
eyes 6001 to 6004, 6103 and 6104, 3 mm fields at the fovea, the prototype
`macula/dissolve/proto` on the snapshot. The real pictures beside which rendered ones are
held are the training folder of ROSE-1 (30 scans of one device, numbers only: Ma et al. 2021,
doi:10.5281/zenodo.12775880; no image or label of it is in this document or in anything it
asks to be built) and 36 healthy eyes of a second device (OCTAGON); neither is a test part,
and no test part was opened. **None of it has run on the refined prototype or in
the package**; work package M moves the rule there, and what has to be set again with it is
listed at the end of the section. The four numbers of the rule (the two lumens of the cut,
its two radii, 1.2 mm2 per mm, the tip share of 0.5) are **start values**, set by the builder
of the design on one acquisition of four eyes or fewer and not varied by the comparison.

The rule takes the node table as it comes. It does not assume that the growth engine will
give other or fewer vessels near the macula: a study of the engine was checked
independently, the engine does not change, and the eyes that a field is built on are the eyes
of the package as they are.

**The interface is the plan of an eye** (`wiring.EyePlan`, 1.1). A rule of this section
replaces exactly one thing, the table that the pattern reads in the place of the node table,
and neither design that was compared could use a narrower hook that hands every drawn piece
through a function and takes as many back. Everything after the plan (`fields`, `beds`,
`places`, `capillaries`, the generator of the nerve fibre bed) reads of the trees of an eye
what the plan holds and nothing else:

1. **The drawn table** (`plan.table`): the vessels that are drawn in every field, one row per
   node: `x`, `y`, `parent` (a row of the drawn table; -1 for a root), `radius` (of the segment
   from the parent to the row), `vtype`, `site` (the tissue site of the row, -1 for none),
   `node` (the row of the node table at whose place the row stands; -1 for a row that a rule
   made elsewhere), `segment` (the row of the node table on whose segment the row lies; for a
   row that is a row of the node table, that row), `role` (0 or 1: the role of the pieces of
   its segment in the format, 1.3), `along` (mm from the foot of its stem, 0 for a kept row),
   `children` (their number), `twig` (the terminal on whose twig the row lies, -1), `flow`
   (mm3/s in its segment, by item 3 of "What the plan makes of the drawn table" below). A
   rule may leave rows of the node
   table out, and may add rows on segments of the node table with a radius of its own, never
   wider than the row whose segment they lie on; it moves nothing and adds no course that
   the node table does not have.
2. **The pathways** (`plan.pathways`): one per terminal of the drawn table, in the order of
   the rows of the terminals, with its vessel type, its kind (the beds that it feeds or
   drains, as letters of S, I, D), whether the kind was widened by a rule, its flow, its
   name, and the point where its collecting venule begins (the terminal itself where the
   kind holds no D; a field that makes such a pathway drain the deep bed, 5.1, begins its
   collecting venule there).
3. **Three draws of the tissue** that are not the pattern's own: which vessel is on top at a
   crossing (3.4), the waviness (3.2, step 13) and the four numbers of a course.

`DrawnRule = Callable[[pd.DataFrame, Layers, dict[str, Any]], pd.DataFrame]`: a rule is given
the node table (all its columns and its `attrs`), the layer model of the eye and the
parameters in force, and returns the columns `x`, `y`, `parent`, `radius`, `vtype`, `site`,
`node`, `segment`, `role`, `along` and `flow` (in the unit of the node table: mm2 of tissue),
with its record for the description in `attrs["drawn"]` (1.3). `eye_plan` adds `children` and
`twig` and puts the flow of the plan (mm3/s) in the place of the rule's. `eye_plan(...,
drawn_rule=None)` takes `wiring.drawn_table` when the parameter `stems` is 1 (the default
once work package M is merged) and `wiring.every_row` when it is 0.

What a rule behind the interface has to keep: it is a function of the eye (the node table,
the layer model, the parameters), and no field enters it; every choice is a hash of
whole-number names; the rows stand in an order that is the eye's, every row after its parent;
the flow that it gives a row is never above the flow of the row of the node table on whose
segment the row lies, nor above that of its parent. The flows of the plan then add up at
every fork of the drawn table, and to the blood flow of the eye at the arterial roots, by the
way the plan makes them (item 3 of "What the plan makes of the drawn table"). In a solve of
flow the kept segments are the trees and carry this flow; the stems are solved with the beds
(5.4).

**Decision.**

1. **The drawn table.** Once per eye, from the node table and the two calibre traits alone, a
   second table is made (`wiring.drawn_table`, called by `eye_plan` before any field is laid;
   one second per eye): the drawn table. Everything the network knows of the trees it reads
   from that table. The node table is read and not changed; no row of it is moved.
2. **Kept segments** (role 0). A segment is kept when its flow is at least the cut at its
   place and its parent is kept (roots are kept). The cut is the flow of a lumen of
   `keep_um`(r) in an eye of average calibre, r being the distance of the node of the segment
   from the fovea: 15 um for r <= 0.8 mm, 23.5 um for r >= 1.2 mm and linear between (`keep_um`
   = (15, 23.5), `keep_radii` = (0.8, 1.2) mm): 0.205 mm2 of tissue inside (the `twig_cut` of
   version 2), 0.485 mm2 outside (the anchor `twig` of `geometry.GEOMETRY_PARAMS`, the
   thinnest twig that a fundus photograph shows). The cut is on flow, as version 2's was, so
   that it means the same vessels in an eye of thin and of wide calibres; the rule computes
   it as the lumen over the calibre traits against `keep_um` (step 1 below), which is the
   same thing: in the eyes looked at a row has 23.5 um or more of it exactly from 0.485 mm2,
   and 15 um exactly from 0.205 mm2. A kept segment keeps course, lumen, type and flow of the
   node table.
   - *Why 0.485 mm2 outside*: it is the highest cut that leaves every fundus drawing of an
     eye as it is. Measured: all 25,628 to 26,149 such rows of an eye are in the drawn table
     bit for bit, every one inside a field is in the network over its whole length, and a
     drawing at 5.2 um per pixel differs in no pixel. A lower cut outside keeps the long
     straight rows of 15 to 23.5 um, which are what pictures do not show (with every row
     drawn 31.3 drawn pieces under 20 um cross the 1.2 mm circle, where a real picture shows
     13.7 to 15.5 vessels that stand out in all).
   - *Why 0.205 mm2 inside 0.8 mm*: real pictures show 5.3 +- 2.3 and 10.1 +- 2.8 vessels that
     stand out on the circles of 0.6 and 0.8 mm (the first device; the second 4.5 and 8.9);
     the node tables hold 3.7 and 9.8 rows of 15 um and more there and 1.3 and 4.2 of 20 um
     and more; with this cut the rendered networks show 5.4 and 13.1 on one device and 4.3
     and 13.2 on the other. With only the rows of 0.485 mm2 and more drawn, the bright lines
     of the inner circles are too few (eye 6001, a probe). The cost: the rows kept inside
     are straight, and the 0.8 mm circle has 3.3 straight vessels to the fovea where real
     pictures have 1.7. The two radii are the builder's, set on four eyes.
3. **Stems** (role 1). A segment below the cut whose parent is kept begins a stem at the node
   of its parent, with the flow F0 that the segment has in the node table.
   - It follows the course of the node table.
   - Along it the blood left falls by `stem_give` = 1.2 mm2 of tissue per mm, and is never
     more than the flow of the node table's row there.
   - Its lumen at a point is the eye's own law of lumen against flow at the blood left there
     (step 4 below). It is never wider than the row of the node table it lies on, nor than
     the piece it hangs on.
   - At a fork of the node table the blood left, and the amount at which the stem is to end,
     are shared among the children as the node table shares its flow; each child goes on as
     a branch of the stem.
   - It ends where the blood left is `stem_tip_share` = 0.5 of its share of F0, inside a
     segment if need be, or at a terminal of the node table; a branch shorter than 8 um is
     not drawn.
   Measured: 3,121 to 3,253 stems per eye; from foot to farthest tip 71 um in the median,
   nine in ten under 156 to 159 um, the longest 202 um; 300 to 309 mm of stem per eye where
   2,091 to 2,124 mm of rows are no longer drawn (three eyes); 4.8 to 7.6 arterial and 6.1 to
   7.1 venous stems per mm2 of the ring of 0.5 to 1.4 mm where they leave a kept vessel;
   lumens from 7 to 23 um; 1.1 mm/mm2 of stem in a 3 mm field, a quarter of it at 18 um and
   more. Source of 1.2 and 0.5: the builder's trials on one or two eyes (0.6 and 2.4 mm2 per
   mm; tip shares 0.2 and 0.7), unverified and not repeated.
4. **What is not drawn.** The rows of the node table beyond the end of a stem are no part of
   the network; their tissue is supplied through the beds. No row is replaced by a vessel
   that the node table does not have.
5. **Labels.** The label cut stays at 0.205 mm2 (`label_um` = 15 um in an eye of average
   calibre). A kept segment, and a piece of a stem whose blood left is 0.205 mm2 or more, is
   an arteriole or venule in the labels of large vessels, crossings and bifurcations that an
   instrument model makes; the thinner part of a stem is not. A reader of a network applies
   the cut to the pieces of the roles 0 and 1 by their lumen: a piece is labelled when 2000 x
   radius / *caliber* (a vein's also / *vein_to_artery*; the traits of `meta["anat"]["eye"]`)
   is `label_um` or more, which by the law of step 4 is the same. No rule of the network
   reads the label cut.
6. **Held by tests** (8.3, tests 67 to 72): every segment of 0.485 mm2 and more of the node
   table that lies inside field and margin is in the network over its whole length with
   place, lumen and type; no piece of a stem is of 23.5 um of average lumen or more, and none
   is wider than its row; no drawn piece crosses a drawn piece of its kind; two fields of an
   eye hold the same pieces (3 mm at the fovea, 4 mm about (0.5, 0), 3 mm about (0.137,
   -0.291), 3 mm in 6 mm), and so do fresh processes with other hash seeds. All measured at
   0, the first on six eyes, the fields on eyes 6001, 6103 and 6101.

**The rule, step by step** (`wiring.drawn_table`; from the code of the design's prototype,
`dissolve.py`).

1. *The average lumen* of a row with a parent: 2000 x radius / *caliber* in um, a vein's
   also / *vein_to_artery*; the two traits are those of `nodes.attrs["anat"]["eye"]`, and
   their product for the type of a row is its *calibre factor*.
2. *The cut at a place*: `keep_um`(r) = k_0 + (k_1 - k_0) x clip((r - r_0) / (r_1 - r_0), 0,
   1), r the distance of the node of the row from the fovea.
3. *Kept rows.* A root is kept. A row with a parent is kept when its average lumen is at
   least the cut at its place and its parent is kept; the rows are gone through from the
   roots outward.
4. *The law of lumen against flow of the eye*, one per vessel type, from the rows of that
   type that have a parent and a finite radius: for every value of flow that occurs among
   them the largest average lumen of its rows, then made never to fall with flow (the
   running largest from the least flow up). Between two such values the law is linear in
   the flow; below the least of them, f_0, it is the lumen at f_0 x (q / f_0)^(1/3); and it
   is never below the capillary lumen of the eye (the trait *lumen*, 2.3) over the calibre
   factor of the type. (Down to the thinnest row of the table, which carries the engine's
   least flow of 0.07 mm2 and has 8.6 um in an eye of average calibre, this is the engine's
   `geometry.diameter_um`; below, the engine's power of 0.52 thins faster than the cube
   root. The form here is the one that was measured; the blood of a stem never falls below
   0.035 mm2.)
5. *Stems.* For every row that is not kept and whose parent is kept, in the order of the
   rows, a stem begins: carried = the flow of the row, last = `stem_tip_share` x that flow,
   run = 0, hanging on the row of its parent. A branch of a stem is walked row by row of the
   node table, the first child first and its whole branch before the next child:
   - carried = min(carried, the flow of the row); with l the length in the plane of the
     segment from the parent P of the row to its node Q: if carried <= last or l is 0, the
     branch is not drawn;
   - share = min(1, (carried - last) / (`stem_give` x l)) is the part of the segment that
     the stem runs; if share < 1 and share x l < `stem_least` = 8 um, the branch is not
     drawn;
   - the part is cut into n = max(1, ceil(share x l / `stem_piece`)) pieces (`stem_piece` =
     0.025 mm). For i = 1 to n, with t = share x i / n: a row at P + t (Q - P) with the flow
     carried - `stem_give` x l x t (the blood left), the radius 0.0005 x law(blood left) x the
     calibre factor of the row (mm), the vessel type of the row, `role` 1, `segment` the row
     of the node table, `along` = run + t l, hanging on the row before it; the last of them,
     when share is 1, stands at the node of the row and has its `site` and `node`, every
     other has -1 for both;
   - if share < 1 the branch ends inside the segment. Otherwise, with left = carried -
     `stem_give` x l and the children of the row in the node table: if there is none, or
     their flows sum to 0, the branch ends there; else every child goes on with carried =
     left x its share of that sum, last = last x the same share, and run + l.
   Last, in the order of the rows of the drawn table: a row of a stem that hangs on a row
   with a parent is not wider than that row (the smaller of the two radii).
6. *The rows of the drawn table*: the kept rows in the order of the node table, then the
   stems in the order of the rows with which they begin, each in the order of its walk. A
   kept row has `role` 0, `along` 0, `node` and `segment` its row of the node table, and
   place, radius, type, site and flow of that row.
7. *With `stems` = 0* (`wiring.every_row`) the drawn table is the node table as it is: every
   row kept, nothing left out, moved or widened. This is the rule under which the pattern
   was measured and its reference networks were built (8.1).

**What the plan makes of the drawn table** (`wiring.eye_plan`; from units, as both prototypes
have it; it reads the drawn table where they read the node table).

1. *Terminals and twigs*: a terminal is a row with a parent and no child; its twig is the
   terminal and, upward row by row, every row that has one child and is no root, up to the
   first row that has two children or more or is a root, which is not part of it. The
   topmost row of a twig is the last of these: the row just below the fork. (With stems a
   twig is the last unbranched stretch of a stem, and can run on into kept rows where a kept
   vessel ends in one stem.)
2. *No cut by flow in the pattern.* The pattern knows three thresholds, all on the lumen of a
   drawn vessel and none on flow: the sleeve of an artery (none up to 12 um, whole from 20
   um; on a twig none up to 15 um: 3.3); a twig under `twig_ports_under_um` = 15 um takes
   capillaries anywhere along its last 0.3 mm (5.1); a vein of `vein_strip_from_um` = 15 um
   and more can take capillaries directly (5.1).
3. *The flow of a pathway.* What leaves an arterial tree at a row, or enters a venous one, is
   its flow of the drawn table (as the rule gave it) less that of its children, not below 0.
   Every row hands this to the terminal that is nearest to it downstream along the tree, by
   the length of the way in the plane (rows are gone through from the deepest level upward,
   within a level in the order of the rows, and a row takes the terminal of the first child
   that makes its way strictly shorter). The flow of a pathway is what was handed to its
   terminal; the flow of a row is the sum over the terminals beyond it; both times
   *blood_flow* over the sum at the arterial roots.
4. *Kinds.* One number u in [0, 1) per pathway: hash(E, pathway_kind, the name of its
   terminal) (1.3: vessel type and tissue site, or vessel type and the 1 um cell of the node
   of the segment on which the terminal lies). An arterial pathway is "I" (it feeds the
   intermediate bed straight) when u < 0.21 and "SI" otherwise (An 2020: 31 of 150; Cabral
   2022: 22 %). A venous pathway takes its kind by the shares S 0.33, SI 0.25, SID 0.155, ID
   0.18, I 0.05, D 0.025, SD 0.01, in this order along u (between An 2020 and Cabral 2022).
   Then the deep bed gets a venule everywhere: every venous pathway whose kind holds D covers
   the disc of `deep_cover` = 0.45 mm about its terminal; the others are gone through in the
   order of the rows of their terminals, and one whose terminal is covered by none gets D
   added to its kind (`widened`) and covers from then on.
5. *Where a collecting venule begins.* For a venous pathway whose kind holds D: the point
   0.7 x 0.26 x (0.25 + 0.75 h_1) mm from its terminal in the direction 2 pi h_2 (h_1, h_2:
   hash(E, collecting_begin, the name of its terminal, 1 and 2)). Then, twelve times, all at
   once on the places that the round began with: every two such points nearer than
   `collecting_apart` = 0.40 mm move apart along their line by 0.25 x (0.40 - their distance)
   each (two points at exactly one place have no line and do not move each other), and
   every point is pulled back to within `collecting_from_terminal` = 0.26 mm of its
   terminal. Last, a point that lies where the deep bed is not goes back to its terminal:
   where the inner retina has less than *t_crit* + 45 um within 1.5 mm of the fovea, and
   within 1.05 disc radii of the centre of the disc. This is done once for the eye. For
   every other pathway the point is its terminal.
6. *The three draws*, in the package: `artery_on_top` by hash(E, crossing, ...) (3.4);
   `warp` by two noises of the streams `warp_x`, `warp_y`; `course_draws` by hash(E, course,
   ...) (3.2, step 13).

What the prototypes have in the place of the hashes of items 4 to 6, and what the reference
test therefore feeds in (8.1): one number per tissue site from a generator seeded by the eye
for the kinds and for h_1, h_2 (a terminal without a site reads the number of its row modulo
the number of sites); a sine of the place for the crossing and for the four numbers of a
course; a generator seeded by the eye for the waviness.

**A requirement that the prototype breaks: the key of a stem's tip.** The kind of a pathway,
and every other choice that belongs to its terminal, is keyed by the name of the terminal
(1.3), never by a row number. The tip of a stem that ends inside a segment has no tissue
site, and the prototype then keys its kind by the number of its row in the drawn table, so
that the kind hangs on the order in which the stems were written. In the package such a
terminal is named by the segment of the node table on which it lies, through the 1 um cell of
the node of that segment's row. Test 73 holds it.

**Why, in numbers** (six eyes, snapshot; every row drawn -> this rule; real pictures beside,
two devices): share of a superficial slab inside closed loops at the cut that leaves 15
mm/mm2 of line 0.295 -> 0.196 (0.089 +- 0.035) and 0.298 -> 0.219 (0.158 +- 0.045); share of
the line in links 0.429 -> 0.332 (0.312) and 0.437 -> 0.335 (0.311); largest piece 0.170 ->
0.102 (0.110) and 0.199 -> 0.106 (0.096); alignment between strands -0.17 -> +0.04 (+0.19) and
-0.17 -> -0.06 (+0.09); straight vessels to the fovea on the circles of 1.0 and 1.2 mm 9.8 and
11.7 -> 6.2 and 7.7 (2.7 +- 1.9 and 4.0 +- 2.0); drawn length of the slab in the ring 7.5 ->
3.5 mm/mm2. These are rows of pictures, made through an instrument model at its start values;
the order of the three networks compared in the first, the second and the fourth of them was
the same under three settings of that model.

**What the rule does not do, declared.**

- *The labels of large vessels.* 2.79 +- 0.12 mm/mm2 (every row drawn: 4.04; graders: 4.4 on
  ROSE-O for vessels drawn 3 pixels or wider; 2.8 in the published statistics of the labels
  of OCTA-500, a set that is a test part, was not opened and on which nothing is set) and 6.5
  +- 3.2 artery-vein crossings (1 to 9; every row drawn: 20.0 +- 5.9; graders 17.2 +- 8.4 on
  ROSE-O: Ma 2021, Hao 2022, doi:10.5281/zenodo.12775880). Version
  2's sentence "at 15 um three of the four numbers are met" goes: the rows of 15 to 23.5 um
  that carry the crossings are the long straight vessels that pictures do not show, and no
  cut by calibre on these trees has both. The labels of a network are exact for its picture;
  what is short is the eye.
- *The bright end.* The line at half of white is 5.5 mm/mm2 where a real picture of one
  device has 7.6 +- 1.3 (the other: 5.7 against 6.5), at the instrument model's start values.
- *The trunks.* Straight vessels to the fovea at about twice the real number on the outer
  circles, and 14.2 kept pieces of 20 um and more across the 1.2 mm circle where a real
  picture shows 13.7 to 15.5 vessels that stand out in all: the node table's, kept by any
  rule that keeps the fundus picture. On the 0.8 mm circle the surplus (3.3 against 1.7) is
  the rule's own: the rows of 15 to 23.5 um that it keeps inside 1.2 mm.
- *The number of pathways* (target E6): 6.1 and 6.0 per mm2 where 9 to 11.6 and 10 to 11 are
  published and 7 to 13 tolerated: a stem stands for a small tree of twigs of the node table.
- *Flow.* With the bed parameters of the design's builder the speed in the deep bed over
  that in the two above (F6) is 1.14 +- 0.14, out of tolerance in every eye, and the solve
  needs 17.5 +- 11.3 mmHg more than the tree has; with the generator's own parameters F6 is
  1.04 and 1.16 in two eyes. Why the deep bed then runs as fast as the two above it is not
  known.
- *The end of a stem* is blunt where half of its blood goes down (by eye, an AI model's; a
  thin tail made the rows worse in the builder's trial, unverified).

What is still missing, a few long, crooked side branches of 15 to 25 um and fewer, less
straight trunks, no rule of the network gave. It would be the growth engine's to give, and
the engine does not change.

**Why not the two other things.**

- *Every row drawn, with a label cut (version 2)*: the numbers above.
- *Side branches of the network's own on a lattice* (the other design compared): measured on
  the same six eyes. It takes as many straight vessels off the outer circles (5.2 and 6.9)
  and meets what the rule above misses in labels and anatomy (bifurcations 83 where 80.5 are
  marked, pathways 9.8 and 10.3 per mm2, crossings 10.5, pressure needed 5.9 mmHg above what
  the tree has). But the bright lines stay as linked as with every row drawn (0.413; largest
  piece 0.226; alignment -0.21), the closed share falls by a quarter of its excess only
  (0.241), the kept vessels of the macula carry 1.4 times the blood of the node table with
  its lumens, the slab holds more capillary than with every row drawn in five eyes of six,
  the ends of its branches keep 0.5 to 0.67 of a perfect lattice, two fields of one eye
  differed in four pieces of a margin, and its plan reaches one to two millimetres. It is
  the candidate to take up again if a fitted instrument model draws vessels of 10 to 18 um
  as dim as the bed.

**What has to be set again with the drawn table** (requirements; their numbers are open, and
nothing here was measured on the refined prototype).

- *The length of the superficial bed.* The bed fills the room that the thin rows leave. With
  the generator's own parameters the superficial slab of the ring holds 41.4 and 30.1 mm/mm2
  of capillary in eyes 6001 and 6103 where every row drawn gives 39.6 and 28.3. The design
  lowers the drive of the superficial bed (3.1, step 1) from 1.30 to 1.04 and then holds 37.8
  and 28.1 (31.9 +- 3.4 against 32.7 +- 3.8 over six eyes, lower in every one); in a seventh
  eye, 6101, 30.1 against 28.4: one number set on a few eyes does not hold the length in
  every eye. The drive is the refined generator's to set, on its own eyes; what holds it are
  the targets A1 and B1 and the rule of the study that the slab holds no more capillary than
  with every row drawn. Until it is set, `drive` keeps 1.30.
- *The entries of a stem to the deeper beds.* A stem stands for a small tree of twigs of the
  node table (its foot carries up to 0.485 mm2 where a twig of 15 um carries 0.205), and the
  number of vessels by which its blood enters the two deeper beds has to go with that blood.
  With the generator's own entries (5.1: one landing per 600 pL/s up to two; three, two and
  two short vessels at a hub, at the beginning of a venule and at a landing) the solve needs
  35.4 and 18.0 mmHg more than the tree has in eyes 6001 and 6103 (every row drawn: 17.9 and
  6.4). The design's entries (one landing per 80 pL/s up to six; six, five and three short
  vessels) bring that to 20.3 and 4.7, put 1,157 and 854 arterial pieces of a field into
  loops among the short arterioles where the generator's own leave 290 and 297, and slow the
  capillaries near the fovea (1.12 and 0.82 mm/s where the generator's own give 1.55 and
  1.16). The need is carried; the numbers are not, and `landings`, `flow_per_landing` and the
  arms of 5.1 keep the generator's values. To be set on the refined generator with F3, F6,
  F7 and the pieces in loops among the short arterioles as what is watched.
- *The places.* With the drawn table the beds hang on drawn arteries at 10.8 +- 1.4 places per
  mm2 (every row drawn: 36.3), 73 % of them on pieces under 15 um and none on a kept artery
  of 20 um or more; on drawn veins at 14.4 +- 2.4 (32.9); no length of the beds is left
  without a pressure in any of six eyes; 4 to 8 terminals per 3 mm field find no vessel of a
  bed within reach (every row drawn: 0 to 8).
- *One pathway per tip, or one per stem.* What was built and measured has one pathway per
  terminal of the drawn table, so a stem with three tips is three pathways, each with a kind
  of its own; this text carries that. The text that the comparison wrote for version 2
  names a stem with its branches as one pathway, named by the segment with which it begins,
  with its tip at the end of its main course. Nothing was built so (10).

**What is known of the rule that draws every row** (`stems` = 0), none of it by the second
measurement of the pattern: 90.5 % of the places at which the beds are fed lie on arteries
under 15 um (the count of the builders of the first version, unverified); and from the
comparison above, on the snapshot: a rendered superficial slab has three times the real
number of straight vessels to the fovea on the outer circles and a bright line set that
hangs together too much (links 0.43 against 0.31), while its labels are the ones that fit
the graders' counts (20.0 crossings, 4.04 mm/mm2). Under all three rules compared 18.8 to
21.5 drawn vessels of 20 um and more enter a 3 mm field, where one reading of two abstracts
gives 14 to 18: the trunks are the node table's.

**What version 2 decided** (replaced by the decision above; kept for its table of cuts, in
which "kept vessel" and "pathway vessel" are its words for a segment at or above and below its
cut, its "tip" is a terminal, and its references, to sections, risks and questions, are to
version 2's own).

<<V2:1023-1068>>
