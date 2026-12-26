p="tests/test_octa_presets.py"; s=open(p).read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
r("``plex_3mm_matched``, is ``plex_3mm`` with some numbers set anew and with ten forms\nthat no other preset has on:","``plex_3mm_matched``, is ``plex_3mm`` with some numbers set anew and with twelve forms\nthat no other preset has on:")
r("""    two tables of six presets have the same rows in the same order, and none for the ten
    forms, which are off in these six.""","""    two tables of six presets have the same rows in the same order, and none for the twelve
    forms, which are off in these six.""")
r("""    for of_preset in table.values():
        for form in ("drift_um", "drift_even", "drift_back"):
""","""    for of_preset in table.values():
        for form in ("clusters", "thin_power"):
            of_preset.update({f"noise.{zone}.{form}": OFF[form] for zone in (0, 1)})
        for form in ("drift_um", "drift_even", "drift_back"):
""")
r("Whether a place of a preset with these numbers belongs to one of the ten forms,","Whether a place of a preset with these numbers belongs to one of the twelve forms,")
r("    but for one of the ten forms where the form is off.","    but for one of the twelve forms where the form is off.")
r("""    the calibre. Ten more forms are off in every preset but the last, which
    has them on.\"\"\"""","""    the calibre. Twelve more forms are off in every preset but the last, which
    has them on.\"\"\"""")
r("        assert len(of_the_last) == 16\n","        assert len(of_the_last) == 19\n")
r("""        "Noise.scale_per_um",
        "Motion.drift_um",
""","""        "Noise.scale_per_um",
        "Noise.clusters",
        "Noise.thin_power",
        "Motion.drift_um",
""")
r("""                "noise.0.scale",
                "noise.0.offset",
                "display.background_wide",
                "display.white",
                "display.local_background",
            },
""","""                "noise.0.scale",
                "noise.0.offset",
                "noise.0.clusters",
                "noise.0.thin_power",
                "display.background_wide",
                "display.black",
                "display.white",
                "display.gamma",
                "display.local_background",
            },
""")
open(p,"w").write(s)
