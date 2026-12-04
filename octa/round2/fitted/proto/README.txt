Prototype "fitted" (round 2): the capillary beds as foams between islands of tissue.
Design: ../design.md. Numbers: ../measured.json. Pictures: ../sheets/. Log: ../log.md.

It is a copy of the prototype "units" of round 1 in which the pattern of the superficial, the
intermediate and the deep bed and the terminal ring was replaced. Kept from units: the layer
model (layers.py), the outline of the zone, the drawn vessels cut into pieces with their depth
and crossings, the plan of the units (plan.py), the bed of the nerve fibre layer, the exchange
format with the layer file. No flow is solved: flow, speed and pressure are written as NaN.

HOW TO BUILD A FIELD

    ../py.sh  SCRIPT ...        runs a script with the pinned engine, the kit and this folder on the path

    import assemble as A
    res = A.make(seed, centre=(0.0, 0.0), side=3.0, margin=0.6, prefix="OUT/6001_fovea3mm")
    # writes OUT/6001_fovea3mm_nodes.parquet, _segments.parquet, .json and _layers.npz (interchange format)
    # res["nodes"], res["segments"], res["meta"]

    ../py.sh make_networks.py            the nine networks of ../networks (one process each; resumable)
    ../py.sh make_networks.py again      all of them anew
    ../py.sh grow.py 6001 6002           grow eyes into ../cache (make does it by itself, 7 to 9 s per eye)

Parameters: A.make(..., params=dict(fitted={...}, pattern={...}, <units' names>=...)).
"fitted" overrides beds.FITTED (the fields of the beds), "pattern" overrides pattern.PATTERN
(the generator); any other name overrides units' beds.PARAMS.

FILES OF THE MODEL

    pattern.py     the generator, without the retina: hash of whole numbers, noise, lattice, hard core of
                   line-shaped islands, foam, seams (bed_mesh); blind ends, rounding of corners, which vessel
                   runs on at a junction, smooth courses in pieces; a drawing "as a tracer draws" (tracing)
    field.py       one field: drawn vessels and units as in units; fields, seams and ties of the three beds,
                   the ring, the stems of the collecting venules, the vessels between beds (rewritten)
    assemble.py    what stays (no blind end, every part between a drawn artery and a drawn vein), courses,
                   tables, files (rewritten, no solve)
    beds.py        units' parameters (PARAMS), the net, and FITTED: the parameters of the new pattern
    layers.py plan.py eyes.py grow.py      units, unchanged
    tissue.py      units; its Noise is now pattern.Noise (hashes, no generator)
    field_units.py.txt, assemble_units.py.txt    the two rewritten files as they were in units, to compare
    units_tools/   units' own measuring and drawing scripts; they do not run on this pattern and are not maintained

TOOLS

    graphstats.py        statistics of a bed as a planar graph from a binary drawing (one code for real tracings
                         and for drawings of a network)
    measure_matched.py   tracing | pictures | beds: the matched measurements of ../measured.json
    write_measured.py    ../measured.json and the table of ../design.md (../work/table.md)
    same_place.py        is a 3 mm field piece for piece the same inside a 6 mm field?
    lines.py             each bed alone as plain lines with the drawn trees
    see.py               a network through the copy of the instrument prototype (../instrument, not tuned);
                         slabs cut by bed label; crude_loss: the stated loss used for comparisons
    compare_sheet.py     slabs beside real OCTAGON slabs at the same scale
    make_sheets.py       slabs | beds | rounds: ../sheets
    ../work/             scripts of single experiments (synthetic foams, calibrations, debugging), their numbers,
                         the looks of every round (work/look), round 1's units for eye 6001 (work/units_ref)

DATA THAT WERE READ
    Giarratano's tracings: regions 1 to 30 only (the development part; 31 to 55 are never opened).
    OCTAGON (healthy, 3 mm) for looking and for picture statistics; one figure of An 2020 was looked at.
    ROSE: not opened, not used.
