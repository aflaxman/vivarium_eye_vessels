E = [
("""  volume has it where its A-scans read, under the reflectance and the dark lines as a flow
  is, and it is merged and smoothed as a flow. It is laid on in the last step but one, when
  the display has taken its backgrounds, before what is left below 0 becomes 0.
""", """  volume has it where its A-scans read, under the reflectance and the dark lines as a flow
  is, and it is merged and smoothed as a flow. It is laid on in the last step but one, when
  the display has taken its backgrounds, before what is left below 0 becomes 0.
- *A faint grey ground in patches*, for a preset that has a ``veil``. Such a slab has it in
  patches of the tissue, the same in every scan of an eye
  (:func:`~vivarium_eye_vessels.octa.compose.grey_in_patches`), times the grain of the scan
  (:func:`~vivarium_eye_vessels.octa.compose.grain_of_scan`). It is added to the grey about
  the feet and goes the way of that one from there on.
"""),
("""**The forms.** Twenty of the things above and of a scene are forms of a preset that are off
unless it has them (:mod:`~vivarium_eye_vessels.octa.presets`): ``clusters``, ``rows``,
``thin_power``, ``strokes_px`` and ``skew`` of the noise, the drift of the eye (``drift_um``
of the motion), ``gaps``, ``removal_loss``, ``removal_grey``, ``removal_near``,
``removal_noise``, ``noise_beside_flow``, ``speckle_below``, ``speckle_rule``,
``removal_background``, ``removal_haze``, ``foot_grey``, ``background_most`` and
``background_wide`` of the display, and ``uneven_flow``, which acts on the signal of the
pieces of a scene. A form that is off leaves every array as it is, to the last bit.
""", """**The forms.** Twenty-one of the things above and of a scene are forms of a preset that are
off unless it has them (:mod:`~vivarium_eye_vessels.octa.presets`): ``clusters``, ``rows``,
``thin_power``, ``strokes_px`` and ``skew`` of the noise, the drift of the eye (``drift_um``
of the motion), ``gaps``, ``removal_loss``, ``removal_grey``, ``removal_near``,
``removal_noise``, ``noise_beside_flow``, ``speckle_below``, ``speckle_rule``,
``removal_background``, ``removal_haze``, ``foot_grey``, ``veil``, ``background_most`` and
``background_wide`` of the display, and ``uneven``, which acts on the signal of the pieces of
a scene. A form that is off leaves every array as it is, to the last bit.
"""),
("""motion=0)`` the scan with speckle and nothing else, and ``QUIET`` the scan that shows
the noise-free signal, but for two things that are the preset's and no setting of a
scan: the gaps of thin vessels, which every scan of a preset with ``gaps`` has, and its
noise-free signal as well, and the soft grey about the feet of venules, which every
picture under a preset with a ``foot_grey`` has, where no blood flows too (``clean`` and
``linear`` do not have it). What moved is in the record of a shot: the events and blinks
""", """motion=0)`` the scan with speckle and nothing else, and ``QUIET`` the scan that shows
the noise-free signal, but for what is the preset's and no setting of a scan: the gaps of
thin vessels, which every scan of a preset with ``gaps`` has, and its noise-free signal as
well, and the greys of a slab that hang on no vessel above it, about the feet of venules and
in patches, which every picture under a preset with a ``foot_grey`` or a ``veil`` has, where
no blood flows too (``clean`` and ``linear`` do not have them). What moved is in the record
of a shot: the events and blinks
"""),
("""motion of every volume and the strips, the speckle of every cell, the places of the
gaps, the noise of every zone, the texture of the bright lines and the places of the
shadows, each from a generator of its own: a setting that switches one of them off
""", """motion of every volume and the strips, the speckle of every cell, the places of the
gaps, the noise of every zone, the grain of a grey ground in patches, the texture of the
bright lines and the places of the shadows, each from a generator of its own: a setting that
switches one of them off
"""),
("""    ``foot_grey`` and ``uneven_flow``);
""", """    ``foot_grey``, ``uneven`` and ``veil``, which are None for a preset without them);
"""),
]
