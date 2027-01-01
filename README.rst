===============================
vivarium_eye_vessels
===============================

A `Vivarium <https://vivarium.readthedocs.io>`_ simulation of how the blood vessels of the human
retina develop: a capillary plexus spreads over the retina from the optic nerve head, and the
flow through it remodels it into a tree of arterioles and a tree of venules. A random seed gives
one eye as a table of vessel segments with positions, lumen calibers and flows, which can be
turned into a voxel volume, written as masks of its vessels in fields of view, or drawn the way
an expert labels the vessels of a fundus photograph. On a finished eye the package also builds
the capillary beds of a square field, in three dimensions: the arterioles and venules of the
field at their depths and four capillary beds between them, as a network of straight pieces of
vessel with their lumens. And it pictures such a field with a model of an OCT angiography
instrument, which is under construction, and writes data sets of such pictures with their labels.

.. image:: docs/vnv/contact_sheet.png
   :alt: Four simulated eyes above the expert vessel masks of four real eyes
   :width: 100%

Top row: four simulated eyes (seeds 11, 202, 909 and 4242, which are among the eyes on which the
model was developed), each drawn as an expert would label it on a fundus photograph. Bottom row:
the expert vessel masks of four real eyes from the HRF database, whose frame, side and labelling
hand the drawings above them borrow. A simulated eye is not a copy of the eye below it.
``docs/vnv/contact_sheet_av.png`` shows the same eyes with arteries in red and veins in blue.

.. image:: docs/vnv/growth.gif
   :alt: The default eye developing from day 0 to day 233
   :width: 480

The default eye (seed 123456) from day 0 to day 233 of development: arteries red, veins blue,
tissue that the plexus has not reached as grey dots; the dashed circle is the field of a fundus
photograph. On day 0 the eye has the vessels of its nerve head and nothing else.

.. image:: docs/octa/scans.png
   :alt: Simulated OCT angiograms of four eyes, the superficial slab above and the deep slab below
   :width: 100%

Scans of 3 mm at the fovea of four simulated eyes (seeds 508 to 511), as ``octa_dataset OUT --eyes
508-511`` writes them: the superficial slab in the top row, the deep slab below it. No real scan is
shown. Readers, AI vision models, still see two kinds of picture where such scans lie among scans
that a device saved of real eyes; of the superficial slab they take the one for the other (`An OCTA
instrument: what is there`_).

.. contents::
   :depth: 1

Installation
------------

The package needs one of the Python versions listed below (``pip`` refuses to install it on
another) and installs with ``pip``. It uses no data artifact and no large files; nothing has to
be downloaded to run the model. With ``conda`` (for example
`Miniforge <https://github.com/conda-forge/miniforge>`_), or with any other way of making a
Python environment::

  :~$ conda create --name=vivarium_eye_vessels python=3.13
  :~$ conda activate vivarium_eye_vessels
  (vivarium_eye_vessels) :~$ git clone https://github.com/ihmeuw/vivarium_eye_vessels.git
  (vivarium_eye_vessels) :~$ cd vivarium_eye_vessels
  (vivarium_eye_vessels) :~$ pip install -e ".[dev]"

Supported Python versions: 3.11, 3.12, 3.13

The clone has to hold this model: if the repository named above has not been brought up to date
with it, clone the repository in which you are reading this file. ``-e`` installs the package
in place, so that changes to the code and to the model specification take effect at once.
``[dev]`` adds what the tests and the formatting checks need (pytest, black and isort);
``pip install -e .`` is enough to run the model. ``requirements.txt`` holds the same
requirement.

Running the simulation
----------------------

The model is described by one specification,
``src/vivarium_eye_vessels/model_specifications/model_spec.yaml``::

  (vivarium_eye_vessels) :~$ simulate run src/vivarium_eye_vessels/model_specifications/model_spec.yaml -o results

It grows one eye, the one of seed 123456. Without a window that takes about 12 seconds on a
four-core machine, and drawing the pictures adds 4 to 7 seconds. One time step is one day of
development. Development is complete on day 233 for this seed; the log says so, and the
remaining time steps to the end of the simulation on day 320 change nothing.

**With a display**, a window titled "Retinal vasculature, seed 123456" shows the retina while it
develops: arteries in red, veins in blue, the capillary plexus behind the front and the tissue
that the front has yet to reach, with the day, the step, the number of vessel segments and the
length of the vessels in a status line. The window stays open after the last step until it is
closed; the results are written before that. Keys: ``Esc`` or ``Q`` close the window, ``Space``
pauses, ``N`` advances one step while paused, the mouse wheel or ``+`` and ``-`` zoom, dragging
or the arrow keys move the view, ``R`` shows the whole retina again, ``A``, ``V``, ``T`` and
``P`` switch arteries, veins, tissue and plexus on and off, ``S`` saves a picture and ``H`` hides
the list of keys. Closing the window does not stop or change the simulation.

**Without a display** (a server, a batch job) the log says "No display: the simulation runs
without the vessel view." and the run ends by itself. To run without a window on a machine that
has a display, set ``vessel_visualizer.open_window`` to ``false`` in the specification.

**Outputs.** Vivarium gives every run a directory, ``results/model_spec/<date and time>/`` for the
command above (``~/vivarium_results/...`` without ``-o``):

- ``results/vessel_network_seed123456.parquet``: the vessels of the finished eye as a node
  table, one row per vessel node (about 61,000 rows, 2.3 MB). Columns: ``x``, ``y``, ``z`` (mm;
  the fovea is the origin, the optic disc lies at positive x and +y is superior, a right eye as
  a fundus photograph shows it; z is 0), ``parent`` (the upstream node, -1 for the root of a
  system; a node and its parent are the two ends of a vessel segment), ``radius`` (lumen radius
  of that segment, mm), ``vtype`` (1 artery, 2 vein), ``flow`` (tissue supplied through the
  segment, mm^2), ``site`` (the tissue site of the node, or -1), and ``layer`` and ``link``
  (0 and -1 throughout: the node table has one layer and no anastomoses; depth and capillaries
  are in the network of a field, below).
- ``results/vessel_network_seed123456.json``: the description of that table: the seed, the step
  and the day of development, whether development was complete, every parameter of the model,
  the version of the installed package (which is that of the code only if the package was
  installed again after the last pull or change), the units, the landmarks of this eye (optic
  disc, optic cup and fovea) and its traits (how wide its vessels and its veins are, the size
  of its avascular zone, the demand of its macula), and a summary of the network (3,412 mm of
  vessel in two trees for this seed).
- ``simulation.log`` and ``metadata.yaml``, written by Vivarium, and, in the directory given
  with ``-o`` (here ``results/``), ``model_specification.yaml``, the complete specification as
  it was run.

Three options of the specification add files: ``vessel_network_observer.write_volume: true``
writes ``vessel_volume_seed<seed>.npz``, the lumen of arteries and veins as a voxel volume;
``vessel_network_observer.snapshot_interval: 50`` writes the growing network every 50 steps
(``vessel_network_seed<seed>_step0050.parquet`` and so on); and
``vessel_network_observer.capillary_fields: [0.0, 0.0, 3.0]`` writes the vessels of the field of
3 x 3 mm at the fovea in depth, with its capillary beds, as the four files
``capillaries_seed<seed>_field0_nodes.parquet``, ``_segments.parquet``, ``_layers.npz`` and
``.json`` (`Depth and capillary beds`_). The list takes three numbers per field, x and y of its
centre and its side in mm, and the fields are counted from 0. The shipped specification asks for
side trees in such a field (``retinal_vasculature.capillaries.side_trees: 1``), which makes the
run one to two and a half minutes longer, by how busy the machine is; with 0 there the field has
the older beds and takes about 14 seconds. The fields are written when the simulation ends, of a
finished eye only and without their blood flow; the two files of the eye are the same bytes with
and without them.

From Python
-----------

The growth engine does not need Vivarium. The same eye in a few lines:

.. code-block:: python

   from vivarium_eye_vessels.retina import network

   nodes = network.generate(123456)             # the node table of one eye, about 7 seconds
   network.summary(nodes)                       # counts, vessel length (mm), range of lumen radii (mm)
   segments = network.segments(nodes)           # one row per segment: both ends, length, radius, type, flow
   volume = network.to_volume(nodes)            # shape (2, 500, 500, 50): arteries, veins
   network.save_network(nodes, "eye.parquet")   # and eye.json, its description
   nodes = network.load_network("eye.parquet")

``to_volume`` returns, for arteries and for veins, the fraction of each voxel that lies inside
the lumen of a vessel; the default block is 18 x 18 x 1.8 mm centred on the fovea, in voxels of
36 um, and both the shape and the extent can be given. ``generate(seed, params, geometry_params)``
takes the same parameters as the specification (next section). The landmarks and the traits of
the eye are in ``nodes.attrs["anat"]``. The notebook ``sim_outputs_to_numpy_array.ipynb`` goes
from a seed to a NumPy array in a file.

Datasets for image analysis
---------------------------

``vessel_dataset`` grows one eye per seed and writes what an algorithm for images of the retina
can be checked against: the vessel network of every eye as a graph with exact calibers and
artery/vein labels, and masks drawn from that graph in square fields of view::

  (vivarium_eye_vessels) :~$ vessel_dataset eyes        # seeds 2001 to 2012, four fields, in eyes/
  (vivarium_eye_vessels) :~$ vessel_dataset eyes --seeds 1-40,77 --fields macula_3x3mm --no-previews

The fields are 3 x 3 mm and 6 x 6 mm about the fovea, 4.5 x 4.5 mm about the optic disc and
12 x 12 mm of the posterior pole, at 5 to 10 um per pixel. Each has eight images: vessels,
arteries, veins, artery/vein labels, centrelines, the lumen diameter at every vessel pixel, the
planned avascular zone, and disc and cup. The directory must not exist yet or be empty, and it
has to take files: the command finds that out before it grows the first eye. An eye takes about
9 seconds and 12 MB. The masks are computed from the graph by one rule (a pixel is vessel when
at least half of it is lumen or a centreline runs through it), and they are geometry: one layer
of arterioles and venules without capillaries, healthy eyes, no image of any device. The
``README.md`` that every dataset carries says so, with the numbers of its run, and its
``DATA_DICTIONARY.md`` describes every file and column. The images are computed from the node
table at full precision; the positions in the tables are rounded to 10 nm. From Python:
``vivarium_eye_vessels.retina.dataset.write_dataset("eyes", "2001-2012")``.

Changing the eye
----------------

Copy ``model_spec.yaml``, change it and run the copy. Its parameters are commented line by line.

- **Another eye**: ``randomness.random_seed``, a whole number from 0 up, written in digits. One
  seed is one eye, and the same seed is always the same eye. A seed varies the position and the
  size of the optic disc, its cup and the plan of the vessels on it, the size and outline of the
  avascular zone, the demand of the macula, how wide the vessels of the eye are and how wide its
  veins are for its arteries, the extent of the macular region and the mesh of the tissue.
- **The anatomy and the rules of growth**: the section ``retinal_vasculature.plexus``. The
  specification lists the spacing of the tissue sites (``h``, 0.20 mm; ``h_macula``, 0.118 mm
  in the mean of eyes), the speed of the plexus front (``front_speed_mm_per_day``) and the mean
  position of the optic disc (``disc``). Any other parameter of the growth engine can be added
  there (it has 127; one of them, ``dt``, follows from the time step and cannot be set), for
  example ``faz_radius`` (the radius of the avascular zone round the fovea in the median eye,
  0.42 mm) or ``eye_caliber_sd`` (how much the caliber of all vessels differs from eye to eye;
  with 0 here and for ``eye_vein_to_artery_sd``, which does the same for the veins alone, every
  eye has the calibers of the average eye).
- **Calibers and courses of the vessels**: the section ``retinal_vasculature.geometry``, with 42
  parameters, for example ``twig`` (flow and lumen diameter of the thinnest vessel that a fundus
  photograph shows) and ``q_min`` (the thinnest channel that is output as a vessel).
- **The capillary beds of a field**: the sections ``retinal_vasculature.layers`` (80 parameters of
  the layers of the retina and of where its capillary beds lie) and
  ``retinal_vasculature.capillaries`` (455 parameters of the beds: how they grow, where they meet
  the arterioles and venules, what a field draws of the node table, and the side trees, the crowns
  and the lines of the other kind of field). The growth of the eye reads neither; they take effect
  where ``vessel_network_observer.capillary_fields`` lists a field.
- **Files and window**: ``vessel_network_observer`` and ``vessel_visualizer``.

Every parameter, its unit and its meaning are in ``src/vivarium_eye_vessels/retina/plexus.py``
(``PARAMS``), ``geometry.py`` (``GEOMETRY_PARAMS``), ``layers.py`` (``LAYER_PARAMS``) and
``bed_params.py`` (``PARAMS``). A name that the model does not have is an error: in a
specification at the start of the run, in ``generate`` before anything is grown.
`docs/model.md <docs/model.md>`__ describes what the important parameters do, with the
measured effect of several of them. Two cautions: a change to a growth parameter gives another
eye, not the same eye with one feature altered; and the rules of growth are calibrated for the
time step of the shipped specification (the simulation warns when the step is too long for the
spacing of the tissue sites).

Depth and capillary beds
------------------------

The eye of the node table is one layer of arterioles and venules. On a finished eye the package
builds the **capillary beds of a square field** and gives every vessel of the field its depth.
The result is a *network*: the arterioles and venules that the field draws of the node table,
each at its depth, four capillary beds between them (of the nerve fibre layer, superficial,
intermediate and deep) and the vessels that tie the beds to each other and to the trees, cut
into straight pieces. The OCTA instrument of the next section takes its vessels as such a
network.

.. code-block:: python

   from vivarium_eye_vessels.retina import capillaries, interchange, network, plexus

   seed = 123456
   state = plexus.run(seed)                        # the eye, about 7 seconds
   table = network.vessel_network(state, seed)     # its node table
   nodes, segments, meta, layer_grid = capillaries.network(state, table, (0.0, 0.0), 3.0)
   interchange.save("eye_fovea", nodes, segments, meta, layer_grid)    # four files, 8.9 MB
   nodes, segments, meta, layer_grid = interchange.load("eye_fovea")

   len(nodes), len(segments)                       # 137,688 nodes and 144,819 pieces of vessel
   (segments["kind"] == 3).sum()                   # 129,211 of the pieces are capillaries
   nodes["depth"].max()                            # 0.170 mm below the inner limiting membrane

``capillaries.network(state, table, centre, side)`` builds the field of ``side`` mm about
``centre`` (mm; the fovea is the origin) in 10 to 15 seconds, here without side trees: the field
has 137,688 nodes and 144,819 pieces of vessel in 8.9 MB. ``interchange.save`` writes it
as four files whose names begin alike: the nodes (``x``, ``y`` and ``depth`` in mm, and a
``pressure``), the segments (one row per straight piece: its two nodes, the ``radius`` of its
lumen, its ``kind``: 1 artery, 2 vein, 3 capillary; its ``bed``: 0 to 3, or 4 between beds; its
``role``, one of twelve; ``flow`` and ``speed``), the surfaces of the layers of the retina on a
grid of 20 um, and a description. The files hold the field and a margin of 0.4 mm about it. A
simulation writes the same four files for every field that its specification lists
(``vessel_network_observer.capillary_fields``, under `Running the simulation`_).

What a field is, and what it is not:

- **There are two kinds of field.** Without side trees, the default of the parameters, every bed is
  grown by rules of a growing tip, and a field draws the arterioles and venules that a fundus
  photograph shows, with short stems for the thinner ones (``stems: 1``; with ``stems: 0`` every
  row of the node table). This is the kind that was measured row by row on networks. *With side
  trees* (``capillaries.network(state, table, centre, side, {"side_trees": 1})``) the drawn vessels
  wind, make a small corner where a branch leaves them (devices of the drawing, and no findings
  about how vessels grow), are thinner towards their ends and branch on down to capillaries, and
  the beds are laid in lines, fine vessels at an even distance from each other: in the superficial
  bed they run from the arteries to the veins beside them, in the deep bed they join each other, as
  small streams do, on their way to small venule trees, its *crowns*, at the feet of the venules
  that drain it. This is what ``octa_dataset`` and the shipped specification ask for. The first
  such field of an eye takes one to two and a half minutes, in which its trees are grown once for
  all its fields. The numbers of its trees and of its superficial bed were chosen against five
  published pictures of the superficial slab, 3 mm at the fovea, and those of the two deeper beds
  by a search over the settings of the deep bed and of the camera together, on numbers of four
  published pictures of the deep slab of one device, and then by readers, AI vision models, who put
  versions of the same eyes in the order of their likeness to these. Forty-one of all these numbers
  were then set anew by such readers beside 73 scans as a device saves them (`docs/model.md
  <docs/model.md>`__, 12.15).
- **Nothing is drawn from a random generator.** Every choice is a hash of the eye and of a place
  in its tissue, so the beds change nothing of the eye of a seed, and the same place of an eye
  holds the same capillaries in every field that holds it, as far as that was measured: a field
  is built with 1.5 mm of tissue about what it saves (`docs/model.md <docs/model.md>`__, 12.11).
  The bed of a seed is the same on one machine and numerical library, in every field and every
  process. Another machine can build grown beds that differ in a few nodes of a thousand, and
  side trees, crowns and lines that differ in whole branches.
- **The pattern of the grown beds was built and measured outside the package**, with a generator
  that the tests call the prototype, and was carried in rule for rule: given that generator's
  random numbers, the package builds its networks of three eyes piece for piece.
- **Blood** is solved only where it is asked for (``capillaries.network(..., flow=True)``), and
  what it gives is a diagnostic of a build, not the blood of an eye: the solve forces the
  demand of the tissue through every arteriole that reaches the beds, whatever its vessels can
  carry, and the pressures that this needs are such as no eye has. No picture or label is to
  be made with its speeds: ``octa_dataset`` scans the eyes that it grows without a solved
  flow (`An OCTA instrument: what is there`_).
- **Not in the package**: a bed of the nerve fibre layer in sheets (the bed that is there is a
  first rule, long parallel capillaries); a flow that is even; capillaries in the masks of
  ``vessel_dataset``; and a command that writes the networks of a whole eye
  (``octa_dataset`` writes those of its scenes, and a simulation those of the
  fields that its specification lists). A field lies on the finely meshed part of the retina,
  and the largest that was built so far has 12 mm, at the fovea (1,256,253 nodes, in a minute
  and 1.5 GB).

The modules, all in ``vivarium_eye_vessels.retina``: ``tissue`` (random numbers that are fixed in
the tissue of an eye), ``layers`` (the layers of the retina of one eye, the avascular zone of its
capillaries, where each bed lies and how much of it is asked for, and the depth of a drawn vessel),
``hemo`` (the viscosity of blood in a small vessel, Poiseuille's law and the pressures of a
network), ``interchange`` (the files of a network and the rules that make a network of them),
``bed_params`` (the 455 parameters of the beds), ``wiring`` (what a field draws of the node table,
and which beds the end of a tree feeds or drains), ``fields`` (what the beds read of an eye in one
box), ``beds`` (the growth of one bed), ``side_trees`` (the side trees of the drawn vessels of an
eye), ``crowns`` (the small venule trees by which a deep bed in lines drains), ``drains`` (how much
of a bed drains through each of its pieces), ``downhill`` (the ways on which a deep bed in lines
drains to its crowns), ``lines`` (a bed in lines), ``places`` (where the beds meet the trees),
``nerve_fibre`` (the bed of the nerve fibre layer, behind an interface through which it can be
exchanged) and ``capillaries`` (one field). ``vnv.capillary_anatomy`` measures a network: 72
quantities, 24 of which name the source of their value.

The layers of an eye do not need the eye to be grown:

.. code-block:: python

   import numpy as np

   from vivarium_eye_vessels.retina import layers

   seed = 123456
   model = layers.Layers.of_seed(seed)                  # or layers.Layers.of_state(state)
   x, y = np.array([-1.0, 2.0]), np.array([0.0, 0.0])   # mm: 1 mm temporal, 2 mm nasal of the fovea
   model.thickness(x, y)["gcl"]        # ganglion cell layer: 0.050 and 0.041 mm
   model.boundaries(x, y)["z_bm"]      # Bruch's membrane, the whole retina: 0.335 and 0.318 mm
   model.bed_depth(3, x, y)            # the deep capillary bed: 0.142 and 0.146 mm below the surface
   model.zone_outline()                # (2880, 2): the avascular zone of the capillaries, 0.51 mm^2 here

`docs/model.md <docs/model.md>`__, section 12, describes all of this, what it was measured
against and what is not there.

An OCTA instrument: what is there
---------------------------------

The package holds a model of an OCT angiography (OCTA) instrument: the device that shows the
vessels of the retina, capillaries included, as en face pictures of slabs of its depth. **It
is under construction.** It takes the vessels of a field with their depths, as the network of
the section above, and its command renders eyes of the model: it grows an eye, builds the field
of every scene with its capillary beds and scans it::

  (vivarium_eye_vessels) :~$ octa_dataset scans --eyes 0-9

That is a whole command. It grows ten eyes with side trees and writes, for the field of 3 mm at
the fovea of each, a scan under the preset ``plex_3mm_export`` with its labels and with the truth
in depth, in the directory ``scans``. The preset is set to look like the files that a PLEX Elite
9000 saves: its numbers were fitted, outside the package, on 73 scans of a public set (AROMA),
and forty-one numbers of the side trees and of the capillary beds were chosen by readers beside
the same scans. ``plex_3mm_matched`` gives the same eyes the look of printed pictures, which have a
harder contrast; its numbers were set on nine published ones, five of the superficial and four of
the deep slab. ``octa_dataset OUT --eyes 0-9 --presets plex_3mm_matched,plex_3mm_export`` gives
every eye in both looks.

**These pictures do not pass for real ones yet.** Readers that were AI vision models, not graders
and not ophthalmologists, saw the scans that this command wrote of twelve eyes that nobody had
looked at among 48 saved ones: eight readers for either slab, each of them six scans of either
kind. Of the deep slab they called 25 of 48 scans of the model real and 29 of 48 saved ones. But
two of the twelve scans hold the trace of a blink, which readers took for the mark of a real one:
all 25 calls came from the five who were shown such a scan, and the three others had every picture
right. Sixteen more readers saw deep scans of twelve other eyes without a blink: they called none
of 64 of the model real and all of 64 saved ones. Since 31 December 2026 the deep beds of two eyes
differ in 30 numbers, and the camera is set anew: of such scans of the same eyes sixteen new
readers called 12 of 64 deep ones real, and 59 of 64 saved ones, and eight others 11 of 32
superficial ones, and 25 of 32 saved ones. Of the superficial slab of before the first readers
called 47 of 48 scans of the model real and 13 of 48 saved
ones: they took the one for the other. Eight other readers a slab marked whether the finest vessels
look like a spider's web (1) or like tiny arteries and veins (7): in the superficial slab 5.2 for
the model and 5.2 for saved scans, in the deep one 4.6 and 4.1, and for beds without side trees
under the same preset 2.1 and 2.8. `docs/validation.md <docs/validation.md>`__, section 7.12, has
all of it, and the signs that readers name. Beside four published pictures, with the vessels of
before and under ``plex_3mm_matched``, readers called 20 of 32 superficial pictures of the model
real and 17 of 32 published ones, and 9 and 24 of 32 deep ones (section 7.9 there). No reader has
seen other fields. 30 scans of the set are kept back for a check, but start values of the preset
for the events of motion rest on them as well. No other preset is fitted, and no rule of a label is
calibrated. No command and no test of the package repeats one of these comparisons. What is there,
in ``vivarium_eye_vessels.octa`` and ``vivarium_eye_vessels.vnv``:

- ``octa.presets``: eight presets, each a device as numbers with the source of every number
  (``EVIDENCE``): AngioVue, Triton and PLEX Elite, each at 3 and at 6 mm; ``plex_3mm_matched``, the
  PLEX Elite at 3 mm with 62 numbers set anew outside the package, most of them by searches against
  published pictures or by readers, and with twenty rules of the chain on that are off in these
  six, among them a drift of the eye from one line of a scan to the next, a deep slab whose vessels
  are dimmer where the scan shows a vessel above them, and a brightness of its own for every small
  vessel of that slab; and ``plex_3mm_export``, that one with the numbers of its look fitted on
  scans as the device exports them and with twenty-eight rules on (`docs/model.md <docs/model.md>`__,
  sections 13.3 and 13.5). **No other preset is fitted**: the numbers are published values,
  assumptions and start values. Three of the eight carry a notice of their own (`Licences`_).
- ``octa.surfaces`` and ``octa.scene``: the surfaces between the layers of a retina, and the scene
  of a network for a preset: its A-scans, the lumen of every vessel in depth cells of 5 um, the
  slabs that the device cuts, and the share of its full signal that each vessel gives for the speed
  of its blood and, where a preset asks for it (``octa.uneven``), for itself. A scene is built once
  for an eye, a field and a device.
- ``octa.randomise``: the settings of a single scan (``Acquisition``) and a randomiser that
  draws them for training data (``draw``), by which a seed is the same scan at every amount of
  randomisation.
- ``octa.acquire``, with ``octa.compose`` and ``octa.motion``: one scan of a scene. The chain has
  the beam, the law by which a vessel that fills a part of the beam gives a part of the signal,
  speckle, the projection of every slab, the copies that vessels leave in the slabs below them,
  their removal, what a slab can lose with them and the grey that this can leave, the reflectance
  of a scan (signal strength, tilt, vignette, shadows), the static noise of the tissue, what the
  movement of the eye leaves (B-scans that were taken beside their place, one after the other
  where a preset has a drift, bright and dark lines, blinks) and the display of the device.
  ``acquire(scene, seed)`` gives the nominal scan of a device, and the record of the shot says
  what acted where.
- ``octa.labels``: the labels of a shot. They are drawn from the network, never detected in
  the picture, and lie where the scan acquired what they mark: the lumen, the kind and the bed
  of the vessels, their centre lines, the avascular zone, the most that the scan can show of a
  slab (``visible_<slab>``, which is more than a grader draws), a label by each of five rules
  that imitate the graders of public label sets (``POLICIES``: records of words and numbers,
  start values but for two), and maps of where the scan left its marks.
- ``octa.truth``, with ``octa.tubes``: the truth in depth of a scene. For every voxel of a
  field, one A-scan wide and 5 um deep, it says how much of the voxel is lumen and which vessel
  is the widest in it, with its kind, its bed and its calibre, and where the centre lines run.
  It is drawn from the network as tubes in space, by one rule and from nothing else, and it is
  geometry: no picture of a device, no signal and no noise. It shows a network as it is:
  where an eye of the model has a fault of depth (lumens that lie through each other, a
  vessel in a layer in which it does not belong) the truth shows it and counts it, and mends
  nothing. Beside it, and never called truth, are what the depth cells of the instrument
  hold and what one scan could show.
- ``octa.depth_scan`` and the command ``octa_depth_scan``: a noisy scan in depth of a truth
  volume, with a label for every voxel. Its noise and its false copies follow one real eye.
- ``octa.dataset`` and the command ``octa_dataset``: scans with their labels as a data set,
  with the network and the truth in depth of every scene, of eyes that the command grows or
  from networks that it is given.
- ``vnv.octa_measures`` and ``vnv.octa_continuity``: the measurements of such a picture, by
  one code for the export of a device and for a rendering: 123 numbers a scan (118 of its
  superficial picture and 111 of a deeper slab) with the rule by which the two are to be
  compared and a bench of straight vessels with the published numbers that it is held against,
  a measure of how far the rows of a picture lie aside of each other, and ten numbers on how
  open and how broken a capillary bed is, read at equal length of line.

Not there: a preset that is fitted on scans and held against others, calibrated label rules, a
report that holds rendered pictures against real ones, and a picture in depth (the instrument
makes no volume of signal). The truth in depth of eyes of the model was measured once, on eight
scenes of eight eyes without side trees: what it holds and costs, and the faults of depth of
those eyes, among them vessels through each other on the nerve head, of which the truth is no
model (`docs/model.md <docs/model.md>`__, sections 10, 13.7 and 13.11). It was held against no
real volume. A network can also be made by hand; the bench makes one of straight vessels:

.. code-block:: python

   from vivarium_eye_vessels.octa.acquire import acquire
   from vivarium_eye_vessels.octa.labels import labels
   from vivarium_eye_vessels.octa.presets import PRESETS
   from vivarium_eye_vessels.octa.randomise import Acquisition
   from vivarium_eye_vessels.octa.scene import FLAT_DEPTHS_UM, build_scene
   from vivarium_eye_vessels.octa.surfaces import flat
   from vivarium_eye_vessels.vnv import octa_measures

   # vessels of 6.5, 20 and 64 um through a field of 3 mm, 62 um deep in a flat retina
   nodes, segments, meta, places = octa_measures.parallel_vessels([6.5, 20.0, 64.0], 3.0, angle_deg=10.0)
   scene = build_scene(nodes, segments, meta, flat(FLAT_DEPTHS_UM), PRESETS["plex_3mm"])
   scan = Acquisition(background=0.0, tails=0.0, motion=0.0)   # speckle and nothing else
   shot = acquire(scene, seed=1, acquisition=scan)
   shot.images["superficial"]   # the picture as the device exports it: 300 x 300 grey levels
   shot.linear["superficial"]   # before the display, in units of V, the plateau of wide vessels:
                                # along their axes the three vessels read 0.33, 0.73 and 1.00

   shot = acquire(scene, seed=1)        # the nominal scan: noise, tails and the motion of the device
   made = labels(scene, shot)           # 59 arrays on the grid of the pictures
   made["lumen_superficial"]            # the share of every pixel that lies over lumen
   made["visible_superficial"]          # the most that this scan can show of the slab
   made["displacement_um"]              # how far every A-scan read from its place

``octa_dataset`` writes scans with their labels as a data set. It grows the eye of every number
that it is given, which is the eye of that seed, builds the field of every scene with its capillary
beds (`Depth and capillary beds`_) and scans it. Without other words the preset is
``plex_3mm_export``, the field is that at the fovea and the eyes have side trees. ``--presets``,
``--fields`` and ``--scans-per-scene`` ask for others and for more, and ``--params`` takes a YAML
file with other parameters of the eye, of its beds, of a preset, of the randomiser or of the label
rules: ``capillaries: {side_trees: 0}`` gives the older bed. With ``--networks`` the command reads
networks in the exchange format of the package (``vivarium_eye_vessels.retina.interchange``)
instead, one for every eye and field of view::

  (vivarium_eye_vessels) :~$ octa_dataset scans_of_networks --eyes 0-9 --presets angiovue_3mm,plex_3mm --fields fovea --networks networks

**Scans in depth.** ``octa_depth_scan`` draws of every network of a data set the noisy volume that
a research system would give, with the vessel, its kind and its bed in every voxel. In the file
``in_depth.yaml`` are the numbers of an eye whose vessels lie nearer to the depths of the one real
eye that was read so::

  layers:
    with_bed: [40.0, 80.0]
    svp_level: [0.45, 0.45, 15.0, 25.0, 0.18, 0.1, 1.05]
    dcp_depth: [-1.0, 6.0]
  capillaries:
    middle_line_amount: 1.1
    middle_line_lumen: 1.15
    middle_level_um: 7.0
    deep_eyes_differ: 0
    downhill_from_mm2: 0.0
    deep_line_amount: 1.35
    deep_line_lumen: 0.95
    deep_held_um: [7.0, 13.0]
    deep_line_wander_deg: 35.0
    deep_line_around: 0.3
    crown_arms: [2, 3]
    crown_long: 0.07
    crown_trunk: [0.05, 0.15]

::

  (vivarium_eye_vessels) :~$ octa_dataset scans --eyes 0-9 --params in_depth.yaml
  (vivarium_eye_vessels) :~$ octa_depth_scan scans/networks volumes --scans 2

With ``--device plex`` the scans follow the flow cubes of a PLEX Elite 9000 instead, fitted to both
eyes of one person. A network that practised on such scans read the eyes of a second person better
than one that practised on the others (``docs/validation.md``, 7.15).

Each is one or two healthy eyes on one device: a start for work on methods in depth, not a validated instrument (``docs/model.md``, 13.13;
``docs/validation.md``, 7.13).

For every scan a data set holds the picture of every slab, one file with all labels, what the
scan could show in depth (``shown/``) and a row of a table. For every scene (an eye, a field and
a preset) it holds the four files of its network (``networks/``), a truth volume (``truth/``),
the depth cells of the instrument (``cells/``) and a row, and the places where a drawn artery
crosses a drawn vein are a table of their own, with which of the two is on top in the volume.
With them come a ``README.md`` that is computed from the run and says what the pictures and the
truth volumes are not, with the lines of code that read a volume, and a ``DATA_DICTIONARY.md``.
An eye that the command grows is scanned without a solved flow, so that every vessel gives its
full signal, and ``--flow`` is for networks that are given. The data set says which of its
scenes have a network with side trees, in the column ``side_trees`` of its scans and in its
README, with what is known of such networks and of pictures of them. One eye (``octa_dataset
scans --eyes 12``) took 137 seconds, 101 of them for its network, and 1.0 GB on a four-core
machine that did nothing else, and wrote 16.5 MB.

`docs/model.md <docs/model.md>`__, section 13, describes the chain as far as it is built and
what it assumes, and `docs/validation.md <docs/validation.md>`__, section 7, how it is tested.

Validation
----------

The subpackage ``vivarium_eye_vessels.vnv`` compares simulated eyes with the expert vessel
labels of the 15 healthy eyes of the public HRF database, and measures the capillary beds of
fields. Each of the first five commands takes a model specification as an optional argument
and uses the shipped one without it::

  (vivarium_eye_vessels) :~$ vnv_report                # two scorecards for eight seeds, in vnv_report/
  (vivarium_eye_vessels) :~$ vnv_contact_sheet         # the figure at the top of this page, in docs/vnv/
  (vivarium_eye_vessels) :~$ vnv_growth_gif            # the animation at the top of this page, in docs/vnv/
  (vivarium_eye_vessels) :~$ vnv_blind_panel tiles --seeds 21,22,23 --av-seeds 24,25   # tiles for graders
  (vivarium_eye_vessels) :~$ vnv_blind_panel score ratings_*.json --key blind_panel_key
  (vivarium_eye_vessels) :~$ vnv_capillary_report      # the capillary beds of eight eyes, row by row, in vnv_capillary_report/

``vnv_report`` needs nothing but the package: the measurements of the real eyes are packaged.
The commands that show real masks download the expert masks and labels of the HRF eyes on first
use (about 30 MB, cached under ``~/.cache/vivarium_eye_vessels``). ``vnv_contact_sheet`` and
``vnv_growth_gif`` overwrite the figures in ``docs/vnv/`` when they are run from the root of the
repository, so that a change to the model shows as a change of the pictures. A blind panel
takes seeds that nobody has looked at, which is why ``vnv_blind_panel tiles`` has no default
seeds, and writes its answer key to ``blind_panel_key/``, apart from the tiles. What each step
measures, what it found and how to run a blind panel with human graders is in
`docs/validation.md <docs/validation.md>`__.

``vnv_capillary_report`` grows eyes with the defaults of the package (seeds 2001 to 2008
unless ``--seeds`` names others), builds fields of them with their capillary beds and their
blood, under both rules for what a field draws of the node table, and measures every field
with ``vnv.capillary_anatomy``: 72 quantities, each with the value that it has in real eyes
or that any network must have. It writes ``summary.md``, tables of every row and of every
number, and pictures of two beds, which are geometry (the lumens of a bed, drawn by the rule
of the masks of a dataset) and no images of a device. Eight eyes take 75 minutes;
``vnv_capillary_report --seeds 11,12 --field 0,0,1.2 --no-far-fields`` measures one small
field of two eyes in three to four minutes. A row is read by itself: the report adds nothing
up and does not count how many rows are met. Its directory is data and stays out of the
repository, and the command does not write into a directory that holds an earlier report
unless ``--resume`` tells it to go on with that one.

How realistic is it?
--------------------

The simulated eyes have the plan of a healthy posterior pole (optic disc and fovea in place, two
temporal arcades round a vessel-free centre, alternating arterioles and venules, trunk calibers
that are right in the mean, the nasal trunks excepted, and differ from eye to eye, those of the
arterioles about two thirds as much as in real eyes and those of the venules four fifths as much
or more) and, drawn the way an expert labels a photograph, they agree with 15 real eyes on most
of what was measured. With the eight seeds of the report (101 to 108), 31 of 49 anatomical
quantities lie within one tolerance of their target in the mean and 3 lie more than two
tolerances away (32 and 3 with thirty seeds, the eight among them), and the mean of 30 of the 31
image statistics lies inside the range of the real eyes (of all 31 with thirty seeds). These
counts depend on the eyes that are drawn: another eight seeds (1 to 8) give 30 quantities within
one tolerance, 5 beyond two and 29 of 31 statistics. A single simulated eye falls outside the
real range in 6.2 of the 31 statistics with the eight seeds of the report, which happen to be a
wide draw of the caliber trait, and in 4.3 with thirty eyes, where a single real eye does in
3.7.

They do not pass for real: in the latest of four blind panels the model of this package, as it
was then, was rated 5.8 out of 10 for realism on black-and-white tiles and 5.7 on artery/vein
tiles against 7.3 and 8.4 for expert masks of real eyes, and one of its 24 ratings said "real"
(one judge, one artery/vein tile), the only such rating among 258 ratings of simulated images in
the four panels; the judges were AI vision models and not ophthalmologists or trained graders,
so no human has graded these images, and in that panel 14 of their 45 ratings of real masks said
"simulated". What gave the simulated eyes away was, first, the optic disc (the trunks meet in
one point as a star of straight spokes, where real trunks form an irregular knot beside a hollow
cup), then a vessel that seems to link the superior and the inferior vessels temporal to the
fovea, a sunburst of twigs round the macula, vessels drawn as strokes of constant width,
arteries and veins that run as rails, and eyes at the thin end of the caliber trait that were
drawn too sparse.

Four things were changed in the model after that panel. How much the caliber of the vessels
differs from eye to eye (``eye_caliber_sd``) was narrowed from 0.07 to 0.055, the value at which
the amount of vessel in a drawing differs between simulated eyes as it does between the real
masks; sparse and heavy drawings are rarer and still occur. The last step of development no
longer cuts off a vein that cannot leave the plexus edge of an artery, which had cost about one
eye in a hundred a part of its venous tree. The vessels round the fovea sweep in from the side
of the disc, as those of real eyes do, where they had run straight at the fovea from every side
(``foveal_lean``); and the vessels of the upper and of the lower half meet nearer to the
horizontal temporal of the fovea (``raphe_sep``). By the last two every seed is another eye than
the panel saw. No panel has judged the eyes as they are now. Of drawings of the macula alone
nine readers, AI vision models as well, called 7 of 36 real before the vessels swept in and 13
of 36 after it; nine others called 5 of 36 real with the vessels swept in and the two halves as
far from the horizontal as before, and 10 of 36 with them nearer to it. Of expert masks they
called 31 and 34 of 36 real. The evidence, with every number that was missed, is in
`docs/validation.md <docs/validation.md>`__.

No human grader has judged the capillary beds. The beds **with side trees** were chosen against
published OCT angiograms, five of the superficial and four of the deep slab, and forty-one of
their numbers then anew beside 73 scans as a device saves them. What AI vision models said of
their pictures is told above (`An OCTA instrument: what is there`_). What those readers name
against a deep scan is that the places where its vessels gather are too many, too even and too
complete, that its pieces are short and kinked where a capillary of a saved scan can be followed
farther, that density, brightness and sharpness are the same from corner to corner, that no soft
grey bands lie where a wide vessel runs above, and that the dark middle is large. In a superficial
one they see a joined net where a saved scan has separate short strokes, one closed rim about the
dark middle, and wide vessels that are notched from row to row with dark margins beside them; most
took these for the signs of a real eye. The capillaries of one bed, the intermediate one, are
thinner than those of the superficial bed, for the sake of the pictures. Beds **without side
trees** were measured on networks: fields of eight eyes of before the vessels swept in, row by
row, and some rows read outside their tolerance. A field draws fewer arterioles and venules than
graders label on angiograms (2.7 mm of labelled vessel per mm^2 where the graders of ROSE-O drew
4.4, and 8 crossings of an artery and a vein where 17 are marked), the meshes are less closed than
measured, lumens run through each other in places, the bed of the nerve fibre layer is a first
rule of long parallel capillaries, and the blood that can be solved for a field is not the blood
of an eye. `docs/model.md <docs/model.md>`__, section 10, lists the differences of both, and
`docs/validation.md <docs/validation.md>`__, sections 3.9 and 7.8 to 7.12, has every row.

Data of real eyes and their terms
---------------------------------

Real data from several sources are used with this package, and their terms differ.

- **HRF** (fundus photographs with expert vessel labels) is public. The commands that show real
  masks download the labels on first use; the package itself holds only numbers measured on
  them.
- **ROSE** and **ROSE-O** (OCT angiograms of the central retina with expert labels; Ma et al.
  2021, Hao et al. 2022; https://doi.org/10.5281/zenodo.12775880) are released by their authors
  on request, "for academic research use only". With this package they may serve as a
  calibration target for simulated vascular data and as a test of methods that were trained on
  simulated images, by someone who has asked the authors for them. The rules of this project
  for them have no exception:

  - no ROSE image or label goes into this repository, into the package, into a dataset made
    with it, or into anything public, as a file or as part of a figure;
  - numbers measured on ROSE may be published, with a citation of the dataset (of ROSE-O the
    package holds two, the crossings of an artery and a vein that are marked on its images and
    the length of the vessels that are labelled on them, as values that the capillary beds are
    measured against; what the OCTA instrument holds of ROSE-1 is said below, with the real
    OCTA pictures behind its numbers);
  - network weights trained or fine-tuned on ROSE are not distributed;
  - commercial use, by anyone, needs the permission of the dataset's authors.

- **Real OCTA pictures behind the numbers of the instrument.** The numbers of the device presets,
  of the randomiser and of the label rules are published values, assumptions and start values, but
  for those of the look of ``plex_3mm_export``, which were fitted on scans of AROMA; and some of
  the start values were fitted on, or read from, the exports of real devices and the labels of
  public sets: ROSE-1 (above), OCTAGON (Díaz et al. 2019; CC BY-NC 4.0), AROMA (CC BY 4.0), the
  control eyes of a study on Edmond (CC0 1.0), UT-FSOCTA (free for non-commercial scientific
  research), the traced regions of Giarratano et al. 2020 (CC BY 4.0) and OCTA-500 (Li et al. 2024;
  Creative Commons Attribution, by the page of the set at its host). Those of ``plex_3mm_matched``,
  and those of the side trees and lines of the capillary beds, were matched to numbers of published
  pictures, five of the superficial and four of the deep slab, from five articles under CC BY 4.0
  (Sacconi et al. 2020, Singer et al. 2020, Terheyden et al. 2020, Kawai et al. 2021, Zheng et al.
  2026); forty-one of those of the vessels were then chosen anew beside scans of AROMA. The package
  holds numbers of them and no picture, cites each where its number stands (``EVIDENCE`` and
  ``RANDOMISER_EVIDENCE`` of ``octa.presets``, ``octa.randomise.EVIDENCE``,
  ``octa.labels.POLICY_EVIDENCE``) and downloads none of them. The presets whose numbers rest on
  OCTAGON or on UT-FSOCTA carry a notice of their own (`Licences`_). Numbers that were measured on
  a whole label set, its test part included, are marked as start values that are to be measured
  again on the training part: those of ``angiovue_3mm`` and of the presets that carry them, which
  rest on all 39 scans of ROSE-1, nine of which are its test folder, and three numbers of the label
  rules. Until they are, a method that was trained on renderings of such a preset, or on such a
  label, has not left that test part unseen, and a result on it is not to be reported as if it had;
  the ``README.md`` of every data set names the numbers of its run of which this holds.
  `docs/validation.md <docs/validation.md>`__, section 1, has the records and their terms.

Licences
--------

The package is under the BSD 3-Clause licence of ``LICENSE``. Three presets of the OCTA
instrument, ``angiovue_3mm``, ``triton_3mm`` and ``triton_6mm``, carry a notice of their own. It
stands at the head of ``src/vivarium_eye_vessels/octa/presets_noncommercial.py``, the module that
holds these presets, and in ``presets_noncommercial_notice.txt`` beside it, which is shipped with
the package. ``vivarium_eye_vessels.octa.presets.terms(name)`` gives the notice of a preset
(``NOTICE``; None for the other presets), and a data set in which one of the three rendered
a scan holds it in its ``README.md``, in its ``dataset.json`` and in the folders of its harness.
The help of ``octa_dataset`` marks the three presets, and a run with one of them prints a line
that says so.

Documentation
-------------

- `docs/model.md <docs/model.md>`__: the model for a scientist: the anatomy it aims at with the
  published numbers, each stage of development as the code implements it, the parameters, what
  is not modelled, known differences from real eyes, performance, in its section 12 the
  capillary beds of a field and the depth of its vessels (the layers of the retina, the rules
  by which a bed grows, the blood of a field, and what is not there), and in its section 13
  the OCTA instrument as far as it is built.
- `docs/validation.md <docs/validation.md>`__: the reference data, the model of camera and
  labeller, the scorecards with every result, the measurements on the capillary beds row by
  row, the blind panels, how to repeat each step, and the measures of an OCTA picture with
  the tests of the instrument.
- `docs/comprehensive_review.md <docs/comprehensive_review.md>`__: the review of the earlier
  model that led to its replacement, and what became of each of its findings.
- ``CHANGELOG.rst``: what changed and when.

The earlier model
-----------------

Until this model replaced it, the package grew vessels as the frozen trails of particles that
forces steered through a three-dimensional eye, remodelled them with a Poiseuille flow solve and
was tuned against a score of 33 image statistics. That model is in the history of the
repository; the last revision that holds it complete is commit ``091564c``::

  (vivarium_eye_vessels) :~$ git show 091564c:README.rst      # one file as it was
  (vivarium_eye_vessels) :~$ git checkout 091564c             # the whole repository as it was

A review of it (`docs/comprehensive_review.md <docs/comprehensive_review.md>`__, 107 findings)
found the texture of its images close to a retina and its anatomy wrong: trunks looped and
doubled back, arteries crossed arteries, a first-order vein ran through the macula and calibers
were unrelated to the tissue a vessel fed. The score it was tuned against could not see any of
this: the model already scored inside the range of real eyes. The review concluded that the
growth core had to be replaced, not tuned further. That model grew its intermediate and deep
capillary plexus with the eye. In this one the eye itself has a single layer, and the
capillary beds are built on the finished eye, field by field (`Depth and capillary beds`_).

Development
-----------

::

  (vivarium_eye_vessels) :~$ pytest                # all tests: about an hour on four cores that other jobs share
  (vivarium_eye_vessels) :~$ black --check .       # formatting, line length 94
  (vivarium_eye_vessels) :~$ isort --check .       # order of imports

The tests need no display and no downloaded data: with nothing in the cache, 143 of the 6515 tests
are skipped and the others pass. The 17 tests that need the HRF data are skipped until it is in the
cache: 14 need the expert masks and labels, which any command that shows real masks fetches, and 3
compare the analytic field of view with the dataset's own masks of the field, which no command
fetches (``vivarium_eye_vessels.vnv.reference_data.fetch_hrf_fov_masks()`` does). One hundred and
twenty-five more tests read data that is not distributed and are skipped without it: 104 hold the
capillary beds to the generator with which their pattern was built and measured (its modules, three
of its eyes and its networks, 370 MB), 3 hold the measurements on a network to networks that
earlier generators of capillary beds made, and 18 tests of the OCTA instrument read test networks
that are not part of the repository (``octa_gate/`` in the cache directory). One more, which looks
for copies of cached files in the repository, is skipped while the cache directory holds no data
set; no test needs a real OCTA picture. The Python lines of this page are run by a test as they are
written.

As one process the tests of everything but the OCTA instrument take 2.8 GB of memory where every
data set is cached: the fields of the capillary beds that the tests share stay in the process while
the tests that measure the real labels take theirs, and handing back to the system what a test file
has freed does not lower that peak. With nothing in the cache, as the build on GitHub runs them,
all tests as one process held 2.4 GB in one run. As the three processes below, one after the other,
each stays under 2 GB. The largest that a test starts holds a scene of the OCTA instrument at the
largest pattern that its data set command takes, of an eye with side trees: 1,833 MB in the last
run, of the 2,048 MB that the test allows. The second command leaves out the two files of the
measures of the instrument, which the first runs::

  (vivarium_eye_vessels) :~$ pytest tests/test_octa_*.py tests/test_vnv_octa_*.py
  (vivarium_eye_vessels) :~$ pytest tests/test_vnv_*.py --deselect tests/test_vnv_octa_continuity.py --deselect tests/test_vnv_octa_measures.py
  (vivarium_eye_vessels) :~$ pytest tests --ignore-glob='tests/test_octa_*' --ignore-glob='tests/test_vnv_*'
