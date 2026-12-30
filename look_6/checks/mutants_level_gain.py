"""One rule after another taken out of the two last forms of the camera: the level from which a background counts, and the
gain of a scan that moves the white alone; and what a field with side trees reads upstream of a line."""
ACQUIRE, LABELS, CAPILLARIES = "octa/acquire.py", "octa/labels.py", "retina/capillaries.py"
T, L = "test_octa_forms.py test_octa_acquire.py", "test_octa_forms.py test_octa_labels.py"
B, G = ["-k", "background or noise_below or forms"], ["-k", "gain or white or forms"]
MUTANTS = [
    ("the level of the background is not asked", ACQUIRE, "        if display.background_from > 0:\n            held = np.maximum(held - display.background_from, 0.0)\n", "", T, B),
    ("below the level the background gives", ACQUIRE, "            held = np.maximum(held - display.background_from, 0.0)\n", "            held = held - display.background_from\n", T, B),
    ("all of what is above the level", ACQUIRE, "            held = np.maximum(held - display.background_from, 0.0)\n", "            held = np.where(held > display.background_from, held, 0.0)\n", T, B),
    ("the gain is on the picture as well", ACQUIRE, "    return 1.0 if display.gain_rule == \"white\" else gain\n", "    return gain\n", T, G),
    ("the white stays where it is", ACQUIRE, "        return black + (white - black) / max(gain, _LEAST_GAIN)\n", "        return white\n", T, G),
    ("the white by its level and not by what is above the black", ACQUIRE, "        return black + (white - black) / max(gain, _LEAST_GAIN)\n", "        return white / max(gain, _LEAST_GAIN)\n", T, G),
    ("no least gain", ACQUIRE, "        return black + (white - black) / max(gain, _LEAST_GAIN)\n", "        return black + (white - black) / gain\n", T, G),
    ("what is read upstream is not in it", CAPILLARIES, "    upstream = ways.upstream(rule.cell) if ways.free > 0.0 else 0.0\n", "    upstream = 0.0\n", "test_retina_capillaries_side_trees.py", ["-k", "halo or reads or parameters or refused or farther"]),
    ("a policy reads the grey with the gain", LABELS, "        gain = gain_of_picture(display, self.acquisition.display_gain)\n", "        gain = self.acquisition.display_gain\n", L, ["-k", "gain or white or level"]),
    ("what a scan can show goes with the gain", LABELS, "    gain = gain_of_picture(scan.scene.preset.display, scan.acquisition.display_gain)\n", "    gain = scan.acquisition.display_gain\n", L, ["-k", "gain or white or level"]),
]
