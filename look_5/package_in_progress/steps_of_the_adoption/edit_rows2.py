import re
def edit(path, pairs):
    s=open(path).read()
    for a,b in pairs:
        assert s.count(a)==1,(path,s.count(a),a[:110]); s=s.replace(a,b)
    open(path,"w").write(s)
edit("src/vivarium_eye_vessels/octa/compose.py",[
("""that are correlated over the reach of the clusters: what lies near to each other is noisier
or stiller together, and the law of the noise at one A-scan stays. Thicknesses are counted from the inner
surface down:""","""that are correlated over the reach of the clusters: what lies near to each other is noisier
or stiller together, and the law of the noise at one A-scan stays. So it does with ``rows``,
the share that a row has in common, by which faint lines run along the B-scans. Thicknesses are
counted from the inner surface down:"""),
])
edit("src/vivarium_eye_vessels/octa/acquire.py",[
("**The forms.** Twelve of the things above are forms","**The forms.** Thirteen of the things above are forms"),
("""noise, the drift of the eye (``drift_um`` of the motion), ``gaps``, ``removal_loss``, ``removal_grey``, ``removal_near``,
``removal_noise``, ``removal_background``,
``foot_grey``,""","""noise, the drift of the eye (``drift_um`` of the motion), ``gaps``, ``removal_loss``,
``removal_grey``, ``removal_near``, ``removal_noise``, ``removal_background``, ``foot_grey``,"""),
])
edit("src/vivarium_eye_vessels/octa/dataset.py",[
('''    """The twelve forms that are off unless a preset has them,''','''    """The thirteen forms that are off unless a preset has them,'''),
('''        on.append(f"`clusters` of the noise = {_joined(of_zones, mark='')}")
''','''        on.append(f"`clusters` of the noise = {_joined(of_zones, mark='')}")
    for form in ("rows", "thin_power"):
        of_zones = [
            f"{_shown(value)} in {zone}"
            for value, zone in zip(forms[form], zones)
            if value > 0
        ]
        if of_zones:
            on.append(f"`{form}` of the noise = {_joined(of_zones, mark='')}")
'''),
('''    of_zones = [
        f"{_shown(power)} in {zone}"
        for power, zone in zip(forms["thin_power"], zones)
        if power > 0
    ]
    if of_zones:
        on.append(f"`thin_power` of the noise = {_joined(of_zones, mark='')}")
''',''),
('"Twelve more forms are rules that are off unless a preset has them, the last of "','"Thirteen more forms are rules that are off unless a preset has them, the last of "'),
("Where one of the last twelve forms is off, its numbers have no entry.","Where one of the last thirteen forms is off, its numbers have no entry."),
])
edit("src/vivarium_eye_vessels/octa/__init__.py",[
("is changed alone. Twelve more forms are off unless a preset has them, and only","is changed alone. Thirteen more forms are off unless a preset has them, and only"),
("  the noise) and one that is fainter where the zone holds more tissue (``thin_power``), a\n","  the noise), one that a row has in part in common (``rows``) and one that is fainter where\n  the zone holds more tissue (``thin_power``), a\n"),
("  these twelve that is off leaves","  these thirteen that is off leaves"),
])
for path in ("docs/model.md","tests/test_octa_presets.py","tests/test_octa_dataset.py","tests/test_octa_forms.py","tests/octa_helpers.py","tests/test_octa_presets_noncommercial.py"):
    s=open(path).read(); n=0
    for a,b in (("Twelve more forms","Thirteen more forms"),("all twelve:","all thirteen:"),("twelve forms","thirteen forms"),("these twelve and those above","these thirteen and those above"),("Twelve more rules as forms","Thirteen more rules as forms"),("TWELVE_FORMS","THIRTEEN_FORMS"),("all twelve on","all thirteen on"),("twelve_forms","thirteen_forms"),("of_the_twelve","of_the_thirteen"),("The twelve","The thirteen") if path!="docs/model.md" else ("The twelve forms","The thirteen forms")):
        n+=s.count(a); s=s.replace(a,b)
    open(path,"w").write(s); print(path,n)
