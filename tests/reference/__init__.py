"""The reference of the capillary beds: the networks of the prototype, and what holds
the package against them.

The pattern of the capillary beds was grown and measured with a prototype, a generator
outside the package, before the package had it. Its networks of some eyes, the eyes
they were built on and its own code are reference data: they lie in
``capillary_reference/`` of the data directory (``~/.cache/vivarium_eye_vessels``, or
``VEV_DATA_DIR``), never in the repository, and ``checksums.json`` beside this file says
which bytes they are.

:mod:`~reference.sources`
    Where the reference files are and that they are the files that were copied; the
    prototype's code as modules, whole or in part; its run with functions of the
    package in the place of its own (``substituted``); whether numpy computes here as
    it did where the networks were made (``in_reference_environment``), which is where
    a run of the prototype is its saved network; and what a build of the package is
    fed when it is held against a reference network: the layer model and the plan of
    the package with the prototype's numbers where the package draws its own
    (``reference_layers``, ``ReferencePlan``), and for the bed of the nerve fibre layer
    the prototype's own bed as a generator of that bed (``reference_nerve_fibre_bed``)
    or the rule of the package with the prototype's draws
    (``reference_radial_capillaries``).
:mod:`~reference.convert`
    A network that the prototype saved as tables of the exchange format (``as_format``),
    and the reference networks as files of the format in a directory, each with the
    layers of its eye, its blood as the package solves it and strands as the format
    defines them (``as_networks``; ``python -m reference.convert DIRECTORY`` from
    ``tests``), for whatever reads networks from files.
:mod:`~reference.compare`
    A network against a reference network, node for node and piece for piece
    (``compare``), and what a stage of a build made against what the prototype made at
    that stage (``stage_difference``).
:mod:`~reference.record_stages`
    Makes the stage records: it runs the prototype and keeps what every stage of a build
    made.

``params.json`` holds the parameters of the beds with which the reference networks were
built, and ``layer_params.json`` those of the layer model, so that a default that is set
anew later does not move the reference.
"""
