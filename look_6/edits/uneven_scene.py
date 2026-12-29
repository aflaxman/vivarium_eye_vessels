import re
text = open("SCRATCH/mend/src/vivarium_eye_vessels/octa/scene.py", encoding="utf-8").read()
begin = text.index("def uneven_shares(")
end = text.index("# ----------------------------------------------------------------------------\n# what a scene is made of")
E = [
(text[begin:end], ""),
(
'''preset holds), and the flow weight of a piece (:func:`flow_weight`, :func:`uneven_shares`).
''',
'''preset holds), and the flow weight of a piece (:func:`flow_weight` and, under a preset with an
``uneven``, :func:`~vivarium_eye_vessels.octa.uneven.shares`).
''',
),
(
'''preset with an ``uneven_flow`` it is taken times a share of the vessel's own
(:func:`uneven_shares`), of which no speed is asked. The speed of a network is the
''',
'''preset with an ``uneven`` it is taken times a share that belongs to the vessel
(:func:`~vivarium_eye_vessels.octa.uneven.shares`), of which no speed is asked and which is
the same in every field and every scan of an eye. The speed of a network is the
''',
),
(
'''full signal, or under an ``uneven_flow`` the share of its own; one whose pieces were given
''',
'''full signal, or under an ``uneven`` the share of its own; one whose pieces were given
''',
),
(
'''    share of an ``uneven_flow`` where the preset has one. ``kind``,
''',
'''    share of an ``uneven`` where the preset has one. ``kind``,
''',
),
(
'''        pieces = _pieces_on(nodes, segments, preset, plane, float(cell_free_um))
''',
'''        pieces = _pieces_on(nodes, segments, meta["seed"], preset, plane, float(cell_free_um))
''',
),
(
'''    segments: pd.DataFrame,
    preset: Preset,
    plane: Grid,
    cell_free_um: float,
) -> Pieces:
''',
'''    segments: pd.DataFrame,
    seed: int,
    preset: Preset,
    plane: Grid,
    cell_free_um: float,
) -> Pieces:
''',
),
(
'''    if preset.uneven_flow != (1.0, 1.0):
        of_vessels = (segments[name].to_numpy()[rows] for name in ("strand", "kind", "bed"))
        weight = weight * uneven_shares(*of_vessels, preset.uneven_flow)
''',
'''    if preset.uneven is not None:
        weight = weight * uneven.shares(nodes, segments, seed, preset.uneven)[rows]
''',
),
(
'''from vivarium_eye_vessels.octa import raster
from vivarium_eye_vessels.octa.presets import Preset, _is_number
''',
'''from vivarium_eye_vessels.octa import raster, uneven
from vivarium_eye_vessels.octa.presets import Preset, _is_number
''',
),
]
