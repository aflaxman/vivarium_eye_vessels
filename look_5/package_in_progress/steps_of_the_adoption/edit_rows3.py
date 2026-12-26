"""rows: the document, the evidence, the tests (run once, from the tree)"""
def edit(path, pairs):
    s=open(path).read()
    for a,b in pairs:
        assert s.count(a)==1,(path,s.count(a),a[:110]); s=s.replace(a,b)
    open(path,"w").write(s)
edit("docs/model.md",[
("| a noise that is fainter where the zone holds more tissue | `thin_power` of a noise zone, a power | 0 |",
 "| lines along the rows in the noise | `rows` of a noise zone, a share | 0 | that share of the same variance is common to all A-scans of a row, so that faint lines run along the B-scans |\n| a noise that is fainter where the zone holds more tissue | `thin_power` of a noise zone, a power | 0 |"),
("a static noise that comes in clusters, one that is fainter where its zone holds more tissue,","a static noise that comes in clusters, one with faint lines along the B-scans, one that is fainter where its zone holds more tissue,"),
("`plex_3mm` and for `plex_6mm` and 103 for `plex_3mm_matched`, 591 in all.","`plex_3mm` and for `plex_6mm` and 104 for `plex_3mm_matched`, 592 in all."),
("Of the 45 numbers that `plex_3mm_matched` does not carry from `plex_3mm`, 36\n","Of the 46 numbers that `plex_3mm_matched` does not carry from `plex_3mm`, 37\n"),
("pictures, 12 of the one over the noise and the display of the superficial slab and 14 of the one over","pictures, 13 of the one over the noise and the display of the superficial slab and 14 of the one over"),
("was read on the rows of the superficial pictures and two are assumed; of the 103 of\n`plex_3mm_matched`, 12, 8, 7, 44 and 32.","was read on the rows of the superficial pictures and two are assumed; of the 104 of\n`plex_3mm_matched`, 12, 8, 7, 45 and 32."),
])
edit("tests/test_octa_presets.py",[
("""    "noise.0.clusters": (0.03, 54.0),
    "noise.0.thin_power": 0.192,
    "noise.1.top\"""","""    "noise.0.clusters": (0.03, 54.0),
    "noise.0.rows": 0.09,
    "noise.0.thin_power": 0.192,
    "noise.1.top\""""),
("""    "noise.0.clusters",
    "noise.0.thin_power",
    "display.black",
""","""    "noise.0.clusters",
    "noise.0.rows",
    "noise.0.thin_power",
    "display.black",
"""),
("""    "clusters": (0.0, 0.0),
    "thin_power": 0.0,
""","""    "clusters": (0.0, 0.0),
    "rows": 0.0,
    "thin_power": 0.0,
"""),
("""        for form in ("clusters", "thin_power"):
            of_preset.update""","""        for form in ("clusters", "rows", "thin_power"):
            of_preset.update"""),
("        assert len(of_the_last) == 19\n","        assert len(of_the_last) == 20\n"),
("""        "Noise.clusters",
        "Noise.thin_power",
""","""        "Noise.clusters",
        "Noise.rows",
        "Noise.thin_power",
"""),
("""                "noise.0.clusters",
                "noise.0.thin_power",
                "display.background_wide",
""","""                "noise.0.clusters",
                "noise.0.rows",
                "noise.0.thin_power",
                "display.background_wide",
"""),
("    nineteen more for the thirteen forms that it has on.\"\"\"","    twenty more for the thirteen forms that it has on.\"\"\""),
("    assert counts == [80, 80, 80, 80, 84, 84, 103] and sum(counts) == 591","    assert counts == [80, 80, 80, 80, 84, 84, 104] and sum(counts) == 592"),
('("plex_3mm_matched", [12, 8, 7, 44, 32])','("plex_3mm_matched", [12, 8, 7, 45, 32])'),
])
edit("tests/test_octa_dataset.py",[
("""    thinner = [f"{zone.thin_power:g} {place}" for zone, place in zones if zone.thin_power]
""","""    lined = [f"{zone.rows:g} {place}" for zone, place in zones if zone.rows]
    thinner = [f"{zone.thin_power:g} {place}" for zone, place in zones if zone.thin_power]
"""),
("""        (len(thinner), f"`thin_power` of the noise = {' and '.join(thinner)}"),
""","""        (len(lined), f"`rows` of the noise = {' and '.join(lined)}"),
        (len(thinner), f"`thin_power` of the noise = {' and '.join(thinner)}"),
"""),
("    assert len(presets.FORMS) == 21\n","    assert len(presets.FORMS) == 22\n"),
("assert len(of_every_preset) == 7 and len(presets.OFF_BY_DEFAULT) == 14","assert len(of_every_preset) == 7 and len(presets.OFF_BY_DEFAULT) == 15"),
('    assert len(of_the_noise_above) == 12 and "display.white" in of_the_noise_above','    assert len(of_the_noise_above) == 13 and "display.white" in of_the_noise_above'),
('"is of another such search, on pictures of the deep slab, and 12 are of a search over "','"is of another such search, on pictures of the deep slab, and 13 are of a search over "'),
('    "noise": {0: {"clusters": [0.05, 60], "thin_power": 0.25}, 1: {"clusters": [0.04, 50]}},\n','    "noise": {\n        0: {"clusters": [0.05, 60], "thin_power": 0.25},\n        1: {"clusters": [0.04, 50], "rows": 0.2},\n    },\n'),
("                dataclasses.replace(plain.noise[1], clusters=(0.04, 50.0)),\n","                dataclasses.replace(plain.noise[1], clusters=(0.04, 50.0), rows=0.2),\n"),
('            "noise.1.clusters",\n            "removal_loss",\n','            "noise.1.clusters",\n            "noise.1.rows",\n            "removal_loss",\n'),
('of this data set holds other values of `clusters`, "\n        "`thin_power`, `removal_loss`, `removal_grey`, `removal_near`, `removal_noise`, "','of this data set holds other values of `clusters`, "\n        "`rows`, `thin_power`, `removal_loss`, `removal_grey`, `removal_near`, `removal_noise`, "'),
('            "it lacks `forms.clusters`, `forms.thin_power`, `forms.removal_loss`, "\n','            "it lacks `forms.clusters`, `forms.rows`, `forms.thin_power`, `forms.removal_loss`, "\n'),
])
