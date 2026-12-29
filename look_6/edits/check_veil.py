E = [
("""    fields += [
        (f"slabs.{name}.gain", rule.gain, rule.gain >= 0, "0 or more")
        for name, rule in preset.slabs.items()
    ]
""", """    fields += [
        (f"slabs.{name}.gain", rule.gain, rule.gain >= 0, "0 or more")
        for name, rule in preset.slabs.items()
    ]
    if preset.veil is not None:
        reach_um = preset.veil.reach_um
        fits, takes = reach_um <= _MOST_SIGMA_PX * pitch_um, f"a sigma of {widest}"
        fields.append(("veil.reach_um", reach_um, fits, f"{takes} of the picture"))
"""),
]
