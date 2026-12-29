"""deep_bound.py NETS EYES : depth (um below the inner surface) of the deep bed and of the upper bound of the deep slab, by the distance from the superficial outline, with the thickness of what lies between: medians over the eyes; and the spread of the difference."""
import pickle, sys, numpy as np
S = "SCRATCH"; sys.path[:0] = [S + "/mend/src", S + "/tools_real"]
from vivarium_eye_vessels.octa import surfaces
from deep_start import radius
