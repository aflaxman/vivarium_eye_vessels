E = [
(
'''from vivarium_eye_vessels.octa.presets import Preset, _is_number
''',
'''from vivarium_eye_vessels.octa.presets import Preset, _is_number
from vivarium_eye_vessels.octa.randomise import checked_seed
''',
),
(
'''    check_network(nodes, segments, meta)
    check_preset(preset)
    if not callable(getattr(surfaces, "boundary", None)):
''',
'''    check_network(nodes, segments, meta)
    check_preset(preset)
    if preset.uneven is not None or preset.veil is not None:
        _check_seed_of_network(meta["seed"], preset)
    if not callable(getattr(surfaces, "boundary", None)):
''',
),
(
'''    the preset or the depth axis is cut at, or have no depth somewhere in the field, and
    for a depth axis of more than ``MOST_CELLS`` cells. The tables, the description and
''',
'''    the preset or the depth axis is cut at, or have no depth somewhere in the field, for a
    network whose ``seed`` is no whole number from 0 up if the preset has an ``uneven`` or a
    ``veil``, whose numbers follow from it, and
    for a depth axis of more than ``MOST_CELLS`` cells. The tables, the description and
''',
),
(
'''def check_preset(preset: Any) -> None:
    """Refuse what is no preset, and a preset whose pattern cannot be laid out or whose
''',
'''def _check_seed_of_network(seed: Any, preset: Preset) -> None:
    """Refuse a network without the seed of an eye, for a preset that gives the tissue of an
    eye numbers of its own."""
    try:
        checked_seed(seed)
    except ValueError as refused:
        raise ValueError(
            f"The preset {preset.name!r} has numbers that belong to the tissue of an eye "
            "(uneven, veil). They follow from the 'seed' of the description of the network. "
            f"{refused}"
        ) from None


def check_preset(preset: Any) -> None:
    """Refuse what is no preset, and a preset whose pattern cannot be laid out or whose
''',
),
]
