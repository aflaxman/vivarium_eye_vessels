"""Data sets of the OCTA instrument: simulated en face pictures with their labels, and
the truth in depth of every scene.

For every eye, every field of view and every preset a run builds one scene
(:mod:`~vivarium_eye_vessels.octa.scene`) and writes its network, its truth in depth
and the depth cells of the instrument beside it
(:mod:`~vivarium_eye_vessels.octa.truth`). It takes one scan of the scene or more
(:mod:`~vivarium_eye_vessels.octa.acquire`) and writes, for every scan, the exported
picture of every slab, the labels of the shot
(:mod:`~vivarium_eye_vessels.octa.labels`) and what the scan could show in depth::

    octa_dataset OUTPUT_DIRECTORY --eyes 0-9
    octa_dataset OUTPUT_DIRECTORY --eyes 0-99 --presets angiovue_3mm,plex_3mm \\
        --fields fovea --networks NETWORKS_DIRECTORY
    octa_dataset OUTPUT_DIRECTORY --finish

or, from Python, ``write_dataset(out, eyes, presets, fields, ...)`` and
``finish_dataset(out)``. ``scene_of(eye, field, preset, ...)`` gives the scene of one
eye, field and preset in memory, as a run builds it.

**What a run makes unless it is told otherwise**: pictures under ``plex_3mm_export`` of the
field about the fovea, of eyes that it grows with side trees. They are meant to look like the
files that a PLEX Elite saves: the numbers of that preset and forty-one of those of the vessels
were set beside such files (``docs/validation.md``, section 7.12). ``plex_3mm_matched`` gives
the same vessels the look of printed pictures. The older capillary bed is built where the section
``capillaries`` of the params says ``side_trees`` 0. That is the default of a data set
alone: the parameters of the capillary beds have ``side_trees`` 0, and a field that
``capillaries.network`` or a simulation builds has side trees where it is asked for them.

**Where the vessels come from.** A scene is made of a network of the exchange format
(:mod:`~vivarium_eye_vessels.retina.interchange`): the vessels of one field of one eye
with their depths, and the surfaces between its layers. A run reads the networks that
it is given (``networks``), from the files whose names begin with
``e<eye>_f<field>_p<number of the preset>`` or, where there are none, with
``e<eye>_f<field>``. A run that is given none grows its eyes: the eye of a number is the
eye of that seed, grown by the growth engine (``retina.plexus.run``) and drawn by the
vessel geometry; its plan is made once (``retina.wiring.eye_plan``) and every scene
asks for its own network (``retina.capillaries.network``), because the side of a
network is the field of its preset and its centre holds the fixation offset of its
scene. An eye that is grown is scanned without a solved flow: the solve of the
capillary model is a diagnostic of a build, and no picture, label or data set is made
with its speeds. So ``flow`` is for networks that are given, and a run that is to grow
its eyes with it is refused.

**What is written** (format version 1)::

    run.json                  the settings that every scan shares, and their digest
    scans/<id>.json           the row of one scan, written last
    times/<id>.json           the seconds that the steps of the scan took; in no table
    images/<slab>/<id>.png    the exported picture of a slab, 8-bit grey
    raw/<slab>/<id>.png       the same before the removal of projections, where a
                              preset removes them
    labels/<id>.npz           every label of the scan on the grid of the picture
    labels_fine/<id>.npz      the labels on the fine grid (``fine_labels``)
    labels_png/<name>/<id>.png  the labels of truth values and codes as pictures
                              (``png_labels``)
    networks/<prefix>...      the four files of the network of a scene
    truth/<prefix>.npz        the truth in depth of a scene: what the network has in
                              every voxel of its field
    cells/<prefix>.npz        what the depth cells of the instrument hold over the
                              field, and the cells of every slab
    scenes/<prefix>.json      the row of one scene, with the rows of its crossings;
                              written last of the files of a scene
    shown/<id>.npz            what one scan could show in depth, and where each of its
                              A-scans read
    scans.parquet             one row per scan      \\
    eyes.parquet              one row per eye        |
    scenes.parquet            one row per scene      |
    crossings.parquet         one row per crossing of an artery and a vein in the
                              field of a scene       |
    dataset.json              presets with their evidence, policies, counts, the
                              split of the harness folders
    labels.json               the data dictionary of the labels       > the closing step
    volumes.json              the data dictionary of the volume files  |
    harness/<preset>__<slab>/ pictures and labels in the layout of the
                              evaluation harness                       |
    DATA_DICTIONARY.md        every file, column, picture and label    |
    README.md                 what the data are, and what they are not /

``<id>`` is ``e<eye>_f<field>_p<number of the preset>_s<scan>``: the eye padded with
zeros (``eye_digits``), so that names sort by eye; the field as ``fovea``, ``disc``,
``temporal`` or ``c<x>_<y>`` with the signed whole micrometres of a centre given in
mm; the number of the preset, its place in ``presets.PRESETS``; and the scan in three
digits. ``<prefix>`` is the name of a scene: that of its scans without the scan.

**The truth in depth.** A run of networks of the exchange format writes for every scene,
before its first scan, the four files of its network as they are, its truth volume
(``truth.volume``: drawn from the tables of the network as tubes in space, on the
A-scans of the preset and on depth cells of 5 um, and from nothing else of the preset)
and the depth cells of the instrument over the field (``truth.cells``), then the row of
the scene with the numbers of its truth, of its crossings and of the vessels of its
network that lie through each other; and for every scan what it could show
(``truth.shown``). The truth is measured, written and let go before the cells are made,
and both before the first scan, which is what keeps the stand-in of a test at the
largest pattern within 2 GB. For the same reason the scans of a scene whose beam is that
of the preset are taken first, by their numbers, and before each of the others, which
lays its beam again, the scene lets go of what it keeps for beams: what was kept for one
beam does not stand beside the scan of another, and no file depends on the order in
which scans are taken. Within a scan, what it could show is read before its labels are
made, from the cells that the acquisition had the scene keep for its beam, which the
labels do not read. What a scene keeps for beams from one scan to the next goes by its
size: where those cells take more than ``_MOST_KEPT_MB`` megabytes, the scene lets go of
all that it keeps for beams once what a scan could show is read, and again once its
labels are made, for every scan, so that no step stands in memory on what another kept;
a smaller scene keeps what the scans of one beam share. No file depends on which of the
two a scene takes. No option leaves these files out. A run of networks of before the
exchange format writes none of them: such a network cannot be saved as one of the format
and has no layer file of eleven surfaces. A volume has the axes (depth, row, column); of
an eye that is written as a left eye it is flipped along its columns, as the pictures
are, and the files of a network never are. The README of such a data set has a section
on the truth in depth, every number of which is computed from ``run.json``, from the
rows of the scenes and of the scans or from constants of the truth: the rule and the
sample lines of every preset of the run, the voxel of each, the hard label and how much
of the lumen it holds, what the truth is not (no picture of a device, no signal, not
curved as a retina is, no grading), where the truth and the cells of the instrument
part, the faults of depth of the eyes (the lumen that an artery and a vein both hold, a
table of beds by layers, the voxels that lie in layers in which their vessels do not
belong, and the vessels that lie through each other), the crossings, and what a scan
could show, which is a mask and not truth and lies beside the truth at rest where a scan
moved. It ends with the lines of code that read it, those that need no scan first: a
truth volume, the digest of its file, the voxel of a node and the crossings of the
scene, then the lumen label of a slab from the cells and what a scan that did not move
could not have shown; and, where a scan of the data set moved, with the lines that read
where its A-scans read and that draw the truth as it read it. In a data set in which
every scan moved, as under a preset with a drift of the eye, the lines read the label and
the voxels through the shift of every A-scan, and the section says what lies where.

**Seeds.** Every random number of the command comes from
``numpy.random.SeedSequence([seed, DATASET_STREAMS[name], eye, ...])``: the seed of a
scan (``scan``: then the three numbers of the field, the number of the preset and the
number of the scan; its first 64-bit word is the seed), the fixation offset of a scene
(``fixation``: the field and the preset) and the side of an eye (``side``). So a scan
does not depend on which other eyes, fields or presets a command names, or in which
order. The scan of a seed is drawn by :func:`~vivarium_eye_vessels.octa.randomise.draw`
with the numbers of the randomiser, with those that its preset brings in their place
(``presets.RANDOMISER``) and with those of a params file in the place of both.

**Fixation and side.** A real picture is not centred on the fovea to the pixel, and
half of all pictures are of left eyes. The centre of a scene is the centre of its
field plus an offset of two normal numbers with a standard deviation of
``FIXATION_SD_MM`` per axis, each cut at 0.3 mm, and for a network that is given at
what the margin of the network leaves beyond the border that the preset reads. With
probability one half an eye is written as a left eye: every picture and every label
of it is flipped left to right as it is written. The places of a row are in the frame
of the eye before the flip. ``fixation=False`` and ``mirror=False`` switch each off.

**Work in pieces.** The unit of work is an eye, and no two eyes write a file of one
name: several processes with disjoint eyes may fill one directory at the same time, each
with ``finish=False``. The first writes ``run.json``; a later command is taken only if
its settings have the same digest. A scan is finished when its row exists, and the row
is written last: a run that was stopped is taken up again by the same command, which
skips the scans that have their row. A scene is finished when its row exists: a scene
without one is drawn again and its files are written again, with the same bytes. A row
holds no time, so two runs of one data set give the same rows and tables to the byte.
The closing step (:func:`finish_dataset`) reads ``run.json``, the rows and the truth
files, renders nothing, and writes what the scans share; it may be run again at any
time, by the version of the package that made the scans. It holds the digest of the
arrays of every truth file against ``truth_sha256`` of the row of its scene, and refuses
a file that cannot be read or that holds other arrays in one sentence that says how it
is written again: without the row of its scene the command that made the data set draws
the scene again. Other code that records the same version is refused as well, where its
``run.json`` holds other entries of a preset than this code records, or does not say
whether the eyes that it grew have side trees. The step refuses a
data set in which an eye lacks scans: a run was stopped, or is still at work. And it
refuses the scans of an eye whose networks do not describe one eye, or of which some
are of a network that was built with side trees and others of one that was not.

**The data dictionary.** ``TABLES`` (the columns of the four tables), ``PICTURES``
(every kind of picture file), ``labels.LABELS``, ``truth.VOLUMES`` (every array of a
volume file), ``NETWORK_TABLES`` (every column of the two tables of the network of a
scene and the keys of its description, which are those of the exchange format) and
:func:`other_files` are the one source of ``DATA_DICTIONARY.md``, ``labels.json`` and
``volumes.json``. :func:`check_dictionary` refuses a data set in which a table, one of a
network among them, has a column, a label file or a volume file an array, a type or a
shape, or a directory a file that the dictionary does not describe, or the reverse, and
the closing step then leaves the data set without a README. Held against the dictionary
are the files in the folders of a data set that end as its files do, and the files that
the scans share; anything else under the directory is something else's, and the closing
step names it in a note. Files of a scan or of a scene without a row are refused: a run
that was stopped leaves them, and the command that began the data set writes them again.
The dictionary of a run of networks of before the exchange format describes neither the
files of the truth nor the tables of the scenes and of the crossings.

**Side trees.** A run that grows its eyes builds their fields with side trees unless the
section ``capillaries`` of its params says ``side_trees`` 0, and ``run.json`` holds the
switch under ``params`` in either case; a run that is given networks takes a network that
was built with them as any other. A data set knows such a network by one thing, the key
``side_trees`` of its description, which holds a mapping, what the capillary model of the
package writes there. The column ``side_trees`` of ``scans.parquet`` says it for every
scan, the row of a scan holds that entry of the description under ``network``,
``dataset.json`` counts the scenes (``networks.scenes_with_side_trees``), and the README
says how many scenes have such a network, what side trees are, where the documents say
what is known of them, whose numbers they have, and which vessels the labels and the truth
call arteries and veins. Where such a scene was scanned under ``plex_3mm_matched`` or under
``plex_3mm_export`` it says how the numbers of the preset were chosen or fitted and what
readers made of the pictures. A data set without such a network has none of these sentences,
and where one of these two presets scanned such a data set it says that the numbers of the
preset were not set for its vessels. Two things are refused
of networks that are given: a description whose key ``side_trees`` holds anything but a
mapping that is not empty, since a network without side trees has no such key, and an
eye of which one network was built with side trees and another without, since two scenes
of one eye show the same vessels. The door of the networks refuses both before anything
is written, and the closing step the second, of the scans of an eye, since several
commands may fill one directory.

**The notice of a preset.** Some presets carry a notice of their own
(``presets.NONCOMMERCIAL``, ``presets.NOTICE``). A data set says what it was made
with: where such a preset rendered a scan, the README holds the notice, names those
presets and counts the scans of each, and names the folders of the volumes of their
scenes and scans (``truth/``, ``cells/``, ``shown/``) with the scenes of each;
``dataset.json`` holds their names (``noncommercial_presets``), the scenes of each
(``noncommercial_scenes``) and the notice (``notice``), and ``meta.json`` of every
harness folder of such a preset holds the notice as well (``notice``). In a data set
of the other presets the lists are empty, the notice is None, there and in the folders
of the harness, and the README has no such section. The help of the command marks the
presets that carry the notice, and a run with one of them prints a line that names
them and says where the notice stands. No preset is refused: which presets a data set
holds is the choice of whoever makes it.

**Every setting of a scan is rendered.** A scan is rendered as the randomiser draws
it, with its motion and its blinks: the acquisition takes every scan, and the labels
follow it through displaced B-scans, strips, dark lines, blinks and shadows.
``settings_not_rendered``, in ``run.json``, in ``dataset.json`` and in the row of
every scan, names the settings that a run left out of a scan, and is empty. What the
display of a device takes away no label follows: the row of a scan has for every slab how
much of ``visible_<slab>`` is black in the exported picture (``visible_black_<slab>``),
and the README the medians of the run, by preset and slab, with what makes a vessel black.

**What is refused.** What is wrong with the arguments is a ``ValueError`` that names
the entry, raised before an eye is grown, a table of a network read or a file
written; the command makes a usage error of it. Among it:

- a preset whose pattern has more than 512 A-scans a side or whose picture more than
  1,024 pixels: a scene and a picture take memory with the square of them, a params
  file can give any number, and at these bounds tests hold two scenes of 6 mm under
  2 GB, each with its truth, its scans and their labels: a stand-in, and the nerve
  head of a grown eye;
- a preset whose A-scans lie more than 20 um apart, unless the networks are of before
  the exchange format: the truth in depth of every scene is drawn on sample lines at
  most 2.5 um apart, eight to an A-scan at the most;
- a preset whose A-scans lie less than 0.075 um apart, with the same exception: the
  README of a data set says for the pitch of every preset how many sample lines lie
  inside a lumen of 6 um along the beam (``truth.THIN_LUMEN_UM``), and that count is
  made of 320 lines across a lumen at the most (``tubes.MOST_LINES_ACROSS``, four
  lines to an A-scan), so that such a run would write its scans and could not be
  closed;
- a run of which the chain would refuse a scan. The acquisition is asked whether it
  takes the nominal scan of every preset without motion, and then every scan that
  the command is to make, with the settings that the randomiser draws for it
  (``acquire.check_scan``): a rate of the motion below 0 or a smoothing that no filter
  takes is refused by the name of the preset, and a rate of events that gives one scan
  in some more events than a volume has B-scans by the name of that scan;
- a run whose networks are given and do not hold what its scenes need, as far as the
  names of their files and their descriptions say: no network of an eye in a field,
  more than one, a description that cannot be read, a network of the exchange format
  where the run reads those of before the format had a version, or the other way
  round, a flow that is solved where the run asks for none, or the other way round, a
  key ``side_trees`` that holds anything but a mapping that is not empty, and an eye of
  which one network was built with side trees and another without;
- a run that is to grow its eyes and whose params name, in the section ``plexus``,
  ``geometry``, ``layers`` or ``capillaries``, what the model of that section does not
  take: each section is asked of the ``parameters`` of its module, and the section of
  the capillary beds also of the door of the parameters of a field
  (``capillaries.check_parameters``), which needs no eye: a margin or a halo below 0, a
  longest piece that is no length and, unless the section says ``side_trees`` 0,
  every row of the node table drawn (``stems`` 0), drawn pieces of more than 0.017 mm
  (``tree_piece``), a halo below the reach of a side tree (``side_tree_farthest``) or
  below what a crown, a way or the drainage of the deep bed reads, and a number of the side
  trees, of the drawn vessels under them, of the crowns, of the ways or of the lines with
  which nothing is built;
- a run that is to grow its eyes with a solved flow (``flow``).

A directory that cannot take the data set is an
:class:`~vivarium_eye_vessels.retina.dataset.UnusableDirectory`. A network whose
tables or layer file cannot be read or that does not hold the field of its scene, an
eye that is not finished, an eye or a field that a model of the eye refuses to build
with the values that it is given, or cannot compute with them because one is of
another kind than the model takes, a scene whose truth cannot be drawn (a field at the
edge of its network, lumens that need a depth axis of more cells than a volume may
have, a truth that is not of one mind, more vessel about a field than the count of the
vessels through each other asks in parts of 2 um, pieces that lie on each other in
more places than that count looks at), a scan whose labels are refused, a scene or a
scan that needs more memory than the process may take, a file of a scene or of a scan
that cannot be written, as on a disk that is full, and a data set that is not what its
documents say, are a
:class:`~vivarium_eye_vessels.retina.dataset.DatasetError`: the run ends there, by the
name of the eye, of the scene or of the scan, and what it wrote before stays. Where a
write failed, a part of that file may stay as well: its scene or its scan has no row,
and the same command writes it again.

The command reads no real picture and writes none. Lengths are mm in the tables and
um where a name says so, but for what a network says of its eye (``anat_<name>`` and
``trait_<name>`` of the table of the eyes), which is in the units of the model that
made the network; places are in the frame of the growth engine (the fovea at the
origin, the optic disc at positive x, +y superior).
"""

from __future__ import annotations

import contextlib
import copy
import dataclasses
import hashlib
import importlib
import io
import json
import math
import operator
import os
import re
import tempfile
import textwrap
import time
import zipfile
import zlib
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import click
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import yaml
from PIL import Image

from vivarium_eye_vessels.octa import acquire, labels, randomise, raster, truth, tubes
from vivarium_eye_vessels.octa.presets import EVIDENCE as PRESET_EVIDENCE
from vivarium_eye_vessels.octa.presets import (
    FORMS,
    NOT_CLAIMED,
    NOT_CLAIMED_OF_ITS_CUT,
    NOTICE,
    OFF_BY_DEFAULT,
    PRESETS,
    RANDOMISER,
    RANDOMISER_EVIDENCE,
    Gaps,
    Preset,
    Sharpness,
    SlabRule,
    Uneven,
    Veil,
    digest,
    forms_of,
    preset,
    rests_on_all_scans,
    terms,
)
from vivarium_eye_vessels.octa.scene import (
    FINE_PER_A_SCAN,
    Scene,
    border_um,
    build_scene,
    legacy_network,
)
from vivarium_eye_vessels.octa.surfaces import Surfaces, from_layer_grid
from vivarium_eye_vessels.retina import interchange, network
from vivarium_eye_vessels.retina.dataset import (
    MAX_EYES,
    Column,
    DatasetError,
    UnusableDirectory,
    prepared_directory,
    seed_text,
    unfinished,
)

FORMAT_VERSION = 1
# The streams of random numbers of the command. Their numbers lie above those of the
# instrument (randomise.STREAMS) and, as those, above everything that an eye, a field,
# a preset or a scan can be in the key that follows them, and none is 0: numpy takes a
# seed in words of 32 bits, so that after a long seed a small number would spell the
# stream and the key of another seed.
DATASET_STREAMS: dict[str, int] = {"scan": 7101, "fixation": 7102, "side": 7103}
# Standard deviation of the fixation offset of a scene along each axis, mm.
FIXATION_SD_MM = 0.12

# The offset is cut at this distance along each axis, mm, and an eye is written as a
# left eye where its uniform number lies below this share.
_FIXATION_MOST_MM = 0.3
_LEFT_EYES = 0.5
# The fields that are named after a landmark, each with the first number of its code;
# a field that is given by its centre has the code _CENTRE_FIELD, and then the whole
# micrometres of its centre along x and along y, each shifted so that it is not below 0.
_NAMED_FIELDS: dict[str, int] = {"fovea": 0, "disc": 1, "temporal": 2}
_CENTRE_FIELD = 3
_CENTRE_SHIFT_UM = 1_000_000
# The centre of the field `temporal` in mm, and the widest field of a preset for which
# it is offered: a wider one would reach beyond what a network can be built for.
_TEMPORAL_MM = (-4.24, 4.24)
_TEMPORAL_WIDEST_MM = 3.0
# A scene has at most so many scans: the number of a scan has three digits in a name.
_MOST_SCANS = 1000
# The pattern of a preset of a data set has at most so many A-scans a side, and its
# picture so many pixels: a scene and a picture take memory with the square of them. The
# densest pattern of the presets has 500 A-scans. The bounds were set on a stand-in,
# under the 2 GB that a process may take on the machine of the build: at the next
# pattern that was measured, 640 A-scans and as many pixels, it took 2.1 GB on a device
# with one volume, and with pictures of 4,096 pixels the labels of 500 A-scans more than
# 4 GB. Megabytes are of 2**20 bytes, the most that a process held. Two tests hold a
# scene at the bounds under 2,048 MB, on a device with two volumes. One holds the
# stand-in, a scene of 6 mm with 430,000 pieces of vessel and its truth on the most
# depth cells that a volume may have, with three scans and their labels: 1,495 to 1,540
# MB in thirteen runs (with two scans, before the labels of a scan stood on less memory,
# 1,621 to 1,664 MB in eight runs, in the labels of its scan out of focus). The other
# holds the scene of a grown eye as the command writes it, the nerve head of eye 2003
# with one scan out of focus in which A-scans are displaced in both volumes and with its
# labels on both grids: with side trees, as the command grows an eye, 1,724 to 1,845 MB in
# seven runs, and 1,728 to 1,862 MB in ten before the lines of the deep bed were ways,
# eight of them on the eye that the seed gave before the template of the growth engine
# leaned, and up to 1,868 MB on the machines of the build on GitHub; 1,761 to 1,795 MB in
# fourteen runs without. Whatever else is said here of a
# grown eye is of one without side trees. Three things hold a grown scene there: the
# labels of a scan let go of what they read no more, what a scan could show is read
# before its labels, and a scene whose cells take more than `_MOST_KEPT_MB` for a beam
# keeps nothing for beams from one step of a scan to the next. Before them the field of
# 6 mm on the nerve head of eye 2006, with one scan in focus in which no A-scan was
# displaced, took 2.1 GB at the bounds (2,113 to 2,129 MB in four runs), in the labels
# of its scan; it takes 1,525.4 and 1,534.5 MB. Measured at the bounds with a device of
# two volumes and held by no test: scenes of 6 mm of the eyes 2003 and 2006, on the
# nerve heads, at the fovea and far temporal of it, with one to four scans, took 1,499.6
# to 1,822.3 MB (fifteen runs of eight commands), the most in what a scan with A-scans
# displaced in both volumes could show. With `plex_6mm`, a device of one volume, on 512
# A-scans with pictures of 512 pixels the nerve head of eye 2006 took 1,550.0 and
# 1,601.6 MB with four scans. Not measured: another eye, another scene with side trees,
# and a nerve head with lumen in more than 102 depth cells or a truth on more than 112.
# So the bounds are not shown to keep every scene of every eye under 2 GB, and a process
# that runs out of memory ends the command with one sentence that names the preset and
# its pattern.
_MOST_A_SCANS = 512
_MOST_PIXELS = 1024
# What a scene keeps for beams from one scan to the next goes by its size. Where the
# cells that the acquisition of a scan can have the scene keep for its beam, those of every
# volume at the A-scans, take more than this many megabytes (of 2**20 bytes), a run has
# the scene keep nothing for beams beyond the step that asked for it; a scene at or
# below the bound keeps what the scans of one beam share. The number is the largest of
# 448, 384, 320, 256, 192 and 128 with which every scene that was measured and then
# keeps stayed at or below 1,900 MB, in two runs each: with 448 the field of 6 mm at the
# fovea of eye 2003 at the largest pattern keeps (234 MB) and took 1,931.0 and 1,951.8
# MB, in the labels of a scan with A-scans displaced in both volumes; with 192 it keeps
# nothing and takes 1,686.6 and 1,691.9 MB. Keeping nothing costs seconds, where a later
# scan in focus would have found the cells and what the A-scans see of them kept, and no
# file.
_MOST_KEPT_MB = 192
# The name of an eye has at least so many digits, and an eye is at most this number,
# the largest that a column of whole numbers holds.
_LEAST_EYE_DIGITS = 5
_MOST_EYE = 2**63 - 1
# The sections of a params file: those of the eye and of its networks, and those of
# the instrument.
_OF_THE_EYE = ("plexus", "geometry", "layers", "capillaries")
_OF_THE_BEDS = _OF_THE_EYE[-1]
_SECTIONS = (*_OF_THE_EYE, "presets", "randomise", "labels")
# The key under which the description of a network says that it was built with side
# trees, with how they were grown and what became of them: the name of the switch of the
# capillary model, which writes it. A data set knows a network with side trees by this
# key and by nothing else, and the key counts only as what that model writes under it, a
# mapping that is not empty. The parameters of the capillary model whose names begin so
# are the numbers of the side trees, with those of the drawn vessels under them, of the
# three beds in lines, of the ways and of the crowns of the deep one and of the vessels
# between the beds.
_SIDE_TREES = "side_trees"
_NUMBERS_OF_SIDE_TREES = (
    "side_tree_",
    "line_",
    "superficial_patch_",
    "middle_",
    "deep_line_",
    "deep_edge_",
    "deep_eyes_",
    "deep_points_",
    "deep_crowns_",
    "deep_patch_",
    "deep_rim_",
    "deep_sway_",
    "deep_held_",
    "deep_drain_",
    "downhill_",
    "crown_",
    "pathway_lumen",
)
# What a run makes where its arguments do not say: this preset, this field, and of an eye
# that it grows a field with side trees, in which every eye has a deep bed of its own, with
# the halo that those ask for. This is the one place of the three. They belong
# together: the numbers of the preset and those of the side trees were set on pictures
# that were made with both (docs/validation.md, section 7.12). The parameters of the
# capillary beds themselves have ``side_trees`` 0, and so has whatever else builds a field.
_PRESET_BY_DEFAULT = "plex_3mm_export"
_FIELD_BY_DEFAULT = "fovea"
_BEDS_BY_DEFAULT = {_SIDE_TREES: 1}
_DEEP_BY_DEFAULT = {"deep_eyes_differ": 1}
_HALO_BY_DEFAULT = {"halo": 1.85}
# The two modules of the generator of capillary beds, and for every section of the
# params that is for an eye the module of retina/ whose ``parameters`` take it. They are
# loaded where an eye is grown or its parameters are asked, by their names; the first of
# the generator has the door of the parameters of a field as well, which is asked of
# the section of the capillary beds (``_OF_THE_BEDS``).
_GENERATOR = ("capillaries", "wiring")
_PARAMETERS_OF = {
    "plexus": "plexus",
    "geometry": "geometry",
    "layers": "layers",
    "capillaries": "bed_params",
}
# What each of those sections gives values for, as a README says it.
_MODEL_OF = {
    "plexus": "the growth engine",
    "geometry": "the vessel geometry",
    "layers": "the layer model",
    "capillaries": "the capillary model",
}
# What a network of the capillary model draws of the arterioles and venules of its
# eye, by the name of the rule in its description (``drawn``): the three rules that the
# package has (``retina.wiring``).
_DRAWN_BY_THE_RULE = {
    "stems": "it keeps the wider vessels as they are and lets every thinner vessel that "
    "leaves one of them end in a short stem",
    "every row": "it draws every one of them as it is",
    "stems with side trees": "it gives them lumens of its own, moves them off their course "
    "in the eye, so that they wind (`meander` of the "
    "record says how far at the most) and turn a corner where a branch leaves them (which "
    "moves them by up to `corners.farthest_mm` of the entry `side_trees` more, mm), keeps "
    "the wider ones, thinner towards their ends and "
    "without the ends that run into a vessel of the other type, turn round or run beside "
    "another vessel, and lets every thinner vessel that leaves one of them end in a short "
    "stem",
}
# What is said of a run that is to grow its eyes with a solved flow.
_NO_FLOW_OF_A_GROWN_EYE = (
    "An eye that is grown is scanned without a solved flow (flow, --flow): the solve of "
    "the capillary model is a diagnostic of a build and not the blood of an eye, and no "
    "picture, label or data set is made with its speeds. Without flow every vessel is "
    "rendered with its full signal. Networks that carry a solved flow can still be "
    "given (networks, --networks)."
)
# What is said of an eye of which one network was built with side trees and another
# without: by the door of the networks that are given, and by the closing step.
_ONE_KIND_FOR_AN_EYE = (
    "The networks of one eye are built with side trees or without them, all of them: "
    "two scenes of one eye show the same vessels."
)

# The folders of the evaluation harness: the name of the slab as the harness knows it,
# the slab of the preset whose picture it holds, its label folders with the policy of
# each, and the tests of the harness that it is for.
_HARNESS_LAYOUT = "octa-simset-1"
_HARNESS: tuple[tuple[str, str, dict[str, str], tuple[str, ...]], ...] = (
    (
        "svc",
        "superficial",
        {"all": "policy_all", "thick": "policy_thick", "thin": "policy_thin"},
        ("giarratano", "rose1_svc"),
    ),
    ("inner_retina", "all", {"large": "policy_large"}, ("octa500_3m",)),
    ("dvc", "deep", {"thin": "policy_deep"}, ("rose1_dvc",)),
)
# The harness takes the last tenth of the sorted names of a folder for its threshold
# and trains on the rest; it needs pictures of this many pixels a side at the least.
_HARNESS_SHARE = 10
_HARNESS_LEAST_PX = 96
# The beds of a network, with the label of a vessel between beds.
_BEDS = (*interchange.BEDS, interchange.CONNECTING)
# The words by which the evidence of a number says that it rests on a measurement over
# a whole label set, test part included: of a preset and of the randomiser, and of a
# policy.
_ALL_SCANS = "all 39 scans"
_ALL_PICTURES = "all pictures of the set"
# The real data sets that the evidence of a number can name, each by the words before
# its citation, which stands in brackets after them.
_REAL_SETS = (
    "ROSE-1",
    "UT-FSOCTA",
    "the Edmond controls",
    "OCTAGON",
    "AROMA",
    "the pictures of Sacconi et al. 2020, Singer et al. 2020, Terheyden et al. 2020, "
    "Kawai et al. 2021 and Zheng et al. 2026",
    "the traced regions of Giarratano et al. 2020",
    "OCTA-500",
)
# The words by which an entry of evidence says that a number is one of a search that set
# the numbers of a preset together with those of the capillary beds, those by which it
# says on pictures of which slab, those by which it says that the search held the number
# where it is, those by which it says that the number is one of the two searches over the
# camera alone, with what a README says of each, those by which it says that one count set
# the number, and those by which it says that readers chose it.
_A_SEARCH = "a search over the settings of bed and camera together"
_SEARCHED = ("on pictures of the superficial slab", "on pictures of the deep slab")
_HELD_BY_IT = "did not look for another"
_OF_THE_CAMERA_ALONE = {
    "a search over the noise of the inner zone and the display alone": (
        "the noise and the display of the superficial slab"
    ),
    "a search over what the removal of projections does to the deep slab": (
        "the deep slab: what the removal of projections does to it, its noise and its "
        "background"
    ),
}
_BY_ONE_COUNT = "one count on pictures of nine eyes"
_OF_READERS = " AI vision models put versions of the "
# The words by which an entry says that a measure of the package read its number on
# pictures, and in no form of the chain.
_A_READING = "line_wander of vnv/octa_measures.py"
# Those by which one says that its number was fitted before the chain was what it is, and those
# by which one says that it is how far pictures of several articles lie apart: in what, by the
# name of the number.
_FITTED_BEFORE = "earlier form of the chain"
_OF_WHAT_IS_PUBLISHED = "the number is the spread of what is published"
# Those by which one says that its number was fitted for the preset, with others, on scans as
# the device exports them, and those by which it says that this was in an earlier one of the
# fits of that preset.
_FITTED_ON_EXPORTS = "other numbers of the camera together"
_BY_AN_EARLIER_FIT = "the second fit of this preset held it"
# And those by which one says that it is a spread that was set by how far those scans lie apart.
_AS_FAR_AS_EXPORTS = "Tried in three steps, together with the other spreads between scans"
# And that by which the entry of the spread of a black says that it follows from that black.
_FROM_THE_BLACK = "D: derived from the black"
_LIE_APART_IN = {"display_gain_sd": "brightness", "speckle_sd": "speckle"}
_ROSE_TERMS = (
    "ROSE-1 is released by its authors on request, for academic research use only. "
    "Numbers that were measured on it are given here with its citation, as its terms "
    "allow; no picture and no label of it is in this data set, and commercial use of "
    "what rests on it needs the permission of its authors."
)
# The kinds of evidence of a number, by the letter with which its entry begins.
_KINDS_OF_EVIDENCE = {
    "P": "published",
    "D": "derived",
    "F": "fitted on real pictures or read from them",
    "E": "start values of experiments",
    "A": "assumed",
    "R": "read on a raw volume of a research system",
}
# The raw volume that the evidence of the forms names, by the words before its citation.
_RAW_VOLUME = "a raw OCT volume of one research system"
# What is said of the terms of real data whose citation does not carry them.
_TERMS = {
    "ROSE-1": _ROSE_TERMS,
    "OCTA-500": "The page of the set at its host, IEEE DataPort, names the licence "
    "Creative Commons Attribution, with a link to version 4.0 of it, and obliges whoever "
    "uses the set to cite one of its papers (read on 5 December 2026).",
    _RAW_VOLUME: "The registry entry of its record names the MIT License (DataCite, read "
    "on 5 December 2026). No number of a preset is a number of that volume: the entries "
    "name it for what it shows of the law of a look.",
}
# The test part of a real label set, by the name of the set.
_TEST_PARTS = {
    "the traced regions of Giarratano et al. 2020": "its regions 31 to 55",
    "ROSE-1": "its test folder",
}
_NO_REAL_PICTURE = (
    "No picture and no label of a real data set is in this data set, and none was read "
    "to make it: what the real sets gave is numbers, which stand with their citations."
)
# Where the documents of the package say what its eyes and their capillary beds are
# known to miss, what was measured on the beds, on what the numbers of the beds were
# set, and what the real data and their terms are. The README of a data set points
# there, and a test holds each of these sections against the documents.
_IN_THE_REPOSITORY = "in the repository of the package"
_KNOWN_DIFFERENCES = "`docs/model.md`, section 10,"
_BEDS_MEASURED = "`docs/validation.md`, section 3.9,"
_BEDS_SET_ON = "`docs/model.md`, section 12.13"
# Where the documents say how a field is built with side trees, what its numbers rest on
# and what is not known of such a field, and what side trees are: a README says both of a
# network with side trees.
_SIDE_TREES_KNOWN = "`docs/model.md`, section 12.15,"
# Where the documents report how the numbers of side trees and of one preset were chosen
# on published pictures and what readers made of the pictures, and what a README says of
# it where that preset scanned an eye with side trees. A test holds it against the
# document.
_PICTURES_READ = "`docs/validation.md`, section 7.9,"
_READ_UNDER = "plex_3mm_matched"
_FITTED_UNDER = "plex_3mm_export"
_BESIDE_PUBLISHED_PICTURES = (
    f"The numbers of `{_READ_UNDER}` were chosen so that pictures of 3 mm at the fovea come "
    "near published pictures of healthy eyes, five of the superficial and four of the deep "
    "slab, from five articles. That likeness is what they were chosen for, and proves "
    "nothing about other pictures. Those of the side trees and of the capillary beds were "
    "chosen with them at first, and forty-one of these were set anew since, beside scans as "
    f"a device saves them, under `{_FITTED_UNDER}` (`docs/validation.md`, section 7.12). "
    "Readers who did not know which was which said of pictures side by side whether each is "
    "published or simulated; they were AI vision models, not graders and not "
    f"ophthalmologists. In the last two tests under `{_READ_UNDER}`, with the vessels of "
    "before, eight of them for either slab saw four scans of nine eyes on which these "
    "numbers were not chosen beside the four published pictures. The scans were drawn as "
    "this command draws them, but without a blink, a shadow, a defocus or a tilt, and were "
    "resized as the printed pictures were; the eyes were picked so that the dark middle of "
    "their deep slab would be as large as in those pictures, as about one eye in five has "
    "it. Of the superficial slab the readers called 20 of 32 pictures of the model real and "
    "17 of 32 published ones: they did not know which kind is the real one. Of the deep "
    "slab they called 9 of 32 pictures of the model real and 24 of 32 published ones, and "
    "all eight told the two kinds apart. With the vessels as they are now no such test was "
    "made; readers who put versions in the order of their likeness to the published "
    "pictures found the new ones no nearer to these than those of before. This says nothing "
    "of fields away from the fovea or of fields of 6 mm, and no human grader has seen such "
    "pictures in a blind test"
)
# The same for the preset whose look was fitted on scans as the device exports them; and
# where the rows of its pictures stand beside those of the scans.
_EXPORTS_READ = "`docs/validation.md`, section 7.12,"
_EXPORTS_MEASURED = "`docs/validation.md`, section 7.11,"
_BESIDE_EXPORTS = (
    f"The numbers of the look of `{_FITTED_UNDER}` were fitted, on eyes of the model with "
    "side trees, or set by single readings, to 73 real scans of 3 mm at the fovea as one device saved them (AROMA, "
    "doi:10.5281/zenodo.18258095, CC BY 4.0), and forty-one numbers of the side trees and "
    "of the capillary beds were chosen beside the same scans by readers. The contrast of "
    f"those scans is softer than that of the printed pictures by which `{_READ_UNDER}` was "
    f"set. That pictures of `{_FITTED_UNDER}` are near them is what the numbers were chosen "
    "for, and nothing is said of scans that were not used, of another field or of another "
    "device. Readers who did not know which was which, AI vision models and not graders, "
    "eight for either slab, saw scans of twelve eyes that nobody had looked at among 48 of "
    "the real scans, each of them six of either kind. The scans were those that this command "
    "wrote with its defaults until 31 December 2026. In neither slab do they pass for real ones. In the deep slab "
    "the readers called 25 of 48 scans of the model real and 29 of 48 real ones; but all 25 "
    "calls came from the five readers who were shown a scan with the trace of a blink, which "
    "they took for the mark of a real one, and the three others had every picture right. "
    "Without a blink, on twelve other eyes, sixteen readers called none of 64 deep scans of "
    "the model real and all of 64 real ones. Since that day every eye has a deep bed with "
    f"numbers of its own and `{_FITTED_UNDER}` has 39 of its numbers set anew: of such scans "
    "of the same twelve eyes sixteen new readers called 12 of 64 deep ones real, and 59 of 64 "
    "real ones, and eight readers 11 of 32 superficial ones, and 25 of 32 real ones. In the "
    "superficial slab of before the first readers called 47 of 48 scans of the model real and 13 of 48 real "
    "ones: they took the one for the other. What sets a superficial scan of the model apart, as "
    "the readers of before name it: a joined net of fine vessels, where the device shows separate "
    "short strokes with free ends; one closed rim about the dark middle, where the device "
    "shows a frayed or broken one; notches along the wider vessels; and faint streaks along "
    "the rows in the dark middle. What sets a deep one apart: places where vessels gather "
    "that are too many, too even in distance and too complete, with spokes from all sides; "
    "short kinked pieces of capillaries; the same density, brightness and sharpness from "
    "corner to corner; no soft grey bands where a wide vessel lies above; and a dark middle "
    "that is large and always a long oval. No human grader has seen such pictures in a blind "
    "test"
)
# The share of vessel pixels on networks with side trees, as the documents report it.
_DENSITY_WITH_SIDE_TREES = (
    "On networks with side trees the share was larger still under `plex_3mm` and under "
    f"`{_READ_UNDER}`, 0.376 and 0.404 in the superficial slab and 0.151 and 0.150 in the deep "
    "one (`docs/validation.md`, section 7.10, which did not read the slab of the whole retina), "
    f"and under `{_FITTED_UNDER}` it was 0.286, 0.327 and 0.118 in the three slabs "
    f"({_EXPORTS_MEASURED} "
    "says which of these are near the real ones)"
)
_SIDE_TREES_ARE = (
    "small arterioles and venules that leave the drawn vessels and branch, grown once "
    "for an eye, with three of the four capillary beds laid in lines, the superficial one "
    "between them and the deep one about small venule trees of its own, its crowns"
)
_REFERENCE_DATA = "`docs/validation.md`, section 1,"
# Where the documents report the measurement that held pictures of this package against
# the real scans of a public set, and what a README says of it: of what it was made and
# when, the real scans with the citation of their set, and the share of vessel pixels by
# the fixed rule of the measures that it read, for every slab the median of the rendered
# pictures and that of the real scans. A test holds each against the document. Its eyes
# had no side trees.
_FIRST_MEASUREMENT = "`docs/validation.md`, section 7.8,"
_MEASURED_ONCE = (
    "24 scans of eight eyes under `plex_3mm`, in a field of 3 mm at the fovea, on 6 "
    "December 2026"
)
_REAL_SCANS_MEASURED = "79 real scans of AROMA (doi:10.5281/zenodo.18258095, CC BY 4.0)"
# Those of them as the device saves them, on which the last fit of a preset was made.
_SAVED_SCANS_MEASURED = "73 saved scans of AROMA (doi:10.5281/zenodo.18258095, CC BY 4.0)"
_DENSITY_MEASURED = (
    ("the superficial slab", 0.32, 0.29),
    ("the slab of the whole retina", 0.41, 0.32),
    ("the deep slab", 0.09, 0.07),
)
# What the document of the model says there of the numbers of the capillary beds and
# of the test parts of real label sets, with the names of the sets as a README has them.
_BEDS_AND_TEST_PARTS = (
    "none leans on a test part of a real label set, not on the test folder of ROSE-1, "
    "not on the regions 31 to 55 of the traced regions of Giarratano et al. 2020, and "
    "not on OCTA-500"
)
# The policy whose cut is calibrated on pictures (labels.CALIBRATIONS); a calibration
# is one for pictures whose pixel has its size to this many um, a nanometre.
_CALIBRATED_POLICY = "policy_large"
# The policy that marks as much as its rater, under one preset.
_POLICY_OF_A_RATER = "policy_all"
_SAME_PIXEL_UM = 1e-3
# The places of a preset at which its superficial slab ends and at which its deep one
# begins: one border, or two.
_CUT, _TOP_OF_THE_DEEP = "slabs.superficial.bottom", "slabs.deep.top"

# The files that the scans of a data set share, the folders of the files of its scans
# and the endings of those files: what lies there is held against the data dictionary.
_RUN_FILE, _DATASET_FILE, _LABELS_FILE = "run.json", "dataset.json", "labels.json"
_VOLUMES_FILE = "volumes.json"
# The name under which a command that begins a data set writes its run.json, before the
# file is given its name: with the number of its process.
_RUN_UNDER_WAY = r"run\.json\.\d+\.part"
# What run.json holds of every preset of a run. The closing step reads these entries: a
# data set whose run.json holds others of a preset was begun by other code than this.
_OF_A_PRESET = (
    "number",
    "digest",
    "replaced",
    "randomise",
    "slabs",
    "policies",
    "forms",
    "fields",
)
_README, _DICTIONARY = "README.md", "DATA_DICTIONARY.md"
_ROWS, _TIMES = "scans", "times"
# The folders of what a data set holds in depth: the files of the network of a scene,
# its truth volume, the cells of the instrument, the rows of the scenes, and what a
# scan could show. The first four hold files of a scene, under its name.
_NETWORKS, _TRUTHS, _CELLS, _SCENE_ROWS, _SHOWN = (
    "networks",
    "truth",
    "cells",
    "scenes",
    "shown",
)
_OF_A_SCENE = (_NETWORKS, _TRUTHS, _CELLS, _SCENE_ROWS)
_FOLDERS = (
    "images",
    "raw",
    "labels",
    "labels_fine",
    "labels_png",
    _ROWS,
    _TIMES,
    *_OF_A_SCENE,
    _SHOWN,
    "harness",
)
_ENDINGS = (".png", ".npz", ".json", ".parquet")
# How the names of the four files of a network end, and how the name of a label on the
# fine grid does.
_NETWORK_FILES = ("_nodes.parquet", "_segments.parquet", "_layers.npz", ".json")
_FINE = "_fine"
# What is held against a file of a data set, by its kind, and how many of the things
# that do not fit a refusal names.
_TABLE, _PICTURE, _ARRAYS, _FILE = "table", "picture", "arrays", "file"
_MOST_PROBLEMS = 5


# ----------------------------------------------------------------------------
# the data dictionary
# ----------------------------------------------------------------------------
_TEXT, _WHOLE, _NUMBER, _TRUTH, _JSON = (
    "text",
    "whole number",
    "number",
    "true or false",
    "JSON text",
)
# How a column of each kind is held in a table.
_ARROW = {
    _TEXT: pa.string(),
    _JSON: pa.string(),
    _WHOLE: pa.int64(),
    _NUMBER: pa.float64(),
    _TRUTH: pa.bool_(),
}
_SETTINGS = (
    Column(
        "signal",
        _NUMBER,
        "log10",
        "Setting of the scan: the logarithm, base 10, of its reflectance relative to "
        "the median scan of the device.",
    ),
    Column(
        "display_gain",
        _NUMBER,
        "factor",
        "Setting of the scan: a factor on the picture before the display curve, or, under a "
        "preset with the `gain_rule` `white`, on what of it lies above the black.",
    ),
    Column(
        "black_shift",
        _NUMBER,
        "V",
        "Setting of the scan: what is added to the black level of the display.",
    ),
    Column(
        "speckle",
        _NUMBER,
        "factor",
        "Setting of the scan: a factor on the speckle.",
    ),
    Column(
        "background",
        _NUMBER,
        "factor",
        "Setting of the scan: a factor on the static noise.",
    ),
    Column(
        "defocus_um",
        _NUMBER,
        "um",
        "Setting of the scan: a width that is added in quadrature to the beam.",
    ),
    Column(
        "tilt",
        _NUMBER,
        "log10",
        "Setting of the scan: the loss of reflectance from one edge of the field to the "
        "other.",
    ),
    Column(
        "tilt_angle",
        _NUMBER,
        "radians",
        "Setting of the scan: the direction across the field in which the tilt falls.",
    ),
    Column(
        "vignette",
        _NUMBER,
        "log10",
        "Setting of the scan: the loss of reflectance in the corners of the field.",
    ),
    Column("floaters", _WHOLE, "count", "Setting of the scan: the shadows of opacities."),
    Column(
        "blinks",
        _WHOLE,
        "count",
        "Setting of the scan: the bands of B-scans without signal.",
    ),
    Column(
        "motion",
        _NUMBER,
        "factor",
        "Setting of the scan: a factor on the rates of the events and strips of "
        "residual motion and on their offsets, on the share of the B-scans that are "
        "raised a little, and, where a preset has them, on the steps of the drift of the "
        "eye, on the number and the steps of its seams and on how much its `sharpness` "
        "changes with the rows and the place.",
    ),
    Column(
        "tails",
        _NUMBER,
        "factor",
        "Setting of the scan: a factor on the weight of the copy that a vessel leaves "
        "in a deeper slab.",
    ),
    Column(
        "processing",
        _NUMBER,
        "factor",
        "Setting of the scan: a factor on what the software of the device takes away "
        "(row offsets, a local background, a wide one).",
    ),
)
# What a piece of vessel is that is longer than a label takes a piece to be, and what
# that costs a label: the data dictionary and the README say it in these words.
_LONGER_PIECE = "longer than 15 um in space"
_WHAT_A_LONGER_PIECE_COSTS = (
    "a label takes the slab of a piece from the depth cells at its middle, which a longer "
    "piece leaves along its course"
)
_COUNTS_OF_SCENE = (
    Column(
        "segments_in_field",
        _WHOLE,
        "count",
        "Pieces of the network that can reach the grid of the scene: the field and "
        "eight A-scans beyond it on every side.",
    ),
    Column(
        "segments_too_thin",
        _WHOLE,
        "count",
        "Of those, pieces that are too thin to be drawn.",
    ),
    Column(
        "segments_outside_depth_axis",
        _WHOLE,
        "count",
        "Of those, pieces whose lumen the depth cells of the scene do not hold. " "Always 0.",
    ),
    Column(
        "segments_over_15um",
        _WHOLE,
        "count",
        f"Of those, pieces that are {_LONGER_PIECE}: {_WHAT_A_LONGER_PIECE_COSTS}.",
    ),
    Column(
        "segments_without_speed",
        _WHOLE,
        "count",
        "Of those, pieces without a speed of their blood: each is rendered with its "
        "full signal.",
    ),
    Column(
        "segments_with_speed_0",
        _WHOLE,
        "count",
        "Of those, pieces whose blood is at rest: each gives no signal.",
    ),
)

_UNITS, _DEPTH_UM = truth.UNITS, raster.DZ_UM
_FINE_PIXELS = FINE_PER_A_SCAN * FINE_PER_A_SCAN
# How near the lines of a README give the lumen label of a slab from the cover of an eye
# that is written as a left eye: they take the mean of the fine pixels of a row in the
# other order than the label was made in, and a sum of 32-bit numbers depends on its
# order in its last digits. For the sixteen shares of an A-scan, none above 1, that is
# less than a millionth of a share in whatever order they are added.
_LEFT_LABEL_WITHIN = "a millionth"
# What a data dictionary says in the place of the value without a vessel for an array
# of a truth file that has a value in every voxel, with lumen or without.
_EVERY_VOXEL = "every voxel has one"
# The voxel for which the lines of a README give the place of its centre.
_A_VOXEL = (12, 3, 5)
_BED_NUMBERS = f"{_BEDS[0]} to {_BEDS[-1]}"
_ORIGIN = (
    "`origin_mm` of the truth file of the scene: the place of the centre of voxel "
    "(0, 0, 0), in the frame of the node table of its network."
)
_STEP = "`step_mm` of the truth file of the scene: what one step along an axis adds."
_COUNT_OF_CROSSINGS = "Rows of crossings.parquet of the scene"

# The four tables by the names of their files, each with what a row of it is and with
# its columns in their order. In the name of a column <slab> stands for the name of a
# slab, <name> for the name of a landmark or of a trait, <kind> for a kind of vessel
# and <n> for the number of a bed: such a column is there once for each of them.
TABLES: dict[str, tuple[str, tuple[Column, ...]]] = {
    "scans.parquet": (
        "One row per scan: one acquisition of a scene, which is an eye, a field of view "
        "and a preset. The row of a scan is also the file scans/<id>.json.",
        (
            Column(
                "id",
                _TEXT,
                "",
                "Name of the scan and of its files: e<eye>_f<field>_p<number of the "
                "preset>_s<scan>, the eye padded with zeros so that names sort by eye.",
            ),
            Column(
                "scene",
                _TEXT,
                "",
                "Name of the scene of the scan, which is its eye, its field of view and "
                "its preset: the name of the scan without its last part, _s<scan>. "
                "Where a data set holds files of a scene, their names begin with it.",
            ),
            Column(
                "eye",
                _WHOLE,
                "",
                "Number of the eye. An eye that the package grows has it as its seed.",
            ),
            Column(
                "field",
                _TEXT,
                "",
                "Field of view: fovea, disc, temporal, or c<x>_<y> for a centre that "
                "was given in mm, with its signed whole micrometres.",
            ),
            Column(
                "preset",
                _TEXT,
                "",
                "Name of the preset: a device, its scan pattern and its export "
                "software. dataset.json has every number of it.",
            ),
            Column(
                "scan", _WHOLE, "", "Number of the scan among those of its scene, from 0."
            ),
            Column(
                "seed",
                _TEXT,
                "",
                "Seed of the scan, a whole number below 2^64 written in digits. With "
                "its scene it fixes every random number of the pictures.",
            ),
            Column("field_mm", _NUMBER, "mm", "Side of the square field of the picture."),
            Column(
                "pixels",
                _WHOLE,
                "count",
                "Pixels along a side of every picture and of every label of the scan.",
            ),
            Column("pixel_um", _NUMBER, "um", "Side of one pixel: 1000 field_mm / pixels."),
            Column(
                "centre_x_mm",
                _NUMBER,
                "mm",
                "x of the centre of the picture in the frame of the eye, before an eye "
                "is mirrored: the centre of the field with the fixation offset.",
            ),
            Column("centre_y_mm", _NUMBER, "mm", "y of the centre of the picture."),
            Column(
                "fixation_x_mm",
                _NUMBER,
                "mm",
                "Fixation offset along x: how far the centre of the picture lies from "
                "the centre of its field.",
            ),
            Column("fixation_y_mm", _NUMBER, "mm", "Fixation offset along y."),
            Column(
                "mirrored",
                _TRUTH,
                "",
                "True for an eye that is written as a left eye: every picture and "
                "every label of it is flipped left to right.",
            ),
            *_SETTINGS,
            Column(
                "settings_not_rendered",
                _TEXT,
                "",
                "The settings of the scan that were drawn and not rendered: their "
                "names with commas between, each of which would stand in its column at "
                "the value at which its step does nothing. Empty where every setting "
                "was rendered, as it is in every scan of this version of the format.",
            ),
            Column(
                "events",
                _JSON,
                "",
                "The events of residual motion, a list for each volume of the scan: "
                "for each event the B-scan at which it begins, the kind of its line, "
                "the strength or the gain of that line, its width, its step in um "
                "along x and y, and the B-scans for which it is held. The B-scans of "
                "the first volume are the rows of A-scans, counted from 0 at the "
                "superior edge, and those of the second the columns of A-scans, "
                "counted from 0 at the edge of the smallest x. B-scans and steps are "
                "in the frame of the eye, before an eye is mirrored. In the pictures "
                "and the labels of an eye that is written as a left eye a row of "
                "A-scans keeps its number, and column c of the A-scans lies at column "
                "pixels - 1 - c where a picture has one pixel for an A-scan, as the "
                "pictures of the presets of the package have; x runs from right "
                "to left there, so a step along x is seen the other way round.",
            ),
            Column(
                "strips",
                _JSON,
                "",
                "The strips of the merged picture of a device with two volumes: for "
                "each its axis (0: rows of A-scans, 1: columns), its first line, its "
                "step in um along x and y, and the lines for which it is held. Lines "
                "and steps are counted as those of the events.",
            ),
            Column(
                "blink_bands",
                _JSON,
                "",
                "The bands of B-scans that blinks took, a list for each volume: for "
                "each band its first B-scan and the B-scans that it was drawn to "
                "cover, of which those within the scan are lost. B-scans are counted "
                "as those of the events.",
            ),
            Column(
                "plateau_gain",
                _NUMBER,
                "factor",
                "The unit V of the scan over the signal of free flow: the level at "
                "which the picture shows the plateau of its wide vessels.",
            ),
            Column(
                "white",
                _NUMBER,
                "V",
                "The level that the display of the scan shows as white.",
            ),
            Column(
                "beam_um",
                _NUMBER,
                "um",
                "Full width at half maximum of the beam of the scan: that of the "
                "preset with the defocus of the scan.",
            ),
            Column(
                "limited",
                _WHOLE,
                "count",
                "A-scans, counted in every volume of the scan, whose displacement was "
                "cut to what the beam of the scan lets an A-scan be displaced by.",
            ),
            Column(
                "a_scans_displaced",
                _WHOLE,
                "count",
                "A-scans that read another place than their own in a volume of the "
                "scan: those with a shift other than 0, each counted once. For a scan "
                "with 0 the volumes of its scene lie under its pictures A-scan for "
                "A-scan.",
            ),
            Column(
                "a_scans_beside_field",
                _WHOLE,
                "count",
                "Of those, A-scans of which a fine pixel was read beside the field in "
                "a volume of the scan, where no file of the data set holds what was "
                "read.",
            ),
            Column(
                "voxels_shown",
                _WHOLE,
                "voxels",
                "Voxels in which the scan could have shown flow: the sum of `shown` of "
                "its file under shown/. -1 in a data set of networks of before the "
                "exchange format, which has no such file.",
            ),
            Column(
                "voxels_shown_outside_axis",
                _WHOLE,
                "voxels",
                "Voxels in which the scan could have shown flow by the same rule, in "
                "depth cells of the instrument that the volumes of its scene do not "
                "hold: its file under shown/ leaves them out. The depth axis of a scene "
                "holds every lumen over its field; the beam of an A-scan at the border, "
                "and an A-scan that was displaced, also read a vessel beside the field, "
                "which can lie above or below that axis. 0 in nearly every scan; -1 in a "
                "data set of networks of before the exchange format.",
            ),
            Column("network_nodes", _WHOLE, "count", "Nodes of the network of the scene."),
            Column(
                "network_segments",
                _WHOLE,
                "count",
                "Straight pieces of vessel of the network of the scene.",
            ),
            *_COUNTS_OF_SCENE,
            Column(
                "lumen_outside_slabs",
                _NUMBER,
                "share",
                "Share of the lumen under the beam that lies in none of the slabs of "
                "the scan.",
            ),
            Column(
                "lumen_fraction_<slab>",
                _NUMBER,
                "share",
                "Share of the field that lies over lumen in the slab. Empty for a "
                "preset that was not rendered in that slab.",
            ),
            Column(
                "lumen_unseen_<slab>",
                _NUMBER,
                "share",
                "Share of the lumen of the slab that no A-scan sees, because it lies "
                "under as many looks of blood as the device sees.",
            ),
            Column(
                "visible_black_<slab>",
                _NUMBER,
                "share",
                "Share of the pixels of the label visible_<slab> that are black in the "
                "exported picture of the slab: the label is of the picture before its "
                "display. Black is the grey of a place without any signal: 0, or in a "
                "scan whose black, that of the display with its black_shift, lies below "
                "0 V the few grey levels at which such a place then stands. Empty where "
                "the label marks no pixel.",
            ),
            Column(
                "flow_solved",
                _TRUTH,
                "",
                "Whether the network of the scene carries a solved flow. Without one "
                "every vessel is rendered as if its blood were fast, with its full "
                "signal, but for a piece to which the network gives a speed all the "
                "same, which is rendered by that speed: segments_without_speed counts "
                "the pieces that have none.",
            ),
            Column(
                "side_trees",
                _TRUTH,
                "",
                "Whether the network of the scene was built with side trees, as its "
                "description says: true where the description has the key "
                f"`{_SIDE_TREES}`, which holds a mapping, what the capillary model of "
                "the package writes for a field that it built with side trees, the "
                "small arterioles and venules that leave the drawn vessels and branch. "
                "A network of another maker without that key is not known as one.",
            ),
            Column(
                "network_parameters",
                _TEXT,
                "",
                "SHA-256 of the parameters with which the network of the scene was "
                "made, as its description gives them, written as JSON with sorted keys.",
            ),
            Column(
                "notes",
                _JSON,
                "",
                "What the scene says of its network, a list of sentences: a slab that "
                "is nearly empty, a flow that is not solved.",
            ),
            Column(
                "run",
                _TEXT,
                "",
                "Digest of the settings that every scan of the data set shares "
                "(run.json).",
            ),
        ),
    ),
    "eyes.parquet": (
        "One row per eye.",
        (
            Column("eye", _WHOLE, "", "Number of the eye."),
            Column(
                "seed",
                _TEXT,
                "",
                "Seed of the eye as the description of its networks gives it, written "
                "in digits.",
            ),
            Column(
                "mirrored",
                _TRUTH,
                "",
                "True for an eye that is written as a left eye.",
            ),
            Column(
                "fovea_x_mm",
                _NUMBER,
                "mm",
                "x of the centre of the fovea, which is the origin of the frame.",
            ),
            Column("fovea_y_mm", _NUMBER, "mm", "y of the centre of the fovea."),
            Column(
                "disc_x_mm",
                _NUMBER,
                "mm",
                "x of the centre of the optic disc. Empty where the description of "
                "the networks names no disc.",
            ),
            Column("disc_y_mm", _NUMBER, "mm", "y of the centre of the optic disc."),
            Column("disc_radius_mm", _NUMBER, "mm", "Radius of the optic disc."),
            Column(
                "anat_<name>",
                _NUMBER,
                "",
                "Every other number that the description of the networks gives among "
                "the landmarks of the eye, under its name there: a place as two "
                "columns, <name>_x and <name>_y, and what lies inside an entry under "
                "the names of both, as the traits of the individual eye under "
                "anat_eye_<name>. Lengths are mm, and what is no length has no unit. "
                "Every network of the exchange format gives two such traits, the "
                "factors on the lumens of the eye and of its veins (anat_eye_caliber, "
                "anat_eye_vein_to_artery). Of an eye that the package grew the columns "
                "hold the radius of the optic cup and every trait that the growth "
                "engine drew for the eye: lengths in mm, ratios in radii of the disc, "
                "an elongation and a count, which is written as a number. The function "
                "`anatomy` of the module vivarium_eye_vessels.retina.plexus explains "
                "each name.",
            ),
            Column(
                "trait_<name>",
                _NUMBER,
                "",
                "Every number that the description of the networks gives among the "
                "traits of the eye, under its name there, in the unit of the model that "
                "made the network, which need not be that of the tables. A network of "
                "the capillary model of the package gives the traits of its layer "
                "model: lengths in um and not in mm, angles in degrees, a blood flow in "
                "uL per minute, and factors and a share of a turn without a unit. The "
                "class `Layers` of the module vivarium_eye_vessels.retina.layers "
                "explains each name with its unit.",
            ),
            Column(
                "scenes",
                _WHOLE,
                "count",
                "Scenes of the eye in the data set: its fields of view times its " "presets.",
            ),
            Column("scans", _WHOLE, "count", "Scans of the eye in the data set."),
            Column(
                "network_nodes",
                _WHOLE,
                "count",
                "Nodes of the networks of those scenes, a network counted once for "
                "every scene that was made of it.",
            ),
            Column(
                "network_segments",
                _WHOLE,
                "count",
                "Straight pieces of vessel of the networks of those scenes, counted in "
                "the same way.",
            ),
        ),
    ),
    "scenes.parquet": (
        "One row per scene: an eye, a field of view and a preset, with the grid and the "
        "numbers of its truth volume. The row of a scene is also the file "
        "scenes/<prefix>.json.",
        (
            Column(
                "scene",
                _TEXT,
                "",
                "Name of the scene and of its files (<prefix>): e<eye>_f<field>_p<number "
                "of the preset>, the eye padded with zeros.",
            ),
            Column("eye", _WHOLE, "", "Number of the eye."),
            Column("field", _TEXT, "", "Field of view, as in scans.parquet."),
            Column("preset", _TEXT, "", "Name of the preset."),
            Column(
                "mirrored",
                _TRUTH,
                "",
                "True for an eye that is written as a left eye: every volume of the "
                "scene is flipped along its columns, as its pictures are.",
            ),
            Column(
                "run",
                _TEXT,
                "",
                "Digest of the settings that every scan of the data set shares "
                "(run.json).",
            ),
            Column(
                "centre_x_mm",
                _NUMBER,
                "mm",
                "x of the centre of the field in the frame of the eye, before an eye is "
                "mirrored, at full precision: the centre of the field with the fixation "
                "offset.",
            ),
            Column("centre_y_mm", _NUMBER, "mm", "y of the centre of the field."),
            Column("field_mm", _NUMBER, "mm", "Side of the square field."),
            Column(
                "a_scans",
                _WHOLE,
                "count",
                "A-scans along a side of the field: the rows and the columns of every "
                "volume of the scene.",
            ),
            Column(
                "pitch_um",
                _NUMBER,
                "um",
                "Distance between two A-scans: 1000 field_mm / a_scans. A voxel is that "
                f"wide and {_DEPTH_UM:g} um deep.",
            ),
            Column(
                "pixels",
                _WHOLE,
                "count",
                "Pixels along a side of the pictures and the labels of the scene. Where "
                "this is another number than a_scans, the preset exports another grid "
                "than that of its A-scans: a pixel and a voxel then meet in "
                "millimetres only.",
            ),
            Column(
                "first_cell",
                _WHOLE,
                "",
                "The instrument's number of the first depth cell of the volumes of the "
                "scene: index k along depth is the cell first_cell + k, which holds "
                f"the depths from {_DEPTH_UM:g} (first_cell + k) um below the inner "
                "limiting membrane.",
            ),
            Column(
                "cells",
                _WHOLE,
                "count",
                f"Depth cells of the volumes of the scene: {truth.CELLS} from cell "
                f"{truth.FIRST_CELL} on the standard axis, and blocks of "
                f"{truth.BLOCK_CELLS} more where a lumen lies above or below it.",
            ),
            Column(
                "lines",
                _WHOLE,
                "count",
                "Sample lines along one side of an A-scan, on which the lumen of a "
                "voxel is measured.",
            ),
            Column("origin_depth_mm", _NUMBER, "mm", f"{_ORIGIN} Its depth."),
            Column("origin_y_mm", _NUMBER, "mm", f"{_ORIGIN} Its y."),
            Column("origin_x_mm", _NUMBER, "mm", f"{_ORIGIN} Its x."),
            Column("step_depth_mm", _NUMBER, "mm", f"{_STEP} To the depth."),
            Column(
                "step_y_mm",
                _NUMBER,
                "mm",
                f"{_STEP} To y: negative, because rows run from superior down.",
            ),
            Column(
                "step_x_mm",
                _NUMBER,
                "mm",
                f"{_STEP} To x: negative in an eye that is written as a left eye.",
            ),
            Column("network_nodes", _WHOLE, "count", "Nodes of the network of the scene."),
            Column(
                "network_segments",
                _WHOLE,
                "count",
                "Straight pieces of vessel of the network of the scene.",
            ),
            Column("voxels_lumen", _WHOLE, "voxels", "Voxels with `lumen > 0`."),
            Column("voxels_vessel", _WHOLE, "voxels", "Voxels with `vessel` 1."),
            Column("voxels_centreline", _WHOLE, "voxels", "Voxels with `centreline >= 0`."),
            Column(
                "first_lumen_cell",
                _WHOLE,
                "index along depth",
                "The first plane that holds lumen; -1 without lumen.",
            ),
            Column(
                "last_lumen_cell",
                _WHOLE,
                "index along depth",
                "The last plane that holds lumen; -1 without lumen.",
            ),
            Column(
                "voxels_two_kinds",
                _WHOLE,
                "voxels",
                "Voxels in which `kinds` names more than one kind of vessel.",
            ),
            Column(
                "voxels_two_beds",
                _WHOLE,
                "voxels",
                "Voxels in which `beds` names more than one bed.",
            ),
            Column(
                "voxels_artery_and_vein",
                _WHOLE,
                "voxels",
                "Voxels in which `kinds` names an artery and a vein.",
            ),
            Column(
                "centreline_voxels_below_half",
                _WHOLE,
                "voxels",
                f"Voxels on a centre line with `lumen` below {_UNITS // 2}.",
            ),
            Column(
                "centreline_voxels_without_lumen",
                _WHOLE,
                "voxels",
                "Voxels on a centre line with `lumen` 0.",
            ),
            Column(
                "pieces_without_a_line",
                _WHOLE,
                "count",
                "Pieces over the field that no sample line meets.",
            ),
            Column("lumen_units", _WHOLE, "units", "The sum of `lumen`."),
            Column(
                "lumen_units_in_vessel",
                _WHOLE,
                "units",
                "The sum of `lumen` over the voxels of `vessel`.",
            ),
            Column(
                "lumen_mm3",
                _NUMBER,
                "mm^3",
                f"Lumen over the field, all pieces: units x voxel volume / {_UNITS}.",
            ),
            Column(
                "lumen_mm3_<kind>",
                _NUMBER,
                "mm^3",
                "Lumen over the field of the pieces of one kind, drawn by themselves: "
                f"units x voxel volume / {_UNITS}.",
            ),
            Column(
                "lumen_mm3_bed<n>",
                _NUMBER,
                "mm^3",
                "Lumen over the field of the pieces of one bed, drawn by themselves. "
                "Bed 1 holds every drawn artery and vein.",
            ),
            Column(
                "length_mm_<kind>",
                _NUMBER,
                "mm",
                "Length of axis over the field, in space, of the pieces of one kind.",
            ),
            Column(
                "length_mm_bed<n>",
                _NUMBER,
                "mm",
                "Length of axis over the field, in space, of the pieces of one bed.",
            ),
            Column(
                "lumen_units_artery_and_vein",
                _WHOLE,
                "units",
                "Lumen that the arteries drawn alone and the veins drawn alone both " "hold.",
            ),
            Column(
                "lumen_units_by_bed_and_layer",
                _JSON,
                "units",
                f"{len(_BEDS)} lists of {len(interchange.SURFACES) + 1} whole numbers: "
                "for each bed drawn alone, its lumen in each `layer`.",
            ),
            Column(
                "voxels_drawn_and_beds_by_layer",
                _JSON,
                "voxels",
                f"{1 + len(_BEDS)} lists of {len(interchange.SURFACES) + 1} whole "
                "numbers: the voxels with `lumen > 0` in each `layer`, by the vessel "
                "that has the voxel, which is its `piece`. The first list is of the "
                "voxels of the drawn arteries and veins, the others of those of the "
                f"vessels that are not drawn, by their `bed`, {_BED_NUMBERS}. Every "
                "voxel with lumen is in one list: a thin vessel does not have the "
                "voxels that it shares with a wider one.",
            ),
            Column(
                "pairs_through_each_other",
                _WHOLE,
                "count",
                "Pairs of pieces of the network without a node in common whose axes "
                "cross in the plane over the field and whose lumens lie through each "
                "other there: at the point where the axes cross, the two axes are nearer "
                "to each other along depth than the two lumen radii together. Whatever "
                "the kinds of the two pieces; a crossing at the very end of a piece is "
                "counted with the piece that begins there.",
            ),
            Column(
                "length_mm_in_drawn_lumen",
                _NUMBER,
                "mm",
                "Length of axis over the field, in space, of the vessels that are not "
                "drawn that lies inside the lumen of a drawn artery or vein. Both are "
                f"asked in parts of at most {truth.INSIDE_PART_UM:g} um: a part is inside "
                "where its middle lies nearer in space to the middle of the nearest part "
                "of a drawn vessel of a like lumen than the lumen radius of that vessel. "
                "A vessel that leaves a drawn one begins on its axis, so its first "
                f"stretch is not counted: {truth.FIRST_STRETCH_RADII:g} radii of the "
                f"drawn vessel and {truth.FIRST_STRETCH_UM:g} um along the vessels that "
                "are not drawn.",
            ),
            Column(
                "voxels_truth_only",
                _WHOLE,
                "voxels",
                f"Voxels with `lumen > 0` and no `cover` in the {_FINE_PIXELS} fine "
                "pixels of the depth cell at the A-scan.",
            ),
            Column(
                "voxels_cells_only",
                _WHOLE,
                "voxels",
                f"Voxels with `cover` in one of the {_FINE_PIXELS} fine pixels of the "
                "depth cell at the A-scan and no `lumen`.",
            ),
            Column("crossings", _WHOLE, "count", f"{_COUNT_OF_CROSSINGS}."),
            Column(
                "crossings_artery_above",
                _WHOLE,
                "count",
                f"{_COUNT_OF_CROSSINGS} with `artery_above` 1.",
            ),
            Column(
                "crossings_order_not_as_planned",
                _WHOLE,
                "count",
                f"{_COUNT_OF_CROSSINGS} whose measured order is not the planned one.",
            ),
            Column(
                "crossings_lumens_overlap",
                _WHOLE,
                "count",
                f"{_COUNT_OF_CROSSINGS} with `gap_um` below 0: the two lumens lie "
                "through each other at the crossing point, along depth. Lumens that lie "
                "through each other beside that point are not counted here.",
            ),
            Column(
                "crossings_without_pieces",
                _WHOLE,
                "count",
                f"{_COUNT_OF_CROSSINGS} for which no two pieces were found.",
            ),
            Column(
                "crossings_at_one_depth",
                _WHOLE,
                "count",
                f"{_COUNT_OF_CROSSINGS} with two pieces whose axes have one depth where "
                "they cross, so that neither vessel is on top (`artery_above` -1 with "
                "pieces). A row has the artery above, the vein above, no two pieces, or "
                "two at one depth: the four counts add up to `crossings`, that of the "
                "vein by subtraction.",
            ),
            Column(
                "truth_sha256",
                _TEXT,
                "",
                "SHA-256 of the names, the types, the shapes and the bytes of the arrays "
                "of the truth file of the scene as it is written, in the order of their "
                "names. It is of the arrays and not of the packed file.",
            ),
        ),
    ),
    "crossings.parquet": (
        "One row per place where a drawn artery crosses a drawn vein in the field of a "
        "scene, as the description of its network lists them, with which of the two "
        "is on top in the truth volume.",
        (
            Column("scene", _TEXT, "", "Name of the scene."),
            Column("eye", _WHOLE, "", "Number of the eye."),
            Column(
                "crossing",
                _WHOLE,
                "",
                "Number of the crossing in its scene, from 0, in the order of the "
                "description of the network.",
            ),
            Column(
                "x_mm",
                _NUMBER,
                "mm",
                "x of the place, as the description lists it: in the frame of the eye, "
                "before an eye is mirrored.",
            ),
            Column("y_mm", _NUMBER, "mm", "y of the place."),
            Column(
                "row",
                _WHOLE,
                "",
                "Row of the A-scan of the volumes that holds the place, as written.",
            ),
            Column(
                "column",
                _WHOLE,
                "",
                "Column of the A-scan of the volumes that holds the place, as written.",
            ),
            Column(
                "artery_on_top",
                _TRUTH,
                "",
                "The order that the eye planned: the entry of the description.",
            ),
            Column(
                "artery_piece",
                _WHOLE,
                "row of the segment table",
                "The drawn artery piece whose axis crosses that of a drawn vein piece "
                f"nearest the place; -1 where none crosses within "
                f"{truth.CROSSING_REACH_UM:g} um.",
            ),
            Column(
                "vein_piece",
                _WHOLE,
                "row of the segment table",
                "The drawn vein piece of that pair; -1 without one.",
            ),
            Column(
                "artery_depth_um",
                _NUMBER,
                "um",
                "The depth of the axis of the artery at the crossing point; empty "
                "without pieces.",
            ),
            Column(
                "vein_depth_um",
                _NUMBER,
                "um",
                "The depth of the axis of the vein at the crossing point; empty without "
                "pieces.",
            ),
            Column(
                "artery_calibre_um",
                _NUMBER,
                "um",
                "The lumen diameter of the artery piece; empty without pieces.",
            ),
            Column(
                "vein_calibre_um",
                _NUMBER,
                "um",
                "The lumen diameter of the vein piece; empty without pieces.",
            ),
            Column(
                "gap_um",
                _NUMBER,
                "um",
                "The distance of the two axes along depth at the crossing point less "
                "both radii; below 0 the two lumens lie through each other there, along "
                "depth. Empty without pieces.",
            ),
            Column(
                "artery_above",
                _WHOLE,
                "1, 0, -1",
                "1 where the axis of the artery is the shallower one, 0 where that of "
                "the vein is: what the truth volume shows; -1 without pieces, or where "
                "the two axes have one depth.",
            ),
        ),
    ),
}
_SCANS, _EYES, _SCENES, _CROSSINGS = TABLES
# The tables of the truth in depth, which a data set of networks of before the exchange
# format does not have.
_OF_THE_TRUTH = (_SCENES, _CROSSINGS)
_SHARED = (
    _README,
    _DICTIONARY,
    _RUN_FILE,
    _DATASET_FILE,
    _LABELS_FILE,
    _VOLUMES_FILE,
    *TABLES,
)
# What the row of a scan holds beside the columns of its table, and what the row of a
# scene does: the rows of its crossings.
_ROW_NETWORK = "network"
_ROW_CROSSINGS = "crossing_rows"

# The files of the network of a scene whose entries a data dictionary describes one by
# one, by the patterns of their places: the table of the nodes and that of the
# segments, each with what a row of it is and with its columns in their order, and the
# description, with what it is and with its keys in theirs. They are the exchange
# format of the package (retina.interchange), in the words of a data dictionary; the
# columns and the keys are those of the format and no others, which a test holds.
_DICT, _LIST = "entries by their names", "list"
_NODES_FILE, _SEGMENTS_FILE, _, _DESCRIPTION_FILE = (
    f"{_NETWORKS}/<prefix>{ending}" for ending in _NETWORK_FILES
)
_NODE_TABLE = (
    "the node table of the eye, which is the table of its drawn arteries and veins and "
    "is not in this data set"
)
NETWORK_TABLES: dict[str, tuple[str, tuple[Column, ...]]] = {
    _NODES_FILE: (
        "One row per node of the network of a scene: a point at which pieces of vessel "
        "end. The number of a row, from 0, is the id of its node; the file has no column "
        "for it.",
        (
            Column(
                "x",
                _NUMBER,
                "mm",
                "x of the node in the frame of the eye: the fovea is the origin and the "
                "optic disc lies at positive x.",
            ),
            Column("y", _NUMBER, "mm", "y of the node; positive y is superior."),
            Column(
                "depth",
                _NUMBER,
                "mm",
                "Depth of the centre of the lumen below the inner limiting membrane of "
                "the layer model at the same place; negative where a wide vessel in a "
                "thin retina rises above it.",
            ),
            Column(
                "pressure",
                _NUMBER,
                "mmHg",
                "Blood pressure at the node; NaN where the flow is not solved.",
            ),
            Column(
                "tree_node",
                _WHOLE,
                "",
                f"The row of {_NODE_TABLE}, whose node this is; -1 for any other node, a "
                "node of a stem inside a segment among them. In a network with side trees "
                "the drawn vessels wind beside the node table, and the node does not stand "
                "at the place of the row.",
            ),
        ),
    ),
    _SEGMENTS_FILE: (
        "One row per straight piece of vessel of the network of a scene: the lumen "
        "within `radius` of the straight line between its two nodes. The number of a "
        "row, from 0, is what `piece` and `centreline` of a truth file name.",
        (
            Column("a", _WHOLE, "row of the nodes", "The node at which the piece begins."),
            Column("b", _WHOLE, "row of the nodes", "The node at which the piece ends."),
            Column("radius", _NUMBER, "mm", "Radius of the lumen."),
            Column(
                "kind",
                _WHOLE,
                "code",
                "; ".join(f"{kind} {name}" for kind, name in interchange.KIND_NAMES.items())
                + ". It follows from the role, never from the lumen.",
            ),
            Column(
                "bed",
                _WHOLE,
                "code",
                "The capillary bed in whose plane the vessel lies: "
                f"{interchange.NFL_BED} of the nerve fibre layer, {interchange.SUPERFICIAL} "
                f"superficial, {interchange.INTERMEDIATE} intermediate, {interchange.DEEP} "
                f"deep; {interchange.CONNECTING} for a vessel that runs between beds, or "
                "between the end of a drawn vessel and a bed below it. Every drawn artery "
                f"and vein has bed {interchange.SUPERFICIAL}.",
            ),
            Column(
                "role",
                _WHOLE,
                "code",
                "What the vessel is: its number, from 0, in the list `roles` of the "
                "description of the network.",
            ),
            Column(
                "flow",
                _NUMBER,
                "mm^3/s",
                "Flow of blood, positive from `a` to `b`; NaN where it is not solved.",
            ),
            Column(
                "speed",
                _NUMBER,
                "mm/s",
                "Mean speed of the blood over the lumen, abs(flow) / (pi radius^2); NaN "
                "where the flow is not solved.",
            ),
            Column(
                "strand",
                _WHOLE,
                "",
                "For a piece of a capillary bed and of the vessels that tie the beds to "
                "the drawn ones: the vessel between two junctions that the piece belongs "
                "to, by a number that is the same in every field of the eye and not "
                "negative. -1 for a piece of a drawn artery or vein, which has no strand "
                "and names its vessel in `tree_segment`.",
            ),
            Column(
                "pathway",
                _WHOLE,
                "",
                "The pathway between the drawn vessels and the beds that the piece "
                "belongs to, by a number that is not negative; -1 where it belongs to "
                f"none, which a piece of the roles {interchange.PATHWAY_ROLES[0]} to "
                f"{interchange.PATHWAY_ROLES[-1]} may and every other piece does.",
            ),
            Column(
                "tree_segment",
                _WHOLE,
                "",
                f"For a piece of a drawn artery or vein: the row of {_NODE_TABLE}, of whose "
                "segment, from the parent of the row to the row, the piece is. The pieces "
                "with one number are one stretch of a drawn vessel; a stem ends at a tip of "
                "its own, which can lie inside the segment. -1 for every other piece.",
            ),
        ),
    ),
    _DESCRIPTION_FILE: (
        "The description of the network of a scene: a JSON file with what the maker of "
        "the network says of it, under these keys and, where a maker adds some, others.",
        (
            Column("format_version", _WHOLE, "", "the version of the exchange format"),
            Column("seed", _WHOLE, "", "the seed of the eye"),
            Column(
                "field",
                _DICT,
                "mm",
                "the square that the files hold, by its `centre` (x, y), its `side` and "
                "the `margin` about it: a piece is in the files when its middle lies in "
                "field and margin",
            ),
            Column(
                "anat",
                _DICT,
                "mm",
                "the landmarks of the eye, `fovea`, `disc` and `disc_radius` among them, "
                "and under `eye` the traits of the individual eye, the two factors on its "
                "lumens among them (`caliber`, `vein_to_artery`)",
            ),
            Column("traits", _DICT, "", "the traits of its layers and of its capillaries"),
            Column(
                "roles", _LIST, "", "the names of the roles, in the order of their numbers"
            ),
            Column(
                "avascular_zone",
                _DICT,
                "mm",
                "the zone without capillaries about the fovea: `outline_mm`, a closed "
                "polygon or null, and its outline by direction",
            ),
            Column(
                "pathways",
                _LIST,
                "",
                "the pathways between the drawn vessels and the beds",
            ),
            Column("collecting_venules", _LIST, "mm", "the places of the collecting venules"),
            Column(
                "crossings",
                _LIST,
                "mm",
                "the places where a drawn artery crosses a drawn vein in the plane (`x`, "
                "`y`), each with the order that the eye planned (`artery_on_top`)",
            ),
            Column("removed", _DICT, "", "what the maker took out"),
            Column(
                "flow",
                _DICT,
                "",
                "the flow of the blood and how it was solved (`solved`: whether it was, "
                "and `note`: how, or that it was not)",
            ),
            Column("parameters", _DICT, "", "the parameters with which the network was made"),
            Column("provenance", _DICT, "", "how to make it again"),
        ),
    ),
}

# Every kind of picture file by the pattern of its place, with the depth of a pixel
# and the meaning of its values. <slab> stands for the name of a slab, <id> for the
# name of a scan, <name> for the name of a label, <folder> for a folder of the harness
# and <label> for one of its label folders.
PICTURES: dict[str, tuple[str, str]] = {
    "images/<slab>/<id>.png": (
        "8 bit",
        "The exported picture of the slab: grey levels from 0, the black of the "
        "display, to 255, its white.",
    ),
    "raw/<slab>/<id>.png": (
        "8 bit",
        "The picture of a slab from which the device removes projections, before that "
        "removal: the same grey levels.",
    ),
    "labels_png/<name>/<id>.png": (
        "8 bit",
        "A label as a picture. A label of truth values: 0 False, 255 True. A label of "
        "codes: the code of every pixel, as labels.json gives the codes.",
    ),
    "harness/<folder>/images/<id>.png": (
        "8 bit",
        "The picture of the slab of the folder: the file under images/ once more.",
    ),
    "harness/<folder>/labels/<label>/<id>.png": (
        "8 bit",
        "The label of a policy as the harness reads it: 0 background, 255 vessel.",
    ),
}


def other_files(
    fine_labels: bool = False, truth: bool = True, harness: bool = True
) -> dict[str, str]:
    """The files of a data set that are neither tables nor pictures, by the patterns
    of their places, with what they hold.

    ``<id>`` stands for the name of a scan, ``<prefix>`` for the name of a scene, with
    which the names of its files begin, and ``<folder>`` for a folder of the harness.
    The label files on the fine grid and the harness folders are among them if the data
    set has them. With ``truth`` the files of the truth in depth are: the network of
    every scene, its truth volume, the cells of the instrument, its row, what every
    scan could show, and the data dictionary of the volumes. Every data set of networks
    of the exchange format has them, and one of networks of before the format has none.
    """
    files = {
        "README.md": "What the data set is, how it was made and what it is not.",
        "DATA_DICTIONARY.md": "This description of every file, column, picture and label.",
        "run.json": "The settings that every scan of the data set shares, and their "
        "digest: the format, the package, the presets with all their numbers, the "
        "fields, the slabs, the seed, the numbers of the randomiser and those that a "
        "preset brings in their place, the policies of the labels and the overrides of "
        "a params file.",
        "dataset.json": "What the scans share, for a program to read: the command, "
        "every preset with all its numbers and where each comes from, the presets that "
        "carry a notice of their own with that notice, the policies of the labels with "
        "their evidence, counts, and for every harness folder its training eyes, its "
        "validation eyes and the scans that were left out.",
        "labels.json": "The data dictionary of the labels: for every label its type, "
        "the type in which a file holds it, its unit, its definition, the slabs that it "
        "exists for and whether it has a form on the fine grid.",
        "scans/<id>.json": "The row of one scan: the columns of scans.parquet under "
        "their names, and under `network` what the description of its network says of "
        "the eye (seed, landmarks, traits), of which eyes.parquet is made, and under "
        "`drawn` there, where the description says it, by which rule the network draws "
        "the arterioles and venules of the eye, with what the rule kept of them. Where "
        f"the description has the key `{_SIDE_TREES}`, that entry is under `network` as "
        "well: how the side trees of the network were grown, and what became of them in "
        "its field.",
        "times/<id>.json": "The seconds that the steps of the scan took. No table "
        "reads them: two runs of one data set differ in these files alone.",
        "labels/<id>.npz": "Every label of the scan on the grid of its pictures, as a "
        "compressed archive of arrays that numpy.load reads, under the names of "
        "labels.json. A label of truth values is held as bytes: 0 False, 1 True.",
    }
    if fine_labels:
        files["labels_fine/<id>.npz"] = (
            "The labels that have a form on the fine grid, four times as many pixels "
            "a side as there are A-scans: each under its name with _fine after it."
        )
    if truth:
        holds = (
            "The nodes of the network of a scene.",
            "Its straight pieces of vessel.",
            "The surfaces between the layers of its retina.",
            "Its description. <prefix> is e<eye>_f<field>_p<number of the preset>; the "
            "four files are a network of the exchange format of the package, in the "
            "frame of the eye: they are never flipped, also for an eye that is written "
            "as a left eye.",
        )
        files.update(
            {
                f"{_NETWORKS}/<prefix>{ending}": said
                for ending, said in zip(_NETWORK_FILES, holds)
            }
        )
        files.update(
            {
                f"{_TRUTHS}/<prefix>.npz": "The truth in depth of a scene: for every "
                "voxel of its field what the network has there, drawn from the network "
                "as tubes in space. A compressed archive of arrays that numpy.load "
                f"reads, under the names of {_VOLUMES_FILE}.",
                f"{_CELLS}/<prefix>.npz": "What the depth cells of the instrument hold "
                "over the field of a scene, and the cells of every slab of its preset: "
                "the drawing of the instrument, which is not the truth. An archive of "
                "arrays as the truth file is.",
                f"{_SHOWN}/<id>.npz": "What one scan could show in depth, and where "
                "each of its A-scans read: of the scan and of the instrument, and not "
                "the truth. An archive of arrays as the truth file is.",
                f"{_SCENE_ROWS}/<prefix>.json": "The row of one scene: the columns of "
                f"{_SCENES} under their names, and under `{_ROW_CROSSINGS}` the rows of "
                f"its crossings, of which {_CROSSINGS} is made.",
                _VOLUMES_FILE: "The data dictionary of the volume files: for every "
                "array of a truth file, of a cells file and of a file of a scan its "
                "type, its axes, its shape, its unit, its codes and its definition.",
            }
        )
    if harness:
        files["harness/<folder>/meta.json"] = (
            "What the evaluation harness reads of a folder: its layout, its name, the "
            "size of a pixel, the device, the slab, and for every label folder how "
            "its label was made. Under `notice` the notice that the preset of the "
            "folder carries, which goes with a copy of the folder, or null for a "
            "preset that carries none."
        )
    return files


# What the pictures are known not to show as real ones do. All but the last of these
# sentences stand for findings of the experiments with which the instrument was
# designed, on networks that stood in for those of a capillary model, and are given as
# they were found there. The last stands for a finding on eyes that the package grew
# without side trees, under plex_3mm (docs/validation.md, section 7.8). None is of a
# network with side trees or of the two presets for them, plex_3mm_matched and
# plex_3mm_export, and none was measured again for a data set. The README of a data set
# of grown eyes names the first by its place, where it says of the flow that no vessel
# is dimmed for slow blood, and the last is the last of the list: a new sentence of a
# stand-in goes before it.
KNOWN_MISSES: tuple[str, ...] = (
    "The brightness of capillaries against wide vessels and the fullness of a slab are "
    "not met together: with every vessel rendered as if its blood were fast, the slabs "
    "of a 3 mm field hold more vessel than real ones do.",
    "The beading of capillaries and the grain of wide vessels are not met together: on "
    "the AngioVue presets both lie at the edge of what real pictures have, and no "
    "preset of a device that scans one volume has both.",
    "The slab of both complexes is not met together with the two single slabs: it is "
    "fuller and brighter than a real one, more so than either of them.",
    "One rule does not cut the deep slab of a Triton and of a PLEX Elite: every device "
    "has a slab rule of its own, and with it the deep slabs of the AngioVue and Triton "
    "presets are still too full.",
    "The share of black pixels of a picture is near the real one on angiovue_3mm and "
    "on the Triton presets, half of it on plex_3mm and far too small on "
    "angiovue_6mm_hd and plex_6mm.",
    "The capillaries of the deep slab are less beaded than real ones on the AngioVue "
    "and Triton presets, and the contrast between a ridge and the gap beside it has "
    "not been measured there.",
    "The mix of bright lines, dark lines and breaks that the movement of an eye leaves "
    "in a picture is not met: every rate is a start value, and those of the Triton "
    "presets give too many bright lines.",
    "Four targets on the straight channels of a bench are not met, and nothing in the "
    "instrument mends them: the widening of a vessel changes with its lumen, the "
    "plateau of a wide channel falls too little with the sampling step, wide vessels "
    "are too narrow as a PLEX Elite shows a picture, and the spread of the background "
    "does not fall against its mean with the signal strength of a scan.",
    "A scan of low signal strength does not lose capillaries, as real scans do: a "
    "weaker signal lowers the noise alone.",
    "How much the labels of the policies mark has not been held against the labels of "
    "the public data sets whose graders they follow, but for policy_all under "
    "plex_3mm_export.",
    "No ophthalmologist and no trained grader has judged a picture of this instrument in "
    "a blind test. Judges that were AI vision models told pictures of two earlier forms of "
    "the chain from real ones at once; what such readers made of pictures of "
    "plex_3mm_matched and of plex_3mm_export is in docs/validation.md, sections 7.9, 7.11 "
    "and 7.12.",
    "The plateau of a wide vessel does not change with its width: real AngioVue and "
    "PLEX Elite pictures show a wider vessel darker and real Triton pictures brighter. "
    "Only the local background of plex_3mm gives a fall.",
    "After the removal of projections the deep picture of a Triton preset correlates "
    "less with the superficial one than real pairs do.",
    "The removal of projections of plex_6mm leaves too little of a wide superficial "
    "vessel in the deep picture.",
    "Measured on the chain as it is built, with the smoothing of a preset: a thin "
    "vessel is widened more than a wide one, the plateau of a wide channel falls too "
    "little with the sampling step, channels of 8 to 24 um read darker against a wide "
    "channel than a published bench has them, and the local background and the row "
    "offsets of plex_3mm narrow a wide vessel.",
    "The edge of a wide vessel is sharper than in real pictures under every form of "
    "the instrument that was tried, and the smoothing of a preset must not be fitted "
    "on it.",
    "Capillary ridges are about a micrometre narrower than real ones where real "
    "layouts of vessels were rendered; whether the beam or the blur is too small is "
    "open.",
    "Rendered capillary beds are too closed and real ones are open: at equal length of "
    "centre line far more of the dark ground of a rendered superficial slab is "
    "enclosed by vessels, under every form of the instrument that was tried. How much "
    "of that is the network's and how much the instrument's has not been separated.",
    "The capillaries of rendered networks are less beaded than real ones. A network "
    "may lack a source of beading that a real bed has; what a rendering keeps of the "
    "beading of its network without speckle has not been measured.",
    "What the floor between the vessels of a real capillary bed holds, and whether the "
    "floor of a preset and the density of the bed have to be set together, is open.",
    "What differs between two scans of one eye beyond noise, motion and settings is "
    "not modelled: real pairs of scans differ in more.",
    "Under plex_3mm the deep slab of an eye that the package grows without side trees has a "
    "wider dark middle than the real pictures of a PLEX Elite that it was held against: the "
    "vessel nearest to the centre of that middle lies 801 um from it in the median of 24 "
    f"rendered pictures of eight eyes, and 528 um in {_REAL_SCANS_MEASURED}. By geometry "
    "alone, that is where the top of the deep slab by the rule of the preset lies "
    "against the deep bed of the model. Which rule cut the real pictures is not "
    "established. plex_6mm cuts its deep slab by the same rule and was not measured; what "
    "was read of the deep pictures of plex_3mm_matched is in docs/validation.md, section "
    "7.9.",
)


# ----------------------------------------------------------------------------
# plain values, digests and the bytes of a file
# ----------------------------------------------------------------------------
def _plain(value: Any) -> Any:
    """A value as a JSON file holds it: dicts with text for keys, lists, text, finite
    numbers, truth values and None. A number that is not finite becomes its name."""
    if isinstance(value, Mapping):
        return {str(key): _plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(item) for item in value]
    if isinstance(value, np.ndarray):
        return _plain(value.tolist())
    if isinstance(value, np.generic):
        return _plain(value.item())
    if isinstance(value, float) and not math.isfinite(value):
        return repr(value)
    return value


def _json(value: Any) -> bytes:
    """The bytes of a JSON file that holds ``value``."""
    return (json.dumps(_plain(value), indent=1, allow_nan=False) + "\n").encode("utf-8")


def _sha256(value: Any) -> str:
    """SHA-256 of a value written as JSON with sorted keys."""
    written = json.dumps(_plain(value), sort_keys=True, allow_nan=False)
    return hashlib.sha256(written.encode("utf-8")).hexdigest()


def _png(picture: np.ndarray) -> bytes:
    """The bytes of a PNG file that holds an 8-bit grey picture."""
    buffer = io.BytesIO()
    Image.fromarray(np.ascontiguousarray(picture, dtype=np.uint8)).save(buffer, format="PNG")
    return buffer.getvalue()


def _npz(arrays: Mapping[str, np.ndarray]) -> bytes:
    """The bytes of a compressed archive of arrays, as ``numpy.load`` reads one,
    without the time of writing: the same arrays give the same bytes."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, array in arrays.items():
            member = zipfile.ZipInfo(f"{name}.npy")
            member.compress_type = zipfile.ZIP_DEFLATED
            with archive.open(member, "w", force_zip64=True) as file:
                np.lib.format.write_array(
                    file, np.ascontiguousarray(array), allow_pickle=False
                )
    return buffer.getvalue()


def _parquet(columns: Sequence[Column], rows: Sequence[Mapping[str, Any]]) -> bytes:
    """The bytes of a parquet file with these columns, each of the type of its kind,
    and one row for each of ``rows``: nothing else, so that the same rows give the
    same bytes."""
    arrays = [
        pa.array([row.get(column.name) for row in rows], type=_ARROW[column.kind])
        for column in columns
    ]
    table = pa.Table.from_arrays(arrays, names=[column.name for column in columns])
    buffer = io.BytesIO()
    pq.write_table(table, buffer)
    return buffer.getvalue()


class _NotWritten(OSError):
    """A file of a data set that could not be written, with its name: the disk is
    full, the directory takes no files, or a file may not be so large."""


def _not_written(path: Path | str, error: OSError) -> _NotWritten:
    """The failure of a write as one that names its file."""
    return _NotWritten(error.errno, error.strerror or str(error), str(path))


def _write(path: Path, data: bytes) -> None:
    """Write a file of a scan or of a scene; its directory is made. A write that fails
    is a :class:`_NotWritten`, which names the file."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    except OSError as error:
        raise _not_written(path, error) from error


def _write_whole(path: Path, data: bytes, own: bool = False) -> None:
    """Write a file so that it is there whole or not at all: under another name beside
    it, which is then given its name. With ``own`` that other name is this process's
    alone, for a file that several processes may write at the same time. A write that
    fails is a :class:`_NotWritten`, which names the file."""
    part = path.with_name(f"{path.name}.{os.getpid()}.part" if own else f"{path.name}.part")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        part.write_bytes(data)
        os.replace(part, path)
    except OSError as error:
        raise _not_written(path, error) from error


def _put(path: Path, data: bytes) -> bool:
    """Write a file of the closing step unless it holds these bytes already; whether
    it was written."""
    if path.is_file() and path.read_bytes() == data:
        return False
    _write_whole(path, data)
    return True


def _wrapped(text: str, first: str = "", rest: str = "") -> list[str]:
    """A paragraph as lines of a document."""
    return textwrap.wrap(
        text,
        width=88,
        initial_indent=first,
        subsequent_indent=rest,
        break_long_words=False,
        break_on_hyphens=False,
    )


def _counted(number: int, thing: str) -> str:
    return f"{number:,} {thing}" if number == 1 else f"{number:,} {thing}s"


def _shortened(value: Any, length: int = 80) -> str:
    """A value as a message shows it: written out, or the beginning of it with its
    length where it is long."""
    text = repr(value)
    return (
        text if len(text) <= length else f"{text[: length - 20]}... ({len(text)} characters)"
    )


def _listed(names: Sequence[Any], limit: int = 3) -> str:
    """The first names of a list, in quotes, and how many more there are."""
    shown = ", ".join(repr(str(name)) for name in names[:limit])
    return shown + (f" and {len(names) - limit} more" if len(names) > limit else "")


def _joined(names: Sequence[str], mark: str = "`") -> str:
    """Names in a sentence: `a`, `b` and `c`, each between two of ``mark``."""
    quoted = [f"{mark}{name}{mark}" for name in names]
    if len(quoted) <= 1:
        return "".join(quoted)
    return f"{', '.join(quoted[:-1])} and {quoted[-1]}"


# ----------------------------------------------------------------------------
# fields, names and seeds
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class _Field:
    """A field of view: its name in the names of files, the three numbers that stand
    for it in a seed, and its centre in mm where it was given by one."""

    name: str
    code: tuple[int, int, int]
    centre_mm: tuple[float, float] | None


def _is_number(value: Any) -> bool:
    """Whether a value is a finite number, which a truth value is not."""
    try:
        return not isinstance(value, (bool, np.bool_, str)) and math.isfinite(value)
    except (TypeError, ValueError):
        return False


def _field(given: Any) -> _Field:
    """The field that an entry of ``fields`` names: ``fovea``, ``disc``, ``temporal``,
    or a centre (x, y) in mm, which is rounded to whole micrometres."""
    if isinstance(given, str):
        if given not in _NAMED_FIELDS:
            raise ValueError(
                f"Unknown field {given!r}. A field is one of {list(_NAMED_FIELDS)} or a "
                "centre (x, y) in mm."
            )
        return _Field(given, (_NAMED_FIELDS[given], 0, 0), None)
    if not _is_pair(given):
        raise ValueError(
            f"A field is one of {list(_NAMED_FIELDS)} or a centre (x, y) in mm, two "
            f"finite numbers; got {given!r}."
        )
    x_um, y_um = (int(np.rint(1000.0 * float(value))) for value in given)
    if max(abs(x_um), abs(y_um)) > _CENTRE_SHIFT_UM:
        raise ValueError(
            f"The centre of a field lies within {_CENTRE_SHIFT_UM // 1000:,} mm of the "
            f"fovea along each axis; got {given!r}."
        )
    return _Field(
        f"c{x_um:+05d}_{y_um:+05d}",
        (_CENTRE_FIELD, x_um + _CENTRE_SHIFT_UM, y_um + _CENTRE_SHIFT_UM),
        (x_um / 1000.0, y_um / 1000.0),
    )


def _scan_id(eye: int, field: str, number: int, scan: int, digits: int) -> str:
    """The name of a scan: the eye padded with zeros, the name of the field, the
    number of the preset and the number of the scan."""
    return f"{_scene_prefix(eye, field, number, digits)}_s{scan:03d}"


def _scene_prefix(eye: int, field: str, number: int, digits: int) -> str:
    """The name of a scene, with which the names of its scans and of the files of its
    network begin."""
    return f"e{eye:0{digits}d}_f{field}_p{number}"


def _generator_of(stream: str, seed: int, *key: int) -> np.random.Generator:
    """The generator of one stream of random numbers of the command."""
    words = [seed, DATASET_STREAMS[stream], *key]
    return np.random.default_rng(np.random.SeedSequence(words))


def _scan_seed(seed: int, eye: int, field: _Field, number: int, scan: int) -> int:
    """The seed of one scan: the first 64-bit word of the seed sequence of the seed of
    the data set, the stream of the scans, the eye, the field, the number of the
    preset and the number of the scan."""
    words = [seed, DATASET_STREAMS["scan"], eye, *field.code, number, scan]
    return int(np.random.SeedSequence(words).generate_state(1, np.uint64)[0])


def _fixation(
    seed: int, eye: int, field: _Field, number: int, most_mm: tuple[float, float]
) -> tuple[float, float]:
    """The fixation offset of a scene in mm, along x and along y: two normal numbers
    with the standard deviation ``FIXATION_SD_MM``, x first, each cut at what
    ``most_mm`` allows along its axis."""
    drawn = _generator_of("fixation", seed, eye, *field.code, number).standard_normal(2)
    along_x, along_y = (
        float(np.clip(FIXATION_SD_MM * value, -most, most))
        for value, most in zip(drawn, most_mm)
    )
    return along_x, along_y


def _is_left(seed: int, eye: int) -> bool:
    """Whether an eye is written as a left eye: one uniform number below one half."""
    return bool(_generator_of("side", seed, eye).random() < _LEFT_EYES)


def _named_centre(field: _Field, anat: Mapping[str, Any], where: str) -> tuple[float, float]:
    """The centre of a field in mm, without a fixation offset: a landmark of the eye,
    the place of the field ``temporal``, or the centre that was given."""
    if field.centre_mm is not None:
        return field.centre_mm
    if field.name == "temporal":
        return _TEMPORAL_MM
    place = anat.get(field.name) if isinstance(anat, Mapping) else None
    if not _is_pair(place):
        raise DatasetError(
            f"{where}: the landmarks of the eye name no {field.name} (x and y in mm), "
            f"about which the field {field.name!r} lies."
        )
    return float(place[0]), float(place[1])


def _number_of(device: Preset) -> int:
    """The number of a preset: the place of its name in ``PRESETS``. A preset whose
    pattern or whose picture is larger than a data set takes is refused by the name of
    the field: a scene would take memory without a bound."""
    if not isinstance(device, Preset) or device.name not in PRESETS:
        name = getattr(device, "name", device)
        raise ValueError(
            f"A scene of a data set is that of a preset of presets.PRESETS, or of one "
            f"that was made of it and has its name; got {name!r}. presets.PRESETS has: "
            f"{list(PRESETS)}."
        )
    for field, most in (
        ("a_scans", _MOST_A_SCANS),
        ("b_scans", _MOST_A_SCANS),
        ("export_pixels", _MOST_PIXELS),
    ):
        if getattr(device, field) > most:
            raise ValueError(
                f"Field {field!r} of the preset {device.name!r} is "
                f"{getattr(device, field):,}; a data set takes {most:,} at the most, "
                "because a scene and a picture take memory with the square of it."
            )
    return list(PRESETS).index(device.name)


def _check_pitch(device: Preset) -> None:
    """Refuse a preset on whose pattern the truth in depth of a data set cannot be
    made: one whose A-scans lie further apart than the rule of the tubes has sample
    lines for, and one whose A-scans lie so close that a thin lumen is more of their
    sample lines wide than are counted. The truth of every scene is written, so a run
    with the first would stop at its first scene; and the README says for the pitch of
    every preset how many sample lines lie inside a thin lumen along the beam
    (``tubes.lines_inside`` of ``truth.THIN_LUMEN_UM``), so a run with the second
    would write its scans and could not be closed. The least pitch follows from the
    thin lumen and from the most lines across a lumen that the count takes
    (``tubes.MOST_LINES_ACROSS``), and a pitch is refused exactly where the count
    refuses it, by its arithmetic."""
    pitch_um = device.field_mm * 1000.0 / device.a_scans
    pattern = (
        f"The pattern of the preset {device.name!r} has {device.a_scans:,} A-scans a "
        f"side over {device.field_mm:g} mm."
    )
    try:
        lines = tubes.lines_per_a_scan(pitch_um)
    except ValueError as error:
        raise ValueError(
            f"{pattern} {error}, and on those lines the truth in depth of every scene of "
            "a data set is drawn."
        ) from None
    thin_um, most = truth.THIN_LUMEN_UM, tubes.MOST_LINES_ACROSS
    if thin_um / (pitch_um / lines) > most:
        # in six digits where they tell the pitch from the bound, and in all if not
        least_um = lines * thin_um / most
        said = f"{pitch_um:g}"
        if not float(said) < least_um:
            said = repr(pitch_um)
        raise ValueError(
            f"{pattern} A pitch of {said} um is below {least_um:g} um: with {lines} "
            f"sample lines along a side of an A-scan a lumen of {thin_um:g} um is more "
            f"than {most} lines wide, and the README of a data set says of every pitch "
            "how many sample lines lie inside such a lumen, a count that is made of "
            f"{most} lines across at the most."
        )


# ----------------------------------------------------------------------------
# what a run is asked for: the door
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class _Run:
    """The settings of a run, checked: what every scan of a data set shares.

    ``settings`` is what ``run.json`` holds of them, in plain values, and ``digest``
    its digest. ``devices`` are the presets as they are used, by their names in the
    order of ``PRESETS``; ``slabs`` the slabs that are rendered of each and
    ``policies`` the policies whose labels are made for each. ``fields`` are the
    fields of view, ``randomiser`` the numbers of the randomiser that the params give,
    which stand in the place of its own and of those that a preset brings, and
    ``of_the_eye`` the sections of the params that are for the eye and its networks.
    """

    settings: dict[str, Any]
    digest: str
    devices: dict[str, Preset]
    slabs: dict[str, tuple[str, ...]]
    policies: dict[str, dict[str, labels.Policy]]
    fields: tuple[_Field, ...]
    randomiser: dict[str, Any]
    of_the_eye: dict[str, dict[str, Any]]

    @property
    def seed(self) -> int:
        return int(self.settings["seed"])

    @property
    def digits(self) -> int:
        return int(self.settings["eye_digits"])


def _names(given: Any, what: str, known: Sequence[str]) -> list[str]:
    """Names that are given as a list or as one text with commas between: each once,
    each one of ``known``, and one at the least."""
    if isinstance(given, str):
        names = [name.strip() for name in given.split(",") if name.strip()]
    elif isinstance(given, Sequence):
        names = list(given)
    else:
        names = [given]
    for name in names:
        if not isinstance(name, str):
            raise ValueError(
                f"A {what} is named by a text; got a value of the type "
                f"{type(name).__name__}. The {what}s are: {list(known)}."
            )
        if name not in known:
            raise ValueError(f"Unknown {what} {name!r}. The {what}s are: {list(known)}.")
        if names.count(name) > 1:
            raise ValueError(f"The {what} {name!r} is named twice.")
    if not names:
        raise ValueError(
            f"A data set needs one {what} or more. The {what}s are: {list(known)}."
        )
    return names


def _eyes(given: Any) -> list[int]:
    """The eyes that are asked for, in their order: whole numbers from 0 up, as a
    list, or as text with ranges (``"0-99,205"``). A ``ValueError`` names an entry that
    is no eye, a range that runs backwards, an eye that is named twice, a command
    without an eye and one with more eyes than a command takes."""

    def refused(reason: str) -> ValueError:
        return ValueError(
            "The eyes of a data set are whole numbers from 0 up, each named once: a "
            f"list of them, or text with ranges such as 0-99,205. {reason}"
        )

    shown = _shortened(given)
    too_many = refused(
        f"A command takes {MAX_EYES:,} eyes at the most, and {shown} names more: more "
        "are taken for a slip of the pen."
    )
    most_digits = len(str(_MOST_EYE))
    numbers: list[int] = []
    if isinstance(given, str):
        for entry in given.split(","):
            entry = entry.strip()
            if not entry:
                continue
            ends = [end.strip() for end in entry.split("-")]
            in_digits = all(end.isascii() and end.isdigit() for end in ends)
            if len(ends) > 2 or not in_digits:
                raise refused(
                    "An eye is a whole number written in digits, and a range of eyes is "
                    f"two of them with a hyphen between, like 0-99; got {entry!r} in "
                    f"{shown}."
                )
            if any(len(end.lstrip("0")) > most_digits for end in ends):
                raise refused(
                    f"An eye is a whole number from 0 to {_MOST_EYE:,}, which a column of "
                    f"whole numbers holds; got {_shortened(entry)}."
                )
            first, last = int(ends[0]), int(ends[-1])
            if last < first:
                raise refused(
                    "A range of eyes runs from its smaller to its larger end; got "
                    f"{entry!r} in {shown}."
                )
            if len(numbers) + (last - first + 1) > MAX_EYES:
                raise too_many
            numbers.extend(range(first, last + 1))
    else:
        entries = list(given) if isinstance(given, (Sequence, np.ndarray)) else [given]
        if len(entries) > MAX_EYES:
            raise too_many
        for entry in entries:
            try:
                if isinstance(entry, (bool, np.bool_)):
                    raise TypeError
                number = operator.index(entry)
            except TypeError:
                number = -1
            if number < 0:
                raise refused(f"Got {_shortened(entry)} for an eye.")
            numbers.append(number)
    if not numbers:
        raise refused(f"A data set needs one eye or more; got {shown}.")
    seen: set[int] = set()
    for number in numbers:
        if number in seen:
            raise refused(f"Eye {number} is named twice in {shown}.")
        seen.add(number)
    if max(numbers) > _MOST_EYE:
        raise refused(
            f"An eye is a whole number from 0 to {_MOST_EYE:,}, which a column of whole "
            f"numbers holds; got {max(numbers)}."
        )
    return numbers


def _is_pair(value: Any) -> bool:
    """Whether a value is two finite numbers in a row."""
    in_a_row = isinstance(value, (tuple, list, np.ndarray)) and len(value) == 2
    return in_a_row and all(_is_number(entry) for entry in value)


def _fields(given: Any) -> tuple[_Field, ...]:
    """The fields of view that are asked for, each once: a list of names and of
    centres (x, y) in mm, or one text with commas between, in which the two numbers
    of a centre stand one after the other (``"fovea,1.5,-0.25"``)."""
    if isinstance(given, str):
        entries: list[Any] = []
        words = [word.strip() for word in given.split(",") if word.strip()]
        while words:
            word = words.pop(0)
            if word in _NAMED_FIELDS:
                entries.append(word)
                continue
            try:
                entries.append((float(word), float(words.pop(0))))
            except (ValueError, IndexError):
                raise ValueError(
                    f"A field is one of {list(_NAMED_FIELDS)} or the x and the y of a "
                    f"centre in mm, two numbers with a comma between; got {word!r} in "
                    f"{given!r}."
                ) from None
    elif _is_pair(given):
        entries = [given]
    elif isinstance(given, Sequence):
        entries = list(given)
    else:
        entries = [given]
    made = [_field(entry) for entry in entries]
    if not made:
        raise ValueError(
            f"A data set needs one field or more: {list(_NAMED_FIELDS)}, or a centre "
            "(x, y) in mm."
        )
    for field in made:
        if sum(other.name == field.name for other in made) > 1:
            raise ValueError(f"The field {field.name!r} is named twice.")
    return tuple(made)


def _whole(value: Any, name: str, least: int, most: int) -> int:
    """An argument that is a whole number between two bounds."""
    try:
        if isinstance(value, (bool, np.bool_)):
            raise TypeError
        number = operator.index(value)
    except TypeError:
        number = least - 1
    if not least <= number <= most:
        raise ValueError(
            f"{name} takes a whole number from {least:,} to {most:,}; got {value!r}."
        )
    return number


def _switch(value: Any, name: str) -> bool:
    """An argument that is True or False."""
    if not isinstance(value, (bool, np.bool_)):
        raise ValueError(f"{name} takes True or False; got {value!r}.")
    return bool(value)


def _sections(params: Any) -> dict[str, dict[str, Any]]:
    """The overrides of a params file by their sections, each a dict: every section
    that there is, empty where none was given."""
    if params is None:
        params = {}
    if not isinstance(params, Mapping):
        raise ValueError(
            f"The params of a data set are a dict of sections ({list(_SECTIONS)}), each "
            f"a dict of names and values; got {params!r}."
        )
    unknown = sorted(str(name) for name in params if name not in _SECTIONS)
    if unknown:
        raise ValueError(
            f"Unknown sections of the params: {unknown}. The sections are: "
            f"{list(_SECTIONS)}."
        )
    made = {}
    for name in _SECTIONS:
        section = params.get(name)
        if section is not None and not isinstance(section, Mapping):
            raise ValueError(
                f"Section {name!r} of the params is a dict of names and values; got "
                f"{section!r}."
            )
        made[name] = dict(section or {})
    fault = _not_plain(made, "params")
    if fault:
        raise ValueError(
            f"The params hold what a JSON file does not hold: {fault}. They may hold "
            "dicts, lists, text, finite numbers, True, False and None."
        )
    return made


def _refused_by_its_model(section: str, values: Mapping[str, Any]) -> str | None:
    """What the model of a section of the params that is for an eye refuses of its
    values, as far as that is known without an eye, or None where it takes them. They
    are asked of the ``parameters`` of its module, and those of the capillary beds also
    of the door of the parameters of a field (``capillaries.check_parameters``), which
    builds nothing and refuses the values with which no field is built, with side trees
    or without: a margin or a halo below 0, a longest piece that is no length, side trees
    with every row of the node table drawn, drawn pieces that are too long for side
    trees, a halo below the reach of a side tree or below what a crown, a way or the drainage
    of the deep bed reads and a number of the side trees, of the drawn vessels under them, of
    the crowns, of the ways or of the lines with which nothing is built. The modules are loaded
    by their names."""
    asked = importlib.import_module(f"vivarium_eye_vessels.retina.{_PARAMETERS_OF[section]}")
    try:
        asked.parameters(dict(values))
        if section == _OF_THE_BEDS:
            _generator()[0].check_parameters(dict(values))
    except ValueError as error:
        return str(error)
    return None


def _beds_of_a_run(given: Mapping[str, Any]) -> dict[str, Any]:
    """The section of the capillary beds as a run that grows its eyes takes it: with side
    trees where it does not say, with side trees a deep bed of its own for every eye
    (``deep_eyes_differ``) where it does not say, and with that the halo that it asks for."""
    taken = {**_BEDS_BY_DEFAULT, **given}
    if taken[_SIDE_TREES] == 1:
        taken = {**taken, **_DEEP_BY_DEFAULT, **given}
        if taken["deep_eyes_differ"] == 1:
            taken = {**taken, **_HALO_BY_DEFAULT, **given}
    return taken


def _of_a_grown_eye(sections: Mapping[str, Mapping[str, Any]]) -> dict[str, dict[str, Any]]:
    """The sections of the params as a run takes them that grows its eyes: with side
    trees, and with a deep bed of its own for every eye, where the section of the
    capillary beds does not say (:func:`_beds_of_a_run`).
    Parameters that the growth engine, the vessel geometry, the layer model or the
    capillary model does not take are refused before an eye is grown
    (:func:`_refused_by_its_model`): a ``ValueError`` names the section, and says so
    where a value is refused for side trees that the section did not ask for."""
    of_the_beds = sections[_OF_THE_BEDS]
    taken = {name: dict(section) for name, section in sections.items()}
    taken[_OF_THE_BEDS] = _beds_of_a_run(of_the_beds)
    for section in _PARAMETERS_OF:
        refused = _refused_by_its_model(section, taken[section]) if taken[section] else None
        if refused is None:
            continue
        if section == _OF_THE_BEDS:
            without = {**of_the_beds, _SIDE_TREES: 0}
            if (
                _SIDE_TREES not in of_the_beds
                and _refused_by_its_model(section, without) is None
            ):
                refused = (
                    f"{refused.rstrip('.')}. The section does not say {_SIDE_TREES!r}, and "
                    "a run grows its eyes with side trees unless it says 0; with "
                    f"{_SIDE_TREES} 0 these values are taken."
                )
            elif "deep_eyes_differ" not in of_the_beds:
                without = {**taken[section], "deep_eyes_differ": 0}
                if _refused_by_its_model(section, without) is None:
                    refused = (
                        f"{refused.rstrip('.')}. The section does not say "
                        "'deep_eyes_differ', and a run gives every eye a deep bed of its own "
                        "unless it says 0; with deep_eyes_differ 0 these values are taken."
                    )
        raise ValueError(f"Section {section!r} of the params: {refused}")
    return taken


def _given_values(params: Mapping[str, Mapping[str, Any]]) -> dict[str, dict[str, Any]]:
    """The sections of the params of a run without what the run takes by itself: the side
    trees of an eye that is grown, its own deep bed and the halo that this needs stand in
    its params also where nobody gave them (:func:`_of_a_grown_eye`), so that ``run.json``
    says what was built. A section that holds nothing else is left out."""
    by_itself = {**_BEDS_BY_DEFAULT, **_DEEP_BY_DEFAULT, **_HALO_BY_DEFAULT}
    given = {
        name: {
            key: value
            for key, value in section.items()
            if name != _OF_THE_BEDS or key not in by_itself or value != by_itself[key]
        }
        for name, section in params.items()
    }
    return {name: section for name, section in given.items() if section}


def _not_plain(value: Any, where: str) -> str | None:
    """What a value holds that a JSON file does not, with its place, in words."""
    if value is None or isinstance(value, (str, bool, int)):
        return None
    if isinstance(value, float):
        return None if math.isfinite(value) else f"{where} is {value!r}"
    if isinstance(value, (list, tuple)):
        faults = (_not_plain(item, f"{where}[{number}]") for number, item in enumerate(value))
        return next((fault for fault in faults if fault), None)
    if isinstance(value, Mapping):
        for key, item in value.items():
            if not isinstance(key, (str, int)) or isinstance(key, bool):
                return f"{where} has the key {key!r}"
            fault = _not_plain(item, f"{where}[{key!r}]")
            if fault:
                return fault
        return None
    return f"{where} is of the type {type(value).__name__}"


def _replaced(record: Any, changes: Any, place: str) -> tuple[Any, list[str]]:
    """A record of a preset with the entries of ``changes`` in the place of its own,
    and the places of the numbers that were replaced."""
    kind = type(record).__name__
    if not isinstance(changes, Mapping):
        raise ValueError(
            f"{place!r} takes a dict of fields of a {kind} and their values; got "
            f"{changes!r}."
        )
    known = [field.name for field in dataclasses.fields(record)]
    unknown = sorted(str(name) for name in changes if name not in known)
    if unknown:
        raise ValueError(f"Unknown fields {unknown} of {place!r}. A {kind} has: {known}.")
    return dataclasses.replace(record, **changes), [f"{place}.{name}" for name in changes]


# The forms that are a record of their own, which a preset may have or not have.
_Record = Gaps | Uneven | Veil | Sharpness
_RECORDS_OF_A_FORM: dict[str, type[_Record]] = {
    "gaps": Gaps,
    "uneven": Uneven,
    "veil": Veil,
    "sharpness": Sharpness,
}


def _record_of_a_form(
    form: str, base: _Record | None, value: Any
) -> tuple[_Record | None, list[str]]:
    """The record of a form (``_RECORDS_OF_A_FORM``) as a params file gives it, with the
    places of the numbers that were replaced: some fields of the one that the preset has,
    every field for a preset that has none, or null for a preset without it."""
    kind = _RECORDS_OF_A_FORM[form]
    fields = [entry.name for entry in dataclasses.fields(kind)]
    if value is None:
        return None, [form] if base is None else [f"{form}.{field}" for field in fields]
    if base is not None:
        return _replaced(base, value, form)
    if not isinstance(value, Mapping) or sorted(value) != sorted(fields):
        a_kind = f"{'an' if kind.__name__[0] in 'AEIOU' else 'a'} {kind.__name__}"
        raise ValueError(
            f"{form!r} of a preset that has none takes the fields of {a_kind}, {fields}, "
            f"each with its value, or null; got {value!r}."
        )
    return kind(**value), [f"{form}.{field}" for field in fields]


def _new_slab(name: Any, value: Any) -> tuple[SlabRule, list[str]]:
    """A slab that a params file adds to those of a preset, with the places of its
    numbers: every field of a SlabRule."""
    fields = [entry.name for entry in dataclasses.fields(SlabRule)]
    if not isinstance(value, Mapping) or set(value) != set(fields):
        raise ValueError(
            f"the new slab {name!r} takes the fields of a SlabRule, {fields}, each with "
            f"its value; got {value!r}."
        )
    return SlabRule(**value), [f"slabs.{name}.{field}" for field in value]


def _device(name: str, changes: Any) -> tuple[Preset, list[str]]:
    """The preset ``name`` with the overrides of a params file, whose nested entries
    are made into the records of a preset, and the places of the numbers that were
    replaced (``speckle_cv``, ``display.white``, ``noise.0.scale``,
    ``slabs.deep.gain``, ``gaps.left``), in the order of their names: the order in which
    a file lists them is nothing that two commands for one data set have to share."""
    base = PRESETS[name]
    if not isinstance(changes, Mapping):
        raise ValueError(
            f"takes a dict of fields of a preset and their values; got {changes!r}."
        )
    given: dict[str, Any] = {}
    places: list[str] = []
    for field, value in changes.items():
        if field == "name":
            raise ValueError("a preset keeps its name, by which its device is known.")
        if field in ("display", "motion"):
            given[field], replaced = _replaced(getattr(base, field), value, field)
        elif field in _RECORDS_OF_A_FORM:
            given[field], replaced = _record_of_a_form(field, getattr(base, field), value)
        elif field == "noise":
            if not isinstance(value, Mapping):
                raise ValueError(
                    "'noise' takes a dict with the zones 0 and 1, each a dict of fields "
                    f"of a Noise and their values; got {value!r}."
                )
            zones, replaced = list(base.noise), []
            for zone, of_zone in value.items():
                if str(zone) not in ("0", "1"):
                    raise ValueError(
                        f"'noise' has the zones 0 (inner) and 1 (outer); got {zone!r}."
                    )
                number = int(str(zone))
                zones[number], more = _replaced(zones[number], of_zone, f"noise.{number}")
                replaced += more
            given[field] = tuple(zones)
        elif field == "slabs":
            if not isinstance(value, Mapping):
                raise ValueError(
                    "'slabs' takes a dict of slabs, each a dict of fields of a SlabRule "
                    f"and their values; got {value!r}."
                )
            slabs, replaced = dict(base.slabs), []
            for slab, of_slab in value.items():
                if slab in slabs:
                    slabs[slab], more = _replaced(slabs[slab], of_slab, f"slabs.{slab}")
                else:
                    slabs[slab], more = _new_slab(slab, of_slab)
                replaced += more
            given[field] = slabs
        else:
            given[str(field)], replaced = value, [str(field)]
        places += replaced
    return preset(name, **given), sorted(places)


def _policies(section: Mapping[str, Any]) -> dict[str, labels.Policy]:
    """The policies of a run: those of ``labels.POLICIES`` with the overrides of a
    params file, field by field, and the policies that it gives under names of their
    own. A record of the table that is changed has to have a tag of its own."""
    made = dict(labels.POLICIES)
    for name in section:
        if not isinstance(name, str) or not re.fullmatch(r"\w+", name, flags=re.ASCII):
            raise ValueError(
                f"A policy has a name of letters, digits and underscores; got {name!r}."
            )
    # in the order of their names, whatever the order in which a file lists them
    for name, fields in sorted(section.items()):
        if not isinstance(fields, Mapping):
            raise ValueError(
                f"The policy {name!r} takes a dict of fields of a labels.Policy and their "
                f"values; got {fields!r}."
            )
        known = [field.name for field in dataclasses.fields(labels.Policy)]
        unknown = sorted(str(field) for field in fields if field not in known)
        if unknown:
            raise ValueError(
                f"Unknown fields {unknown} of the policy {name!r}. A labels.Policy has: "
                f"{known}."
            )
        if name in labels.POLICIES:
            of_table = labels.POLICIES[name]
            record = dataclasses.replace(of_table, **fields)
            changed = dataclasses.replace(record, tag=of_table.tag) != of_table
            if changed and record.tag == of_table.tag:
                raise ValueError(
                    f"The policy {name!r} is changed and keeps the tag {of_table.tag!r} of "
                    "the record of the package. A rule that is changed gets a tag of "
                    "its own (tag), by which a result that rests on it is told from "
                    "one that rests on the other."
                )
        else:
            missing = [field for field in ("slab", "kinds") if field not in fields]
            if missing:
                raise ValueError(
                    f"The new policy {name!r} lacks {missing}: a labels.Policy needs its "
                    "slab and its kinds of vessel."
                )
            record = labels.Policy(**fields)
        made[name] = record
    for name, record in made.items():
        absent = [added for added in record.add if added not in made]
        if absent:
            raise ValueError(
                f"The policy {name!r} adds the vessels of {absent}, which are no policies "
                f"of the run: {list(made)}."
            )
    return made


def _labels_described(
    slabs: Sequence[str], policies: Mapping[str, Mapping[str, Any]]
) -> dict[str, dict[str, str]]:
    """What ``labels.LABELS`` says of every label of a scan with pictures of ``slabs``
    and with the policies ``policies`` (their records in plain values), by the names
    of the labels: its entries for a slab once for every slab, its entries for a bed
    once for every bed, the entries that need neither, and the policies. A policy that
    is not the record of the package has the entry of a policy that was given under a
    name of its own."""
    described: dict[str, dict[str, str]] = {}
    for pattern, entry in labels.LABELS.items():
        if pattern in labels.POLICIES or pattern == "<policy>":
            continue
        if "<slab>" in pattern:
            names = [pattern.replace("<slab>", slab) for slab in slabs]
        elif "<n>" in pattern:
            names = [pattern.replace("<n>", str(bed)) for bed in _BEDS]
        else:
            names = [pattern]
        described.update({name: dict(entry) for name in names})
    for name, record in policies.items():
        of_table = labels.POLICIES.get(name)
        if of_table is not None and _plain(dataclasses.asdict(of_table)) == record:
            described[name] = dict(labels.LABELS[name])
        else:
            described[name] = dict(labels.LABELS["<policy>"])
            described[name]["slabs"] = f"{record['slab']}: the slab of its record"
    return described


def _stored_as(entry: Mapping[str, str]) -> str:
    """The type in which a label file holds a label: a label of truth values is
    held as bytes."""
    return "uint8" if entry["dtype"] == "bool" else entry["dtype"]


def _policies_of(
    policies: Mapping[str, labels.Policy], slabs: Sequence[str]
) -> dict[str, labels.Policy]:
    """The policies whose labels are made for a preset that is rendered in ``slabs``:
    those for one of these slabs, without those that add the vessels of a policy
    whose label is not made."""
    kept = {name: record for name, record in policies.items() if record.slab in slabs}
    while True:
        fewer = {
            name: record
            for name, record in kept.items()
            if all(added in kept for added in record.add)
        }
        if len(fewer) == len(kept):
            return kept
        kept = fewer


def _run(
    numbers: Sequence[int],
    *,
    presets: Any,
    fields: Any,
    scans_per_scene: Any,
    amount: Any,
    population: Any,
    seed: Any,
    slabs: Any,
    given: bool,
    legacy_networks: Any,
    flow: Any,
    harness: Any,
    fine_labels: Any,
    png_labels: Any,
    fixation: Any,
    mirror: Any,
    eye_digits: Any,
    params: Any,
    recorded_digits: int | None = None,
) -> _Run:
    """The settings of a run, each checked by its name: ``ValueError`` for what a run
    cannot be made with. ``given`` says whether the networks are given, and
    ``recorded_digits`` are the digits of an eye in the names of a data set that is
    taken up again. Every argument but the eyes is given by its name. Among what is
    refused is a preset with a number that the chain cannot compute with: the
    acquisition is asked whether it takes the nominal scan of each without motion
    (``acquire.check_scan``). And a preset on whose A-scans no truth in depth can be
    drawn, or of whose pitch the README of the data set could not say how a thin lumen
    is counted, unless the networks are of before the exchange format
    (:func:`_check_pitch`). And of a run that is to grow its eyes: a solved flow, and
    a name or a value of the params that a model of the eye does not take, or with
    which the capillary model builds no field, as far as that is known without an eye.
    Such a run has side trees where the params do not say (:func:`_of_a_grown_eye`), and
    its settings say so."""
    names = _names(presets, "preset", list(PRESETS))
    names = [name for name in PRESETS if name in names]
    of_fields = tuple(sorted(_fields(fields), key=lambda field: field.code))
    sections = _sections(params)
    legacy = _switch(legacy_networks, "legacy_networks")
    with_flow = _switch(flow, "flow")
    with_harness = _switch(harness, "harness") and not legacy
    if legacy and not given:
        raise ValueError(
            "legacy_networks says how the networks of a directory are read: it needs "
            "that directory (networks)."
        )
    acting_on_nothing = [name for name in _OF_THE_EYE if sections[name]]
    if given and acting_on_nothing:
        raise ValueError(
            f"The sections {acting_on_nothing} of the params are for an eye that is "
            "grown and for the networks that are made of it; the networks of this run "
            "are given, so these sections would act on nothing."
        )
    if with_flow and not given:
        raise ValueError(_NO_FLOW_OF_A_GROWN_EYE)
    if not given:
        sections = _of_a_grown_eye(sections)

    unused = sorted(str(name) for name in sections["presets"] if name not in names)
    if unused:
        raise ValueError(
            f"Section 'presets' of the params names {unused}, which are no presets of "
            f"this run: {names}."
        )
    devices, replaced = {}, {}
    for name in names:
        try:
            devices[name], replaced[name] = _device(name, sections["presets"].get(name, {}))
        except (ValueError, TypeError) as error:
            raise ValueError(
                f"Section 'presets' of the params, preset {name!r}: {error}"
            ) from None
    numbers_of = {name: _number_of(device) for name, device in devices.items()}

    of_slabs: dict[str, tuple[str, ...]] = {}
    for name, device in devices.items():
        if slabs is None:
            of_slabs[name] = tuple(device.slabs)
            continue
        try:
            asked = _names(slabs, "slab", list(device.slabs))
        except ValueError as error:
            raise ValueError(f"The slabs of the preset {name!r}: {error}") from None
        of_slabs[name] = tuple(slab for slab in device.slabs if slab in asked)
    for name, device in devices.items():
        wide = device.field_mm > _TEMPORAL_WIDEST_MM
        if wide and any(field.name == "temporal" for field in of_fields):
            raise ValueError(
                f"The field 'temporal' is offered for a preset with a field of up to "
                f"{_TEMPORAL_WIDEST_MM:g} mm; the preset {name!r} has {device.field_mm:g} "
                "mm, whose corners would lie beyond what a network can be built for."
            )

    for name, device in devices.items():
        try:
            acquire.check_scan(
                device, 0, randomise.Acquisition(motion=0.0), list(of_slabs[name])
            )
        except ValueError as error:
            of_params = (
                "Section 'presets' of the params, preset" if replaced[name] else "Preset"
            )
            raise ValueError(f"{of_params} {name!r}: {error}") from None
    if not legacy:
        for device in devices.values():
            _check_pitch(device)

    count = _whole(scans_per_scene, "scans_per_scene", 1, _MOST_SCANS)
    of_seed = randomise.checked_seed(seed)
    try:
        randomiser = randomise.parameters(sections["randomise"])
    except ValueError as error:
        raise ValueError(f"Section 'randomise' of the params: {error}") from None
    randomise.draw(devices[names[0]], 0, amount, population, params=sections["randomise"])

    policies: dict[str, labels.Policy] = {}
    if legacy and sections["labels"]:
        raise ValueError(
            "Section 'labels' of the params gives policies, and no label of a policy "
            "can be made for a network of before the exchange format had a version "
            "(legacy_networks)."
        )
    if not legacy:
        try:
            policies = _policies(sections["labels"])
        except (ValueError, TypeError) as error:
            raise ValueError(f"Section 'labels' of the params: {error}") from None
    every_slab = list(dict.fromkeys(slab for name in names for slab in devices[name].slabs))
    taken = _labels_described(every_slab, {})
    for name in policies:
        if name in taken or name.endswith("_fine"):
            raise ValueError(
                f"Section 'labels' of the params gives a policy the name {name!r}, which "
                "is the name of another label, or ends as the name of a label on the "
                "fine grid does."
            )
    of_policies = {name: _policies_of(policies, of_slabs[name]) for name in names}

    needed = len(str(max(numbers)))
    if eye_digits is not None:
        digits = _whole(eye_digits, "eye_digits", 1, len(str(_MOST_EYE)))
    elif recorded_digits is not None:
        digits = recorded_digits
    else:
        digits = max(_LEAST_EYE_DIGITS, needed)
    if digits < needed:
        raise ValueError(
            f"The largest eye of this command, {max(numbers)}, has {needed} digits, and "
            f"the names of the data set give an eye {digits} (eye_digits): they would "
            "no longer sort by eye. A data set that is to hold such eyes is begun with "
            "that many digits."
        )

    recorded = network.package_version()
    plain_devices = {}
    for name, device in devices.items():
        plain_devices[name] = {
            "number": numbers_of[name],
            "digest": digest(device),
            "replaced": replaced[name],
            "randomise": _brought_by(name, sections["randomise"]),
            "slabs": list(of_slabs[name]),
            "policies": list(of_policies[name]),
            "forms": _plain(forms_of(device)),
            "fields": _plain(dataclasses.asdict(device)),
        }
    settings = {
        "format_version": FORMAT_VERSION,
        "package": {
            "version": recorded.split("+")[0],
            "as_installed": bool(network.runs_as_installed()),
        },
        "seed": str(of_seed),
        "presets": plain_devices,
        "fields": [field.name for field in of_fields],
        "scans_per_scene": count,
        "amount": float(amount) + 0.0,
        "population": population,
        "fixation": _switch(fixation, "fixation"),
        "mirror": _switch(mirror, "mirror"),
        "networks": {"given": given, "legacy": legacy, "flow": with_flow},
        "truth": {"written": not legacy},
        "labels": {
            "fine": _switch(fine_labels, "fine_labels"),
            "png": _switch(png_labels, "png_labels"),
            "harness": with_harness,
            "policies": {
                name: _plain(dataclasses.asdict(record)) for name, record in policies.items()
            },
        },
        "randomise": _plain(randomiser),
        "settings_not_rendered": {},
        "params": _plain({name: section for name, section in sections.items() if section}),
        "eye_digits": digits,
    }
    return _Run(
        settings=settings,
        digest=_sha256(settings),
        devices=devices,
        slabs=of_slabs,
        policies=of_policies,
        fields=of_fields,
        randomiser=dict(sections["randomise"]),
        of_the_eye={name: sections[name] for name in _OF_THE_EYE},
    )


# ----------------------------------------------------------------------------
# the networks of the scenes
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class _Network:
    """The network of a scene with its surfaces: nodes, segments and description as
    the instrument reads them, the layer grid where it is a network of the exchange
    format, and the name by which a message knows it."""

    nodes: pd.DataFrame
    segments: pd.DataFrame
    meta: dict[str, Any]
    surfaces: Surfaces
    layer_grid: dict[str, np.ndarray] | None
    name: str


@dataclass(frozen=True)
class _Made:
    """A scene as a run builds it: the scene, its network, the centre of its field
    with the fixation offset that it holds (mm), whether the network carries a solved
    flow, and the seconds that network and scene took."""

    scene: Scene
    network: _Network
    centre_mm: tuple[float, float]
    fixation_mm: tuple[float, float]
    flow_solved: bool
    seconds: dict[str, float]


def _generator() -> tuple[Any, Any]:
    """The two modules of the generator of capillary beds."""
    capillaries, wiring = (
        importlib.import_module(f"vivarium_eye_vessels.retina.{name}") for name in _GENERATOR
    )
    return capillaries, wiring


def _networks_directory(networks: Any) -> Path | None:
    """The directory of the networks that are given, or None where none is given and
    the eyes are grown."""
    if networks is None:
        return None
    try:
        directory = Path(networks)
    except TypeError:
        raise ValueError(
            f"networks takes the directory that holds the networks; got {networks!r}."
        ) from None
    if not directory.is_dir():
        raise ValueError(f"The directory of the networks, {directory}, is no directory.")
    return directory


def _description_of(prefix: Path) -> dict[str, Any]:
    """What the description of the network with the names ``prefix`` holds. A
    :class:`DatasetError` names a description that cannot be read or that is no
    description: a JSON file that holds entries by their names."""
    path = prefix.with_name(f"{prefix.name}{_NETWORK_FILES[-1]}")
    try:
        described = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise DatasetError(
            f"The network {prefix.name} cannot be read: its description {path.name} is no "
            f"JSON file that can be read ({error})."
        ) from None
    if not isinstance(described, dict):
        raise DatasetError(
            f"The network {prefix.name} cannot be read: its description {path.name} holds "
            "no entries by their names, as the description of a network does."
        )
    return described


def _read_network(prefix: Path, legacy: bool) -> _Network:
    """The network whose files begin with ``prefix``: the four files of the exchange
    format, or the three or four of a network of before the format had a version. A
    :class:`DatasetError` names the file that is missing or cannot be read, and says
    what a network breaks of the rules of the format; and it names a network whose
    description holds under the key of the side trees anything but what the capillary
    model writes there (:func:`_side_trees_said`), before a table is read."""
    of_nodes, of_segments, of_layers, description = (
        prefix.with_name(f"{prefix.name}{ending}") for ending in _NETWORK_FILES
    )
    needed = [of_nodes, of_segments, description, *(() if legacy else (of_layers,))]
    missing = [path.name for path in needed if not path.is_file()]
    if missing:
        raise DatasetError(
            f"The network {prefix.name} cannot be read: "
            + ("the file" if len(missing) == 1 else "the files")
            + f" {_listed(missing, limit=len(missing))} "
            + ("is" if len(missing) == 1 else "are")
            + f" missing in {prefix.parent}."
        )
    described = _description_of(prefix)
    _side_trees_said(described, prefix.name)
    if of_layers.is_file():
        try:
            held = _arrays_of(of_layers)
        except (OSError, ValueError, zipfile.BadZipFile) as error:
            raise DatasetError(
                f"The network {prefix.name} cannot be read: its layer file "
                f"{of_layers.name} is no archive of arrays that numpy.load reads "
                f"({error})."
            ) from None
        no_numbers = [name for name, (kind, _) in held.items() if kind == "object"]
        if no_numbers:
            raise DatasetError(
                f"The network {prefix.name} cannot be read: its layer file "
                f"{of_layers.name} holds {_listed(no_numbers)} as arrays of objects. A "
                "layer file holds arrays of numbers, and nothing else is read from one."
            )
    try:
        if not legacy:
            nodes, segments, meta, grid = interchange.load(prefix)
            return _Network(nodes, segments, meta, from_layer_grid(grid), grid, prefix.name)
        old_grid = None
        if of_layers.is_file():
            with np.load(of_layers, allow_pickle=False) as arrays:
                old_grid = {name: arrays[name] for name in arrays.files}
        nodes, segments, meta, surfaces = legacy_network(
            pd.read_parquet(of_nodes),
            pd.read_parquet(of_segments),
            described,
            layer_grid=old_grid,
        )
        return _Network(nodes, segments, meta, surfaces, None, prefix.name)
    except (ValueError, OSError, KeyError, zipfile.BadZipFile) as error:
        raise DatasetError(f"The network {prefix.name} cannot be read. {error}") from None


def _flow_said(described: Mapping[str, Any]) -> bool | None:
    """Whether the description of a network says that it carries a solved flow, or
    None where it does not say."""
    flow = described.get("flow")
    solved = flow.get("solved") if isinstance(flow, Mapping) else None
    return bool(solved) if isinstance(solved, (bool, np.bool_)) else None


def _side_trees_said(described: Mapping[str, Any], name: str) -> bool:
    """Whether the description of a network that is given says that the network was
    built with side trees: whether it has the key under which the capillary model of
    the package says so. The key counts only as what that model writes under it, a
    mapping that is not empty: a :class:`DatasetError` names a network whose key holds
    anything else, as false, nothing, 0, an empty mapping or text do, since a network
    without side trees has no such key and a data set would call such a network one
    that was built with them."""
    if _SIDE_TREES not in described:
        return False
    entry = described[_SIDE_TREES]
    if isinstance(entry, Mapping) and entry:
        return True
    raise DatasetError(
        f"The description of the network {name} holds {_shortened(entry)} under the key "
        f"{_SIDE_TREES!r}. That key holds what the capillary model of the package writes "
        "for a field that it built with side trees, a mapping that says how its trees "
        "were grown and what became of them, and a network without side trees has no "
        "such key."
    )


def _flow_solved(read: _Network) -> bool:
    """Whether a network carries a solved flow: what its description says, and where
    it says nothing, whether a piece has a speed."""
    said = _flow_said(read.meta)
    if said is not None:
        return said
    return bool(np.isfinite(read.segments["speed"].to_numpy(dtype=float)).any())


def _other_flow(where: str, name: str, asked: bool) -> str:
    """What is said of a network that carries a solved flow where the data set is
    asked for without one, or the other way round."""
    return (
        f"{where}: the network {name} "
        + (
            "carries no solved flow, and the data set is asked for with flow"
            if asked
            else "carries a solved flow, and the data set is not asked for with flow "
            "(flow, --flow)"
        )
        + ". Every scan of a data set shares that choice."
    )


def _room_mm(
    field: Mapping[str, Any], centre: tuple[float, float], device: Preset
) -> tuple[float, float]:
    """How far the field of a preset about ``centre`` can be moved along x and along
    y inside a network that is given, mm: what its field and margin leave beyond the
    field of the preset, less the border that the preset reads; not below 0 and not
    above the most that a fixation offset is."""
    held = field["side"] / 2.0 + field["margin"]
    reach = device.field_mm / 2.0 + border_um(device) / 1000.0
    room = []
    for axis in (0, 1):
        beside = held - abs(centre[axis] - field["centre"][axis]) - reach
        room.append(float(min(_FIXATION_MOST_MM, max(0.0, beside))))
    return room[0], room[1]


class _Source:
    """Where the scenes of a run come from: the networks of a directory, or the
    growth engine with the generator of capillary beds.

    ``directory`` holds the networks that are given (None: they are grown), ``legacy``
    says that they are of before the exchange format had a version, ``flow`` whether
    the data set is asked for with a solved flow, which networks that are given carry
    and an eye that is grown never does, and ``of_the_eye`` holds the parameters of
    the growth engine, of the vessel geometry, of the layer model and of the capillary
    model by their sections. One eye is held at a time.
    """

    def __init__(
        self,
        directory: Path | None,
        legacy: bool,
        flow: bool,
        of_the_eye: Mapping[str, Mapping[str, Any]],
    ) -> None:
        self.directory, self.legacy, self.flow = directory, legacy, flow
        self.of_the_eye = of_the_eye
        self._grown: tuple[int, Any, Any, Any] | None = None
        self._given: dict[tuple[int, str], list[Path]] | None = None
        self._checked: dict[Path, tuple[bool, bool]] = {}
        self._kind_of_eye: dict[int, tuple[str, bool]] = {}

    def scene(
        self, seed: int, eye: int, field: _Field, device: Preset, fixation: bool
    ) -> _Made:
        """The scene of an eye, a field and a preset: its network, read or grown, the
        centre of its field with the fixation offset of the scene, and the scene that
        the instrument builds of them. A :class:`DatasetError` names the eye or the
        scene that cannot be made."""
        number = _number_of(device)
        where = f"Eye {eye}, field {field.name!r}, preset {device.name!r}"
        started = time.perf_counter()
        if self.directory is not None:
            read = _read_network(self._prefix(eye, field.name, number), self.legacy)
            named = _named_centre(field, read.meta.get("anat", {}), where)
            most = _room_mm(read.meta["field"], named, device)
            offset = _fixation(seed, eye, field, number, most) if fixation else (0.0, 0.0)
            centre = (named[0] + offset[0], named[1] + offset[1])
        else:
            state, nodes, plan = self._eye(eye)
            named = _named_centre(field, state["anat"], where)
            most = (_FIXATION_MOST_MM, _FIXATION_MOST_MM)
            offset = _fixation(seed, eye, field, number, most) if fixation else (0.0, 0.0)
            centre = (named[0] + offset[0], named[1] + offset[1])
            read = self._grow(state, nodes, plan, field, centre, device, where)
        solved = _flow_solved(read)
        if solved != self.flow:
            raise DatasetError(_other_flow(where, read.name, self.flow))
        read_in = time.perf_counter()
        try:
            made = build_scene(
                read.nodes, read.segments, read.meta, read.surfaces, device, centre
            )
        except ValueError as error:
            raise DatasetError(f"{where}, network {read.name}: {error}") from None
        seconds = {"network": read_in - started, "scene": time.perf_counter() - read_in}
        return _Made(made, read, centre, offset, solved, seconds)

    def check(self, eye: int, field: _Field, device: Preset) -> None:
        """Refuse the scene of an eye, a field and a preset of which the directory of
        the networks cannot give the network, as far as the names of its files and its
        description say: no network or more than one, a description that cannot be
        read, a network of the exchange format where the run reads networks of before
        the format had a version, or the other way round, and a network that carries a
        solved flow where the data set is asked for without one, or the other way
        round. Where the description does not say whether the flow is solved, the
        speeds of the pieces do. A :class:`DatasetError` names the network or the
        scene; no table of nodes and no layer file is read. A network that was built
        with side trees, which its description says under a key of that name, is taken
        as any other, with two things refused: a description whose key holds anything
        but what the capillary model writes there, a mapping that is not empty
        (:func:`_side_trees_said`), and an eye of which the network of one scene was
        built with side trees and that of another scene without, since two scenes of
        one eye show the same vessels. The eye is held over the scenes that this door
        is asked of, which are those that a command is still to make; the closing step
        holds it over all scans of an eye."""
        assert self.directory is not None
        prefix = self._prefix(eye, field.name, _number_of(device))
        if prefix not in self._checked:
            described = _description_of(prefix)
            if self.legacy and "format_version" in described:
                raise DatasetError(
                    f"The network {prefix.name} is of format version "
                    f"{_shortened(described['format_version'])} of the exchange format: "
                    "it is read as it is, without legacy_networks (--legacy-networks), "
                    "which reads the networks of before the format had a version."
                )
            if not self.legacy and "format_version" not in described:
                raise DatasetError(
                    f"The description of the network {prefix.name} names no "
                    "format_version: it is no network of the exchange format. A network "
                    "of before the format had a version is read with legacy_networks "
                    "(--legacy-networks)."
                )
            with_side_trees = _side_trees_said(described, prefix.name)
            solved = _flow_said(described)
            if solved is None:
                segments = prefix.with_name(f"{prefix.name}{_NETWORK_FILES[1]}")
                try:
                    speed = pq.read_table(segments, columns=["speed"]).column("speed")
                    solved = bool(np.isfinite(speed.to_numpy().astype(float)).any())
                except (OSError, ValueError, KeyError, pa.ArrowException):
                    # a table that cannot be read is named when the scene is made
                    solved = self.flow
            self._checked[prefix] = (solved, with_side_trees)
        solved, with_side_trees = self._checked[prefix]
        if solved != self.flow:
            where = f"Eye {eye}, field {field.name!r}, preset {device.name!r}"
            raise DatasetError(_other_flow(where, prefix.name, self.flow))
        first, kind_of_first = self._kind_of_eye.setdefault(
            eye, (prefix.name, with_side_trees)
        )
        if kind_of_first != with_side_trees:
            with_them, without = (
                (prefix.name, first) if with_side_trees else (first, prefix.name)
            )
            raise DatasetError(
                f"Eye {eye} is given networks of both kinds: the description of the "
                f"network {with_them} has the key {_SIDE_TREES!r}, under which a network "
                "says that it was built with side trees, and that of the network "
                f"{without} has no such key. {_ONE_KIND_FOR_AN_EYE}"
            )

    def _prefix(self, eye: int, field: str, number: int) -> Path:
        """The beginning of the names of the files of the network of a scene in the
        directory of the networks: ``e<eye>_f<field>_p<number of the preset>`` where a
        description of that name is there, else ``e<eye>_f<field>``, the eye with any
        number of zeros before it. The directory is listed once."""
        if self._given is None:
            self._given = {}
            assert self.directory is not None
            for path in sorted(self.directory.glob("e*.json")):
                named = re.fullmatch(r"e(\d+)_f(.+)\.json", path.name)
                if named:
                    key = (int(named.group(1)), named.group(2))
                    prefix = path.with_name(path.name.removesuffix(".json"))
                    self._given.setdefault(key, []).append(prefix)
        for ending in (f"{field}_p{number}", field):
            found = self._given.get((eye, ending), [])
            if len(found) > 1:
                raise DatasetError(
                    f"The directory of the networks holds more than one network of eye "
                    f"{eye} in the field {field!r}: "
                    f"{_listed([f'{path.name}.json' for path in found])}."
                )
            if found:
                return found[0]
        raise DatasetError(
            f"The directory of the networks holds no network of eye {eye} in the field "
            f"{field!r}: no description e<eye>_f{field}_p{number}.json and no "
            f"e<eye>_f{field}.json."
        )

    def _eye(self, eye: int) -> tuple[Any, Any, Any]:
        """The growth state of an eye, its node table and the plan of its capillary
        beds, which is made once for an eye. The eye of a number is the eye of that
        seed, and its node table carries how it was made, which a network of the eye
        hands on as its provenance. An eye whose development is not finished is
        refused, and so is one that the growth engine, the vessel geometry, the layer
        model or the capillary model refuses to make, or cannot compute, with the
        values that it is given: a :class:`DatasetError` names the eye."""
        if self._grown is not None and self._grown[0] == eye:
            return self._grown[1:]
        capillaries, wiring = _generator()
        plexus = importlib.import_module("vivarium_eye_vessels.retina.plexus")
        try:
            state = plexus.run(eye, dict(self.of_the_eye["plexus"]))
        except (ValueError, TypeError) as error:
            raise self._refused(f"Eye {eye}", error) from None
        reason = unfinished(state)
        if reason:
            raise DatasetError(
                f"Eye {eye} is not a finished eye: {reason}. A data set holds finished "
                "eyes: leave the eye out, or give the growth engine more steps."
            )
        bed_params = dict(self.of_the_eye["capillaries"])
        try:
            nodes = network.vessel_network(state, eye, dict(self.of_the_eye["geometry"]))
            if self.of_the_eye["layers"]:
                layers = capillaries.eye_layers(
                    state, dict(self.of_the_eye["layers"]), bed_params
                )
                plan = wiring.eye_plan(state, nodes, bed_params, layers=layers)
            else:
                plan = wiring.eye_plan(state, nodes, bed_params)
        except (ValueError, TypeError) as error:
            raise self._refused(f"Eye {eye}", error) from None
        self._grown = (eye, state, nodes, plan)
        return state, nodes, plan

    def _grow(
        self,
        state: Any,
        nodes: Any,
        plan: Any,
        field: _Field,
        centre: tuple[float, float],
        device: Preset,
        where: str,
    ) -> _Network:
        """The network of one scene of a grown eye, made without a solve of its flow:
        its side is the field of the preset and its centre holds the fixation offset.
        A field that was given by its centre is first asked of the capillary model. A
        field that cannot be built is a :class:`DatasetError` that names the scene."""
        capillaries, _ = _generator()
        bed_params = dict(self.of_the_eye["capillaries"])
        try:
            if field.centre_mm is not None:
                capillaries.check_field(state, centre, device.field_mm, bed_params)
            made_nodes, segments, meta, grid = capillaries.network(
                state, nodes, centre, device.field_mm, bed_params, plan=plan, flow=False
            )
        except (ValueError, TypeError) as error:
            raise self._refused(where, error) from None
        return _Network(made_nodes, segments, meta, from_layer_grid(grid), grid, "of the eye")

    def _refused(self, where: str, error: Exception) -> Exception:
        """What a run says of an eye or a field that a model of the eye does not make
        with the values that it is given: the sentence of the model where it refuses a
        value, and where it cannot compute with one because the value is of another
        kind than the model takes, as text where a number stands, a sentence that names
        the sections of the params that hold values. The growth engine and the vessel
        geometry ask the names of their parameters and not their kinds, so such a value
        is found by the build alone. An error of that kind in a run that gives no value
        for an eye is none of a value, and is handed on as it is."""
        if isinstance(error, ValueError):
            return DatasetError(f"{where}: {error}")
        given = list(_given_values(self.of_the_eye))
        if not given:
            return error
        sections = "sections" if len(given) > 1 else "section"
        named = _joined(given, mark="'")
        return DatasetError(
            f"{where}: a value of the params is of another kind than the models of the "
            "eye take, as text is where a number stands, and they cannot compute with "
            f"it ({error}); the values for the eye stand in the {sections} {named}."
        )


def scene_of(
    eye: int,
    field: str | tuple[float, float] = _FIELD_BY_DEFAULT,
    preset: Preset = PRESETS[_PRESET_BY_DEFAULT],
    seed: int = 0,
    networks: Path | None = None,
    flow: bool = False,
    fixation: bool = True,
    params: dict[str, Any] | None = None,
) -> tuple[Scene, dict[str, Any]]:
    """The scene of one eye, one field of view and one preset, as a run of
    :func:`write_dataset` builds it, with the description of its network.

    ``eye`` is the number of the eye and ``field`` its field of view: ``"fovea"``,
    ``"disc"``, ``"temporal"`` or a centre (x, y) in mm. ``preset`` is a preset of
    ``presets.PRESETS`` or one that was made of it. Field and preset are by default those
    of :func:`write_dataset`. ``seed`` is the seed of the data
    set, of which the fixation offset of the scene is drawn; ``fixation=False`` leaves
    the field at its centre. ``networks`` is the directory of the networks that are
    given; without it the eye of that number is grown by the growth engine and the
    network of its field made by the capillary model of the package, without a solve
    of its flow. ``flow`` says that the network that is given carries a solved flow,
    and ``params`` holds parameters of the growth engine, the vessel geometry, the
    layer model and the capillary model under ``plexus``, ``geometry``, ``layers`` and
    ``capillaries``, for an eye that is grown: its field is built with side trees unless
    ``capillaries`` says ``side_trees`` 0, and a network that is given and was built with
    them is read as any other, as a run of :func:`write_dataset` does both.

    The description is a copy that is the caller's own. ``ValueError`` is raised for
    what is no eye, no field, no preset of the package and no seed, for sections of
    ``params`` that would act on nothing, that name what a model of the eye does not
    take or that give the capillary beds a value with which no field is built, and for
    ``flow`` with an eye that is to be grown; a ``DatasetError``
    names a network that cannot be read, that does not agree with ``flow`` or that
    does not hold the field, and an eye or a field that cannot be made. A network
    whose description holds under the key ``side_trees`` anything but a mapping that is
    not empty is such a network that cannot be read, in the words in which a run
    refuses it: a scene is not asked of the door of the networks of a run, and the
    description of its network is held where the network is read.
    """
    try:
        (number,) = _eyes([eye])
    except ValueError:
        raise ValueError(
            f"The eye of a scene is one whole number from 0 up; got {eye!r}."
        ) from None
    of_fields = _fields(field)
    if len(of_fields) != 1:
        raise ValueError(f"A scene is that of one field of view; got {field!r}.")
    _number_of(preset)
    of_seed = randomise.checked_seed(seed)
    sections = _sections(params)
    other = [name for name in _SECTIONS if name not in _OF_THE_EYE and sections[name]]
    if other:
        raise ValueError(
            f"scene_of takes the sections {list(_OF_THE_EYE)} of the params; got {other} "
            "as well. The preset of a scene is given as a record."
        )
    directory = _networks_directory(networks)
    acting_on_nothing = [name for name in _OF_THE_EYE if sections[name]]
    if directory is not None and acting_on_nothing:
        raise ValueError(
            f"The sections {acting_on_nothing} of the params are for an eye that is "
            "grown; the network of this scene is given."
        )
    with_flow = _switch(flow, "flow")
    if directory is None:
        if with_flow:
            raise ValueError(_NO_FLOW_OF_A_GROWN_EYE)
        sections = _of_a_grown_eye(sections)
    if of_fields[0].name == "temporal" and preset.field_mm > _TEMPORAL_WIDEST_MM:
        raise ValueError(
            f"The field 'temporal' is offered for a preset with a field of up to "
            f"{_TEMPORAL_WIDEST_MM:g} mm; the preset {preset.name!r} has "
            f"{preset.field_mm:g} mm."
        )
    source = _Source(
        directory, False, with_flow, {name: sections[name] for name in _OF_THE_EYE}
    )
    made = source.scene(of_seed, number, of_fields[0], preset, _switch(fixation, "fixation"))
    return made.scene, copy.deepcopy(dict(made.scene.meta))


# ----------------------------------------------------------------------------
# the directory of a data set, and the run that fills it
# ----------------------------------------------------------------------------
def _directory(out: Any) -> Path:
    """The directory of a data set as a path, or a ``ValueError`` for what names none."""
    try:
        return Path(out)
    except TypeError:
        raise ValueError(f"out takes the directory of the data set; got {out!r}.") from None


def _read_json(path: Path) -> Any:
    """What a JSON file of a data set holds; a :class:`DatasetError` names a file that
    cannot be read."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise DatasetError(
            f"{path.name} of the data set in {path.parent} cannot be read. {error}"
        ) from None


def _run_of(out: Path) -> dict[str, Any]:
    """What ``run.json`` of a data set holds: the settings that its scans share
    (``settings``) and their digest (``digest``). A :class:`DatasetError` says that a
    directory holds no data set, or one whose settings are not those of its digest."""
    path = out / _RUN_FILE
    if not path.is_file():
        raise DatasetError(f"{out} holds no data set: it has no {_RUN_FILE}.")
    recorded = _read_json(path)
    settings = recorded.get("settings") if isinstance(recorded, dict) else None
    if not isinstance(settings, dict) or recorded.get("digest") != _sha256(settings):
        raise DatasetError(
            f"{_RUN_FILE} of the data set in {out} does not hold the settings of a run "
            "with their digest: it was changed, or it is no file of a data set."
        )
    return recorded


def _begun(out: Path) -> dict[str, Any] | None:
    """What ``run.json`` holds of the data set that a directory holds already, or None
    for a directory that does not exist yet or is empty. A directory that holds
    something and no data set, and a file, are refused."""
    try:
        if out.is_symlink() and not out.exists():
            raise UnusableDirectory(
                f"The output directory {out} is a link to a place that does not exist."
            )
        if out.exists() and not out.is_dir():
            raise UnusableDirectory(f"The output directory {out} is a file.")
        held = sorted(path.name for path in out.iterdir()) if out.is_dir() else []
    except OSError as error:
        raise UnusableDirectory(
            f"The output directory {out} cannot be read: {error.strerror or error}."
        ) from None
    # a command that begins the data set at this moment has its run.json under way
    held = [name for name in held if not re.fullmatch(_RUN_UNDER_WAY, name)]
    if not held:
        return None
    if _RUN_FILE not in held:
        raise UnusableDirectory(
            f"The output directory {out} is not empty and holds no data set: it has no "
            f"{_RUN_FILE}, and holds {_listed(held)}. A data set is written to a "
            "directory that does not exist yet, that is empty, or that holds a data "
            "set with the same settings, which is then taken up again."
        )
    return _run_of(out)


@dataclass(frozen=True)
class _Job:
    """A run that is ready to be made: the directory of its data set, which holds its
    ``run.json``, its settings, its eyes in their order, and where its scenes come
    from."""

    out: Path
    run: _Run
    eyes: tuple[int, ...]
    source: _Source


def _scans_to_make(
    out: Path, run: _Run, eyes: Sequence[int]
) -> list[tuple[int, _Field, Preset, list[int]]]:
    """The scenes of the eyes of a command that are still to be made, in the order in
    which a run makes them, each with the numbers of its scans without a row: the eye,
    the field, the preset and the scans that are still to be made. A scene is among
    them when one of its scans has no row, and, in a run that writes the truth in
    depth, when the scene has no row of its own, also where every scan has one."""
    count = run.settings["scans_per_scene"]
    with_truth = run.settings["truth"]["written"]
    to_make = []
    for eye in eyes:
        for field in run.fields:
            for device in run.devices.values():
                number = _number_of(device)
                missing = [
                    scan
                    for scan in range(count)
                    if not (
                        out
                        / _ROWS
                        / f"{_scan_id(eye, field.name, number, scan, run.digits)}.json"
                    ).is_file()
                ]
                prefix = _scene_prefix(eye, field.name, number, run.digits)
                without_a_row = not (out / _SCENE_ROWS / f"{prefix}.json").is_file()
                if missing or (with_truth and without_a_row):
                    to_make.append((eye, field, device, missing))
    return to_make


def _drawn(
    run: _Run, eye: int, field: _Field, device: Preset, scan: int
) -> tuple[int, randomise.Acquisition]:
    """The seed of one scan of a run and the settings that the randomiser draws for it."""
    settings = run.settings
    scan_seed = _scan_seed(run.seed, eye, field, _number_of(device), scan)
    drawn = randomise.draw(
        device, scan_seed, settings["amount"], settings["population"], params=run.randomiser
    )
    return scan_seed, drawn


def _check_scans(run: _Run, to_make: Sequence[tuple[int, _Field, Preset, list[int]]]) -> None:
    """Refuse a run of which the chain would refuse a scan. The settings of every scan
    that is still to be made are drawn as the run draws them, and the acquisition is
    asked whether it takes the scan (``acquire.check_scan``): the plan of its motion is
    drawn, and no picture is made. A ``ValueError`` names the first scan that is
    refused, as the scan with a rate of events that gives a volume more events than it
    has B-scans."""
    for eye, field, device, missing in to_make:
        for scan in missing:
            scan_seed, drawn = _drawn(run, eye, field, device, scan)
            try:
                acquire.check_scan(device, scan_seed, drawn, list(run.slabs[device.name]))
            except ValueError as error:
                raise ValueError(
                    f"Eye {eye}, field {field.name!r}, preset {device.name!r}, scan {scan}: "
                    f"{error}"
                ) from None


def _check_networks(
    source: _Source, to_make: Sequence[tuple[int, _Field, Preset, list[int]]]
) -> None:
    """Refuse a run whose networks are given and do not hold what its scenes need, as
    far as their descriptions say (:meth:`_Source.check`), with a ``ValueError`` that
    names the scene or the network."""
    for eye, field, device, _ in to_make:
        try:
            source.check(eye, field, device)
        except DatasetError as error:
            raise ValueError(str(error)) from None


def _same_settings(directory: Path, begun: Mapping[str, Any], run: _Run) -> None:
    """Refuse a directory whose data set was begun with other settings than those of a
    run, by the names of the settings that differ."""
    if begun["digest"] == run.digest:
        return
    differ = sorted(
        name
        for name in {*begun["settings"], *run.settings}
        if _sha256(begun["settings"].get(name)) != _sha256(run.settings.get(name))
    )
    raise UnusableDirectory(
        f"The output directory {directory} holds a data set that was begun with "
        f"other settings than those of this command: they differ in {differ} "
        f"({_RUN_FILE} has those of the data set). A data set is taken up again, "
        "or filled by several commands at once, with the same settings; another "
        "data set is written to a directory of its own."
    )


def _prepared(
    out: Any,
    eyes: Any,
    *,
    presets: Any,
    fields: Any,
    scans_per_scene: Any,
    amount: Any,
    population: Any,
    seed: Any,
    slabs: Any,
    networks: Any,
    legacy_networks: Any,
    flow: Any,
    harness: Any,
    fine_labels: Any,
    png_labels: Any,
    fixation: Any,
    mirror: Any,
    eye_digits: Any,
    params: Any,
) -> _Job:
    """A run with its arguments checked and its directory ready: ``run.json`` is there,
    written by this run or by one with the same settings, and the directory takes
    files. Every argument but the directory and the eyes is given by its name.

    ``ValueError`` names what a run cannot be made with, before an eye is grown, a
    table of a network read or a scan written; an :class:`UnusableDirectory`, which is
    one, the directory that cannot take the data set. Among what is refused there is a
    run whose networks are given and do not hold what its scenes need, as far as the
    names of their files and their descriptions say: no network of an eye in a field,
    more than one, a description that cannot be read, a network of the other kind than
    ``legacy_networks`` says, a flow that is solved where the run asks for none, or
    the other way round, a key of the side trees that holds no mapping, or an eye with
    a network that was built with side trees and one that was not
    (:func:`_check_networks`). And a run of which the chain would
    refuse a scan: the settings of every scan that the command is still to make are
    drawn and held against the acquisition (:func:`_check_scans`). And a run that is to
    grow its eyes with a solved flow, or with a name or a value of the params that a
    model of the eye does not take or with which the capillary model builds no field,
    as far as that is known without an eye (:func:`_run`).
    """
    directory = _directory(out)
    numbers = _eyes(eyes)
    given = _networks_directory(networks)

    def settled(begun: Mapping[str, Any] | None) -> _Run:
        digits = None if begun is None else begun["settings"].get("eye_digits")
        return _run(
            numbers,
            presets=presets,
            fields=fields,
            scans_per_scene=scans_per_scene,
            amount=amount,
            population=population,
            seed=seed,
            slabs=slabs,
            given=given is not None,
            legacy_networks=legacy_networks,
            flow=flow,
            harness=harness,
            fine_labels=fine_labels,
            png_labels=png_labels,
            fixation=fixation,
            mirror=mirror,
            eye_digits=eye_digits,
            params=params,
            recorded_digits=digits,
        )

    begun = _begun(directory)
    run = settled(begun)
    if begun is not None:
        _same_settings(directory, begun, run)
    source = _Source(
        given,
        run.settings["networks"]["legacy"],
        run.settings["networks"]["flow"],
        run.of_the_eye,
    )
    to_make = _scans_to_make(directory, run, numbers)
    if given is not None:
        _check_networks(source, to_make)
    _check_scans(run, to_make)
    if begun is None:
        try:
            prepared_directory(directory)
        except UnusableDirectory:
            # another command may have begun the data set since this one looked
            begun = _begun(directory)
            if begun is None:
                raise
            run = settled(begun)
            _same_settings(directory, begun, run)
    if begun is not None:
        try:
            with tempfile.TemporaryFile(dir=directory):
                pass
        except OSError as error:
            raise UnusableDirectory(
                f"The output directory {directory} cannot be written to: "
                f"{error.strerror or error}."
            ) from None
        return _Job(directory, run, tuple(numbers), source)
    recorded = {"digest": run.digest, "settings": run.settings}
    _write_whole(directory / _RUN_FILE, _json(recorded), own=True)
    if _run_of(directory)["digest"] != run.digest:
        raise UnusableDirectory(
            f"Another command began a data set with other settings in {directory} at "
            "the same time. A data set is filled by commands with the same settings."
        )
    return _Job(directory, run, tuple(numbers), source)


def _as_written(array: np.ndarray, left: bool) -> np.ndarray:
    """A picture or a label as its file holds it: truth values as bytes, 0 and 1, and
    for an eye that is written as a left eye flipped left to right."""
    stored = array.astype(np.uint8) if array.dtype == bool else array
    return np.ascontiguousarray(stored[:, ::-1] if left else stored)


def _text(value: Any) -> str:
    """A value as the text of a column that holds JSON."""
    return json.dumps(_plain(value), allow_nan=False)


def _columns(table: str, in_place: Mapping[str, Sequence[str]]) -> list[Column]:
    """The columns of a table of a data set in their order: those of ``TABLES``, and
    in the place of a column that stands for several, those whose names ``in_place``
    gives under its name."""
    made = []
    for column in TABLES[table][1]:
        names = in_place.get(column.name, [column.name])
        made += [dataclasses.replace(column, name=name) for name in names]
    return made


def _scan_columns(slabs: Sequence[str]) -> list[Column]:
    """The columns of ``scans.parquet`` for scans with pictures of ``slabs``."""
    per_slab = [column.name for column in TABLES[_SCANS][1] if "<slab>" in column.name]
    return _columns(
        _SCANS,
        {name: [name.replace("<slab>", slab) for slab in slabs] for name in per_slab},
    )


def _scene_columns() -> list[Column]:
    """The columns of ``scenes.parquet``: a column of a kind of vessel once for every
    kind, and a column of a bed once for every bed with the label of a vessel between
    beds."""
    of_table = [column.name for column in TABLES[_SCENES][1]]
    kinds = list(interchange.KIND_NAMES.values())
    in_place = {
        name: [name.replace("<kind>", kind) for kind in kinds]
        for name in of_table
        if "<kind>" in name
    }
    in_place.update(
        {
            name: [name.replace("<n>", str(bed)) for bed in _BEDS]
            for name in of_table
            if "<n>" in name
        }
    )
    return _columns(_SCENES, in_place)


def _of_row(columns: Sequence[Column], values: Mapping[str, Any]) -> dict[str, Any]:
    """The values of a row under the names of its columns and in their order. A number
    that is not defined is no number of a row: it is left empty."""
    row = {}
    for column in columns:
        value = values[column.name]
        undefined = column.kind == _NUMBER and not math.isfinite(value)
        row[column.name] = None if undefined else value
    return row


def _row(
    run: _Run,
    made: _Made,
    shot: acquire.Shot,
    eye: int,
    field: _Field,
    device: Preset,
    scan: int,
    scan_seed: int,
    left: bool,
    in_depth: tuple[int, int, int, int],
    black: Mapping[str, float],
) -> dict[str, Any]:
    """The row of one scan: the columns of ``scans.parquet`` for the slabs of its
    preset, under their names and in their order, and under ``network`` what the
    description of its network says of the eye, with the rule by which it draws the
    vessels of the eye and, where it was built with side trees, its entry of them.
    ``in_depth`` are the A-scans that read
    another place, those of them that read beside the field, the voxels in which the
    scan could have shown flow, and those of them in depth cells that the volumes of
    the scene do not hold; ``black`` is by slab the share of what the label calls visible
    that is black in the picture (:func:`_black_where_visible`)."""
    record, scene = shot.record, made.scene
    counts = record["counts"]
    number = _number_of(device)
    pixel_um = 1000.0 * device.field_mm / device.export_pixels
    described = dict(record["network"])
    for entry in ("drawn", _SIDE_TREES):
        if entry in scene.meta:
            described[entry] = copy.deepcopy(scene.meta[entry])
    parameters = scene.meta.get("parameters")
    values: dict[str, Any] = {
        "id": _scan_id(eye, field.name, number, scan, run.digits),
        "scene": _scene_prefix(eye, field.name, number, run.digits),
        "eye": eye,
        "field": field.name,
        "preset": device.name,
        "scan": scan,
        "seed": str(scan_seed),
        "field_mm": float(device.field_mm),
        "pixels": int(device.export_pixels),
        "pixel_um": pixel_um,
        "centre_x_mm": made.centre_mm[0],
        "centre_y_mm": made.centre_mm[1],
        "fixation_x_mm": made.fixation_mm[0],
        "fixation_y_mm": made.fixation_mm[1],
        "mirrored": left,
        **record["acquisition"],
        "settings_not_rendered": "",
        "events": _text([volume["events"] for volume in record["volumes"]]),
        "strips": _text(record["strips"]),
        "blink_bands": _text([volume["blinks"] for volume in record["volumes"]]),
        "plateau_gain": float(record["plateau_gain"]),
        "white": float(record["white"]),
        "beam_um": float(record["beam_um"]),
        "limited": int(record["limited"]),
        "a_scans_displaced": int(in_depth[0]),
        "a_scans_beside_field": int(in_depth[1]),
        "voxels_shown": int(in_depth[2]),
        "voxels_shown_outside_axis": int(in_depth[3]),
        "network_nodes": len(made.network.nodes),
        "network_segments": len(made.network.segments),
        **{column.name: int(scene.counts[column.name]) for column in _COUNTS_OF_SCENE},
        "lumen_outside_slabs": float(counts["lumen_outside_slabs"]),
        "flow_solved": made.flow_solved,
        _SIDE_TREES: _SIDE_TREES in scene.meta,
        "network_parameters": "" if parameters is None else _sha256(parameters),
        "notes": _text(list(scene.notes)),
        "run": run.digest,
    }
    for name, share in counts["lumen_fraction"].items():
        values[f"lumen_fraction_{name}"] = float(share)
    for name, share in counts["lumen_unseen"].items():
        values[f"lumen_unseen_{name}"] = float(share)
    for name, share in black.items():
        values[f"visible_black_{name}"] = share
    row = _of_row(_scan_columns(run.slabs[device.name]), values)
    row[_ROW_NETWORK] = described
    return _plain(row)


def _scene_row(
    run: _Run,
    made: _Made,
    eye: int,
    field: _Field,
    device: Preset,
    left: bool,
    written: Mapping[str, np.ndarray],
    measured: Mapping[str, Any],
    parted: tuple[int, int],
    crossings: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """The row of one scene: the columns of ``scenes.parquet`` under their names and
    in their order, and under ``crossing_rows`` the rows of its crossings, each with
    the columns of ``crossings.parquet``. ``written`` are the arrays of its truth file
    as they are written, ``measured`` the numbers that follow from them and from the
    network (``truth.measures``, with those of ``truth.through_each_other``),
    ``parted`` the counts of where the truth and the cells of the instrument part, and
    ``crossings`` what ``truth.crossings`` gives."""
    prefix = _scene_prefix(eye, field.name, _number_of(device), run.digits)
    grid = made.scene.grid
    origin, step = written["origin_mm"], written["step_mm"]
    values: dict[str, Any] = {
        **measured,
        "scene": prefix,
        "eye": eye,
        "field": field.name,
        "preset": device.name,
        "mirrored": left,
        "run": run.digest,
        "centre_x_mm": float(grid.centre_mm[0]),
        "centre_y_mm": float(grid.centre_mm[1]),
        "field_mm": float(grid.field_mm),
        "a_scans": int(grid.a_scans),
        "pitch_um": float(grid.pitch_um),
        "pixels": int(device.export_pixels),
        "lumen_units_by_bed_and_layer": _text(measured["lumen_units_by_bed_and_layer"]),
        "voxels_drawn_and_beds_by_layer": _text(measured["voxels_drawn_and_beds_by_layer"]),
        "voxels_truth_only": int(parted[0]),
        "voxels_cells_only": int(parted[1]),
        "truth_sha256": truth.digest(written),
    }
    for axis, name in enumerate(("depth", "y", "x")):
        values[f"origin_{name}_mm"] = float(origin[axis])
        values[f"step_{name}_mm"] = float(step[axis])
    row = _of_row(_scene_columns(), values)
    of_a_crossing = _columns(_CROSSINGS, {})
    row[_ROW_CROSSINGS] = [
        _of_row(of_a_crossing, {**crossing, "scene": prefix, "eye": eye})
        for crossing in crossings
    ]
    return _plain(row)


def _depth_axis_of(out: Path, prefix: str) -> tuple[int, int] | None:
    """The depth axis of the volumes of a scene that has its row, as the row says it:
    the first cell and the number of cells. None for a scene without a row, whose
    files are still to be written."""
    path = out / _SCENE_ROWS / f"{prefix}.json"
    if not path.is_file():
        return None
    row = _read_json(path)
    axis = (
        [row.get(name) for name in ("first_cell", "cells")] if isinstance(row, dict) else []
    )
    whole = [
        number for number in axis if isinstance(number, int) and not isinstance(number, bool)
    ]
    if len(whole) != 2 or row.get("scene") != prefix:
        raise DatasetError(
            f"{_SCENE_ROWS}/{path.name} of the data set in {out} is not the row of the "
            f"scene {prefix}."
        )
    return whole[0], whole[1]


def _write_scene(
    out: Path,
    run: _Run,
    made: _Made,
    eye: int,
    field: _Field,
    device: Preset,
    left: bool,
) -> tuple[int, int]:
    """Write the files of a scene that has no row yet, and return the depth axis of
    its volumes, the first cell and the number of cells: the four files of its
    network, as they are; its truth in depth; what the depth cells of the instrument
    hold over its field; and, last, its row with the rows of its crossings.

    The vessels that lie through each other are counted on the graph of the network
    first (``truth.through_each_other``), while no volume stands in memory. The truth
    is then drawn from the tables of the network on the A-scans of the scene
    (``truth.volume``), held to be of one mind, measured and written, and only then is
    the cover of the cells made: the two never stand side by side in memory, and
    neither stands beside a scan. For an eye that is written as a left eye the volumes
    are flipped along their columns as they are written, and the network is not. A
    scene whose truth cannot be drawn is a :class:`DatasetError` that names it: a
    network that the format refuses, a field at the edge of its network, more vessel
    about a field than the count on the graph asks in parts of 2 um, pieces that lie
    on each other in more places than it looks at, lumens that need a depth axis of
    more cells than a volume may have, a truth that is not of one mind."""
    prefix = _scene_prefix(eye, field.name, _number_of(device), run.digits)
    net, grid = made.network, made.scene.grid
    of_field = (grid.centre_mm, grid.field_mm)
    try:
        if net.layer_grid is None:
            raise ValueError(
                "The network has no layer grid of the exchange format, without which "
                "it is not saved and no layer of a voxel is read."
            )
        try:
            interchange.save(
                out / _NETWORKS / prefix, net.nodes, net.segments, net.meta, net.layer_grid
            )
        except OSError as error:
            # the format does not say which of its four files it could not write
            raise _not_written(out / _NETWORKS / f"{prefix}{_NETWORK_FILES[0]}", error)
        through = truth.through_each_other(net.nodes, net.segments, net.meta, *of_field)
        arrays = truth.volume(
            net.nodes, net.segments, net.meta, net.layer_grid, *of_field, grid.a_scans
        )
        truth.check(arrays, net.segments)
        first_cell, cells = int(arrays["first_cell"][0]), int(arrays["lumen"].shape[0])
        parted = truth.against_cells(made.scene, arrays["lumen"], first_cell)
        written = truth.flipped(arrays) if left else arrays
        measured = truth.measures(
            net.nodes, net.segments, net.meta, net.layer_grid, written, *of_field
        )
        crossings = truth.crossings(net.nodes, net.segments, net.meta, written)
    except ValueError as error:
        raise DatasetError(
            f"Eye {eye}, field {field.name!r}, preset {device.name!r}, network "
            f"{net.name}: {error}"
        ) from error
    row = _scene_row(
        run,
        made,
        eye,
        field,
        device,
        left,
        written,
        {**measured, **through},
        parted,
        crossings,
    )
    _write(out / _TRUTHS / f"{prefix}.npz", _npz(written))
    del arrays, written
    cover = truth.cells(made.scene, first_cell, cells)
    _write(out / _CELLS / f"{prefix}.npz", _npz(truth.flipped(cover) if left else cover))
    del cover
    _write_whole(out / _SCENE_ROWS / f"{prefix}.json", _json(row))
    return first_cell, cells


def _black_where_visible(
    device: Preset, shot: acquire.Shot, arrays: Mapping[str, np.ndarray]
) -> dict[str, float]:
    """The share of the pixels of ``visible_<slab>`` that are black in the exported
    picture of the slab, for every slab with a picture; NaN where the label of a slab
    marks no pixel.

    Black is the grey that the display of the shot gives to a place without any signal,
    or less: 0, but in a scan whose black lies below 0 V, where such a place stands some
    grey levels above it and no pixel may have the grey 0."""
    display, record = device.display, shot.record
    black = display.black + record["acquisition"]["black_shift"]
    of_nothing = acquire.grey_levels(
        np.zeros(1), black, record["white"], display.gamma, display.levels, display.shoulder
    )
    shares = {}
    for slab, picture in shot.images.items():
        grey = picture[arrays[f"visible_{slab}"]]
        no_more = np.count_nonzero(grey <= of_nothing[0])
        shares[slab] = no_more / len(grey) if len(grey) else math.nan
    return shares


def _write_scan(
    out: Path,
    run: _Run,
    made: _Made,
    eye: int,
    field: _Field,
    device: Preset,
    scan: int,
    left: bool,
    axis: tuple[int, int] | None,
) -> None:
    """Draw one scan of a scene, render it, read what it could show in depth, make its
    labels and write its files: the pictures, the labels, what the scan could show, the
    seconds that it took and, last, its row. ``axis`` is the depth axis of the volumes
    of the scene, on which what the scan could show is laid (``truth.shown``); None in
    a run that writes no truth, which writes no such file.

    What the scan could show is read before its labels are made: it is read from the
    cells that the acquisition had the scene keep for its beam, which the labels never
    read. Where the scene is to keep nothing for beams (:func:`_keeps_nothing`), it
    lets go of all that it keeps for them once that is read, and again once the labels
    are made, so that neither step stands in memory on what another kept. The files are
    written when both are done, in the order above. A scan that the acquisition or the
    labels refuse, or whose record does not say how it read, is a
    :class:`DatasetError` that names it, and none of its files is written."""
    settings = run.settings
    number = _number_of(device)
    scan_id = _scan_id(eye, field.name, number, scan, run.digits)
    started = time.perf_counter()
    scan_seed, drawn = _drawn(run, eye, field, device, scan)
    could = None
    try:
        shot = acquire.acquire(made.scene, scan_seed, drawn, list(run.slabs[device.name]))
        scanned = time.perf_counter()
        nothing_kept = _keeps_nothing(made.scene)
        if axis is None:
            shifts = np.stack([volume["shift_px"] for volume in shot.record["volumes"]])
            voxels_shown = outside_axis = -1
        else:
            could = truth.shown(made.scene, shot, *axis)
            shifts = could["shift_px"]
            voxels_shown = int(could["shown"].sum(dtype=np.int64))
            outside_axis = truth.shown_beyond(made.scene, shot, *axis)
        in_depth = (*truth.displaced(shifts), voxels_shown, outside_axis)
        if nothing_kept:
            made.scene.forget_beams()
        read = time.perf_counter()
        arrays = labels.labels(
            made.scene,
            shot,
            fine=settings["labels"]["fine"],
            policies=dict(run.policies[device.name]),
        )
        if nothing_kept:
            made.scene.forget_beams()
        labelled = time.perf_counter()
    except ValueError as error:
        raise DatasetError(
            f"Eye {eye}, field {field.name!r}, preset {device.name!r}, scan {scan}: {error}"
        ) from error

    for slab, picture in shot.images.items():
        _write(out / "images" / slab / f"{scan_id}.png", _png(_as_written(picture, left)))
    for slab, picture in shot.raw.items():
        _write(out / "raw" / slab / f"{scan_id}.png", _png(_as_written(picture, left)))
    stored = {name: _as_written(array, left) for name, array in arrays.items()}
    on_picture = {name: array for name, array in stored.items() if not name.endswith(_FINE)}
    _write(out / "labels" / f"{scan_id}.npz", _npz(on_picture))
    if settings["labels"]["fine"]:
        on_fine_grid = {name: array for name, array in stored.items() if name.endswith(_FINE)}
        _write(out / "labels_fine" / f"{scan_id}.npz", _npz(on_fine_grid))
    if settings["labels"]["png"]:
        for name, array in on_picture.items():
            if arrays[name].dtype == bool:
                array = array * np.uint8(255)
            elif array.dtype != np.uint8:
                continue
            _write(out / "labels_png" / name / f"{scan_id}.png", _png(array))
    if could is not None:
        _write(
            out / _SHOWN / f"{scan_id}.npz",
            _npz(truth.flipped(could) if left else could),
        )
    seconds = {
        **made.seconds,
        "acquisition": scanned - started,
        "labels": labelled - read,
    }
    if could is not None:
        seconds["shown"] = read - scanned
    seconds["files"] = time.perf_counter() - labelled
    _write(out / _TIMES / f"{scan_id}.json", _json(seconds))
    black = _black_where_visible(device, shot, arrays)
    row = _row(run, made, shot, eye, field, device, scan, scan_seed, left, in_depth, black)
    _write_whole(out / _ROWS / f"{scan_id}.json", _json(row))


def _in_order(scene: Scene, beams: Mapping[int, float]) -> Iterator[int]:
    """The scans of a scene in the order in which a run takes them, by their numbers:
    first those whose beam has the width of the beam of the preset, which share what
    the scene keeps for that beam, and then the others, each of which lays its beam
    again. Before each of the others the scene lets go of what it keeps for beams
    (``Scene.forget_beams``): no scan still to come has a beam of those widths, and
    what was kept for one beam would stand in memory beside the scan of another, which
    at the largest pattern of a data set is a third of a gigabyte for a scene that keeps
    (348 and 354 MB in two that were measured). ``beams`` holds the width of the beam of
    every scan, um. A scan does not depend on what was taken before it, so the order
    changes no file. A scene that keeps nothing for beams (:func:`_keeps_nothing`) is
    taken in the same order, and has nothing to let go."""
    of_preset = scene.preset.beam_fwhm_um
    yield from (scan for scan in sorted(beams) if beams[scan] == of_preset)
    for scan in sorted(beams):
        if beams[scan] != of_preset:
            scene.forget_beams()
            yield scan


def _keeps_nothing(scene: Scene) -> bool:
    """Whether a run has a scene keep nothing for beams from one step of a scan to the
    next, and so from one scan to the next: decided once for a scene, when the first of
    its scans is acquired, and kept with the scene from then on.

    An acquisition has a scene keep the cells of every volume at the A-scans
    (``acquire.cells_at_a_scans``), whose size is that of the scene and not of the scan:
    three 32-bit numbers for every A-scan, volume and depth cell with lumen, and the
    number of each such cell. Where they take more than ``_MOST_KEPT_MB`` megabytes, the
    answer is yes: every scan of the scene then has the scene let go of what it keeps for
    beams once what the scan could show is read, and again once its labels are made
    (:func:`_write_scan`). A scene at or below the bound keeps what the scans of one
    beam share (:func:`_in_order`), and is as fast as that makes it. No file depends on
    the answer: what a scene has let go of is made again where it is asked for. A volume
    that is mostly displaced, as nearly every volume of a preset with a drift is, has the
    scene keep nothing (``acquire.mostly_displaced``); the answer is by what the scene
    would keep for a volume that is not.

    The cells are the depth cells in which the scene holds lumen, so the answer goes
    with where the scene lies, down to its fixation offset, which is drawn with the
    seed of the data set and the number of the preset: one field of one eye can keep
    under one seed and keep nothing under another. The seconds of its later scans in
    focus then differ, and no file does."""
    cells = int(np.count_nonzero(scene.occupied))
    of_a_cell = 3 * np.dtype(np.float32).itemsize * scene.grid.a_scans**2 + 8
    return scene.kept(
        "data set: nothing is kept for beams",
        lambda: scene.preset.volumes * cells * of_a_cell > _MOST_KEPT_MB * 2**20,
    )


def _out_of_memory(eye: int, field: _Field, device: Preset) -> DatasetError:
    """What is said of a scene whose truth, scans or labels need more memory than the
    process may take, by the name of the preset and by its pattern."""
    return DatasetError(
        f"Eye {eye}, field {field.name!r}, preset {device.name!r}: the scene, its truth "
        "in depth, a scan of it or its labels need more memory than this process may "
        f"take. The pattern of the preset has {device.a_scans:,} A-scans a side over "
        f"{device.field_mm:g} mm, and its pictures have {device.export_pixels:,} pixels "
        "a side; a scene, a volume and a picture take memory with the square of those, "
        "and with the vessels of the network. What was written before stays."
    )


def _file_not_written(
    out: Path, eye: int, field: _Field, device: Preset, error: _NotWritten
) -> DatasetError:
    """What is said of a file of a scene or of a scan that could not be written, by
    the name of the file under the directory of the data set."""
    place = Path(str(error.filename))
    with contextlib.suppress(ValueError):
        place = place.relative_to(out)
    if place.parent.name == _NETWORKS:
        prefix = place.name.removesuffix(_NETWORK_FILES[0])
        said = (
            f"the four files of its network, {place.parent.as_posix()}/{prefix}..., "
            "could not all be written"
        )
    else:
        said = f"the file {place.as_posix()} could not be written"
    return DatasetError(
        f"Eye {eye}, field {field.name!r}, preset {device.name!r}: {said} "
        f"({error.strerror}). What was written before stays, and a part of a file may "
        "be there: once the directory takes files again, the same command writes the "
        "scene or the scan that has no row again and goes on from there."
    )


def _fill(job: _Job) -> int:
    """Write the scans of a run that have no row yet, eye by eye and scene by scene,
    and return how many were written. In a run that writes the truth in depth the
    files of a scene are written before its first scan, where the scene has no row
    yet: its network, its truth, the cells of the instrument and its row. A scene that
    has its row and whose scans all have theirs is not built, and an eye whose scenes
    are all done is not grown. Of the scans of a scene those whose beam is that of the
    preset are taken first, and the scene lets go of what it keeps for beams before
    each of the others (:func:`_in_order`); a scene whose cells take more for a beam
    than a bound keeps nothing for beams from one step of a scan to the next
    (:func:`_keeps_nothing`); a scene is let go before the next is built. A scene or a
    scan that runs out of memory is a :class:`DatasetError` that names the preset and
    its pattern, and a file of a scene or of a scan that cannot be written one that
    names the file."""
    run, out, settings = job.run, job.out, job.run.settings
    written = 0
    mirrored = bool(settings["mirror"])
    for eye, field, device, missing in _scans_to_make(out, run, job.eyes):
        left = mirrored and _is_left(run.seed, eye)
        started = time.perf_counter()
        prefix = _scene_prefix(eye, field.name, _number_of(device), run.digits)
        try:
            made = job.source.scene(run.seed, eye, field, device, settings["fixation"])
            axis = None
            if settings["truth"]["written"]:
                built = time.perf_counter()
                axis = _depth_axis_of(out, prefix)
                if axis is None:
                    axis = _write_scene(out, run, made, eye, field, device, left)
                in_depth = {"truth": time.perf_counter() - built}
                made = dataclasses.replace(made, seconds={**made.seconds, **in_depth})
            beams = {
                scan: acquire.beam_um(device, _drawn(run, eye, field, device, scan)[1])
                for scan in missing
            }
            for scan in _in_order(made.scene, beams):
                _write_scan(out, run, made, eye, field, device, scan, left, axis)
        except MemoryError:
            raise _out_of_memory(eye, field, device) from None
        except _NotWritten as error:
            raise _file_not_written(out, eye, field, device, error) from None
        written += len(missing)
        click.echo(
            f"{prefix}: {_counted(len(missing), 'scan')} of {device.name} "
            f"({time.perf_counter() - started:.0f} s)"
        )
        # the scene, with what it keeps, does not stand beside the next one
        del made
    return written


def write_dataset(
    out: Path,
    eyes: Sequence[int],
    presets: Sequence[str] = (_PRESET_BY_DEFAULT,),
    fields: Sequence[str | tuple[float, float]] = (_FIELD_BY_DEFAULT,),
    scans_per_scene: int = 1,
    amount: float = 1.0,
    population: str = "healthy",
    seed: int = 0,
    slabs: Sequence[str] | None = None,
    networks: Path | None = None,
    legacy_networks: bool = False,
    flow: bool = False,
    harness: bool = True,
    fine_labels: bool = False,
    png_labels: bool = False,
    fixation: bool = True,
    mirror: bool = True,
    eye_digits: int | None = None,
    params: dict[str, Any] | None = None,
    finish: bool = True,
) -> None:
    """Write the scans of ``eyes`` to the directory ``out`` as a data set: for every
    eye, every field of view and every preset one scene with its network and its truth
    in depth, and of every scene ``scans_per_scene`` scans with their pictures and
    their labels.

    ``eyes`` are whole numbers from 0 up, as a list or as text with ranges
    (``"0-99,205"``). ``presets`` are names of ``presets.PRESETS`` and ``fields``
    fields of view: ``"fovea"``, ``"disc"``, ``"temporal"`` (for a preset of 3 mm) or a
    centre (x, y) in mm; the side of a field is that of its preset. By default a data
    set is of ``plex_3mm_export`` and of the field about the fovea. ``amount`` and
    ``population`` are those of
    :func:`~vivarium_eye_vessels.octa.randomise.draw`, which draws the settings of
    every scan, and ``seed`` is the seed of the data set, of which every scan has a
    seed of its own. ``slabs`` names the slabs that are rendered, by default all of
    each preset.

    ``networks`` is the directory of the networks of the scenes. Without it the eyes
    are grown and their networks made: the eye of a number is the eye of that seed,
    grown by the growth engine, and the network of every scene is made by the
    capillary model of the package, without a solve of its flow, and with side trees
    unless ``params`` say ``side_trees`` 0 under ``capillaries``; a network
    that is given and was built with side trees is taken as any other, and the data set
    says which of its scenes have such a network. ``legacy_networks``
    reads networks of before the exchange format had a version, for which no label of
    a policy and no harness folder is made, and of which no network, no truth in depth
    and no table of scenes or of crossings is written; ``flow`` says that the networks
    that are given carry a solved flow, which every network of a data set does or none,
    and is refused for a run that grows its eyes. ``harness`` adds the folders in the
    layout of the evaluation harness, ``fine_labels`` the labels on the fine grid and
    ``png_labels`` the labels as pictures. ``fixation`` and ``mirror`` are the fixation
    offset of a scene and the eyes that are written as left eyes, both on by default.
    ``eye_digits`` is the number of digits of an eye in the names of the files, by
    default those of the largest eye of the command that begins a data set, 5 at the
    least. ``params`` holds overrides in sections: ``plexus``, ``geometry``, ``layers``
    and ``capillaries`` for an eye that is grown, ``presets`` (by the name of a preset
    its fields, a record as a dict of its fields), ``randomise`` (numbers of
    ``randomise.PARAMS``) and ``labels`` (records of ``labels.POLICIES`` field by
    field, each with a ``tag`` of its own where a rule is changed, and records under
    names of their own).

    ``out`` does not exist yet, is empty, or holds a data set with the same settings:
    that one is then taken up again, and a scan that has its row is not made a second
    time. Several calls with disjoint eyes may fill one directory at the same time,
    each with ``finish=False``; with ``finish`` the closing step is run at the end
    (:func:`finish_dataset`).

    What is wrong with the arguments is a ``ValueError`` that names the entry, raised
    before an eye is grown, a table of a network read or a file written; a directory
    that cannot take the data set is among it (``UnusableDirectory``). So is a run of
    which the chain would refuse a scan: a preset with a number of ``params`` that the
    acquisition cannot compute with, by the name of the preset, and a scan whose
    settings, as the randomiser draws them, the acquisition does not take, by the name
    of the scan (``acquire.check_scan`` is asked of every scan that is still to be
    made). And so is a run whose ``networks`` do not hold what its scenes need, as far
    as their descriptions say: no network of an eye in a field, one that disagrees
    with ``flow``, one of the exchange format where ``legacy_networks`` is set, or
    the other way round, one whose description holds under the key ``side_trees``
    anything but a mapping that is not empty, and an eye of which one network was built
    with side trees and another without. And a run that is to grow its eyes with
    ``flow``, or whose
    ``params`` name, in a section that is for an eye, what the model of that section
    does not take, or give the capillary beds a value with which no field is built,
    with side trees or without (a margin or a halo below 0; unless they say
    ``side_trees`` 0, ``stems`` 0, a ``tree_piece`` above 0.017 mm, a ``halo`` below
    ``side_tree_farthest`` or below what a crown reads, or a number of such a field with
    which nothing is built), as far as that is known without an eye. And so is a
    preset whose A-scans lie more than 20 um apart, on which no truth in depth is
    drawn, and one whose A-scans lie less than 0.075 um apart, of which the README
    could not say how a thin lumen along the beam is counted, unless
    ``legacy_networks`` is set. A network whose tables cannot be read or that does not
    hold its field, an eye that is not finished, an eye or a field that a model of the
    eye refuses to build, or cannot compute, with the values that it is given, a scene
    whose truth cannot be drawn (a field at the edge of its network, lumens beyond the
    depth axis that a volume may have), a scan whose labels are refused, a scene or a
    scan that runs out of memory, a file of a scene or of a scan that cannot be written
    and a data set that does not fit its data dictionary are a ``DatasetError``; what
    was written before stays, and the same call goes on from there. The same arguments
    give the same files, but for the seconds under ``times/``.
    """
    closing = _switch(finish, "finish")
    job = _prepared(
        out,
        eyes,
        presets=presets,
        fields=fields,
        scans_per_scene=scans_per_scene,
        amount=amount,
        population=population,
        seed=seed,
        slabs=slabs,
        networks=networks,
        legacy_networks=legacy_networks,
        flow=flow,
        harness=harness,
        fine_labels=fine_labels,
        png_labels=png_labels,
        fixation=fixation,
        mirror=mirror,
        eye_digits=eye_digits,
        params=params,
    )
    _fill(job)
    if closing:
        finish_dataset(job.out)


# ----------------------------------------------------------------------------
# the closing step: the tables and the harness folders
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class _Closed:
    """What the closing step knows of a data set: the settings of its run with their
    digest, the rows of its scans in the order of their names, the rows and the
    columns of the table of its eyes, the rows of its scenes in the order of their
    names and the rows of their crossings (both empty for a data set without the truth
    in depth), the slabs of its pictures, and for every harness folder what it holds
    (``harness``) or why it was not written (``not_written``)."""

    settings: dict[str, Any]
    digest: str
    rows: list[dict[str, Any]]
    eyes: list[dict[str, Any]]
    eye_columns: list[Column]
    scenes: list[dict[str, Any]]
    crossings: list[dict[str, Any]]
    slabs: list[str]
    harness: dict[str, dict[str, Any]]
    not_written: dict[str, str]


def _rows(out: Path, digest: str) -> list[dict[str, Any]]:
    """The rows of the scans of a data set that are finished, in the order of their
    names. A row of another run, and a file that is no row of the scan that it is
    named after, are refused."""
    rows = []
    for path in sorted((out / _ROWS).glob("*.json")):
        row = _read_json(path)
        if not isinstance(row, dict) or row.get("id") != path.stem:
            raise DatasetError(
                f"{_ROWS}/{path.name} of the data set in {out} is not the row of the "
                f"scan {path.stem}."
            )
        if row.get("run") != digest:
            raise DatasetError(
                f"{_ROWS}/{path.name} of the data set in {out} is the row of a scan of "
                f"another run: it has the digest {row.get('run')!r}, and {_RUN_FILE} "
                f"has {digest!r}. A data set holds the scans of one run."
            )
        rows.append(row)
    return sorted(rows, key=lambda row: row["id"])


def _scene_rows(
    out: Path, settings: Mapping[str, Any], digest: str
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """The rows of the scenes of a data set that are finished, in the order of their
    names, each without the rows of its crossings, and those rows in the order of the
    scenes. Refused are a row of another run, a file that is no row of the scene that
    it is named after, a row that does not have the columns of the data dictionary,
    crossings that are not those which the row counts, and the row of a scene that a
    run with these settings does not make."""
    columns = [column.name for column in _scene_columns()]
    of_a_crossing = [column.name for column in _columns(_CROSSINGS, {})]
    scenes, crossings = [], []
    for path in sorted((out / _SCENE_ROWS).glob("*.json")):
        place = f"{_SCENE_ROWS}/{path.name} of the data set in {out}"
        row = _read_json(path)
        if not isinstance(row, dict) or row.get("scene") != path.stem:
            raise DatasetError(f"{place} is not the row of the scene {path.stem}.")
        if row.get("run") != digest:
            raise DatasetError(
                f"{place} is the row of a scene of another run: it has the digest "
                f"{row.get('run')!r}, and {_RUN_FILE} has {digest!r}. A data set holds "
                "the scenes of one run."
            )
        listed = row.get(_ROW_CROSSINGS)
        fits = list(row) == [*columns, _ROW_CROSSINGS] and isinstance(listed, list)
        if not fits or any(
            not isinstance(crossing, dict) or list(crossing) != of_a_crossing
            for crossing in listed
        ):
            raise DatasetError(
                f"{place} and the data dictionary do not fit: the row does not have "
                f"the columns of {_SCENES} in their order, with the rows of its "
                f"crossings under `{_ROW_CROSSINGS}`, each with the columns of "
                f"{_CROSSINGS}."
            )
        if len(listed) != row["crossings"]:
            raise DatasetError(
                f"{place} counts {row['crossings']} crossings and holds the rows of "
                f"{len(listed)}."
            )
        of_device = settings["presets"].get(row["preset"])
        named = (
            None
            if of_device is None
            else _scene_prefix(
                row["eye"], row["field"], of_device["number"], settings["eye_digits"]
            )
        )
        if named != path.stem or row["field"] not in settings["fields"]:
            raise DatasetError(
                f"{place} is the row of no scene that a run with the settings of "
                f"{_RUN_FILE} makes."
            )
        scenes.append({name: row[name] for name in columns})
        crossings += listed
    return scenes, crossings


def _slabs_of(settings: Mapping[str, Any]) -> list[str]:
    """The slabs of the pictures of a run, each once, in the order of its presets."""
    of_presets = settings["presets"].values()
    return list(dict.fromkeys(slab for device in of_presets for slab in device["slabs"]))


def _flat(name: str, value: Any) -> dict[str, float]:
    """The numbers that an entry of the description of a network holds, by the names
    of their columns: a number under the name of the entry, a place as its x and its
    y, and what a dict holds under the name of the entry with those of its own."""
    if _is_number(value):
        return {name: float(value)}
    if _is_pair(value):
        return {f"{name}_x": float(value[0]), f"{name}_y": float(value[1])}
    found: dict[str, float] = {}
    if isinstance(value, Mapping):
        for key, item in value.items():
            found.update(_flat(f"{name}_{key}", item))
    return found


def _without_side_trees(described: Mapping[str, Any]) -> dict[str, Any]:
    """What the row of a scan holds of its network, without the entry of the side
    trees: what the network says of its eye."""
    return {name: entry for name, entry in described.items() if name != _SIDE_TREES}


def _with_side_trees(closed: _Closed) -> list[dict[str, Any]]:
    """The rows of one scan of every scene of a data set whose network was built with
    side trees, as its description says, in the order of the scenes."""
    scenes = {(row["eye"], row["field"], row["preset"]): row for row in closed.rows}
    return [row for row in scenes.values() if row[_SIDE_TREES]]


def _eye_rows(rows: Sequence[Mapping[str, Any]]) -> tuple[list[dict[str, Any]], list[Column]]:
    """The rows of ``eyes.parquet``, one for every eye of the scans in the order of the
    eyes, and the columns of that table: those of ``TABLES``, with a column for every
    landmark and for every trait that the networks describe. Scans of one eye whose
    networks do not describe one and the same eye are refused. What a network says of
    its side trees is not of the eye alone, it holds the counts of its field, so that
    entry is not held between the scans of an eye. Whether a network was built with
    side trees is of the eye: the scans of an eye of which some rows say so and others
    do not are refused, since two scenes of one eye show the same vessels."""
    by_eye: dict[int, list[Mapping[str, Any]]] = {}
    for row in rows:
        by_eye.setdefault(int(row["eye"]), []).append(row)
    made = []
    landmarks: dict[str, None] = {}
    traits: dict[str, None] = {}
    for eye in sorted(by_eye):
        of_eye = by_eye[eye]
        described = _without_side_trees(of_eye[0][_ROW_NETWORK])
        other = [
            row["id"] for row in of_eye if _without_side_trees(row[_ROW_NETWORK]) != described
        ]
        if other or len({bool(row["mirrored"]) for row in of_eye}) > 1:
            raise DatasetError(
                f"The scans of eye {eye} do not describe one eye: the network of "
                f"{_listed(other or [of_eye[-1]['id']])} gives it another seed, other "
                f"landmarks or other traits than that of {of_eye[0]['id']!r}, or it is "
                "mirrored in one and not in the other."
            )
        with_them = [row["id"] for row in of_eye if row[_SIDE_TREES]]
        without = [row["id"] for row in of_eye if not row[_SIDE_TREES]]
        if with_them and without:
            raise DatasetError(
                f"The scans of eye {eye} are of networks of both kinds: "
                f"{_listed(with_them)} of a network that was built with side trees, as "
                f"the rows of the scans say (`{_SIDE_TREES}`), and {_listed(without)} of "
                f"one that was built without them. {_ONE_KIND_FOR_AN_EYE}"
            )
        anat = described.get("anat") or {}
        fovea, disc = anat.get("fovea"), anat.get("disc")
        radius = anat.get("disc_radius")
        row_of_eye: dict[str, Any] = {
            "eye": eye,
            "seed": None if described.get("seed") is None else str(described["seed"]),
            "mirrored": bool(of_eye[0]["mirrored"]),
            "fovea_x_mm": float(fovea[0]) if _is_pair(fovea) else None,
            "fovea_y_mm": float(fovea[1]) if _is_pair(fovea) else None,
            "disc_x_mm": float(disc[0]) if _is_pair(disc) else None,
            "disc_y_mm": float(disc[1]) if _is_pair(disc) else None,
            "disc_radius_mm": float(radius) if _is_number(radius) else None,
        }
        for key, value in anat.items():
            if key not in ("fovea", "disc", "disc_radius"):
                found = _flat(f"anat_{key}", value)
                row_of_eye.update(found)
                landmarks.update(dict.fromkeys(found))
        for key, value in (described.get("traits") or {}).items():
            found = _flat(f"trait_{key}", value)
            row_of_eye.update(found)
            traits.update(dict.fromkeys(found))
        scenes = {(row["field"], row["preset"]): row for row in of_eye}
        row_of_eye.update(
            {
                "scenes": len(scenes),
                "scans": len(of_eye),
                "network_nodes": sum(int(row["network_nodes"]) for row in scenes.values()),
                "network_segments": sum(
                    int(row["network_segments"]) for row in scenes.values()
                ),
            }
        )
        made.append(row_of_eye)
    columns = _columns(_EYES, {"anat_<name>": list(landmarks), "trait_<name>": list(traits)})
    return made, columns


def _harness_split(ids_by_eye: Mapping[int, Sequence[str]]) -> dict[str, Any] | None:
    """Which scans of one preset go into a harness folder, so that no eye has pictures
    on both sides of the cut of the harness, which takes the last tenth of the sorted
    names, one at the least, for its threshold and trains on the rest.

    ``ids_by_eye`` holds the names of the scans of every eye. The validation eyes are
    the last tenth of the eyes, rounded, one at the least. Of their scans the first v
    are taken and of those of the other eyes the first t, with v the lesser of their
    number and of a ninth of the number of the others, and t at most 9 v + 9: then a
    tenth of the t + v names is v, and the cut lies between the two groups. Returned
    are the names on either side (``training``, ``validation``), the names that are
    left out, and the eyes on either side that have a picture; None where the other
    eyes have fewer than nine scans.
    """
    eyes = sorted(ids_by_eye)
    kept_back = max(1, (len(eyes) + _HARNESS_SHARE // 2) // _HARNESS_SHARE)
    of_training = sorted(name for eye in eyes[:-kept_back] for name in ids_by_eye[eye])
    of_validation = sorted(name for eye in eyes[-kept_back:] for name in ids_by_eye[eye])
    validation = min(len(of_validation), len(of_training) // (_HARNESS_SHARE - 1))
    if validation < 1:
        return None
    training = min(len(of_training), _HARNESS_SHARE * (validation + 1) - validation - 1)
    taken = {*of_training[:training], *of_validation[:validation]}
    return {
        "training": of_training[:training],
        "validation": of_validation[:validation],
        "left_out": [*of_training[training:], *of_validation[validation:]],
        "training_eyes": [
            eye for eye in eyes[:-kept_back] if taken.intersection(ids_by_eye[eye])
        ],
        "validation_eyes": [
            eye for eye in eyes[-kept_back:] if taken.intersection(ids_by_eye[eye])
        ],
    }


def _calibration(
    of_device: Mapping[str, Any], record: Mapping[str, Any], networks: set[str]
) -> dict[str, Any] | None:
    """The calibration of ``labels.CALIBRATIONS`` that was run for the pictures of a
    preset of a run and for the record of a policy, or None: the one that has the
    digest of the preset, the slab of the record, the size of a pixel to a nanometre
    and the digest of the parameters of the networks of the scans, ``networks``, and
    that gave the cut and the stroke of the record."""
    fields = of_device["fields"]
    pixel_um = 1000.0 * fields["field_mm"] / fields["export_pixels"]
    for entry in labels.CALIBRATIONS:
        of_pixel = entry.get("pixel_um")
        fits = (
            entry.get("preset") == of_device["digest"]
            and entry.get("slab") == record["slab"]
            and _is_number(of_pixel)
            and abs(of_pixel - pixel_um) < _SAME_PIXEL_UM
            and networks == {entry.get("network")}
            and entry.get("cut_um") == record["lumen_um"]
            and list(entry.get("stroke", ())) == list(record["stroke"])
        )
        if fits:
            return dict(entry)
    return None


def _calibration_of(closed: _Closed, name: str, policy: str) -> dict[str, Any] | None:
    """The calibration that was run for the label of a policy in the pictures of one
    preset of a data set, or None."""
    of_device = closed.settings["presets"][name]
    record = closed.settings["labels"]["policies"][policy]
    networks = {row["network_parameters"] for row in closed.rows if row["preset"] == name}
    return _calibration(of_device, record, networks)


def _calibrated(closed: _Closed, name: str, policy: str) -> str:
    """What is said of the cut of the label of a policy in the pictures of a preset:
    that it was calibrated for these pictures, and by which calibration, or that it
    was not."""
    record = closed.settings["labels"]["policies"][policy]
    found = _calibration_of(closed, name, policy)
    if found is None:
        return (
            "not calibrated for these pictures: the cut and the width curve of its "
            "record are start values, which no calibration on pictures of this preset, "
            "of this slab and of networks with these parameters has given."
        )
    eyes = [int(eye) for eye in found.get("eyes", ())]
    return (
        "calibrated for these pictures: the cut and the width curve of its record are "
        f"those of a calibration on pictures of this preset, of the slab "
        f"`{record['slab']}`, of this size of a pixel and of networks with these parameters"
        + (f", read on the eyes {seed_text(eyes)}" if eyes else "")
        + f", with version {found.get('package', 'unknown')} of the package."
    )


def _how_a_label_was_made(closed: _Closed, name: str, policy: str) -> str:
    """How the label of a policy was made, for the description of a harness folder:
    what the data dictionary says of the label, its record with its tag, and for the
    label of the large vessels whether its cut was calibrated for the pictures of the
    preset."""
    settings = closed.settings
    record = settings["labels"]["policies"][policy]
    said = (
        f"{_labels_of(settings, name)[policy]['definition']} The label `{policy}` of "
        f"the data set, with the tag `{record['tag']}`; its record: {json.dumps(record)}."
    )
    if policy != _CALIBRATED_POLICY:
        return said
    return f"{said} The label is {_calibrated(closed, name, policy)}"


def _harness_folders(
    settings: Mapping[str, Any], rows: Sequence[Mapping[str, Any]]
) -> tuple[dict[str, dict[str, Any]], dict[str, str]]:
    """The harness folders of a data set by their names, each with the slab of its
    pictures, the label folders with their policies, the tests that it is for and the
    scans on either side of the cut; and by the names of the folders that are not
    written, why."""
    folders: dict[str, dict[str, Any]] = {}
    not_written: dict[str, str] = {}
    if not settings["labels"]["harness"]:
        return folders, not_written
    for name, of_device in settings["presets"].items():
        ids_by_eye: dict[int, list[str]] = {}
        for row in rows:
            if row["preset"] == name:
                ids_by_eye.setdefault(int(row["eye"]), []).append(row["id"])
        pixels = of_device["fields"]["export_pixels"]
        for known_as, slab, label_folders, tests in _HARNESS:
            folder = f"{name}__{known_as}"
            missing = [
                policy
                for policy in label_folders.values()
                if policy not in of_device["policies"]
            ]
            split = _harness_split(ids_by_eye)
            if slab not in of_device["slabs"]:
                not_written[folder] = f"the slab `{slab}` of its pictures is not rendered"
            elif missing:
                not_written[folder] = (
                    f"the labels of {_joined(missing)} are not made for this preset"
                )
            elif pixels < _HARNESS_LEAST_PX:
                not_written[folder] = (
                    f"its pictures have {pixels} pixels a side, and the harness takes "
                    f"pictures of {_HARNESS_LEAST_PX} pixels a side or more"
                )
            elif split is None:
                not_written[folder] = (
                    "the eyes that are not kept for the threshold of the harness have "
                    f"fewer than {_HARNESS_SHARE - 1} scans of this preset"
                )
            else:
                folders[folder] = {
                    "preset": name,
                    "slab": slab,
                    "known_as": known_as,
                    "labels": dict(label_folders),
                    "tests": list(tests),
                    **split,
                }
    return folders, not_written


def _write_harness(out: Path, closed: _Closed) -> None:
    """Write the harness folders of a data set from the files of its scans, and take
    away the pictures and labels of scans that a folder no longer holds."""
    settings = closed.settings
    known = {row["id"] for row in closed.rows}
    wanted: set[Path] = set()
    by_scan: dict[str, list[tuple[str, dict[str, Any]]]] = {}
    for folder, held in closed.harness.items():
        of_device = settings["presets"][held["preset"]]["fields"]
        meta = {
            "layout": _HARNESS_LAYOUT,
            "name": f"vevocta_{closed.digest[:8]}_{held['preset']}_{held['known_as']}",
            "pixel_size_um": 1000.0 * of_device["field_mm"] / of_device["export_pixels"],
            "device": of_device["device"],
            "slab": held["known_as"],
            "labels": {
                label: _how_a_label_was_made(closed, held["preset"], policy)
                for label, policy in held["labels"].items()
            },
            # a folder is made to be copied by itself: it says what goes with it
            "notice": terms(held["preset"]),
        }
        _put(out / "harness" / folder / "meta.json", _json(meta))
        wanted.add(out / "harness" / folder / "meta.json")
        for scan_id in (*held["training"], *held["validation"]):
            by_scan.setdefault(scan_id, []).append((folder, held))
    for scan_id, of_scan in by_scan.items():
        with np.load(out / "labels" / f"{scan_id}.npz", allow_pickle=False) as arrays:
            for folder, held in of_scan:
                picture = out / "images" / held["slab"] / f"{scan_id}.png"
                copy_of = out / "harness" / folder / "images" / f"{scan_id}.png"
                _put(copy_of, picture.read_bytes())
                wanted.add(copy_of)
                for label, policy in held["labels"].items():
                    marked = out / "harness" / folder / "labels" / label / f"{scan_id}.png"
                    _put(marked, _png(arrays[policy] * np.uint8(255)))
                    wanted.add(marked)
    for folder in closed.harness:
        for path in (out / "harness" / folder).rglob("*.png"):
            if path not in wanted and path.stem in known:
                path.unlink()


# ----------------------------------------------------------------------------
# the closing step: what a data set says of itself
# ----------------------------------------------------------------------------
def _expected_ids(settings: Mapping[str, Any], eye: int) -> list[str]:
    """The names of the scans that a run with these settings makes of an eye."""
    return [
        _scan_id(eye, field, of_device["number"], scan, settings["eye_digits"])
        for field in settings["fields"]
        for of_device in settings["presets"].values()
        for scan in range(settings["scans_per_scene"])
    ]


def _brought_by(name: str, given: Mapping[str, Any]) -> dict[str, Any]:
    """What a preset brings to the randomiser of a run: its own numbers but for those that
    the params of the run give (``given``, their section ``randomise``)."""
    return {place: value for place, value in RANDOMISER[name].items() if place not in given}


def _settings_of(out: Path) -> tuple[dict[str, Any], str]:
    """The settings of the run of a data set that this package can close, with their
    digest. A :class:`DatasetError` names a directory that holds no data set, and a
    data set of another format version or of another version of the package: the
    closing step writes what the package says of its presets, of its labels and of
    what its pictures do not show, which holds for the version that made the
    pictures. A version names the code that ran only where the package runs as it
    was installed, so a data set of other code can record the version of this one: it
    is refused where its ``run.json`` names a preset that this package does not have or
    does not hold of a preset what this code records of one, what the preset brings to the
    randomiser and every form among it, where it does not have the numbers of the randomiser
    that this code draws scans with, and where it does not say whether the run writes the
    truth in depth or whether the eyes that it grew have side trees."""
    recorded = _run_of(out)
    settings, digest = recorded["settings"], recorded["digest"]
    if settings.get("format_version") != FORMAT_VERSION:
        raise DatasetError(
            f"The data set in {out} has the format version "
            f"{settings.get('format_version')!r}; this package reads and closes version "
            f"{FORMAT_VERSION}."
        )
    running = network.package_version().split("+")[0]
    of_run = settings["package"]["version"]
    if of_run != running:
        raise DatasetError(
            f"The data set in {out} was begun with version {of_run} of the package, and "
            f"this is version {running}. What a data set says of its presets, of its "
            "labels and of what its pictures do not show is what the package says of "
            "them, and holds for the version that made the pictures: close and check "
            "the data set with that version."
        )
    given = settings["params"].get("randomise", {})
    for name, of_device in settings["presets"].items():
        if name not in PRESETS:
            raise DatasetError(
                f"{_RUN_FILE} of the data set in {out} names the preset {name!r}, and "
                f"this package has {_joined(list(PRESETS))}. The data set was begun by other "
                "code than this, which records the same version of the package. Close "
                "and check the data set with the code that made its scans."
            )
        lacking = [entry for entry in _OF_A_PRESET if entry not in of_device]
        unknown = [entry for entry in of_device if entry not in _OF_A_PRESET]
        others = []
        if "forms" in of_device:
            of_run = of_device["forms"]
            lacking += [f"forms.{form}" for form in FORMS if form not in of_run]
            unknown += [f"forms.{form}" for form in of_run if form not in FORMS]
        if "randomise" in of_device:
            of_run, brings = of_device["randomise"], _plain(_brought_by(name, given))
            lacking += [f"randomise.{at}" for at in brings if at not in of_run]
            unknown += [f"randomise.{at}" for at in of_run if at not in brings]
            others = [
                f"randomise.{at}"
                for at in brings
                if at in of_run and of_run[at] != brings[at]
            ]
        if lacking or unknown or others:
            other = [f"lacks {_joined(lacking)}"] if lacking else []
            if unknown:
                other.append(f"holds {_joined(unknown)}, which this code does not record")
            if others:
                other.append(f"has another number for {_joined(others)}")
            raise DatasetError(
                f"{_RUN_FILE} of the data set in {out} does not hold of the preset "
                f"{name!r} what this code records of every preset of a run: it "
                f"{' and '.join(other)}. The data set was begun by other code than "
                "this, which records the same version of the package: a version names "
                "the code that ran only where the package runs as it was installed. "
                "Close and check the data set with the code that made its scans."
            )
    drawn_with = settings.get("randomise", {})
    apart = [at for at in randomise.PARAMS if at not in drawn_with]
    apart += [at for at in drawn_with if at not in randomise.PARAMS]
    if apart:
        raise DatasetError(
            f"{_RUN_FILE} of the data set in {out} does not have the numbers of the "
            f"randomiser that this code draws the settings of a scan with: {_joined(apart)} "
            f"{'stands' if len(apart) == 1 else 'stand'} in one of the two alone. The data set "
            "was begun by other code than this, which records the same version of the "
            "package. Close and check the data set with the code that made its scans."
        )
    of_truth = settings.get("truth")
    if not isinstance(of_truth, dict) or not isinstance(of_truth.get("written"), bool):
        raise DatasetError(
            f"{_RUN_FILE} of the data set in {out} does not say whether its run writes "
            "the truth in depth of its scenes (`truth`), as this code records it of "
            "every run. The data set was begun by other code than this, which records "
            "the same version of the package. Close and check the data set with the "
            "code that made its scans."
        )
    of_the_beds = settings["params"].get(_OF_THE_BEDS, {})
    if not settings["networks"]["given"] and _SIDE_TREES not in of_the_beds:
        raise DatasetError(
            f"{_RUN_FILE} of the data set in {out} does not say whether its eyes were "
            f"grown with side trees (`{_SIDE_TREES}` under `{_OF_THE_BEDS}` of `params`), "
            "as this code records it of every run that grows its eyes. The data set was "
            "begun by other code than this, which records the same version of the "
            "package. Close and check the data set with the code that made its scans."
        )
    return settings, digest


def _closed(out: Path) -> _Closed:
    """What the closing step knows of the data set in a directory, read from its
    ``run.json`` and from the rows of its scans and of its scenes. A
    :class:`DatasetError` says why a data set cannot be closed: beside what
    :func:`_settings_of` refuses, it has no scan, a row is of another run or does not
    have the columns of the data dictionary, an eye lacks scans, which a run that was
    stopped leaves behind, or, in a data set with the truth in depth, a scan is of a
    scene that has no row."""
    settings, digest = _settings_of(out)
    rows = _rows(out, digest)
    if not rows:
        raise DatasetError(
            f"The data set in {out} has no finished scan: {_ROWS}/ holds no row. The "
            "command that began it takes it up again."
        )
    columns: dict[str, list[str]] = {}
    by_eye: dict[int, list[str]] = {}
    for row in rows:
        of_device = settings["presets"].get(row.get("preset"))
        if of_device is None:
            raise DatasetError(
                f"{_ROWS}/{row['id']}.json of the data set in {out} names the preset "
                f"{row.get('preset')!r}, which is no preset of its run: "
                f"{list(settings['presets'])}."
            )
        name = row["preset"]
        if name not in columns:
            of_table = _scan_columns(of_device["slabs"])
            columns[name] = [*(column.name for column in of_table), _ROW_NETWORK]
        if list(row) != columns[name]:
            added = [key for key in row if key not in columns[name]]
            lacking = [key for key in columns[name] if key not in row]
            raise DatasetError(
                f"{_ROWS}/{row['id']}.json of the data set in {out} and the data "
                "dictionary do not fit: the row "
                + (
                    f"has the columns {added}, which the dictionary does not describe"
                    if added
                    else (
                        f"lacks the columns {lacking}"
                        if lacking
                        else "has its columns in another order than the dictionary"
                    )
                )
                + "."
            )
        if row["scene"] != _scene_prefix(
            row["eye"], row["field"], of_device["number"], settings["eye_digits"]
        ):
            raise DatasetError(
                f"{_ROWS}/{row['id']}.json of the data set in {out} names the scene "
                f"{row['scene']!r}, which is not the scene of its eye, its field and "
                "its preset."
            )
        by_eye.setdefault(int(row["eye"]), []).append(row["id"])
    scenes: list[dict[str, Any]] = []
    crossings: list[dict[str, Any]] = []
    if settings["truth"]["written"]:
        scenes, crossings = _scene_rows(out, settings, digest)
        for scene in scenes:
            # a scene that has its row and no scan yet is a scene of an eye that lacks scans
            by_eye.setdefault(int(scene["eye"]), [])
    for eye, have in sorted(by_eye.items()):
        want = _expected_ids(settings, eye)
        not_of_the_run = sorted(set(have) - set(want))
        if not_of_the_run:
            raise DatasetError(
                f"{_ROWS}/{not_of_the_run[0]}.json of the data set in {out} is the row "
                f"of no scan that a run with the settings of {_RUN_FILE} makes of eye "
                f"{eye}."
            )
        missing = sorted(set(want) - set(have))
        if missing:
            raise DatasetError(
                f"The data set in {out} is not finished: eye {eye} lacks the scans "
                f"{_listed(missing)}. A run was stopped, or is still at work. The "
                "command that began the data set takes it up again; a scan that has "
                "its row is not made a second time."
            )
    flow = bool(settings["networks"]["flow"])
    other = [row["id"] for row in rows if bool(row["flow_solved"]) != flow]
    if other:
        raise DatasetError(
            f"The scans {_listed(other)} of the data set in {out} are of networks that "
            + ("carry no solved flow" if flow else "carry a solved flow")
            + f", against what {_RUN_FILE} says of the data set."
        )
    if settings["truth"]["written"]:
        with_a_row = {scene["scene"] for scene in scenes}
        without = sorted({row["scene"] for row in rows} - with_a_row)
        if without:
            raise DatasetError(
                f"The data set in {out} is not finished: the scenes {_listed(without)} "
                f"have scans and no row under {_SCENE_ROWS}/. A run was stopped, or a "
                "row was taken away. The command that began the data set draws such a "
                "scene again and writes its files again."
            )
    eyes, eye_columns = _eye_rows(rows)
    harness, not_written = _harness_folders(settings, rows)
    return _Closed(
        settings=settings,
        digest=digest,
        rows=rows,
        eyes=eyes,
        eye_columns=eye_columns,
        scenes=scenes,
        crossings=crossings,
        slabs=_slabs_of(settings),
        harness=harness,
        not_written=not_written,
    )


def _policies_used(settings: Mapping[str, Any]) -> list[str]:
    """The policies whose labels a data set holds: those of one of its presets."""
    of_presets = settings["presets"].values()
    used = {policy for of_device in of_presets for policy in of_device["policies"]}
    return [name for name in settings["labels"]["policies"] if name in used]


def _of_the_package(settings: Mapping[str, Any], policy: str) -> bool:
    """Whether the record of a policy of a run is the record of the package."""
    of_table = labels.POLICIES.get(policy)
    record = settings["labels"]["policies"][policy]
    return of_table is not None and _plain(dataclasses.asdict(of_table)) == record


def _labels_of(settings: Mapping[str, Any], name: str) -> dict[str, dict[str, str]]:
    """What the data dictionary says of every label of a scan of one preset of a run,
    by the names of the labels."""
    of_device = settings["presets"][name]
    policies = settings["labels"]["policies"]
    return _labels_described(
        of_device["slabs"], {policy: policies[policy] for policy in of_device["policies"]}
    )


def _labels_file(closed: _Closed) -> dict[str, Any]:
    """What ``labels.json`` holds: the data dictionary of the labels of a data set."""
    settings = closed.settings
    policies = settings["labels"]["policies"]
    described = _labels_described(
        closed.slabs, {name: policies[name] for name in _policies_used(settings)}
    )
    return {
        "format_version": FORMAT_VERSION,
        "labels": {
            name: {
                "type": entry["dtype"],
                "type_in_the_file": _stored_as(entry),
                "unit": entry["unit"],
                "definition": entry["definition"],
                "slabs": entry["slabs"],
                "on_the_fine_grid": entry["fine"] == "yes",
            }
            for name, entry in described.items()
        },
    }


def _made_with(package: Mapping[str, Any]) -> str:
    """Which package wrote a data set, as far as its version is known to be that of the
    code that ran. The version is named without its local part, which holds a commit
    in a build between two releases."""
    version = package["version"]
    named = "the Python package `vivarium_eye_vessels`"
    if version == network.NO_VERSION:
        return (
            f"Made with {named}, which was run from its source without an installation "
            "and so names no version."
        )
    if package["as_installed"]:
        return f"Made with {named}, version `{version}`."
    return (
        f"Made with {named}. Its installation records version `{version}`, but the "
        "package was installed in place or run from another copy of its source, so the "
        "code that wrote this data set may be newer than that version."
    )


def _field_as_asked(name: str) -> str:
    """The name of a field as a command takes it: a field that was given by its centre
    as the x and the y of that centre in mm."""
    centre = re.fullmatch(r"c([+-]\d+)_([+-]\d+)", name)
    if centre is None:
        return name
    return ",".join(repr(int(part) / 1000.0) for part in centre.groups())


def _command(settings: Mapping[str, Any], eyes: Sequence[int]) -> str:
    """The command that makes the scans of a data set again, with ``OUTPUT_DIRECTORY``,
    ``NETWORKS_DIRECTORY`` and ``PARAMS_FILE`` in the place of the paths of a
    machine."""
    of_presets, networks, of_labels = (
        settings["presets"],
        settings["networks"],
        settings["labels"],
    )
    words = [
        "octa_dataset OUTPUT_DIRECTORY",
        f"--eyes {seed_text(eyes)}",
        f"--presets {','.join(of_presets)}",
        f"--fields {','.join(_field_as_asked(name) for name in settings['fields'])}",
    ]
    if settings["scans_per_scene"] != 1:
        words.append(f"--scans-per-scene {settings['scans_per_scene']}")
    if settings["amount"] != 1.0:
        words.append(f"--amount {settings['amount']!r}")
    if settings["population"] != "healthy":
        words.append(f"--population {settings['population']}")
    if int(settings["seed"]) != 0:
        words.append(f"--seed {settings['seed']}")
    every_slab = all(
        of_device["slabs"] == list(of_device["fields"]["slabs"])
        for of_device in of_presets.values()
    )
    if not every_slab:
        words.append(f"--slabs {','.join(next(iter(of_presets.values()))['slabs'])}")
    switches = (
        (networks["given"], "--networks NETWORKS_DIRECTORY"),
        (networks["legacy"], "--legacy-networks"),
        (networks["flow"], "--flow"),
        (of_labels["fine"], "--fine-labels"),
        (of_labels["png"], "--png-labels"),
        (not of_labels["harness"] and not networks["legacy"], "--no-harness"),
        (not settings["fixation"], "--no-fixation"),
        (not settings["mirror"], "--no-mirror"),
    )
    words += [word for chosen, word in switches if chosen]
    if settings["eye_digits"] != max(_LEAST_EYE_DIGITS, len(str(max(eyes)))):
        words.append(f"--eye-digits {settings['eye_digits']}")
    if _given_values(settings["params"]):
        words.append("--params PARAMS_FILE")
    return " ".join(words)


_CITATION = re.compile(r"\(([^()]*doi:[^()]*)\)")


def _cited(entries: Mapping[str, str]) -> dict[str, dict[str, Any]]:
    """The real data that entries of evidence name, by the names of ``_REAL_SETS`` and
    of the raw volume: for each its citation, as it stands in brackets after the name,
    and the places of the entries that name it. A citation after other words is found
    under those words."""
    found: dict[str, dict[str, Any]] = {}
    for place, entry in entries.items():
        for cited in _CITATION.finditer(entry):
            before = entry[: cited.start()].rstrip()
            known = (*_REAL_SETS, _RAW_VOLUME)
            name = next((name for name in known if before.endswith(name)), None)
            if name is None:
                name = " ".join(before.split()[-4:])
            of_set = found.setdefault(name, {"citation": cited.group(1), "places": []})
            if place not in of_set["places"]:
                of_set["places"].append(place)
    return found


def _evidence_of(closed: _Closed) -> dict[str, str]:
    """Every entry of evidence that holds for a number of a data set, by its place: the
    numbers of its presets and of the randomiser that the params of its run did not
    replace, and the numbers of the policies whose records are those of the package.

    Where a preset has an entry of its own for a number of the randomiser
    (``presets.RANDOMISER_EVIDENCE``), that entry holds for its scans, under the place
    ``<preset>.randomise.<number>``, and the entry of the randomiser for the scans of
    the presets that have none."""
    settings = closed.settings
    entries: dict[str, str] = {}
    for name, of_device in settings["presets"].items():
        for place, entry in PRESET_EVIDENCE[name].items():
            if place not in of_device["replaced"]:
                entries[f"{name}.{place}"] = entry
    replaced = settings["params"].get("randomise", {})
    for place, entry in randomise.EVIDENCE.items():
        if place in replaced:
            continue
        of_their_own = {
            name: RANDOMISER_EVIDENCE[name][place]
            for name in settings["presets"]
            if place in RANDOMISER_EVIDENCE[name]
        }
        if len(of_their_own) < len(settings["presets"]):
            entries[f"randomise.{place}"] = entry
        for name, own in of_their_own.items():
            entries[f"{name}.randomise.{place}"] = own
    for policy in _policies_used(settings):
        if _of_the_package(settings, policy):
            for place, entry in labels.POLICY_EVIDENCE.get(policy, {}).items():
                entries[f"{policy}.{place}"] = entry
    return entries


def _under_the_notice(closed: _Closed) -> dict[str, int]:
    """The presets of a data set that carry the notice of the package
    (``presets.terms``) and rendered a scan of it, each with the number of its scans."""
    scans = {
        name: sum(row["preset"] == name for row in closed.rows)
        for name in closed.settings["presets"]
    }
    return {name: count for name, count in scans.items() if count and terms(name)}


def _scenes_under_the_notice(closed: _Closed) -> dict[str, int]:
    """The presets of a data set that carry the notice of the package and rendered a
    scan of it, each with the number of its scenes."""
    return {
        name: len({row["scene"] for row in closed.rows if row["preset"] == name})
        for name in _under_the_notice(closed)
    }


def _volumes_file() -> dict[str, Any]:
    """What ``volumes.json`` holds: the data dictionary of the volume files, the
    entries of ``truth.VOLUMES`` by the folder of a file and the name of an array,
    with the codes of an array as a list of pairs."""
    return {
        "format_version": FORMAT_VERSION,
        "volumes": {
            folder: {
                name: {
                    "type": entry["dtype"],
                    "axes": list(entry["axes"]),
                    "shape": list(entry["shape"]),
                    "unit": entry["unit"],
                    "codes": [[code, meaning] for code, meaning in entry["codes"]],
                    "no_vessel": entry["none"],
                    "several_pieces": entry["several"],
                    "definition": entry["definition"],
                }
                for name, entry in arrays.items()
            }
            for folder, arrays in truth.VOLUMES.items()
        },
    }


def _not_claimed(settings: Mapping[str, Any]) -> list[tuple[str, list[str]]]:
    """What the presets of a run must not be taken to claim: every line of
    ``presets.NOT_CLAIMED`` that holds for one of them, with the presets of the run for which
    it does. A line that is of the bounds of the two single slabs of a preset
    (``presets.NOT_CLAIMED_OF_ITS_CUT``) does not hold for one to which the params of the run
    gave another bound of either: the section of the README on the slabs says where that one
    cuts them and what lies between."""
    cut_otherwise = {
        name
        for name, of_device in settings["presets"].items()
        for slab in ("superficial", "deep")
        for bound in ("top", "bottom")
        if tuple(of_device["fields"]["slabs"][slab][bound])
        != tuple(getattr(PRESETS[name].slabs[slab], bound))
    }
    lines = []
    for line, names in NOT_CLAIMED:
        does_not_hold = cut_otherwise if line in NOT_CLAIMED_OF_ITS_CUT else ()
        holds_for = [
            name
            for name in settings["presets"]
            if name in names and name not in does_not_hold
        ]
        if holds_for:
            lines.append((line, holds_for))
    return lines


def _dataset_file(closed: _Closed) -> dict[str, Any]:
    """What ``dataset.json`` holds: what the scans of a data set share, for a program
    to read."""
    settings, rows = closed.settings, closed.rows
    under_the_notice = list(_under_the_notice(closed))
    eyes = [int(row["eye"]) for row in closed.eyes]
    scenes = {(row["eye"], row["field"], row["preset"]): row for row in rows}
    of_presets = {}
    for name, of_device in settings["presets"].items():
        of_rows = [row for row in rows if row["preset"] == name]
        fields = of_device["fields"]
        of_presets[name] = {
            "number": of_device["number"],
            "device": fields["device"],
            "digest": of_device["digest"],
            "field_mm": fields["field_mm"],
            "pixels": fields["export_pixels"],
            "pixel_um": 1000.0 * fields["field_mm"] / fields["export_pixels"],
            "slabs": of_device["slabs"],
            "labels_of_policies": of_device["policies"],
            "forms": of_device["forms"],
            "fields": fields,
            "replaced_by_the_params": of_device["replaced"],
            "evidence": dict(PRESET_EVIDENCE[name]),
            "randomise": {
                "parameters": of_device["randomise"],
                "evidence": dict(RANDOMISER_EVIDENCE[name]),
            },
            "rests_on_all_scans_of_rose_1": [
                place
                for place in rests_on_all_scans(name)
                if place not in of_device["replaced"]
            ],
            "does_not_claim": [
                line for line, names in _not_claimed(settings) if name in names
            ],
            "eyes": len({row["eye"] for row in of_rows}),
            "scenes": len({(row["eye"], row["field"]) for row in of_rows}),
            "scans": len(of_rows),
        }
    of_policies = {}
    for policy in _policies_used(settings):
        of_package = _of_the_package(settings, policy)
        of_policies[policy] = {
            "record": settings["labels"]["policies"][policy],
            "record_of_the_package": of_package,
            "evidence": dict(labels.POLICY_EVIDENCE.get(policy, {})) if of_package else None,
        }
        if policy == _CALIBRATED_POLICY:
            of_policies[policy]["calibration"] = {
                name: _calibration_of(closed, name, policy)
                for name, of_device in settings["presets"].items()
                if policy in of_device["policies"]
            }
    drawn = [
        row[_ROW_NETWORK]["drawn"] for row in scenes.values() if "drawn" in row[_ROW_NETWORK]
    ]
    return {
        "format_version": FORMAT_VERSION,
        "package": {
            "name": "vivarium_eye_vessels",
            **settings["package"],
            "note": _made_with(settings["package"]),
        },
        "command": _command(settings, eyes),
        "run": closed.digest,
        "seed": str(settings["seed"]),
        "streams": dict(DATASET_STREAMS),
        "counts": {
            "eyes": len(eyes),
            "eyes_written_as_left_eyes": sum(bool(row["mirrored"]) for row in closed.eyes),
            "scenes": len(scenes),
            "scans": len(rows),
            "network_nodes": sum(int(row["network_nodes"]) for row in scenes.values()),
            "network_segments": sum(int(row["network_segments"]) for row in scenes.values()),
        },
        "fields": settings["fields"],
        "scans_per_scene": settings["scans_per_scene"],
        "amount": settings["amount"],
        "population": settings["population"],
        "fixation": {
            "drawn": settings["fixation"],
            "sd_mm": FIXATION_SD_MM,
            "most_mm": _FIXATION_MOST_MM,
        },
        "mirror": settings["mirror"],
        "networks": {
            **settings["networks"],
            "drawn": [
                entry for number, entry in enumerate(drawn) if entry not in drawn[:number]
            ],
            "scenes_with_side_trees": len(_with_side_trees(closed)),
        },
        "presets": of_presets,
        "noncommercial_presets": under_the_notice,
        "noncommercial_scenes": _scenes_under_the_notice(closed),
        "notice": NOTICE if under_the_notice else None,
        "randomise": {
            "parameters": settings["randomise"],
            "replaced_by_the_params": sorted(settings["params"].get("randomise", {})),
            "evidence": dict(randomise.EVIDENCE),
        },
        "labels": {
            "fine": settings["labels"]["fine"],
            "png": settings["labels"]["png"],
            "policies": of_policies,
        },
        "harness": {
            folder: {
                "preset": held["preset"],
                "slab": held["known_as"],
                "pictures_of_the_slab": held["slab"],
                "labels": held["labels"],
                "tests": held["tests"],
                "training_eyes": held["training_eyes"],
                "validation_eyes": held["validation_eyes"],
                "training_scans": len(held["training"]),
                "validation_scans": len(held["validation"]),
                "left_out": held["left_out"],
            }
            for folder, held in closed.harness.items()
        },
        "harness_folders_not_written": dict(closed.not_written),
        "params": settings["params"],
        "settings_not_rendered": settings["settings_not_rendered"],
        "known_misses": list(KNOWN_MISSES),
        "real_data": {
            name: {**of_set, "terms": _TERMS.get(name)}
            for name, of_set in _cited(_evidence_of(closed)).items()
        },
        "restricted_data": _NO_REAL_PICTURE,
    }


def _cell(text: Any) -> str:
    """Text as the cell of a table of a document."""
    return " ".join(str(text).split()).replace("|", "\\|")


def _shown(value: Any) -> str:
    """A number of a record as a document shows it; a number without a bound, which a
    JSON file holds by its name, as that name."""
    return f"{value:g}" if _is_number(value) else str(value)


def _over_the_scenes(closed: _Closed, *columns: str) -> tuple[str, list[int]]:
    """Counts of a scene (``_COUNTS_OF_SCENE``) summed over the scenes of a data set, in
    the order of ``columns``, with those scenes in words: "the one scene" or "the 12
    scenes". What a row counts of its scene is the same in every scan of the scene, so
    a scene is counted once."""
    scenes = {(row["eye"], row["field"], row["preset"]): row for row in closed.rows}
    sums = [sum(int(row[column]) for row in scenes.values()) for column in columns]
    return ("the one scene" if len(scenes) == 1 else f"the {len(scenes):,} scenes"), sums


def _scenes_with_side_trees(closed: _Closed) -> tuple[int, int]:
    """How many scenes of a data set have a network that was built with side trees, as
    its description says, and how many scenes the data set has."""
    scenes = {(row["eye"], row["field"], row["preset"]) for row in closed.rows}
    return len(_with_side_trees(closed)), len(scenes)


def _networks_with_side_trees(closed: _Closed, first: bool = False) -> str:
    """The networks of a data set that were built with side trees, as a sentence names
    them: the network of the one scene, the networks of all its scenes, or those of so
    many of them. ``first`` gives the words as they begin a sentence."""
    with_them, scenes = _scenes_with_side_trees(closed)
    if scenes == 1:
        named = "the network of the one scene of this data set"
    elif with_them == scenes:
        named = f"the networks of all {scenes:,} scenes of this data set"
    elif with_them == 1:
        named = f"the network of 1 of the {scenes:,} scenes of this data set"
    else:
        named = f"the networks of {with_them:,} of the {scenes:,} scenes of this data set"
    return named[0].upper() + named[1:] if first else named


def _built_with_side_trees(closed: _Closed) -> str:
    """The sentence of a README that says which networks were built with side trees, as
    far as their descriptions say, without its full stop."""
    one = _scenes_with_side_trees(closed)[0] == 1
    return (
        f"{_networks_with_side_trees(closed, first=True)} {'was' if one else 'were'} "
        "built with side trees, as "
        + ("its description says" if one else "their descriptions say")
    )


def _of_side_trees(closed: _Closed) -> str:
    """What a README says, with what it says of its networks, where a network was built
    with side trees: how many of the scenes have such a network, what side trees are, that
    the command grows an eye so unless the params of a run say otherwise, by what alone a
    network that was given is known as one, and where the data set says it of a scan and
    of a network. Nothing for a data set without such a network."""
    if not _scenes_with_side_trees(closed)[0]:
        return ""
    said = f" {_built_with_side_trees(closed)}: {_SIDE_TREES_ARE}."
    if closed.settings["networks"]["given"]:
        said += (
            f" That is known by the key `{_SIDE_TREES}` of a description alone, which the "
            "capillary model of the package writes: a network of another maker with side "
            "trees and without that key is not counted here."
        )
    else:
        said += (
            f" The command grows an eye so unless the params of a run say `{_SIDE_TREES}` "
            f"0 under `{_OF_THE_BEDS}`, and gives it the layers that belong to side trees "
            "(`SIDE_TREE_LAYERS` of the module `vivarium_eye_vessels.retina.layers`)."
        )
    return said + (
        f" `{_SIDE_TREES}` of `{_SCANS}` says it of every scan; the entry of that name in "
        "the description of a network, which the row of a scan in `scans/` holds under "
        "`network`, says how its trees were grown and what became of them in its field."
    )


def _known_of_side_trees(closed: _Closed) -> list[str]:
    """What a README says of what is known of networks with side trees, in two paragraphs.
    First, where a preset with which such pictures were read scanned an eye with side
    trees: how the numbers of both were chosen on published pictures, or those of the camera
    fitted on real scans, what readers made of the pictures and what still differs
    (``_BESIDE_PUBLISHED_PICTURES``, ``_BESIDE_EXPORTS``); where only others did, that it is
    not known of them. Then where the documents of the package say how such a
    field is built, what its numbers rest on and what is not known of it. The numbers of
    which the documents speak are the model's own, so the paragraph says whose numbers the
    run used: of a run that grew its eyes, which numbers of the side trees, of the lines and
    of the crowns the params of the run give, by their names and where they give one, and of
    networks that were given, that it is for the description of a network to say
    with which numbers it was built. Nothing for a data set without such a network."""
    of_scenes = _with_side_trees(closed)
    if not of_scenes:
        return []
    lines = []
    known = (
        f"{_IN_THE_REPOSITORY.capitalize()}, {_SIDE_TREES_KNOWN} says how a field with side "
        "trees is built, what its numbers rest on and what is not known of it. With the "
        "numbers of the model most lines of its intermediate bed are thinner than those of "
        "the superficial bed: that was chosen for the pictures and measured in no retina. A "
        "lumen that is thinner than the distance of the sample lines of the truth in depth "
        "can pass between them (`pieces_without_a_line` of `scenes.parquet` counts the "
        "pieces that no line meets)."
    )
    looked_at = {
        _READ_UNDER: (_BESIDE_PUBLISHED_PICTURES, f"{_PICTURES_READ} has the pictures and"),
        _FITTED_UNDER: (_BESIDE_EXPORTS, f"{_EXPORTS_READ} has"),
    }
    scanned = {row["preset"] for row in of_scenes}
    for name, (said, read) in looked_at.items():
        if name in scanned:
            text = f"{said} ({_IN_THE_REPOSITORY}, {read} the numbers)."
            replaced = [
                *closed.settings["presets"][name]["replaced"],
                *(
                    place
                    for place in closed.settings["params"].get("randomise", {})
                    if place in RANDOMISER[name]
                ),
            ]
            if replaced:
                text += (
                    f" All of that is of `{name}` as the package holds it, and the params of this "
                    f"run replaced {_joined(replaced)}."
                )
            lines += [*_wrapped(text), ""]
    if "plex_3mm" in scanned:
        known += (
            " How pictures of such networks under `plex_3mm` stand beside the real scans of a "
            "public set is in `docs/validation.md`, section 7.10."
        )
    if not scanned & set(looked_at):
        known += (
            " What readers made of pictures of such networks was looked at under other presets, "
            f"`{_READ_UNDER}` ({_PICTURES_READ.rstrip(',')}) and `{_FITTED_UNDER}` "
            f"({_EXPORTS_READ.rstrip(',')})."
        )
    if closed.settings["networks"]["given"]:
        known += (
            " With which numbers a network that was given was built is for its "
            "description to say, under `parameters`."
        )
    else:
        of_the_run = sorted(
            name
            for name in _given_values(closed.settings["params"]).get(_OF_THE_BEDS, {})
            if name.startswith(_NUMBERS_OF_SIDE_TREES)
        )
        if of_the_run:
            known += (
                f" The params of the run give {_joined(of_the_run)} of those numbers: what "
                "the documents say of them is of the model's own values."
            )
    return [*lines, *_wrapped(known), ""]


def _not_measured_with_side_trees(closed: _Closed) -> str:
    """What a README adds where it gives a measurement on networks of the capillary
    model for a data set of which a network was built with side trees: that those networks
    had none, and what the same measure gave on networks with them. Nothing for a data set
    without such a network."""
    with_them, _ = _scenes_with_side_trees(closed)
    if not with_them:
        return ""
    return (
        f" Those networks had no side trees; {_networks_with_side_trees(closed)} "
        f"{'has' if with_them == 1 else 'have'} them. {_DENSITY_WITH_SIDE_TREES}."
    )


def _side_trees_and_the_large_vessels(settings: Mapping[str, Any]) -> str:
    """The clause of a README on the side trees and the label of the large vessels:
    that with the model's own numbers the widest pieces of side trees can reach the
    lumen from which that policy takes a vessel, with the name of the policy and that
    lumen from its record. The clause says whose numbers it is of, since the params of
    a run can give the side trees narrower pieces, none of which comes that wide. It
    stands where the data set has the label and the record of the run is that of the
    package (``labels.POLICIES``), which takes arteries and veins piece by piece from a
    least lumen; of a record that the params of a run changed nothing of the kind is
    said."""
    policy = _CALIBRATED_POLICY
    if policy not in _policies_used(settings) or not _of_the_package(settings, policy):
        return ""
    return (
        f": also in `{policy}`, which takes a vessel from {labels.POLICIES[policy].lumen_um:g} "
        "um on and which the widest side trees reach with the model's own numbers"
    )


def _side_trees_in_the_labels(closed: _Closed) -> list[str]:
    """The paragraph of a README on what a piece of a side tree is in the labels and in
    the truth in depth: an arteriole or a venule of the superficial bed, with the kind
    of its tree, so that it is in the labels of arteries and veins and in the policies
    that take them, the label of the large vessels among them where a piece is as wide
    as the least lumen of that policy; that a piece of a crown is a venule of the deep bed
    in the same way; and, from the rows of the scenes, how long the
    arteries, the veins and the capillaries of the scenes with side trees are, each
    kind drawn by itself, with the same share for the scenes without side trees where a
    data set holds both. Of networks of before the exchange format, whose pieces keep
    their kinds and lose their strands, it says what the kinds give. No
    rule of a label was set on such a network. Nothing for a data set without one."""
    with_them, _ = _scenes_with_side_trees(closed)
    if not with_them:
        return []
    names = {row["scene"] for row in _with_side_trees(closed)}
    kinds = list(interchange.KIND_NAMES.values())

    def lengths(of_scenes: Sequence[Mapping[str, Any]]) -> list[float]:
        return [
            sum(float(scene[f"length_mm_{kind}"]) for scene in of_scenes) for kind in kinds
        ]

    def share(of_kinds: Sequence[float]) -> float:
        return 100.0 * (of_kinds[0] + of_kinds[1]) / sum(of_kinds)

    counted = ""
    with_rows = [scene for scene in closed.scenes if scene["scene"] in names]
    if with_rows and sum(lengths(with_rows)) > 0.0:
        artery, vein, capillary = lengths(with_rows)
        over = (
            "the field of the one scene with side trees"
            if with_them == 1
            else f"the fields of the {with_them:,} scenes with side trees"
        )
        counted = (
            f" Over {over}, each kind drawn by itself, the arteries are {artery:,.1f} mm "
            f"long, the veins {vein:,.1f} mm and the capillaries {capillary:,.1f} mm: "
            f"{share([artery, vein, capillary]):.1f} % of the length is of arteries and "
            "veins, side trees and every other arteriole and venule among them "
            f"(`length_mm_<kind>` of `{_SCENES}`)."
        )
        without = [scene for scene in closed.scenes if scene["scene"] not in names]
        if without and sum(lengths(without)) > 0.0:
            counted += (
                f" Over the {'field' if len(without) == 1 else 'fields'} of the "
                f"{_counted(len(without), 'scene')} whose "
                + ("network has" if len(without) == 1 else "networks have")
                + f" no side trees that share is {share(lengths(without)):.1f} %."
            )
    if closed.settings["networks"]["legacy"]:
        of_a_piece = (
            "A piece of a side tree is an arteriole or a venule of the superficial bed "
            "with the `kind` of its tree. So it is in `lumen_artery` or in `lumen_vein`, in "
            "`calibre`, and on the centre lines as an artery or a vein. A piece of a crown "
            "is a venule of the deep bed, and is in the same labels as a vein."
        )
    else:
        of_a_piece = (
            "A piece of a side tree is an arteriole or a venule of the superficial bed "
            f"(`bed` {interchange.SUPERFICIAL}) with the `kind` of its tree, in the truth in "
            "depth as in the labels; it has a `strand` and no `tree_segment`, since it is no "
            "drawn vessel. So it is in `lumen_artery` or in `lumen_vein`, in `calibre`, on "
            "the centre lines as an artery or a vein, and in every policy that takes "
            "arteries and veins of its lumen"
            f"{_side_trees_and_the_large_vessels(closed.settings)}. A piece of a crown is a "
            f"venule of the deep bed (`bed` {interchange.DEEP}), and is in the same labels as "
            "a vein."
        )
    return [
        *_wrapped(
            f"{of_a_piece} Only the vessels that are laid between the side trees and about "
            "the crowns are capillaries of these beds, so a label calls small vessels artery "
            f"or vein that a network without side trees does not have.{counted} No rule of a "
            "label was "
            "set on a network with side trees."
        ),
        "",
    ]


def _pictures_of(closed: _Closed) -> dict[str, tuple[str, str]]:
    """The kinds of picture file that a data set has, of those of ``PICTURES``."""
    settings = closed.settings
    removes = any(
        of_device["fields"]["slabs"][slab]["removal"]
        for of_device in settings["presets"].values()
        for slab in of_device["slabs"]
    )
    has = {
        "raw/": removes,
        "labels_png/": settings["labels"]["png"],
        "harness/": bool(closed.harness),
    }
    return {
        place: described
        for place, described in PICTURES.items()
        if all(wanted for folder, wanted in has.items() if place.startswith(folder))
    }


def _other_files_of(closed: _Closed) -> dict[str, str]:
    """The files of a data set that are neither tables nor pictures."""
    settings = closed.settings
    return other_files(
        fine_labels=settings["labels"]["fine"],
        truth=settings["truth"]["written"],
        harness=bool(closed.harness),
    )


def _tables_of(closed: _Closed) -> dict[str, tuple[str, tuple[Column, ...]]]:
    """The tables that a data set has, of those of ``TABLES``: those of the scenes and
    of the crossings only with the truth in depth."""
    with_truth = closed.settings["truth"]["written"]
    return {
        place: of_table
        for place, of_table in TABLES.items()
        if with_truth or place not in _OF_THE_TRUTH
    }


def _of_the_volumes(closed: _Closed) -> list[str]:
    """The section of a data dictionary on the volume files, from ``truth.VOLUMES``: a
    table of the arrays of each of the three files. A data set without the truth in
    depth has no such section."""
    if not closed.settings["truth"]["written"]:
        return []
    places = {_TRUTHS: "<prefix>", _CELLS: "<prefix>", _SHOWN: "<id>"}
    lines = [
        "## Volumes",
        "",
        *_wrapped(
            f"`{_TRUTHS}/<prefix>.npz` holds the truth in depth of a scene, "
            f"`{_CELLS}/<prefix>.npz` what the depth cells of the instrument hold over "
            f"its field, and `{_SHOWN}/<id>.npz` what one scan could show; the last two "
            "are of the instrument and are not the truth. A volume has the axes "
            "(depth, row, column): row 0 is the superior edge of the field and column 0 "
            "the edge of the smallest x, and for an eye that is written as a left eye "
            "(`mirrored`) every array is flipped along its columns, as its pictures "
            f"are. Index k along depth is the depth cell `first_cell` + k, {_DEPTH_UM:g} "
            f"um deep. Fine pixel (R, C) of `cover` belongs to the A-scan (R // "
            f"{FINE_PER_A_SCAN}, C // {FINE_PER_A_SCAN}): an A-scan has {_FINE_PIXELS} "
            f"fine pixels. In a shape `cells` and `a_scans` are the columns of `{_SCENES}` "
            "under these names, and `volumes` is the number of volumes that the device "
            "of the preset scans. `<slab>` stands for the name of a slab of the "
            "preset, `<prefix>` for the name of a scene and `<id>` for that of a scan. "
            f"`{_VOLUMES_FILE}` holds these tables for a program to read."
        ),
        "",
    ]
    for folder, arrays in truth.VOLUMES.items():
        lines += [
            f"### `{folder}/{places[folder]}.npz`",
            "",
            "| Array | Type | Axes | Shape | Unit, codes | No vessel | Definition |",
            "|---|---|---|---|---|---|---|",
        ]
        for name, entry in arrays.items():
            codes = "; ".join(f"{code} {meaning}" for code, meaning in entry["codes"])
            unit = ": ".join(part for part in (entry["unit"], codes) if part)
            several = entry["several"]
            if entry["none"] is not None:
                none = f"{entry['none']}"
            else:
                none = _EVERY_VOXEL if several else ""
            definition = entry["definition"] + (
                f" Where several pieces claim a voxel: {several}." if several else ""
            )
            lines.append(
                f"| `{name}` | {entry['dtype']} | {', '.join(entry['axes'])} | "
                f"{' x '.join(str(side) for side in entry['shape'])} | {_cell(unit)} | "
                f"{none} | {_cell(definition)} |"
            )
        lines.append("")
    return lines


def _of_the_networks(closed: _Closed) -> list[str]:
    """The section of a data dictionary on the files of the network of a scene, from
    ``NETWORK_TABLES``: a table of the columns of the nodes and of the segments, and
    the keys of the description in one paragraph. A data set without the truth in
    depth holds no network and has no such section."""
    if not closed.settings["truth"]["written"]:
        return []
    lines = [
        "## Networks",
        "",
        *_wrapped(
            f"The four files `{_NETWORKS}/<prefix>...` are the network of a scene in the "
            "exchange format of the package: the vessels of its field and of a margin "
            "about it as straight pieces between nodes. They stand in the frame of the "
            "eye and are never flipped, also for an eye that is written as a left eye. "
            "Lengths are mm. A number that is not solved is NaN in a table, not empty."
        ),
        "",
    ]
    for place, (row, columns) in NETWORK_TABLES.items():
        lines += [f"### `{place}`", ""]
        if place == _DESCRIPTION_FILE:
            keys = "; ".join(f"`{column.name}`, {column.meaning}" for column in columns)
            lines += [*_wrapped(f"{row} {keys}."), ""]
            continue
        lines += [
            *_wrapped(row),
            "",
            "| Column | Type | Unit | Meaning |",
            "|---|---|---|---|",
        ]
        lines += [
            f"| `{column.name}` | {column.kind} | {column.unit} | {_cell(column.meaning)} |"
            for column in columns
        ]
        lines.append("")
    return lines


def _dictionary(closed: _Closed) -> str:
    """The text of ``DATA_DICTIONARY.md`` for a data set."""
    settings = closed.settings
    lines = [
        "# Data dictionary",
        "",
        *_wrapped(
            f"Simulated OCTA pictures with labels, format version {FORMAT_VERSION} of the "
            "data set. Lengths are mm in the tables, and um where the name of a column "
            "or the unit of a label says so. What a network says of its eye, in the "
            "columns `anat_<name>` and `trait_<name>` of `eyes.parquet`, is in the "
            "units of the model that made the network, as those two columns say "
            "below. Places are in the frame of the eye: the "
            "fovea is the origin, the optic disc lies at positive x and positive y is "
            "superior. A number that is not defined for a row is empty there. "
            "`README.md` says how the data were made and what they are not."
        ),
        "",
    ]
    by_a_name = [
        column.name
        for column in closed.eye_columns
        if column.name.startswith(("anat_", "trait_"))
    ]
    in_place = {
        _SCANS: f" `<slab>` stands for the name of a slab: {_joined(closed.slabs)}.",
        _EYES: " `<name>` stands for a name of the description of the networks: this "
        + (
            f"data set has {_joined(by_a_name)}."
            if by_a_name
            else "data set has no such column."
        ),
        _SCENES: " `<kind>` stands for a kind of vessel: "
        f"{_joined(list(interchange.KIND_NAMES.values()))}. `<n>` stands for the number "
        f"of a bed, {_BED_NUMBERS}: {_BEDS[-1]} is a vessel between beds.",
        _CROSSINGS: "",
    }
    for place, (row, columns) in _tables_of(closed).items():
        lines += [f"## `{place}`", "", *_wrapped(f"{row}{in_place[place]}"), ""]
        lines += ["| Column | Type | Unit | Meaning |", "|---|---|---|---|"]
        lines += [
            f"| `{column.name}` | {column.kind} | {column.unit} | {_cell(column.meaning)} |"
            for column in columns
        ]
        lines.append("")
    lines += [
        "## Pictures",
        "",
        *_wrapped(
            "Single-channel PNG, as many pixels a side as the column `pixels` of the "
            "scan says. Row 0 is the superior edge of the field and column 0 the edge "
            "of the smallest x. An eye that is written as a left eye (`mirrored`) has "
            "every picture and every label flipped left to right: column 0 is then the "
            "edge of the largest x. `<id>` stands for the name of a scan, `<slab>` for "
            "the name of a slab, `<name>` for the name of a label, `<folder>` for a "
            "folder of the harness and `<label>` for one of its label folders."
        ),
        "",
        "| File | Depth | Values |",
        "|---|---|---|",
    ]
    lines += [
        f"| `{place}` | {depth} | {_cell(values)} |"
        for place, (depth, values) in _pictures_of(closed).items()
    ]
    policies = settings["labels"]["policies"]
    described = _labels_described(
        closed.slabs, {name: policies[name] for name in _policies_used(settings)}
    )
    lines += [
        "",
        "## Labels",
        "",
        *_wrapped(
            "`labels/<id>.npz` holds one array for every label below that exists for "
            "the slabs of the preset of the scan, on the grid of its pictures and "
            "flipped as they are. A label of truth values is held as bytes: 0 False, 1 "
            "True. A label that has a form on the fine grid is there under its name "
            "with `_fine` after it, in `labels_fine/<id>.npz`, where a data set has "
            "those files. `labels.json` holds this table for a program to read."
        ),
        "",
        "| Label | Type in the file | Unit | Definition | Slabs | On the fine grid |",
        "|---|---|---|---|---|---|",
    ]
    lines += [
        f"| `{name}` | {_stored_as(entry)} | {_cell(entry['unit'])} | "
        f"{_cell(entry['definition'])} | {_cell(entry['slabs'])} | {entry['fine']} |"
        for name, entry in described.items()
    ]
    lines += ["", *_of_the_volumes(closed), *_of_the_networks(closed)]
    lines += ["## Other files", "", "| File | Content |", "|---|---|"]
    lines += [
        f"| `{place}` | {_cell(holds)} |" for place, holds in _other_files_of(closed).items()
    ]
    return "\n".join(lines) + "\n"


def _depth_of(cut: Sequence[Any]) -> str:
    """The cut of a slab rule in words: a surface, or so many um above or below one."""
    surface, offset = cut[0], float(cut[1])
    if offset == 0.0:
        return f"`{surface}`"
    return f"{abs(offset):g} um {'below' if offset > 0 else 'above'} `{surface}`"


def _place_of(cut: Sequence[Any]) -> str:
    """The cut of a slab rule as the place of something: at a surface, or so many um above
    or below one."""
    said = _depth_of(cut)
    return f"at {said}" if said.startswith("`") else said


def _about(closed: _Closed) -> list[str]:
    """The head of a README: what the data set is, in one paragraph."""
    settings = closed.settings
    return [
        "# Simulated OCTA pictures with labels",
        "",
        *_wrapped(
            f"{_counted(len(closed.rows), 'scan')} of {_counted(len(closed.eyes), 'eye')} "
            "of a model: simulated en face pictures of OCT angiography, each with "
            "labels that are drawn from the vessels of the model. This is format "
            f"version {FORMAT_VERSION} of the data set. "
            f"{_made_with(settings['package'])} `DATA_DICTIONARY.md` describes every "
            "file, column, picture and label, and `dataset.json` holds what the scans "
            "share for a program to read."
        ),
        "",
    ]


def _of_the_notice(closed: _Closed) -> list[str]:
    """The section of a README on the presets that carry the notice of the package:
    which of them rendered scans of the data set, how many each, and the notice in its
    words. A data set without a scan of such a preset has no such section."""
    under = _under_the_notice(closed)
    if not under:
        return []
    of_them, of_all = sum(under.values()), len(closed.rows)
    if of_them == of_all:
        share = f"Every scan of this data set ({of_all:,}) was"
    else:
        share = f"{of_them:,} of the {of_all:,} scans of this data set " + (
            "was" if of_them == 1 else "were"
        )
    rendered = [f"`{name}` ({_counted(count, 'scan')})" for name, count in under.items()]
    listed = (
        rendered[0]
        if len(rendered) == 1
        else f"{', '.join(rendered[:-1])} and {rendered[-1]}"
    )
    in_depth = ""
    if closed.settings["truth"]["written"]:
        of_scenes = [
            f"`{name}` ({_counted(count, 'scene')})"
            for name, count in _scenes_under_the_notice(closed).items()
        ]
        scenes = (
            of_scenes[0]
            if len(of_scenes) == 1
            else f"{', '.join(of_scenes[:-1])} and {of_scenes[-1]}"
        )
        in_depth = (
            " Beside the pictures and the labels of such a scan the data set holds, "
            f"made with the same preset, the volumes of its scene under `{_TRUTHS}/` "
            f"and `{_CELLS}/` and of the scan under `{_SHOWN}/`: {scenes}. The column "
            f"`preset` of `{_SCENES}` says which preset a scene is of."
        )
    return [
        "## Notice",
        "",
        *_wrapped(
            f"{share} rendered with a preset that carries a notice of its own: "
            f"{listed}. The column `preset` of `scans.parquet` says which preset "
            f"rendered a scan.{in_depth} The notice is that of the package "
            "(`presets.NOTICE`), "
            "where it stands at the head of the file that holds these presets; "
            "`dataset.json` holds it (`notice`) with the names of the presets "
            "(`noncommercial_presets`). It reads:"
        ),
        "",
        *_wrapped(NOTICE, "> ", "> "),
        "",
    ]


def _of_what_moved(closed: _Closed) -> list[str]:
    """The paragraph of a README on what the movement of an eye leaves in a scan, with
    what a device of two volumes makes of it where the run has one and what a drift of
    the eye and its seams add, which no list of a row names, and on the A-scans whose
    displacement was cut: what their count means where a scan has some."""
    rows, settings = closed.rows, closed.settings
    cut = sum(int(row["limited"]) > 0 for row in rows)
    two_volumes = any(
        int(of_device["fields"]["volumes"]) > 1 for of_device in settings["presets"].values()
    )
    # a scan without motion has no drift either
    moving = {row["preset"] for row in rows if row["motion"] > 0}
    drifting, with_seams = (
        [
            name
            for name, of_device in settings["presets"].items()
            if of_device["forms"][form] > 0 and name in moving
        ]
        for form in ("drift_um", "seam_rate")
    )
    said = (
        "The movement of an eye and its blinks leave their marks in a scan: B-scans that "
        "were taken beside their place, strips of the merged picture of a device with two "
        "volumes, bright and dark lines, and the bands of B-scans that a blink took, which "
        "are without signal. "
    )
    if two_volumes:
        said += (
            "A device with two volumes takes the mean of the two, so a mark of one volume "
            "lies at half weight over what the other volume read at the place: in its "
            "pictures the band of a blink is dimmer and not empty. "
        )
    said += (
        "`events`, `strips` and `blink_bands` of a row list them as they were drawn, and "
        "the labels of the scan say where each acted in its pictures. "
    )
    if drifting:
        said += (
            f"In a scan of {_joined(drifting)} the eye drifts as well (`drift_um`): nearly "
            "every B-scan was taken a little beside its place, and none of the lists names "
            "that. "
        )
    if with_seams:
        said += (
            f"Before some B-scans of a scan of {_joined(with_seams)} the eye makes a step of "
            "its own (`seam_rate`), a seam at which a vessel that runs across the rows jumps "
            f"aside, and none of the lists names that{' either' if drifting else ''}. "
        )
    if drifting or with_seams:
        said += (
            "How far every A-scan read from its place is in the label `displacement_um`"
            + (
                ", and its shift along either axis in `shift_px` of `shown/<id>.npz`. "
                if settings["truth"]["written"]
                else ". "
            )
        )
    said += (
        "The displacement of an A-scan is cut to what the beam of its scan lets an A-scan be "
        "displaced by"
    )
    if cut:
        said += (
            ". `limited` counts the A-scans of a scan whose displacement was cut, in every "
            "volume of the scan: a B-scan that was cut counts with each of its A-scans, "
            "and on a device with two volumes an A-scan can count twice. "
            f"{cut:,} of the {_counted(len(rows), 'scan')} of this data set "
            f"{'has' if cut == 1 else 'have'} such A-scans. Where a row has them, the "
            "steps of its `events` and `strips` are those that were drawn, and the label "
            "`displacement_um` holds how far every A-scan did read from its place."
        )
    else:
        said += "; no scan of this data set has an A-scan that was cut (`limited`)."
    return [*_wrapped(said), ""]


def _of_grown_eyes(closed: _Closed, scenes: Mapping[Any, Mapping[str, Any]]) -> str:
    """What a README says of the eyes that a run grew and of the networks that were
    made of them, one for every scene: that the number of an eye is its seed, with
    which parameters the models of an eye ran, and by which rule a network draws the
    arterioles and venules of its eye, as far as the descriptions of the networks say
    one rule."""
    one_eye = len(closed.eyes) == 1
    if one_eye:
        said = (
            "The eye of this data set was grown by the growth engine of the package "
            "from its number, which is its seed, and "
        )
    else:
        said = (
            f"The {len(closed.eyes):,} eyes of this data set were grown by the growth "
            "engine of the package, each from its number, which is its seed, and "
        )
    if len(scenes) == 1:
        said += "the network of its one scene was made by the capillary model of the package."
    else:
        said += (
            f"the networks of {'its' if one_eye else 'their'} {len(scenes):,} scenes were "
            "made by the capillary model of the package, one for every scene."
        )
    said += (
        " The growth engine, the vessel geometry, the layer model and the capillary "
        "model ran with the defaults of the package"
    )
    if closed.settings["params"][_OF_THE_BEDS][_SIDE_TREES]:
        said += ", and with side trees (below)"
    replaced = list(_given_values(closed.settings["params"]))
    replaced = [name for name in _OF_THE_EYE if name in replaced]
    if replaced:
        of_models = [f"{_MODEL_OF[name]} (`{name}`)" for name in replaced]
        said += (
            ", but for the values that the params of the run give for "
            f"{_joined(of_models, mark='')}, which `dataset.json` holds under `params`"
        )
    said += "."
    drawn = (row[_ROW_NETWORK].get("drawn") for row in scenes.values())
    rules = list(
        dict.fromkeys(
            record["rule"]
            for record in drawn
            if isinstance(record, Mapping) and isinstance(record.get("rule"), str)
        )
    )
    if len(rules) == 1:
        does = _DRAWN_BY_THE_RULE.get(rules[0])
        said += (
            " A network draws the arterioles and venules of its eye by the rule "
            f"`{rules[0]}` of the capillary model"
            + (f": {does}" if does else "")
            + ". The row of a scan in `scans/` says how much of its eye the rule kept "
            "(under `network`, and `drawn` there)."
        )
    return said


def _what_the_pictures_are(closed: _Closed) -> list[str]:
    """The section of a README on the presets, the eyes, the scans, what moved in them
    and the networks, with which of them were built with side trees."""
    settings, rows = closed.settings, closed.rows
    lines = [
        "## What the pictures are",
        "",
        "| Preset | Device | Field | Picture | Pixel | Eyes | Scenes | Scans |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for name, of_device in settings["presets"].items():
        fields = of_device["fields"]
        of_rows = [row for row in rows if row["preset"] == name]
        lines.append(
            f"| `{name}` | {fields['device']} | {fields['field_mm']:g} mm | "
            f"{fields['export_pixels']} x {fields['export_pixels']} px | "
            f"{1000.0 * fields['field_mm'] / fields['export_pixels']:.3f} um | "
            f"{len({row['eye'] for row in of_rows})} | "
            f"{len({(row['eye'], row['field']) for row in of_rows})} | {len(of_rows)} |"
        )
    scenes = {(row["eye"], row["field"], row["preset"]): row for row in rows}
    nodes = sum(int(row["network_nodes"]) for row in scenes.values())
    segments = sum(int(row["network_segments"]) for row in scenes.values())
    networks = settings["networks"]
    if networks["given"]:
        source = (
            "The networks of this data set were given to the command, which grew no "
            "eye: what it knows of an eye is what the description of its network says "
            "(`eyes.parquet`)."
        )
        if networks["legacy"]:
            source += (
                " They are networks of before the exchange format had a version: their "
                "pieces have no strand, the name of a whole vessel of a bed, so no "
                "label of a policy and no harness folder is made of them."
            )
        if len(scenes) == 1:
            size = (
                f"The network of the one scene of this data set has {nodes:,} nodes and "
                f"{segments:,} pieces."
            )
        else:
            size = (
                "A network is counted once for every scene that was made of it, and two "
                "presets of a field may have been given one: so counted, the networks "
                f"of the {len(scenes):,} scenes have {nodes:,} nodes and {segments:,} "
                "pieces."
            )
    else:
        source = _of_grown_eyes(closed, scenes)
        if len(scenes) == 1:
            size = f"The network has {nodes:,} nodes and {segments:,} pieces."
        else:
            size = f"Together the networks have {nodes:,} nodes and {segments:,} pieces."
    kept = ""
    if settings["truth"]["written"]:
        kept = " The four files of the network of every scene are in `networks/`."
        if not networks["given"]:
            kept += (
                " The description of each holds the parameters with which the network "
                "was made, those of the layer model and of the capillary model under "
                "`parameters`, and those of the growth engine and of the vessel "
                "geometry, with which its eye was made, under `provenance`."
            )
    lines += [
        "",
        *_wrapped(
            "A preset is a device with its scan pattern and its export software, as "
            "numbers; `dataset.json` has every number of each and where it comes from. "
            "A scene is an eye, a field of view and a preset. Of every scene the data "
            f"set has {_counted(settings['scans_per_scene'], 'scan')}, each with "
            "settings of its own: the strength of its signal, its brightness, its speckle, "
            "its noise, a defocus, a tilt and what else the columns of `scans.parquet` "
            "name. They "
            f"were drawn for the population `{settings['population']}` at the amount "
            f"{settings['amount']:g} (from 0, the nominal scan without motion, to 1), "
            f"from the seed {settings['seed']} of the data set."
        ),
        "",
        *_of_what_moved(closed),
        *_wrapped(
            "The vessels of a scene are a network of the exchange format of the "
            "package: nodes, straight pieces of vessel with their depths, and the "
            f"surfaces between the layers of the retina. {source} {size}{kept}"
            f"{_of_side_trees(closed)}"
        ),
        "",
    ]
    left = sum(bool(row["mirrored"]) for row in closed.eyes)
    flipped = "every picture and every label flipped left to right (`mirrored`)"
    if not settings["mirror"]:
        side = "No eye is written as a left eye: no picture and no label is flipped."
    elif len(closed.eyes) == 1:
        as_it_is = "written as it is, where an eye that is written as a left eye has"
        side = "Half of all real pictures are of left eyes: the eye of this data set is " + (
            f"written as a left eye, with {flipped}." if left else f"{as_it_is} {flipped}."
        )
    else:
        side = (
            f"Half of all real pictures are of left eyes: {left:,} of the "
            f"{len(closed.eyes):,} eyes "
            + ("is written as a left eye" if left == 1 else "are written as left eyes")
            + f", with {flipped}."
        )
    lines += [
        *_wrapped(
            f"{side} The places of a row are in the frame of the eye before the flip: "
            "the fovea at the origin, the optic disc at positive x, positive y "
            "superior."
        ),
        "",
    ]
    return lines


def _what_the_pictures_are_not(closed: _Closed) -> list[str]:
    """The section of a README on what the data are not, with the known misses and what
    they are not of, and, where a network was built with side trees, with what is known of
    such networks and of pictures of them."""
    given = closed.settings["networks"]["given"]
    of_no_miss = []
    if _scenes_with_side_trees(closed)[0]:
        of_no_miss.append("a network with side trees")
    for name in (_READ_UNDER, _FITTED_UNDER):
        if name in closed.settings["presets"]:
            of_no_miss.append(f"a picture of `{name}`")
    none = f"None is of {' or of '.join(of_no_miss)}, and none" if of_no_miss else "None"
    lines = [
        "## What the pictures are not",
        "",
        *_wrapped(
            "They are not pictures of a device and not pictures of a person. No real "
            "picture was read to make them, and none is in the data set.",
            "- ",
            "  ",
        ),
        *_wrapped(
            "They show no disease. The population of a scan chooses how often a scan "
            "has a defocus, a tilt or the shadow of an opacity, not what its eye has.",
            "- ",
            "  ",
        ),
        *_wrapped(
            "They are the pictures of one model of the vessels, "
            + (
                "that of the networks that were given,"
                if given
                else "that of the growth engine and of the capillary model of the package,"
            )
            + " and of one model of the instrument, and both are known to miss what "
            "real pictures show (below).",
            "- ",
            "  ",
        ),
        *_wrapped(
            "The labels are exact for the model. They are not gradings: no person has "
            "marked a picture.",
            "- ",
            "  ",
        ),
        *_wrapped(
            "Nothing of it was validated by ophthalmologists or trained graders.",
            "- ",
            "  ",
        ),
        "",
        *_wrapped(
            f"What pictures of this instrument are known not to show as real ones do, in "
            f"{_counted(len(KNOWN_MISSES), 'point')}. All but the last are findings of the "
            "experiments with which it was designed, on networks that stood in for those "
            "of a capillary model, given as they were found there. The last was found on "
            f"eyes that the package grew: {_MEASURED_ONCE}, against {_REAL_SCANS_MEASURED} "
            f"({_IN_THE_REPOSITORY}, {_FIRST_MEASUREMENT} has it row by row). {none} was "
            "measured again for this data set."
        ),
        "",
    ]
    for number, miss in enumerate(KNOWN_MISSES, start=1):
        lines += _wrapped(miss, f"{number}. ", " " * (len(str(number)) + 2))
    lines.append("")
    if not given:
        lines += [
            *_wrapped(
                "What the vessels themselves are known to miss is not among these "
                f"points. {_IN_THE_REPOSITORY.capitalize()}, {_KNOWN_DIFFERENCES} lists the "
                "known differences from real eyes, those of the arterioles and venules and "
                f"those of the capillary beds of a field, and {_BEDS_MEASURED} has what was "
                "measured on the beds, row by row"
                + (
                    ", on networks without side trees."
                    if _scenes_with_side_trees(closed)[0]
                    else "."
                )
            ),
            "",
        ]
    return lines + _known_of_side_trees(closed)


# How many forms are off unless a preset has them, in words: the drift of the eye and the
# seams of a scan are one each, with three numbers.
_MORE_FORMS = "thirty-six"

# The forms that act on a slab from which the device removes projections, and on no other.
_OF_A_REMOVAL = (
    "removal_loss",
    "removal_power",
    "removal_reach_um",
    "removal_even",
    "removal_grey",
    "removal_near",
    "removal_noise",
    "removal_noise_near",
    "removal_background",
    "removal_wide",
    "noise_beside_flow",
    "removal_haze",
    "foot_grey",
    "veil",
)


def _removes(of_device: Mapping[str, Any]) -> bool:
    """Whether projections are removed from a slab of a preset, without which the forms of
    ``_OF_A_REMOVAL`` change none of its pictures."""
    return any(rule["removal"] for rule in of_device["fields"]["slabs"].values())


def _on(of_device: Mapping[str, Any], form: str) -> bool:
    """Whether a preset has one of the forms of ``_OF_A_REMOVAL`` on: with a level, a share
    or a reach above 0, with a power that is not 1, or with the record of its numbers."""
    value = of_device["forms"][form]
    if form == "veil":
        return value is not None
    if form == "removal_power":
        return bool(value != 1)
    if form == "removal_noise":
        return max(value) > 0
    return bool(np.ravel(value)[0] > 0)


def _of_a_zone(form: str, value: Any) -> str:
    """What a form of a zone of the static noise is there, in the words of a README, and
    nothing where it is off."""
    if form == "clusters":
        return f"{_shown(value[0])} over {_shown(value[1])} um" if value[0] > 0 else ""
    if form == "strokes_px":
        return f"{_shown(value[0])} and {_shown(value[1])} px" if max(value) > 0 else ""
    return _shown(value) if value > 0 else ""


def _forms_that_are_on(forms: Mapping[str, Any]) -> list[str]:
    """The forms that are off unless a preset has them, as far as the forms of a preset have
    them on: each with its numbers, in the words of a README."""
    on = []
    zones = ("the inner zone", "the outer zone")
    for form in ("clusters", "rows", "thin_power", "strokes_px", "skew"):
        of_zones = [
            f"{words} in {zone}"
            for value, zone in zip(forms[form], zones)
            if (words := _of_a_zone(form, value))
        ]
        if of_zones:
            on.append(f"`{form}` of the noise = {_joined(of_zones, mark='')}")
    if forms["removal_loss"] > 0:
        on.append(f"`removal_loss` = {_shown(forms['removal_loss'])}")
    if forms["removal_power"] != 1:
        on.append(f"`removal_power` = {_shown(forms['removal_power'])}")
    if forms["removal_reach_um"] > 0:
        on.append(f"`removal_reach_um` = {_shown(forms['removal_reach_um'])} um")
    share, sigma_um = forms["removal_even"]
    if share > 0:
        on.append(f"`removal_even` = {_shown(share)} over {_shown(sigma_um)} um")
    if forms["removal_grey"] > 0:
        on.append(f"`removal_grey` = {_shown(forms['removal_grey'])} V")
    level, sigma_um = forms["removal_near"]
    if level > 0:
        on.append(f"`removal_near` = {_shown(level)} V over {_shown(sigma_um)} um")
    level, share = forms["removal_noise"]
    if max(level, share) > 0:
        on.append(f"`removal_noise` = {_shown(level)} V and the share {_shown(share)}")
    level, sigma_um = forms["removal_noise_near"]
    if level > 0:
        on.append(f"`removal_noise_near` = {_shown(level)} V over {_shown(sigma_um)} um")
    per_v, sigma_um = forms["noise_beside_flow"]
    if per_v > 0:
        on.append(f"`noise_beside_flow` = {_shown(per_v)} per V over {_shown(sigma_um)} um")
    if forms["speckle_below"] != 1:
        on.append(f"`speckle_below` = {_shown(forms['speckle_below'])}")
    level, least = forms["speckle_even"]
    if level > 0:
        on.append(
            f"`speckle_even` = the level {_shown(level)} and the least share {_shown(least)}"
        )
    for form in ("removal_background", "removal_wide"):
        share, sigma_um = forms[form]
        if share > 0:
            on.append(f"`{form}` = {_shown(share)} over {_shown(sigma_um)} um")
    level, sigma_um = forms["removal_haze"]
    if level > 0:
        on.append(f"`removal_haze` = {_shown(level)} V over {_shown(sigma_um)} um")
    level, sigma_um = forms["foot_grey"]
    if level > 0:
        on.append(f"`foot_grey` = {_shown(level)} V over {_shown(sigma_um)} um")
    if forms["background_most"] > 0:
        on.append(f"`background_most` = {_shown(forms['background_most'])} V")
    if forms["background_from"] > 0:
        on.append(f"`background_from` = {_shown(forms['background_from'])} V")
    share, sigma_um = forms["background_wide"]
    if share > 0:
        on.append(f"`background_wide` = {_shown(share)} over {_shown(sigma_um)} um")
    if forms["row_offset_over_um"] > 0:
        on.append(f"`row_offset_over_um` = {_shown(forms['row_offset_over_um'])} um")
    if forms["row_offset_rule"] != "amount":
        on.append(f"`row_offset_rule` = {_shown(forms['row_offset_rule'])}")
    if forms["shoulder"] > 0:
        on.append(f"`shoulder` = {_shown(forms['shoulder'])}")
    if forms["smooth_across"] != 1:
        on.append(f"`smooth_across` = {_shown(forms['smooth_across'])}")
    if forms["speckle_across"] > 0:
        on.append(f"`speckle_across` = {_shown(forms['speckle_across'])}")
    for form in _RECORDS_OF_A_FORM:
        if forms[form] is not None:
            numbers = [
                f"`{name}` "
                + (
                    " and ".join(map(_shown, value))
                    if isinstance(value, (list, tuple))
                    else _shown(value)
                )
                for name, value in forms[form].items()
            ]
            on.append(f"`{form}` with {_joined(numbers, mark='')}")
    if forms["gain_rule"] != "picture":
        on.append(f"`gain_rule` = {_shown(forms['gain_rule'])}")
    if forms["speckle_rule"] != "chain":
        on.append(f"`speckle_rule` = {_shown(forms['speckle_rule'])}")
    if forms["drift_um"] > 0:
        on.append(
            f"`drift_um` = {_shown(forms['drift_um'])} um from one B-scan to the next, "
            f"with `drift_even` {_shown(forms['drift_even'])} and `drift_back` "
            f"{_shown(forms['drift_back'])}"
        )
    if forms["seam_rate"] > 0:
        (along, across), back = forms["seam_um"], forms["drift_back"]
        on.append(
            f"`seam_rate` = {_shown(forms['seam_rate'])} in a volume, with `seam_um` "
            f"{_shown(along)} and {_shown(across)} um and `seam_again` "
            f"{_shown(forms['seam_again'])}"
            # a drift has named the share by which the eye comes back
            + ("" if forms["drift_um"] > 0 else f", and `drift_back` {_shown(back)}")
        )
    return on


def _of_the_steps_of_a_drift(presets: Mapping[str, Mapping[str, Any]]) -> str:
    """What a README says of the steps of a drift as the A-scans read them, which are
    displaced by whole fine pixels: for every preset with a drift the size of such a
    pixel and, from 0.4 of it on, where the formula holds, the step of its nominal scan.
    Nothing where no preset has a drift."""
    of_presets = []
    for name, of_device in presets.items():
        fields, step_um = of_device["fields"], of_device["forms"]["drift_um"]
        if step_um > 0:
            fine_um = 1000.0 * fields["field_mm"] / fields["a_scans"] / FINE_PER_A_SCAN
            text = f"under `{name}`, whose fine pixel is {_shown(fine_um)} um"
            if step_um >= 0.4 * fine_um:
                read_um = math.sqrt(step_um**2 + fine_um**2 / 6.0)
                text += f", {read_um:.2f} um in the root mean square of a nominal scan"
                text += " between its seams" if of_device["forms"]["seam_rate"] > 0 else ""
            of_presets.append(text)
    if not of_presets:
        return ""
    return (
        "An A-scan is displaced by whole fine pixels, a quarter of the distance between two "
        "A-scans each, so the steps of a drift that the A-scans of a scan read are longer "
        f"than those of its plan: {'; '.join(of_presets)}. With a smaller `motion` the "
        "steps of the plan shrink in its ratio, and those that the A-scans read shrink by "
        "less."
    )


def _of_the_least_gain(
    name: str, of_device: Mapping[str, Any], settings: Mapping[str, Any]
) -> str:
    """What a README says of the least gain of the scans of a preset, where there is one: that
    lower ones are mirrored at it, and how far apart the gains then lie, as the standard
    deviation of their logarithm. A normal number with the spread s that is mirrored at b,
    below its mean 0, is b + |z s - b|, whose spread is that of a folded normal number."""
    numbers = {**settings["randomise"], **of_device["randomise"]}
    least, spread = numbers["display_gain_least"], of_device["fields"]["display_gain_sd"]
    if not least > 0.0 or not spread > 0.0:
        return ""
    at = -math.log(least)
    mean = spread * math.sqrt(2.0 / math.pi) * math.exp(-0.5 * (at / spread) ** 2)
    mean += at * math.erf(at / (spread * math.sqrt(2.0)))
    left = math.sqrt(max(at * at + spread * spread - mean * mean, 0.0))
    return (
        f" No scan of it has a gain below {_shown(least)} times the nominal one "
        "(`display_gain_least`), at which a lower one is mirrored: so the logarithms of the "
        f"gains have a standard deviation of {left:.2f} at the amount 1."
    )


def _of_the_spreads_of_exports(name: str, of_device: Mapping[str, Any]) -> str:
    """What a README says of the spreads between scans that were tried until the scans of a
    preset lay about as far apart as the real scans on which it was fitted: those that the run
    left as they are, on which scans they were tried and how near they came. How near is of
    all of them together, so it is not said where the run replaced one. Nothing for a preset
    without such a spread, and nothing where the run replaced them all."""
    fields = {**of_device["fields"], **of_device["randomise"]}
    of_the_preset = {**PRESET_EVIDENCE[name], **RANDOMISER_EVIDENCE[name]}
    tried = [at for at, entry in of_the_preset.items() if _AS_FAR_AS_EXPORTS in entry]
    left = [
        at
        for at in tried
        if at not in of_device["replaced"]
        and (at in of_device["randomise"] or at in PRESET_EVIDENCE[name])
    ]
    if not left:
        return ""
    shown = _joined([f"`{at}` = {_shown(fields[at])}" for at in left], mark="")
    text = (
        f" {shown} {'is a spread' if len(left) == 1 else 'are spreads'} between scans, tried "
        "until at the amount 1 scans of eyes of the model with side trees lay nearly as far apart "
        f"as {_SAVED_SCANS_MEASURED} do ({_EXPORTS_READ.rstrip(',')})"
    )
    if len(left) < len(tried):
        return (
            f"{text}, together with others that this run replaced: how far its own scans lie "
            "apart was not read."
        )
    return (
        f"{text}. In the median over what was read their spread is 0.75 of the real one in the "
        "deep slab and 0.84 of it in the superficial one. That was aimed at, and it does not hold "
        "measure by measure."
    )


def _of_vessels_without_side_trees(closed: _Closed) -> list[str]:
    """What a README says where a preset whose numbers were set on networks with side trees
    scanned a scene without them: that they were not set for such vessels. Nothing where no
    scene is such a one."""
    scenes = {(row["eye"], row["field"], row["preset"]): row for row in closed.rows}
    without = [
        row
        for row in scenes.values()
        if row["preset"] in (_READ_UNDER, _FITTED_UNDER) and not row[_SIDE_TREES]
    ]
    if not without:
        return []
    names = [name for name in PRESETS if any(row["preset"] == name for row in without)]
    one = len(without) == 1
    return [
        "",
        *_wrapped(
            f"The numbers of {_joined(names)} were set on pictures of networks with side trees. "
            f"{'A scene' if one else f'{len(without):,} scenes'} of this data set under "
            f"{'it' if len(names) == 1 else 'them'} {'has' if one else 'have'} a network without: "
            "for such vessels these numbers were not set."
        ),
    ]


def _of_the_forms(closed: _Closed) -> list[str]:
    """The section of a README on the forms of the presets, on where their numbers come
    from and on what a preset does not claim."""
    settings = closed.settings
    with_more = {
        name: on
        for name, of_device in settings["presets"].items()
        if (on := _forms_that_are_on(of_device["forms"]))
    }
    of_every_preset = [form for form in FORMS if form not in OFF_BY_DEFAULT]

    def said(forms: Sequence[str]) -> str:
        """What each of some forms is."""
        return "; ".join(f"`{form}` {FORMS[form].words}" for form in forms)

    lines = [
        "## The forms of the presets",
        "",
        *_wrapped(
            "A form is a choice between two rules of the instrument that the evidence "
            "has not decided. A preset says which it holds, and the pictures of this "
            "data set were made with these:"
        ),
        "",
        f"| Preset | {' | '.join(f'`{form}`' for form in of_every_preset)} |",
        "|---" * (len(of_every_preset) + 1) + "|",
    ]
    changed = []
    otherwise = {}
    for name, of_device in settings["presets"].items():
        forms = of_device["forms"]
        cells = [
            " and ".join(map(_shown, value)) if isinstance(value, list) else _shown(value)
            for value in (forms[form] for form in of_every_preset)
        ]
        lines.append(f"| `{name}` | {' | '.join(cells)} |")
        set_with = _plain(forms_of(PRESETS[name]))
        differing = [form for form, value in forms.items() if value != set_with[form]]
        changed += [
            (name, form, set_with[form], forms[form])
            for form in differing
            if form in of_every_preset
        ]
        otherwise[name] = [form for form in differing if form in OFF_BY_DEFAULT]
    lines += [
        "",
        *_wrapped(f"{said(of_every_preset)}."),
        "",
        *_wrapped(
            f"{_MORE_FORMS.capitalize()} more forms are rules that are off unless a preset has "
            "them, two of them, the drift of the eye and the seams of a scan, with three numbers "
            f"each. {said(OFF_BY_DEFAULT)}."
            + ("" if with_more else " They are off in every preset of this data set.")
        ),
        "",
    ]
    if with_more:
        for name, on in with_more.items():
            lines += _wrapped(f"`{name}` has {'; '.join(on)}.", "- ", "  ")
        of_steps = _of_the_steps_of_a_drift(settings["presets"])
        lines += [
            "",
            *([*_wrapped(of_steps), ""] if of_steps else []),
            *_wrapped(
                "What a label expects a vessel to show is what the gaps leave of it in the "
                "mean of all scans. Where the gaps of one scan lie is in no file of this "
                "data set: a label goes on where the picture has a gap, and a vessel of "
                "which the gaps take much can stand out between them in the picture where "
                "`visible_<slab>` has nothing of it. A label lies where the A-scans of its "
                "scan read, so it follows a drift as it follows every other displacement. "
                "What the display takes away, the backgrounds among it, no label follows, "
                "but for the level of `policy_all`, which is counted on the picture."
            ),
            "",
        ]
    uneven = [
        name
        for name, of_device in settings["presets"].items()
        if of_device["forms"]["uneven"] is not None
    ]
    with_a_sharpness = [
        name
        for name, of_device in settings["presets"].items()
        if of_device["forms"]["sharpness"] is not None
    ]

    def removing(form: str) -> list[str]:
        """The presets with one of the forms of ``_OF_A_REMOVAL`` and a slab for it."""
        return [
            name
            for name, of_device in settings["presets"].items()
            if _on(of_device, form) and _removes(of_device)
        ]

    with_a_loss, with_a_noise = removing("removal_loss"), removing("removal_noise")
    with_a_grey, with_near = removing("removal_grey"), removing("removal_near")
    # these two change what a loss and what the noise is, and nothing where there is none
    what_comes_back = [name for name in removing("removal_even") if name in with_a_loss]
    noise_near = [name for name in removing("removal_noise_near") if name in with_a_noise]
    with_a_rise, with_a_haze = removing("noise_beside_flow"), removing("removal_haze")
    with_feet, with_a_veil = removing("foot_grey"), removing("veil")

    def by_its_own(greys: Sequence[str]) -> str:
        """What is said of a grey that goes by what the slab shows of its own, of the presets
        with such a grey whose ``removal_near`` is on."""
        near = [name for name in greys if name in with_near]
        if not near:
            return ""
        return (
            f"In a picture of {_joined(near)} it is fainter where the slab shows little flow "
            "of its own, as in the dark middle of a deep slab (`removal_near`). "
        )

    if uneven:
        # where the least share of a capillary and of a venule is 1, the patches are left
        shares = {name: settings["presets"][name]["forms"]["uneven"] for name in uneven}
        of_a_patch = [
            name
            for name, of in shares.items()
            if of["capillaries"][0] == of["venules"][0] == 1
        ]
        of_a_vessel = [name for name in uneven if name not in of_a_patch]
        which = " ".join(
            f"From the top of the deep slab down, under {_joined(names)}, every capillary of "
            "the two deeper beds, and every small venule of the deepest one, has a share of "
            f"it that {goes_by}."
            for names, goes_by in (
                (
                    of_a_vessel,
                    "is its own and changes slowly along the vessel, so that some of them are "
                    "bright and others beside them faint",
                ),
                (
                    of_a_patch,
                    "goes by its place alone, so that all of one patch of the tissue are "
                    "brighter than all of the next",
                ),
            )
            if names
        )
        lines += [
            *_wrapped(
                "Not every small vessel gives the whole of its signal (`uneven` of "
                f"{_joined(uneven)}). {which} The "
                "share is fixed in the tissue of an eye, so every scan of an eye has the same "
                "one, and it says nothing of the blood in a vessel: it stands for what makes "
                "the fine vessels of real pictures differ in brightness, and which cause "
                "that has is not known. The labels go by what is left of the signal: a vessel "
                "that is too faint to stand above the noise is not in `visible_<slab>`. No file "
                "of this data set has the shares, and the network and the truth in depth know "
                "nothing of them."
            ),
            "",
        ]
    # without motion the share that a sharpness spreads is the same at every place
    moving = {row["preset"] for row in closed.rows if row["motion"] > 0}
    changing = [name for name in with_a_sharpness if name in moving]
    if changing:
        lines += [
            *_wrapped(
                f"How sharply a scan of {_joined(changing)} shows its vessels changes "
                "with its rows and with the place (`sharpness`): at every A-scan a share of "
                "the flow is spread over the places about it, and where that share is large "
                "the fine vessels of all slabs are faint and wide. The labels go by what is "
                "left of a vessel, so `visible_<slab>` has fewer of them there. No file of "
                "this data set has the share."
            ),
            "",
        ]
    if steady := [name for name in with_a_sharpness if name not in moving]:
        lines += [
            *_wrapped(
                f"A scan of {_joined(steady)} spreads a share of its flow over the places "
                "about each (`sharpness`), and as no scan of it here has motion the share is "
                "the same everywhere. The labels go by what is left of a vessel."
            ),
            "",
        ]
    for name, of_device in settings["presets"].items():
        idle = [form for form in _OF_A_REMOVAL if _on(of_device, form)]
        if idle and not _removes(of_device):
            lines += [
                *_wrapped(
                    f"No slab of `{name}` has its projections removed, so {_joined(idle)} "
                    f"{'changes' if len(idle) == 1 else 'change'} nothing in its pictures "
                    "and in its labels."
                ),
                "",
            ]
    if with_a_loss:
        lines += [
            *_wrapped(
                "What a slab loses to the removal of projections (`removal_loss` of "
                f"{_joined(with_a_loss)}) it loses where the scan shows a vessel above it: "
                "its own vessels are dimmer there. The labels go by what is expected to be "
                "left of them: a vessel is in `visible_<slab>`, and has its level for a "
                "policy, by its own value less that share against the noise that is expected "
                "there. How much one scan lost at a place is in no file of this data set. "
                "`removed_flow_<slab>` marks where the removal took the flow "
                "of the slab whole, and not where it dimmed it, and the picture before the "
                "removal (`raw/<slab>/`) has lost nothing."
            ),
            "",
        ]
    if what_comes_back:
        lines += [
            *_wrapped(
                "A share of that flow comes back as a soft grey (`removal_even` of "
                f"{_joined(what_comes_back)}), under the vessels of the slab and between them "
                "alike, so that the ground under a wide vessel above is not dark where the "
                "slab has vessels of its own about the place. It is no vessel, and no label "
                "marks it. The picture before the removal (`raw/<slab>/`) has none."
            ),
            "",
        ]
    if with_a_noise:
        lines += [
            *_wrapped(
                "The removal of projections acts on the noise of a slab as well "
                f"(`removal_noise` of {_joined(with_a_noise)}): where the scan shows a vessel "
                "above it the noise loses a level, and what is left of it varies the more. "
                + (
                    f"In a picture of {_joined(noise_near)} it does so less where the slab "
                    "shows little flow of its own, as in the dark middle of a deep slab "
                    "(`removal_noise_near`). "
                    if noise_near
                    else ""
                )
                + "The labels go by the noise that is expected to be left. The picture before "
                "the removal (`raw/<slab>/`) has the whole of it."
            ),
            "",
        ]
    if with_a_rise:
        lines += [
            *_wrapped(
                "What stands of the noise of such a slab is the stronger the more flow the "
                f"slab shows about the place (`noise_beside_flow` of {_joined(with_a_rise)}), "
                "so that the ground between its vessels is grey and grainy. That is no "
                "vessel, and no label marks it; the labels go by the noise that is expected "
                "there. The picture before the removal (`raw/<slab>/`) has the noise as it "
                "is without that."
            ),
            "",
        ]
    if with_a_grey:
        lines += [
            *_wrapped(
                "The grey that the removal of projections leaves in a slab (`removal_grey` "
                f"of {_joined(with_a_grey)}) lies where the scan shows a wide vessel above "
                "it, and fainter under a thinner one, under the vessels of the slab and "
                "between them alike, so that the gaps between them are not dark there. It is "
                "no vessel, and no label marks it: a vessel is in `visible_<slab>` by how "
                "far it is expected to stand above what lies beside it, on a grey as "
                f"elsewhere. {by_its_own(with_a_grey)}Where the grey of one scan lies is in no "
                "file of this data set, and the picture before the removal (`raw/<slab>/`) "
                "has none."
            ),
            "",
        ]
    if with_a_haze:
        lines += [
            *_wrapped(
                "Such a slab has a soft grey as well about the places at which the scan shows "
                f"vessels above it (`removal_haze` of {_joined(with_a_haze)}), beside them as "
                f"under them. {by_its_own(with_a_haze)}It stands for the haze that published "
                "deep pictures show under a bright superficial picture, and says nothing of its "
                "cause. It is no vessel, and no label marks it. The picture before the removal "
                "(`raw/<slab>/`) has none."
            ),
            "",
        ]
    if with_feet:
        lines += [
            *_wrapped(
                "The soft grey of a slab without its projections about the feet of its "
                f"venules (`foot_grey` of {_joined(with_feet)}) lies where the venules that "
                "drain a bed rise from it, under its vessels and between them alike. It "
                "stands for the haze that published pictures show where deep capillaries "
                "gather, and says nothing of its cause. A venule that drains the "
                "intermediate bed alone has it as well where its end lies in the slab, "
                "though few capillaries gather there. It is no vessel, and no label marks "
                "it. The picture before the removal (`raw/<slab>/`) has none."
            ),
            "",
        ]
    if with_a_veil:
        lines += [
            *_wrapped(
                "Such a slab has a faint grey ground in patches too, where it holds vessels of "
                f"its own (`veil` of {_joined(with_a_veil)}), under its vessels and between "
                "them alike and with a fine grain. The patches are fixed in the tissue of an "
                "eye, and the grain is of the scan. It stands for the patches of haze that "
                "published deep pictures show, and says nothing of their cause. It is no "
                "vessel, and no label marks it. The picture before the removal (`raw/<slab>/`) "
                "has none."
            ),
            "",
        ]
    for name, form, was, value in changed:
        lines += [
            *_wrapped(
                f"**The preset `{name}` of this data set holds `{form}` = {value!r}, "
                f"and its numbers were set with {was!r}.** No number of it was fitted "
                "under that form, and nobody has held such a picture against a real "
                "one."
            ),
            "",
        ]
    for name, of_forms in otherwise.items():
        if of_forms:
            one = len(of_forms) == 1
            lines += [
                *_wrapped(
                    f"**The preset `{name}` of this data set holds "
                    f"{'another value' if one else 'other values'} of {_joined(of_forms)} "
                    f"than {'the one' if one else 'those'} with which its numbers were "
                    "set.** No number of it was fitted so, and nobody has held such a "
                    "picture against a real one."
                ),
                "",
            ]
    is_fitted = [
        name
        for name, of_device in settings["presets"].items()
        if any(
            _FITTED_ON_EXPORTS in entry
            for place, entry in PRESET_EVIDENCE[name].items()
            if place not in of_device["replaced"]
        )
    ]
    but_for = (
        f"But for numbers of {_joined(is_fitted)} that are said below to be of a fit, no "
        "number of a preset is fitted for this instrument: every other one is "
        if is_fitted
        else "No number of a preset is fitted for this instrument: every one is "
    )
    lines += [
        *_wrapped(
            f"{but_for}"
            "published, derived, read or chosen on real pictures, assumed or a start value, "
            "and `dataset.json` has the "
            "entry of each (`presets.<name>.evidence`), which begins with the letter of "
            f"its kind. Where one of the last {_MORE_FORMS} forms is off, its numbers have no "
            "entry."
        ),
        "",
    ]
    for name, of_device in settings["presets"].items():
        entries = {
            place: entry
            for place, entry in PRESET_EVIDENCE[name].items()
            if place not in of_device["replaced"]
        }
        kinds = {letter: 0 for letter in _KINDS_OF_EVIDENCE}
        for entry in entries.values():
            kinds[entry[0]] += 1
        counted = [
            f"{kinds[letter]} {words} ({letter})"
            for letter, words in _KINDS_OF_EVIDENCE.items()
            if kinds[letter]
        ]
        text = f"`{name}`: of {sum(kinds.values())} numbers, {', '.join(counted)}."
        before = sum(
            entry[0] == "F" and _FITTED_BEFORE in entry for entry in entries.values()
        )
        if before:
            text += (
                f" {before} of the {kinds['F']} from real pictures "
                f"{'was' if before == 1 else 'were'} fitted in an earlier form of the chain "
                "and carried over."
            )
        of_a_fit = [entry for entry in entries.values() if _FITTED_ON_EXPORTS in entry]
        if of_a_fit:
            earlier = sum(_BY_AN_EARLIER_FIT in entry for entry in of_a_fit)
            fits = [
                (
                    len(of_a_fit) - earlier,
                    f"the last fit, on the medians of {_SAVED_SCANS_MEASURED} "
                    f"({_EXPORTS_READ.rstrip(',')})",
                ),
                (
                    earlier,
                    "the first, on those of 79 scans of the same set "
                    f"({_EXPORTS_MEASURED.rstrip(',')})",
                ),
            ]
            of_each = [f"{number} of {which}" for number, which in fits if number]
            text += (
                f" {len(of_a_fit)} of the {kinds['F']} from real pictures are of fits of the "
                "camera, by steps on nominal scans of eyes of the model with side trees: "
                f"{' and '.join(of_each)}. They belong to those vessels, and are no measurement "
                "of the device."
            )
        found: list[str] = []
        for on_pictures in _SEARCHED:
            of_it = {
                place: _HELD_BY_IT in entry
                for place, entry in entries.items()
                if f"{_A_SEARCH}, {on_pictures}" in entry
            }
            if of_it:
                held = [place for place, is_held in of_it.items() if is_held]
                a_search = "another such search" if found else _A_SEARCH
                of_it_found = len(of_it) - len(held)
                found.append(
                    f"{of_it_found} {'is' if of_it_found == 1 else 'are'} of {a_search}, "
                    f"{on_pictures}"
                    + (f", which held {_joined(held)} where they are" if held else "")
                )
        for words, what in _OF_THE_CAMERA_ALONE.items():
            of_it_alone = [entry for entry in entries.values() if words in entry]
            if of_it_alone:
                found.append(
                    f"{len(of_it_alone)} are of a search over the camera alone, over {what}"
                )
        counted = [entry for entry in entries.values() if _BY_ONE_COUNT in entry]
        if counted:
            found.append(
                f"{len(counted)} {'was' if len(counted) == 1 else 'were'} set by one count on "
                "pictures"
            )
        of_readers = [entry for entry in entries.values() if _OF_READERS in entry]
        if of_readers:
            found.append(
                f"{len(of_readers)} are of readers, AI vision models that put versions of "
                "its pictures in the order of their likeness to published ones"
            )
        if found:
            text += (
                f" Of its start values {', and '.join(found)}. All of this was done outside "
                "the package, on vessels that the package builds with side trees "
                f"({_PICTURES_READ.rstrip(',')}). So the numbers belong to those vessels, "
                "and are no measurement of the device."
            )
        read = [place for place, entry in entries.items() if _A_READING in entry]
        if read:
            text += (
                f" Of the numbers from real pictures {_joined(read)} "
                + ("is" if len(read) == 1 else "are")
                + " of no form of the chain: `line_wander` of `vnv/octa_measures.py` read "
                "how far the rows of the published pictures lie aside of each other, and a "
                "search over the settings of the camera then set the number."
            )
        if of_device["replaced"]:
            text += (
                f" The params of the run replaced {_joined(of_device['replaced'])}: "
                "for these values there is no evidence."
            )
        if of_device["randomise"]:
            brought = ", ".join(
                f"`{place}` = {_shown(value)}"
                for place, value in of_device["randomise"].items()
            )
            alone = len(of_device["randomise"]) == 1
            goes = "goes a number" if alone else f"go {len(of_device['randomise'])} numbers"
            text += (
                f" With the preset {goes} of the randomiser, with which its scans were drawn "
                f"in the place of the randomiser's own: {brought} "
                f"(`presets.{name}.randomise` in `dataset.json`)."
            )
            of_the_black = RANDOMISER_EVIDENCE[name].get("black_shift_sd", "")
            if (
                "display.black" in of_device["replaced"]
                and "black_shift_sd" in of_device["randomise"]
                and of_the_black.startswith(_FROM_THE_BLACK)
            ):
                text += (
                    " `black_shift_sd` follows from the black that the package has for the "
                    "preset, not from the one of this run."
                )
        lie_apart = {
            place: value
            for place, value, entry in (
                *((at, of_device["fields"].get(at), entry) for at, entry in entries.items()),
                *(
                    (at, value, RANDOMISER_EVIDENCE[name][at])
                    for at, value in of_device["randomise"].items()
                ),
            )
            if _OF_WHAT_IS_PUBLISHED in entry
        }
        if lie_apart:
            shown = ", ".join(f"`{at}` = {_shown(value)}" for at, value in lie_apart.items())
            text += (
                " How far its scans are drawn apart in "
                f"{' and '.join(_LIE_APART_IN[at] for at in lie_apart)} at the amount 1 is how "
                "far four published pairs of pictures lie apart, each of which was held by itself "
                f"against scans of this preset ({shown}). The pairs are of four articles, and how "
                "each was exported is not known: scans that one clinic exports in one way lie "
                "closer together."
            )
        text += _of_the_least_gain(name, of_device, settings)
        text += _of_the_spreads_of_exports(name, of_device)
        lines += _wrapped(text, "- ", "  ")
    lines += _of_vessels_without_side_trees(closed)
    of_randomiser = sorted(settings["params"].get("randomise", {}))
    if of_randomiser:
        lines += [
            "",
            *_wrapped(
                "The settings of every scan were drawn by the randomiser, and the params "
                f"of the run replaced {_joined(of_randomiser)} of its numbers: for these "
                "values there is no evidence. `randomise` in `dataset.json` has the numbers of "
                "the randomiser with these in their place"
                + (
                    "; what a preset brings in the place of one stands under "
                    "`presets.<name>.randomise`"
                    if any(one["randomise"] for one in settings["presets"].values())
                    else ""
                )
                + ". How far the scans of a preset are drawn apart in brightness is a number of "
                "the preset (`display_gain_sd` under `presets.<name>.fields`), and which gain "
                "none of them is below one of the randomiser (`display_gain_least`)."
            ),
        ]
    lines += ["", "A preset of this data set does not claim", ""]
    for line, holds_for in _not_claimed(settings):
        if len(holds_for) == len(settings["presets"]):
            lines += _wrapped(line, "- ", "  ")
        else:
            lines += _wrapped(f"{line} (Of {_joined(holds_for)}.)", "- ", "  ")
    lines.append("")
    return lines


def _subtracting(settings: Mapping[str, Any]) -> list[str]:
    """The presets of a run whose display takes the offsets of rows, a local background
    or a wide one away from a picture, or from a slab without its projections a background
    of its own, which the labels do not follow."""
    found = []
    for name, of_device in settings["presets"].items():
        display = of_device["fields"]["display"]
        backgrounds = [
            display["local_background"][0],
            display["background_wide"][0],
            *(
                of_device["fields"][field][0] if _removes(of_device) else 0
                for field in ("removal_background", "removal_wide")
            ),
        ]
        if max(display["row_offset_removal"], *backgrounds) > 0:
            found.append(name)
    return found


def _of_the_black_pixels(closed: _Closed) -> str:
    """What a README says of the pixels of ``visible_<slab>`` that are black in the
    pictures of a data set: of what the label is, how many they are, by preset and slab
    as the median over its scans, and why a vessel is black there."""
    settings = closed.settings
    of_presets = []
    for name, of_device in settings["presets"].items():
        rows = [row for row in closed.rows if row["preset"] == name]
        of_slabs = []
        for slab in of_device["slabs"]:
            shares = [row[f"visible_black_{slab}"] for row in rows]
            shares = [share for share in shares if share is not None]
            if shares:
                of_slabs.append(f"{float(np.median(shares)):.3f} in `{slab}`")
        if of_slabs:
            of_presets.append(f"`{name}` {_joined(of_slabs, mark='')}")
    with_gaps = [
        name
        for name, of_device in settings["presets"].items()
        if of_device["forms"]["gaps"] is not None
    ]
    reasons = ["where the speckle leaves little of it"]
    if with_gaps:
        reasons.insert(0, f"in a stretch without a red cell (`gaps` of {_joined(with_gaps)})")
    if _subtracting(settings):
        reasons.append("where the display takes away as much as it shows there")
    return (
        "`visible_<slab>` is what a scan is expected to show before the display of its "
        "device: it runs through a dark stretch of a vessel as somebody who traces the "
        "vessel does, and some of its pixels are black in the exported picture, with the "
        "grey 0 or, in a scan whose black, that of the display with its `black_shift`, "
        "lies below 0 V, with that of a place without any signal. The row of a scan has "
        "their share (`visible_black_<slab>`)"
        + (
            "; the median over the scans of this data set in which the label marks a pixel "
            f"is: {'; '.join(of_presets)}. "
            if of_presets
            else ". "
        )
        + f"A vessel is black {_joined(reasons, mark='')}."
    )


def _of_the_labels(closed: _Closed) -> list[str]:
    """The section of a README on the labels and on the policies behind them: what a
    label file holds, how many pieces of the scenes are longer than a label takes a
    piece to be, how much of what a scan is expected to show is black in its picture,
    where the display of a preset takes away what the labels do not
    follow, the policies of the run, and which of them draw a whole vessel through
    what a scan took away; and, where a network was built with side trees, what a piece
    of a side tree is in the labels."""
    settings = closed.settings
    names = {name: len(_labels_of(settings, name)) for name in settings["presets"]}
    counts = sorted(set(names.values()))
    used = _policies_used(settings)
    of_scenes, (pieces, longer) = _over_the_scenes(
        closed, "segments_in_field", "segments_over_15um"
    )
    of_the_scan = (
        "where the scan left its marks (the copies of the vessels above a slab, bright "
        "and dark lines, blinks, displaced B-scans and the reflectance)"
    )
    lines = [
        "## The labels",
        "",
        *_wrapped(
            "Every label is drawn from the vessels of the model, and none is read from "
            "a picture. `labels/<id>.npz` holds "
            + (f"{counts[0]}" if len(counts) == 1 else f"{counts[0]} to {counts[-1]}")
            + " arrays for a scan, on the grid of its pictures: how much of a pixel "
            "lies over lumen, by slab, by kind of vessel and by bed; centre lines; the "
            "avascular zone; the most that the scan can show of a slab, which is more "
            "than a grader draws; "
            + (
                f"{of_the_scan}; and the labels of the policies below, which are the "
                "labels that imitate a grader."
                if used
                else f"and {of_the_scan}."
            )
            + " Every label follows its scan: it lies where the picture has what it "
            "marks, also in a B-scan that the movement of the eye displaced. "
            "`labels.json` and `DATA_DICTIONARY.md` define each."
        ),
        "",
        *_wrapped(
            "`lumen_artery`, `lumen_vein` and `centreline_kind` go by the kind that the "
            "network gives a vessel, whatever its lumen. The label of the large vessels "
            f"(`{_CALIBRATED_POLICY}`) goes by a cut that is to be calibrated on "
            "pictures: where the graders of one label set stop. These are two things."
        ),
        "",
        *_side_trees_in_the_labels(closed),
        *_wrapped(
            (f"{longer:,}" if longer else "None")
            + f" of the {pieces:,} pieces of {of_scenes} of this data set "
            + ("are" if longer > 1 else "is")
            + f" {_LONGER_PIECE} (`segments_over_15um` of a row, among its "
            f"`segments_in_field`): {_WHAT_A_LONGER_PIECE_COSTS}."
        ),
        "",
        *_wrapped(_of_the_black_pixels(closed)),
        "",
    ]
    subtracting = _subtracting(settings)
    if subtracting:
        one = len(subtracting) == 1
        lines += [
            *_wrapped(
                f"The display of {_joined(subtracting)} takes something away from a "
                "picture before it shows it: the offsets of its rows, a local "
                "background, a wide one, or several of the three "
                "(`display.row_offset_removal`, `display.local_background` and "
                "`display.background_wide` of the preset in `dataset.json`; a slab without "
                "its projections may lose `removal_background` in the place of the local "
                "one and `removal_wide` in the place of the wide one). The labels do not "
                "follow these subtractions. In the pictures of "
                + ("this preset" if one else "these presets")
                + " `visible_<slab>` is therefore wider than what stands above the "
                "noise of the exported picture."
            ),
            "",
        ]
    if not used:
        lines += [
            *_wrapped(
                "This data set has no label of a policy: "
                + (
                    "none can be made for a network of before the exchange format had "
                    "a version."
                    if settings["networks"]["legacy"]
                    else "no policy is for a slab of its pictures."
                )
            ),
            "",
        ]
        return lines
    lines += [
        *_wrapped(
            "A policy marks what the graders of a public label set would mark: which "
            "vessels, and how they are drawn. Its record is the rule (`labels.policies` in "
            "`dataset.json`), and its tag names the state of the rule. The policies of this "
            "data set:"
        ),
        "",
    ]
    for policy in used:
        record = settings["labels"]["policies"][policy]
        of_package = _of_the_package(settings, policy)
        text = f"`{policy}` (slab `{record['slab']}`, tag `{record['tag']}`): "
        if of_package and policy == _CALIBRATED_POLICY:
            text += "the record of the package."
        elif of_package and policy == _POLICY_OF_A_RATER:
            text += (
                "the record of the package. Two of its numbers were chosen so that it "
                "marks as much as a rater in pictures of `plex_3mm_export`; under other "
                "presets it can mark much less."
            )
        elif of_package:
            text += (
                "the record of the package, whose numbers are start values, which no "
                "training has used."
            )
        elif policy in labels.POLICIES:
            text += (
                "the record of the package with fields that the params of the run "
                "replaced: for these there is no evidence."
            )
        else:
            text += "a record that the params of the run gave: there is no evidence for it."
        lines += _wrapped(text, "- ", "  ")
        if policy == _CALIBRATED_POLICY:
            of_presets = {
                name: _calibrated(closed, name, policy)
                for name, of_device in settings["presets"].items()
                if policy in of_device["policies"]
            }
            for calibrated, names_of in _grouped(of_presets).items():
                lines += _wrapped(
                    f"In the pictures of {_joined(names_of)} the label is {calibrated}",
                    "  - ",
                    "    ",
                )
            if of_package:
                lines += _wrapped(
                    "Its rule was read off 140 real labels of the training part of "
                    "OCTA-500 (`dataset.json` has the entries, with the citation). What "
                    "a method gains from this label is a gain of knowing how those "
                    "graders label.",
                    "  - ",
                    "    ",
                )
    through = [
        policy
        for policy in used
        if settings["labels"]["policies"][policy]["whole"]
        and settings["labels"]["policies"][policy]["draw"] != "expected"
    ]
    if through:
        one = len(through) == 1
        lines += [
            "",
            *_wrapped(
                f"{_joined(through)} "
                + ("keeps or drops" if one else "keep or drop")
                + " a vessel as a whole. A vessel that is kept is drawn along its whole "
                "course: the label runs through a dark line, through the band of a "
                "blink and through a shadow that takes the vessel out of the picture "
                "in places. The maps `dark_lines`, `blink` and `reflectance_log10` of "
                "a label file say where those are, and are there to mask such places."
            ),
        ]
    lines.append("")
    return lines


def _scenes_by_preset(closed: _Closed) -> dict[str, list[dict[str, Any]]]:
    """The rows of the scenes of a data set by the name of their preset, in the order
    of the presets of its run; a preset without a scene is left out."""
    by_preset = {
        name: [scene for scene in closed.scenes if scene["preset"] == name]
        for name in closed.settings["presets"]
    }
    return {name: scenes for name, scenes in by_preset.items() if scenes}


def _grouped(of_presets: Mapping[str, Any]) -> dict[Any, list[str]]:
    """The names of presets by something that they share, each group in the order of
    its presets and the groups in the order of their first preset."""
    groups: dict[Any, list[str]] = {}
    for name, shared in of_presets.items():
        groups.setdefault(shared, []).append(name)
    return groups


def _voxel_mm3(scene: Mapping[str, Any]) -> float:
    """The volume of a voxel of a scene, mm^3: the product of the three steps of its
    row, as the lines of a README take it from a truth file."""
    steps = (scene["step_depth_mm"], scene["step_y_mm"], scene["step_x_mm"])
    return abs(math.prod(float(step) for step in steps))


def _summed(scenes: Sequence[Mapping[str, Any]], column: str) -> int:
    """A count that the rows of the scenes or of the scans hold in a column, over all
    of them."""
    return sum(int(scene[column]) for scene in scenes)


def _in_mm3(scenes: Sequence[Mapping[str, Any]], column: str) -> float:
    """What a column of the scenes holds in voxels or in units of lumen as a volume
    over all scenes, mm^3 times the unit of the column: each scene with the volume of
    its own voxels, which differs between presets."""
    return sum(int(scene[column]) * _voxel_mm3(scene) for scene in scenes)


def _of_the_rule(closed: _Closed) -> str:
    """What a README says of the rule that draws a tube: the sample lines of every
    preset of the run, the step along depth, how near the lumen of a bed is to the
    volume of its tubes, and how a thin lumen along the beam is counted on every pitch
    of the run. Its numbers are those of the rows, of constants and of
    ``tubes.lines_inside``."""
    scenes = _scenes_by_preset(closed)
    patterns = {
        name: (float(of_preset[0]["pitch_um"]), int(of_preset[0]["lines"]))
        for name, of_preset in scenes.items()
    }
    by_lines = _grouped({name: count for name, (_, count) in patterns.items()})
    lines = "; ".join(
        f"{count} x {count}"
        + ("" if number else " lines an A-scan")
        + f" for {_joined(names)}"
        for number, (count, names) in enumerate(by_lines.items())
    )
    per_um = {count: _UNITS / (count * count * _DEPTH_UM) for count in by_lines}
    if len(per_um) == 1:
        step = f"1/{next(iter(per_um.values())):g} um"
    else:
        step = " and of ".join(
            f"1/{steps:g} um with {count} x {count} lines" for count, steps in per_um.items()
        )
    thin = truth.THIN_LUMEN_UM
    area = math.pi * (thin / 2.0) * (thin / 2.0)
    counted = []
    for pitch_um, count in _grouped(patterns):
        least, most = tubes.lines_inside(thin, pitch_um)
        square = (pitch_um / count) * (pitch_um / count)
        counted.append((pitch_um, least * square / area, most * square / area))
    if len(counted) == 1:
        shares = f"{counted[0][1]:.2f} to {counted[0][2]:.2f} of its volume by"
    else:
        shares = (
            _joined(
                [
                    f"{least:.2f} to {most:.2f} "
                    + ("" if number else "of its volume ")
                    + f"on A-scans {pitch_um:g} um apart"
                    for number, (pitch_um, least, most) in enumerate(counted)
                ],
                "",
            )
            + ", by"
        )
    return (
        "A piece of vessel is every point within its lumen radius of the straight line "
        "between its two nodes; the lumen is the union of the pieces. `lumen` over "
        f"{_UNITS} is the part of a voxel's sample lines along the beam that lies in "
        f"lumen ({lines}): exact along depth to one step of {step}, sampled across. By "
        "the tests of the package the lumen of a bed is the volume of the union of its "
        f"tubes within {100.0 * truth.VOLUME_TOLERANCE:g} %. One vessel is not counted "
        f"so closely: a lumen of {thin:g} um that runs along the beam is counted by "
        f"whole sample lines, as {shares} where it stands between them. `centreline` "
        "marks every vessel wherever it stands."
    )


def _of_the_depth_axes(closed: _Closed) -> str:
    """What a README says of the depth axes of its scenes: how many have the standard
    axis, and for those that leave it the cells of each axis and where it begins, from
    the rows of the scenes. A data set of one scene is said to have one, and no others
    are named where there are none."""
    standard_axis = (truth.FIRST_CELL, truth.CELLS)
    axes = [(int(scene["first_cell"]), int(scene["cells"])) for scene in closed.scenes]
    standard, of_all = axes.count(standard_axis), len(axes)
    the_standard = (
        f"the standard depth axis of {truth.CELLS} cells from "
        f"{-truth.FIRST_CELL * _DEPTH_UM:g} um above the inner limiting membrane"
    )
    counted = (
        f"{standard:,} of {_counted(of_all, 'scene')} "
        + ("has" if standard == 1 else "have")
        + f" {the_standard}."
    )
    if standard == of_all:
        return counted
    others = sorted(set(axes) - {standard_axis}, key=lambda axis: (axis[1], axis[0]))
    grown = _joined(
        [
            f"{cells} cells from {-first * _DEPTH_UM:g} um above that membrane"
            + (f" ({_counted(axes.count((first, cells)), 'scene')})" if others[1:] else "")
            for first, cells in others
        ],
        "",
    )
    in_blocks = f"in blocks of {truth.BLOCK_CELLS} above or below it: {grown}."
    if of_all == 1:
        said = (
            f"The one scene of this data set has more cells than {the_standard}, {in_blocks}"
        )
    elif not standard:
        said = (
            f"None of the {_counted(of_all, 'scene')} has {the_standard}. They have more "
            f"cells, {in_blocks}"
        )
    else:
        rest = "The other has" if of_all - standard == 1 else "The others have"
        said = f"{counted} {rest} more cells, {in_blocks}"
    return (
        f"{said} `first_cell` and `cells` of a file and of the row of its scene say its axis."
    )


def _of_the_grid(closed: _Closed) -> str:
    """What a README says of the grid of a volume: its axes, the voxel of every preset
    of the run, what gives the place of a voxel, and the depth axes of the scenes."""
    scenes = _scenes_by_preset(closed)
    by_pitch = _grouped(
        {name: float(of_preset[0]["pitch_um"]) for name, of_preset in scenes.items()}
    )
    voxels = "; ".join(
        f"{pitch_um:g} x {pitch_um:g} x {_DEPTH_UM:g} um for {_joined(names)}"
        for pitch_um, names in by_pitch.items()
    )
    axis = _of_the_depth_axes(closed)
    return (
        "A volume has the axes (depth, row, column). A voxel is one A-scan wide and "
        f"{_DEPTH_UM:g} um deep: {voxels}. `origin_mm` and `step_mm` of a file give the "
        "place of every voxel in the frame of the network, also for an eye that is "
        "written as a left eye, whose volumes are flipped as its pictures are; the "
        "files of a network are never flipped. For a place on a face between two "
        f"voxels the lines below may give either of the two. {axis}"
    )


def _of_the_hard_label(closed: _Closed) -> str:
    """What a README says of the hard label: its rule, how much of the lumen volume it
    holds, how much volume its voxels have, and how many voxels on a centre line are
    less than half lumen. A volume is summed with the voxel of every scene."""
    scenes = closed.scenes
    lumen = _in_mm3(scenes, "lumen_units") / _UNITS
    said = (
        "`vessel` is the hard label of this data set: 1 where a voxel is at least half "
        "lumen or the centre line of a vessel passes through it."
    )
    if lumen > 0.0:
        held = _in_mm3(scenes, "lumen_units_in_vessel") / _UNITS
        said += (
            f" Here it holds {100.0 * held / lumen:.1f} % of the lumen volume, and its "
            f"voxels together have {_in_mm3(scenes, 'voxels_vessel') / lumen:.2f} times "
            "the lumen volume: a count of `vessel` voxels is not a volume."
        )
    else:
        said += " Here no voxel holds lumen. A count of `vessel` voxels is not a volume."
    on_a_line = _summed(scenes, "voxels_centreline")
    if on_a_line:
        below = _summed(scenes, "centreline_voxels_below_half")
        said += (
            f" {100.0 * below / on_a_line:.1f} % of the voxels on a centre line are "
            "less than half lumen."
        )
    return said + " Any other threshold on `lumen` is a rule of your own."


def _of_the_widest(closed: _Closed) -> str:
    """What a README says of a voxel that several vessels claim, and of what a sum over
    the voxels of a bed is not; where a network was built with side trees, that their
    pieces carry the label of the superficial bed as well."""
    two_kinds = _summed(closed.scenes, "voxels_two_kinds")
    both = _summed(closed.scenes, "voxels_artery_and_vein")
    return (
        "Where several vessels have lumen in a voxel the widest has its `piece`, "
        "`kind`, `bed` and `calibre_um`, and `kinds` and `beds` name them all: "
        f"{_counted(two_kinds, 'voxel')} {'holds' if two_kinds == 1 else 'hold'} two "
        f"kinds, {both:,} of them an artery and a vein. A sum of `lumen` over the "
        "voxels of one bed is therefore not the volume of that bed. The volume and the "
        "length of every bed and kind, each drawn by itself, are columns of "
        f"`{_SCENES}`. Bed {interchange.SUPERFICIAL} is not the superficial capillaries "
        f"alone: every drawn artery and vein has bed {interchange.SUPERFICIAL}, "
        "wherever it lies."
        + (
            " So has every piece of a side tree."
            if _scenes_with_side_trees(closed)[0]
            else ""
        )
    )


_NOT_A_PICTURE = (
    "The truth volume is geometry. It is no picture of a device and no volume that a "
    "device could deliver: it has no signal, no noise, no tail under a vessel, no blur "
    "of a beam and no motion, and no scan was read to make it. This data set holds no "
    "angiography volume; its pictures are en face projections of slabs."
)
_FLAT_AT_ITS_TOP = (
    "It is flat at its top: depth is counted from the inner limiting membrane of the "
    "model at each A-scan. A real retina is curved, and a real volume is not flattened "
    "so."
)
_LUMEN_AND_NOTHING_ELSE = (
    "It is lumen and nothing else: no vessel wall, no tissue and no capillary that the "
    "network does not have. It is no model of the nerve head: the vessels that a "
    "network has there are tubes as any others, and the truth draws them where they "
    "lie, also where they lie through each other; a label about the disc is not to be "
    "used as the truth of an eye there. It is the truth of a simulated eye, not a "
    "grading: no person labelled a voxel, and nobody has held it against a real volume."
)
_SHOWN_IS_A_MASK = (
    "`shown` is a mask to lay on the truth, not a label and not a part of the lumen: "
    "the beam is wider than a capillary, so it is also 1 beside a vessel. It is "
    "computed from the instrument's cells. By the rule of the instrument an A-scan "
    "sees no more looks of blood than `looks_max` of its preset, so a scan shows the "
    "upper part of a column of lumen that holds more: laid on the truth as a mask, "
    "`shown` takes the lower part of every wide vessel. It does not say that a vessel "
    "stands out from the noise or from a tail, and a dark line or a shadow that only "
    "dims a vessel does not change it. `bed` is a label of the network and not a slab "
    f"of a device; `slab_first_<slab>` and `slab_end_<slab>` of `{_CELLS}/` say which "
    "depth cells a picture reads."
)
_SPLIT_BY_EYE = (
    "Split by eye. Two scenes of one eye show the same vessels, whatever their field "
    "or preset."
)


def _of_the_cells(closed: _Closed) -> str:
    """What a README says of the other rule by which the pictures are drawn: where the
    truth and the cells of the instrument part, in voxels of the run, and what of the
    cells is the lumen label of a slab, for a scan that did not move or, where the data
    set has none that its lines could take, for one that did."""
    scenes = closed.scenes
    truth_only = _summed(scenes, "voxels_truth_only")
    cells_only = _summed(scenes, "voxels_cells_only")
    one_pixel = sum(int(scene["pixels"]) == int(scene["a_scans"]) for scene in scenes)
    here = f"({one_pixel:,} of {_counted(len(scenes), 'scene')} here)"
    full, mean = raster.COVER_FULL, f"the {_FINE_PIXELS} fine pixels of each A-scan"
    _, still = _scan_of_the_lines(closed)
    if still:
        of_a_slab = (
            "For a scan that did not move, of a scene whose pictures have one pixel an "
            f"A-scan {here}, the largest `cover` over the cells of a slab, over {full} "
            f"and averaged over {mean}, is the label `lumen_<slab>`"
        )
    else:
        of_a_slab = (
            f"For a scene whose pictures have one pixel an A-scan {here}, the largest "
            "`cover` over the cells of a slab, taken for every A-scan where `shift_px` "
            f"says that it read, over {full} and averaged over {mean} and over the "
            "volumes of the scan, is the label `lumen_<slab>`"
        )
    return (
        "The pictures of the same scene are drawn by another rule. The instrument "
        f"draws every piece as a level tube (`{_CELLS}/`), so a steep vessel is "
        "shorter in depth in what the pictures are made of than in the truth. Here "
        f"{_counted(truth_only, 'voxel')} {'holds' if truth_only == 1 else 'hold'} "
        f"lumen and no cover, and {cells_only:,} cover and no lumen. {of_a_slab} "
        f"(the {'line' if still else 'lines that make'} `label` below; in an eye that is "
        f"written as a left eye the {'line gives' if still else 'lines give'} the label "
        f"within {_LEFT_LABEL_WITHIN}, because {'it takes' if still else 'they take'} the "
        "mean of the fine pixels of a row in the other order). A projection of `lumen` is "
        "not."
    )


def _units_in_both(closed: _Closed) -> str:
    """How many units of lumen of a run lie in an artery and in a vein at once, as a
    README says it. A unit is a part of a voxel, so units are summed over scenes whose
    voxels have one size only: a run whose presets have A-scans at several distances
    gets a count for each distance."""
    scenes = _scenes_by_preset(closed)
    by_pitch = _grouped(
        {name: float(of_preset[0]["pitch_um"]) for name, of_preset in scenes.items()}
    )
    counts = [
        _summed(
            [scene for name in names for scene in scenes[name]],
            "lumen_units_artery_and_vein",
        )
        for names in by_pitch.values()
    ]
    if len(counts) <= 1:
        return f"{sum(counts):,} units of lumen lie"
    of_each = [
        f"{count:,} "
        + ("" if number else "units of lumen ")
        + f"on A-scans {pitch_um:g} um apart"
        for number, (pitch_um, count) in enumerate(zip(by_pitch, counts))
    ]
    return f"{_joined(of_each, '')} lie"


def _first_layer_below(surface: str) -> int:
    """The first ``layer`` of a truth file below a surface of the layer file: a voxel is
    in layer n when n of the surfaces lie at or above its centre."""
    return interchange.SURFACES.index(surface) + 1


def _of_the_layers(closed: _Closed) -> str:
    """What a README says of the voxels with lumen that lie in layers in which their
    vessels do not belong, each voxel with the vessel that has it: the bed of the nerve
    fibre layer below that layer, the vessels of the superficial bed that are not drawn
    below the inner plexiform layer, the drawn arteries and veins below the inner
    nuclear layer, the vessels between beds outside the inner retina, and all lumen
    below the outer plexiform layer and at or below the surface of the pigment
    epithelium. The counts are those of the rows of the scenes, over all of them."""
    layers = len(interchange.SURFACES) + 1
    held = [[0] * layers for _ in range(1 + len(_BEDS))]
    for scene in closed.scenes:
        of_scene = json.loads(scene["voxels_drawn_and_beds_by_layer"])
        for group, in_layers in enumerate(of_scene):
            for layer, voxels in enumerate(in_layers):
                held[group][layer] += int(voxels)
    drawn, of_bed = held[0], held[1:]
    fibres, superficial = of_bed[interchange.NFL_BED], of_bed[interchange.SUPERFICIAL]
    between = of_bed[interchange.CONNECTING]
    nfl, ipl, inl, opl, rpe = (
        _first_layer_below(surface)
        for surface in ("z_nfl_gcl", "z_ipl_inl", "z_inl_opl", "z_opl_onl", "z_rpe")
    )
    by_layer = [sum(group[layer] for group in held) for layer in range(layers)]
    return (
        "Counted in voxels, each with the vessel that has it (`piece`; "
        f"`voxels_drawn_and_beds_by_layer` of `{_SCENES}`): below the nerve fibre layer "
        f"(`layer` {nfl} and more), {sum(fibres[nfl:]):,} of the {sum(fibres):,} voxels "
        "of the bed of that layer; below the inner plexiform layer (`layer` "
        f"{ipl} and more), {sum(superficial[ipl:]):,} of the {sum(superficial):,} voxels "
        f"of the vessels of bed {interchange.SUPERFICIAL} that are not drawn; below the "
        f"inner nuclear layer (`layer` {inl} and more), {sum(drawn[inl:]):,} of the "
        f"{sum(drawn):,} voxels of the drawn arteries and veins; outside the inner "
        f"retina (`layer` 0, or {opl} and more), {between[0] + sum(between[opl:]):,} of "
        f"the {sum(between):,} voxels of the vessels between beds; and below the outer "
        f"plexiform layer (`layer` {opl} and more), where a retina has no vessel, "
        f"{sum(by_layer[opl:]):,} of the {sum(by_layer):,} voxels with lumen, "
        f"{sum(by_layer[rpe:]):,} of them at or below `z_rpe`, the surface of the "
        f"pigment epithelium (`layer` {rpe} and more)."
    )


def _of_vessels_through_each_other(closed: _Closed) -> str:
    """What a README says of the vessels that lie through each other and are no artery
    with a vein: the pairs of pieces that cross with their lumens through each other
    and the length of the vessels that are not drawn inside the lumen of a drawn one,
    over the rows of the scenes, and what neither counts; where a network was built
    with side trees, how the counts of the faults read a side tree."""
    pairs = _summed(closed.scenes, "pairs_through_each_other")
    inside = sum(float(scene["length_mm_in_drawn_lumen"]) for scene in closed.scenes)
    return (
        "Vessels lie through each other as well: pieces without a node in common cross "
        "in a field with their lumens through each other where their axes cross, "
        f"whatever their kinds, in {_counted(pairs, 'pair')} "
        "(`pairs_through_each_other`), and the vessels that are not drawn lie inside "
        f"the lumen of a drawn artery or vein over {inside:,.2f} mm "
        "(`length_mm_in_drawn_lumen`), not counting the first stretch of a vessel that "
        "leaves a drawn one. Two vessels that run inside each other without their axes "
        "crossing are not counted where neither is drawn and they are not an artery "
        "and a vein."
        + (
            " In these counts a side tree is an artery or a vein that is not drawn, and "
            "its first stretch is not counted inside the drawn vessel that it leaves."
            if _scenes_with_side_trees(closed)[0]
            else ""
        )
    )


def _of_the_faults(closed: _Closed) -> list[str]:
    """What a README says of the faults of depth of the eyes: the lumen that lies in
    an artery and in a vein at once, a table of where the lumen of every bed, drawn by
    itself, lies among the layers, in per cent of the bed, the voxels that lie in
    layers in which their vessels do not belong, and the vessels that lie through each
    other. A volume is summed with the voxel of every scene, and units of lumen are
    counted for every size of voxel by itself."""
    scenes = closed.scenes
    both = _in_mm3(scenes, "lumen_units_artery_and_vein") / _UNITS
    of_either = sum(
        float(scene["lumen_mm3_artery"]) + float(scene["lumen_mm3_vein"]) for scene in scenes
    )
    share = ""
    if of_either > both:
        share = (
            f" ({100.0 * both / (of_either - both):.2f} % of the lumen of arteries and "
            "veins)"
        )
    layers = truth.VOLUMES[_TRUTHS]["layer"]["codes"]
    by_bed = [[0.0] * len(layers) for _ in _BEDS]
    for scene in scenes:
        for bed, in_layers in enumerate(json.loads(scene["lumen_units_by_bed_and_layer"])):
            for layer, units in enumerate(in_layers):
                by_bed[bed][layer] += units * _voxel_mm3(scene)
    table = [
        "| Bed | " + " | ".join(f"Layer {layer}" for layer, _ in layers) + " |",
        "|---|" + "---|" * len(layers),
    ]
    for (bed, name), in_layers in zip(truth.VOLUMES[_TRUTHS]["bed"]["codes"], by_bed):
        of_bed = sum(in_layers)
        cells = [f"{100.0 * part / of_bed:.1f}" if of_bed else "-" for part in in_layers]
        table.append(f"| {bed} {name} | " + " | ".join(cells) + " |")
    return [
        *_wrapped(
            "The eyes have faults of depth, and the truth shows them as they are; none "
            f"is mended. Here {_units_in_both(closed)} in an artery and in a vein at once"
            + share
            + ", and the lumen of each bed lies among the layers as follows, in per "
            "cent of the bed:"
        ),
        "",
        *table,
        "",
        *_wrapped(
            "A layer is numbered as `layer` of a truth file numbers it: "
            + "; ".join(f"{layer} {meaning}" for layer, meaning in layers)
            + ". Every row holds the capillaries, the arterioles and the venules that "
            f"carry the label of its bed, and the row of bed {interchange.SUPERFICIAL} "
            "holds every drawn artery and vein as well."
        ),
        "",
        *_wrapped(_of_the_layers(closed)),
        "",
        *_wrapped(_of_vessels_through_each_other(closed)),
    ]


def _of_the_crossings(closed: _Closed) -> str:
    """What a README says of the table of the crossings, in counts of its rows. Where
    two axes have one depth at a crossing, it says in how many: the artery is then on
    top in fewer crossings than are neither without pieces nor under a vein."""
    listed = _summed(closed.scenes, "crossings")
    not_listed = "no crossing of a capillary is listed"
    if _scenes_with_side_trees(closed)[0]:
        not_listed = "no crossing of a capillary and none of a side tree is listed"
    if not listed:
        return (
            f"`{_CROSSINGS}` lists the places where a drawn artery crosses a drawn vein "
            "in a field, with which of the two is on top in the volume "
            f"(`artery_above`) and the order that the eye planned (`artery_on_top`); "
            f"{not_listed}. The networks of this data set list no such place in a field."
        )
    above = _summed(closed.scenes, "crossings_artery_above")
    other = _summed(closed.scenes, "crossings_order_not_as_planned")
    overlap = _summed(closed.scenes, "crossings_lumens_overlap")
    without = _summed(closed.scenes, "crossings_without_pieces")
    level = _summed(closed.scenes, "crossings_at_one_depth")
    at_one_depth = ""
    if level:
        at_one_depth = (
            f" In {level:,} of the crossings with pieces the two axes have one depth and "
            "neither vessel is on top (`artery_above` -1); where it is 0, the vein is."
        )
    return (
        f"`{_CROSSINGS}` lists the {_counted(listed, 'place')} where a drawn artery "
        f"crosses a drawn vein in a field; {not_listed}. "
        "`artery_above` says which of the two is on top in the volume: the artery in "
        f"{above:,}. `artery_on_top` is the order that the eye planned; the two differ "
        f"in {_counted(other, 'crossing')}, at the crossing point the two lumens lie "
        f"through each other along depth in {overlap:,} (`gap_um` below 0), and for "
        f"{without:,} no two pieces were found.{at_one_depth} Lumens that lie through "
        "each other beside a crossing point are not counted here: the lumen that an "
        "artery and a vein both hold is counted above, wherever it lies."
    )


def _of_what_was_shown(closed: _Closed) -> str:
    """What a README says of what a scan could show: what the mask is, how many scans
    did not move and what holds for them, for how many presets a pixel lies over a
    voxel, and how many A-scans of the scans that moved read another place."""
    rows = closed.rows
    still = sum(int(row["a_scans_displaced"]) == 0 for row in rows)
    exports = {
        name: int(of_device["fields"]["export_pixels"]) == int(of_device["fields"]["a_scans"])
        for name, of_device in closed.settings["presets"].items()
    }
    one_pixel, presets = sum(exports.values()), len(exports)
    in_mm = (
        "a pixel and a voxel meet in millimetres, by the lines for a pixel and for a voxel"
    )
    if one_pixel == presets:
        over = (
            "and pixel (i, j) of a picture lies over it, because the pictures of "
            "every preset of this run have one pixel an A-scan."
        )
    elif one_pixel:
        over = (
            f"and for the {one_pixel:,} of {presets:,} presets of this run whose "
            "pictures have one pixel an A-scan, pixel (i, j) of a picture lies over "
            f"it; for the others {in_mm}."
        )
    else:
        over = (
            "and no pixel (i, j) of a picture lies over it: the pictures of every "
            f"preset of this run have another number of pixels than A-scans, and {in_mm}."
        )
    if still:
        counted = (
            f"{still:,} of {_counted(len(rows), 'scan')} did not move: for "
            + ("it" if still == 1 else "them")
            + f" voxel (k, i, j) of `shown` is voxel (k, i, j) of the truth, {over}"
        )
    else:
        every_one = (
            "The one scan of this data set"
            if len(rows) == 1
            else f"Every one of the {_counted(len(rows), 'scan')}"
        )
        fine = FINE_PER_A_SCAN
        counted = (
            f"{every_one} moved, so what a picture shows does not lie under it in the "
            "truth. Voxel (k, i, j) of `shown` is that of the A-scan in row i and column j "
            f"where it stands in the picture, {over} In a volume of the scan that A-scan "
            f"read the eye in row i - y / {fine} and column j + x / {fine} of the truth, to "
            "the nearest A-scan, with x and y the two numbers that `shift_px` holds for it."
        )
    not_in_a_file = (
        "the truth as such a scan read it is in no file, and `truth.volume` of the "
        "package draws it from the shifts; for an eye that is written as a left eye the "
        "arrays of the file are turned back with `truth.flipped` before the truth is "
        "drawn from their shifts, and what is drawn is turned with it to lie under them."
    )
    if still < len(rows):
        beside = _summed(rows, "a_scans_beside_field")
        those = "the scan" if len(rows) - still == 1 else "the scans"
        moved = (
            f"In {those} that moved {_summed(rows, 'a_scans_displaced'):,} A-scans "
            f"read another place (`shift_px`), {beside:,} of them beside the field, "
            f"which no file holds; {not_in_a_file}"
        )
    else:
        moved = (
            "No scan of this data set moved. Of a scan that moves, `shift_px` says "
            f"where every A-scan read; {not_in_a_file}"
        )
    return (
        f"`{_SHOWN}/<id>.npz` says for every voxel whether the scan could have shown "
        "flow there: whether an A-scan read a signal above 0 in that depth cell before "
        "any noise, in a volume that left some of it. It is 0 in a B-scan that a blink "
        f"took, unless a second volume read the place. {counted} {moved}"
    )


def _scan_of_the_lines(closed: _Closed) -> tuple[Mapping[str, Any], bool]:
    """The scan that the lines of code of a README take, and whether they take it for one
    that did not move: the first scan of the table that did not move, among those of the
    scenes whose pictures have one pixel an A-scan; where the data set has none, the
    first scan of such a scene; and where it has no such scene, its first scan."""
    one_pixel = {
        scene["scene"]
        for scene in closed.scenes
        if int(scene["pixels"]) == int(scene["a_scans"])
    }
    of_those = [row for row in closed.rows if row["scene"] in one_pixel]
    still = [row for row in of_those if int(row["a_scans_displaced"]) == 0]
    if still:
        return still[0], True
    return (of_those or closed.rows)[0], False


def _lines_on_the_truth(closed: _Closed) -> list[str]:
    """The lines of code of a README that read the truth in depth with numpy and
    pandas. First what needs no scan: a truth file with its share, its hard label and
    its lumen volume, the digest of the file, the place of a voxel and the voxel of
    every node, the strand of a voxel, and the crossings of the scene with what the
    volume holds in the A-scan of each. Then the lumen label of a slab of one scan from
    the cells of its scene, and what that scan could not have shown: of a scan that did
    not move, where the data set has one of a scene whose pictures have one pixel an
    A-scan (:func:`_lines_on_a_still_scan`), and else of one whose A-scans are read
    through their shifts (:func:`_lines_through_the_shifts`). The slab is the first slab
    of the preset of that scan (:func:`_scan_of_the_lines`)."""
    picked, still = _scan_of_the_lines(closed)
    slab = closed.settings["presets"][picked["preset"]]["slabs"][0]
    kinds = ", ".join(f"{kind} {name}" for kind, name in interchange.KIND_NAMES.items())
    bits = ", ".join(
        f"{bit} {name}" for bit, name in truth.VOLUMES[_TRUTHS]["kinds"]["codes"]
    )
    k, i, j = _A_VOXEL
    code = [
        "import hashlib",
        "",
        "import numpy as np",
        "import pandas as pd",
        "",
        f'scenes = pd.read_parquet("{_SCENES}")',
        'scene = scenes.iloc[0]["scene"]',
        f'truth = np.load(f"{_TRUTHS}/{{scene}}.npz")',
        f'share = truth["lumen"] / {_UNITS}.0',
        'vessel = truth["vessel"] > 0',
        f"# 0 none, or a centre line without lumen; {kinds}",
        'classes = np.where(vessel, truth["kind"], 0)',
        f'lumen_mm3 = truth["lumen"].sum(dtype=np.int64) / {_UNITS}.0'
        ' * abs(np.prod(truth["step_mm"]))',
        "",
        "digest = hashlib.sha256()",
        "for name in sorted(truth.files):",
        "    array = np.ascontiguousarray(truth[name])",
        '    digest.update(f"{name} {array.dtype.str} {array.shape}\\n".encode())',
        "    digest.update(array.tobytes())",
        'same = digest.hexdigest() == scenes.iloc[0]["truth_sha256"]',
        "",
        'origin, step = truth["origin_mm"], truth["step_mm"]'
        "  # depth, y, x: the order of the axes",
        f"k, i, j = {k}, {i}, {j}",
        "depth_mm, y_mm, x_mm = origin + np.array([k, i, j]) * step",
        f'nodes = pd.read_parquet(f"{_NETWORKS}/{{scene}}_nodes.parquet")',
        'places = nodes[["depth", "y", "x"]].to_numpy()',
        "voxels = np.floor((places - origin) / step + 0.5).astype(int)"
        "  # one (k, i, j) per node",
        "# a network holds field and margin: keep the nodes that lie in the volume",
        'in_volume = ((voxels >= 0) & (voxels < truth["lumen"].shape)).all(axis=1)',
        "voxels = voxels[in_volume]",
        "",
        f'segments = pd.read_parquet(f"{_NETWORKS}/{{scene}}_segments.parquet")',
        'piece = truth["piece"]',
        'strand = np.where(piece >= 0, segments["strand"].to_numpy()[piece], -1)',
        "",
        f'crossings = pd.read_parquet("{_CROSSINGS}")',
        'here = crossings[crossings["scene"] == scene]  # the crossings of this scene',
        f"# the kinds with lumen along depth in the A-scan of each: bits {bits}",
        'kinds_there = truth["kinds"][:, here["row"].to_numpy(), here["column"].to_numpy()]',
        "",
        f'scans = pd.read_parquet("{_SCANS}")',
        *(
            _lines_on_a_still_scan(slab)
            if still
            else _lines_through_the_shifts(closed, picked, slab)
        ),
    ]
    return [f"    {line}" if line else "" for line in code]


def _lines_on_a_still_scan(slab: str) -> list[str]:
    """The lines of code of a README for a scan that did not move: the first of the table
    among those of the scenes whose pictures have one pixel an A-scan, the lumen label of
    a slab from the cells of its scene, and what that scan could not have shown."""
    fine, full = FINE_PER_A_SCAN, raster.COVER_FULL
    return [
        'one_pixel_an_a_scan = scenes[scenes["pixels"] == scenes["a_scans"]]["scene"]',
        'of_those = scans[scans["scene"].isin(one_pixel_an_a_scan)]',
        'still = of_those[of_those["a_scans_displaced"] == 0]',
        "scan = still.iloc[0]  # the first scan that did not move",
        'scene = scan["scene"]',
        f'truth = np.load(f"{_TRUTHS}/{{scene}}.npz")',
        'vessel = truth["vessel"] > 0',
        f'cells = np.load(f"{_CELLS}/{{scene}}.npz")',
        'cover = cells["cover"]',
        f'slab = "{slab}"',
        "depth = np.arange(cover.shape[0])[:, None, None]",
        'in_slab = (depth >= cells[f"slab_first_{slab}"]) & (depth < cells[f"slab_end_{slab}"])',
        f"in_slab = np.repeat(np.repeat(in_slab, {fine}, axis=1), {fine}, axis=2)",
        "fine = np.where(in_slab, cover, 0).max(axis=0)",
        f"a = fine.shape[0] // {fine}",
        f"label = (fine.astype(np.float32) / np.float32({full}))"
        f".reshape(a, {fine}, a, {fine}).mean(axis=(1, 3))",
        f"cover_a_scans = cover.reshape(cover.shape[0], a, {fine}, a, {fine})"
        ".sum(axis=(2, 4), dtype=np.uint16)",
        "",
        f'shown = np.load(f"{_SHOWN}/{{scan[\'id\']}}.npz")["shown"] > 0',
        "not_shown = vessel & ~shown  # vessel that this scan could not have shown",
    ]


def _lines_through_the_shifts(
    closed: _Closed, picked: Mapping[str, Any], slab: str
) -> list[str]:
    """The lines of code of a README for a scan that moved, the scan ``picked``: the
    lumen label of a slab from the cells of its scene, each A-scan read where its shift
    says in every volume, with the A-scans that read inside the field; the A-scan of the
    truth over which each of them read in the first volume, with the hard label there;
    and what of that the scan could not have shown. They hold for a scan that did not
    move as well, whose shifts are 0."""
    fine, full = FINE_PER_A_SCAN, raster.COVER_FULL
    scene = next(one for one in closed.scenes if one["scene"] == picked["scene"])
    pick = ["scan = scans.iloc[0]  # the first scan"]
    if int(scene["pixels"]) == int(scene["a_scans"]):
        pick = [
            'one_pixel_an_a_scan = scenes[scenes["pixels"] == scenes["a_scans"]]["scene"]',
            'of_those = scans[scans["scene"].isin(one_pixel_an_a_scan)]',
            "scan = of_those.iloc[0]  # the first of them; each of them moved",
        ]
    return [
        *pick,
        'scene = scan["scene"]',
        f'truth = np.load(f"{_TRUTHS}/{{scene}}.npz")',
        'vessel = truth["vessel"] > 0',
        f'cells = np.load(f"{_CELLS}/{{scene}}.npz")',
        'cover = cells["cover"]',
        f'slab = "{slab}"',
        "depth = np.arange(cover.shape[0])[:, None, None]",
        'in_slab = (depth >= cells[f"slab_first_{slab}"]) & (depth < cells[f"slab_end_{slab}"])',
        f"in_slab = np.repeat(np.repeat(in_slab, {fine}, axis=1), {fine}, axis=2)",
        "",
        f"of_scan = np.load(f\"{_SHOWN}/{{scan['id']}}.npz\")",
        "# how far every A-scan read from its place: (volume, row, column, 2), x and y",
        'shift_px = of_scan["shift_px"].astype(int)',
        "volumes, a = shift_px.shape[:2]",
        f"own = np.arange({fine} * a)  # the fine rows, and the fine columns, of the field",
        "label, inside = np.zeros((a, a)), np.ones((a, a), bool)",
        f"for of_volume in np.repeat(np.repeat(shift_px, {fine}, axis=1), {fine}, axis=2):",
        "    fine_row = own[:, None] - of_volume[..., 1]",
        "    fine_column = own[None, :] + of_volume[..., 0]",
        "    held = (fine_row >= 0) & (fine_row <= own[-1])",
        "    held &= (fine_column >= 0) & (fine_column <= own[-1])",
        "    read = cover[:, fine_row.clip(0, own[-1]), fine_column.clip(0, own[-1])]",
        f"    fine = ((read * in_slab).max(axis=0) * held).reshape(a, {fine}, a, {fine})",
        f"    label += fine.mean(axis=(1, 3)) / {full}.0 / volumes",
        f"    inside &= held.reshape(a, {fine}, a, {fine}).all(axis=(1, 3))",
        "",
        "# the A-scan of the truth over which every A-scan read in the first volume",
        f"middle = {fine} * np.arange(a) + {fine // 2}",
        f"row = (middle[:, None] - shift_px[0, ..., 1]) // {fine}",
        f"column = (middle[None, :] + shift_px[0, ..., 0]) // {fine}",
        "in_field = (row >= 0) & (row < a) & (column >= 0) & (column < a)",
        "vessel_read = vessel[:, row.clip(0, a - 1), column.clip(0, a - 1)] & in_field",
        'shown = of_scan["shown"] > 0',
        "not_shown = vessel_read & ~shown  # vessel that this scan could not have shown",
    ]


def _lines_on_a_scan_that_moved() -> list[str]:
    """The lines of code of a README that read where the A-scans of a scan that moved
    read, with numpy and pandas, and run by themselves: the first scan of the table that
    moved, the arrays of its file, the first fine column and the first fine row that
    every A-scan read in every volume, and the A-scans that read another place, and
    beside the field, in a volume. A README has them where a scan of its data set
    moved."""
    code = [
        "import numpy as np",
        "import pandas as pd",
        "",
        f'scans = pd.read_parquet("{_SCANS}")',
        'moved = scans[scans["a_scans_displaced"] > 0].iloc[0]  # the first scan that moved',
        f"of_scan = dict(np.load(f\"{_SHOWN}/{{moved['id']}}.npz\"))",
        'shift_px = of_scan["shift_px"]  # (volume, row, column, 2): x and y, fine pixels',
        f"own = {FINE_PER_A_SCAN} * np.arange(shift_px.shape[1])"
        "  # the first fine pixel of every A-scan",
        "fine_columns = own[None, None, :] + shift_px[..., 0]  # the first that each read",
        "fine_rows = own[None, :, None] - shift_px[..., 1]",
        "displaced = (shift_px != 0).any(axis=(0, 3))  # read another place in a volume",
        "off = (fine_columns < 0) | (fine_columns > own[-1]) | (fine_rows < 0)"
        " | (fine_rows > own[-1])",
        "beside = off.any(axis=0)  # read beside the field in a volume",
    ]
    return [f"    {line}" if line else "" for line in code]


def _lines_on_the_truth_as_read() -> list[str]:
    """The lines of code of a README that draw the truth as a scan that moved read it,
    with the package, from the four files of the network of its scene. They go on from
    the lines on a scan that moved: the row of the scene of that scan, its network, the
    arrays of the file of the scan in the frame of the eye, turned back with
    ``truth.flipped`` for an eye that is written as a left eye, the truth as the first
    volume of the scan read it, and that truth turned to lie under the arrays of the
    file. The two functions of the package are imported by their names: the lines that
    read a truth file call that file ``truth``, and whoever runs the blocks one after
    the other keeps it."""
    code = [
        "from vivarium_eye_vessels.octa.truth import flipped, volume",
        "from vivarium_eye_vessels.retina import interchange",
        "",
        f'scenes = pd.read_parquet("{_SCENES}")',
        'row = scenes[scenes["scene"] == moved["scene"]].iloc[0]  # the row of its scene',
        f"network = interchange.load(f\"{_NETWORKS}/{{row['scene']}}\")  # its four files",
        'centre = (row["centre_x_mm"], row["centre_y_mm"])',
        "# the shifts in the frame of the eye: turned back where it is written as a left eye",
        'of_eye = flipped(of_scan) if row["mirrored"] else of_scan',
        'shifts = of_eye["shift_px"][0]  # of the first volume',
        'as_read = volume(*network, centre, row["field_mm"], row["a_scans"], shifts)',
        'if row["mirrored"]:',
        "    as_read = flipped(as_read)  # turned to lie under the arrays of the file",
    ]
    return [f"    {line}" if line else "" for line in code]


def _of_the_largest_array(closed: _Closed) -> str:
    """What a README says of the largest array of a scene when it is unpacked: the
    cover of its cells, with its size for the scene of the run that has the most fine
    pixels in depth, from the rows of the scenes, and how many arrays of that size the
    lines that make the label of a slab hold."""
    _, still = _scan_of_the_lines(closed)
    cells, a_scans = max(
        ((int(scene["cells"]), int(scene["a_scans"])) for scene in closed.scenes),
        key=lambda axes: axes[0] * axes[1] * axes[1],
    )
    megabytes = cells * _FINE_PIXELS * a_scans * a_scans / 1e6
    return (
        "Unpacked, the largest array of a scene is `cover` of its cells file, a byte "
        f"for each of the {_FINE_PIXELS} fine pixels of a voxel: {megabytes:,.1f} MB "
        f"(millions of bytes) at the most here, for {cells} depth cells on "
        f"{a_scans:,} A-scans a side, and the lines that make `label` hold it with "
        f"{'two' if still else 'three'} more arrays of that size."
    )


def _of_the_scan_of_the_lines(closed: _Closed) -> str:
    """What a README says of the scan that its lines of code take, and of what they give
    of it: what lies under a pixel of a scan that did not move, or, where the data set has
    no such scan for them, where what a pixel shows lies."""
    picked, still = _scan_of_the_lines(closed)
    if still:
        return (
            "`label` is right for a scene whose pictures have one pixel an A-scan and "
            "`not_shown` for a scan that did not move: among the scans of such scenes the "
            f"lines pick the first of `{_SCANS}` that did not move, whichever scene it is of."
        )
    scene = next(one for one in closed.scenes if one["scene"] == picked["scene"])
    if int(scene["pixels"]) == int(scene["a_scans"]):
        taken = (
            "Every scan of a scene whose pictures have one pixel an A-scan moved, so the "
            f"lines take the first of them in `{_SCANS}` and read what lies elsewhere "
            "through `shift_px`. `label` is its label `lumen_<slab>`"
        )
    else:
        taken = (
            "No scene of this data set has pictures with one pixel an A-scan, so the lines "
            f"take the first scan of `{_SCANS}` and work on its A-scans, each read where "
            "`shift_px` says. `label` is its label `lumen_<slab>` before that was laid on "
            "the pixels of the picture"
        )
    return (
        f"{taken}, right for the A-scans of `inside`, which read inside the field in every "
        "volume: no file holds what lies beside it. What the A-scan in row i and column j "
        "shows of the truth lies in the voxels (k, `row[i, j]`, `column[i, j]`), to the "
        "nearest A-scan and as the first volume read it: `vessel_read` is the hard label "
        "there, laid under the picture, and `not_shown` what of it the scan could not have "
        "shown."
    )


def _of_a_scan_that_moved() -> list[str]:
    """What a README gives for a scan that moved, where its data set has one: the lines
    that read where its A-scans read, what they give, and the lines that draw the truth
    as the scan read it, with what that truth is."""
    fine = FINE_PER_A_SCAN
    return [
        *_wrapped(
            "Where the A-scans of a scan that moved read, with numpy and pandas; these "
            "lines run by themselves:"
        ),
        "",
        *_lines_on_a_scan_that_moved(),
        "",
        *_wrapped(
            "`shift_px` says for every volume of the scan how far each A-scan read from "
            f"its own place, x and y in fine pixels, {fine} to an A-scan: from the fine "
            "column `fine_columns` and the fine row `fine_rows` on, it read "
            f"{fine} x {fine} fine pixels of `cover` of the cells of its scene, in the "
            "frame of the picture as it is written. `displaced` and `beside` are the "
            "A-scans that `a_scans_displaced` and `a_scans_beside_field` of the row of "
            "the scan count. The truth as that scan read it is drawn with `truth.volume` "
            "of the package (`vivarium_eye_vessels`) from the four files of the network "
            f"of its scene in `{_NETWORKS}/`; these lines go on from those before them:"
        ),
        "",
        *_lines_on_the_truth_as_read(),
        "",
        *_wrapped(
            "`as_read` has the arrays of a truth file: the voxels of every A-scan hold "
            "what lies where the A-scan read in the first volume of the scan, and a "
            "device of two volumes has a second truth, of `shift_px[1]`. `layer` and "
            "the grid numbers stay those of the A-scan's own place. The depth axis "
            "holds the lumen of every place that a displaced A-scan can read, so it can "
            "have more cells than the truth file of the scene: `first_cell` of the "
            "arrays says where it begins. Where field and margin of the network end too "
            "near the field for the largest shift of the scan, `truth.volume` raises a "
            "`ValueError` that names the side and the room that it needs."
        ),
        "",
    ]


def _of_the_truth(closed: _Closed) -> list[str]:
    """The section of a README on the truth in depth: what a data set holds of it and
    what that is not, in numbers of the run, with the lines of code that read it, and,
    where a scan of the data set moved, those that read where its A-scans read and
    draw the truth as it read it; or that it holds none."""
    if not closed.settings["truth"]["written"]:
        said = (
            "This data set was made from networks of before the exchange format. It "
            "holds no network, no truth volume and no crossings."
        )
        return ["## The truth in depth", "", *_wrapped(said), ""]
    what_it_is = (
        "For every scene this data set holds the network of its vessels "
        f"(`{_NETWORKS}/`) and a truth volume (`{_TRUTHS}/`): for every voxel of the "
        "field how much of it is lumen, and the kind, the bed, the calibre and the "
        "piece of the widest vessel in it. The volume is drawn from the network as "
        "tubes in space, by one rule, and from nothing else. There "
        + ("is" if len(closed.scenes) == 1 else "are")
        + f" {_counted(len(closed.scenes), 'scene')}."
    )
    lines = ["## The truth in depth", ""]
    for said in (
        what_it_is,
        _of_the_rule(closed),
        _of_the_grid(closed),
        _of_the_hard_label(closed),
        _of_the_widest(closed),
        _NOT_A_PICTURE,
        _FLAT_AT_ITS_TOP,
        _LUMEN_AND_NOTHING_ELSE,
        _of_the_cells(closed),
    ):
        lines += [*_wrapped(said), ""]
    lines += [*_of_the_faults(closed), ""]
    for said in (
        _of_the_crossings(closed),
        _of_what_was_shown(closed),
        _SHOWN_IS_A_MASK,
        _SPLIT_BY_EYE,
        "Reading it, from the directory of the data set, with numpy, pandas and pyarrow:",
    ):
        lines += [*_wrapped(said), ""]
    lines += [
        *_lines_on_the_truth(closed),
        "",
        *_wrapped(
            "`voxels` has the voxel of every node that lies in the volume and of no "
            "other: a network holds field and margin, and an index outside a volume "
            "would read the other side of an array without an error. `strand` names, "
            "for a voxel, the vessel between two junctions that its piece belongs to; a "
            "piece of a drawn artery or vein has no strand (-1) and names its stretch of "
            "the drawn vessel in the column `tree_segment` of the segments, and "
            f"`{_DICTIONARY}` describes every column of the two tables of a network. "
            "`same` is true where the truth file is the one that the row of its scene "
            "describes; the digest is of the arrays and not of the packed file, so it "
            "does not depend on what packed the file. `kinds_there` has a column for "
            f"every crossing of the scene: `row` and `column` of `{_CROSSINGS}` index "
            "the volumes as they are written, so it holds what the truth has along "
            "depth in the A-scan of the crossing. The lines as far as that one need no "
            f"scan. {_of_the_scan_of_the_lines(closed)} {_of_the_largest_array(closed)} A "
            "network that takes (channel, depth, height, "
            "width) gets `share[None]`; a converter to another file format needs the "
            "order of the axes and `abs(step)` as the three spacings."
        ),
        "",
    ]
    if any(int(row["a_scans_displaced"]) > 0 for row in closed.rows):
        lines += _of_a_scan_that_moved()
    return lines


def _of_one_picture(closed: _Closed) -> list[str]:
    """The sentence of a README on slabs of a scan that have one and the same picture:
    the slabs of a preset that are rendered and whose rules differ in their bottoms
    alone, by the presets that have them, and what a picture shows of the depth between
    two bottoms. Nothing for a data set without two such slabs."""
    presets_with: dict[tuple[str, ...], list[str]] = {}
    for name, of_device in closed.settings["presets"].items():
        alike: dict[str, dict[str, str]] = {}
        for slab in of_device["slabs"]:
            but_for_the_bottom = dict(of_device["fields"]["slabs"][slab])
            bottom = _text(but_for_the_bottom.pop("bottom"))
            alike.setdefault(_text(but_for_the_bottom), {}).setdefault(bottom, slab)
        for by_bottom in alike.values():
            if len(by_bottom) > 1:
                presets_with.setdefault(tuple(by_bottom.values()), []).append(name)
    if not presets_with:
        return []
    such = [f"{_joined(slabs)} of {_joined(names)}" for slabs, names in presets_with.items()]
    return [
        "",
        *_wrapped(
            "It is no mistake of a file where two slabs of a scan have one and the same "
            "picture, pixel for pixel: two slabs of a preset that begin at one surface "
            f"and differ in their bottoms alone, as {_joined(such, mark='')} do, have it "
            "when nothing that a picture shows lies between their bottoms, neither lumen "
            "nor a part of a noise zone of the preset nor tissue that a bright line "
            "raises (`dataset.json` has the bounds of the slabs and of the noise zones)."
        ),
    ]


def _of_the_cut(name: str, of_device: Mapping[str, Any]) -> str:
    """Where the cut between the superficial and the deep slab of a preset comes from: one
    entry of evidence where the one slab begins as the other ends and one entry says it of
    both, and otherwise where each of the two bounds lies, with the entry of each."""
    rules = of_device["fields"]["slabs"]
    entries = [
        (
            "replaced by the params of the run: there is no evidence for it."
            if place in of_device["replaced"]
            else PRESET_EVIDENCE[name].get(place, "A: no entry.").split(":", 1)[1].strip()
        )
        for place in (_CUT, _TOP_OF_THE_DEEP)
    ]
    end, beginning = rules["superficial"]["bottom"], rules["deep"]["top"]
    if end == beginning and entries[0] == entries[1]:
        return entries[0]
    return (
        f"the superficial slab ends {_place_of(end)}: {entries[0]} The deep slab begins "
        f"{_place_of(beginning)}: {entries[1]}"
    )


def _of_the_tissue_between(closed: _Closed) -> list[str]:
    """What a README says of the presets whose deep slab does not begin where their
    superficial one ends: that tissue lies between the two which neither shows, or which
    both show, and what of it reaches the deep picture all the same. Nothing for a data
    set without such a preset."""
    such = [
        name
        for name, of_device in closed.settings["presets"].items()
        if of_device["fields"]["slabs"]["superficial"]["bottom"]
        != of_device["fields"]["slabs"]["deep"]["top"]
    ]
    if not such:
        return []
    of_cells = (
        f" `slab_first_<slab>` and `slab_end_<slab>` of `{_CELLS}/` have the depth cells of "
        "each slab at every A-scan."
        if closed.settings["truth"]["written"]
        else ""
    )
    return [
        "",
        *_wrapped(
            f"Under {_joined(such)} the deep slab does not begin where the superficial one "
            "ends. Where it begins below that place, the tissue between the two is in "
            "neither: a vessel there is in no picture and in no label of the two, and only "
            "in those of a slab that reaches over it. Where it begins above that place, both "
            "have what lies between. The copy that a vessel leaves in the deep slab is of "
            f"every vessel above its top, those between the two slabs among them.{of_cells}"
        ),
    ]


def _of_the_slabs(closed: _Closed) -> list[str]:
    """The section of a README on the slab rules, on where they come from, on the tissue
    between two slabs that have no border in common and on which slab is the picture of
    which test of the evaluation harness."""
    settings = closed.settings
    lines = [
        "## The slabs",
        "",
        *_wrapped(
            "A slab is the part of the depth of the retina whose flow a picture shows. "
            "Every preset cuts its slabs between two surfaces of the layers. A cut is "
            "not everywhere the one that the software of the device of its preset "
            "makes: the evidence of a preset (`presets.<name>.evidence` in "
            "`dataset.json`, under `slabs.<slab>.top` and `slabs.<slab>.bottom`) says "
            "of every bound whether it is the rule of that device, the rule of another "
            "device or an assumption, and what is not established about it. The slabs:"
        ),
        "",
    ]
    for name, of_device in settings["presets"].items():
        rules = of_device["fields"]["slabs"]
        parts = [
            f"`{slab}` from {_depth_of(rules[slab]['top'])} to "
            f"{_depth_of(rules[slab]['bottom'])}"
            + (", with the removal of projections" if rules[slab]["removal"] else "")
            for slab in of_device["slabs"]
        ]
        lines += _wrapped(f"`{name}`: {'; '.join(parts)}.", "- ", "  ")
    lines += _of_the_tissue_between(closed)
    lines += _of_one_picture(closed)
    lines += ["", "Where the cut between the superficial and the deep slab comes from:", ""]
    for name, of_device in settings["presets"].items():
        lines += _wrapped(f"`{name}`: {_of_the_cut(name, of_device)}", "- ", "  ")
    tests = [
        f"`{slab}` for {_joined(list(of_tests))} (`harness/<preset>__{known_as}`)"
        for known_as, slab, _, of_tests in _HARNESS
    ]
    lines += [
        "",
        *_wrapped(
            "The tests of the evaluation harness on real label sets take the pictures "
            f"of one slab each: {'; '.join(tests)}."
            + (
                f" This data set has the folders {_joined(list(closed.harness))}: "
                "pictures and labels once more, in the layout of the harness, with "
                "whole eyes on either side of its cut (`dataset.json` has the split)."
                if closed.harness
                else " This data set has no folder of the harness."
            )
        ),
    ]
    by_reason: dict[str, list[str]] = {}
    for folder, reason in closed.not_written.items():
        by_reason.setdefault(reason, []).append(folder)
    if by_reason:
        lines.append("")
    for reason, folders in by_reason.items():
        lines += _wrapped(
            f"{_joined(folders)} "
            + ("is" if len(folders) == 1 else "are")
            + f" not written: {reason}.",
            "- ",
            "  ",
        )
    lines.append("")
    return lines


def _of_the_flow(closed: _Closed) -> list[str]:
    """The section of a README on whether the networks carry a solved flow, with what
    the rows count of the pieces that are rendered otherwise than that says: in
    networks with a solved flow the pieces without a speed and those at rest, and in
    networks without one the pieces that have a speed all the same. That slabs are
    fuller than real ones where no vessel is dimmed for slow blood is a finding on
    networks that stood in for those of a capillary model, the first of the known
    misses: of the networks of eyes that the command grew the section says where the
    finding is from, and what the first measurement on networks of the capillary model of
    the package read of the share of vessel pixels, which was not made on the networks
    of the data set. Where a network of the data set was built with side trees it says
    that the finding and the measurement are of networks without them."""
    of_scenes, (pieces, without, at_rest) = _over_the_scenes(
        closed, "segments_in_field", "segments_without_speed", "segments_with_speed_0"
    )
    of_all = f"of the {pieces:,} pieces of {of_scenes} of this data set"
    if closed.settings["networks"]["flow"]:
        text = (
            "The networks of this data set carry a solved flow (`flow_solved` is true in "
            "every row): a piece of vessel is rendered by the speed of its blood, and a "
            "slow vessel gives less signal than a fast one. The command solved no flow: "
            "the speeds are those with which the networks were given. A piece without a "
            "speed is rendered with its full signal, and a piece whose blood is at rest "
            f"gives none: {without:,} and {at_rest:,} {of_all} (`segments_without_speed` "
            "and `segments_with_speed_0` of a row)."
        )
    elif without == pieces:
        text = (
            "The networks of this data set carry no solved flow (`flow_solved` is false "
            "in every row): every vessel is rendered as if its blood were fast, with "
            "its full signal. "
        )
        if closed.settings["networks"]["given"]:
            text += "The slabs are then fuller than real ones"
            text += (
                ", as was found on networks without side trees."
                if _scenes_with_side_trees(closed)[0]
                else "."
            )
        else:
            slabs = _joined([slab for slab, _, _ in _DENSITY_MEASURED], "")
            rendered = _joined([f"{share:.2f}" for _, share, _ in _DENSITY_MEASURED], "")
            real = _joined([f"{share:.2f}" for _, _, share in _DENSITY_MEASURED], "")
            text += (
                "On networks that stood in for those of a capillary model the slabs of a "
                "3 mm field then held more vessel than real ones do (the first of the "
                f"{_counted(len(KNOWN_MISSES), 'point')} above). On networks of the "
                "capillary model of the package that was measured once, and not on those "
                f"of this data set: in {_MEASURED_ONCE}, the share of vessel pixels by "
                f"the fixed rule of the measures was {rendered} in {slabs}, in the median "
                f"of the pictures, against {real} in {_REAL_SCANS_MEASURED}. That is "
                "higher in every slab, and in each within two of the robust standard "
                f"deviations of the real scans ({_IN_THE_REPOSITORY}, {_FIRST_MEASUREMENT} "
                f"has the measurement row by row).{_not_measured_with_side_trees(closed)}"
            )
    else:
        with_speed = pieces - without
        text = (
            "The networks of this data set carry no solved flow (`flow_solved` is false "
            f"in every row). {with_speed:,} {of_all} "
            + ("has" if with_speed == 1 else "have")
            + " a speed all the same, with which the networks were given: such a piece "
            "is rendered by its speed, and a piece without one as if its blood were "
            "fast, with its full signal (`segments_without_speed` of a row counts the "
            "pieces without a speed)."
        )
    return ["## The flow", "", *_wrapped(text), ""]


def _of_the_fields(closed: _Closed) -> list[str]:
    """The section of a README on the fields of view, on what is known of a field away
    from the fovea, and on the fixation offset of a scene, which a network that is
    given bounds and a network that is made for the scene does not."""
    settings, rows = closed.settings, closed.rows
    fields = settings["fields"]
    away = [name for name in fields if name != "fovea"]
    text = f"Fields of view: {_joined(fields)}; the side of a field is that of its preset."
    if away:
        text += (
            f" {_joined(away)} "
            + ("lies" if len(away) == 1 else "lie")
            + " away from the fovea. The report of the capillary beds of the package "
            "(`vnv_capillary_report`) measured them about the fovea in every eye of "
            "its run and, farther out, in fewer eyes and for fewer quantities: in a "
            "wider field at the fovea, on the nerve head and in the temporal periphery "
            f"({_IN_THE_REPOSITORY}, {_BEDS_MEASURED} has what it found). Of a picture "
            "away from the fovea less is known, and nothing of it was held against a "
            "real one."
        )
        if _scenes_with_side_trees(closed)[0]:
            text += " The networks of that report had no side trees."
    else:
        text += " Every picture is of a field about the fovea."
    if settings["fixation"]:
        scenes = {(row["eye"], row["field"], row["preset"]): row for row in rows}
        offsets = sorted(
            1000.0 * math.hypot(row["fixation_x_mm"], row["fixation_y_mm"])
            for row in scenes.values()
        )
        if settings["networks"]["given"]:
            cut = (
                f"each cut at {_FIXATION_MOST_MM:g} mm and at what a network that is "
                "given leaves room for"
            )
        else:
            cut = (
                f"each cut at {_FIXATION_MOST_MM:g} mm; the network of a scene is made "
                "about the centre that holds its offset"
            )
        text += (
            " A real picture is not centred to the pixel: the centre of a scene lies "
            "off the centre of its field by a fixation offset, two normal numbers "
            f"with a standard deviation of {FIXATION_SD_MM:g} mm along each axis, "
            f"{cut}. In this data set it is {float(np.median(offsets)):.0f} "
            f"um in the median and {offsets[-1]:.0f} um at the most (`fixation_x_mm`, "
            "`fixation_y_mm`)."
        )
    else:
        text += " The centre of every picture is the centre of its field."
    return ["## The fields", "", *_wrapped(text), ""]


def _of_test_data(closed: _Closed) -> list[str]:
    """The section of a README on what the numbers behind the pictures and the labels
    have seen of the test parts of real label sets. For eyes that were grown it says
    where the documents of the package give the numbers of the vessels, and what they
    say of those of the capillary beds and of test parts."""
    settings = closed.settings
    entries = _evidence_of(closed)
    lines = ["## What the pictures have seen of test data", ""]
    of_presets = []
    for name, of_device in settings["presets"].items():
        places = [
            place for place in rests_on_all_scans(name) if place not in of_device["replaced"]
        ]
        if places:
            of_presets.append(f"`{name}` {len(places)} ({_joined(places)})")
    of_randomiser = [
        place.split(".", 1)[1]
        for place, entry in entries.items()
        if place.startswith("randomise.") and _ALL_SCANS in entry
    ]
    if of_presets or of_randomiser:
        named = "; ".join(of_presets)
        if of_randomiser:
            named += ("; " if named else "") + f"the randomiser {_joined(of_randomiser)}"
        lines += [
            *_wrapped(
                "Numbers behind these pictures rest on statistics of all 39 scans of "
                "ROSE-1, nine of which are its test folder: "
                f"{named}. So a result on the ROSE-1 test folder is not one on unseen "
                "data for a method that saw these pictures, until those numbers are "
                "measured again on the training folder alone."
            ),
            "",
        ]
    else:
        lines += [
            *_wrapped(
                "No number of the presets and of the randomiser of this data set rests "
                "on a statistic that holds the test folder of ROSE-1."
            ),
            "",
        ]
    marked: dict[str, list[str]] = {}
    for place, entry in entries.items():
        if not place.startswith("randomise.") and _ALL_PICTURES in entry:
            of_set = next((name for name in _TEST_PARTS if name in entry), None)
            if of_set is not None:
                marked.setdefault(of_set, []).append(place)
    if marked:
        parts = [
            f"{_joined(places)} on {name}, {_TEST_PARTS[name]} among them"
            for name, places in marked.items()
        ]
        lines += [
            *_wrapped(
                "Numbers of the label rules rest on measurements over all pictures of "
                f"their sets: {'; '.join(parts)}. The consequence is the same for "
                + ("both test parts" if len(marked) > 1 else "that test part")
                + ": a result on it is not one on unseen data for a method that was "
                "trained on these labels."
            ),
            "",
        ]
    else:
        lines += [
            *_wrapped(
                "No label rule of this data set rests on a measurement that holds a "
                "test part of its label set."
            ),
            "",
        ]
    if of_presets or of_randomiser or marked:
        lines += [
            *_wrapped(
                "The validation parts of ROSE-1 and of the traced regions of Giarratano "
                "et al. 2020 are no cleaner than their training parts for pictures of a "
                "preset whose numbers were read on the whole development part."
            ),
            "",
        ]
    if not settings["networks"]["given"]:
        lines += [
            *_wrapped(
                "The eyes of this data set and their networks were made with numbers of "
                "their own: those of the growth engine, of the vessel geometry, of the "
                "layer model and of the capillary model of the package. What they rest "
                f"on is said in the documents of the package ({_IN_THE_REPOSITORY}, "
                f"`docs/model.md`; {_REFERENCE_DATA} has the real data and their terms). "
                f"Of the numbers of the capillary beds {_BEDS_SET_ON}, says that "
                f"{_BEDS_AND_TEST_PARTS}."
                + (
                    " That is said of the beds without side trees. The numbers of the side "
                    "trees and of the beds in lines were chosen on published pictures of "
                    "five eyes, none of them of a label set "
                    f"({_PICTURES_READ.rstrip(',')}), and forty-one of these numbers were set "
                    "anew beside 73 saved scans of AROMA, none of them one of the 30 that are "
                    f"kept back for a check ({_EXPORTS_READ.rstrip(',')})."
                    if _scenes_with_side_trees(closed)[0]
                    else ""
                )
            ),
            "",
        ]
    return lines


def _of_the_real_data(closed: _Closed) -> list[str]:
    """The section of a README on the real data sets that the evidence of the numbers
    names, each with its citation and its terms. For eyes that were grown it says that
    these are the sets of the instrument and of its labels."""
    lines = [
        "## The real data behind the numbers",
        "",
        *_wrapped(
            f"{_NO_REAL_PICTURE} The evidence of the numbers names these sets "
            "(`dataset.json` has every entry); after each, the numbers whose entries "
            "name it:"
        ),
        "",
    ]
    for name, of_set in _cited(_evidence_of(closed)).items():
        by_owner: dict[str, list[str]] = {}
        for place in of_set["places"]:
            owner, number = place.split(".", 1)
            by_owner.setdefault(owner, []).append(number)
        owners = "; ".join(
            f"`{owner}`: {_joined(numbers)}" for owner, numbers in by_owner.items()
        )
        text = f"{name} ({of_set['citation']}): {owners}."
        if name in _TERMS:
            text += f" {_TERMS[name]}"
        lines += _wrapped(text, "- ", "  ")
    lines.append("")
    if not closed.settings["networks"]["given"]:
        lines += [
            *_wrapped(
                "These are the sets behind the numbers of the instrument and of its "
                "labels. What the numbers of the eyes and of their networks rest on is "
                "in the documents of the package, as the section before this one says."
            ),
            "",
        ]
    return lines


def _how_to_read(closed: _Closed) -> list[str]:
    """The section of a README with the lines of code that read a scan and with the
    place of a pixel."""
    slab = closed.slabs[0]
    return [
        "## Reading the data",
        "",
        "From the directory of the data set, with numpy, pandas, pyarrow and Pillow:",
        "",
        "    import numpy as np",
        "    import pandas as pd",
        "    from PIL import Image",
        "",
        '    scans = pd.read_parquet("scans.parquet")',
        "    scan = scans.iloc[0]",
        f"    picture = np.asarray(Image.open(f\"images/{slab}/{{scan['id']}}.png\"))",
        "    labels = np.load(f\"labels/{scan['id']}.npz\")",
        f'    lumen = labels["lumen_{slab}"]',
        f'    visible = labels["visible_{slab}"] > 0',
        "",
        *_wrapped(
            "The centre of the pixel in row `row` and column `column` of a picture or "
            "of a label, both counted from 0, lies at"
        ),
        "",
        "    row, column = 0, 0",
        '    step_mm = scan["pixel_um"] / 1000.0',
        '    across_mm = (column + 0.5) * step_mm - scan["field_mm"] / 2.0',
        '    x_mm = scan["centre_x_mm"] + (-across_mm if scan["mirrored"] else across_mm)',
        '    y_mm = scan["centre_y_mm"] + scan["field_mm"] / 2.0 - (row + 0.5) * step_mm',
        "",
        *_wrapped(
            "in the frame of the eye. Row 0 is the superior edge. Column 0 is the edge "
            "of the smallest x, and of the largest x for an eye that is written as a "
            "left eye. An A-scan that the movement of the eye displaced shows what lies "
            "beside that place, as far from it as `displacement_um` of the label file "
            "says there."
        ),
        "",
    ]


def _how_it_was_made(closed: _Closed) -> list[str]:
    """The section of a README with the command that makes the data set again."""
    settings = closed.settings
    eyes = [int(row["eye"]) for row in closed.eyes]
    lines = [
        "## How it was made",
        "",
        f"    {_command(settings, eyes)}",
        "",
    ]
    places = ["`OUTPUT_DIRECTORY` stands for the directory of the data set"]
    if settings["networks"]["given"]:
        places.append("`NETWORKS_DIRECTORY` for the directory of the networks")
    if _given_values(settings["params"]):
        places.append(
            "`PARAMS_FILE` for a YAML file with the overrides that `dataset.json` holds "
            "under `params`"
        )
    lines += [
        *_wrapped(
            f"{', '.join(places)}. With the same versions of the package and of the "
            "libraries that it uses"
            + (", and with the same networks," if settings["networks"]["given"] else "")
            + " this makes the same files again on a processor of the same kind, but "
            "for the seconds under `times/`. The command reads no real picture and "
            "writes none."
        ),
        "",
    ]
    return lines


def _readme(closed: _Closed) -> str:
    """The text of ``README.md`` for a data set. Every number in it is computed from
    the rows of the scans, from ``run.json`` or from constants of the modules of the
    instrument."""
    lines = [
        *_about(closed),
        *_of_the_notice(closed),
        *_what_the_pictures_are(closed),
        *_what_the_pictures_are_not(closed),
        *_of_the_forms(closed),
        *_of_the_labels(closed),
        *_of_the_truth(closed),
        *_of_the_slabs(closed),
        *_of_the_flow(closed),
        *_of_the_fields(closed),
        *_of_test_data(closed),
        *_of_the_real_data(closed),
        *_how_to_read(closed),
        *_how_it_was_made(closed),
    ]
    return "\n".join(lines).rstrip("\n") + "\n"


# ----------------------------------------------------------------------------
# a data set against its data dictionary
# ----------------------------------------------------------------------------
def _described(closed: _Closed) -> dict[str, tuple[str, Any]]:
    """Every file that the data dictionary describes for the scans and the scenes of
    a data set, by its place under the directory, with what is held against it: of a
    table its columns, the two tables of a network among them, of a picture the pixels
    of its sides, of a label file and of a volume file the type and the shape of every
    array, of any other file nothing."""
    settings = closed.settings
    files: dict[str, tuple[str, Any]] = {
        _SCANS: (_TABLE, _scan_columns(closed.slabs)),
        _EYES: (_TABLE, closed.eye_columns),
    }
    axis_of = {}
    for scene in closed.scenes:
        prefix, of_device = scene["scene"], settings["presets"][scene["preset"]]
        numbers = {
            "cells": int(scene["cells"]),
            "a_scans": int(scene["a_scans"]),
            "volumes": int(of_device["fields"]["volumes"]),
        }
        axis_of[prefix] = numbers
        slabs = list(of_device["fields"]["slabs"])
        for ending in _NETWORK_FILES:
            of_table = NETWORK_TABLES.get(f"{_NETWORKS}/<prefix>{ending}")
            is_table = of_table is not None and ending.endswith(".parquet")
            files[f"{_NETWORKS}/{prefix}{ending}"] = (
                (_TABLE, list(of_table[1])) if is_table else (_FILE, None)
            )
        for folder in (_TRUTHS, _CELLS):
            files[f"{folder}/{prefix}.npz"] = (
                _ARRAYS,
                _volume_arrays(folder, numbers, slabs),
            )
        files[f"{_SCENE_ROWS}/{prefix}.json"] = (_FILE, None)
    if settings["truth"]["written"]:
        files[_SCENES] = (_TABLE, _scene_columns())
        files[_CROSSINGS] = (_TABLE, _columns(_CROSSINGS, {}))
    files.update(
        {place: (_FILE, None) for place in _other_files_of(closed) if "<" not in place}
    )
    of_labels = {name: _labels_of(settings, name) for name in settings["presets"]}
    for row in closed.rows:
        scan_id, name = row["id"], row["preset"]
        of_device = settings["presets"][name]
        fields = of_device["fields"]
        side = (fields["export_pixels"], fields["export_pixels"])
        files[f"{_ROWS}/{scan_id}.json"] = (_FILE, None)
        files[f"{_TIMES}/{scan_id}.json"] = (_FILE, None)
        files[f"labels/{scan_id}.npz"] = (
            _ARRAYS,
            {label: (_stored_as(entry), side) for label, entry in of_labels[name].items()},
        )
        if settings["labels"]["fine"]:
            fine_side = (FINE_PER_A_SCAN * fields["a_scans"],) * 2
            files[f"labels_fine/{scan_id}.npz"] = (
                _ARRAYS,
                {
                    f"{label}{_FINE}": (_stored_as(entry), fine_side)
                    for label, entry in of_labels[name].items()
                    if entry["fine"] == "yes"
                },
            )
        for slab in of_device["slabs"]:
            files[f"images/{slab}/{scan_id}.png"] = (_PICTURE, side)
            if fields["slabs"][slab]["removal"]:
                files[f"raw/{slab}/{scan_id}.png"] = (_PICTURE, side)
        if settings["labels"]["png"]:
            for label, entry in of_labels[name].items():
                if _stored_as(entry) == "uint8":
                    files[f"labels_png/{label}/{scan_id}.png"] = (_PICTURE, side)
        if row["scene"] in axis_of:
            files[f"{_SHOWN}/{scan_id}.npz"] = (
                _ARRAYS,
                _volume_arrays(_SHOWN, axis_of[row["scene"]], []),
            )
    for folder, held in closed.harness.items():
        pixels = settings["presets"][held["preset"]]["fields"]["export_pixels"]
        files[f"harness/{folder}/meta.json"] = (_FILE, None)
        for scan_id in (*held["training"], *held["validation"]):
            files[f"harness/{folder}/images/{scan_id}.png"] = (_PICTURE, (pixels, pixels))
            for label in held["labels"]:
                place = f"harness/{folder}/labels/{label}/{scan_id}.png"
                files[place] = (_PICTURE, (pixels, pixels))
    return files


def _volume_arrays(
    folder: str, numbers: Mapping[str, int], slabs: Sequence[str]
) -> dict[str, tuple[str, tuple[int, ...]]]:
    """The arrays of a volume file of one of the folders of ``truth.VOLUMES`` by their
    names, each with its type and its shape: for a scene with the ``cells``, the
    ``a_scans`` and the ``volumes`` of ``numbers``, and with an array of every slab of
    ``slabs`` where the dictionary has one for every slab."""
    arrays = {}
    for pattern, entry in truth.VOLUMES[folder].items():
        shape = []
        for side in entry["shape"]:
            if isinstance(side, int):
                shape.append(side)
                continue
            factor, _, name = side.rpartition(" ")
            shape.append(int(factor or 1) * numbers[name])
        names = (
            [pattern.replace("<slab>", slab) for slab in slabs]
            if "<slab>" in pattern
            else [pattern]
        )
        arrays.update({name: (entry["dtype"], tuple(shape)) for name in names})
    return arrays


def _arrays_of(path: Path) -> dict[str, tuple[str, tuple[int, ...]]]:
    """The arrays of a label file or of a volume file by their names, each with its
    type and its shape, read from the heads of its members: no array is read."""
    found = {}
    with zipfile.ZipFile(path) as archive:
        for member in archive.namelist():
            with archive.open(member) as file:
                version = np.lib.format.read_magic(file)
                if version == (1, 0):
                    shape, _, dtype = np.lib.format.read_array_header_1_0(file)
                else:
                    shape, _, dtype = np.lib.format.read_array_header_2_0(file)
            found[member.removesuffix(".npy")] = (dtype.name, tuple(shape))
    return found


def _written_again(place: str) -> str:
    """How a volume file of a data set that is damaged is written again, as a part of
    a sentence: by which row to remove. Nothing for any other file."""
    folder, _, name = place.partition("/")
    if folder in (_TRUTHS, _CELLS):
        row = f"the row of its scene, {_SCENE_ROWS}/{name.removesuffix('.npz')}.json"
    elif folder == _SHOWN:
        row = f"the row of its scan, {_ROWS}/{name.removesuffix('.npz')}.json"
    else:
        return ""
    return (
        f": remove {row}, and run the command that made the data set again, which then "
        "writes the file again"
    )


def _check_truths(out: Path, closed: _Closed) -> None:
    """Hold every truth file of a data set against the row of its scene: the SHA-256 of
    its arrays (``truth.digest``) is ``truth_sha256`` of the row. A file that cannot
    be read, and one that holds other arrays than its row describes, is a
    :class:`DatasetError` that names the file and says how it is written again. A file
    that is not there is left to the check of the data dictionary. Every array of every
    truth file is read for this, one at a time."""
    for scene in closed.scenes:
        place = f"{_TRUTHS}/{scene['scene']}.npz"
        if not (out / place).is_file():
            continue
        try:
            with np.load(out / place, allow_pickle=False) as arrays:
                found = truth.digest(arrays)
        except (OSError, ValueError, EOFError, zipfile.BadZipFile, zlib.error) as error:
            raise DatasetError(
                f"{place} of the data set in {out} cannot be read ({error}), so it is not "
                f"the truth that the row of its scene describes{_written_again(place)}."
            ) from None
        if found != scene["truth_sha256"]:
            raise DatasetError(
                f"{place} of the data set in {out} holds other arrays than the row of its "
                "scene describes (their SHA-256 is not its `truth_sha256`): the file was "
                f"changed or damaged after it was written{_written_again(place)}."
            )


def _of_a_data_set(place: str) -> bool:
    """Whether a file under the directory of a data set is held against the data
    dictionary: a file of one of the folders of a data set with one of the endings of
    its files, or one of the files that the scans share. Any other file is something
    else's, and is named in a note."""
    folder, _, rest = place.partition("/")
    if not rest:
        return place in _SHARED
    return folder in _FOLDERS and place.endswith(_ENDINGS)


def _check(out: Path, closed: _Closed, awaited: Sequence[str] = ()) -> list[str]:
    """Hold the files of a data set against its data dictionary, and return the files
    under its directory that are no files of a data set. A :class:`DatasetError` names
    what does not fit; files that are ``awaited`` are still to be written."""
    described = _described(closed)
    there = sorted(
        path.relative_to(out).as_posix() for path in out.rglob("*") if path.is_file()
    )
    ours = [place for place in there if _of_a_data_set(place)]
    patterns = {
        pattern: re.compile(re.sub(r"<\w+>", "[^/]+", re.escape(pattern)))
        for pattern in (
            *_tables_of(closed),
            *_pictures_of(closed),
            *_other_files_of(closed),
        )
    }
    problems = []
    not_described = [
        place
        for place in ours
        if not any(pattern.fullmatch(place) for pattern in patterns.values())
    ]
    if not_described:
        problems.append(
            f"the data dictionary does not describe the files {_listed(not_described)}"
        )
    of_no_scan = [
        place for place in ours if place not in described and place not in not_described
    ]
    with_a_row = {row["id"] for row in closed.rows}
    of_another_split = [
        place
        for place in of_no_scan
        if place.startswith("harness/") and Path(place).stem in with_a_row
    ]
    if of_another_split:
        of_no_scan = [place for place in of_no_scan if place not in of_another_split]
        problems.append(
            f"the files {_listed(of_another_split)} are of scans that their folder of "
            "the harness does not hold (the closing step takes such files out)"
        )
    of_no_scene = [place for place in of_no_scan if place.split("/")[0] in _OF_A_SCENE]
    of_no_scan = [place for place in of_no_scan if place not in of_no_scene]
    for places, whose in ((of_no_scan, "scan"), (of_no_scene, "scene")):
        if places:
            problems.append(
                f"the files {_listed(places)} are of no {whose} that has its row (a run "
                "that was stopped leaves such files, and the command that began the "
                "data set writes them again with their row)"
            )
    present = {*there, *awaited}
    missing = [place for place in described if place not in present]
    if missing:
        problems.append(f"the files {_listed(missing)} are not there")
    for place, pattern in patterns.items():
        if not any(pattern.fullmatch(file) for file in described):
            problems.append(
                f"the data dictionary describes {place}, and the data set has no such file"
            )
    for place, (kind, held) in described.items():
        if place not in there:
            continue
        try:
            if kind == _TABLE:
                has = list(pq.read_schema(out / place).names)
                expected = [column.name for column in held]
                if has != expected:
                    problems.append(
                        f"{place} has the columns {has} and the data dictionary {expected}"
                    )
            elif kind == _ARRAYS:
                arrays = _arrays_of(out / place)
                added = [name for name in arrays if name not in held]
                lacking = [name for name in held if name not in arrays]
                other = [
                    name for name in held if name in arrays and arrays[name] != held[name]
                ]
                if added:
                    problems.append(
                        f"{place} has the arrays {added}, which the data dictionary does "
                        "not describe"
                    )
                if lacking:
                    problems.append(f"{place} lacks the arrays {lacking}")
                if other:
                    problems.append(
                        f"{place} holds {_listed(other)} in another type or size than "
                        f"the data dictionary gives: {arrays[other[0]]} for "
                        f"{held[other[0]]}"
                    )
            elif kind == _PICTURE:
                with Image.open(out / place) as picture:
                    mode, size = picture.mode, picture.size
                if mode != "L" or size != held:
                    problems.append(
                        f"{place} is a picture of mode {mode} with {size[0]} x {size[1]} "
                        f"pixels, and the data dictionary has 8 bit and {held[0]} x "
                        f"{held[1]}"
                    )
        except (OSError, ValueError, zipfile.BadZipFile, pa.ArrowInvalid) as error:
            problems.append(f"{place} cannot be read ({error}){_written_again(place)}")
    if _LABELS_FILE in there:
        named = _read_json(out / _LABELS_FILE)
        of_file = list(named.get("labels", {})) if isinstance(named, dict) else []
        if of_file != list(_labels_file(closed)["labels"]):
            problems.append(
                f"{_LABELS_FILE} does not name the labels of the data set, each once and "
                "in their order"
            )
    if problems:
        shown = "; ".join(problems[:_MOST_PROBLEMS])
        more = len(problems) - _MOST_PROBLEMS
        raise DatasetError(
            f"The data set in {out} and its data dictionary do not fit: {shown}"
            + (f"; and {more} more" if more > 0 else "")
            + "."
        )
    return [place for place in there if place not in ours]


def check_dictionary(out: Path) -> None:
    """Refuse a data set whose files and data dictionary do not describe each other.

    ``out`` is the directory of a data set that the closing step has written. Its scans
    are those of the rows under ``scans/``. Every scan has to have its files: the
    pictures of the slabs of its preset, its label file with one array for every label
    of ``labels.LABELS`` that exists for those slabs and for the policies of the run,
    each of the type and the size that the dictionary gives, and what else
    :func:`other_files` and ``PICTURES`` name. In a data set with the truth in depth its
    scenes are those of the rows under ``scenes/``, and every scene has to have the four
    files of its network, its truth file and its cells file, and every scan its file of
    what it could show: each with the arrays of ``truth.VOLUMES``, in the types and in
    the shapes that follow from the depth cells and the A-scans of the row of the scene.
    The tables have to have the columns of ``TABLES`` in their order, as every row has,
    and the two tables of every network those of ``NETWORK_TABLES``, and the data set
    has to have its shared files, the harness folders that its scans fill among them,
    and no file of a data set besides. A
    :class:`~vivarium_eye_vessels.retina.dataset.DatasetError` names what does not fit,
    and a directory that holds no data set; what names no directory is a ``ValueError``.

    Held against the dictionary are the files in the folders of a data set that end
    as its files do, and the files that the scans share. Anything else under the
    directory is something else's and is passed over.
    """
    directory = _directory(out)
    _check(directory, _closed(directory))


def finish_dataset(out: Path) -> None:
    """The closing step of a data set: write what its scans share.

    ``out`` is the directory of a data set whose scans are written
    (:func:`write_dataset`). The step reads ``run.json``, the rows of the scans and of
    the scenes and the arrays of the truth files, reads no network and renders nothing.
    It writes ``scans.parquet`` and ``eyes.parquet``, for a data set with the truth in
    depth ``scenes.parquet``, ``crossings.parquet`` and ``volumes.json``, then
    ``labels.json``, the harness folders with whole eyes on either side of the cut of
    the harness, ``dataset.json`` and ``DATA_DICTIONARY.md``, holds the digest of every
    truth file against the row of its scene and the data set against its data dictionary
    (:func:`check_dictionary`), and writes ``README.md`` last. It may be run again at
    any time, also after a data set got more eyes: a file that holds what the step would
    write is not written a second time, and a harness folder gives up the pictures and
    labels of the scans that its split then leaves out.

    A :class:`~vivarium_eye_vessels.retina.dataset.DatasetError` is raised for a
    directory that holds no data set, for a data set of another format version or of
    another version of the package, for one whose ``run.json`` does not hold of a preset
    what this code records of one (other code began it, under the same version), for
    rows of another run, for an eye that lacks scans (a run was stopped: the command
    that began the data set takes it up again), for the scans of an eye whose networks
    do not describe one eye or of which some are of a network that was built with side
    trees and others of one that was not, for a truth file that cannot be read or
    that holds other arrays than the row of its scene describes, by its ``truth_sha256``
    (the sentence says how the file is written again), and for a data set that does not
    fit its data dictionary. A data set that is refused is left without a README, and
    one that other code or another version began is left as it is. A file under the
    directory that is no file of a data set does not stop the step: it is named in a
    note on the error stream. What names no directory is a ``ValueError``.
    """
    directory = _directory(out)
    # a directory that is no data set of this version of the package is left as it is
    _settings_of(directory)
    readme = directory / _README
    try:
        closed = _closed(directory)
        _put(directory / _SCANS, _parquet(_scan_columns(closed.slabs), closed.rows))
        _put(directory / _EYES, _parquet(closed.eye_columns, closed.eyes))
        if closed.settings["truth"]["written"]:
            _put(directory / _SCENES, _parquet(_scene_columns(), closed.scenes))
            of_a_crossing = _columns(_CROSSINGS, {})
            _put(directory / _CROSSINGS, _parquet(of_a_crossing, closed.crossings))
            _put(directory / _VOLUMES_FILE, _json(_volumes_file()))
        _put(directory / _LABELS_FILE, _json(_labels_file(closed)))
        _write_harness(directory, closed)
        _put(directory / _DATASET_FILE, _json(_dataset_file(closed)))
        _put(directory / _DICTIONARY, _dictionary(closed).encode("utf-8"))
        _check_truths(directory, closed)
        not_ours = _check(directory, closed, awaited=(_README,))
    except DatasetError:
        # a data set that is not what its documents say has no README
        with contextlib.suppress(FileNotFoundError):
            readme.unlink()
        raise
    _put(readme, _readme(closed).encode("utf-8"))
    if not_ours:
        click.echo(
            f"Note: {directory} also holds {_listed(not_ours)}, which are no files of a "
            "data set: its data dictionary does not describe them.",
            err=True,
        )


# ----------------------------------------------------------------------------
# command line
# ----------------------------------------------------------------------------
def _params_of(path: Path | None) -> Any:
    """What a params file holds, or None without one. A file that cannot be read, or
    that is no YAML, is a ``ValueError``."""
    if path is None:
        return None
    try:
        with open(path, encoding="utf-8") as file:
            return yaml.safe_load(file)
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as error:
        raise ValueError(f"The params file {path} cannot be read. {error}") from None


@click.command()
@click.argument("output_directory", type=click.Path(file_okay=False, path_type=Path))
@click.option(
    "--eyes",
    default=None,
    help="The eyes: whole numbers from 0 up and ranges of them, separated by commas, "
    "such as 0-99,205.",
)
@click.option(
    "--presets",
    default=_PRESET_BY_DEFAULT,
    show_default=True,
    help="Presets, separated by commas: "
    + ", ".join(f"{name}*" if terms(name) else name for name in PRESETS)
    + ". A preset with a star carries a notice of its own, which goes with the pictures "
    "and labels that it renders (presets.NOTICE): the command prints which of its "
    "presets do, and the README of the data set holds the notice.",
)
@click.option(
    "--fields",
    default=_FIELD_BY_DEFAULT,
    show_default=True,
    help="Fields of view, separated by commas: fovea, disc, temporal (for a preset of "
    "3 mm), or the x and the y of a centre in mm, as in fovea,1.5,-0.25.",
)
@click.option(
    "--scans-per-scene",
    type=int,
    default=1,
    show_default=True,
    help="Scans of every scene, which is an eye, a field of view and a preset.",
)
@click.option(
    "--amount",
    type=float,
    default=1.0,
    show_default=True,
    help="How far a scan departs from the nominal one, from 0 to 1.",
)
@click.option(
    "--population",
    default="healthy",
    show_default=True,
    help=f"The rates of defocus, tilt and floaters: {' or '.join(randomise.POPULATIONS)}.",
)
@click.option(
    "--seed",
    type=int,
    default=0,
    show_default=True,
    help="Seed of the data set, of which every scan has a seed of its own.",
)
@click.option(
    "--slabs",
    default=None,
    help="Slabs to render, separated by commas. Default: every slab of each preset.",
)
@click.option(
    "--networks",
    type=click.Path(file_okay=False, path_type=Path),
    default=None,
    help="Directory of the networks of the scenes, in the exchange format: for every "
    "scene the files that begin with e<eye>_f<field>_p<number of the preset>, or with "
    "e<eye>_f<field>. Without it the eyes are grown: the eye of a number is the eye of "
    "that seed, and the network of every scene is made by the capillary model of the "
    "package, with side trees and without a solved flow (--params says how to have them "
    "without). A network that was built with side trees is taken as any other, and the "
    "data set says which of its scenes have one.",
)
@click.option(
    "--legacy-networks",
    is_flag=True,
    help="The networks are of before the exchange format had a version. No label of a "
    "policy and no harness folder is made of them, and no network, no truth in depth "
    "and no table of scenes or of crossings is written.",
)
@click.option(
    "--flow",
    is_flag=True,
    help="The networks that are given carry a solved flow. Without it every vessel is "
    "rendered as if its blood were fast, but for a piece to which a network gives a "
    "speed all the same. An eye that is grown is scanned without one: with this option "
    "a run needs --networks.",
)
@click.option(
    "--fine-labels", is_flag=True, help="Write the labels on the fine grid as well."
)
@click.option(
    "--png-labels",
    is_flag=True,
    help="Write the labels of truth values and of codes as pictures as well.",
)
@click.option(
    "--no-harness",
    is_flag=True,
    help="Leave out the folders in the layout of the evaluation harness.",
)
@click.option(
    "--no-fixation",
    is_flag=True,
    help="Centre every picture on the centre of its field, without a fixation offset.",
)
@click.option("--no-mirror", is_flag=True, help="Write no eye as a left eye.")
@click.option(
    "--eye-digits",
    type=int,
    default=None,
    help="Digits of an eye in the names of the files. Default: those of the largest "
    "eye of the command that begins the data set, 5 at the least.",
)
@click.option(
    "--params",
    "params_file",
    type=click.Path(dir_okay=False, path_type=Path),
    default=None,
    help="YAML file with overrides, in the sections plexus, geometry, layers, "
    "capillaries, presets, randomise and labels. The fields of eyes that are grown are "
    "built with side trees; side_trees: 0 under capillaries builds the older bed, "
    "without them. The data set says which it holds.",
)
@click.option(
    "--no-finish",
    is_flag=True,
    help="Leave out the closing step: for commands that fill one directory at the same "
    "time, each with eyes of its own.",
)
@click.option(
    "--finish",
    "finish_only",
    is_flag=True,
    help="Run the closing step alone, on a directory whose scans are written: the "
    "tables, the harness folders, the data dictionary and the README.",
)
@click.pass_context
def main(
    context: click.Context,
    output_directory: Path,
    eyes: str | None,
    presets: str,
    fields: str,
    scans_per_scene: int,
    amount: float,
    population: str,
    seed: int,
    slabs: str | None,
    networks: Path | None,
    legacy_networks: bool,
    flow: bool,
    fine_labels: bool,
    png_labels: bool,
    no_harness: bool,
    no_fixation: bool,
    no_mirror: bool,
    eye_digits: int | None,
    params_file: Path | None,
    no_finish: bool,
    finish_only: bool,
) -> None:
    """Write simulated OCTA pictures with their labels to OUTPUT_DIRECTORY as a data
    set: for every eye, every field of view and every preset a scene with its network
    and its truth in depth, and of every scene one scan or more. The eyes are all that
    a run has to be told: octa_dataset OUTPUT_DIRECTORY --eyes 0-9 is a whole command.

    OUTPUT_DIRECTORY must not exist yet, be empty, or hold a data set with the same
    settings, which is then taken up again. Several commands with eyes of their own
    may fill one directory at the same time, each with --no-finish; --finish alone
    then closes the data set.
    """
    if finish_only:
        asked = [
            "--params" if name == "params_file" else f"--{name.replace('_', '-')}"
            for name in context.params
            if name not in ("output_directory", "finish_only")
            and context.get_parameter_source(name) is click.core.ParameterSource.COMMANDLINE
        ]
        if asked:
            raise click.UsageError(
                "--finish runs the closing step on a data set as it is, and takes the "
                f"directory alone; got {', '.join(asked)} as well."
            )
        try:
            finish_dataset(output_directory)
        except DatasetError as error:
            raise click.ClickException(str(error)) from None
        click.echo(f"Closed the data set in {output_directory}")
        return
    if eyes is None:
        raise click.UsageError(
            "A run needs --eyes. (--finish alone closes a data set whose scans are written.)"
        )
    try:
        job = _prepared(
            output_directory,
            eyes,
            presets=presets,
            fields=fields,
            scans_per_scene=scans_per_scene,
            amount=amount,
            population=population,
            seed=seed,
            slabs=slabs,
            networks=networks,
            legacy_networks=legacy_networks,
            flow=flow,
            harness=not no_harness,
            fine_labels=fine_labels,
            png_labels=png_labels,
            fixation=not no_fixation,
            mirror=not no_mirror,
            eye_digits=eye_digits,
            params=_params_of(params_file),
        )
    except ValueError as error:
        raise click.UsageError(str(error)) from None
    under_the_notice = [name for name in job.run.devices if terms(name)]
    if under_the_notice:
        one = len(under_the_notice) == 1
        click.echo(
            "Note: "
            + ("the preset " if one else "the presets ")
            + _joined(under_the_notice, mark="")
            + (" carries a notice of its own" if one else " carry a notice of their own")
            + ", which goes with the pictures and labels that "
            + ("it renders" if one else "they render")
            + " (presets.NOTICE). The README of the data set holds it."
        )
    try:
        written = _fill(job)
        if not no_finish:
            finish_dataset(job.out)
    except DatasetError as error:
        raise click.ClickException(str(error)) from None
    click.echo(
        f"Wrote {_counted(written, 'scan')} of {_counted(len(job.eyes), 'eye')} to "
        f"{job.out}" + (" (not closed: --finish closes it)" if no_finish else "")
    )


if __name__ == "__main__":
    main()
