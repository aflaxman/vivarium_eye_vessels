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
:mod:`~reference.remake`
    Makes the reference again from the source files of the prototype, where it was lost.
:mod:`~reference.other_environment`
    Measures what another numerical environment does to a network: the numbers behind
    the tolerances with which the tests hold two builds together where numpy computes
    otherwise.

``params.json`` holds the parameters of the beds with which the reference networks were
built, ``layer_params.json`` those of the layer model and ``sources.GROWTH_PARAMETERS`` the
numbers of the growth engine that were others then, so that a default that is set anew later
does not move the reference.

**Making the reference again.** The data directory is no archive, and the 62 files of the
reference are of three kinds.

*The thirteen source files* are made by nothing: the eleven modules of the prototype
(``proto/``), ``kit/interchange.py``, with which it writes its files, and
``drawn_table/dissolve.py``, the prototype of the rule for what a network draws of the
node table. They are kept in the repository, on a branch of working material that no
branch of the package descends from, at commit 552a88cf0022077613453843fbc80c2cddea7df6,
byte for byte the files that ``checksums.json`` records: the eleven modules in
``octa/round3/combined/proto/``, ``octa/design/kit/interchange.py`` and
``octa/macula/dissolve/proto/dissolve.py`` (``git show
552a88cf0022:octa/design/kit/interchange.py`` prints one of them, and ``git branch -r
--contains 552a88cf0022`` names the branch). Whoever has lost the data directory copies
these thirteen into it under the names above; :func:`reference.sources.read` then holds
each against its checksum.

*The eyes, the networks and the stage records* (``cache/``, ``networks/``, ``stages/``:
42 files) follow from the source files and the package, and one command makes those that
are not there, from the directory ``tests``::

    python -m reference.remake

It never writes over a file, records the checksum of every file that it makes, and says
of each whether that is the checksum that was recorded. Where numpy computes as it did
when the reference was made (``sources.in_reference_environment``), with the libraries
of that time, the eyes, the tables and the layer files of the networks and the stage
records come out with the recorded bytes; the description of a network holds the
seconds and the memory of its run and has other bytes every time. Elsewhere the
networks are other networks, and what is made is another reference with checksums of
its own. Two more commands go with it, from ``tests`` as well:
``python -m reference.record_stages`` makes the stage records alone, and
``python -m reference.sources PROTOTYPE KIT MEASUREMENT DRAWN_TABLE`` is the copy with
which the files were first brought in, from the directories in which the prototype and
its measurement left them.

*The measurement* cannot be made from the repository: ``measurement/report.json`` and the
six files of flows under ``measurement/flow/`` were made by the code of a measurer that
is not among the source files. Without them the tests that read them are skipped, and
the report of the capillary beds has no numbers to print beside the prototype's
networks.

The three networks under ``capillary_networks/`` of the data directory, which three tests
of the measuring functions read, are of another kind. Three earlier generators of
capillary beds made them, whose code is working material at the same commit
(``octa/design/mesh/proto``, ``octa/design/units/proto`` and
``octa/design/growth/proto``). No checksum records these networks and no command of this
harness makes them: without them those three tests are skipped.
"""
