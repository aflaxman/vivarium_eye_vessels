"""A model of an OCT angiography (OCTA) instrument: what a device makes of the vessels of
one field of one eye.

A device scans the retina, finds the places where blood moves, and exports one en face
picture for each slab of the retina that its software cuts out. The instrument model
takes the vessels of a field as a network with depths
(:mod:`~vivarium_eye_vessels.retina.interchange`) and the surfaces between the layers of
that retina. The package has no Vivarium dependency.

- :mod:`~vivarium_eye_vessels.octa.presets` holds a device, its scan pattern and its export
  software as numbers: the frozen record ``Preset``, the eight presets of ``PRESETS``
  (AngioVue, Triton and PLEX Elite at 3 and 6 mm; ``plex_3mm_matched``, the PLEX Elite at 3 mm
  with some numbers of two searches outside the package, which matched them to published
  pictures of the superficial and of the deep slab together with the vessels that the package
  builds with side trees; and last ``plex_3mm_export``, the same with numbers of its look that
  were fitted, with those vessels, on the medians of the real scans of one public set as the
  device saves them), and for every number of every preset where it comes from (``EVIDENCE``).
  ``preset(name, **changes)`` gives a preset with fields replaced. But for these no number of
  a preset is fitted: they are published values, assumptions and start values. A preset also
  has forms, rules of the chain between which the evidence has not decided: the law of one
  look (``LOOK_LAWS``) with the pairs of repeats that a look is the mean of, the rule by which
  a lumen has its looks (``LOOKS_RULES``), a speckle that is correlated along depth, a tail
  whose weight rises with the calibre and a static noise that grows with the tissue. Every
  preset keeps the forms with which its numbers were set, and no form is changed alone.
  Thirty-six more forms are off unless a preset has them. The first six presets have none on,
  ``plex_3mm_matched`` has twenty, of the first twenty-five below all but ``removal_grey``,
  ``speckle_even``, ``background_from``, ``row_offset_over_um`` and ``gain_rule``, and
  ``plex_3mm_export`` twenty-eight: all but eight of the twenty, those five, and the last
  eleven below. They are: a static noise that comes in
  clusters (``clusters`` of a zone of the noise), one that a row has in part in common
  (``rows``), one that is fainter where the zone holds more tissue (``thin_power``), one whose
  grain is drawn out into short strokes (``strokes_px``) and one that leans to bright values
  (``skew``), a share of its flow that a slab loses to the removal of projections where a
  vessel lies above it (``removal_loss``), a faint copy of that vessel that the removal leaves
  there (``removal_grey``), and a fainter one where the slab shows little flow of its own
  (``removal_near``), a level that the removal takes from the noise of the slab, which it
  leaves the rougher (``removal_noise``), a noise that is the stronger where the slab shows
  more flow about the place (``noise_beside_flow``), a speckle of its own of a slab below the
  first (``speckle_below``), one that evens out over wide vessels, so that they are smooth
  (``speckle_even``), a background of its own that such a slab loses in the place of the local
  one of the display (``removal_background``), a soft grey of such a slab about the vessels
  that lie above it (``removal_haze``), one about the feet of the venules that rise from it
  (``foot_grey``) and a faint one in patches of the tissue (a record ``Veil``), a signal of
  the capillaries of the two deeper beds that differs from vessel to vessel (a record
  ``Uneven``), a speckle whose A-scans are alike as far as the beam reaches (``speckle_rule``,
  with the words of ``SPECKLE_RULES``), a local background of the picture held at a level
  (``background_most`` of a ``Display``), one of what lies above a level, which leaves plain
  noise as it is (``background_from``), a second background over a wider reach
  (``background_wide``), an offset of a row that is read about every place of it
  (``row_offset_over_um``), a gain of a scan that moves the white of the display alone
  (``gain_rule``, with the words of ``GAIN_RULES``), the gaps of thin vessels in which no red
  cell passed (a record ``Gaps``) and a drift of the eye, which lays every B-scan a little
  aside of the one before it (``drift_um``, ``drift_even`` and ``drift_back`` of a
  ``Motion``); and beside these twenty-five the seams of a scan, B-scans at which the eye
  makes a step that the B-scans after them keep, less what ``drift_back`` takes away
  (``seam_rate``, ``seam_um`` and ``seam_again`` of a ``Motion``), an offset of a row that is
  a factor on the row and leaves its black black (``row_offset_rule`` of a ``Display``, with
  the words of ``ROW_RULES``), a curve of the display that bends near the white
  (``shoulder``), a loss to the removal that goes with a power of what lies above the slab
  (``removal_power``), a removal that goes by the mean of what lies above over a reach
  (``removal_reach_um``) and one that does less to the noise of a slab where that shows little
  flow of its own (``removal_noise_near``), a share of the lost flow that comes back as a soft
  grey (``removal_even``), a wide background of its own of such a slab (``removal_wide``), a
  blur that is another across the rows of a picture than along them (``smooth_across``), a
  speckle that is alike between neighbouring B-scans (``speckle_across``) and a share of
  the flow that is spread over the places about it, more at some rows and places of a scan
  than at others (a record ``Sharpness``). A form of these thirty-six that is off leaves every
  array as it is, and has no evidence. ``FORMS`` is the one list of the forms, with what each
  is and the value with which it is off, and ``forms_of(preset)`` gives those of a preset.
  ``looks_gain`` is the expected largest of some looks and ``plateau_gain(preset, speckle)``
  the unit V of a picture. ``digest(preset)`` is one text for all fields of a preset,
  ``rests_on_all_scans(name)`` the numbers of a preset that still rest on test pictures of a
  label set, and ``NOT_CLAIMED`` what a preset must not be taken to claim, with
  ``NOT_CLAIMED_OF_ITS_CUT``, the lines of it that are of the bounds of its slabs. A preset
  may bring a number of the randomiser of its own (``RANDOMISER``, with
  ``RANDOMISER_EVIDENCE``). Three presets carry a notice: ``NONCOMMERCIAL`` names them,
  ``NOTICE`` is the notice, and ``terms(name)`` gives it for a preset that carries it and None
  for the others.
- :mod:`~vivarium_eye_vessels.octa.presets_noncommercial` holds those three presets,
  ``angiovue_3mm``, ``triton_3mm`` and ``triton_6mm``, number by number with their
  evidence, under the notice, which stands at its head (``NOTICE``) and in the text
  file beside it, ``presets_noncommercial_notice.txt``. With them it holds what else
  rests on the pictures behind them: two lines of what a preset must not be taken to
  claim, the shape of the motion with which the scans of the three are drawn, and
  what two more numbers of the randomiser were set against. The module is numbers and
  text; :mod:`~vivarium_eye_vessels.octa.presets` makes the presets of it and answers
  for all of them.
- :mod:`~vivarium_eye_vessels.octa.surfaces` gives the depth of the surfaces between the
  layers at any place, from the layer file of a network (``from_layer_grid``) or as
  constants (``flat``), and the top and the bottom of a slab by the rule of a preset
  (``slab_bounds``). Two of its surfaces follow from others by the older slab rule of
  the Zeiss software, by which the PLEX Elite presets cut: ``ZEISS_OPL`` lies 110 um
  above the surface fitted to the pigment epithelium (``RPE``), and ``ZEISS_IPL`` below
  the inner surface by 0.7 of the thickness from ``ILM`` to ``ZEISS_OPL``, which is 0.7
  of the depth of ``ZEISS_OPL`` where the inner surface lies at depth 0. The superficial
  and the deep slab of ``plex_3mm_matched`` and of ``plex_3mm_export`` meet some way above
  ``ZEISS_IPL``.
- :mod:`~vivarium_eye_vessels.octa.raster` draws the straight pieces of a network on a
  grid, with numpy alone: how much of every pixel lies over lumen in every depth cell of
  5 um, how much of that is moving blood, and the looks that the lumen has there by one
  of two rules (``occupancy``); the same cover without depth for the pieces of a kind or
  of a bed (``coverage``); and the lines and strokes that labels are made of (``lines``,
  ``strokes``, ``values_of``), a piece of which may be drawn in a window of its own
  (``Windows``). It knows nothing of a device: it is given places in the pixels of its
  grid and radii and depths in um.
- :mod:`~vivarium_eye_vessels.octa.scene` is all of a picture that does not depend on a
  single scan. ``build_scene(nodes, segments, meta, surfaces, preset, centre)`` lays out
  the A-scans of the preset, the fine grid and the depth cells (``Grid``), has the
  raster draw every cell, cuts the slabs of the preset at every A-scan and gives every
  piece of the network the weight of its flow (``flow_weight``), under a preset with an
  ``uneven`` and from the top of its slab ``deep`` down (``SLAB_OF_THE_SHARES``) times the
  share of its signal that the piece gives. A ``Scene`` is not
  changed afterwards: it has the cells (``Scene.cell``), the slabs, the pieces, each
  with the numbers of its two nodes, counts and notes, and it keeps for later scans what
  was computed for the width of a beam, until it is told to let go of it
  (``Scene.forget_beams``), and says how many bytes that is (``Scene.cached_nbytes``).
  ``check_network`` refuses, by the name of the
  entry, a network that the instrument cannot read, and ``check_preset`` a preset whose
  pattern cannot be laid out; ``border_um`` says how far beyond its field a preset reads
  a network; and ``legacy_network`` makes a network of before the exchange format had a
  version into one that is read, and refuses a network of the format, which is read as
  it is. The counts of a scene say how many of its pieces are longer than the 15 um that
  a piece is to be at most (``segments_over_15um``), and its notes that the flow of a
  network was not solved. A role of the exchange format is read by what it is
  and never by its number or its name: of a piece the instrument asks whether it is a
  drawn vessel, and where it writes a role itself, it finds the role in the tables of
  the format.
- :mod:`~vivarium_eye_vessels.octa.randomise` holds what differs between two scans with
  one device: the frozen record ``Acquisition`` with the fourteen settings of a scan
  (``Acquisition()`` is the nominal scan, ``QUIET`` the scan that shows the noise-free
  signal and nothing else), and ``draw(preset, seed, amount, population, only,
  params)``, the settings of the scan of a seed for training data. A seed is the same
  scan at every ``amount`` and for both populations, only weaker or with fewer of its
  artifacts.
  ``PARAMS`` holds the rates and spreads of the settings and ``EVIDENCE`` where each
  comes from. The scans of a preset that brings a number of them of its own
  (``presets.RANDOMISER``) are drawn with that number, and ``parameters(params,
  preset)`` gives the numbers of a scan of a preset: those of ``params`` in the place
  of those of the preset, and those in the place of the randomiser's.
  ``STREAMS`` numbers the streams of random numbers of the whole instrument
  and ``generator(seed, stream, *key)`` gives the generator of one; a seed is a whole
  number from 0 up (``checked_seed``). One stream, ``plateau``, belongs to no scan: the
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
- :mod:`~vivarium_eye_vessels.octa.motion` draws what the movement of the eye leaves in the
  scan of a seed, as arrays and without a picture. ``plan(preset, seed, volume, motion,
  blinks)`` gives the ``Plan`` of one volume: for every B-scan its displacement in um, by its
  events and, for a preset that has them, by the drift of the eye and by the seams of the
  scan, after each of which the B-scans stay aside but for what ``drift_back`` takes away, the
  strength of its bright line, the gain of its dark line, its small raise and whether a blink
  took it, with the events and the blinks as they were drawn. ``strips(preset, seed, motion)``
  gives the displacement of every row and of every column of the merged picture of a device
  with two volumes, and ``strips_drawn`` lists the strips. ``shifts(grid, volume, offset_um,
  strips, reach)`` gives the shift of every A-scan of a volume in whole fine pixels, with the
  A-scans whose shift the reach cut; so the steps of a drift that the A-scans read are longer
  than those of its plan; ``reach_px(preset, beam_fwhm_um)`` is how far the beam of a scan
  lets an A-scan be displaced; and ``texture`` and ``rise`` say how far the bright lines raise
  every A-scan towards free flow. A displacement is (dx, dy) in um in the frame of the eye,
  and an A-scan with the shift (sx, sy) reads a map of the fine grid sx fine columns to the
  right of its own place and sy fine rows above it. A seed is the same scan at every
  ``motion``: the events of less motion are the first events of more, its drift is the same
  walk with smaller steps, and its seams are among those of more, with smaller steps as well.
  The acquisition draws the plan of every scan that it makes.
- :mod:`~vivarium_eye_vessels.octa.acquire` is one scan of a scene. ``acquire(scene, seed,
  acquisition, slabs)`` draws the motion of the scan, lays the beam of the scan over every
  depth cell (``cell_under_beam``), reads the cells at the A-scans, each at the place to which
  it is displaced (``cells_at_a_scans``, which a scene keeps for the width of a beam and the
  scan without a displacement; ``mostly_displaced`` says of which volume it keeps nothing;
  ``parts_to_lay_again`` and ``cell_in_parts`` lay the beam again where displaced A-scans
  read, for the labels as well), lays the gaps of thin vessels on them for a preset that has
  gaps (``share_in_gaps``, ``with_gaps``) by the looks of blood about a place
  (``looks_about``), counts from the top the looks of blood that each A-scan sees
  (``looks_seen``), gives every cell the speckle of the largest of its looks
  (``speckle_normals``, ``largest_look``), projects every slab (``project``) and, a second
  time, the cells above a slab for the tail that the vessels above leave in it (and once more,
  under a preset with ``removal_loss``, ``removal_grey``, ``removal_haze`` or
  ``removal_noise``, for what the slab loses with that tail, for the greys that are left there
  and for what is left of its noise), dims the B-scans of dark lines and takes those of a
  blink away, merges the volumes and smooths them (``merged``, across the rows by
  ``smooth_across`` times the width along them), spreads a share of the flow of every slab
  over the places about it for a preset that has a ``sharpness`` (``share_spread``,
  ``spread_out``), composes every slab of its flow, its tail and its static noise, with what
  comes back of the flow that the removal took under one with ``removal_even``, raises the
  bright lines, and displays and exports the pictures (``processed``, which lays the haze of
  the removal and the greys of a ``foot_grey`` and of a ``veil`` on, ``white_of_shot``,
  ``grey_levels``, ``exported``). It returns a ``Shot``: the exported picture of every slab
  that was asked for, the same before the display curve in units of V, the noise-free signal,
  for a slab from which the device removes projections the picture before the removal, and a
  record of what acted where, with the scene that it is a scan of (the preset, the field with
  its centre, the network and one text for its vessels and slabs), the forms of the preset
  that the pictures were made with (``forms``), the reflectance of the scan, the masks of
  where a tail acted, how much of its flow a slab lost to the removal and what came back of it
  (``lost_to_removal``, ``back_from_removal``), the share of the flow that the scan spread
  (``share_spread``) and what moved: the events and the blinks of every volume, the strips,
  the displacement of every B-scan, the shift with which every A-scan read its cells
  (``shift_px``), and maps of the lines that were raised, dimmed or lost. ``acquire`` takes
  every scan: ``Acquisition()`` is the nominal scan of the device, ``Acquisition(motion=0)``
  the nominal scan without motion and ``Acquisition(background=0, tails=0, motion=0)`` the
  scan with speckle and nothing else, but for what a preset has of these: the gaps, the share
  of a ``sharpness`` that is the same everywhere, and the greys about the feet of venules and
  in patches. ``check_scan(preset, seed, acquisition, slabs)`` refuses what ``acquire`` would
  refuse of a preset and of the settings of a scan, without a scene and without a picture:
  whoever makes many scans asks it of each before the first is taken. ``check_shot(scene,
  shot)`` refuses, by what differs, a shot that is no scan of a scene: the labels and what a
  scan could show in depth ask it first. ``ends_of_filter`` says how many pixels from its
  centre the filter of a beam ends.
- :mod:`~vivarium_eye_vessels.octa.compose` is what a scan lays beside the flow of a
  slab, and the rule by which a slab is composed. ``reflectance`` gives the reflectance
  of a scan at every A-scan from its signal strength, its tilt, its vignette and the
  shadows of its floaters; ``flow_factor`` and ``noise_gain`` what that makes of flow
  and of noise. ``zone_fields`` draws the random fields of the two noise zones of a
  preset for a scan, and ``static_noise`` gives the noise of a slab from them: at every
  A-scan the largest of K values, K growing with the thickness of the tissue there; a
  zone that has no thickness at an A-scan, as the inner zone in a pit, gives its noise
  there only to a slab whose rule holds the rule of the zone, so the deep slab of a pit
  has the noise of the outer zone alone. Given a number in the place of a field it is
  the level that the noise of a place stays below in that share of all scans.
  ``tail_weights`` is the weight of the copy that the vessels above a slab leave in it,
  one number or by the calibre of the vessel. ``composed`` makes the slab of the three:
  the largest of flow times the flow gain of the slab, tail and noise, and where the
  device removes projections the flow that stands out from what is left of the tail
  (``Composition``, with the slab before the removal and three masks).
  ``lost_to_removal`` is the share of its own flow that such a slab loses
  under a preset with ``removal_loss``, by what the scan shows of the vessels above it or,
  with a ``removal_power``, by that power of it; ``above_about`` gives the mean of what
  the scan shows there over a ``removal_reach_um``. ``back_from_removal`` is the soft grey
  that comes back of the lost flow under a preset with ``removal_even``,
  ``grey_of_removal`` the grey that is added to the slab under one with ``removal_grey``,
  by what the scan shows above it as well, times ``share_of_own_flow`` under one with
  ``removal_near``, ``noise_after_removal`` what one with ``removal_noise`` leaves of the
  static noise, more of it where the slab shows little flow of its own under one with
  ``removal_noise_near``, and ``rise_beside_flow`` by what one with ``noise_beside_flow``
  multiplies that. ``grey_at_feet`` is the soft grey of a preset with ``foot_grey`` about the
  places at which venules rise from the slab (``Slab.feet``), and ``grey_in_patches`` the
  faint one of a preset with a ``veil`` where the slab holds vessels of its own, which a scan
  shows with its grain (``grain_of_scan``).
- :mod:`~vivarium_eye_vessels.octa.labels` gives a shot its truth. ``labels(scene, shot,
  slabs, fine, policies)`` returns arrays on the grid of the exported picture, each drawn from
  the network and the record of the shot and never detected in the picture: the lumen of every
  slab, kind and bed, the calibre, centre lines thinned to one pixel, the avascular zone, the
  most that the scan can show of a slab (``visible_<slab>``: the vessels whose expected
  picture value stands above the level that hides a vessel in this scan, before the display of
  the device, which can leave some of its pixels black; it is more than a grader draws), the
  label of every policy, and where the scan left its marks (the masks of where a tail acted,
  bright and dark lines, blinks, how far an A-scan read from its place and how far apart two
  volumes read, and the reflectance). A ``Policy`` is the rule of a public label set as a
  record of words and numbers, which says which vessels its graders mark and how they draw
  them; the code that draws reads the record and knows no policy by its name. ``POLICIES``
  holds the start values of five, none of them fitted, ``POLICY_EVIDENCE`` where each of their
  numbers comes from, ``CALIBRATIONS`` the calibrations of the large-vessel label that were
  run for pictures of this chain (none), and ``LABELS`` the type, the unit and the definition
  of every label. A whole drawn vessel, which a policy keeps or drops as one, is the chain of
  drawn pieces between two forks, found by the numbers of the nodes of the pieces: a network
  has no name for it. The labels take every shot that the acquisition makes and follow its
  scan: a label lies where the picture has what it marks, also in a B-scan or a strip that the
  movement of the eye displaced, by the shift of every A-scan in the record. A share of a
  device with two volumes is the mean of what each volume read; a line and a stroke are drawn
  as the first volume read, and what a drift of the eye leaves between two rows, which no
  A-scan read, lies on the nearer of the two. What hides a vessel in a scan is the level of
  its static noise and, in a slab from which the device removes projections, what is left of
  the tail of the vessels above; what a vessel is expected to show is its flow less what the
  reflectance of the scan, a dark line and a blink take of it. The labels ask the composition
  for all three, and for what such a slab loses of its flow to the removal; a grey that the
  removal leaves lies under a vessel and beside it alike and moves no vessel in or out of a
  label but by the black and the grey levels of the display. Where a preset has gaps, what a
  vessel is expected to show is less what they take of it in the mean of all scans: where the
  gaps of one scan lie is in no label. A ``sharpness`` is in the labels: what a vessel is
  expected to show is spread as the scan spread its flow.
- :mod:`~vivarium_eye_vessels.octa.tubes` holds the rule of the truth in depth and
  nothing else. A piece of vessel is every point within its lumen radius of the
  straight line between its two nodes, and the lumen of a network is the union of its
  pieces. ``shares(tubes, plane, top_um, step_um, count, use, shifts, band)`` draws
  that union on the voxels of a plane of A-scans and of depth cells: the lumen of every
  voxel in whole units of sample lines along the beam (20,480 to a voxel of 5 um), the
  widest piece with lumen in it, the widest piece whose axis passes through it, and the
  kinds and the beds that are there. ``Tubes`` holds the pieces as arrays in um and
  ``Plane`` the A-scans with their sample lines (``lines_per_a_scan``); ``check_tubes``
  refuses by name what cannot be drawn, and ``lines_inside`` says how many sample lines
  a lumen along the beam can have inside it (at ``PLACES`` places a side, for a lumen of
  at most 400 um and of at most ``MOST_LINES_ACROSS`` = 320 lines across). The module
  knows no scene, no file and no table, computes with sums, differences, products,
  quotients and square roots of 64-bit numbers and imports numpy alone.
- :mod:`~vivarium_eye_vessels.octa.truth` makes the truth in depth of a scene: what the
  network has in every voxel of a field, one A-scan wide and 5 um deep. ``volume(nodes,
  segments, meta, layer_grid, centre_mm, field_mm, a_scans)`` gives the arrays of a
  truth file from the tables of a network, drawn by the rule of the tubes and by
  nothing else: of a preset it reads the field and the A-scans. With the shifts of one
  volume of a scan, in the frame of the eye, it draws the truth as that volume read it.
  They are the lumen of a voxel in whole units (``UNITS`` = 20,480 to a voxel), the
  hard label ``vessel``, the widest piece with its kind, bed and calibre, the centre
  line, every kind and bed that is there, and the layer of the voxel among the eleven
  surfaces of the layer file, on a depth axis of ``CELLS`` = 64 cells from cell
  ``FIRST_CELL`` = -4 that grows in blocks only where a lumen needs it
  (``depth_axis``), with the place of every voxel in two arrays. ``check`` holds that
  the arrays are of one mind, ``tubes_of`` is the one place where the numbers of the
  tables become those of the rule, ``measures`` gives the numbers of the row of a
  scene, with every kind and every bed drawn by itself (a drawing of the rule that
  makes the lumen of its group and no other array over the voxels, and is let go
  before the next), ``crossings`` measures at every listed crossing of a drawn artery
  and a drawn vein which of the two is on top in the volume, and
  ``through_each_other`` counts on the graph of the network what no drawing tells from
  a junction: the pairs of pieces whose lumens lie through each other where their axes
  cross, and the length of the vessels that are not drawn inside the lumen of a drawn
  one. Beside the truth, and never truth: ``cells`` gives what the depth cells
  of the instrument hold over the field, level tubes with the radius that a preset
  draws, with the cells of every slab; ``against_cells`` counts where the two rasters
  part; ``shown`` says for one scan where an A-scan could have shown flow, which it
  could not where a blink took its B-scan or the reflectance took the flow to nothing;
  ``shown_beyond`` counts the voxels that a scan could have shown in depth cells of the
  scene outside the axis of the truth; and ``displaced`` counts the A-scans of a scan
  that read another place. ``flipped`` gives the arrays of any of these files as an eye
  is written as a left eye, and turns those of such a file back, the shifts of its scan
  among them, ``digest`` the SHA-256 of the arrays of a file, and ``VOLUMES`` describes
  every array of the three files. The command that writes data sets writes all three for
  every data set of networks of the exchange format.
- :mod:`~vivarium_eye_vessels.octa.depth_scan` draws a noisy scan in depth from the arrays
  of a truth volume, on the same grid: the moving power over the noise of every voxel, with
  a grain, the stripes of a moving eye and the false copies that a vessel throws on the
  tissue under it (``scan(arrays, layer_grid, seed)``; ``expected`` gives the same without
  the grain). Its numbers follow one real eye, a healthy fovea read as a raw volume of a
  research system, and no part of that was kept back: a start value for work on depth, no
  validated instrument. It shares no number with the presets. ``IN_DEPTH`` holds the
  numbers of an eye whose vessels lie nearer to the depths of that volume, and the command
  ``octa_depth_scan`` writes such scans with their labels. A second device, ``plex``, has
  the numbers of the flow cubes of a PLEX Elite 9000 of one person.
- :mod:`~vivarium_eye_vessels.octa.dataset` writes scans with their labels as a data
  set, with the truth in depth of every scene, and is the command ``octa_dataset``.
  ``write_dataset(out, eyes, presets, fields, ...)`` builds one scene for every eye,
  field of view and preset (``scene_of`` gives one in memory) and writes, before its
  first scan, the four files of its network, its truth volume, the depth cells of the
  instrument over its field and, last, its row with the rows of its crossings: the truth
  is drawn, measured, written and let go before the cells are made. It then draws and
  takes the scans of the scene, and writes for every scan the pictures of its slabs, one
  file with all its labels, what the scan could show in depth and, last, its row, which
  has for every slab how much of what a label calls visible is black in the picture. Of
  a scan it takes the acquisition, then what the scan could show, then the labels; of
  the scans of a scene those in focus first; and a scene whose cells take more for a
  beam than a bound keeps nothing for beams from one step of a scan to the next, which
  changes no file. No option leaves the network or a volume out; a run of networks of
  before the exchange format writes none of them. ``finish_dataset(out)`` writes from
  the rows what the scans share: four tables (scans, eyes, scenes and crossings), the
  folders in the layout of the evaluation harness with whole eyes on either side of its
  cut, a data dictionary and a README that is computed from the run, with a section on
  the truth in depth: what a truth volume is and what it is not, in numbers of the run,
  and the lines of code that read one. Several commands with eyes of their own may fill
  one directory, and a run that was stopped is taken up again: a scan or a scene without
  its row is made again. It holds every truth file against the digest of its row.
  ``TABLES``, ``NETWORK_TABLES`` (the columns of the two tables of a network and the
  keys of its description), ``PICTURES``, ``labels.LABELS``, ``truth.VOLUMES`` and
  ``other_files`` are the one source of the data dictionary, and
  ``check_dictionary(out)`` refuses a data set that they do not describe.
  ``KNOWN_MISSES`` lists what the pictures are known not to show as real ones do,
  ``DATASET_STREAMS`` numbers the streams of random numbers of the command,
  ``FIXATION_SD_MM`` is the spread of the fixation offset of a scene, and
  ``FORMAT_VERSION`` the version of the layout of a data set. The eyes are all that a
  run has to be told: it scans the field about the fovea under ``plex_3mm_matched``
  where it is told no other. The command reads the networks that it is given. For a run
  that is given none it grows its eyes: the eye of a number is the eye of that seed,
  grown by the growth engine, and the network of every scene is made by the capillary
  model of the package (:mod:`~vivarium_eye_vessels.retina.capillaries`), without a
  solved flow, and with side trees unless the params of the run say ``side_trees`` 0 in
  the section ``capillaries``. A network that is given and was built with side trees is
  taken as any other. A data set says which of its scenes have such a network, as far as
  the descriptions of the networks say by their key ``side_trees``: in the column
  ``side_trees`` of its scans, in ``dataset.json`` and in its README, which says what
  side trees are and, under ``plex_3mm_matched`` and ``plex_3mm_export``, what readers made
  of such pictures.
  Every scan of a data set is rendered as the randomiser draws it, with its motion and
  its blinks. A run that cannot be made is refused before anything is written: one whose
  networks do not hold its scenes, as far as their descriptions say, one that is to grow
  its eyes with a solved flow, with a parameter that a model of the eye does not take or
  with a value of the capillary beds with which no field is built, as far as that is
  known without an eye (``capillaries.check_parameters``), one of which the chain would
  refuse a scan (``acquire.check_scan``), a preset with more than 512 A-scans a side or
  with pictures of more than 1,024 pixels, the bounds at which tests hold a stand-in and
  the scene of a grown eye under 2 GB, a preset whose A-scans lie more than 20 um apart,
  on which no truth in depth is drawn, and one whose A-scans lie less than 0.075 um
  apart, of which the README could not count the sample lines inside a thin lumen
  (``tubes.MOST_LINES_ACROSS``). A data set in which a preset that carries the notice
  rendered a scan says so: its README holds the notice, those presets and the number of
  scans of each, and names the folders of the volumes of their scenes and scans;
  ``dataset.json`` holds their names (``noncommercial_presets``), the scenes of each
  (``noncommercial_scenes``) and the notice (``notice``), and the folders of the harness
  of such a preset the notice as well.

The interface, in the order of its use: ``scene.check_network(nodes, segments, meta)``,
``surfaces.from_layer_grid(grid) -> Surfaces`` or ``surfaces.flat(depths_um) ->
Surfaces``, ``scene.build_scene(nodes, segments, meta, surfaces, preset, centre) ->
Scene``, ``randomise.draw(preset, seed, amount, population, only, params) ->
Acquisition``, ``acquire.acquire(scene, seed, acquisition, slabs) -> Shot`` and
``labels.labels(scene, shot, slabs, fine, policies) -> dict``; and for a data set of
such scans ``dataset.write_dataset(out, eyes, presets, fields, ...)``, which ends with
``dataset.finish_dataset(out)``. A seed of a scan is a
whole number from 0 up, of any size; a negative seed, a fraction, text and a truth value
raise ``ValueError``.

Lengths are um unless a name says mm or pixels (``_mm``, ``_px``). A place is given in
mm in the frame of the growth engine: the fovea is the origin, the optic disc lies at
positive x and +y is superior. A depth is counted downward from the inner limiting
membrane of the layer model at the same place. Brightness is in units of V, the level at
which a picture shows the plateau of its wide vessels. A picture, and every grid that
the instrument draws on, has +y at the top and positive x at the right: row 0 is the
superior edge and column 0 has the smallest x. On a grid a place is (column, row) in
pixels, and pixel (i, j), in row i and column j, has its centre at (j + 0.5, i + 0.5).

Importing the package or one of its modules reads no file: a preset is code.
"""
