exec(open("/dev/shm/look2/feet_code9.py").read().split('O="src/vivarium_eye_vessels/octa/"')[0]); O="src/vivarium_eye_vessels/octa/"
edit(O+"presets.py",[
('''- ``removal_loss``, a share, with ``removal_loss_power``: where a scan shows a vessel
  above a slab from which the device removes projections, that slab loses so much of
  own flow with them;
- ``removal_grey``, a level in V, with ``removal_grey_power``: at the same places the
  removal leaves so much of a grey, under the vessels of the slab and between them alike;
''','''- ``removal_loss``, a share: where a scan shows a vessel above a slab from which the
  device removes projections, that slab loses so much of its own flow with them;
- ``removal_grey``, a level in V: at the same places the removal leaves a grey, a faint
  copy of what lies above, under the vessels of the slab and between them alike;
'''),
('''    "removal_grey": (0.0, 1.0),
    "removal_grey_power": (0.0, 20.0),
''','''    "removal_grey": (0.0, 1.0),
'''),
('''# The numbers of the forms by which something is divided or raised: those of the gaps of
# thin vessels, and the powers of what the removal of projections takes and leaves.
_ABOVE_0 = (
    "looks",
    "power",
    "soft",
    "removal_loss_power",
    "removal_grey_power",
)
''','''# The numbers of the gaps of thin vessels by which something is divided or raised.
_ABOVE_0 = ("looks", "power", "soft")
'''),
('''    None, the default: nowhere). ``removal_loss`` is the share of itself, of its flow
    and of its static noise, that a slab from which the device removes projections loses
    to that removal where the scan shows the plateau of a wide vessel above it (0, the
    default: none). Where the scan shows a share a of that plateau, the slab loses the
    loss times a to the power ``removal_loss_power`` (1, the default: in proportion).
    ``removal_grey`` is the level, in V, of the grey that the removal leaves in such a
    slab under the plateau of a wide vessel, under the vessels of the slab and between
    them alike (0, the default: none), and ``removal_grey_power`` the power of a with
    which it goes. A loss and a grey
    outside 0 to 1 and a power that is not above 0 are refused; a power beside a 0 is
    not read. ``removal_background`` is a share and a sigma
    in um: with a share above 0 a slab from which the device removes projections loses,
''','''    None, the default: nowhere). ``removal_loss`` is the share of its own flow that a slab
    from which the device removes projections loses to that removal where the scan shows
    the plateau of a wide vessel above it, and of a dimmer one in proportion (0, the
    default: none). ``removal_grey`` is the level, in V, of the grey that the removal
    leaves in such a slab under the plateau of a wide vessel, and elsewhere in proportion
    to what the scan shows of the vessels above (0, the default: none). A loss and a grey
    outside 0 to 1 are refused. ``removal_background`` is a share and a sigma
    in um: with a share above 0 a slab from which the device removes projections loses,
'''),
('''    removal_loss: float = 0.0
    removal_loss_power: float = 1.0
    removal_grey: float = 0.0
    removal_grey_power: float = 1.0
''','''    removal_loss: float = 0.0
    removal_grey: float = 0.0
'''),
('''    "removal_loss_power": Form(
        "removal_loss_power",
        "is the power with which that loss goes by the brightness of the vessel above (1: "
        "in proportion)",
        1.0,
    ),
''',''),
('''        "is the level in V of a grey that the removal of projections leaves in a slab where "
        "the scan shows a wide vessel above it, under the vessels of the slab and between "
        "them alike, and less under a dimmer one",
        0.0,
    ),
    "removal_grey_power": Form(
        "removal_grey_power",
        "is the power with which that grey goes by the brightness of the vessel above",
        1.0,
    ),
''','''        "is the level in V of a grey that the removal of projections leaves in a slab where "
        "the scan shows a wide vessel above it, a faint copy of what lies above, under the "
        "vessels of the slab and between them alike",
        0.0,
    ),
'''),
])
edit(O+"dataset.py",[
('''            power = _shown(forms[f"{form}_power"])
            on.append(f"`{form}` = {_shown(forms[form])}{unit} with `{form}_power` {power}")
''','''            on.append(f"`{form}` = {_shown(forms[form])}{unit}")
'''),
('''            "Eight more forms are rules that are off unless a preset has them, the first two "
            "of them, what the removal of projections takes from a slab and the grey that it "
            "leaves there, with two numbers each and the last, the drift of the eye, with "
            f"three. {said(OFF_BY_DEFAULT)}."
''','''            "Eight more forms are rules that are off unless a preset has them, the last of "
            f"them, the drift of the eye, with three numbers. {said(OFF_BY_DEFAULT)}."
'''),
('''                f"{_joined(with_a_loss)}) it loses where the scan shows a vessel above it: "
                "its own vessels are dimmer there, and so is its noise. The labels go by "
                "what is expected to be left of both: a vessel is in `visible_<slab>`, and "
                "has its level for a policy, by its own value less that share against a "
                "noise less that share. How much one scan lost at a place is in no file of "
''','''                f"{_joined(with_a_loss)}) it loses where the scan shows a vessel above it: "
                "its own vessels are dimmer there, and its noise is not. The labels go by "
                "what is expected to be left of them: a vessel is in `visible_<slab>`, and "
                "has its level for a policy, by its own value less that share against the "
                "whole of the noise. How much one scan lost at a place is in no file of "
'''),
])
