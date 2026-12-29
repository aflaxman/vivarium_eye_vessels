import sys, json, os, importlib
S = "SCRATCH"
sys.path[:0] = [S + "/next/src"]
from vivarium_eye_vessels.retina import lines
import inspect
print(lines.__file__, "where" in inspect.getsource(lines._woven), "where" in lines._woven.__code__.co_consts, lines._woven.__code__.co_varnames[:8])
importlib.reload(lines)
print("after reload", "where" in lines._woven.__code__.co_consts)
