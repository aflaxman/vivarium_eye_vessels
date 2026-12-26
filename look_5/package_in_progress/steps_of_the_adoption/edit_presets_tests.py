import re
p="tests/test_octa_presets.py"; s=open(p).read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
a=s.index("MATCHED: Dict[str, Any] = {"); b=s.index("\n}\n",a)
s=s[:a]+'''MATCHED: Dict[str, Any] = {
    "beam_fwhm_um": 12.3,
    "overlap_b": 0.7,
    "speckle_cv": 0.395,
    "speckle_corr": 0.7,
    "looks_max": 12.0,
    "tail_by_calibre_um": 105.0,
    "removal_residue": 0.0,
    "removal_loss": 0.457,
    "removal_grey": 0.0621,
    "removal_near": (0.122, 101.0),
    "removal_noise": (0.0655, 2.68),
    "removal_background": (0.824, 13.0),
    "foot_grey": (0.0152, 90.0),
    "smooth_px": 0.571,
    "slabs.superficial.bottom": ("ZEISS_IPL", -16.0),
    "slabs.deep.top": ("ZEISS_IPL", -16.0),
    "slabs.deep.gain": 0.946,
    "noise.0.bottom": ("ZEISS_IPL", -16.0),
    "noise.0.scale": 0.0153,
    "noise.0.offset": 0.0239,
    "noise.0.corr_fast_px": 0.757,
    "noise.0.corr_slow_px": 0.596,
    "noise.0.clusters": (0.03, 54.0),
    "noise.0.thin_power": 0.192,
    "noise.1.top": ("ZEISS_IPL", -16.0),
    "noise.1.scale": 0.0238,
    "noise.1.offset": -0.00269,
    "noise.1.corr_fast_px": 0.661,
    "noise.1.corr_slow_px": 0.494,
    "noise.1.clusters": (0.03, 54.0),
    "motion.drift_um": 1.7,
    "motion.drift_even": 0.0,
    "motion.drift_back": 0.02,
    "display.black": 0.0034,
    "display.white": 0.292,
    "display.gamma": 0.644,
    "display.local_background": (0.711, 12.1),
    "display.row_offset_removal": 0.0,
    "display.background_most": 0.8,
    "display.background_wide": (0.095, 143.0),
    "gaps.looks": 0.578,
    "gaps.power": 1.63,
    "gaps.left": 0.0293,
    "gaps.soft": 0.6,
    "gaps.width_px": 0.965,'''+s[b:]
r("# What plex_3mm_matched has in the place of a number of plex_3mm, and the ten forms that\n","# What plex_3mm_matched has in the place of a number of plex_3mm, and the twelve forms that\n")
r('''    "noise.1.corr_fast_px",
    "noise.1.corr_slow_px",
    AT_THE_FEET,
)
''','''    "noise.1.corr_fast_px",
    "noise.1.corr_slow_px",
    "noise.1.clusters",
    AT_THE_FEET,
)
''')
r('''    "noise.0.corr_slow_px",
    "display.white",
    "display.local_background",
    "display.background_wide",
)
OF_THE_SPECKLE''','''    "noise.0.corr_slow_px",
    "noise.0.clusters",
    "noise.0.thin_power",
    "display.black",
    "display.white",
    "display.gamma",
    "display.local_background",
    "display.background_most",
    "display.background_wide",
)
OF_THE_SPECKLE''')
r("# The numbers of the ten forms with which each of them is off,","# The numbers of the twelve forms with which each of them is off,")
r('''OFF: Dict[str, Any] = {
    "removal_loss": 0.0,
''','''OFF: Dict[str, Any] = {
    "clusters": (0.0, 0.0),
    "thin_power": 0.0,
    "removal_loss": 0.0,
''')
open(p,"w").write(s)
