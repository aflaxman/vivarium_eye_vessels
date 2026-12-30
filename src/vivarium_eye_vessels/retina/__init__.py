"""Generator of retinal arteriole and venule trees: plexus first, then remodelling by flow.

A primitive capillary plexus spreads over the retina from the vessels of the optic nerve
head, fastest where it is fed best and last around the macula; arterial supply and
venous drainage are routed through it and remodelled by flow into two trees, whose
vessels are then given their calibers and their smooth courses. The package has no
Vivarium dependency:

- :mod:`~vivarium_eye_vessels.retina.plexus` is the growth engine. ``init_state(seed,
  params)`` builds the anatomy of an eye, its tissue sites and the vessels on its nerve
  head; ``step(state)`` advances development by one time step and returns False once it
  is complete; ``run(seed, params)`` does both. ``PARAMS`` holds every parameter (mm,
  days, flow in mm^2 of tissue supplied). ``avascular_zone_radius(state["anat"],
  theta)`` is the outline of the planned foveal avascular zone of an eye: its radius
  (mm) in the directions ``theta``, radians about the fovea from positive x towards
  positive y. ``eye_anatomy(seed, params)`` is the anatomy of the eye of a seed
  without its tissue and its vessels: what ``state["anat"]`` of that eye holds, entry
  for entry, drawn in milliseconds; ``parameters(params)`` is its ``state["params"]``.
  ``site_demand(state)`` is what the tissue at every site asks of its vessels: one
  number for each of ``state["pts"]`` in mm^2 of tissue supplied, the same at every
  step, as a copy.
- :mod:`~vivarium_eye_vessels.retina.geometry` turns a growth state, at any step, into
  the node table of drawable vessels: ``vessel_nodes(state, params)``, with its
  parameters in ``GEOMETRY_PARAMS``.
- :mod:`~vivarium_eye_vessels.retina.network` works on that node table: one-call
  generation, vessel segments, voxel volumes, files and a summary.
- :mod:`~vivarium_eye_vessels.retina.dataset` writes finished eyes as a dataset for
  testing image-analysis algorithms: the graph of every eye as tables, and masks drawn
  from it in several fields of view (the command ``vessel_dataset``).

Further modules build the capillary beds of an eye and give its vessels their depth, one
square field at a time: ``capillaries.network(state, nodes, centre, side)`` is the
network of a field, its drawn vessels in depth and its four capillary beds between them,
as the four parts of the exchange format. Two commands build fields: one to measure
them (``vnv_capillary_report``, :mod:`~vivarium_eye_vessels.vnv.capillary_report`), and
one to scan them with the model of an OCTA instrument, for every scene of a data set
for which it is given no network (``octa_dataset``,
:mod:`~vivarium_eye_vessels.octa.dataset`). A simulation builds the fields that its
model specification lists and writes the network of each to four files
(``capillary_fields`` of the observer in
:mod:`vivarium_eye_vessels.components.vasculature`); the shipped specification lists
none. The blood of a network is solved where ``flow=True`` asks for it:
the flow and the speed of every piece and the pressure of every node, by a rule that
the module states, with a flow that is conserved and uneven.

- :mod:`~vivarium_eye_vessels.retina.tissue` is randomness that is fixed in the tissue of
  an eye: hashes of the eye, of a use and of whole numbers that name something in the
  tissue (``seed_key``, ``hash_u64``, ``hash01``, ``hash_normal``, ``trait``), also under
  a name that a hash made (``rehash``, ``normal_of``), the cell that names a place
  (``cell_names``), jittered lattices at absolute coordinates (``lattice``,
  ``square_lattice``) and smooth noise, one or several in a stream (``waves``,
  ``noise``). It makes no random generator, so what is built on it leaves the eye of a
  seed as it is.
- :mod:`~vivarium_eye_vessels.retina.layers` gives the retina of an eye its depth:
  ``Layers.of_seed(seed)`` and ``Layers.of_state(state)`` have the thickness of every
  layer and the depth of every boundary at any place, the outline of the avascular zone
  of the capillaries, where each of the four capillary beds is, how much of it there is
  and how deep it lies, what the growth of a bed reads of that (``inner_edge``,
  ``fall``, ``filled``, ``single_sheet``, ``blend``), and the depth of a drawn vessel.
  Its parameters are ``LAYER_PARAMS``, and ``SIDE_TREE_LAYERS`` are the overrides of them
  that a field with side trees has by itself.
- :mod:`~vivarium_eye_vessels.retina.hemo` is blood: its viscosity in a living vessel
  (``relative_viscosity``), the conductance of a piece of vessel (``conductance``), sums
  along a tree (``path_sum``) and the pressures of a network in which inflows and
  pressures are given (``solve``).
- :mod:`~vivarium_eye_vessels.retina.interchange` is the exchange format, version 1, of a
  network, the three-dimensional vessels of one field of one eye: ``save``, ``load`` and
  ``validate``, with the names, types and codes of the format as constants.
- :mod:`~vivarium_eye_vessels.retina.bed_params` holds the parameters of the capillary
  beds, ``PARAMS``, which every module of the beds reads; ``parameters(params)`` merges
  overrides.
- :mod:`~vivarium_eye_vessels.retina.beds` is the growth of one capillary bed in a
  plane. ``grow_bed`` makes a bed of what it is told of the tissue and of the places at
  which the bed meets what was laid before it (``Places``): it chooses the seeds and
  their tips, lets the bed grow, takes out what a bed loses and gives every piece its
  lumen, kind, role and name and the direction in which blood is meant to run
  (``Bed``). Its steps are functions of their own: ``seeds``, ``lattice_places`` and
  ``grow``, and on the graph that growth leaves ``resolve_crossings``,
  ``split_junctions``, ``chains``, ``faces``, ``way_about_the_origin``, ``regress`` and
  ``ways``. The module knows nothing of the retina: what a bed is to be like where, it is
  told by functions of the place, and ``rules(params, bed)`` gives it the rules of a tip in
  one bed.
- :mod:`~vivarium_eye_vessels.retina.doors` is the door of a rule, by which the side trees
  and the crowns are grown, a bed is laid in lines and the deep one drains and is given
  lumens: a ``Door`` says what every number of such a record may be and refuses a number that
  is not that, by its name.
- :mod:`~vivarium_eye_vessels.retina.side_trees` is a generator of side trees of drawn
  vessels, the branches by which arterioles and venules go on down to capillaries, grown
  once for an eye. ``grow`` makes a forest (``Forest``) of plain arrays: the drawn
  vessels in straight pieces, the key of the eye, its capillary lumen, a function of
  places that says where a tree may stand, a box, and the outline of a centre without
  vessels at which some of them arrive. ``cut_by_node`` gives the tree nodes that lie in
  a box, and ``Rule`` holds the numbers of the rule. The module knows nothing of the
  retina. The build of a field reads it where the parameter ``side_trees`` of the beds
  asks for side trees (``capillaries``), and no other module does; the switch is off by
  default, and with it off no field, network, picture or data set is made with a side
  tree.
- :mod:`~vivarium_eye_vessels.retina.crowns` is a generator of the small trees by which the
  deep bed of a field with side trees drains, one about the foot of every collecting venule.
  ``grow`` makes them (``Crowns``) of the feet with their names, a function of places that
  says where a branch may stand, and the capillary lumen; ``Rule`` holds the numbers of the
  pattern. A crown follows from the feet near its own and from no branch of another crown, so
  a field grows those of its built box for itself. The module knows nothing of the retina.
- :mod:`~vivarium_eye_vessels.retina.drains` says how much of a bed drains through each of its
  pieces on the way to the nodes at which the bed drains (``shares``), and by how much a piece
  is wider for that (``wider``); ``Rule`` holds the numbers. The module is given a bed as a
  graph and knows nothing of the retina. In a field with side trees the lumens of the deep bed
  are made so, those of its crowns among them, and of no other bed.
- :mod:`~vivarium_eye_vessels.retina.downhill` is the ways on which a bed in lines drains to
  the feet of its veins, joining each other as small streams do. ``towards_the_feet`` gives
  the direction in which every cell of a lattice drains (``Flow``), of the branches that
  gather at the feet, and ``streams`` the cells through which enough of the bed drains for a
  line; ``Rule`` holds the numbers. The module knows nothing of the retina. ``lines`` lays a
  bed so where it is told to, which is the deep bed of a field with side trees.
- :mod:`~vivarium_eye_vessels.retina.lines` is a capillary bed in lines: fine vessels that
  run from the arteries to the veins beside them, at an even distance from each other.
  ``lay`` makes one bed of the vessels on which its lines stand (``Banks``), some of which
  can keep a zone beside them free of lines, and of functions of the place, and returns it
  as a ``beds.Bed``, as the growth of a bed does; ``Rule`` holds the numbers of the
  pattern. ``Gaps`` is what a build keeps of the rule by which fine capillaries cross the
  gaps of a bed, for those that open when its dead branches go (``Crossings``). With the
  numbers of its ways (``downhill.Rule``) the lines of a bed run to the feet of its veins
  instead. It knows nothing of the retina. In a field with side trees the superficial, the
  intermediate and the deep bed are laid so, and nowhere else is a bed.
- :mod:`~vivarium_eye_vessels.retina.wiring` is the plan of an eye, made once of a growth
  state and its node table and before any field: ``eye_plan(state, nodes)`` has the drawn
  table (what a network draws of the node table, by a rule), the terminals with their twigs,
  and for every terminal a pathway with its kind, its flow and its name. The package has three
  rules, and two parameters of the beds say which a plan takes: ``drawn_table`` (``stems`` 1,
  the default) keeps the wider segments of the node table as they are and lets every thinner
  vessel that leaves one of them end in a short stem, ``every_row`` (``stems`` 0) draws every
  row, and ``drawn_with_side_trees`` (``side_trees`` 1) lays kept segments and stems that thin
  sooner towards their ends, where side trees go on, and that lie beside the segments of the
  node table: they wind. Its parts are
  ``steepened``, ``Meander``, ``shortened``, ``without_steps``, ``tapered`` and ``narrowed``.
  ``x``, ``y`` and ``radius`` of a plan are those of the rows of the node table as a network
  draws them, but for the corners that a field with side trees gives its vessels.
  ``eye_layers`` is the layer model that a plan has without one of its own, and
  ``EyePlan.kept`` keeps with the plan what a module that stands on it makes once for the eye.
- :mod:`~vivarium_eye_vessels.retina.fields` is what the beds read of an eye in one box,
  made of the plan and of the layer model: ``drawn(plan, box, params)`` has the drawn
  vessels of the box in short pieces, with their depth, their crossings and their
  sleeves, and ``BedFields(plan, drawn, box, params)`` the length that is asked of the
  superficial, the intermediate and the deep bed, the axis, the depth, what a bed may
  not enter and the lines about the fovea, as functions of the place: what ``grow_bed``
  takes. Told the side trees of the eye (``BedFields.set_side_trees``), it takes their
  length off what the superficial bed is asked, and told the line about the fovea that
  its vessels make (``BedFields.set_rim``) it reads that in the place of the outline of
  the avascular zone. ``BedFields.free_beside_an_artery`` is the zone beside an artery that
  a bed in lines keeps free, and ``BedFields.intermediate_depth_in_lines`` holds the
  intermediate bed in its thickness where that is laid in lines.
- :mod:`~vivarium_eye_vessels.retina.nerve_fibre` is the capillary bed of the nerve fibre
  layer behind the interface through which it is exchanged: a generator is given what
  stands in a field (``NerveFibreRequest``) and returns the nodes, pieces and joins
  that it adds (``NerveFibreBed``). ``radial_capillaries`` is the one generator of the
  package.
- :mod:`~vivarium_eye_vessels.retina.places` is where the pathways of an eye meet its
  capillary beds in one field. ``superficial_places``, ``intermediate_places`` and
  ``deep_places`` make, bed after bed, the places from which a bed is grown and say what
  every pathway of the field has in the beds so far (``PathwayPlaces``); a deep bed in lines
  has the foot of a collecting venule in the place of the venule. Two rules on the
  graph of a whole field stand with them: ``dead_branches`` says which vessels lie on no
  way from a drawn artery to a drawn vein and go, and ``bare_terminal_ties`` ties a
  terminal at which nothing is left to the nearest node of a bed.
- :mod:`~vivarium_eye_vessels.retina.capillaries` builds one field of an eye:
  ``network(state, nodes, centre, side)`` gives the nodes, the segments, the description and
  the layer grid of its network, which ``interchange.save`` writes as four files.
  ``check_field`` says whether a field lies on the finely meshed part of the retina,
  ``check_parameters`` whether a field can be built with parameters of the beds, as far as
  that is known without an eye (it raises what a field would, and builds nothing),
  ``eye_layers`` is the layer model that a field has without one of its own, and ``PARAMS``
  and ``parameters`` are those of ``bed_params``, given again. With the parameter
  ``side_trees`` at 1 it builds the field with the side trees of its eye, which it grows once
  and keeps with the plan, lays the superficial bed in lines between them, and the two deeper
  beds in lines too, the deep one about its crowns, and gives the vessels a small corner where
  a branch leaves them; the switch is 0 by default. Such a field has the layer model that
  ``SIDE_TREE_LAYERS`` gives where none is given.

A seed is a whole number from 0 up, and a parameter name that ``PARAMS``,
``GEOMETRY_PARAMS``, ``LAYER_PARAMS`` or ``bed_params.PARAMS`` does not have is an
error.

The growth state is a dict. Code outside the engine relies on these entries, and on
``avascular_zone_radius``, ``eye_anatomy`` and ``site_demand``, only:

``state["seed"]``
    The seed of the eye, as ``init_state`` was given it. With ``state["params"]`` it
    says which eye this is: ``eye_anatomy(state["seed"], state["params"])`` is the
    anatomy of the state.
``state["pts"]``
    (n, 2) positions of the tissue sites in mm, those on the nerve head among them. The
    fovea is the origin, the optic disc lies at about (+4.7, +0.5) and +y is superior.
``state["trees"][ARTERY]``, ``state["trees"][VEIN]``
    One object per vascular system with arrays over the n sites: ``par`` (the site
    through which a site is perfused; -1 for the root and for sites not reached),
    ``flow`` (demand downstream of the channel (par[i], i) in mm^2 of tissue supplied:
    the sum of ``site_demand`` over site i and the sites perfused through it; the
    whole retina is about 570), ``attached`` (bool) and the site index ``root``,
    where the central vessel of the system surfaces on the disc. The sites of the
    vessels on the nerve head are attached from the start and carry the demand of the
    nerve head; the retina follows.
``state["anat"]``
    Landmarks of this eye: ``disc`` (2,), ``disc_radius`` (mm), ``fovea`` (2,) and the
    optic cup, the pit of the nerve head beside which the central vessels surface:
    ``cup_radius`` (mm) and ``cup_center`` (2,). The cup is a circle whose centre lies
    temporal of the centre of the disc; in about three eyes of a hundred it reaches a
    little beyond the rim of the disc. Under ``eye`` the anatomy holds the traits of
    the individual eye, drawn when the eye is made, as plain numbers. The geometry
    applies two of them: ``caliber``, a factor on every lumen diameter, and
    ``vein_to_artery``, a further factor on those of the veins. The others are the
    growth engine's own:
    ``faz_radius`` (mm) and ``faz_oval`` (size and elongation of the foveal avascular
    zone), ``h_macula`` (mm, spacing of the tissue sites at the centre of the macula),
    ``couple_reach`` (mm from the centre of the disc, where trunks stop running as
    couples), ``cup_rel`` (the cup radius in disc radii), ``vessel_origin_nasal_rel``
    (how far nasal of the centre of the disc the central vessels surface, in disc
    radii) and ``rim_vessels_planned`` (the number of vessels planned on the nerve
    head).
``state["params"]``
    The parameters in force.
``state["step"]``, ``state["time_days"]``, ``state["done"]``
    Step counter, developmental time and the finished flag.
``state["shared_edges_left"]``
    Present once development is complete: the number of plexus edges in which a venous
    vessel still lies with an arterial vessel, because it could not leave the edge when
    development closed. It is 0 in nearly every eye; about one eye in a hundred keeps
    one such edge, seldom two, as a rule on the nerve head, where a prescribed vessel
    cannot move.

The node table has one row per vessel node (index = node id): ``x``, ``y``, ``z`` (mm),
``parent`` (upstream node, -1 for a root; (parent, node) is a vessel segment), ``radius``
(lumen radius of that segment, mm), ``vtype`` (1 artery, 2 vein), ``layer``, ``link``,
``flow`` (mm^2 of tissue supplied through the segment) and ``site`` (tissue site, -1 for
the nodes that the geometry inserts between sites and where a side branch leaves its
trunk). Arteries come first; within a tree the rows stand in no order of the tree, and
about one row in four stands before its parent. Within an eye the radius is a function
of the flow and the vessel type alone, and no vessel widens downstream. The root of a
system is a row at every step, with the radius that its flow gives: until a vessel
leaves it, it is a node without a segment. The ``attrs`` of the table hold the landmarks
and the traits of the eye under ``"anat"`` (``disc``, ``disc_radius``, ``fovea``,
``cup_radius`` and ``eye`` as plain numbers and lists) and, under ``"stats"``, what the
geometry reports about its own work, for each system under its name.
"""

import functools
from collections.abc import Callable
from typing import Any, ParamSpec, TypeVar

import numpy as np

ARTERY, VEIN = 1, 2
VESSEL_TYPES = (ARTERY, VEIN)
VESSEL_TYPE_NAMES: dict[int, str] = {ARTERY: "artery", VEIN: "vein"}

_Arguments = ParamSpec("_Arguments")
_Result = TypeVar("_Result")


def whatever_numpy_reports(
    function: Callable[_Arguments, _Result],
) -> Callable[_Arguments, _Result]:
    """The function, computing the same however numpy has been told to report an
    exponential that is too small for a number, a division by zero or a number that is
    none.

    A simulation has numpy raise on all of them: Vivarium sets that for the whole
    process when it is imported. In the closed forms of the layers such an exponential
    means zero, and in a measurement a quantity that cannot be measured is a NaN. What
    a decorated function refuses, it refuses itself, in words.
    """

    @functools.wraps(function)
    def computed(*args: _Arguments.args, **kwargs: _Arguments.kwargs) -> _Result:
        """What the function gives while numpy reports nothing."""
        with np.errstate(all="ignore"):
            return function(*args, **kwargs)

    return computed


def check_lengths(
    params: dict[str, Any], defaults: dict[str, Any], any_length: tuple[str, ...], owner: str
) -> None:
    """Refuse a parameter that is a list and was given as something else.

    A parameter whose default is a tuple takes a tuple, a list or an array with as
    many values, unless it is one of ``any_length``. A pair given as one number, or as
    a list of one, would otherwise be misread without a word.
    """
    for name, value in params.items():
        default = defaults[name]
        if not isinstance(default, tuple):
            continue
        listed = hasattr(value, "__len__") and not isinstance(value, (str, bytes, dict))
        if not listed or (name not in any_length and len(value) != len(default)):
            count = "a list of values" if name in any_length else f"{len(default)} values"
            raise ValueError(
                f"Parameter {name!r} of {owner} takes {count}, like {default}; "
                f"got {value!r}."
            )
