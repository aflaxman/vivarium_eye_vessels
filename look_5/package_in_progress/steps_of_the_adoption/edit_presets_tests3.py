p="tests/test_octa_presets.py"; s=open(p).read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
r("    sixteen more for the ten forms that it has on.\"\"\"","    nineteen more for the twelve forms that it has on.\"\"\"")
r("    assert counts == [80, 80, 80, 80, 84, 84, 100] and sum(counts) == 588","    assert counts == [80, 80, 80, 80, 84, 84, 103] and sum(counts) == 591")
r('("plex_3mm_matched", [12, 8, 7, 40, 33])','("plex_3mm_matched", [12, 8, 7, 44, 32])')
r('''        "the percentiles of the greys, the lines by their brightness and the share of the "
        "variance by wavelength, each as the difference of the means over the spread of the "
        "four pictures."
''','''        "the percentiles of the greys, the lines by their brightness, the share of the "
        "variance by wavelength, how the bright branches fill the field, the waves of the "
        "ground between them and the clusters of the grain, 133 numbers, each as the "
        "difference of the means over the spread of the four pictures."
''')
r('''        "some 340 numbers, each as the difference''','''        "some 480 numbers, each as the difference''')
r('''        "share of the variance by wavelength, the lines by their brightness, the greys far "
        "from the fovea, and the 95 numbers of an earlier comparison of the same pairs, of "
''','''        "share of the variance by wavelength, the lines by their brightness and one by one, "
        "the greys far from the fovea, and the 95 numbers of an earlier comparison of the "
        "same pairs, of "
''')
open(p,"w").write(s)
