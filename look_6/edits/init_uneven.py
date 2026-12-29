E = [
("""is changed alone. Eighteen more forms are off unless a preset has them. The first six presets have
  none on, ``plex_3mm_matched`` has all of them, and ``plex_3mm_export`` six. They are: a
  static noise that comes in clusters (``clusters`` of a zone of
  the noise), one that a row has in part in common (``rows``), one that is fainter where
""".replace("is changed alone.", "  is changed alone.", 1), """  is changed alone. Twenty-one more forms are off unless a preset has them. The first six
  presets have none on, ``plex_3mm_matched`` has all but ``removal_grey``, and
  ``plex_3mm_export`` six. They are: a static noise that comes in clusters (``clusters`` of a
  zone of the noise), one that a row has in part in common (``rows``), one that is fainter where
"""),
("""  soft grey of such a slab about the vessels that lie above it (``removal_haze``) and one
  about the feet of the venules that rise from it
  (``foot_grey``), a local background of the picture held at a level
  (``background_most`` of a ``Display``), a second background over a wider reach
  (``background_wide``), the gaps of thin vessels in which no red cell passed (a record
  ``Gaps``) and a drift of the eye, which lays every B-scan a little aside of the one
  before it (``drift_um``, ``drift_even`` and ``drift_back`` of a ``Motion``). A form of
  these eighteen that is off leaves every array as it is, and has no evidence. ``FORMS`` is
""", """  soft grey of such a slab about the vessels that lie above it (``removal_haze``), one
  about the feet of the venules that rise from it
  (``foot_grey``) and a faint one in patches of the tissue (a record ``Veil``), a signal of
  the capillaries of the two deeper beds that differs from vessel to vessel (a record
  ``Uneven``), a speckle whose A-scans are alike as far as the beam reaches
  (``speckle_rule``, with the words of ``SPECKLE_RULES``), a local background of the picture
  held at a level
  (``background_most`` of a ``Display``), a second background over a wider reach
  (``background_wide``), the gaps of thin vessels in which no red cell passed (a record
  ``Gaps``) and a drift of the eye, which lays every B-scan a little aside of the one
  before it (``drift_um``, ``drift_even`` and ``drift_back`` of a ``Motion``). A form of
  these twenty-one that is off leaves every array as it is, and has no evidence. ``FORMS`` is
"""),
("""  raster draw every cell, cuts the slabs of the preset at every A-scan and gives every
  piece of the network the weight of its flow (``flow_weight``). A ``Scene`` is not
""", """  raster draw every cell, cuts the slabs of the preset at every A-scan and gives every
  piece of the network the weight of its flow (``flow_weight``), under a preset with an
  ``uneven`` times the share of its signal that the piece gives. A ``Scene`` is not
"""),
("""  number from 0 up (``checked_seed``). One stream, ``plateau``, belongs to no scan: the
  unit V of a preset whose speckle is correlated along depth is computed on it.
""", """  number from 0 up (``checked_seed``). One stream, ``plateau``, belongs to no scan: the
  unit V of a preset whose speckle is correlated along depth is computed on it. Three,
  ``lines``, ``patches`` and ``veil``, belong to the tissue of an eye.
- :mod:`~vivarium_eye_vessels.octa.uneven` draws numbers of the tissue for the pictures of
  its small vessels, by the seed of the eye and by places in it, so that they are the same in
  every scan. ``shares(nodes, segments, seed, uneven)`` is the share of its signal that every
  piece of a network gives under the ``Uneven`` of a preset: it goes with a number that
  changes slowly along a line of capillaries (``partners`` says how lines run on from strand
  to strand, ``LEAST_ANGLE_DEG`` and ``PIECES_OF_A_DIRECTION`` by which angle, and
  ``along_lines`` makes the number) and with a ``smooth_number`` of the place. The patches of
  a ``Veil`` go by a ``smooth_number`` as well.
"""),
("""  (``processed``, which lays the haze of the removal and the grey of a ``foot_grey`` on,
  ``white_of_shot``, ``grey_levels``, ``exported``). It returns a
""", """  (``processed``, which lays the haze of the removal and the greys of a ``foot_grey`` and of
  a ``veil`` on, ``white_of_shot``, ``grey_levels``, ``exported``). It returns a
"""),
("""  ``Acquisition(background=0, tails=0, motion=0)`` the scan with speckle and nothing
  else, but for the gaps and the soft grey about the feet of venules of a preset that
  has them. ``check_scan(preset, seed, acquisition, slabs)`` refuses what ``acquire``
""", """  ``Acquisition(background=0, tails=0, motion=0)`` the scan with speckle and nothing
  else, but for the gaps and the greys about the feet of venules and in patches of a preset
  that has them. ``check_scan(preset, seed, acquisition, slabs)`` refuses what ``acquire``
"""),
("""  that. ``grey_at_feet`` is the soft grey of a preset with
  ``foot_grey`` about the places at which venules rise from the slab (``Slab.feet``).
""", """  that. ``grey_at_feet`` is the soft grey of a preset with
  ``foot_grey`` about the places at which venules rise from the slab (``Slab.feet``), and
  ``grey_in_patches`` the faint one of a preset with a ``veil`` where the slab holds vessels
  of its own, which a scan shows with its grain (``grain_of_scan``).
"""),
]
