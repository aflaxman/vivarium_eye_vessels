THE MENDED COPY (stage "dead", 4 December): what differs from the prototype "combined"
======================================================================================

This folder is a copy of octa/round3/combined/proto with four files changed (wire.py, field.py, assemble.py,
beds.py). The design is ../design.md, the amended step 11 of the specification ../spec_step11_amended.md.

As frozen (the last block of beds.py) the copy differs from the prototype in two things:
  1. the removal of what lies on no way has the bound 1.0 mm where the prototype has 0.5 mm
     (dead_wide "remove", dead_wide_reach 1.0);
  2. no bed of the nerve fibre layer is laid (bed0 "none"): in the package the mended bed is laid after the
     removal, so the removal sees a graph without it. THE NETWORKS OF THIS COPY HOLD NO BED 0.
With both switches back the copy builds the prototype's networks, every column equal:
    params={"bed0": "before", "dead_wide": "leave"}
One field of any eye in one command (../py.sh puts this folder, the pinned engine and the kit on the path):

    ../py.sh -c "import assemble as A; A.make(6001, (0.0, 0.0), 3.0, 0.4, prefix='/some/dir/eye6001_3mm')"

An eye that is not in ../cache is grown first with the pinned engine (grow.py; some seconds to a minute).
The segment table has one column more than the prototype's, "mended": 0 in every row under the frozen rule
(1 and 2 mark what the candidates with joins made live and the joins; they are not the rule).
Not the rule, kept for the record of the candidates: wire._joins, wire.POLICIES, dead_wide "join" and the
parameters join_*.

What follows is the prototype's own text, unchanged.

Round 3, prototype "combined" (second version, 3 December, after the anatomy judging of the first)
===================================================================================================

A copy of the round 2 prototype "sprouts" (beds grown by tips with local rules) with what the judgings of
round 2 and of round 3 asked for: a seam beside arteries only, a superficial bed that passes under the other
drawn vessels, a terminal ring laid on the declared outline with vessels that leave it obliquely, an
intermediate bed that is one net on two levels inside the thickness the layer model gives it, a deep bed that
leans to the foot of its collecting venule, ways of bounded length, and the removal of every vessel that no
blood can pass by a rule with a bound of 0.5 mm. The layer model, the outline of the avascular zone, the
drawn vessels in depth, the units (places where the beds meet the trees), the exchange format with the layer
file are those of round 1's "units", unchanged; the bed of the nerve fibre layer is round 1's rule with two
numbers changed. The design is in ../design.md (section 0 says what changed since the first version, which
is kept whole under ../v1/, and section 0.1 what a caller of the first version has to know), the log in
../log.md.

How to build a field of any eye
-------------------------------

From the folder above this one (py.sh puts the pinned engine, the interchange kit and this folder on the
path and limits the numeric libraries to one thread):

    ./py.sh -c "import assemble as A; A.make(6001, (0.0, 0.0), 3.0, 0.4, prefix='/some/dir/eye6001_3mm')"
    ./py.sh -c "import assemble as A; A.make(6001, (0.0, 0.0), 3.0, 0.4, prefix='/some/dir/eye6001_3mm_flow', flow=True)"

    A.make(seed, centre, side, margin=0.4, prefix=None, params=None, flow=False, halo=None, drawn_rule=None)

seed        the eye (a whole number; the eye is grown with the pinned engine on first use, about 6 s, and
            cached in ../cache/eye<seed>.pkl by grow.py)
centre      (x, y) in mm, fovea at the origin, disc at positive x
side        side of the field in mm; what is saved is the field and a margin (0.4 mm) around it
params      changes to beds.PARAMS, e.g. {"grow": {"svp": {"drive": 1.2}}}; an unknown name is refused.
            Options that are switched off by default (design.md, section 0, says why):
              {"under_artery_every": 0.8}                       capillaries of the superficial bed that pass under an artery
              {"grow": {"svp": {"stop_turn_deg": (110.0, 140.0, 170.0), "stop_turn_share": 0.5}}, "sleeve_scale": 1.5}
                                                                tips that turn back from a sleeve, with a wider sleeve
              {"grow": {"svp": {"cone_deg": 30.0, "align": 0.6, "branch_mean": 30.0, "third": 0.0, "drive": 1.10}}}
                                                                the first version's variant with longer strands
              {"prune_reach": float("inf")}                     the removal of vessels on no way without its bound
halo        tissue beyond the margin that is built and not saved (default beds.PARAMS["halo"], 1.0 mm)
flow        False: flow, speed and pressure are NaN. True: they are written from a solve of this field
            (assemble.solve, round 1's solver; no vessel is taken out for it). Nothing of the geometry, of the
            lumens or of the labels depends on it. The flow numbers of ../measured.json are NOT from this solve:
            they are the judge's solve with the boundary conditions of section 5.4 of the specification.
drawn_rule  None: the drawn vessels as the eye has them. Otherwise a function through which every drawn
            piece passes before depth, crossings and beds (field.drawn_pieces); only None has been run.

It writes <prefix>_nodes.parquet, <prefix>_segments.parquet, <prefix>.json and <prefix>_layers.npz in the
exchange format of round 2 (interchange.py of the kit reads them) and returns the tables. The column `link`
of the segments numbers the vessels between junctions. The description (<prefix>.json, key growth.wiring)
says what the removal of vessels on no way took out (reach_mm, their_length_mm,
share_of_the_length_not_drawn_in_what_is_saved), what it left standing because its dead branch is wider
than the bound (left_standing_on_no_way_in_what_is_saved: 0 pieces in every field built so far), and, under
what_is_saved_decided_otherwise_with_a_box_smaller_by_mm, how many pieces of what is saved the same rule
decides otherwise when the built box is 0.3 mm smaller on every side (0 in every field built so far).

    ./py.sh proto/make_networks.py OUT_DIR [--force] [--flow] [--seeds 6001,6002]
                                   eyes 6001 to 6008 at 3 mm and eye 6001 at 6 mm (../networks); OUT_DIR/built.json
                                   records seconds, memory and the check of the removal for every field
    ../work/final2.sh              the queue of the second version: networks, rule tests (the judge's
                                   same_tissue.py on fields with another centre, an odd centre, a smaller halo,
                                   a second process), the judge's measurements, third dimension and flow solve
    ../work/final2_look.sh         eyes 6001 to 6004 through octa/round3/render_v1, measures on pictures, sheets

Files of the design
-------------------

hashing.py    randomness as a hash of whole-number names (splitmix64); smooth fields from hashed waves
sprout.py     the growth of one bed (seeds, rounds of tips, fusion, branches, second wave; `stop`, the seam at
              which a tip ends; `rim_ends`, the end of a tip at the inner edge of a deeper bed) and the cleaning
              of the graph
bedgrow.py    one bed of a field: drive, seeds, growth, regression, ways of bounded length, lumens; `depth_nodes`,
              the depth of a node from the vessel it lies on (the levels of the intermediate bed); `far_even`
field.py      the field: drawn pieces (drawn_pieces), barriers and the sleeve of arteries, axes, places on the
              trees, the ring, the three beds in turn (icp_node_depth: the levels of the intermediate bed), the
              ties, the bed of the nerve fibre layer
wire.py       the removal of what no blood can pass by a rule with a bound, its check against a smaller box,
              the ties of bare twig tips
beds.py       parameters (PARAMS; every value with its source in a comment; later blocks override what stands
              above them: the last blocks are the second version's) and the graph of a field
assemble.py   courses in depth, tables, description, the flow solve
make_networks.py, same_tissue.py (the designer's comparison of round 2; the tests use the judge's), check_network.py
layers.py, plan.py, tissue.py, grow.py     unchanged from "units"

Not part of the design: compare.py, draw.py, eyes.py, fit_layers.py, look.py, measure.py, overlap.py, sheets.py,
write_measured.py are scripts of "units" that came with the copy of "sprouts" and are not used.

Cost on the shared machine (one core, other jobs running at a load of 4 to 8): a 3 mm field 10 to 18 s and
0.45 GB in a process of its own, a 6 mm field 27 s and under 1 GB (../networks/built.json has what the
delivered fields took; ../measured.json, requirement A5).

Known faults of what this prototype builds (../design.md, sections 6 to 8): flow is uneven and needs more
pressure than the tree has; the bed of the nerve fibre layer is not the specification's rule 3.6; the loop of
the intermediate bed is larger than published; the superficial bed is thin beside a sleeve and absent between
two arteries that run side by side, and it holds together a little less than in the first version (the dip
of its length round the zone: {"foveal_dip": {"svp": (0.0, 0.03, 0.27, 0.75)}} switches the dip off); within
0.5 mm of the foveal centre lumens of the superficial and of the intermediate bed pass through each other
about nine times per field; no strict bound of the reach of growth is stated below the halo.
