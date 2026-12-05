"""Simulation components.

``vasculature`` holds the retinal vasculature model: ``RetinalVasculature`` grows the
arteriole and venule trees of one eye with the engine of
:mod:`vivarium_eye_vessels.retina` and owns the state table of vessel elements;
``VesselNetworkObserver`` writes the vessel network to files and, for the square fields
that it is asked for, the vessels of each field in depth with its capillary beds.

``vessel_visualizer`` holds ``VesselVisualizer``, which shows the retina in a window
while its vessels develop and switches itself off where there is no display.

``model_specifications/model_spec.yaml`` runs the three together.
"""
