Round 3, prototype "combined"
============================

A copy of the round 2 prototype "sprouts" (beds grown by tips with local rules) with what the judging of
round 2 asked for: a seam beside arteries only, a superficial bed that passes under the other drawn
vessels, a terminal ring laid on the declared outline, an intermediate bed in two planes, a deep bed that
leans to the foot of its collecting venule, ways of bounded length, and the removal of every vessel that no
blood can pass. The layer model, the outline of the avascular zone, the drawn vessels in depth, the units
(places where the beds meet the trees), the bed of the nerve fibre layer and the exchange format with the
layer file are those of round 1's "units", unchanged. The design is in ../design.md, the log in ../log.md.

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
            The variant with longer strands in the superficial bed (set aside because it costs the bed its
            wholeness; ../variant_longer_strands/ holds its networks and measurements) is
            {"grow": {"svp": {"cone_deg": 30.0, "align": 0.6, "branch_mean": 30.0, "third": 0.0, "drive": 1.10}}}
halo        tissue beyond the margin that is built and not saved (default beds.PARAMS["halo"], 1.0 mm)
flow        False: flow, speed and pressure are NaN. True: they are written from a solve of this field
            (assemble.solve, round 1's solver: the demand of every feeding pathway enters at the base of its
            twig, the bases of the draining twigs stand at one pressure; no vessel is taken out for it,
            regress_below is 0). Nothing of the geometry, of the lumens or of the labels depends on it: the
            two calls above give the same nodes and the same pieces. The flow numbers of ../measured.json are
            NOT from this solve: they are the judge's solve with the boundary conditions of section 5.4 of the
            specification (../judge/code/flow_solve.py), which reads geometry and lumens only.
drawn_rule  None: the drawn vessels as the eye has them. Otherwise a function through which every drawn
            piece passes before depth, crossings and beds (field.drawn_pieces); only None has been run.

It writes <prefix>_nodes.parquet, <prefix>_segments.parquet, <prefix>.json and <prefix>_layers.npz in the
exchange format of round 2 (interchange.py of the kit reads them) and returns the tables. The column `link`
of the segments numbers the vessels between junctions. The description (<prefix>.json, key growth.wiring)
says what the removal of vessels on no way took out and, under
"what_is_saved_decided_otherwise_with_a_box_smaller_by_mm", how many pieces of what is saved the same rule
decides otherwise when the built box is 0.3 mm smaller on every side: 0 in every field built so far; any
other number means that the field hangs on its box at that place.

    ./py.sh proto/make_networks.py OUT_DIR [--force] [--flow] [--seeds 6001,6002]
                                   eyes 6001 to 6008 at 3 mm and eye 6001 at 6 mm (../networks); OUT_DIR/built.json
                                   records seconds, memory and the check of the removal for every field
    ../work/final.sh               the queue of this round: networks, rule tests (the judge's same_tissue.py on
                                   fields with another centre, an odd centre, a smaller halo, a second process),
                                   the judge's measurements and flow solve

Files of the design
-------------------

hashing.py    randomness as a hash of whole-number names (splitmix64); smooth fields from hashed waves
sprout.py     the growth of one bed (seeds, rounds of tips, fusion, branches, second wave; round 3: `stop`,
              the seam at which a tip ends) and the cleaning of the graph
bedgrow.py    one bed of a field: drive, seeds, growth, regression, ways (round 3: of bounded length),
              lumens; round 3: a bed in several planes (`sub`, `store`, `plateau`)
field.py      the field: drawn pieces (drawn_pieces), barriers and the sleeve of arteries, axes, places on
              the trees, the ring, the three beds in turn, the ties
wire.py       round 3: the removal of what no blood can pass, its check against a smaller box, the ties of
              bare twig tips
beds.py       parameters (PARAMS; every value with its source in a comment; the round 3 blocks are at the
              end and override what stands above them) and the graph of a field
assemble.py   courses in depth, tables, description, the flow solve
make_networks.py, same_tissue.py (the designer's comparison of round 2; the tests of this round use the
              judge's), check_network.py
layers.py, plan.py, tissue.py, grow.py     unchanged from "units"

Not part of the design: compare.py, draw.py, eyes.py, fit_layers.py, look.py, measure.py, overlap.py,
rose_sheet.py, rose_tiles.py, sheets.py, write_measured.py are scripts of "units" that came with the copy
of "sprouts" and are not used.

Cost on the shared machine (one core): a 3 mm field 9 to 18 s and 0.4 GB in a process of its own, a 6 mm
field about 35 s and under 1 GB (../networks/built.json has what the delivered fields took; ../measured.json,
requirement A5).

Known faults of what this prototype builds (../design.md, sections 6 to 8): the bed of the nerve fibre layer
is round 1's and is not the same tissue in every saved margin; the removal of vessels on no way is shown not
to hang on the box in every field built, not bounded; flow is uneven.
