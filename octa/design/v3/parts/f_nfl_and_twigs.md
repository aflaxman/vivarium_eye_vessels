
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
    nodes: pd.DataFrame         # the nodes of the superficial bed: node (its number in the graph of the
                                # field), x, y, depth, lean (3.1, step 9j)
    pieces: pd.DataFrame        # the pieces of the superficial bed: a, b (node numbers), name
    feeding: pd.DataFrame       # nodes of drawn vessels that may feed the bed where no superficial bed is:
                                # node, x, y, pathway (the first six rows of the twig of every arterial
                                # pathway of the box, from its terminal)
    draining: pd.DataFrame      # likewise the draining places of the superficial bed on twigs: node, x, y
    lumen: float                # mm, of a capillary of the eye
    params: dict[str, Any]      # fields.PARAMS in force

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
                                # radius, role (10, 11, 2 or 3), pathway (-1 or a name)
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
   Catmull-Rom curve with tension 0.5 through the four points), cuts them like every vessel
   (3.2, step 13), and names their strands (1.3).
6. Its pieces are part of the graph of the removal of dead branches and never go by it; a
   blind end of the bed goes at step 14 of 3.2.

**The rule that is carried** (`nerve_fibre.radial_capillaries`; from units, with two numbers
changed in the third round). Long capillaries along the fibres, one level each, tied at their
two ends.

1. *Candidates*: the points of a process of 520 per mm2 that is fixed in the tissue, each with
   a mark in [0, 1). In the package: tiles of 0.25 mm at absolute coordinates; the number of
   points of the tile (i, j) is the Poisson quantile (mean 32.5) of hash(E, nfl_points, i, j,
   0), and its point k has the place 0.25 x (i + hash(E, nfl_points, i, j, k + 1, 1), j +
   hash(..., k + 1, 2)), the mark hash(..., k + 1, 3) and the name (i, j, k).
2. *How many.* With N the thickness of the nerve fibre layer at the candidate in um:
   per_mm = 1000 / max(30, 46 - 0.065 N) x smoothstep((N - 17.9) / 20.1) x *density* x
   *density_bed_0* x `rpc_more` (0.75): capillaries per mm across the fibres (a spacing of 46
   um falling to 30 um in a thick layer, Yu 2015; none below 17.9 um, the full number from 38
   um, Jia 2017). A candidate stays when per_mm > 1.5 and it lies farther than 0.55 disc radii
   from the centre of the disc.
3. *No two side by side.* The fibre direction of this rule: with v the vector from the centre
   of the disc to the place, d its length, e = v / d, phi the angle of v from the direction
   of the fovea, and t the unit vector across e on the side of the direction of the fovea,
   the direction is e + d x 15 degrees (in radians) x sin^2(phi) x t, normalised, where d >
   1.7 mm and |phi| > 43.8 degrees, and e elsewhere. (This is not `Layers.fibre_axis`, which
   the text of version 2 reads.) A candidate goes when another with a lower mark lies inside
   its ellipse, 0.2475 mm along the fibres and 0.567 / per_mm mm across (semi-axes); one pass.
4. *One capillary per candidate that stays*: its length is 0.25 + 0.45 h_1 mm
   (`rpc_length_range`), its level in the layer 0.25 + 0.65 h_2 of its thickness
   (`rpc_depth`), its radius 0.5 x lumen x clip(exp(0.10 x z), 0.62, 1.45) with z the normal
   quantile of h_3 held within 1e-4 of 0 and 1; h_1 to h_3 are hash(E, nfl_capillary, i, j,
   k, 1 to 3) of its name.
5. *Tracing.* From the candidate both ways along the fibre direction in steps of 0.012 mm,
   each step moved sideways by 1.6 um x a noise of 0.12 to 0.5 mm (stream `nfl_wave`). A side
   ends before the first step that is farther from the candidate than half the length, or
   where the layer has 17.9 um or less, or within 0.5 disc radii of the centre of the disc,
   or within the radius + 4 um of the nearest node of a drawn vessel of 30 um and more
   (looked for within 0.12 mm; whatever its depth). A capillary of fewer than 8 points is
   none.
6. *Its two ends.* An end joins the superficial bed when nodes of that bed lie within
   `rpc_join` = 0.09 mm of it; they are put in the order of their distance, then of x, then of
   y. If both ends have such nodes, one end takes its node of the largest lean and the other
   its node of the least: end 0 the largest when max(lean_0) - min(lean_1) >= max(lean_1) -
   min(lean_0), end 1 otherwise. If one end has such nodes and the other none, the first takes
   its nearest. An end without such nodes is tied to a drawn vessel (on the nerve head, where
   no superficial bed is): of the two ends the one for which (distance to the nearest feeding
   node of the request) + (distance of the other end to the nearest draining node) is the
   smaller is the feeding end; it is tied to that feeding node within `rpc_reach` = 0.30 mm
   by an arteriole (role 2, bed 0, radius 0.5 x lumen x `a1`, the pathway of that node), the
   other to its draining node within 0.30 mm by a venule (role 3, bed 0, 0.5 x lumen x `v1`). A
   capillary one of whose ends is neither joined nor tied is none.
7. *Depth*: max(10 um, level x thickness of the layer at the node). The join of an end to the
   superficial bed is a capillary of role 10 with the lumen of its capillary.

`reach` of this rule: 0.35 mm of half a capillary, 0.09 mm of a join and 0.25 mm of the
ellipse, 0.69 mm in all by its rules. Measured: 0.85 mm (six pieces in one eye with a halo of
0.8 mm; none with 0.9 mm), because a capillary stands only if both its ends are joined, and
what they join hangs on the growth of the superficial bed. So requirement 2 above is kept by
this rule in test and not by its text. Measured: 21.1 +- 6.1 mm/mm2 at 2 mm nasal (21.0
asked); the same in two fields in all 64 comparisons. Known faults: its capillaries are long
parallel lines that stripe a superficial slab; 142 +- 56 times per 3 mm field one of its
lumens passes through another lumen, 112 of them through drawn vessels (it ends before the
wall of vessels of 30 um and more only); on the nerve head it has been built by nobody in
this pattern.

**The text of version 2** (to be built and judged; where it names a section, a risk or a
question, it is one of version 2: its "3.1, step 2" is the hard core of the honeycomb, which
is gone, and its places and ties on the nerve head are those of the lattice of places, which
is gone too. The bed that follows this text has to say what takes their place.)

<<V2:971-1019>>

## 4. The thinnest drawn vessels: UNDER REVISION

**State.** Which vessels of the node table are drawn at all near the macula, and how the beds
are fed from them, is being decided elsewhere: two designs on top of the prototype are before
a judge, and a study of the growth engine runs beside them. **Its text follows.** Version 2's
decision (a cut by flow at 0.205 mm2 of tissue, below) was never built: the pattern that was
measured has a rule of its own, described here as "the rule that is carried", and the port
carries that rule behind the interface of this section.

**The interface is the plan of an eye** (`wiring.EyePlan`, 1.1). Both designs that are being
judged replace exactly this one thing of the prototype, and neither could use a narrower
hook that hands every drawn piece through a function and takes as many back. Everything
after the plan (`fields`, `beds`, the rest of `wiring`, `capillaries`, the generator of the
nerve fibre bed) reads of the trees of an eye what the plan holds and nothing else:

1. **The drawn table** (`plan.table`): the vessels that are drawn in every field, one row per
   node: `x`, `y`, `parent` (-1 for a root), `radius` (of the segment from the parent to the
   row), `vtype`, `site`, `node` (the row of the node table that the row is; -1 for a row
   that a rule made), `children`, `twig` (the terminal on whose twig the row lies, -1), `flow`
   (mm3/s in its segment). A rule may leave rows of the node table out and add rows of its
   own. Every row that it keeps as it is has the place and the radius of its row of the node
   table; a row that it made needs a role of its own in the format, which the text that
   follows has to add (1.3 has none).
2. **The pathways** (`plan.pathways`): one per terminal of the drawn table, with its vessel
   type, its kind (the beds that it feeds or drains, as letters of S, I, D), whether the kind
   was widened by a rule, its flow, and, for a venous pathway that drains the deep bed, the
   point where its collecting venule begins.
3. **Three draws of the tissue** that are not the pattern's own: which vessel is on top at a
   crossing (3.4), the waviness (3.2, step 13) and the four numbers of a course.

What a rule behind the interface has to keep: it is a function of the eye (the growth state,
the node table, the layer model, the parameters), and no field enters it; every choice is a
hash of whole-number names; the rows stand in an order that is the eye's; the flows of the
arterial rows add up at every fork and to the blood flow of the eye at the roots.

**The rule that is carried** (`wiring.eye_plan` with `drawn_rule=None`; from units, as the
prototype has it).

1. *Drawn*: every row of the node table, as it is. Nothing is left out, moved or widened.
2. *Terminals and twigs*: a terminal is a row with a parent and no child; its twig is the
   terminal and, upward, every row whose parent has one child and is no root (the topmost row
   of a twig is the last of these).
3. *No cut by flow.* The pattern knows three thresholds, all on the lumen and none on flow:
   the sleeve of an artery (none up to 12 um, whole from 20 um; on a twig none up to 15 um:
   3.3); a twig under `twig_ports_under_um` = 15 um takes capillaries anywhere along its last
   0.3 mm (5.1); a vein of `vein_strip_from_um` = 15 um and more can take capillaries
   directly (5.1). A drawn piece has role 1 when its row lies on a twig other than its
   topmost row, and role 0 otherwise.
4. *The flow of a pathway.* What leaves an arterial tree at a row, or enters a venous one, is
   its `flow` of the node table less that of its children, not below 0. Every row hands this
   to the terminal that is nearest to it downstream along the tree (rows are gone through
   from the deepest level upward, within a level in the order of the rows, and a row takes
   the terminal of the first child that makes its way strictly shorter). The flow of a
   pathway is what was handed to its terminal; the flow of a row is the sum over the
   terminals beyond it; both times *blood_flow* over the sum at the arterial roots.
5. *Kinds.* One number u in [0, 1) per pathway: hash(E, pathway_kind, vessel type, tissue
   site of the terminal) (a terminal without a site: 1.3). An arterial pathway is "I" (it
   feeds the intermediate bed straight) when u < 0.21 and "SI" otherwise (An 2020: 31 of 150;
   Cabral 2022: 22 %). A venous pathway takes its kind by the shares S 0.33, SI 0.25, SID
   0.155, ID 0.18, I 0.05, D 0.025, SD 0.01, in this order along u (between An 2020 and
   Cabral 2022). Then the deep bed gets a venule everywhere: every venous pathway whose kind
   holds D covers the disc of `deep_cover` = 0.45 mm about its terminal; the others are gone
   through in the order of the rows of their terminals, and one whose terminal is covered by
   none gets D added to its kind (`widened`) and covers from then on.
6. *Where a collecting venule begins.* For a venous pathway whose kind holds D: the point
   0.7 x 0.26 x (0.25 + 0.75 h_1) mm from its terminal in the direction 2 pi h_2 (h_1, h_2:
   hash(E, collecting_begin, vessel type, site, 1 and 2)). Then, twelve times: every two such
   points nearer than `collecting_apart` = 0.40 mm move apart along their line by 0.25 x
   (0.40 - their distance) each, and every point is pulled back to within
   `collecting_from_terminal` = 0.26 mm of its terminal. Last, a point that lies where the
   deep bed is not goes back to its terminal: where the inner retina has less than *t_crit* +
   45 um within 1.5 mm of the fovea, and within 1.05 disc radii of the centre of the disc.
   This is done once for the eye.
7. *The three draws*, in the package: `artery_on_top` by hash(E, crossing, ...) (3.4);
   `warp` by two noises of the streams `warp_x`, `warp_y`; `course_draws` by hash(E, course,
   ...) (3.2, step 13).

What the prototype has in the place of the hashes of items 5 to 7, and what the reference
test therefore feeds in (8.1): one number per tissue site from a generator seeded by the eye
for the kinds and for h_1, h_2 (a terminal without a site reads the number of its row modulo
the number of sites); a sine of the place for the crossing and for the four numbers of a
course; a generator seeded by the eye for the waviness.

What is known of this rule, none of it by the second measurement: 90.5 % of the places at
which the beds are fed lie on arteries under 15 um (the count of the builders of the first
version, unverified); 23 drawn vessels of 20 um and more enter a 3 mm field where a real
macula has seven to nine pairs, and a superficial slab shows two to three times as many
straight bright lines of middle width as a real scan (passed on by the builders from the
experiment on thin twigs). These are the trees', and they are what the pending decision is
about.

**The text of version 2** (the decision to be revised; "kept vessel" and "pathway vessel" are
its words for a segment at or above and below its cut; its "tip" is a terminal; its
references, to sections, risks and questions, are to version 2's own).

<<V2:1023-1068>>
