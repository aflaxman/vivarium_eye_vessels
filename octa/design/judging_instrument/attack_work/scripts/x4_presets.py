"""The numbers of sections 3.7 to 3.11 of the specification that the experiments X4 and X10 use."""
PRESETS = {
    "angiovue_3mm": dict(tail=0.61, rho=0.55, white=1.30, black=0.0, levels=84, ceiling=255, jpeg=None, gains={"superficial": 1.0, "deep": 1.25, "all": 1.05}, local=(0.0, 0.0), rows=0.0,
                         inner=("laplace", 0.0381, 0.0, 1.91, 0.046, 0.6, 0.6), outer=("laplace", 0.0586, 0.0, 5.94, 0.036, 0.55, 0.55)),
    "triton_3mm": dict(tail=0.61, rho=0.48, white=0.89, black=0.0, levels=256, ceiling=240, jpeg=75, gains={"superficial": 1.0, "deep": 1.25, "all": 1.05}, local=(0.0, 0.0), rows=0.0,
                       inner=("laplace", 0.062, 0.0, 0.68, 0.058, 0.55, 0.55), outer=("laplace", 0.0366, 0.0, 14.0, 0.0, 0.55, 0.55)),
    "plex_3mm": dict(tail=0.61, rho=0.26, white=1.08, black=0.0, levels=256, ceiling=255, jpeg=None, gains={"superficial": 1.0, "deep": 1.0, "all": 1.0}, local=(0.35, 6.0), rows=0.65,
                     inner=("normal", 0.0549, 0.1333, 1.0, 0.0, 0.85, 0.6), outer=("normal", 0.0413, 0.0776, 1.0, 0.0, 0.7, 0.5)),
    # the 6 mm columns of the tables of 3.7 to 3.11 ("untested here, whatever its kind")
    "angiovue_6mm_hd": dict(tail=0.61, rho=0.55, white=1.36, black=0.0, levels=84, ceiling=255, jpeg=None, gains={"superficial": 1.0, "deep": 1.25, "all": 1.05}, local=(0.0, 0.0), rows=0.0,
                            inner=("laplace", 0.0422, 0.0, 1.19, 0.053, 0.75, 0.75), outer=("laplace", 0.0571, 0.0, 4.32, 0.038, 0.7, 0.7)),
    "triton_6mm": dict(tail=0.61, rho=0.48, white=0.93, black=0.0, levels=256, ceiling=240, jpeg=75, gains={"superficial": 1.0, "deep": 1.25, "all": 1.05}, local=(0.0, 0.0), rows=0.0,
                       inner=("laplace", 0.0602, 0.0, 1.14, 0.054, 0.55, 0.55), outer=("laplace", 0.0376, 0.0, 14.0, 0.0, 0.55, 0.55)),
    "plex_6mm": dict(tail=0.61, rho=0.26, white=1.55, black=0.045, levels=256, ceiling=255, jpeg=None, gains={"superficial": 1.0, "deep": 1.0, "all": 1.0}, local=(0.0, 0.0), rows=0.9,
                     inner=("normal", 0.124, 0.2878, 1.0, 0.0, 0.4, 0.3), outer=("normal", 0.0902, 0.2016, 1.0, 0.0, 0.4, 0.3)),
}
