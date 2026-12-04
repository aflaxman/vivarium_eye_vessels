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
    prototype's code as modules; its run with functions of the package in the place of
    its own (``substituted``); and whether numpy computes here as it did where the
    networks were made (``in_reference_environment``), which is where a run of the
    prototype is its saved network.
:mod:`~reference.convert`
    A network that the prototype saved as tables of the exchange format (``as_format``).
:mod:`~reference.compare`
    A network against a reference network, node for node and piece for piece
    (``compare``), and what a stage of a build made against what the prototype made at
    that stage (``stage_difference``).
:mod:`~reference.record_stages`
    Makes the stage records: it runs the prototype and keeps what every stage of a build
    made.

``params.json`` holds the parameters of the beds with which the reference networks were
built, so that a default that is set anew later does not move the reference.
"""
