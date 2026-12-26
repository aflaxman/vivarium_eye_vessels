p="tests/test_octa_dataset.py"; s=open(p).read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
r('"Of its start values 8 are of a search over the settings of bed and camera "','"Of its start values 7 are of a search over the settings of bed and camera "')
r('"is of another such search, on pictures of the deep slab, and 7 are of a search over "','"is of another such search, on pictures of the deep slab, and 12 are of a search over "')
r('"the camera alone, over the noise and the display of the superficial slab, and 13 "','"the camera alone, over the noise and the display of the superficial slab, and 14 "')
r('''            "display.background_most",
            "display.background_wide",
            "removal_loss",
''','''            "display.background_most",
            "display.background_wide",
            "noise.0.clusters",
            "noise.0.thin_power",
            "noise.1.clusters",
            "removal_loss",
''')
r('''        "**The preset `plex_3mm` of this data set holds other values of `removal_loss`, "
        "`removal_grey`, `removal_near`, `removal_noise`, "
''','''        "**The preset `plex_3mm` of this data set holds other values of `clusters`, "
        "`thin_power`, `removal_loss`, `removal_grey`, `removal_near`, `removal_noise`, "
''')
open(p,"w").write(s)
