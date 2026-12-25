exec(open("/dev/shm/look2/feet_code1.py").read().split('edit("scene.py",[')[0])
edit("acquire.py",[
('''  projection as the loss, so that a preset with either has one projection more and not
  two, and it lies where the loss acts and nowhere else: not on the slab before the
  removal, and not in a scan whose tails are off.
''','''  projection as the loss, so that a preset with either has one projection more and not
  two, and it lies where the loss acts and nowhere else: not on the slab before the
  removal, and not in a scan whose tails are off.
- *A soft grey about the feet of rising venules*, for a preset that has a ``foot_grey``. A
  slab from which the device removes projections has it where the venules that drain a bed
  rise from it (:func:`~vivarium_eye_vessels.octa.compose.grey_at_feet`), in every scan. A
  volume has it where its A-scans read, under the reflectance and the dark lines as a flow
  is, and it is merged and smoothed as a flow. It is laid on in the last step but one, when
  the display has taken its backgrounds, before what is left below 0 becomes 0.
'''),
('''**The forms.** Seven of the things above are forms of a preset that are off unless it has
''','''**The forms.** Eight of the things above are forms of a preset that are off unless it has
'''),
('''the motion), ``gaps``, ``removal_loss``, ``removal_grey``, ``removal_background``, and
''','''the motion), ``gaps``, ``removal_loss``, ``removal_grey``, ``removal_background``,
``foot_grey``, and
'''),
('''    such a slab under a preset with ``removal_grey``, and is empty in any other.
''','''    such a slab under a preset with ``removal_grey``, and is empty in any other. The grey
    about the feet of rising venules is laid on after the backgrounds of the display: it is
    in ``images`` and in no other map of a shot.
'''),
('''def processed(
    picture_v: np.ndarray, display: Display, processing: float, pitch_um: float
) -> np.ndarray:
''','''def processed(
    picture_v: np.ndarray,
    display: Display,
    processing: float,
    pitch_um: float,
    grey_v: np.ndarray | None = None,
) -> np.ndarray:
'''),
('''    Nothing falls below 0, when both are taken. ``pitch_um`` is the size of a pixel. A
    background over more than 256 pixels raises ``ValueError``.
    """
''','''    ``grey_v`` is a grey in units of V that is laid on when both are taken. Nothing falls
    below 0 then, so that where a grey lies more is left of the ground between vessels.
    ``pitch_um`` is the size of a pixel. A background over more than 256 pixels raises
    ``ValueError``.
    """
'''),
('''            around = ndimage.gaussian_filter(held, sigma_px, mode="nearest")
            picture = picture - share * around
        picture = np.maximum(picture, 0.0)
    return picture
''','''            around = ndimage.gaussian_filter(held, sigma_px, mode="nearest")
            picture = picture - share * around
    if grey_v is not None:
        picture = picture + grey_v
    if backgrounds:
        picture = np.maximum(picture, 0.0)
    return picture
'''),
('''    acts = preset.removal_loss > 0 or preset.removal_grey > 0
    acted_on = [name for name in with_tail if acts and preset.slabs[name].removal]
    flows: dict[str, list[np.ndarray]] = {name: [] for name in computed}
''','''    acts = preset.removal_loss > 0 or preset.removal_grey > 0
    acted_on = [name for name in with_tail if acts and preset.slabs[name].removal]
    of_feet: dict[str, list[np.ndarray]] = {
        name: [] for name in computed if preset.foot_grey[0] > 0 and preset.slabs[name].removal
    }
    flows: dict[str, list[np.ndarray]] = {name: [] for name in computed}
'''),
('''        left = _left_of_lines(moved.plans[volume], volume)
        for name in computed:
            flows[name].append(_dimmed(of_volume.flow[name] * of_flow, left))
''','''        left = _left_of_lines(moved.plans[volume], volume)
        for name in computed:
            flows[name].append(_dimmed(of_volume.flow[name] * of_flow, left))
        for name, of_volumes in of_feet.items():
            at_feet = compose.grey_at_feet(scene, name, moved.shifts[volume])
            of_volumes.append(_dimmed(at_feet * of_flow, left))
'''),
('''    ready = {
        name: processed(
            picture, _display_of_slab(preset, name), acquisition.processing, grid.pitch_um
        )
        for name, picture in before_display.items()
    }
''','''    ready = {
        name: processed(
            picture,
            _display_of_slab(preset, name),
            acquisition.processing,
            grid.pitch_um,
            laid_on.get(name),
        )
        for name, picture in before_display.items()
    }
'''),
('''    before_display, before_removal, noise_free, made = {}, {}, {}, {}
''','''    laid_on = {
        name: merged(of_volumes, preset.smooth_px) * acquisition.display_gain
        for name, of_volumes in of_feet.items()
    }

    before_display, before_removal, noise_free, made = {}, {}, {}, {}
'''),
])
