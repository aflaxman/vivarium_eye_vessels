"""Verification and validation of the eye vessel simulation.

The harness measures in physical units, compares a simulated eye with real vessel masks
only after drawing it the way a camera and an expert labeller produce such a mask,
checks anatomy on the network itself, and leaves the verdict on realism to a blind
panel rather than to a score:

- :mod:`~vivarium_eye_vessels.vnv.simulation`: build a model specification headless, run
  it and get the vessel network out of it
- :mod:`~vivarium_eye_vessels.vnv.observation`: the observation model, from a node
  table (mm) to the mask an expert would have drawn on a fundus photograph and to the
  artery/vein label that goes with it; the image scale, and the frames and fields of
  view of the reference photographs
- :mod:`~vivarium_eye_vessels.vnv.anatomy`: the anatomy scorecard, read on the network
- :mod:`~vivarium_eye_vessels.vnv.structure`: image statistics, computed alike on
  expert masks and on rendered eyes
- :mod:`~vivarium_eye_vessels.vnv.capillary_anatomy`: measurements on a
  three-dimensional network of the exchange format, for the capillary beds, each with
  the value that it has in real eyes or that any network must have (``TARGETS``; 24 of
  the 72 name the source of their value); these numbers are diagnostics too
- :mod:`~vivarium_eye_vessels.vnv.capillary_report`: the ``vnv_capillary_report``
  command, which grows several seeds, builds fields of them with their capillary
  beds and writes every one of those measurements beside its value, row by row,
  with the reach of the rules of the beds, the cost of a field and pictures of the
  beds; there is no sum of the rows
- :mod:`~vivarium_eye_vessels.vnv.report`: the ``vnv_report`` command, which grows
  several seeds and writes their scorecard and image statistics with a summary; the
  numbers are diagnostics
- :mod:`~vivarium_eye_vessels.vnv.panel`: the blind panel (``vnv_blind_panel``):
  shuffled tiles of simulated and real masks, instructions for the judges and the scores
  of their ratings
- :mod:`~vivarium_eye_vessels.vnv.contact_sheet`: the ``vnv_contact_sheet`` command,
  several seeds above the expert masks of real eyes
- :mod:`~vivarium_eye_vessels.vnv.animate`: the ``vnv_growth_gif`` command
- :mod:`~vivarium_eye_vessels.vnv.reference_data`: download and cache the public
  reference data (HRF expert masks, fields of view and artery/vein labels)

``data/`` holds what was measured once on the 15 healthy HRF eyes: the frame of every
photograph and the hand of its labellers, the anatomy targets and the image statistics.
A model is therefore drawn and evaluated without downloading anything; the vessel masks
and the artery/vein labels are fetched only to show real eyes beside simulated ones and
to derive those measurements again. The field of view of a photograph is the analytic
form of the dataset's mask, which the packaged frames give; the dataset's own masks are
used only where they are asked for, and are fetched by
``reference_data.fetch_hrf_fov_masks``.
"""
