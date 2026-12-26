def edit(path, pairs):
    s=open(path).read()
    for a,b in pairs:
        assert s.count(a)==1,(path,s.count(a),a[:110]); s=s.replace(a,b)
    open(path,"w").write(s)
edit("src/vivarium_eye_vessels/octa/dataset.py",[
('''    """The ten forms that are off unless a preset has them, as far as the forms of a
    preset have them on: each with its numbers, in the words of a README."""
    on = []
''','''    """The twelve forms that are off unless a preset has them, as far as the forms of a
    preset have them on: each with its numbers, in the words of a README."""
    on = []
    zones = ("the inner zone", "the outer zone")
    of_zones = [
        f"{_shown(share)} over {_shown(sigma_um)} um in {zone}"
        for (share, sigma_um), zone in zip(forms["clusters"], zones)
        if share > 0
    ]
    if of_zones:
        on.append(f"`clusters` of the noise = {_joined(of_zones, mark='')}")
    of_zones = [
        f"{_shown(power)} in {zone}"
        for power, zone in zip(forms["thin_power"], zones)
        if power > 0
    ]
    if of_zones:
        on.append(f"`thin_power` of the noise = {_joined(of_zones, mark='')}")
'''),
('''            "Ten more forms are rules that are off unless a preset has them, the last of "
''','''            "Twelve more forms are rules that are off unless a preset has them, the last of "
'''),
('''Where one of the last ten forms is off, its numbers have no entry."''','''Where one of the last twelve forms is off, its numbers have no entry."'''),
('''                "its projections may lose `removal_background` in the place of the last "
                "two). The labels do not follow these subtractions. In the pictures of "
''','''                "its projections may lose `removal_background` in the place of the local "
                "one). The labels do not follow these subtractions. In the pictures of "
'''),
])
