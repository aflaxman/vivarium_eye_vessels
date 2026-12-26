p="/dev/shm/next/src/vivarium_eye_vessels/octa/presets.py"; s=open(p).read()
def r(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
r('''    "the spectrum of the tissue along and across the rows, the level and the percentiles of "
    "the greys, the lines by their brightness and the share of the variance by wavelength, "
    "each as the difference of the means over the spread of the four pictures."
''','''    "the spectrum of the tissue along and across the rows, the level and the percentiles of "
    "the greys, the lines by their brightness, the share of the variance by wavelength, how "
    "the bright branches fill the field, the waves of the ground between them and the clusters "
    "of the grain, 133 numbers, each as the difference of the means over the spread of the "
    "four pictures."
''')
r('''    f"{_NUMBERS_ALONE}. Statistic: some 340 numbers, each as the difference of the means over "
''','''    f"{_NUMBERS_ALONE}. Statistic: some 480 numbers, each as the difference of the means over "
''')
r('''    "share of the variance by wavelength, the lines by their brightness, the greys far from "
    "the fovea, and the 95 numbers of an earlier comparison of the same pairs, of the ground "
''','''    "share of the variance by wavelength, the lines by their brightness and one by one, the "
    "greys far from the fovea, and the 95 numbers of an earlier comparison of the same pairs, "
    "of the ground "
''')
r('''_OF_THE_UPPER_CAMERA = (
    "noise.0.scale",
    "noise.0.offset",
    "noise.0.corr_fast_px",
    "noise.0.corr_slow_px",
    "display.white",
    "display.local_background",
    "display.background_wide",
)
''','''_OF_THE_UPPER_CAMERA = (
    "noise.0.scale",
    "noise.0.offset",
    "noise.0.corr_fast_px",
    "noise.0.corr_slow_px",
    "noise.0.clusters",
    "noise.0.thin_power",
    "display.black",
    "display.white",
    "display.gamma",
    "display.local_background",
    "display.background_most",
    "display.background_wide",
)
''')
open(p,"w").write(s)
