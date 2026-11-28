"""Simulation components.

``vasculature`` holds the retinal vasculature model that ``model_spec.yaml`` runs:
``RetinalVasculature`` grows the arteriole and venule trees of one eye with the engine
of :mod:`vivarium_eye_vessels.retina` and owns the state table of vessel elements;
``VesselNetworkObserver`` writes the vessel network to files.

``particles``, ``boundaries``, ``flow``, ``plexus`` and ``observers`` hold the legacy
model that ``legacy_model_spec.yaml`` runs: force-steered particles whose frozen trails
are the vessels.
"""
