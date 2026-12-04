Prototype "lobules" (round 2 of the capillary-bed design): the prototype "units" of round 1 with the
pattern of its superficial, intermediate and deep bed and of its terminal ring replaced. Kept from
units, unchanged: the layer model (layers.py), the plan of an eye (plan.py: which drawn terminal
feeds or drains which beds, where the collecting venules stand), the outline of the avascular zone,
the depth of the drawn vessels and their crossings, the bed of the nerve fibre layer
(field._radial_capillaries), the optional flow solve and the exchange format with the layer file.

How to build a field
--------------------
Python and paths are set by ../py.sh (the pinned engine, the design kit, this folder; one thread).

    cd proto
    ../py.sh make_one.py SEED SIDE_MM OUT_PREFIX [cx cy [margin_mm]]

    ../py.sh make_one.py 6001 3.0 /some/where/6001_fovea3mm          3 mm at the fovea: 10 s, 0.5 GB
    ../py.sh make_one.py 6001 6.0 /some/where/6001_fovea6mm          6 mm: 22 to 29 s, 0.84 GB
    ../py.sh make_one.py 6001 4.0 /some/where/6001_m4 0.5 0.0        4 mm at (0.5, 0): holds the window at 2 mm nasal

It writes OUT_PREFIX_nodes.parquet, OUT_PREFIX_segments.parquet, OUT_PREFIX.json and
OUT_PREFIX_layers.npz (the format of kit/interchange.py, as units writes it) and prints one line of
json: seconds by stage, strands and cross-links by bed, what was taken out, peak memory. The first
build of an eye grows it on the pinned engine (about 9 s) and keeps it in ../cache (emptied at
delivery to save disk; it fills itself again).
From Python: assemble.make(seed, centre, side, margin=0.4, prefix=None, params=None, flow=False);
params is a dict of other values than beds.PARAMS; flow=True also solves the flow as a check.
../py.sh make_networks.py OUT_DIR [WORK_DIR] builds the nine networks of the design.

The field proper is SIDE x SIDE about the centre; the files also hold a margin of 0.4 mm; the
generator works on a region 0.9 mm wider still (beds.PARAMS["halo"]) so that the field proper is the
same in every field that holds it (same_place.py checks this piece by piece).

Files
-----
strands.py        the generator of a bed: lattice fields, strands, the rule by which they end and are
                  tied, cross-links. No knowledge of the eye. Parameters: strands.PARAMS.
beds.py           parameters of the eye's beds (PARAMS), the graph under construction (Net), arms of
                  hubs and stems of collecting venules.
field.py          one field of one eye: drawn vessels in depth (round 1), the three beds, the vessels
                  between beds (round 1, except where the text of the function says otherwise), the
                  bed of the nerve fibre layer (round 1).
assemble.py       courses of the vessels (pieces of 10 um), pruning, tables, files; optional flow.
layers.py, plan.py, tissue.py, grow.py     from units, unchanged.
make_one.py, make_networks.py              builds.
lines.py          plain line drawings (one bed with the drawn trees).
see.py            a network through the copy of the instrument prototype "export" (../instrument, not
                  tuned), with or without the crude loss of capillaries that its text states; sheets
                  beside real exports. Slabs are cut by bed label (Triton: beds 0 and 1 above, 2 and 3
                  below; PLEX: bed 3 alone below) and rendered without motion lines.
make_sheets.py    the sheets of the design.
measure_graph.py  the anatomy targets by the code of the anatomy judge of round 1.
measure_trace.py  one code for the hand tracings of Giarratano et al. (regions 1 to 30 only: the
                  development part of the project's split) and for drawings of a network.
measure_deep.py   one code for real deep slabs (OCTAGON) and for rendered ones.
same_place.py     a field against the same region of a larger field, piece by piece.
write_measured.py gathers the results into ../measured.json.

Not here: the tools with which units fitted its layer model and its own measurement and sheet
scripts (they are in design/units/proto); nothing of them is needed to build a field.

Data that the measurement and sheet tools read (never the generator): OCTAGON, AROMA and the
Edinburgh tracings under octa/data, and the judges' code under octa/design. No tool here reads the
restricted ROSE data.
