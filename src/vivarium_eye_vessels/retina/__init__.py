"""Generator of retinal arteriole and venule trees: plexus first, then remodelling by flow.

A primitive capillary plexus spreads from the optic disc as a front that is slow in the
macula; arterial supply and venous drainage are routed through it and remodelled by flow
into two trees. The package has no Vivarium dependency:

- :mod:`~vivarium_eye_vessels.retina.plexus` is the growth engine. ``init_state(seed,
  params)`` builds the anatomy, the tissue sites and two empty trees; ``step(state)``
  advances development by one time step and returns False once it is complete;
  ``run(seed, params)`` does both. ``PARAMS`` holds every parameter (mm, days, flow in
  mm^2 of tissue supplied).
- :mod:`~vivarium_eye_vessels.retina.geometry` turns a growth state, at any step, into
  the node table of drawable vessels: ``vessel_nodes(state, params)``, with its
  parameters in ``GEOMETRY_PARAMS``.
- :mod:`~vivarium_eye_vessels.retina.network` works on that node table: one-call
  generation, vessel segments, voxel volumes, files and a summary.

The growth state is a dict. Code outside the engine relies on these entries only:

``state["pts"]``
    (n, 2) positions of the tissue sites in mm. The fovea is the origin, the optic disc
    lies at about (+4.7, +0.5) and +y is superior.
``state["trees"][ARTERY]``, ``state["trees"][VEIN]``
    One object per vascular system with arrays over the n sites: ``par`` (the site
    through which a site is perfused; -1 for the root and for sites not reached),
    ``flow`` (demand downstream of the edge (par[i], i) in mm^2 of tissue supplied),
    ``attached`` (bool) and the site index ``root``.
``state["anat"]``
    Landmarks: ``disc`` (2,), ``disc_radius`` (mm) and ``fovea`` (2,).
``state["params"]``
    The parameters in force.
``state["step"]``, ``state["time_days"]``, ``state["done"]``
    Step counter, developmental time and the finished flag.

The node table has one row per vessel node (index = node id): ``x``, ``y``, ``z`` (mm),
``parent`` (upstream node, -1 for a root; (parent, node) is a vessel segment), ``radius``
(lumen radius of that segment, mm), ``vtype`` (1 artery, 2 vein), ``layer``, ``link``,
``flow`` (mm^2 of tissue) and ``site`` (tissue site, -1 for nodes inserted between sites).
The root of a system is a row at every step, with the radius that its flow gives: until
a vessel leaves it, it is a node without a segment. The ``attrs`` of the table hold the
landmarks of the eye under ``"anat"`` (``disc``, ``disc_radius`` and ``fovea`` as plain
numbers) and, under ``"stats"``, what the geometry reports about its own work.
"""

ARTERY, VEIN = 1, 2
VESSEL_TYPES = (ARTERY, VEIN)
