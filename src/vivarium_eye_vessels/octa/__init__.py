"""A model of an OCT angiography (OCTA) instrument: what a device makes of the vessels of
one field of one eye.

A device scans the retina, finds the places where blood moves, and exports one en face
picture for each slab of the retina that its software cuts out. The instrument model
takes the vessels of a field as a network with depths
(:mod:`~vivarium_eye_vessels.retina.interchange`) and the surfaces between the layers of
that retina. The package has no Vivarium dependency.

- :mod:`~vivarium_eye_vessels.octa.presets` holds a device, its scan pattern and its
  export software as numbers: the frozen record ``Preset``, the six presets of
  ``PRESETS`` (AngioVue, Triton and PLEX Elite at 3 and 6 mm), and for every number of
  every preset where it comes from (``EVIDENCE``). ``preset(name, **changes)`` gives a
  preset with fields replaced. None of the presets is fitted yet: their numbers are
  published values, assumptions and start values.
- :mod:`~vivarium_eye_vessels.octa.surfaces` gives the depth of the surfaces between the
  layers at any place, from the layer file of a network (``from_layer_grid``) or as
  constants (``flat``), and the top and the bottom of a slab by the rule of a preset
  (``slab_bounds``).

Lengths are um unless a name says mm or pixels (``_mm``, ``_px``). A place is given in
mm in the frame of the growth engine: the fovea is the origin, the optic disc lies at
positive x and +y is superior. A depth is counted downward from the inner limiting
membrane of the layer model at the same place. Brightness is in units of V, the level at
which a picture shows the plateau of its wide vessels.

Importing the package or one of its modules reads no file: a preset is code.
"""
